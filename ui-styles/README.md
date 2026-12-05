# UI captures

Roblox interfaces: shops, inventories, reward screens and HUDs.

## Screen references

The [UI update history](./catalog/) lists the references added in each batch.
Use the links there to browse the additions by source or search them locally.

| Source | What you can study |
| :--- | :--- |
| [Published games](./published-game-screens.md) | In-game captures and designer breakdowns of shipped Roblox experiences |
| [Concepts and case studies](./concepts-and-case-studies.md) | Creator portfolios showing complete UI systems, commissioned screens and prototypes |
| [Interface posts on X](../x-refs/ui.md) | Creator demos of menus, HUDs, motion and work in progress |

```bash
uv run --project tools roblox-refs ui inventory
uv run --project tools roblox-refs ui hud --status published
uv run --project tools roblox-refs ui --batch 2026-12-05-02 --limit 50
```

For a complete UI, start with a case study that includes several screens, then
compare its HUD, shop or inventory with an equivalent screen from a published
game. Open the linked images or clips before describing what to carry over.

## Folders

| Folder | What it shows |
| :--- | :--- |
| `120-community-shops/` | Shop grids and product cards |
| `121-community-inventories-trading/` | Inventory grids, item slots, trading |
| `122-community-menus-rewards/` | Reward, daily and menu panels |
| `123-community-huds/` | In-game HUD layouts |
| `124-community-fantasy-scifi/` | Themed full-screen sets |
| `130-real-game-guis/` | Captures from shipped games |

## How to read a capture

1. **Decide the screen type first.** A HUD, a modal and a shop grid have
   different density budgets.
2. **Find the spacing grid** and stay on it.
3. **Count the text sizes.** Three or four is normal.
4. **Name the colour roles**: background, surface, stroke, text, accent, danger.
5. **Look for states**: pressed, disabled, locked, cooldown.

## Turning it into Roblox UI

Lay out with `UIListLayout`, `UIGridLayout`, `UIPadding` and
`UIAspectRatioConstraint`. Test at 1920x1080, 1280x720, a phone aspect and with
gamepad selection visible.

## Rights

Interfaces belong to their games and authors. Inspiration only: do not copy
icons, fonts or logos.
