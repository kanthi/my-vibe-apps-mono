# Ekagra (formerly Focus) — agent work log

## 2026-11-21 (night, last) — Demo video, Apple platform and security pass

### Demo video (`demo/`)
- `ekagra-demo.mp4`: 24 s at 1080p, built like Khoop's promo. The sequence:
  1. Logo.
  2. A Mac display with the panel, zooming into it, and the right-click menu.
  3. The heads-up card, then the full-screen break.
  4. A rail of the nine themes.
  5. Settings, Look and Shortcuts.
  6. Logo outro.
- `scene.html` holds the `render(t)` timeline, `render.mjs` drives headless Chrome into ffmpeg, and `prepare-assets.py` crops VM shots into `assets/` (about 2 MB). See the README there.

### Apple guidelines pass (see `docs/release.md`)
- Universal binary (arm64 + x86_64), with min OS 14.0 in both the Info.plist and Package.swift.
- **SDK stamp:** SwiftPM wrote the SDK version as 14.0, which put the app in compatibility mode on macOS 26+ (no Liquid Glass Settings or menus). `bundle.sh` now stamps the real SDK with `vtool -set-build-version`. Verified in the VM: the Settings tab bar, form and menu are now in the current style.
  - With the new SDK, the system menu no longer shows its SF Symbols. The code is unchanged, so this is the OS deciding. Left as is.
- App Sandbox and Hardened Runtime:
  - `Resources/Ekagra.entitlements` (sandbox only, ad-hoc) and `Ekagra-Distribution.entitlements` (adds CloudKit, network client and aps-environment, for a Developer ID or App Store team).
  - `bundle.sh` checks the result with `codesign --verify --strict`.
- Privacy manifest `Resources/PrivacyInfo.xcprivacy`: no tracking, no data collected, UserDefaults CA92.1.
- Info.plist keys added: InfoDictionaryVersion, DevelopmentRegion, SupportedPlatforms, LSApplicationCategoryType (productivity), NSPrincipalClass, ITSAppUsesNonExemptEncryption=false, automatic graphics switching, and the copyright line.
- **Test hooks:** `ekagra://` commands and `EKAGRA_*` env only work with `EKAGRA_TEST_HOOKS=1` (`TestHooks` in the new `System.swift`). `deploy.sh` and `suite.sh` pass it.
  - `EKAGRA_SUPPORT_DIR` is now a folder name inside the container's Application Support.
  - `deploy.sh` also wipes that test folder inside the container.
- **Open at login:** `LoginItem` uses `SMAppService.mainApp`, off by default. It's in custom Settings → Menu bar and native General → Menu bar, with a button to open Login Items when approval is needed.
- `scripts/notarize.sh`: notarytool submit, staple, spctl, zip. `bundle.sh` takes `SIGN_IDENTITY`, `PROFILE`, `VERSION` and `BUILD`.
- Already fine, so unchanged:
  - Notifications ask for permission in context.
  - Hot keys need no Accessibility permission.
  - Reduce Transparency is handled in `ThemeCard`.
  - macOS 26 APIs sit behind `#available`.

### Status
- `swift build` is clean, 25 tests pass, and `bundle.sh` builds universal and passes strict verify.
- VM (macOS 27), run `compliance-211943`:
  - It runs sandboxed: the data folder is in `~/Library/Containers/com.king.ekagra`, and no sandbox denials were logged.
  - On a normal launch it ignores `ekagra://quit`.
  - Apple Glass Settings, menu and panel all render.
- `keys-211130`: global shortcuts work (`meta` = Option over VNC).
- Not verified:
  - macOS 14 and 15: needs a tart image download.
  - The Intel slice: no Rosetta in the VM; installing it needs a download and accepting the license.
  - The Open at login toggle by hand.
  - Developer ID, notarization and CloudKit production: need a paid team.
- Nothing committed. The VM `ekagra-test` is still running.

## 2026-11-21 (night, latest) — Nine themes built, Settings to switch them, global shortcuts

### What was done
- All nine themes from `design/themes.html` are built: Aurora Glass, Apple Glass, Ghatika, Usha, Ink, Midnight, Forest, Instrument and High Contrast. Each works in light and dark, except Midnight, which is always dark.
- Code:
  - `EkagraCore/Settings.swift`: `ThemeID`, `AppearanceChoice`, `TimerStyle`, `ShortcutAction`, `KeyCombo`. Settings decode leniently, so old saved settings still load.
  - `Theme.swift`: `Theme` tokens, `LookStore`, `ThemeRoot`.
  - `Components.swift`: shared controls; replaces the deleted `Aurora.swift`.
  - `TimerGraphic.swift`: nine timer styles drawn with `Canvas`, plus the week chart.
- Apple Glass uses the real system pieces: `glassEffect` and `.glassProminent` buttons on macOS 26 and later, a real `NSMenu` with SF Symbols, a tabbed `NSTabViewController` Settings window (General, Look, Shortcuts, iCloud), and a Swift Charts History. On 14–15 it falls back to materials.
- Settings → Look: a theme swatch grid, Appearance (Follow system, Light, Dark) and Timer style (theme default or any of the nine).
- Fonts are all built into macOS: Baskerville (Ghatika), New York (Usha), Charter (Forest) and SF Mono (Ink, Instrument).
- Global shortcuts (`HotKeys.swift`):
  - They use Carbon `RegisterEventHotKey`, so no Accessibility permission is needed.
  - Defaults: ⌃⌥Space start/pause, ⌃⌥E panel, ⌃⌥S skip. "+5 min" has none.
  - A recorder in both Settings windows: Esc cancels, Delete clears, and hot keys are suspended while it records.
  - A combo another app already owns is flagged.
- Instrument dial: the clock is smaller (0.5×) so it no longer overlaps the tick marks.
- Test links added: `ekagra://theme/<id>`, `appearance/<x>`, `timer/<style|default>`. New script `scripts/tart/themes.sh`.
- Docs: product.md has the Look and Keyboard shortcuts sections, and the README covers themes and the keys test.

### Status
- `swift build` is clean. 25 tests pass.
- VM runs:
  - `themes-20261121-205538`: all nine themes in both modes across every surface look right. The app stayed alive at about 8.5% CPU and 142 MB.
  - `keys-211130`, with Finder in front: ⌃⌥Space started the timer, ⌃⌥E opened the panel, ⌃⌥Space paused it. Both Settings windows show the shortcuts.
- VNC gotcha: `alt` arrives as Command, so it opened the emoji picker. Use `meta` for Option.
- Not verified:
  - recording a new shortcut by hand
  - Reduce Transparency and Increase Contrast
  - multiple displays
  - macOS 14–15 fallbacks (the VM runs macOS 27)
- Nothing committed.

### Next
- Demo video (like Khoop's) in `demo/`, then an audit against Apple's macOS guidelines (versions, security, permissions).

## 2026-11-21 (late night) — Theme mockups

The user asked for more themes and an "Apple Glass" theme built purely from Apple's official macOS UI resources.

### What was done
- New `design/themes.html`: one page with Light/Dark and Focus/Break switches, a live clock, a gallery of all themes, and a detail view of the chosen theme. The detail view shows the panel, the right-click menu and the heads-up card on a fake desktop, then the full-screen break, Settings and History.
- Published as a private artifact: https://claude.ai/artifact/NtyAskbZXEPbDyuX15Ae15
- Nine themes. Each is a set of colour variables plus a timer style:

| Theme | Timer style |
|---|---|
| Aurora Glass | dots (current look) |
| Apple Glass | ring |
| Ghatika | water bowl with 24 rim marks |
| Usha | rising sun |
| Ink | bar |
| Midnight | dim dots (always dark) |
| Forest | leaves |
| Instrument | lume dial |
| High Contrast | blocks |

- Apple Glass uses only system pieces:
  - Material: Liquid Glass (`NSGlassEffectView` / SwiftUI `glassEffect`) on macOS 26; the `NSVisualEffectView` popover material on macOS 14–15.
  - Colour: system accent for controls, system orange for focus and mint for breaks.
  - Type and icons: SF Pro and SF Symbols.
  - Menus and windows: a real `NSMenu`, a toolbar-tab Settings window with a grouped form, and a Swift Charts history.
- Suggested first set: Aurora Glass (default), Apple Glass, Ghatika, Ink.
- Settings mockup adds a "Look" group with theme, appearance (follow system / light / dark), timer style and sounds.
- Checked in the built-in browser via the local `ekagra-design` server: light and dark, with no console errors.

### Next
- The user picks the themes. Then build a `Theme` model in Swift: move the palette, materials and timer style out of `Aurora.swift`, and add the Look settings and the timer renderers. Verify in the tart VM.
- Nothing committed.

## 2026-11-21 (night) — Renamed Focus → Ekagra, moved to apps/ekagra

The user chose the name **Ekagra** (Sanskrit: one-pointed focus) instead of Kairos. The old name clashed with macOS Focus modes. The plan is for the app to get its own repository after product and design freeze.

### What changed
- Folder: `git mv apps/focus apps/ekagra`. The old folder is gone. Deleted the stale `.build/` and `build/` outputs.
- Targets:
  - `Sources/Focus` → `Sources/Ekagra`
  - `Sources/FocusCore` → `Sources/EkagraCore`
  - `Tests/FocusCoreTests` → `Tests/EkagraCoreTests`
  - `Package.swift` updated; product and executable are named `Ekagra`.
- App-name strings:
  - The `FocusSettings` type is now `EkagraSettings`.
  - Bundle ID `com.king.ekagra`; URL scheme `ekagra://`; iCloud container `iCloud.com.king.ekagra`.
  - Test env vars `EKAGRA_*`; Application Support folder `Ekagra`; UserDefaults key `ekagra.settings.v1`.
  - "Ekagra Settings", "Quit Ekagra", the menu-bar accessibility label, "no Ekagra account".
- Words that mean the focus interval itself stay as they are: "Focus · 1 of 4", "Focus done", `FocusEntry`, `FocusRecord` and `CompletedFocus`.
- Scripts:
  - `bundle.sh` builds `build/Ekagra.app`.
  - The tart scripts use the VM `ekagra-test` (renamed with `tart rename focus-test ekagra-test`), `~/EkagraTest` inside the VM, and `EKAGRA_VM` / `EKAGRA_IPSW`.
- Other files:
  - Icon SVG `aria-label`s and the title and menu text in the Aurora mockup.
  - `make_icons.py` paths.
  - Root `.claude/launch.json` config is now `ekagra-design`.
  - Root README catalog row.
  - App README and `docs/product.md` now include the name, its meaning, the pronunciation and the future-repo note.
- Older entries below still say Focus / `apps/focus`; they are history.

### Status
- `swift test` passes 16/16. `build/Ekagra.app` is built and ad-hoc signed; `codesign -v` is OK. Not launched on the host.
- Nothing committed. Git will show the move as a rename once the files are staged.
- The VM may still have a leftover `~/FocusTest` folder from earlier runs. It is harmless; remove it next time the VM is up.
- The `design/mockups.html` Soft Frost / Instrument mockups and old icon studies are kept as design history.

## 2026-11-21 (19:51) — Release build

- `swift test` passes 16/16.
- `scripts/bundle.sh` produced `build/Focus.app` (arm64 release, ad-hoc signed, 2.8 MB); `codesign -v` passes.
- The app was not launched on the host. To run it, use the tart VM: `scripts/tart/up.sh --window` then `scripts/tart/deploy.sh`.
- Nothing committed.

## 2026-11-21 (evening) — Aurora Glass built, following the system appearance

The user chose "Glass, follow system": Glass light in Light Mode, Glass dark in Dark Mode. This replaces the earlier Navy, dark-only build.

### What was done
- `Aurora.swift`:
  - New `AuroraRoot` reads the system colour scheme into `\.glassDark`, then renders its content in the dark scheme (light-on-glass).
  - Every hosted root uses it: `FloatingPanel`, the heads-up card, the break overlay and the windows.
  - `auroraCard` draws: behind-window blur (`.fullScreenUI` with the aqua appearance for light, `.hudWindow` with darkAqua for dark), a navy tint (34% light / 46% dark), a white sheen, the glow and the rim. It has a new `shadow:` parameter.
  - `FrostTile`, `Pill`, the glass buttons and `Well` take lighter or darker values from `glassDark`.
  - New `.glassText()` adds a soft shadow under large type in Glass light.
- `main.swift` no longer forces the dark appearance.
- `Palette`: `muted` and `dim` are now white-based, so they work on both glasses.
- Settings and History windows are transparent (`isOpaque = false`, clear background). Each whole window is one glass card (radius 24, no inner shadow).
- The full-screen break uses the real blurred desktop plus a navy tint (18% light / 34% dark) instead of `AuroraBackdrop`. `AuroraBackdrop` is now unused but kept.
- `docs/product.md` Look section and the README platform line are rewritten for Aurora Glass.

### Status
- `swift build` passes and `swift test` passes 16/16.
- The VM suite ran in Light and Dark Mode. Checked: panel, menu, Settings, History, heads-up, and break waiting / running / over.
- Verified the earlier fixes:
  - the panel shadow has no hard edge (pixel check);
  - the break tiles are normal height.
- Raised the light tint from 26% to 34% after a close look; the panel was rechecked in the VM.
- The VM is stopped. Nothing committed.

### Still not verified
- Mouse and keyboard on the custom drop-down (arrows, Return, Esc, ⌘Q).
- Switching appearance while a window is open: the mode should flip live.
- Reduce Transparency.
- Multiple displays.

## 2026-11-21 (night, later) — Glass version of the Aurora mockup

The user asked for another version of the design with a glass background.

### What was done
- `design/mockups-aurora.html` now has a Navy / Glass switch at the top. The page opens on Glass.
- Glass uses clear frosted cards over a desktop wallpaper: a light white tint, 36 px blur, a bright rim and a soft text shadow. The tiles are lighter. The full-screen break blurs the desktop instead of drawing the aurora backdrop.
- A compare box lists the trade-offs: Glass picks up the wallpaper's colours, but legibility depends on the wallpaper.
- Republished to the same Artifact: https://claude.ai/artifact/FfZM1Fj3atKkdicAXBE7yo
- Checked the panel section at 1280 px in the browser pane.

- Added a third option, **Glass dark**: the same frosted glass with a dark tint (about 46% navy), shown over a night wallpaper. The switch now offers Navy / Glass light / Glass dark. Fixed the primary button losing its white fill in Glass dark. Republished; checked the panel and break sections in Glass dark at 1280 px.
- A possible plan noted on the page: follow the system appearance, using Glass light in Light Mode and Glass dark in Dark Mode.

### Decision pending
Navy (already built in the app), Glass light, Glass dark, or Glass following the system appearance. If Glass: in `Aurora.swift`, `auroraCard` gets a lighter tint over the behind-window blur, `FrostTile` gets lighter blobs, and the break screen drops `AuroraBackdrop` for the plain blurred desktop.

## 2026-11-21 (late night, last) — Aurora restyle built (dark only), paused mid-check

The user chose Aurora, dark only. Defaults I picked: a custom glass drop-down (the user wanted the drop-down in this look too), coral for focus, cyan for breaks.

### What was done
- `Sources/Focus/Aurora.swift` replaces `Glass.swift`. It holds:
  - `auroraCard` (navy glass with an inner glow, behind-window blur; solid navy when Reduce Transparency is on)
  - `DotField` and `DotCount`
  - `FrostTile` and `TileText`
  - `Num` (dimmed seconds and units)
  - `Pill`
  - `AuroraButtonStyle`
  - `AuroraSwitch`, `ChipPicker`, `DotStepper`
  - `AuroraBackdrop`, `Well` and `WellRow`
- `Palette` now holds the Aurora colours. The break accent is cyan.
- `main.swift` forces the dark appearance for the whole app.
- Restyled surfaces:
  - Panel: pill, label, 64 pt clock, dot field, Today/Next tiles, white primary button.
  - Right-click: a custom glass `MenuView` in a `FloatingPanel` replaces the `NSMenu`. Arrows, Return, Esc and the ⌘P/Y/,/Q shortcuts work.
  - Heads-up card.
  - Full-screen break: aurora backdrop, card with state-specific tiles. Other displays show the time only.
  - Settings: dot steppers, chip pickers, glass switches in wells.
  - History: dot-matrix week chart, trend pill against last week. `AppModel` now loads 14 days.
- Fixes after the first VM screenshots:
  - The shadow was clipped by the window edge. Panels now have 36 pt padding, a tighter shadow and adjusted anchor offsets.
  - Break-screen tiles stretched tall; they now have a maximum height.

### Status
- `swift build` passes and `swift test` passes 16/16.
- The first VM suite run showed every surface in the new look.
- The second suite run, after the shadow and tile fixes, was interrupted by the user. Those two fixes are built but **not verified in the VM**.
- The custom drop-down's keyboard handling was not tested by hand.
- The VM is stopped. The `focus-design` preview server is stopped. Nothing committed.

### Next steps
1. `scripts/tart/up.sh`, then `scripts/tart/suite.sh`. Check the panel edge (no hard shadow step) and the break tiles (normal height).
2. Mouse and keyboard test of the glass drop-down: arrows, Return, Esc, ⌘Q, and the click-outside close.
3. Update `docs/product.md` (Look section) and the README platform line for Aurora.

## 2026-11-21 (late night, later) — "Aurora" restyle mockup (decision pending)

The user shared a new reference: a dark navy glass card lit from inside, a dot field, frosted tiles with blue, rose and lilac light, and numbers with dimmed cents. They want every window, the drop-down included, in this style, and asked for a mockup before any code changes.

### What was done
- `design/mockups-aurora.html` mocks every surface in this look:
  - panel (focus/break switch and a live 30× clock)
  - custom glass drop-down
  - heads-up card with 10 countdown dots
  - full-screen break
  - Settings: dot-step sliders, glass switches
  - History: a dot-matrix week chart
- The dot field is the timer: lit columns are the time left. Seconds and units are dimmed like the reference's cents. Focus glows coral and breaks glow cyan.
- Published as a private Artifact: https://claude.ai/artifact/FfZM1Fj3atKkdicAXBE7yo
- Added `/.claude/launch.json` at the repo root, with a `focus-design` static server for the design pages (python http.server on 127.0.0.1:8765). The browser pane needs it to render blur effects.
- Checked at 1280 px in the browser pane: the panel section renders correctly. The other sections were not reviewed one by one.

### Decisions waiting on the user
1. Dark only (recommended), or a light version too?
2. Custom glass drop-down, or keep the native menu? Custom means rebuilding keyboard navigation and VoiceOver.
3. Keep coral for focus and cyan for breaks, or use the reference's blue-and-red throughout?

### Build notes if chosen
- Replaces the system Liquid Glass styling with custom drawing.
- Settings and History become custom SwiftUI cards instead of native forms.
- With Reduce Transparency on, fall back to solid navy.

## 2026-11-21 (late night) — Hands-on test in the VM with the mouse

The user asked for the app to be tested. Everything was driven by real VNC mouse clicks and keys in the `focus-test` VM, at 2 s per minute. Nothing ran on the host.

### Passed
- **Panel:**
  - opens from a left click on the status item
  - typing a label works
  - Start, Pause and Resume work; the paused glyph shows
  - clicking outside closes it
  - the gear opens Settings
- **Right-click menu:**
  - shows the status line and the label
  - +5 min adds the delay, and the menu then shows "(1 left)"
  - Settings… opens Settings
  - Quit Focus quits
- **Full-screen break:**
  - appears with the label in the text
  - Esc hides it, the menu bar shows "Break", and the panel offers Start break
  - Start break from the panel brings back the running screen
  - End break early leads to "Break's over", with round 2 next
  - Start focus starts round 2
- **Notification mode:**
  - selected in Settings with the mouse
  - no full screen appears
  - the permission prompt shows the app icon (allowed inside the VM)
  - "Focus done" notification with the label
  - the "Break's over" notification's Start focus action starts focus
- **Auto-start, both options on:**
  - the break starts by itself
  - "Focus starts in 3 seconds" with Cancel
  - focus resumes and the screen clears
- **Persistence:** after Quit and relaunch, the history (Today 2 focus) and the Notification setting are kept. The running timer resets, as the spec says.

### Fixed during the test
- Stale notifications: "Focus done" stayed in Notification Center after the break, and its Skip / +5 min actions would have acted on the next focus.
  - `Notifier` now removes delivered notifications once their moment has passed.
  - It also ignores actions from stale notifications.
  - Verified: Notification Center was empty after relaunch.
- Settings copy: the auto-start subtitles said "Off: …" even while the toggle was on. They now say "When off, …".

### Still not verified
- iCloud sync (needs a signed build)
- multiple displays
- real sleep/wake
- the Space-bar shortcut in the panel
- the heads-up card's +5 min / Skip buttons clicked with the mouse (they only showed during timed runs)

### VM window
- `scripts/tart/up.sh --window` boots the VM in a window on the host for hands-on use. Focus still runs only inside the VM. The VM was left running that way with Focus at real speed and its settings reset to defaults. Stop it with `scripts/tart/down.sh`.

### Small observations, not fixed
- The menu-bar time and the panel time can differ by one second for a moment, because they refresh on different ticks.
- An open panel covers notification banners, since it sits at status-bar level.
- vncdotool types capitals in lower case. This is a test-tool quirk, not an app bug.

## 2026-11-21 (night) — First app build, tested in a tart VM

**Rule from the user: never launch Focus on the host Mac.** Build on the host; run and test only inside a tart macOS VM (`scripts/tart/`). This is also saved in Claude's memory.

### What was done
- SwiftPM package (swift-tools 6.0, Swift 5 language mode, macOS 14+):
  - `FocusCore` holds the engine:
    - phases, rounds and long breaks
    - heads-up at 10 s
    - +5 min at most twice in a row, reset when a break is taken or skipped
    - skipping, ending a break early, sleep-safe end dates
  - `Focus` is the app.
  - 16 XCTest tests pass.
- App surfaces, following the mockups:
  - Menu-bar glyph and time.
  - Left click opens the glass panel (dial, label, Start/Pause, Skip, Today line).
  - Right click opens the native menu.
  - The heads-up card closes itself after 3 s.
  - The full-screen break runs on every display, with Waiting / Running / Over states and Esc to hide.
  - Auto-start for breaks and for focus (the focus start has a 5 s cancellable countdown).
  - A Notification alert mode with action buttons.
  - Settings and History are native grouped forms.
  - SwiftData history uses CloudKit only when the build has the iCloud entitlement.
- `Resources/AppIcon.icns` comes from the chosen glass icon (`design/tools/make_appicon.sh`).
- `scripts/bundle.sh` builds and ad-hoc signs `build/Focus.app`. Info.plist has LSUIElement and the `focus://` URL scheme.
- `scripts/tart/{env,up,deploy,suite,down}.sh` are adapted from meter-gpui:
  - The VM `focus-test` is cloned from `meter-test`.
  - deploy refuses to run unless `kern.hv_vmm_present` is 1.
- Fixes found in the VM:
  - The panel and heads-up card had zero size, because of NSHostingView `preferredContentSize`.
  - The first heads-up was laid out wrong.
  - History rows were cut off, so the window is now 640 pt tall.
  - +5 min now scales with the test clock.
  - Closing windows is now `focus://close-windows`; a System Events keystroke had triggered a privacy prompt.

### Status
- `swift build` and `swift test` pass (16/16).
- The suite ran in the VM (guest macOS 27.0.1) in light and dark. Correct:
  - panel idle and running, menu, Settings, History
  - heads-up, delay to "(1 left)"
  - break waiting, running and over, and hide
- Idle cost in the VM: about 5% CPU and 130 MB RSS. Not tuned.
- Not verified:
  - real iCloud sync (needs a signed build with a team)
  - the Notification alert mode
  - multiple displays
  - sleep/wake on a real machine
  - clicking controls with the mouse (the suite drives the app through URL commands)
- The heads-up card's glass buttons look dimmed while Focus isn't the active app.
- Nothing committed.

### Next steps
- Mouse-driven checks in the VM over VNC: click the status item, the buttons, and Esc.
- Check the Notification alert mode in the VM. It needs the notification permission prompt answered.
- Signing and iCloud container, once the user has a team.
- Consider a lower idle tick rate: 0.25 s while running, none when idle.

## 2026-11-21 (evening) — Full-screen breaks, auto-start, 10-second heads-up

### Requests (from the user)
- Break alerts should be **full screen**.
- There should be an **auto-start option**, with choices to skip and so on.
- A **countdown card 10 seconds before the break** that closes itself after 2–3 seconds.

### Done
- `docs/product.md`: new **Breaks** section covering:
  - the heads-up card: 10 s before, closes after about 3 s, with +5 min and Skip break
  - the full-screen break: default, every display, Esc hides it
  - the waiting, running and over states and their buttons
  - "Start breaks automatically" and "Start focus automatically" (5-second cancellable countdown), both off by default
  - a Break alert choice: Full screen or Notification
  - how skips and delays are counted
  - build notes: a borderless window per screen at a high level on all Spaces; the heads-up card is Focus's own floating window because system notifications can't be closed on a timer
  
  The non-goal now says the full screen is always dismissible. The sync list now includes the break and auto-start settings.
- `design/mockups.html`:
  - New section 03, Heads-up. A looping card in light and dark, with a count ring, +5 min and Skip, and a hairline that runs down over 3 s.
  - New section 04, Full-screen break. An interactive Mac screen with the light/dark look, both auto-start switches, "Play from 10 s before" (card, then the takeover), and buttons to jump to the Waiting, Running and Over states. The takeover covers the screen with blurred glass and a mint break dial; the menu bar stays on top.
  - Section 05 is the old banner screen, renamed as the Notification alternative.
  - The Settings form has a new "Breaks" group: Break alert pop-up, Heads-up, Start breaks automatically, Start focus automatically, Sound.
  - The mint is darker (#1E9E78 / #4FD3A8) so white text on the mint buttons is readable.
- Republished the Artifact as v4 at the same URL.

### Status
- The script passes `node --check`. The console shows no errors.
- Checked at 1280 px: the heads-up section, and the full-screen Waiting state in light.
- Not looked at: the Running and Over states, the dark takeover, phone width (the screen has `min-height: 560px`, so it should fit), and the Play sequence end to end.
- No app code yet. Nothing is committed.

### Follow-up: delay limit (decided by the user)
- **+5 min is limited to twice in a row** for the same break, from either the heads-up card or the full screen. After the second delay the button is greyed out and reads "No more delays". The count resets when a break is taken or skipped.
- This is in `docs/product.md` (Breaks section) and in the mockup: the button reads "+5 min (2 left)", then "(1 left)", then is disabled.
- Tested in the browser by clicking through the buttons. Republished as Artifact v5.

### Open questions
- Should the full screen cover all displays, or only the active one? It's set to all for now.

## 2026-11-21 (later) — Direction chosen: Soft Frost on native glass

### Decision (from the user)
- Use **Soft Frost**, but with a **glass effect like the macOS defaults**. Instrument is dropped.

### Done
- `design/tools/make_icons.py`: added `frost_glass()`, which writes `design/icons/glass-{light,dark,tinted}.svg`. These are the candidate app icons: a clear glass dial with a coral arc over a soft lit backdrop of coral, lilac and sky blobs.
  - The earlier `frost-*` and `instrument-*` SVGs stay in the repo as explored alternatives. The page no longer uses them.
- `design/mockups.html` is rewritten for the single chosen direction. Each section now shows the same UI in the Light and Dark looks, over a colourful wallpaper so the glass reads.
  - It uses a `.glass` primitive: translucent fill, `backdrop-filter` blur and saturate, and a specular rim done with a masked gradient border.
  - Main buttons are glass-prominent, tinted with the accent, and keep the iridescent bloom as the Soft Frost signature. Secondary buttons are clear glass.
  - Settings and History are now native grouped forms (system slider with ticks, switches, pop-up buttons).
  - Added a new setting row: "Start the next interval automatically", off by default to match the spec.
- `docs/product.md`: added a **Look** section. It covers macOS 26 `glassEffect` and the `.glass` / `.glassProminent` button styles, the `.ultraThinMaterial` fallback on macOS 14–15, grouped forms, the accent rules and the icon.
- Republished the same Artifact (v3): https://claude.ai/artifact/HhPKhjUeT7bxEpnBQk8uCW. The old frost and instrument icon files were removed from the published copy.

### Status
- Checked in the built-in browser at 1280 px: panel, drop-down and interval-end sections, light and dark looks, no console errors.
  - Fixed: the not-yet-done round dots were invisible in the dark look.
  - Local `file://` previews can't load the relative icon images in the banner (it shows an empty square there). The published Artifact serves them.
- Not checked: phone width, and the settings, history and icon sections in the browser.
- Still no app code, and nothing is committed.

### Next steps
1. Approve the glass icon, then export the AppIcon set and replace `icon/AppIcon.*`. An Icon Composer `.icon` with separate glass layers is worth considering for macOS 26.
2. Scaffold the SwiftUI app. Same plan as below, plus `glassEffect` with availability checks.

## 2026-11-21 — Platform decision, spec update, design mockups

### Decisions (from the user)
- Focus is **macOS only for now**, with an **optional iCloud sync** of its data.
- The user's 20-image mood board covers the whole look: the app icon, the UI and the menu-bar icon. It mixes tactile dark hardware (slot sliders, knobs, lume), milky frosted pills with iridescent edges, liquid glass, and skeuo icons.
- The user also asked for the **menu-bar drop-down** to be mocked.

### Done
- `docs/product.md`: added Platform (macOS 14+, SwiftUI `MenuBarExtra` + Settings + History windows), iCloud sync (opt-in, off by default, CloudKit private DB via SwiftData; the running timer does not sync), and the right-click drop-down menu. Adjusted the non-goals so iCloud sync is allowed but a Focus account isn't.
- `README.md` (app) and the root catalog row now say "spec + mockups".
- `design/tools/make_icons.py` (stdlib only) generates:
  - `design/icons/`: `frost-{light,dark,tinted}.svg` and `instrument-{dark,light,tinted}.svg` (1024 px macOS squircle).
  - `design/menubar/`: template glyphs `focus`, `break`, `paused`, `idle`, `done`, and `arc-{100,75,50,25}`, on an 18 pt grid.
- `design/mockups.html` (self-contained; no doctype because the Artifact publisher wraps it) shows both directions side by side:
  1. the menu-bar item and panel (live countdown, pause and skip work, the label can be edited)
  2. the right-click drop-down
  3. the interval-end banner and the waiting state
  4. Settings (working sliders, alert toggles, iCloud sync switch)
  5. History (7 days, sample data)
  6. app icon comparison (current, Frost, Instrument; size ladder; Docks in light and dark)
  7. the menu-bar glyph table and display modes

  Controls on the page: Mac look (auto/light/dark), interval (focus/break), and a 30× demo clock.
- Published as a private Artifact: https://claude.ai/artifact/HhPKhjUeT7bxEpnBQk8uCW. It publishes `icon/AppIcon.png` as `current-icon.png`; opened locally, the page falls back to `../icon/AppIcon.png`.

### Status
- No app code yet. Nothing is committed.
- The mockups page was checked in the built-in browser at 1280 px in the light look, with no console errors. The other screen widths and the dark look were not reviewed screen by screen.
- No PNG exports of the new icons yet: there is no rasteriser on this Mac (rsvg/cairo/ImageMagick are missing), and `qlmanage` fills the background white. Export them once a direction is picked.

### Next steps
1. The user picks a direction (Soft Frost or Instrument), or a mix of the two.
2. Replace `icon/AppIcon.*` with the chosen icon and export the AppIcon set (16–1024 @1x/@2x).
3. Scaffold the SwiftUI app in `apps/focus/` (Xcode project or SwiftPM + app bundle script):
   - `MenuBarExtra(.window)` panel and an `NSMenu` for right-click
   - a timer engine that keeps working across sleep and wake
   - `UNUserNotificationCenter` alerts
   - SwiftData models with a CloudKit container behind the sync toggle
4. Add the stack-specific ignores (Xcode userdata, build/) to `.gitignore`.

### Open questions
- Does the user have a paid Apple Developer team for the iCloud container? CloudKit sync needs one.
- Should the menu-bar default be "glyph + time" or "glyph only"?
