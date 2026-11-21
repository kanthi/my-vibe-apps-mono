# Ekagra

*Ekagra* (Sanskrit, from *ekagrata*): one-pointed focus. Pronounced "AY-kuh-gruh". Formerly called Focus.

A Mac menu-bar Pomodoro timer. One interval at a time, with the remaining time in the menu bar. Optional iCloud sync across your Macs.

Status: `wip`. First working build. It runs in a test VM; it has not been used day to day yet.

- Platform: macOS 14 and later, universal (Apple silicon and Intel), App Sandbox + Hardened Runtime. See [docs/release.md](docs/release.md) for supported systems, permissions, signing and notarization. AppKit menu-bar item with SwiftUI views, with nine themes that follow Light and Dark Mode (see [docs/product.md](docs/product.md#look)).
- Product write-up: [docs/product.md](docs/product.md). Themes: nine looks, chosen in Settings → Look (mockups: [design/themes.html](design/themes.html)).
- Work log: [AGENT_WORKLOG.md](AGENT_WORKLOG.md).
- Future: once the product and design are frozen, this folder moves to its own repository (see the root AGENTS.md "Graduated" steps).

## Layout

| Path | What |
|---|---|
| `Sources/EkagraCore/` | Timer engine, settings, history maths. No UI; covered by tests. |
| `Sources/Ekagra/` | The app: menu-bar item, glass panel, drop-down menu, heads-up card, full-screen break, Settings, History, SwiftData store, notifications. |
| `Tests/EkagraCoreTests/` | Engine tests (`swift test`). |
| `Resources/AppIcon.icns` | App icon, made by `design/tools/make_appicon.sh`. |
| `Resources/*.entitlements`, `Resources/PrivacyInfo.xcprivacy` | Sandbox entitlements (local and distribution) and the privacy manifest. |
| `scripts/bundle.sh` | Builds `build/Ekagra.app`: universal, sandboxed, Hardened Runtime, ad-hoc signed (or Developer ID with `SIGN_IDENTITY`). Builds only; never launches. |
| `scripts/notarize.sh` | Notarizes and staples a Developer ID build. |
| `demo/` | The promo video and how to re-render it. |
| `scripts/tart/` | Runs and screenshots the app inside a tart macOS VM. |

## Build and test

```bash
swift test
```

```bash
./scripts/bundle.sh
```

Run the app only inside the test VM, not on your own Mac:

```bash
./scripts/tart/up.sh
```

```bash
./scripts/tart/suite.sh
```

```bash
./scripts/tart/down.sh
```

- `up.sh` (add `--window` to see and use the VM yourself) clones the `meter-test` tart VM into `ekagra-test`, or creates it from a restore image (`EKAGRA_IPSW`). It boots the VM headless and installs a throwaway SSH key under `build/vm-tools/`.
- `deploy.sh [seconds-per-minute]` builds, copies the app into the VM and opens it there. It refuses to run if the target is not a VM (`kern.hv_vmm_present`).
- `suite.sh` takes light and dark screenshots of every surface into `build/vm-tools/shots/<time>/`.
- `themes.sh [theme …]` screenshots every theme (or the ones named) in light and dark: break screen, panel, menu, Settings, History and heads-up, into `build/vm-tools/shots/themes-<time>/`.

Keyboard shortcut check: `build/vm-tools/keys-test.sh` (local, ignored). Over VNC, vncdotool's `meta` arrives in macOS as Option and `alt` as Command, so ⌃⌥Space is sent as `ctrl-meta-space`.

### Test hooks

These are for the VM scripts, and work only when the app is launched with `EKAGRA_TEST_HOOKS=1` (the scripts do this). A normal launch ignores them.

- `EKAGRA_SECONDS_PER_MINUTE=1`: a "minute" lasts 1 second, so a 25-minute focus takes 25 s.
- `EKAGRA_SUPPORT_DIR=name`: history folder name inside the app's Application Support (the sandbox keeps it in the container).
- `EKAGRA_AUTOSTART=1`: starts a focus interval at launch.
- URL commands: `ekagra://panel`, `menu`, `settings`, `history`, `close-windows`, `start`, `pause`, `start-break`, `start-focus`, `skip`, `delay`, `end-break`, `hide-break`, `headsup` and `quit`. Theme switches: `ekagra://theme/<id>` (`aurora`, `appleGlass`, `ghatika`, `usha`, `ink`, `midnight`, `forest`, `instrument`, `highContrast`), `ekagra://appearance/<system|light|dark>` and `ekagra://timer/<style|default>`.

## iCloud sync

The toggle is in the app, but sync only works in a build signed with a team that owns the iCloud container `iCloud.com.king.ekagra`. The ad-hoc build keeps history on the Mac and Settings says "Needs a signed build".
