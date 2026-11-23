# Tanix branding

## Where the branding shows up

| Place | What | Defined in |
| --- | --- | --- |
| `/etc/os-release` | `NAME=Tanix`, `ID=tanix`, `ID_LIKE=nixos`, `LOGO=tanix` | `modules/tanix/default.nix` |
| Hostname | Defaults to `tanix` | follows the ID above; the installer also defaults to it |
| ISO file and volume | `tanix-<version>-<arch>.iso`, volume label `TANIX_LIVE` | `modules/iso.nix` |
| ISO boot menu | Classic look: white text on black, title "Tanix", entry "Tanix ... Live / Installer" | `modules/iso.nix` (`bootMenuTheme`) |
| Boot splash (Plymouth) | Theme `tanix`: the triad turning a third of a turn on navy (dark red on the Security Edition), with a password prompt for encrypted disks. Shows only where Plymouth is enabled: the ISO does; installed systems don't enable it yet | `modules/tanix/default.nix`, `assets/plymouth/` |
| Installed system boot menu | Entries named "Tanix" | follows the name above |
| Logo | The triad: three Ts made of cubes, turning round an empty centre. Designed in `branding/triad/` | `assets/tanix-logo.svg`, `assets/tanix-mark.svg` |
| System icon | An icon named `tanix`, used by "About this system" dialogs | `assets/tanix-logo.svg` |
| Installer | Window title, sidebar colours and logo, welcome page, slideshow | `installer/branding/tanix/` |
| Wallpapers | The triad on a faint cube grid, dark and light, plus a red version of the dark one for the Security Edition (made at build time by swapping colours) | `assets/wallpapers/`, `default.nix` |
| KDE login and lock screens | The chosen Tanix wallpaper | `modules/tanix/plasma.nix` |
| KDE accent colour | Tanix blue; red on the Security Edition | `modules/tanix/plasma.nix`, `tanix.branding.accentColor` |
| KDE app icons | Four Tanix icon themes installed: **Tanix Minimal Skue** (skeuomorphic objects in deep trays, and also covers Ark, Elisa, KDE Connect, System Monitor, the app launcher button, and every other app on the live ISO and a fresh Plasma install: Install System, GParted, Partition Manager, Filelight, Info Center, Help Center, Menu Editor, KWalletManager, the manual, Emoji Selector, Qrca, Crashed Processes, htop/btop, Helix/Vim, XTerm; apps people commonly add, drawn as generic objects: mail, calendar, video player, LibreOffice Writer/Calc/Impress, painting, vector drawing, chat, games, video editing, camera/recording, torrents, passwords, clock, weather, scanner, remote desktop, virtual machines; about 130 popular third-party app ids pointed at the matching icons; and 74 menu bar (system tray) status icons that follow the panel's colours), **Tanix Glass** (default; the same apps and menu bar icons as frosted glass discs: a pale tinted disc in a white bevel, a rim that catches the tint at the sides, a soft shadow, and a thin line glyph; the menu bar icons are see-through with a crisp rim), **Tanix Minimal 3D** and **Tanix Minimal** (flat). They draw the everyday apps (Dolphin, Konsole, Kate, Firefox, Discover, System Settings, Gwenview, Okular, Spectacle, KCalc); every other icon falls back to Breeze. Applied once per user at first Plasma login (Plasma's Breeze defaults override `/etc/xdg`). Switch in System Settings > Colours & Themes > Icons | `assets/icons/`, `modules/tanix/plasma.nix`, `tanix.desktop.iconTheme` |
| Hyprland | Border, bar, lock screen and notification colours | `modules/tanix/assets/hyprland/` |
| Live user | Named `tanix`; no NixOS manual icon on the desktop | `modules/iso.nix` |
| KDE Plasma layout | Menu bar on top, floating dock at the bottom, window buttons on the left | `modules/tanix/default.nix` (`plasmaLayoutScript`) |

All paths in the right-hand column that start with `assets/` are inside `modules/tanix/`.

![Boot menu](screenshots/boot-menu.png)

The live session with the Tanix KDE layout and the installer:

![Live session](screenshots/installer-welcome.png)

## The branding module

`modules/tanix/` is one NixOS module plus its `assets/` folder. It is used twice:

- by the ISO, so the live session is branded, and
- by every installed system: the installer copies the folder to `/etc/nixos/tanix` and the generated configuration imports it.

Because it is copied onto other machines, it must not depend on anything outside its own folder except nixpkgs.

Options:

| Option | Default | Meaning |
| --- | --- | --- |
| `tanix.branding.enable` | `true` | Turn all Tanix branding off with `false`. |
| `tanix.branding.wallpaper` | `"dark"` | `"dark"`, `"light"` or `"security"`: the default for desktops that take one image, and for the login and lock screens. |
| `tanix.branding.accentColor` | `"26,55,158"` | Plasma accent colour as R,G,B. |
| `tanix.desktop.macLayout` | `true` | On KDE Plasma, give new users the Tanix layout. `false` keeps Plasma's stock single bottom panel. |
| `tanix.security.enable` | `false` | The Security Edition (set by the installer's Security Edition choice). |
| `tanix.security.categories.<name>.packages` | empty | The tools, per Kali-style category. See [features.md](features.md). |

## Wallpapers

The wallpapers are SVG files, rendered to 3840x2160 PNG during the build. They are installed in three forms so each desktop's own wallpaper picker lists them:

- `share/backgrounds/tanix/tanix-dark.png` and `tanix-light.png`
- `share/wallpapers/Tanix-dark` and `Tanix-light` (KDE)
- `share/gnome-background-properties/tanix.xml` (GNOME; switches between light and dark with the system style)

How the default is set, per desktop:

| Desktop | Mechanism | Status |
| --- | --- | --- |
| KDE Plasma | A small autostart script runs `plasma-apply-wallpaperimage` once per user at first login. Later changes by the user are kept. | Seen working in the live session |
| Hyprland | A `swaybg` user service started with the graphical session | Not yet seen on screen |

An earlier version also set the wallpaper for GNOME, Cinnamon, MATE, Sway and Niri. Those desktops were removed from the installer, and that untested code went with them.

## The KDE Plasma layout

The Tanix KDE desktop is arranged like macOS, using only parts that ship with Plasma (no extra themes, widgets or downloads):

- **Top bar** (28 px): application launcher, the active window's menu (global menu), a spacer, system tray, clock.
- **Dock** (bottom, floating, centred, as wide as its icons): the icons-only task manager. It moves out of the way of windows.
- **Window buttons on the left**, in the order close, minimise, maximise.

How it is applied: the same once-per-user autostart script that sets the wallpaper also runs `plasmaLayoutScript` through Plasma's desktop scripting interface. It removes the stock panel and creates the two above. Because it runs once, anything the user changes afterwards stays changed. The window buttons are a system default in `/etc/xdg/kwinrc`.

Seen working in the live session (2026-11-16). Colours and window style are Plasma's stock Breeze (app icons are Tanix's own, see the table above); making those more macOS-like without external themes is limited to what System Settings offers.

## Changing things

- **New wallpaper:** replace or edit the SVG files in `modules/tanix/assets/wallpapers/`. Keep the two file names, or update the loop in `default.nix`. Avoid text in wallpapers: the build has no fonts available at that step.
- **Logo:** the source is `branding/triad/` (see its README). `python3 branding/triad/src/tanix_assets.py .` (run from `apps/tanix`) rewrites `assets/tanix-logo.svg` (the tile, with background), `assets/tanix-mark.svg` (the mark alone, transparent), the mark in the centre of both wallpapers, and the two Plymouth images in `assets/plymouth/`. It uses the old cube's exact blues, which the Security Edition's colour swap knows, so keep those hex values if you change colours.
- **Boot splash:** `assets/plymouth/tanix.script` (Plymouth's script language). `triad-a.svg` is the mark at rest; `triad-b.svg` has each face in the shade of the face it turns into, so turning b by 120° gives a again and the animation loops without a jump.
- **App icons:** edit the SVGs in `assets/icons/tanix-minimal-3d/`, `assets/icons/tanix-minimal/` or `assets/icons/tanix-minimal-skue/` (`scalable/apps/`, one file per icon name; KDE ids like `org.kde.dolphin.svg` are symlinks). The Skue additions are drawn by the scripts in `branding/skue-extras/`: `gen_skue_extras.py` and `gen_skue_more.py` (app icons; pass the theme's `scalable/apps` folder) and `gen_skue_status.py` (menu bar icons; pass `scalable/status`). The menu bar icons use KDE's colour-scheme stylesheet, so the theme sets `FollowsColorScheme=true`. Tanix Glass is drawn entirely by `branding/glass-icons/gen_glass.py` (run it with the Skue theme folder and the Glass theme folder: it draws the 49 app icons, mirrors every Skue alias link, and runs `gen_skue_status.py` with `TANIX_TRAY_STYLE=glass` for the menu bar). To add an app, add its icon name there. To change the default theme: `tanix.desktop.iconTheme = "tanix-minimal-skue";` (or `"tanix-minimal-3d"`, `"tanix-minimal"`, or `"breeze"`) in `/etc/nixos/configuration.nix`. Users who picked a theme in System Settings keep their choice.
- **KDE layout:** `plasmaLayoutScript` in `modules/tanix/default.nix`. To see a change on an account that already logged in, delete `~/.local/state/tanix/plasma-setup-done` and log in again.
- **Installer colours:** `style:` in `installer/branding/tanix/branding.desc`.
- **Boot menu:** the `bootMenuTheme` block in `modules/iso.nix`. It is a small GRUB theme: colours, title and menu position are in its `theme.txt`. It was made plain white on black on request (2026-11-16); an earlier version used a Tanix background image.

Colours in use: `#0A1030` (darkest), `#14297A`, `#1A379E`, `#2B4FC0`, `#6A9BFF`, `#9DB5F8`, `#C9D8FF`.

## Not branded yet

- The SDDM login screen on Hyprland systems (stock theme; the Tanix background needs Plasma's Breeze theme). The live session's login manager is never shown (it logs in by itself).
- The installer's links (release notes, support) point at nixos.org, because Tanix has no site of its own.
