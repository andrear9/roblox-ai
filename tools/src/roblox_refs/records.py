"""Search sourced references for games, creator posts and interface screens.

Games live in ``game-refs/<genre>/<slug>/game.json`` next to their official
images. Posts live in ``x-refs/<category>.jsonl``, one post per line, as links
only. UI screen catalogs live in ``ui-styles/catalog/<batch>.jsonl``. All are
read from disk, so a sparse checkout lists what it has.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from pathlib import Path
from urllib.parse import urlsplit

GAMES_DIR = "game-refs"
POSTS_DIR = "x-refs"
UI_CATALOG_DIR = "ui-styles/catalog"
UI_STATUSES = ("published", "concept", "showcase")

GAME_FIELDS = ("name", "creator", "genre", "subgenre", "universe_id", "place_id", "url", "visits", "note")
POST_FIELDS = ("id", "url", "handle", "date", "media", "category", "note")
UI_FIELDS = ("title", "url", "creator", "source", "status", "note")


def _words(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.lower())


def _matches(query: str, haystack: str) -> bool:
    """Every query word must start a word in the haystack."""
    words = _words(haystack)
    return all(any(word.startswith(term) for word in words) for term in _words(query))


def load_games(root: Path) -> list[dict]:
    """Return every game record, most visited first. Unreadable records are skipped."""
    games = []
    for path in sorted((root / GAMES_DIR).glob("*/*/game.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        folder = path.parent
        record["folder"] = folder.relative_to(root).as_posix()
        record["images"] = sorted(
            item.relative_to(root).as_posix() for item in folder.glob("*.jpg")
        )
        games.append(record)
    games.sort(key=lambda game: -int(game.get("visits", 0)))
    return games


def load_posts(root: Path) -> list[dict]:
    """Return every post record, newest first. Unreadable lines are skipped."""
    posts = []
    for path in sorted((root / POSTS_DIR).glob("*.jsonl")):
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                posts.append(json.loads(line))
            except ValueError:
                continue
    posts.sort(key=lambda post: post.get("date", ""), reverse=True)
    return posts


def search_games(
    games: Iterable[dict], query: str = "", genre: str = "", limit: int = 20
) -> list[dict]:
    found = []
    for game in games:
        if genre and not _matches(genre, f"{game.get('genre', '')} {game.get('subgenre', '')}"):
            continue
        text = " ".join(
            str(game.get(key, "")) for key in ("name", "creator", "genre", "subgenre", "note")
        )
        if _matches(query, text):
            found.append(game)
    return found[: max(limit, 0)]


def search_posts(
    posts: Iterable[dict],
    query: str = "",
    category: str = "",
    handle: str = "",
    limit: int = 20,
) -> list[dict]:
    wanted = handle.lstrip("@").lower()
    found = []
    for post in posts:
        if category and post.get("category") != category:
            continue
        if wanted and post.get("handle", "").lower() != wanted:
            continue
        text = f"{post.get('note', '')} {post.get('handle', '')} {post.get('category', '')}"
        if _matches(query, text):
            found.append(post)
    return found[: max(limit, 0)]


def _web_link(value: object) -> bool:
    if not isinstance(value, str) or any(character.isspace() for character in value):
        return False
    try:
        parts = urlsplit(value)
        return parts.scheme == "https" and bool(parts.hostname) and parts.username is None
    except ValueError:
        return False


def _read_ui(root: Path) -> tuple[list[dict], list[str]]:
    entries = []
    problems = []
    seen = set()
    for path in sorted((root / UI_CATALOG_DIR).glob("*.jsonl"), reverse=True):
        name = path.relative_to(root).as_posix()
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as error:
            problems.append(f"{name}: unreadable ({error})")
            continue
        for number, line in enumerate(lines, 1):
            location = f"{name}:{number}"
            try:
                entry = json.loads(line)
            except ValueError:
                problems.append(f"{location}: not JSON")
                continue
            if not isinstance(entry, dict) or any(
                not isinstance(entry.get(key), str) or not entry[key].strip() for key in UI_FIELDS
            ):
                problems.append(f"{location}: expected non-empty {', '.join(UI_FIELDS)}")
                continue
            screens = entry.get("screens")
            if not isinstance(screens, list) or not screens or any(
                not isinstance(screen, str) or not screen.strip() for screen in screens
            ):
                problems.append(f"{location}: expected a non-empty list of screen labels")
                continue
            if entry["status"] not in UI_STATUSES or entry["source"] == "x":
                problems.append(f"{location}: invalid status or X post stored outside x-refs")
                continue
            if not all(_web_link(entry[key]) for key in ("url", "evidence", "preview") if key in entry):
                problems.append(f"{location}: expected HTTPS source links")
                continue
            if entry["url"] in seen:
                problems.append(f"{location}: duplicate UI source {entry['url']}")
                continue
            seen.add(entry["url"])
            entries.append({**entry, "batch": path.stem})
    return entries, problems


def load_ui(root: Path, posts: Iterable[dict] | None = None) -> list[dict]:
    """List linked screens, with X posts drawn from their existing index."""
    entries, _ = _read_ui(root)
    creator_posts = load_posts(root) if posts is None else posts
    for post in creator_posts:
        if not isinstance(post, dict) or post.get("category") != "ui":
            continue
        entries.append({
            "id": post["id"],
            "title": post["note"],
            "url": post["url"],
            "creator": f"@{post['handle']}",
            "source": "x",
            "status": post.get("ui_status", "showcase"),
            "screens": post.get("screens", []),
            "batch": post.get("batch", ""),
            "date": post["date"],
            "media": post["media"],
            "preview": post.get("preview"),
        })
    return sorted(entries, key=lambda entry: entry["batch"], reverse=True)


def search_ui(
    entries: Iterable[dict],
    query: str = "",
    source: str = "",
    status: str = "",
    batch: str = "",
    limit: int = 20,
    offset: int = 0,
) -> list[dict]:
    found = []
    for entry in entries:
        if any(value and entry.get(key) != value for key, value in (
            ("source", source), ("status", status), ("batch", batch),
        )):
            continue
        text = " ".join(str(entry.get(key, "")) for key in ("title", "creator", "game", "note"))
        if _matches(query, f"{text} {' '.join(entry['screens'])}"):
            found.append(entry)
    start = max(offset, 0)
    return found[start : start + max(limit, 0)]


def check_records(root: Path) -> list[str]:
    """Report records that are incomplete, duplicated or point somewhere unexpected."""
    problems = []
    seen_games: dict[int, str] = {}
    for path in sorted((root / GAMES_DIR).glob("*/*/game.json")):
        name = path.relative_to(root).as_posix()
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            problems.append(f"{name}: unreadable ({error})")
            continue
        missing = [key for key in GAME_FIELDS if key not in record]
        if missing:
            problems.append(f"{name}: missing {', '.join(missing)}")
            continue
        if record["url"] != f"https://www.roblox.com/games/{record['place_id']}":
            problems.append(f"{name}: url does not match place_id")
        if record["universe_id"] in seen_games:
            problems.append(f"{name}: same game as {seen_games[record['universe_id']]}")
        seen_games[record["universe_id"]] = name
        if not (path.parent / "icon.jpg").is_file() and not list(path.parent.glob("thumb-*.jpg")):
            problems.append(f"{name}: no images beside the record")

    for path in sorted((root / POSTS_DIR).glob("*.jsonl")):
        name = path.relative_to(root).as_posix()
        seen: set[str] = set()
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                post = json.loads(line)
            except ValueError:
                problems.append(f"{name}:{number}: not JSON")
                continue
            missing = [key for key in POST_FIELDS if not post.get(key)]
            if missing:
                problems.append(f"{name}:{number}: missing {', '.join(missing)}")
                continue
            if post["url"] != f"https://x.com/{post['handle']}/status/{post['id']}":
                problems.append(f"{name}:{number}: url does not match handle and id")
            if "preview" in post and not post["preview"].startswith("https://pbs.twimg.com/"):
                problems.append(f"{name}:{number}: preview is not a picture on pbs.twimg.com")
            if post["category"] != path.stem:
                problems.append(f"{name}:{number}: category does not match the file")
            if post["id"] in seen:
                problems.append(f"{name}:{number}: duplicate post {post['id']}")
            seen.add(post["id"])
    _, ui_problems = _read_ui(root)
    return problems + ui_problems
