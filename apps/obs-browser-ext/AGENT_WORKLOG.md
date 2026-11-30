# Agent Worklog — obs-browser-ext

## 2026-11-27

### Done
- Initialized standalone app directory `apps/obs-browser-ext/`.
- Built Safari-first MV3 extension using the `shared/` + `safari/` multi-browser architecture (matching `apps/freedium-browser-ext/` so `chrome-based/` and `firefox/` targets can be added later with only a `manifest.json`).
- Implemented:
  - `shared/src/markdown.js`: Filename sanitizer, YAML frontmatter formatter, X post Markdown builder, and web clip Markdown builder.
  - `shared/src/obsidian.js`: `obsidian://new` URI builder (with safe-length check) and optional Obsidian Local REST API client (`PUT /vault/<path>.md`).
  - `shared/src/extractor.js`: Injected DOM extractor handling both X posts (text, author, quote, `name=orig` images) and general web pages (selection or main article DOM-to-Markdown).
  - `shared/src/background.js`: Service worker handling context menu ("Clip to Obsidian") and Obsidian delivery.
  - `shared/src/popup.{html,css,js}` & `shared/src/options.{html,js}`: Live Markdown preview/editor, Copy MD button, folder/tag controls, and URI/REST settings.
  - `safari/manifest.json`: MV3 manifest targeting Safari 16.4+.
  - `scripts/sync.js`, `scripts/safari-xcode.sh`, `scripts/make-icons.py`, and `package.json`.
- Generated PNG icons (`16`, `32`, `48`, `128`), synced `shared/` into `safari/`, and validated `safari/manifest.json` and `package.json`.
- Removed unsupported Safari manifest keys (`background.type` and `options_ui.open_in_tab`) and converted `background.js` (via `importScripts`), helper modules, popup, and options to classic scripts so Safari loads the service worker cleanly without converter warnings.

### Status
- Safari MV3 source and icons are built and synced into `safari/`.
- `safari-xcode/` wrapper app has not been generated yet (run `./scripts/safari-xcode.sh` with Xcode installed).

### Next Steps
- Run `./scripts/safari-xcode.sh`, build in Xcode, and test in Safari against X posts and general web pages.
- Add `chrome-based/manifest.json` and `firefox/manifest.json` when ready to expand beyond Safari.
