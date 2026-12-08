# Writing a mod page

One TOML file per mod in `content/mods/<slug>.toml`; `build.py` turns it into `mods/<slug>/`. Screenshot masters are in `shots/<slug>/<ID>.png`; the storyboard (`knowledge/website/tf3-screenshot-storyboard.md` in the game folder, §4) says what each shot shows and which callouts it was taken for.

Models: `bug-fix-crosswalk-queue.toml` (a live page, finished) and `industry-enhancements.toml` (sections, figures with pins).

## Top-level fields

| Field | |
|---|---|
| `modid`, `group`, `order`, `status`, `modio` | Keep as they are. `status` is `live` only once the mod is on mod.io. |
| `publish` | `true` builds the page on the public site. |
| `card` | One line for the landing page card (what the mod gives you). |
| `card_image` | Optional `site/<file>` for the card. |
| `lead` | Two or three sentences under the title: the problem and what the mod adds. |
| `description` | Meta description: "<Name> for Transport Fever 3: …" in one sentence. |
| `hero`, `hero_alt` | Optional shot beside the lead (a wide, striking one). |
| `intro` | Optional paragraphs after the head. |
| `compat` | Compatibility: mods it works with or shares windows with. |
| `issues` | Optional list of known issues. |
| `features` | Optional order of feature keys; default: the settings in `mods/<slug>.json` minus `logging`. Every key is a setting key there (or has its own `title`). |
| `[[section]]` | Optional groups: `title`, `features = [...]`; together they must list every feature once. |

**No `version` or `[[change]]` here** (`build.py` refuses them): the page's version and Changes section come from the mod's changelog in the game folder (`knowledge/mods/changelogs/<modid>.md`, rules in `knowledge/mods/conventions.md` §8b) through `sync_mods.py`. Changes is the page's first section, under the head: **Upcoming** (the changelog's Unreleased lines players see, dashed blue edge, "not on mod.io yet"), the latest version's lines marked with the On mod.io badge (solid green edge), earlier versions in a box that opens; another mod a line names is a Markdown link to its mod.io page (written so in the changelog); a line's leading setting name links to that feature's section (a feature titled as the name, else a `[[section]]` of that name, else the setting's first feature). A full sync also copies the mod folder's settings, which may include features not released yet: run it when the page is updated for a release; `sync_mods.py --releases-only` refreshes only the version, Changes and Upcoming: run it whenever a mod's Unreleased lines change.

## A feature: `[feature.<key>]`

| Field | |
|---|---|
| `where` | Keys of the windows it shows in: `line-manager`, `line-window`, `station-window`, `industry-window`, `town-window`, `warehouse-window`, `vehicle-window`, `vehicle-store`, `statistics`, `subsidies`, `notifications`, `game-bar`, `mod-buttons`, `laying-track`, `bulldoze`, `background`. |
| `why` | The problem in the game, from the player's side. One short paragraph (two at most). |
| `what` | What the feature does. Defaults to the setting's tooltip; write it when the tooltip is too terse. |
| `how` | Optional numbered steps, when it isn't obvious where to click. |
| `good` | Optional "Good to know" bullets: limits, rules of thumb, what stays as it was. |
| `also` | Optional: where else it shows. |
| `title`, `short`, `anchor` | Defaults from the setting's name and `what`; rarely needed. |
| `setting` | When several parts of the page share one setting: the setting's key (the feature then needs its own `title`, and the top-level `features` list names every part). Cargo Enhancements' filter row works this way. |

Text takes `code`, **bold**, [text](url) and `[text](mod:<slug>#anchor)` links. Triple-quoted strings for paragraphs; a blank line starts a new paragraph.

## Figures: `[[feature.<key>.figure]]`

```toml
[[feature.stocksCard.figure]]
shot = "WE-02"
alt = "What the image shows, for screen readers"
caption = "One or two sentences: which save, what to look at."
pins = [
  { n = 1, x = 30.5, y = 18, text = "What this part shows and what it means." },
]

# before / after: two shots of one save, the game alone vs with the mod
[[feature.recipeFigures.figure]]
caption = "…"
[feature.recipeFigures.figure.before]
shot = "IE-01-stock"
alt = "…"
pins = [ … ]
[feature.recipeFigures.figure.after]
shot = "IE-01"
alt = "…"
pins = [ … ]
```

- **No boxes or dimming** (user, 2026-11-25: the yellow outlines on a few figures weren't consistent with the rest): point at things with pins only. `build.py` still reads `boxes` / `dim`, but no page uses them.
- **Pins** sit **beside** the thing they explain, never on it (user, 2026-11-25): just next to the button, icon, label, header or figure, in free space (empty background, padding, a blank part of the row), so the reader sees the whole target. `x` / `y` in % of the image (0–100, decimals fine), numbered from 1 in reading order, 1–5 per image. To read positions, write a gridded copy and look at it:
  `python -I src/tf3/grid_preview.py <slug>/<ID> [<slug>/<ID> …] --out <scratch dir>` (labels every 10 %, faint lines every 5 %).
  To check them, draw them as the site shows them: `python -I src/tf3/pin_preview.py <slug> [<slug> …] --out <scratch dir> [--grid]` (`site` for `site.toml`): each figure at its display size with 28 px pins, plus each figure's place in the TOML and its pins.
- **Pin text**: one sentence, at most two; say what is there and what it tells the player ("Next Full: the cargo to act on first, here Grain in 41 days.").
- **Layout is automatic, the same for every figure:** the caption and the legend sit beside the image, so a pin can be looked up without scrolling; an image 3× wider than tall or more and wider than 776 px (a table band) keeps the full width with the legend straight under it in columns; where the box is narrow (phones, the landing page's panes) they stack. No image is shown taller than the browser window (minus the header), so a tall window shot shows whole beside its legend; a click opens it full size. Before / after shots share one place on the page with a switch above them (the shared caption first): a stock pair opens on "UI with Mod", a pair of two views with the mod on its first view; without JavaScript they stack.
- Use a before / after pair only where the game itself shows the figure differently; the `-stock` shots exist for that. Labels default to "Stock Game UI" and "UI with Mod", shown as a grey and a blue tag with a matching stripe and outline; the stock shot's pins are muted grey, the mod's stay yellow. Give `before_label` / `after_label` only for two views with the mod (e.g. "All cargos" / "Meat"): such a pair gets neutral tags.
- Every `shot` must exist (no `pending` on a published page). Not every shot has to be used: pick the ones that explain the feature best; a feature without a fitting shot keeps only its text.

## Style

- Plain, short sentences in present tense, addressed to the player ("your lines"). No marketing words ("powerful", "seamless", "ultimate"), no exclamation marks.
- British spelling, as the game: colour, kerb, centre, travelled.
- The game's own names, capitalised as in the game: Line Manager, Production card, Boosters card, statistics window's Industries tab, Mod Hub.
- Figures and claims come from the mod's settings snapshot (`mods/<slug>.json`: description and tooltips) and its doc (`knowledge/mods/<modid>.md` in the game folder). Don't promise what the doc marks untested or ❓ unless the snapshot says so too.
- No internal names: no script, recipe or API names, version histories, test notes or save names beyond what a caption needs.
- Say what the player sees and can do, not how the mod was built (user, 2026-11-26): no column widths or room made, how a box keeps its size, how often or in what slices checks run, or how the mod works a figure out. Keep such a point only when the player notices it, said from their side: "the figures can take a moment to appear", "a name too long for its column is cut, with the full name on hover".

## Check

`python src/tf3/build.py --drafts --out <scratch dir>` must end without errors. `build-preview/` (`--drafts` without `--out`) is the local preview on port 8792.

A new part of a feature (a button, a box tab, a mark, a new screen) also goes into the landing page's **Find it in the game** views in `site.toml` (`[[window]]` / `[[window.view]]`, several figures per view as `[[window.view.figure]]`): a pin, a pin text that still covers it, or a tab. The build only warns about a setting no view pins, not about a new part of one that is pinned (tf3-mods conventions §8b, step 3).

## Publish

The Pages workflow uploads `site/` as committed; it doesn't build. After changing a TOML or a shot, run `python src/tf3/build.py` (no flags: writes `site/`) and commit `site/` with the sources, or the live pages keep the old text and images.

## A research page: `content/research/<slug>.toml`

Built at `research/<slug>/` by `build.py` (`research_page`): `title`, `lead`, `description`, `status` (e.g. "Ongoing"), `updated` (date shown under the lead), `publish` (`false`: only in `--drafts` builds, and its landing card waits too), and `[[section]]`s as on the install / troubleshooting pages (`title`, `id`, `text`, `points`, `steps`, `after`) with figures as `[[section.figure]]` blocks (pins, before / after) from `shots/research-<slug>/`. A `[[research]]` card in `site.toml` with `page = "<slug>"` links to it. An ongoing investigation's page is updated in the same turn as each new finding, test or correction, `updated` moved with it (user, 2026-11-30). Same style as mod pages: what a player sees first, the modders' details in their own section.

## The Game builds page: `content/builds.toml`

Built at `builds/` by `build.py` (`builds_page`); `publish = false` keeps it (and its "Game builds" nav link) to `--drafts` builds. Every Transport Fever 3 build, newest first, as `[[build]]` (`id`, `number`, `date`, `branch` = `stable` | `preview`, `summary`, `none` for a build with nothing to list, `modding` = script changes for modders) with:
- `[[build.change]]`: a game change that touches a mod feature: `kind` (`replaced`: the game does it now, the feature removed; `overlap`; `update`: needs a mod update; `related`), `mod` + `feature` (a setting key) or `feature_name` (a feature that's gone), or `links = [{ mod, feature }, …]`; `game` (the change in our words: don't quote the release notes), `text`, `answer`, and `[[build.change.figure]]` blocks as on mod pages. Shots are `shots/builds/GB-<build>-<n>.png`; a shot from another page is `<folder>/<id>`. A pair of the mod's feature and the game's new one takes `before_label` / `after_label`.
- `[[build.bug]]`: a game bug a mod works around, on this build: `bug`, `mod` (+ `feature` for an enhancement that corrects a game bug), `state` (`still` | `fixed` | `unchecked`), `text`. A row whose mod has no page (`mod_name` gives its name) shows only in the preview.

The source is the build check in `knowledge/modding-overview.md` §1 of the tf3-mods repo; a new build gets its entry in the same turn as its check.
