# Tanux agent worklog

## 2026-11-14: project created

**Request:** "add two new apps called Tanix (Nix Based custom desitro) and Tanux ( Fedora based custom linux distro)". The user also said: do not commit anything; remind them when a commit seems necessary.
**Choice:** route not chosen yet (bootc image vs classic kickstart ISO); see docs/product.md.

**Done**
- Scaffolded `apps/tanux/` per the incubator rules: README, `docs/product.md` (goals, scope, open questions), stack `.gitignore` (built images, build folders, secrets), `.env.example`, this worklog.
- Root README catalog row added.

**Status:** spec only. No build files yet, so no lockfile yet. Nothing committed.

**Next steps**
1. Answer the open questions in `docs/product.md`, mainly desktop, target architecture and the build host (these Macs are Apple Silicon, so builds need a Linux VM or CI).
2. Add the first build definition and its lockfile, then build a VM image.

## 2026-11-15/16: plan written to match Tanix's features

**Request:** (made while working on Tanix) one ISO that live-boots and installs, a Calamares installer offering several desktops (KDE, Hyprland, ...), custom branding with wallpapers, built on macOS with OrbStack; "also document the same in the fedora based tanux too". Still: do not commit.

**Done**
- `docs/plan.md` (new): how Tanux gets the same features. Route, live image, installer module sequence, desktops, branding RPMs, building on macOS, order of work.
- `docs/product.md`: "What it ships" extended; new "Decided" section (classic route, Calamares, KDE live session, OrbStack builder, aarch64 first, Fedora 45); open questions reduced to three.
- `README.md`: stack section now states the chosen route.

**Checked facts (2026-11-15, Fedora bodhi and mdapi rawhide metadata)**
- Current releases: Fedora 43, 44, 45.
- In official repos: `calamares` 3.3.14, `sway` 1.12, `cosmic-session` 1.11.0, `plasma-desktop` 6.8.3, `lorax` 46.2, `livecd-tools`, `generic-release`, `generic-logos`.
- Not in official repos: `hyprland`, `niri`.

**Status:** plan only. No build files, no builder machine, no lockfile. Nothing committed.

**Next steps**
1. `orb create fedora tanux-builder` and test whether `livemedia-creator --no-virt` runs there with the stock Fedora KDE kickstart. This is the main unknown.
2. Then follow "Order of work" in `docs/plan.md`.
3. Root README catalog row updated on 2026-11-16 to name the chosen route.

**Update 2026-11-16:** the user narrowed Tanix to five installer choices (KDE Plasma with a macOS-style layout, Hyprland, Server: Minimal, Server: Web with Caddy, Security Edition with tools still to be chosen), asked for a white-on-black boot menu, and Tanix testing moved to VMware Fusion. `docs/plan.md` and `docs/product.md` here were updated to match. Niri, Sway, COSMIC and the other desktops are no longer in scope. Still plan only; nothing built.

## 2026-11-17: Fedora Everything netinst route chosen, built, and VMware Fusion tested (paused mid-install)

**Requests & Decisions (from user)**
1. Pivoted away from 3 GB Live KDE + Calamares (`docs/plan.md`) to a **Fedora Everything–style netinstall ISO** with Tanix's goals (~1.3 GB, clean per-edition DNF5 installs, fast builds, no live desktop session).
2. **Edition chooser:** Classic white-on-black GRUB boot menu selects among the 5 editions (`Install Tanux: KDE Plasma`, `Install Tanux: Sway`, `Install Tanux: Server Minimal`, `Install Tanux: Server Web (Caddy)`, `Install Tanux: Security Edition`), booting interactive Anaconda Kickstarts (`graphical`) so disk, user, and localization remain interactive in the GUI.
3. **Tiling WM:** Replaced Hyprland with **Sway** (`@sway-desktop-environment`, verified in official Fedora 45 repos; Hyprland is not in official F45 repos and the user chose Sway to avoid third-party COPR repos).
4. **Security Edition:** KDE Plasma + empty `tanux-security` meta-package for now (matching `tanix/modules/tanix/security.nix`; tool list to be decided later).
5. User asked to test in VMware Fusion, then asked to **"pause the testing"** once the `Server: Web (Caddy)` install reached active RPM downloading.

**Checked facts (2026-11-17, Fedora 45 repos, `src.fedoraproject.org`, and `Fedora-Everything-netinst-aarch64-45-1.4.iso`)**
- Official ISO verified: `Fedora-Everything-netinst-aarch64-45-1.4.iso` (1,426,759,680 bytes, SHA-256 verified against official `CHECKSUM`), uses classic GTK Anaconda (no `anaconda-webui` inside `install.img`).
- `calamares` 3.3.14-11.fc45 on Fedora defaults to `unpackfs` (`/run/rootfsbase`), confirming Everything/Anaconda is much cleaner for multi-edition netinstalls.
- Fedora 45 `@kde-desktop` uses `plasma-login-manager` (`plasmalogin.service`), NOT `sddm`, and explicitly lists `fedora-release-kde-desktop`; `@swaywm-extended` uses `sddm` + `sddm-wayland-sway` and `/etc/sway/config` includes `/etc/sway/config.d/*.conf`.
- `caddy` 2.11.4-4.fc45 uses `/etc/caddy/Caddyfile` (`http://`) and pulls `system-logos(httpd-logo-ng)`, satisfied cleanly by `tanux-logos-httpd`.
- `plymouth-theme-spinner` relies on `/usr/share/plymouth/themes/spinner/watermark.png` (owned by `fedora-logos` / `tanux-logos`).

**Files created / updated**
- `rpm/*.spec`: 7 spec files producing 14 `noarch` `.fc45` RPMs:
  - `tanux-release.spec` (`common`, default, `kde`, `sway`, `server`, `server-web`, `security`) using Lua `%post -p <lua>` symlink for `/usr/lib/os-release` so empty-chroot installs never fail before `bash`/`coreutils`.
  - `tanux-logos.spec` (`tanux-logos`, `tanux-logos-httpd`)
  - `tanux-backgrounds.spec` (renders 4K `tanux-dark.png` / `tanux-light.png` + KDE & GNOME metadata)
  - `tanux-desktop-kde.spec` (once-per-user Plasma macOS-style top bar + bottom floating dock + left window buttons in `/etc/xdg/kwinrc`)
  - `tanux-desktop-sway.spec` (`/etc/sway/config.d/90-tanux.conf` wallpaper + `kitty`)
  - `tanux-server-web.spec` (`/etc/tanux/Caddyfile`, `caddy.service.d/tanux.conf`, `/var/www` tmpfiles, `caddy.service` preset, offline firewalld HTTP/HTTPS)
  - `tanux-security.spec` (depends on `tanux-desktop-kde`, empty tool list for now)
- `assets/`: `tanux-logo.svg`, `tanux-mark.svg`, `wallpapers/tanux-dark.svg`, `wallpapers/tanux-light.svg` (rendered cleanly via `rsvg-convert`).
- `installer/`: `editions.py` (single source of truth), `build_configs.py` (renders `/ks/*.ks`, `/EFI/BOOT/grub.cfg`, and GRUB theme PNG tiles), `grub/theme.txt`, and `anaconda/` (`fedora.css`, `sidebar-bg.svg`, `sidebar-logo.svg`, `topbar-bg.svg`, `anaconda_header.svg`) packed into `/images/product.img`.
- `scripts/`: `setup-builder.sh`, `build-rpms.sh`, `check_kickstarts.py`, `check-kickstarts.sh`, `build-iso.sh`, `fusion-vm.sh`, `vnc_input.py`.
- `.github/workflows/build-iso.yml` (prepared for post-extraction CI on `ubuntu-24.04-arm` in `quay.io/fedora/fedora:45` -> Cloudflare R2; inactive while in monorepo).
- `docs/`: `product.md`, `building.md`, `installer.md`, `branding.md`, `plan.md` (marked superseded), `screenshots/` (`boot-menu.png`, `installer-welcome.png`, `installer-summary.png`, `installer-progress.png`).
- `README.md` and root `../../README.md` catalog row updated.

**Verified (2026-11-17)**
- OrbStack builder `tanux-builder` (`fedora:44`, `aarch64`) created and lean toolchain installed.
- `./scripts/build-rpms.sh`: built all 14 `noarch` `.fc45` RPMs into `build/repo/`.
- `./scripts/check-kickstarts.sh`: all 5 editions pass `ksvalidator -v F45` and `dnf5 --releasever=45` transaction resolution (`kde`: 2205 packages, `sway`: 1456, `server-minimal`: 535, `server-web`: 538, `security`: 2206).
- `./scripts/build-iso.sh`: built `build/tanux-45-aarch64.iso` (1.3 GB) with `implantisomd5`.
- VMware Fusion (`arm64`):
  - White-on-black GRUB menu boots with all 5 Tanux choices (`docs/screenshots/boot-menu.png`).
  - `Install Tanux: Server Web (Caddy)` booted into Tanux-branded Anaconda (`WELCOME TO TANUX 45.`, seamless purple sidebar and top bar, `docs/screenshots/installer-welcome.png`).
  - Installation Summary hub came up with Keyboard, Language Support, Time & Date, Installation Source, Software Selection (`Custom software selected`), and Network (`Connected: enp2s0`, hostname `tanux`) pre-configured cleanly (`docs/screenshots/installer-summary.png`).
  - Selected 30 GB NVMe disk, created admin user `tester`, clicked **Begin Installation**, and confirmed active download (`Downloading 574 RPMs, 73.1 MiB / 656.96 MiB (11%) done.`, `docs/screenshots/installer-progress.png`) before pausing the VM (`vmrun pause`).

**Not verified / paused**
- Note: `scripts/vnc_input.py` was slightly extended (`backspace`, `delete`, `home`, `end` keys added) after `build/tanux-45-aarch64.iso` was built; `build-iso.sh` and `check-kickstarts.sh` do not use `vnc_input.py`.
- The VMware Fusion VM (`build/vm/tanux-test.vmx`) is currently **paused** mid-download (`11%`) per user request (`"pause the testing"`).
- Not yet verified: completion of the `Server: Web (Caddy)` install, booting the installed disk (`./scripts/fusion-vm.sh disk`), verifying `/etc/os-release`, `sshd`, `caddy`, `curl -I localhost`, and full installs of `KDE Plasma` (Plasma layout + wallpapers + `plasmalogin`), `Sway` (`sddm` + wallpaper + `kitty`), `Server: Minimal`, and `Security Edition`.

**Next steps**
1. Resume testing when ready: either unpause the existing VM (`"/Applications/VMware Fusion.app/Contents/Library/vmrun" unpause "$PWD/build/vm/tanux-test.vmx"`) to finish `Server: Web (Caddy)` or run `./scripts/fusion-vm.sh` for a fresh run; after install completes, run `./scripts/fusion-vm.sh disk` and check `os-release`, `sshd`, `caddy`, `curl -I localhost`.
2. Install-test `KDE Plasma` and `Sway` in Fusion to verify `tanux-desktop-kde` (top bar, dock, left window buttons, wallpaper) and `tanux-desktop-sway`.
3. Populate `Requires:` in `rpm/tanux-security.spec` once the Security Edition tool list is chosen.
4. Commit when ready (remind user: everything under `apps/tanux/` and root `README.md` changes are currently uncommitted).

## 2026-11-19: Tanux Server ISO (text installer, boot menu per server role)

**Request:** "create Tanux Server edition similar to Tanix, for now focus on minimal server with ssh and add more to grub menu similar to Tanix Server". Still: do not commit.

**Done** (details in `docs/server-iso.md`)
- `installer/editions.py`: server roles defined once (`SERVER_BASE` = SSH base, `SERVER_ROLES` = web, ftp, containers; `server_edition()` merges them). New `SERVER_EDITIONS` (Minimal default, Web, FTP, Containers, Custom) and `ISOS` (desktop/server: label, file prefix, product name). Desktop ISO's server editions now come from the same helper (same packages as before).
- `installer/build_configs.py`: `--iso desktop|server` (replaces `--label`); `text` Kickstarts + `inst.text` on GRUB entries; `firewall --port` and `--remove-service`; Custom Kickstart = `%include /tmp/tanux-custom.ks` + a bash `%pre` prompt on tty6 that writes it (no line starts with `%`, so headers are printed with printf); troubleshooting entries use the ISO's first edition; theme title per ISO.
- Firewall: server installs close `cockpit` (Fedora's default `FedoraServer` zone opens it; found on the first installed VM).
- `rpm/tanux-release.spec`: `tanux-release-server` variant renamed "Server Minimal" -> "Server" (shared by Minimal/FTP/Containers).
- `scripts/build-iso.sh [desktop|server]`, `check_kickstarts.py` checks both ISOs (args: ISO, edition or iso/edition), `fusion-vm.sh` honours `TANUX_ISO`.
- Docs: new `docs/server-iso.md`, README, building.md, product.md, installer.md pointer, root catalog row; screenshots `server-boot-menu.png`, `server-installer-hub.png`, `server-installer-complete.png`.

**Verified (2026-11-19)**
- `check-kickstarts.sh`: all 10 Kickstarts pass `ksvalidator -v F45` and DNF5 resolution (server: minimal 535, web 538, ftp 536, containers 581, custom/all roles 585; desktop editions unchanged).
- `build-iso.sh server`: `build/tanux-server-45-aarch64.iso`, 1.3 GB.
- Fusion VM `build/vm-server/` (VNC 5902), separate from the paused desktop test VM in `build/vm/` (left untouched):
  - Boot menu: 5 entries + Troubleshooting, title "Tanux Server".
  - Minimal: text-mode install complete; installed disk boots; `Tanux 45 (Server)`, sshd/firewalld/NetworkManager active, multi-user.target, SELinux enforcing, no fedora-release, 571 RPMs, ~1 GB used; SSH password login from the Mac works; root SSH refused. Firewall had `cockpit` open -> fixed in Kickstarts (see above).
  - Custom (SSH only): prompt appears on tty6 and `%include` works (hub shows "Custom software selected"). Showed "clear: command not found" (no `clear` in install.img) -> replaced with an escape-sequence function.
  - Custom install (built with the cockpit fix) completed; installed disk boots, SSH login works, `Tanux 45 (Server)`, firewall services `dhcpv6-client ssh` (cockpit gone), 571 RPMs.
- ISO rebuilt afterwards with the `clear` fix (checked inside the ISO's `/ks/custom.ks`); that last rebuild was not booted again.

**Not tested:** Web, FTP, Containers entries and Custom with roles end to end (they only pass ksvalidator + DNF5); FTP under SELinux (home-dir access/write not checked); x86_64; real hardware. Server ISO is 1.3 GB (upstream install.img); shrinking needs a custom lorax build.

**Status:** `build/tanux-server-45-aarch64.iso` current. Server test VM `build/vm-server/` powered off (installed Custom/SSH-only disk kept). Desktop test VM `build/vm/` untouched (still paused from 2026-11-17). Builder stopped. Nothing committed; uncommitted Tanix changes in the tree are from other work, not this session.

**Next:** install-test Web/FTP/Containers (and FTP with SELinux); consider a database role (Tanix idea list); optional smaller server ISO via lorax; commit when the user asks.

## 2026-11-20: disk cleanup

**Request:** "Yes, clean up" (made from the Tanix session, covering the test files of both distros).

**Done:** deleted the test VMs `build/vm-server` (2.8 GB) and `build/vm` (only an ISO link left), and removed the "Tanux test server" entry from Fusion's `vmInventory` (backup in that session's scratchpad).

**Kept:** `build/tanux-45-aarch64.iso`, `build/tanux-server-45-aarch64.iso`, `build/upstream` (1.3 GB of downloads, needed by the next build), `build/repo`.

## 2026-11-29: KDEKute installation option (minimal KDE, Cutefish/macOS-style layout, Dark/Light global themes, Skue icons)

**Request:** add an additional installation option called KDEKute in both Tanix and Tanux, based on the Cutefish-style desktop design language (similar to macOS), with both dark and light versions and `skue*` icons already active, built strictly from default minimal KDE without external extensions or plugins; keep existing `Desktop: KDE Plasma` unchanged; one `Desktop: KDEKute` choice (Dark default, Light Global Theme + wallpaper ready in System Settings); left window buttons (`XIA`).

**Done**
- **`assets/icons/tanux-minimal-skue/` + `rpm/tanux-icons-skue.spec`:** copied the `skue` icon theme (apps, `scalable/places/user-trash*`, and monochrome `scalable/status` tray icons, preserving all relative symlinks) and packaged it as `tanux-icons-skue` (`Name=Tanux Minimal Skue`). Updated `scripts/build-rpms.sh` to archive it into `$TOP/SOURCES/tanux-minimal-skue.tar.gz`.
- **`rpm/tanux-desktop-kdekute.spec`:** new `noarch` RPM (conflicts `tanux-desktop-kde`, requires `tanux-backgrounds`, `tanux-icons-skue`, `plasma-workspace`, `systemd`). Installs `/usr/share/tanux/kdekute-layout.js` (slim 26 px top bar with `kicker` `tanux` icon + `appmenu` + `panelspacer` + `systemtray` + single-line `digitalclock`; centered floating 56 px bottom dock with `kickerdash` `start-here` + `icontasks` pinned to Dolphin/Konsole/Firefox (`org.mozilla.firefox.desktop`)/System Settings/Kate/KCalc + `marginsseparator` + `trash`), both `org.tanux.kdekute.dark` (`KDEKute Dark`, default) and `org.tanux.kdekute.light` (`KDEKute Light`) Plasma Look-and-Feel packages with `rsvg-convert` previews, `/usr/libexec/tanux-kdekute-setup` autostart, and `/etc/xdg/{kwinrc,kdeglobals,kscreenlockerrc,baloofilerc}` (`ButtonsOnLeft=XIA`, `Indexing-Enabled=false`).
- **`rpm/tanux-release.spec`:** added `tanux-release-kdekute` (`VARIANT="KDEKute"`, `VARIANT_ID=kdekute`).
- **`installer/editions.py`:** added `kdekute` ("Desktop: KDEKute", GRUB entry `Install Tanux: KDEKute`) right after `kde`, using a minimal Fedora 45 KDE Plasma package set (no KDE PIM/akonadi, Elisa, Gwenview, Okular, Baloo, KRdp, etc.). Existing `kde` edition (`tanux-desktop-kde`) left unchanged.
- **Docs:** updated `README.md`, `docs/installer.md`, and `docs/branding.md`.

**Verified (RPM build & Kickstart/DNF5 validation on `tanux-builder`, no ISO rebuilt or VM booted)**
- `./scripts/build-rpms.sh`: built all 17 `noarch` `.fc45` RPMs into `build/repo/` including `tanux-icons-skue`, `tanux-desktop-kdekute`, and `tanux-release-kdekute`.
- `./scripts/check-kickstarts.sh`: all 11 Kickstarts pass `ksvalidator -v F45` and DNF5 resolution cleanly (`desktop/kdekute`: 1,375 packages vs `desktop/kde`: 2,212 packages).
- **Not verified at runtime:** ISO rebuild (`./scripts/build-iso.sh`) and VM install/login test of `Install Tanux: KDEKute`. Nothing committed.

**Follow-up (2026-11-29):** during the Tanix VMware Fusion install test, `plasma-apply-lookandfeel --resetLayout` alone rendered the single-line clock cleanly whereas a second `evaluateScript` call right after it stacked date below time. Removed the redundant `busctl ... evaluateScript` call in `rpm/tanux-desktop-kdekute.spec` and rebuilt/validated RPMs and Kickstarts. Nothing committed.
