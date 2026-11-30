"""Single source of truth for the Tanux ISOs and their installer editions.

Two ISOs are built from this table:

- desktop (build/tanux-45-<arch>.iso): five editions, graphical Anaconda.
- server  (build/tanux-server-45-<arch>.iso): server roles only, text-mode
  Anaconda, like the Tanix Server ISO.

Both the Kickstart files (/ks/<id>.ks) and the GRUB boot menu (/EFI/BOOT/grub.cfg)
are generated from this table so they can never drift out of sync.
"""

DISTRO_NAME = "Tanux"
FEDORA_VERSION = "45"
ISO_LABEL = "TANUX_45"

COMMON_EXCLUDES = [
    "fedora-release*",
    "fedora-logos*",
    "generic-release*",
    "generic-logos*",
]

# --- Server roles -------------------------------------------------------------
# Every server install gets the "base" role (SSH). The others add to it; the
# Custom entry of the server ISO lets the user combine them at install time.

SERVER_BASE = {
    "packages": [
        "@core",
        "@standard",
        "kernel",
        "openssh-server",
        "NetworkManager",
        "firewalld",
        "tanux-logos",
    ],
    "services": ["NetworkManager", "sshd", "firewalld"],
    "firewall_services": ["ssh"],
    "firewall_ports": [],
    # Fedora's default FedoraServer zone opens cockpit; Cockpit is not installed.
    "firewall_remove": ["cockpit"],
    "post": [
        "systemctl set-default multi-user.target",
        "mkdir -p /etc/ssh/sshd_config.d",
        "printf 'PermitRootLogin no\\n' > /etc/ssh/sshd_config.d/50-tanux.conf",
    ],
}

SERVER_ROLES = [
    {
        "id": "web",
        "title": "Web (Caddy)",
        "summary": "Caddy serving /var/www on port 80",
        "packages": ["tanux-server-web"],
        "services": ["caddy"],
        "firewall_services": ["http", "https"],
        "firewall_ports": [],
        "post": [],
    },
    {
        "id": "ftp",
        "title": "FTP (vsftpd)",
        "summary": "FTP for local users, locked to their home folder",
        "packages": ["vsftpd"],
        "services": ["vsftpd"],
        "firewall_services": ["ftp"],
        "firewall_ports": ["51000-51099:tcp"],
        "post": [
            "cat >> /etc/vsftpd/vsftpd.conf <<'EOF'",
            "",
            "# Tanux Server: local users only, locked to their home directory,",
            "# passive mode on ports 51000-51099 (opened in firewalld).",
            "anonymous_enable=NO",
            "local_enable=YES",
            "write_enable=YES",
            "chroot_local_user=YES",
            "allow_writeable_chroot=YES",
            "pasv_enable=YES",
            "pasv_min_port=51000",
            "pasv_max_port=51099",
            "EOF",
        ],
    },
    {
        "id": "containers",
        "title": "Containers (Podman)",
        "summary": "Podman with a docker command",
        "packages": ["podman", "podman-docker", "podman-compose"],
        "services": ["podman.socket"],
        "firewall_services": [],
        "firewall_ports": [],
        "post": [
            # podman-docker prints a notice on every `docker` call without this.
            "mkdir -p /etc/containers && touch /etc/containers/nodocker",
        ],
    },
]

ROLE_BY_ID = {role["id"]: role for role in SERVER_ROLES}


def server_edition(eid: str, title: str, grub_label: str, role_ids: list, text: bool) -> dict:
    """Combine the SSH base with the given roles into one edition."""
    roles = [ROLE_BY_ID[r] for r in role_ids]
    release = "tanux-release-server-web" if "web" in role_ids else "tanux-release-server"

    def merged(key: str) -> list:
        out = list(SERVER_BASE[key])
        for role in roles:
            out.extend(x for x in role[key] if x not in out)
        return out

    packages = merged("packages")
    packages.insert(3, release)
    return {
        "id": eid,
        "title": title,
        "grub_label": grub_label,
        "text": text,
        "packages": packages,
        "services": merged("services"),
        "firewall_services": merged("firewall_services"),
        "firewall_ports": merged("firewall_ports"),
        "firewall_remove": list(SERVER_BASE["firewall_remove"]),
        "post": merged("post"),
    }


# --- Desktop ISO ---------------------------------------------------------------

EDITIONS = [
    {
        "id": "kde",
        "title": "Desktop: KDE Plasma",
        "grub_label": "Install Tanux: KDE Plasma",
        "packages": [
            "@kde-desktop-environment",
            "kernel",
            "kate",
            "firefox",
            "tanux-release-kde",
            "tanux-logos",
            "tanux-desktop-kde",
        ],
        "services": ["NetworkManager", "plasmalogin"],
        "firewall_services": [],
        "post": ["systemctl set-default graphical.target"],
    },
    {
        "id": "kdekute",
        "title": "Desktop: KDEKute",
        "grub_label": "Install Tanux: KDEKute",
        "packages": [
            "@core",
            "@standard",
            "@fonts",
            "kernel",
            "NetworkManager",
            "plasma-desktop",
            "plasma-workspace",
            "plasma-login-manager",
            "kde-settings-plasmalogin",
            "kcm-plasmalogin",
            "kwin",
            "plasma-breeze",
            "breeze-icon-theme",
            "plasma-systemsettings",
            "kde-gtk-config",
            "kde-cli-tools",
            "kmenuedit",
            "bluedevil",
            "plasma-nm",
            "plasma-pa",
            "kscreen",
            "kscreenlocker",
            "polkit-kde",
            "powerdevil",
            "xdg-desktop-portal-kde",
            "pipewire",
            "pipewire-pulseaudio",
            "wireplumber",
            "dolphin",
            "konsole",
            "kate",
            "ark",
            "spectacle",
            "kcalc",
            "firefox",
            "tanux-release-kdekute",
            "tanux-logos",
            "tanux-desktop-kdekute",
        ],
        "services": ["NetworkManager", "plasmalogin"],
        "firewall_services": [],
        "post": ["systemctl set-default graphical.target"],
    },
    {
        "id": "sway",
        "title": "Desktop: Sway",
        "grub_label": "Install Tanux: Sway",
        "packages": [
            "@sway-desktop-environment",
            "kernel",
            "kitty",
            "dolphin",
            "tanux-release-sway",
            "tanux-logos",
            "tanux-desktop-sway",
        ],
        "services": ["NetworkManager", "sddm"],
        "firewall_services": [],
        "post": ["systemctl set-default graphical.target"],
    },
    server_edition(
        "server-minimal", "Server: Minimal", "Install Tanux: Server Minimal", [], text=False
    ),
    server_edition(
        "server-web", "Server: Web (Caddy)", "Install Tanux: Server Web (Caddy)", ["web"], text=False
    ),
    {
        "id": "security",
        "title": "Security Edition",
        "grub_label": "Install Tanux: Security Edition",
        "packages": [
            "@kde-desktop-environment",
            "kernel",
            "kate",
            "firefox",
            "tanux-release-security",
            "tanux-logos",
            "tanux-security",
        ],
        "services": ["NetworkManager", "plasmalogin"],
        "firewall_services": [],
        "post": ["systemctl set-default graphical.target"],
    },
]

# --- Server ISO ----------------------------------------------------------------
# Same entries as the Tanix Server ISO. Minimal is the default (first) entry.
# "custom" asks for the roles in a text prompt before the installer starts
# (a Kickstart %pre script writes /tmp/tanux-custom.ks, pulled in by %include).

SERVER_LABEL = "Install Tanux Server: "

SERVER_EDITIONS = [
    server_edition("minimal", "Server: Minimal", SERVER_LABEL + "Minimal (SSH only)", [], text=True),
    *[
        server_edition(r["id"], f"Server: {r['title']}", SERVER_LABEL + r["title"], [r["id"]], text=True)
        for r in SERVER_ROLES
    ],
    {
        # Package/service lists are the union of every role; they are only used
        # by scripts/check_kickstarts.py to check that all roles resolve together.
        **server_edition("custom", "Server: Custom", SERVER_LABEL + "Custom (choose the software)",
                         [r["id"] for r in SERVER_ROLES], text=True),
        "custom": True,
    },
]

ISOS = {
    "desktop": {
        "label": ISO_LABEL,
        "product": DISTRO_NAME,
        "title": DISTRO_NAME,
        "file_prefix": "tanux",
        "editions": EDITIONS,
    },
    "server": {
        "label": f"TANUX_SRV_{FEDORA_VERSION}",
        "product": f"{DISTRO_NAME} Server",
        "title": f"{DISTRO_NAME} Server",
        "file_prefix": "tanux-server",
        "editions": SERVER_EDITIONS,
    },
}
