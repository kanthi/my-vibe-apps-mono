# Agent Worklog — x-browser-ext

## 2026-11-27

### Done
- Initialized standalone app directory `apps/x-browser-ext/`.
- Built Safari-first MV3 extension using the `shared/` + `safari/` multi-browser architecture (matching `apps/freedium-browser-ext/` so `chrome-based/` and `firefox/` targets can be added later with only a `manifest.json`).
- Implemented:
  - `shared/src/media.js`: X image URL normalization (`name=orig`), deduplication, tag parsing, and Eagle single/batch payload builders.
  - `shared/src/eagle.js`: Local Eagle HTTP API client (`getAppInfo`, `listFolders`, `addFromURL`, `addFromURLs`).
  - `shared/src/content.js`: X post DOM extractor (single and multi-image posts, quoted-tweet separation) and optional inline `Eagle` / `Eagle (N)` action-bar button.
  - `shared/src/background.js`: Service worker handling context menu ("Save image to Eagle"), Eagle API calls, and badge feedback.
  - `shared/src/popup.{html,css,js}` & `shared/src/options.{html,js}`: Image thumbnail selector, live Eagle folder picker, tags, and connection test.
  - `safari/manifest.json`: MV3 manifest targeting Safari 16.4+.
  - `scripts/sync.js`, `scripts/safari-xcode.sh`, `scripts/make-icons.py`, and `package.json`.
- Generated PNG icons (`16`, `32`, `48`, `128`), synced `shared/` into `safari/`, and validated `safari/manifest.json` and `package.json`.
- Removed unsupported Safari manifest keys (`background.type` and `options_ui.open_in_tab`) and converted `background.js` (via `importScripts`), helper modules, popup, and options to classic scripts so Safari loads the service worker cleanly without converter warnings.
- Updated `scripts/safari-xcode.sh` to sync, convert (with `--bundle-identifier com.kanthi.X-to-Eagle` matching the host app bundle ID so `ValidateEmbeddedBinary` succeeds), build `X to Eagle.app` via `xcodebuild`, register the `.appex` via `pluginkit -a`, and launch the wrapper app automatically so Safari discovers the extension.

### Status
- Safari MV3 source and icons are built and synced into `safari/`.
- `safari-xcode/` wrapper app has not been generated yet (run `./scripts/safari-xcode.sh` with Xcode installed).

### Next Steps
- Run `./scripts/safari-xcode.sh`, build in Xcode, and test in Safari against live X posts and the Eagle app on macOS.
- Add `chrome-based/manifest.json` and `firefox/manifest.json` when ready to expand beyond Safari.

## 2026-11-28

### Done
- Ran `./scripts/safari-xcode.sh` after the user reported that X to Eagle did not appear in Safari's Extensions list.
- The Safari Web Extension converter and Xcode build both succeeded; the script registered and launched `X to Eagle.app`.
- Confirmed `pluginkit` now lists `com.kanthi.X-to-Eagle.Extension`.

### Status
- The wrapper app and extension are built and registered on this Mac. Safari may still require enabling unsigned extensions in Develop settings and enabling X to Eagle under Safari Settings → Extensions.

### Next Steps
- User should check Safari Settings → Extensions after the launched wrapper app registers. If it remains absent, inspect Safari diagnostics and signing/registration state.
