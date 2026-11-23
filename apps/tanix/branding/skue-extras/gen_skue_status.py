"""Menu bar (system tray) icons for Tanix Minimal Skue.

Status icons in the top bar must follow the panel's colours, so these are monochrome
glyphs using KDE's colour-scheme stylesheet (class="ColorScheme-Text" and friends,
recoloured by Plasma). The Skue touch: each glyph gets a soft drop shadow and a top
gloss, like a pressed-metal badge, and inactive parts are drawn faded rather than
removed.

Names are the ones Plasma 6.6's tray applets request (read from the plasma-workspace,
plasma-nm, plasma-pa, bluedevil, powerdevil and discover sources), with and without
"-symbolic", because the panel asks for the -symbolic variants.

Usage (from apps/tanix):
    python3 branding/skue-extras/gen_skue_status.py modules/tanix/assets/icons/tanix-minimal-skue/scalable/status"""
import math, os, sys

STYLE = ('<style id="current-color-scheme">'
         '.ColorScheme-Text{color:#232629;}'
         '.ColorScheme-Background{color:#eff0f1;}'
         '.ColorScheme-Highlight{color:#3daee9;}'
         '.ColorScheme-PositiveText{color:#27ae60;}'
         '.ColorScheme-NegativeText{color:#da4453;}'
         '</style>')
DEFS = ('<defs><linearGradient id="gl" x1="0" y1="2" x2="0" y2="20" gradientUnits="userSpaceOnUse">'
        '<stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>')

TEXT, HL, POS, NEG, BG = "ColorScheme-Text", "ColorScheme-Highlight", "ColorScheme-PositiveText", "ColorScheme-NegativeText", "ColorScheme-Background"


# TANIX_TRAY_STYLE=glass (used by branding/glass-icons/gen_glass.py) draws the same
# shapes for Tanix Glass: text-coloured shapes become frosted, a see-through fill with
# a crisp rim and a top sheen, and lines lose the drop shadow. Coloured accents stay solid.
GLASS = os.environ.get("TANIX_TRAY_STYLE") == "glass"


def F(d, cls=TEXT, dim=False, rule=None, solid=False):
    """A filled shape. solid=True keeps it solid in the glass style (a level, not an object)."""
    r = f' fill-rule="{rule}"' if rule else ""
    if GLASS:
        if dim:
            return f'<path class="{cls}" d="{d}" fill="currentColor" opacity=".22"{r}/>'
        if cls != TEXT or solid:
            return f'<path class="{cls}" d="{d}" fill="currentColor"{r}/><path d="{d}" fill="url(#gl)"{r}/>'
        return (f'<path class="{cls}" d="{d}" fill="currentColor" fill-opacity=".34"{r}/>'
                f'<path d="{d}" fill="url(#gl)"{r}/>'
                f'<path class="{cls}" d="{d}" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/>')
    if dim:
        return f'<path class="{cls}" d="{d}" fill="currentColor" opacity=".32"{r}/>'
    return (f'<path d="{d}" fill="#000" opacity=".28" transform="translate(0 .6)"{r}/>'
            f'<path class="{cls}" d="{d}" fill="currentColor"{r}/>'
            f'<path d="{d}" fill="url(#gl)"{r}/>')


def S(d, w=1.8, cls=TEXT, dim=False):
    """A stroked line."""
    a = f'fill="none" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'
    if dim:
        return f'<path class="{cls}" d="{d}" {a} stroke="currentColor" opacity="{".22" if GLASS else ".32"}"/>'
    if GLASS:
        return f'<path class="{cls}" d="{d}" {a} stroke="currentColor"/>'
    return (f'<path d="{d}" {a} stroke="#000" opacity=".28" transform="translate(0 .6)"/>'
            f'<path class="{cls}" d="{d}" {a} stroke="currentColor"/>'
            f'<path d="{d}" {a} stroke="url(#gl)"/>')


def svg(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">{STYLE}{DEFS}{body}</svg>\n'


ICONS, LINKS = {}, {}


def add(name, body, *aliases):
    ICONS[name] = svg(body)
    for a in (name + "-symbolic",) + aliases:
        LINKS[a] = name
        if not a.endswith("-symbolic"):
            LINKS[a + "-symbolic"] = name


# ------------------------------------------------------------------ volume (plasma-pa)
SPEAKER = "M2.6 8.1H5.6L10 4.3V17.7L5.6 13.9H2.6A1.1 1.1 0 0 1 1.5 12.8V9.2A1.1 1.1 0 0 1 2.6 8.1Z"
W1 = "M13 8.5A3.5 3.5 0 0 1 13 13.5"
W2 = "M15.1 6.4A6.5 6.5 0 0 1 15.1 15.6"
W3 = "M17.2 4.3A9.5 9.5 0 0 1 17.2 17.7"
waves = lambda n, cls=TEXT: "".join(S(w, cls=cls, dim=i >= n) for i, w in enumerate((W1, W2, W3)))
add("audio-volume-muted", F(SPEAKER) + S("M14 8.5L19 13.5M19 8.5L14 13.5", cls=NEG), "audio-volume-muted-rtl")
add("audio-volume-low", F(SPEAKER) + waves(1))
add("audio-volume-medium", F(SPEAKER) + waves(2))
add("audio-volume-high", F(SPEAKER) + waves(3), "audio-volume")
add("audio-volume-high-warning", F(SPEAKER) + waves(2) + S(W3, cls=NEG))
add("audio-volume-high-danger", F(SPEAKER) + waves(3, NEG))

# microphone (shown while an app records)
MIC = "M11 2A3 3 0 0 1 14 5V10A3 3 0 0 1 8 10V5A3 3 0 0 1 11 2Z"
MICSTAND = S("M5.5 10A5.5 5.5 0 0 0 16.5 10M11 15.5V19M8 19.5H14")
add("microphone-sensitivity-muted", F(MIC, dim=True) + S("M5.5 10A5.5 5.5 0 0 0 16.5 10M11 15.5V19M8 19.5H14", dim=True)
    + S("M3.5 3.5L18.5 18.5", cls=NEG))
for lvl in ("low", "medium", "high"):
    add(f"microphone-sensitivity-{lvl}", F(MIC) + MICSTAND)
add("audio-input-microphone", F(MIC) + MICSTAND)

# ------------------------------------------------------------------ network (plasma-nm)
JACK = ("M5 4.5H17A2.5 2.5 0 0 1 19.5 7V15A2.5 2.5 0 0 1 17 17.5H5A2.5 2.5 0 0 1 2.5 15V7A2.5 2.5 0 0 1 5 4.5Z"
        "M7 8.5V12.5H9V14.5H13V12.5H15V8.5Z")
add("network-wired-activated", F(JACK, rule="evenodd") + S("M11 17.5V20.5", w=2), "network-wired")
add("network-wired-disconnected", F(JACK, dim=True, rule="evenodd") + S("M8 8L14 14M14 8L8 14", cls=NEG, w=1.8),
    "network-unavailable", "network-disconnect")

def wifi_arc(r, a=38):
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    return f"M{11 - r*s:.2f} {19 - r*c:.2f}A{r} {r} 0 0 1 {11 + r*s:.2f} {19 - r*c:.2f}"

ARCS = [wifi_arc(r) for r in (4.5, 8.5, 12.5, 16)]
DOT = "M11 17.2A1.8 1.8 0 1 1 11 20.8A1.8 1.8 0 1 1 11 17.2Z"

def wifi(n):  # n = how many of dot + 4 arcs are lit (0..5)
    return F(DOT, dim=n < 1) + "".join(S(a, w=2, dim=n < i + 2) for i, a in enumerate(ARCS))

for pct, n in (("00", 0), ("20", 1), ("40", 2), ("60", 3), ("80", 4), ("100", 5)):
    short = "0" if pct == "00" else pct
    add(f"network-wireless-connected-{pct}", wifi(n), f"network-wireless-{short}", f"network-wireless-{short}-locked")
LINKS["network-wireless"] = "network-wireless-connected-100"
LINKS["network-wireless-symbolic"] = "network-wireless-connected-100"
add("network-wireless-disconnected", wifi(0) + S("M3.5 3.5L18.5 18.5", cls=NEG), "network-wireless-off")
add("network-flightmode-on",
    F("M11 1.8C11.9 1.8 12.5 2.7 12.5 3.7V8.6L20 13V15L12.5 12.8V17.1L14.7 18.7V20.5L11 19.6L7.3 20.5V18.7L9.5 17.1V12.8L2 15V13L9.5 8.6V3.7C9.5 2.7 10.1 1.8 11 1.8Z"),
    "airplane-mode")
add("network-vpn", S("M7 10V7A4 4 0 0 1 15 7V10") + F("M6 10H16A1.5 1.5 0 0 1 17.5 11.5V18A1.5 1.5 0 0 1 16 19.5H6A1.5 1.5 0 0 1 4.5 18V11.5A1.5 1.5 0 0 1 6 10Z")
    + F("M11 12.6A1.5 1.5 0 0 1 11.8 15.4V17H10.2V15.4A1.5 1.5 0 0 1 11 12.6Z", cls=BG))
# mobile broadband bars
def mobile(n):
    out = ""
    for i in range(5):
        h = 3 + i * 3.6
        out += F(f"M{2.5 + i*3.8:.1f} {19.5 - h:.1f}H{5.3 + i*3.8:.1f}V19.5H{2.5 + i*3.8:.1f}Z", dim=i >= n)
    return out
for pct, n in (("0", 0), ("20", 1), ("40", 2), ("60", 3), ("80", 4), ("100", 5)):
    add(f"network-mobile-{pct}", mobile(n))
LINKS["network-mobile-available"] = "network-mobile-100"

# ------------------------------------------------------------------ bluetooth (bluedevil)
RUNE = "M6.5 7L15.5 15L11 19V3L15.5 7L6.5 15"
add("network-bluetooth", S(RUNE, w=1.9), "bluetooth", "preferences-system-bluetooth")
add("network-bluetooth-activated", S(RUNE, w=1.9) + F("M18.5 1.5A2.5 2.5 0 1 1 18.5 6.5A2.5 2.5 0 1 1 18.5 1.5Z", cls=HL),
    "bluetooth-active")
add("network-bluetooth-inactive", S(RUNE, w=1.9, dim=True), "bluetooth-inactive", "bluetooth-disabled")

# ------------------------------------------------------------------ notifications (plasma-workspace)
BELL = ("M11 2.3C11.8 2.3 12.4 2.9 12.4 3.6V4.2C15.3 4.9 17 7.4 17 10.3V14.1L18.8 16.3V17.3H3.2V16.3L5 14.1V10.3"
        "C5 7.4 6.7 4.9 9.6 4.2V3.6C9.6 2.9 10.2 2.3 11 2.3Z")
CLAP = "M8.8 18.6H13.2A2.2 2.2 0 0 1 8.8 18.6Z"
add("notification-inactive", F(BELL) + F(CLAP), "notifications", "notification-progress-inactive")
add("notification-active", F(BELL) + F(CLAP) + F("M17.5 1.2A3.3 3.3 0 1 1 17.5 7.8A3.3 3.3 0 1 1 17.5 1.2Z", cls=HL),
    "notification-new")
add("notifications-disabled", F(BELL, dim=True) + F(CLAP, dim=True) + S("M3 3L19 19"), "notification-disabled")

# ------------------------------------------------------------------ clipboard (klipper)
BOARD = ("M5 4.5H7.5V6.5H14.5V4.5H17A1.5 1.5 0 0 1 18.5 6V19A1.5 1.5 0 0 1 17 20.5H5A1.5 1.5 0 0 1 3.5 19V6"
         "A1.5 1.5 0 0 1 5 4.5Z")
# Only the symbolic name: the tray uses it; plain "klipper" stays Breeze's app icon.
ICONS["klipper-symbolic"] = svg(F(BOARD) + F("M8.5 2H13.5A1.2 1.2 0 0 1 14.7 3.2V6.5H7.3V3.2A1.2 1.2 0 0 1 8.5 2Z")
                                 + S("M7 10.5H15M7 13.5H15M7 16.5H12", w=1.4, cls=BG))

# ------------------------------------------------------------------ removable devices (device notifier)
add("device-notifier", F("M8 2.5H14V7.5H8Z", dim=True) + F("M9.3 4H10.5V5.4H9.3ZM11.5 4H12.7V5.4H11.5Z")
    + F("M7 7.5H15A2 2 0 0 1 17 9.5V18A2.5 2.5 0 0 1 14.5 20.5H7.5A2.5 2.5 0 0 1 5 18V9.5A2 2 0 0 1 7 7.5Z")
    + S("M9 15.5L11 13.5L13 15.5", w=1.5, cls=BG), "drive-removable-media", "media-removable")

# ------------------------------------------------------------------ battery (powerdevil)
def battery(p, charging=False):
    out = S("M3.8 6.5H16.2A1.8 1.8 0 0 1 18 8.3V13.7A1.8 1.8 0 0 1 16.2 15.5H3.8A1.8 1.8 0 0 1 2 13.7V8.3A1.8 1.8 0 0 1 3.8 6.5Z", w=1.5)
    out += F("M18.9 9H19.6A.9.9 0 0 1 20.5 9.9V12.1A.9.9 0 0 1 19.6 13H18.9Z")
    w = 12.4 * p / 100
    if p > 0:
        cls = NEG if p <= 10 and not charging else (POS if charging else TEXT)
        out += F(f"M4.3 8.8H{4.3 + max(w, 1.2):.2f}V13.2H4.3Z", cls=cls, solid=True)
    if charging:
        bolt = "M11.8 3.5L7.2 11.6H10.4L9.4 18.5L14.4 10.2H11.1Z"
        out += f'<path class="{BG}" d="{bolt}" fill="currentColor" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>'
        out += F(bolt)
    return out

for p in range(0, 101, 10):
    n = f"battery-{p:03d}"
    add(n, battery(p), *(("battery-full",) if p == 100 else ()))
    add(n + "-charging", battery(p, True), *(("battery-full-charging",) if p == 100 else ()))
add("battery-missing", S("M3.8 6.5H16.2A1.8 1.8 0 0 1 18 8.3V13.7A1.8 1.8 0 0 1 16.2 15.5H3.8A1.8 1.8 0 0 1 2 13.7V8.3A1.8 1.8 0 0 1 3.8 6.5Z", w=1.5, dim=True)
    + S("M8 9L12 13M12 9L8 13", cls=NEG, w=1.6))

# power profiles (desktops without a battery show this)
add("speedometer", S("M5.3 17.7A8 8 0 1 1 16.7 17.7", w=2) + S("M11 12.5L15 8", w=1.8, cls=HL)
    + F("M11 10.8A1.7 1.7 0 1 1 11 14.2A1.7 1.7 0 1 1 11 10.8Z"), "power-profile-balanced")
add("battery-profile-performance", S("M5.3 17.7A8 8 0 1 1 16.7 17.7", w=2) + S("M11 12.5L16.5 9.5", w=1.8, cls=NEG)
    + F("M11 10.8A1.7 1.7 0 1 1 11 14.2A1.7 1.7 0 1 1 11 10.8Z"), "power-profile-performance")
add("battery-profile-powersave", F("M17.5 3.5C9 3.5 4 7.5 4 13.5C4 15 4.4 16.3 5 17.3C6.5 14 9.5 11.3 13 10C10 12 7.6 14.6 6.3 18.6C7.4 19.3 8.7 19.6 10 19.6C16 19.6 18.5 13.5 17.5 3.5Z", cls=POS),
    "power-profile-power-saver")

# ------------------------------------------------------------------ brightness and night light
def sun(cls=TEXT, dim=False):
    out = F("M11 6.5A4.5 4.5 0 1 1 11 15.5A4.5 4.5 0 1 1 11 6.5Z", cls=cls, dim=dim)
    rays = ""
    for i in range(8):
        a = math.radians(i * 45)
        rays += f"M{11 + 6.8*math.sin(a):.2f} {11 - 6.8*math.cos(a):.2f}L{11 + 9*math.sin(a):.2f} {11 - 9*math.cos(a):.2f}"
    return out + S(rays, w=1.7, cls=cls, dim=dim)

add("brightness-high", sun(), "video-display-brightness", "high-brightness", "brightness")
add("brightness-low", sun(dim=True) + F("M11 8.5A2.5 2.5 0 1 1 11 13.5A2.5 2.5 0 1 1 11 8.5Z"), "low-brightness")
MOON = "M13.8 2.6A8.6 8.6 0 1 0 19.6 15.2A7.2 7.2 0 0 1 13.8 2.6Z"
add("redshift-status-on", F(MOON) + F("M17.2 3.2L17.8 4.6L19.2 5.2L17.8 5.8L17.2 7.2L16.6 5.8L15.2 5.2L16.6 4.6Z", cls=HL),
    "night-light", "night-light-symbolic")
add("redshift-status-off", F(MOON, dim=True), "night-light-disabled")
add("redshift-status-day", sun(), "night-light-day")

# ------------------------------------------------------------------ updates (discover notifier)
RING = "M11 2.5A8.5 8.5 0 1 1 11 19.5A8.5 8.5 0 1 1 11 2.5Z"
UP = "M11 15.5V7M7.5 10.5L11 7L14.5 10.5"
add("update-none", S(RING, w=1.6) + S("M7 11.3L9.8 14L15 8.5", w=1.9))
add("update-low", F(RING, cls=HL) + S(UP, w=2, cls=BG), "update", "system-software-update")
add("update-medium", F(RING, cls=HL) + S(UP, w=2, cls=BG))
add("update-high", F(RING, cls=NEG) + S(UP, w=2, cls=BG), "security-update")

# ------------------------------------------------------------------ media controller
add("media-playback-playing", F("M6.5 3.8L18.5 11L6.5 18.2Z"), "media-playback-start")
add("media-playback-paused", F("M5.5 4H9.5V18H5.5ZM12.5 4H16.5V18H12.5Z"), "media-playback-pause")
add("media-playback-stopped", F("M5 5H17V17H5Z"), "media-playback-stop")


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(OUT, exist_ok=True)
    for name, text in ICONS.items():
        p = os.path.join(OUT, name + ".svg")
        if os.path.islink(p):
            os.remove(p)
        open(p, "w").write(text)
    n = 0
    for alias, target in LINKS.items():
        if alias == target or alias in ICONS:
            continue
        p = os.path.join(OUT, alias + ".svg")
        if os.path.lexists(p):
            if os.path.islink(p):
                os.remove(p)
            else:
                continue
        os.symlink(target + ".svg", p)
        n += 1
    print(f"{len(ICONS)} status icons, {n} links")
