# UI catalog updates

Use this page to see every reference added in each update. The catalog links to
source media and credited projects.

| Update | References added | What changed |
| :--- | ---: | :--- |
| [2026-12-05-02](./2026-12-05-02.md) | 513 | Published screens, gameplay timestamps, creator case studies, DevForum showcases and X posts |
| 2026-12-05-01 | 66 | [Published-game index](../published-game-screens.md), [designer projects](../concepts-and-case-studies.md) and [25 X posts in the original commit](https://github.com/andrear9/roblox-ai/commit/6ab3cb6e4891c73a5a94ddf41f095d23513ac8e0) |

From the repository root, search one update with the command line. In Claude,
use the `search_ui` MCP tool with the same batch ID.

```bash
uv run --project tools roblox-refs ui --batch 2026-12-05-02 --limit 50
uv run --project tools roblox-refs ui hud --batch 2026-12-05-02 --status published
uv run --project tools roblox-refs ui --batch 2026-12-05-02 --source x
```

The `--json` option returns source URLs, attribution and screen labels.
