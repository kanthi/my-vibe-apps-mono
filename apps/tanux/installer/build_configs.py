#!/usr/bin/env python3
"""Render Kickstart files and GRUB configuration from installer/editions.py."""
import argparse
import shlex
import os
import shutil
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from editions import COMMON_EXCLUDES, DISTRO_NAME, FEDORA_VERSION, ISOS, SERVER_BASE, SERVER_ROLES

CUSTOM_INCLUDE = "/tmp/tanux-custom.ks"


def firewall_line(services: list, ports: list, remove: list = ()) -> str:
    line = f"firewall --enabled --service={','.join(services or ['mdns'])}"
    if ports:
        line += f" --port={','.join(ports)}"
    for svc in remove:
        line += f" --remove-service={svc}"
    return line


def render_kickstart(ed: dict) -> str:
    lines = [
        f"# {DISTRO_NAME} {FEDORA_VERSION} Kickstart — {ed['title']}",
        "# Generated from installer/editions.py; do not edit generated outputs by hand.",
        "",
        "text" if ed.get("text") else "graphical",
        "keyboard --vckeymap=us --xlayouts='us'",
        "timezone UTC --utc",
        "network --bootproto=dhcp --device=link --activate --onboot=yes --hostname=tanux",
        "",
        'url --mirrorlist="https://mirrors.fedoraproject.org/metalink?repo=fedora-$releasever&arch=$basearch"',
        'repo --name="updates" --mirrorlist="https://mirrors.fedoraproject.org/metalink?repo=updates-released-f$releasever&arch=$basearch"',
        'repo --name="tanux" --baseurl="file:///run/install/repo/tanux-repo"',
        "",
        "selinux --enforcing",
    ]

    if ed.get("custom"):
        # Firewall, services, %packages and %post come from the %pre prompt.
        lines.extend([f"%include {CUSTOM_INCLUDE}", "", "%pre --interpreter=/usr/bin/bash --erroronfail"])
        lines.append(render_custom_pre())
        lines.extend(["%end", ""])
        return "\n".join(lines)

    lines.append(
        firewall_line(ed["firewall_services"], ed.get("firewall_ports", []), ed.get("firewall_remove", []))
    )

    if ed["services"]:
        lines.append(f"services --enabled={','.join(ed['services'])}")

    lines.extend(["", "%packages"])
    lines.extend(ed["packages"])
    for excl in COMMON_EXCLUDES:
        lines.append(f"-{excl}")
    lines.append("%end")

    if ed["post"]:
        lines.extend(["", "%post --erroronfail"])
        lines.extend(ed["post"])
        lines.append("%end")

    lines.append("")
    return "\n".join(lines)


def bash_words(items: list) -> str:
    return " ".join(shlex.quote(x) for x in items)


def render_custom_pre() -> str:
    """Bash %pre script: ask for the server roles on tty6, write CUSTOM_INCLUDE.

    No line may start with '%' (pykickstart would read it as a section header),
    so section headers are printed with printf.
    """
    menu = "\n".join(
        "  echo " + shlex.quote(f"  {i}) {r['title']:<22} {r['summary']}") for i, r in enumerate(SERVER_ROLES, 1)
    )
    cases = []
    for i, r in enumerate(SERVER_ROLES, 1):
        branch = [
            f"    {i}|{r['id']})",
            f"      roles+=({shlex.quote(r['id'])}); titles+=({shlex.quote(r['title'])})",
            f"      pkgs+=({bash_words(r['packages'])})",
            f"      svcs+=({bash_words(r['services'])})",
            f"      fws+=({bash_words(r['firewall_services'])})",
            f"      ports+=({bash_words(r['firewall_ports'])})",
        ]
        if r["post"]:
            branch.append("      cat >> /tmp/tanux-custom-post <<'TANUX_ROLE_EOF'")
            branch.extend(r["post"])
            branch.append("TANUX_ROLE_EOF")
        branch.append("      ;;")
        cases.append("\n".join(branch))
    base_post = "\n".join(SERVER_BASE["post"])
    excludes = bash_words(["-" + e for e in COMMON_EXCLUDES])

    return f"""exec < /dev/tty6 > /dev/tty6 2>&1
chvt 6 || true
# The installer image has no `clear`.
clear() {{ printf '\\033[H\\033[2J'; }}

while true; do
  roles=(); titles=(); pkgs=(); svcs=(); fws=(); ports=()
  rm -f /tmp/tanux-custom-post
  clear
  echo
  echo '  {DISTRO_NAME} Server {FEDORA_VERSION}: choose the software'
  echo
  echo '  SSH is always installed. Add any of:'
  echo
{menu}
  echo
  read -r -p '  Numbers separated by spaces (Enter for SSH only): ' answer
  bad=0
  for n in $answer; do
    case "$n" in
{chr(10).join(cases)}
    *) bad=1 ;;
    esac
  done
  if [ "$bad" = 1 ]; then
    read -r -p '  Unknown choice. Press Enter to try again. ' _
    continue
  fi
  echo
  echo "  Will install: SSH${{titles[*]:+, $(IFS=,; echo "${{titles[*]}}" | sed 's/,/, /g')}}"
  read -r -p '  Continue? [Y/n] ' ok
  case "$ok" in n|N|no|No) continue ;; esac
  break
done

release=tanux-release-server
for r in "${{roles[@]}}"; do [ "$r" = web ] && release=tanux-release-server-web; done

join() {{ local IFS=,; echo "$*"; }}
allfws=({bash_words(SERVER_BASE['firewall_services'])} "${{fws[@]}}")
{{
  line="firewall --enabled --service=$(join "${{allfws[@]}}")"
  [ "${{#ports[@]}}" -gt 0 ] && line="$line --port=$(join "${{ports[@]}}")"
  line="$line{''.join(' --remove-service=' + x for x in SERVER_BASE['firewall_remove'])}"
  echo "$line"
  echo "services --enabled=$(join {bash_words(SERVER_BASE['services'])} "${{svcs[@]}}")"
  echo
  printf '%s\\n' '%packages' {bash_words(SERVER_BASE['packages'])} "$release" "${{pkgs[@]}}" {excludes} '%end'
  echo
  printf '%s\\n' '%post --erroronfail'
  cat <<'TANUX_BASE_EOF'
{base_post}
TANUX_BASE_EOF
  [ -f /tmp/tanux-custom-post ] && cat /tmp/tanux-custom-post
  printf '%s\\n' '%end'
}} > {CUSTOM_INCLUDE}

clear
chvt 1 || true"""


def text_arg(ed: dict) -> str:
    return " inst.text" if ed.get("text") else ""


def render_grub_cfg(label: str, editions: list, title: str) -> str:
    entries = []
    for ed in editions:
        ks_path = f"/ks/{ed['id']}.ks"
        entries.append(
            f"menuentry '{ed['grub_label']}' --class gnu-linux --class gnu --class os {{\n"
            f"\tlinux /images/pxeboot/vmlinuz inst.stage2=hd:LABEL={label} inst.ks=hd:LABEL={label}:{ks_path}{text_arg(ed)} ro rhgb quiet\n"
            f"\tinitrd /images/pxeboot/initrd.img\n"
            f"}}"
        )

    first = editions[0]
    default_ks = f"/ks/{first['id']}.ks"
    default_name = first["grub_label"].removeprefix("Install ")
    extra = text_arg(first)
    return f"""set default="0"
set timeout=30

set menu_color_normal=white/black
set menu_color_highlight=black/light-gray

function load_video {{
  if [ x$feature_all_video_module = xy ]; then
    insmod all_video
  else
    insmod efi_gop
    insmod efi_uga
    insmod ieee1275_fb
    insmod vbe
    insmod vga
    insmod video_bochs
    insmod video_cirrus
  fi
}}

load_video
set gfxpayload=keep
insmod gzio
insmod part_gpt
insmod ext2
insmod gfxterm
insmod png

search --no-floppy --set=root -l '{label}'
loadfont /EFI/BOOT/fonts/unicode.pf2
terminal_output gfxterm
set theme=/EFI/BOOT/theme/theme.txt

{chr(10).join(entries)}

submenu 'Troubleshooting -->' {{
\tmenuentry 'Test this media & install {default_name}' --class gnu-linux --class gnu --class os {{
\t\tlinux /images/pxeboot/vmlinuz inst.stage2=hd:LABEL={label} inst.ks=hd:LABEL={label}:{default_ks}{extra} rd.live.check
\t\tinitrd /images/pxeboot/initrd.img
\t}}
\tmenuentry 'Install {default_name} (basic graphics mode)' --class gnu-linux --class gnu --class os {{
\t\tlinux /images/pxeboot/vmlinuz inst.stage2=hd:LABEL={label} inst.ks=hd:LABEL={label}:{default_ks}{extra} nomodeset
\t\tinitrd /images/pxeboot/initrd.img
\t}}
\tmenuentry 'Rescue a {title} system' --class gnu-linux --class gnu --class os {{
\t\tlinux /images/pxeboot/vmlinuz inst.stage2=hd:LABEL={label} inst.rescue{extra}
\t\tinitrd /images/pxeboot/initrd.img
\t}}
}}
"""


def write_png_tile(path: str, r: int, g: int, b: int) -> None:
    raw = b"".join(b"\x00" + bytes([r, g, b, 255]) * 16 for _ in range(16))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0)
    with open(path, "wb") as fh:
        fh.write(
            b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw))
            + chunk(b"IEND", b"")
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--iso", choices=sorted(ISOS), default="desktop")
    parser.add_argument("--ks-dir", required=True)
    parser.add_argument("--grub-cfg", required=True)
    parser.add_argument("--theme-dir")
    args = parser.parse_args()
    iso = ISOS[args.iso]

    os.makedirs(args.ks_dir, exist_ok=True)
    for ed in iso["editions"]:
        out_path = os.path.join(args.ks_dir, f"{ed['id']}.ks")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(render_kickstart(ed))

    os.makedirs(os.path.dirname(args.grub_cfg), exist_ok=True)
    with open(args.grub_cfg, "w", encoding="utf-8") as fh:
        fh.write(render_grub_cfg(iso["label"], iso["editions"], iso["title"]))

    if args.theme_dir:
        os.makedirs(args.theme_dir, exist_ok=True)
        src_theme = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grub", "theme.txt")
        with open(src_theme, encoding="utf-8") as fh:
            theme = fh.read().replace('title-text: "Tanux"', f'title-text: "{iso["title"]}"')
        with open(os.path.join(args.theme_dir, "theme.txt"), "w", encoding="utf-8") as fh:
            fh.write(theme)
        write_png_tile(os.path.join(args.theme_dir, "background.png"), 0, 0, 0)
        write_png_tile(os.path.join(args.theme_dir, "select_c.png"), 255, 255, 255)


if __name__ == "__main__":
    main()
