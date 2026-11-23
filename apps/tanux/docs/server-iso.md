# Tanux Server ISO

A text-only installer ISO for servers, next to the desktop ISO. Modeled on the [Tanix Server ISO](../../tanix/docs/server-iso.md): same boot menu entries, same roles.

```sh
./scripts/build-iso.sh server   # build/tanux-server-45-aarch64.iso
TANUX_ISO=build/tanux-server-45-aarch64.iso ./scripts/fusion-vm.sh
```

## Boot menu

![Server boot menu](screenshots/server-boot-menu.png)

| Entry | Kickstart | Installs |
| --- | --- | --- |
| Install Tanux Server: Minimal (SSH only) | `/ks/minimal.ks` | default entry: `@core`, `@standard`, `openssh-server`, `NetworkManager`, `firewalld` (only `ssh` open), root SSH login off, `multi-user.target` |
| Install Tanux Server: Web (Caddy) | `/ks/web.ks` | Minimal + `tanux-server-web` (Caddy serving `/var/www` on `:80`, HTTP/HTTPS open) |
| Install Tanux Server: FTP (vsftpd) | `/ks/ftp.ks` | Minimal + `vsftpd` for local users, chrooted to their home, passive ports 51000-51099 (FTP + those ports open) |
| Install Tanux Server: Containers (Podman) | `/ks/containers.ks` | Minimal + `podman`, `podman-docker` (a `docker` command), `podman-compose`, `podman.socket` enabled |
| Install Tanux Server: Custom (choose the software) | `/ks/custom.ks` | asks which of Web, FTP, Containers to add, then installs Minimal + those |
| Troubleshooting --> | | media check, basic graphics, rescue |

Every entry adds `inst.text`, and every Kickstart starts with `text`, so Anaconda runs in its text interface (no GTK screens).

## Installer flow

1. **Custom only:** a prompt on the console (tty6) before Anaconda starts lists the roles; type their numbers (e.g. `1 3`) or press Enter for SSH only, then confirm. It writes `/tmp/tanux-custom.ks`, which `custom.ks` pulls in with `%include` (firewall, services, `%packages`, `%post`).
2. **Text hub** ("anaconda ... for Tanux Server 45"): language, time, source, software and network are preset. Set:
   - `5` Installation Destination: pick the disk, `c`, `c` (Use All Space), `c` (Btrfs).
   - `8` User creation: `1` create user, `3` name, `5` password; the user is an administrator (`wheel`) by default. Root stays locked.
3. `b` begins the installation. Packages download from Fedora 45 mirrors (internet needed); Tanux RPMs come from `/tanux-repo` on the ISO.

![Text installer hub](screenshots/server-installer-hub.png)

## How it is generated

All in `installer/editions.py`:

- `SERVER_BASE`: the SSH base every server gets (also used by the desktop ISO's two server editions).
- `SERVER_ROLES`: `web`, `ftp`, `containers` with packages, services, firewall services/ports and `%post` lines. Adding a role here adds a boot menu entry and a Custom choice.
- `SERVER_EDITIONS` and `ISOS["server"]`: menu order, volume label `TANUX_SRV_45`, file name, installer product name "Tanux Server".

`installer/build_configs.py --iso server` renders the Kickstarts (including the Custom `%pre` prompt script) and `grub.cfg`; the theme is the desktop one with the title "Tanux Server".

Installed servers use `tanux-release-server` (`PRETTY_NAME="Tanux 45 (Server)"`), or `tanux-release-server-web` when Web is included. The firewall closes the `cockpit` service that Fedora's default `FedoraServer` zone opens (Cockpit is not installed).

## Size

1.3 GB, the same as the desktop ISO: both reuse the upstream Fedora netinstall `install.img` (Anaconda with its GTK parts). The Tanix Server ISO is 528 MB because NixOS lets it build a stripped installer. Getting smaller here means building our own `install.img` with `lorax` and leaving out the graphical parts; not done.

## Status (2026-11-19)

Tested in VMware Fusion (arm64):

- Boot menu shows all five entries plus Troubleshooting.
- **Minimal:** full text-mode install, rebooted into the installed disk: `Tanux 45 (Server)`, `sshd`, `firewalld`, `NetworkManager` active, `multi-user.target`, SELinux enforcing, 571 packages, ~1 GB used; SSH password login from the Mac works, root SSH login refused.
- **Custom:** the role prompt shows on tty6; "SSH only" → `%include` picked up, install completes, installed system boots and SSH works; firewall opens only `ssh` (+ Fedora's `dhcpv6-client`), `cockpit` closed.

Not tested end to end: Web, FTP, Containers and Custom with roles (they pass `ksvalidator` and DNF5 resolution); FTP under SELinux in particular; `x86_64`; physical hardware.
