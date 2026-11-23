"""Extra icons for the Tanix Minimal Skue theme, drawn to match its existing icons:
a coloured tray (rounded square with a sunken well) and one glossy object in it.

Covers the apps on the live ISO and a fresh Plasma install that the theme did not
have, so they no longer fall back to Breeze.

Usage (from apps/tanix):
    python3 branding/skue-extras/gen_skue_extras.py modules/tanix/assets/icons/tanix-minimal-skue/scalable/apps

Only SVG that Qt's SVG renderer (SVG Tiny) draws: gradients, paths, transforms,
opacity. No filters, masks, clip paths or patterns."""
import math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MARK_SVG = os.path.join(HERE, "..", "..", "modules", "tanix", "assets", "tanix-mark.svg")

# ------------------------------------------------------------------ shared parts (copied from the theme's own icons)
COMMON = ('<defs><linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/>'
          '<stop offset="0.45" stop-color="#d5d9dd"/><stop offset="0.55" stop-color="#a9afb5"/><stop offset="1" stop-color="#eef0f2"/></linearGradient>'
          '<linearGradient id="brass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff1b8"/><stop offset="0.4" stop-color="#e0b14a"/>'
          '<stop offset="0.7" stop-color="#a8761c"/><stop offset="1" stop-color="#f2d27a"/></linearGradient>'
          '<linearGradient id="clay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="0.55" stop-color="#f0eef5"/>'
          '<stop offset="1" stop-color="#cfcbdc"/></linearGradient>'
          '<linearGradient id="clayside" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0.6"/>'
          '<stop offset="0.3" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.75" stop-color="#000000" stop-opacity="0"/>'
          '<stop offset="1" stop-color="#3a3550" stop-opacity="0.2"/></linearGradient>'
          '<linearGradient id="blackclay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a4f57"/><stop offset="0.5" stop-color="#2c3036"/>'
          '<stop offset="1" stop-color="#16181b"/></linearGradient>'
          '<linearGradient id="gloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.55"/>'
          '<stop offset="0.5" stop-color="#fff" stop-opacity="0.08"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
          '<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="0"/>'
          '<stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.28"/></linearGradient></defs>')

OUTER = "M36 12H92A26 26 0 0 1 118 38V94A26 26 0 0 1 92 120H36A26 26 0 0 1 10 94V38A26 26 0 0 1 36 12Z"
MID = "M38 23H90A17 17 0 0 1 107 40V92A17 17 0 0 1 90 109H38A17 17 0 0 1 21 92V40A17 17 0 0 1 38 23Z"
INNER = "M37 30H91A13 13 0 0 1 104 43V93A13 13 0 0 1 91 106H37A13 13 0 0 1 24 93V43A13 13 0 0 1 37 30Z"


def tray(face, wall, base, well, black_lip=False):
    """face = (top, mid, bottom) of the tray's coloured frame; wall = (top, bottom) of the sunken wall;
    base = the tray's underside; well = SVG drawn in the well (it sits under the wall ring)."""
    f0, f1, f2 = face
    w0, w1 = wall
    d = (f'<defs><linearGradient id="fface" x1="0" y1="12" x2="0" y2="120" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{f0}"/>'
         f'<stop offset="0.45" stop-color="{f1}"/><stop offset="1" stop-color="{f2}"/></linearGradient>'
         '<radialGradient id="fhl" cx="30" cy="22" r="70" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity="0.45"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="fwall" x1="0" y1="23" x2="0" y2="109" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{w0}"/>'
         f'<stop offset="1" stop-color="{w1}"/></linearGradient>'
         '<linearGradient id="fshade" x1="0" y1="30" x2="0" y2="106" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#000" stop-opacity="0.5"/>'
         '<stop offset="0.3" stop-color="#000" stop-opacity="0.12"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="fvig" cx="64" cy="68" r="56" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#000" stop-opacity="0"/>'
         '<stop offset="0.7" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.3"/></radialGradient>'
         '<linearGradient id="lip" x1="0" y1="23" x2="0" y2="109" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#000" stop-opacity="0.35"/>'
         '<stop offset="0.5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="0.7"/></linearGradient>'
         '<linearGradient id="frim" x1="0" y1="12" x2="0" y2="120" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity="0.85"/>'
         '<stop offset="0.3" stop-color="#fff" stop-opacity="0"/><stop offset="0.8" stop-color="#000" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#000" stop-opacity="0.3"/></linearGradient></defs>')
    s = d
    s += ('<rect x="7" y="18" width="114" height="108" rx="30" fill="#000" opacity=".08"/>'
          '<rect x="8.5" y="16" width="111" height="107" rx="28" fill="#000" opacity=".13"/>'
          '<rect x="10" y="15" width="108" height="108" rx="26" fill="#000" opacity=".2"/>')
    s += f'<path d="M36 16H92A26 26 0 0 1 118 42V98A26 26 0 0 1 92 124H36A26 26 0 0 1 10 98V42A26 26 0 0 1 36 16Z" fill="{base}"/>'
    s += well
    s += f'<path d="{OUTER}{MID}" fill="url(#fface)" fill-rule="evenodd"/>'
    s += f'<path d="{OUTER}{MID}" fill="url(#fhl)" fill-rule="evenodd"/>'
    s += ('<path d="M36 13H92A25 25 0 0 1 117 38V94A25 25 0 0 1 92 119H36A25 25 0 0 1 11 94V38A25 25 0 0 1 36 13Z" fill="none" stroke="url(#frim)" stroke-width="2"/>'
          '<path d="M34 13.4H94" stroke="#fff" stroke-opacity=".9" stroke-width="1.1" stroke-linecap="round"/>'
          '<path d="M42 9.5v7.8M38.1 13.4h7.8" stroke="#fff" stroke-opacity=".85" stroke-width=".6" stroke-linecap="round"/>'
          '<circle cx="42" cy="13.4" r="1.3" fill="#fff"/>')
    s += f'<path d="{MID}{INNER}" fill="url(#fwall)" fill-rule="evenodd"/>'
    s += f'<path d="{INNER}" fill="url(#fshade)"/><path d="{INNER}" fill="url(#fvig)"/>'
    s += f'<path d="{MID}" fill="none" stroke="url(#lip)" stroke-width="1.6"/>'
    if black_lip:
        s += f'<path d="{MID}" fill="none" stroke="#000" stroke-width="2.5"/>'
    return s


def well_linear(top, bottom, gid="well"):
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
            f'<stop offset="1" stop-color="{bottom}"/></linearGradient></defs><rect x="19" y="21" width="90" height="90" fill="url(#{gid})"/>')


def well_radial(c0, c1, c2, gid="well"):
    return (f'<defs><radialGradient id="{gid}" cx="0.5" cy="0.45" r="0.75"><stop offset="0" stop-color="{c0}"/>'
            f'<stop offset="0.7" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
            f'<rect x="19" y="21" width="90" height="90" fill="url(#{gid})"/>')


def shadow(cx, cy, w):
    k = w / 50
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{50*k:.1f}" ry="{7.5*k:.1f}" fill="#000" opacity="0.11"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{40*k:.1f}" ry="{5*k:.1f}" fill="#000" opacity="0.19"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{28*k:.1f}" ry="{3*k:.1f}" fill="#000" opacity="0.32"/>')


def lin(gid, stops, x1=0, y1=0, x2=0, y2=1):
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'


def rad(gid, stops, cx=0.5, cy=0.5, r=0.5, fx=None, fy=None):
    f = f' fx="{fx}" fy="{fy}"' if fx is not None else ""
    st = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}"{f}>{st}</radialGradient>'


def sector(cx, cy, r0, r1, a0, a1):
    """Annular sector, angles in degrees, 0 = up, clockwise."""
    def p(r, a):
        t = math.radians(a)
        return cx + r * math.sin(t), cy - r * math.cos(t)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    x0, y0 = p(r1, a0); x1, y1 = p(r1, a1)
    if r0 <= 0:
        return f"M{cx} {cy}L{x0:.2f} {y0:.2f}A{r1} {r1} 0 {large} 1 {x1:.2f} {y1:.2f}Z"
    x2, y2 = p(r0, a1); x3, y3 = p(r0, a0)
    return (f"M{x0:.2f} {y0:.2f}A{r1} {r1} 0 {large} 1 {x1:.2f} {y1:.2f}L{x2:.2f} {y2:.2f}"
            f"A{r0} {r0} 0 {large} 0 {x3:.2f} {y3:.2f}Z")


def tanix_mark(cx, cy, size, prefix):
    """The Tanix triad, taken from the system's own mark file, centred at (cx, cy)."""
    t = open(MARK_SVG).read()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", t, re.S).group(1)
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', inner)
    k = size / 512
    return f'<g transform="translate({cx - 256*k:.2f} {cy - 256*k:.2f}) scale({k:.4f})">{inner}</g>'


def doc(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 128 128">{COMMON}{body}</svg>\n'


ICONS = {}
LINKS = {}


def icon(name, *aliases):
    def reg(fn):
        ICONS[name] = fn
        for a in aliases:
            LINKS[a] = name
        return fn
    return reg


# ------------------------------------------------------------------ Install System (Calamares): an arrow dropping onto a drive
@icon("calamares", "system-installer")
def _():
    s = tray(("#7ea2ff", "#3a66e0", "#2347ac"), ("#0b1a48", "#1f3f99"), "#152f72",
             well_radial("#2a4fae", "#14286a", "#0a1640"))
    s += "<defs>" + lin("arrow", [(0, "#9fe0ff"), (0.4, "#3aa6ff"), (1, "#1662d6")]) \
        + lin("drivetop", [(0, "#ffffff"), (1, "#d8dee6")]) + "</defs>"
    s += shadow(64, 101, 46)
    # drive: top face in perspective, then the front
    s += '<path d="M30 66H98L108 78H20Z" fill="url(#drivetop)"/>'
    s += '<path d="M30 66H98L108 78H20Z" fill="none" stroke="#fff" stroke-width="1"/>'
    s += '<rect x="20" y="78" width="88" height="22" rx="4" fill="url(#chrome)"/>'
    s += '<rect x="20" y="78" width="88" height="22" rx="4" fill="url(#clayside)" opacity=".8"/>'
    s += '<rect x="27" y="84" width="34" height="10" rx="2.5" fill="#14286a"/>'
    s += tanix_mark(34, 89, 9, "dm")
    s += '<rect x="40" y="87" width="17" height="2" rx="1" fill="#9db5f8"/><rect x="40" y="90.5" width="11" height="1.6" rx=".8" fill="#5370d2"/>'
    s += '<circle cx="98" cy="89" r="2.6" fill="#38e07a"/><circle cx="98" cy="89" r="5" fill="#38e07a" opacity=".25"/>'
    s += '<path d="M70 89h18" stroke="#8a929b" stroke-width="1.6" stroke-linecap="round"/>'
    # landing glow on the drive's top
    s += '<ellipse cx="64" cy="72" rx="22" ry="3.6" fill="#3aa6ff" opacity=".35"/>'
    # arrow
    arrow = "M54 12H74A3 3 0 0 1 77 15V40H90A2 2 0 0 1 91.4 43.4L65.4 69.4A2 2 0 0 1 62.6 69.4L36.6 43.4A2 2 0 0 1 38 40H51V15A3 3 0 0 1 54 12Z"
    s += f'<path d="{arrow}" fill="#0c3f8f" transform="translate(1 2.5)" opacity=".55"/>'
    s += f'<path d="{arrow}" fill="url(#arrow)"/>'
    s += f'<path d="{arrow}" fill="url(#clayside)" opacity=".7"/>'
    s += '<path d="M54.5 14.5V41" stroke="#fff" stroke-opacity=".8" stroke-width="1.6" stroke-linecap="round"/>'
    s += '<path d="M40 43.5H52" stroke="#fff" stroke-opacity=".6" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ GParted: a disk platter cut into partitions
@icon("gparted")
def _():
    s = tray(("#ffb08a", "#f2652b", "#bf4316"), ("#3f1205", "#a33c14"), "#8a2f0e",
             well_radial("#5a2410", "#33130a", "#1c0905"))
    cx, cy = 64, 64
    s += "<defs>" + rad("pgl", [(0, "#ffffff"), (1, "#ffffff")], 0.35, 0.25, 0.7) \
        + '<radialGradient id="pshine" cx="50" cy="44" r="40" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>' \
        + '<radialGradient id="pdark" cx="64" cy="64" r="36" gradientUnits="userSpaceOnUse"><stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient>' \
        + "</defs>"
    s += shadow(64, 103, 42)
    s += f'<circle cx="{cx}" cy="{cy+2}" r="41" fill="#000" opacity=".3"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="41" fill="url(#chrome)"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="37" fill="#2a2d33"/>'
    parts = [(0, 128, "#ff8a3d"), (128, 214, "#3fc26f"), (214, 296, "#3a8ef0"), (296, 360, "#e3e6eb")]
    for a0, a1, c in parts:
        s += f'<path d="{sector(cx, cy, 11, 36, a0 + 1.2, a1 - 1.2)}" fill="{c}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="36" fill="url(#pdark)"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="36" fill="url(#pshine)"/>'
    # data tracks
    for r in (17, 23, 29):
        s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#fff" stroke-opacity=".14" stroke-width=".8"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="10" fill="url(#chrome)"/><circle cx="{cx}" cy="{cy}" r="10" fill="none" stroke="#7b828a" stroke-width=".8"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="#2a2d33"/>'
    s += f'<path d="M36 46A34 34 0 0 1 72 30" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ KDE Partition Manager: a drive with a resizable partition bar
@icon("partitionmanager", "org.kde.partitionmanager")
def _():
    s = tray(("#b3a6ff", "#6c55ee", "#4733bd"), ("#1a1050", "#3e2ca8"), "#33228f",
             well_radial("#3d2f8f", "#22195a", "#120c33"))
    s += "<defs>" + lin("pbA", [(0, "#7cc4ff"), (1, "#2a7ae0")]) + lin("pbB", [(0, "#8ff0a6"), (1, "#24a852")]) \
        + lin("pbC", [(0, "#ffc27a"), (1, "#f07a1a")]) + lin("pbD", [(0, "#f2f3f6"), (1, "#c9ced6")]) + "</defs>"
    s += shadow(64, 101, 46)
    s += '<rect x="17" y="40" width="94" height="58" rx="10" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    s += '<rect x="17" y="40" width="94" height="58" rx="10" fill="url(#blackclay)"/>'
    s += '<rect x="17.8" y="40.8" width="92.4" height="56.4" rx="9.3" fill="none" stroke="#fff" stroke-opacity=".22" stroke-width="1.2"/>'
    # partition bar
    s += '<rect x="24" y="52" width="80" height="24" rx="5" fill="#0d0f12"/>'
    segs = [(26, 46, "pbA"), (47, 73, "pbB"), (74, 88, "pbC"), (89, 102, "pbD")]
    for x0, x1, g in segs:
        s += f'<rect x="{x0}" y="54" width="{x1-x0}" height="20" rx="3" fill="url(#{g})"/>'
        s += f'<rect x="{x0}" y="54" width="{x1-x0}" height="9" rx="3" fill="#fff" opacity=".28"/>'
    # resize handle
    s += '<rect x="69.5" y="46" width="8" height="36" rx="4" fill="#000" opacity=".35" transform="translate(.6 1.5)"/>'
    s += '<rect x="69.5" y="46" width="8" height="36" rx="4" fill="url(#chrome)"/>'
    s += '<path d="M72 58v12M75 58v12" stroke="#7b828a" stroke-width="1" stroke-linecap="round"/>'
    # labels and LED
    s += '<rect x="26" y="84" width="26" height="3" rx="1.5" fill="#5a616b"/><rect x="56" y="84" width="16" height="3" rx="1.5" fill="#5a616b"/>'
    s += '<circle cx="100" cy="86" r="2.4" fill="#38e07a"/><circle cx="100" cy="86" r="4.6" fill="#38e07a" opacity=".25"/>'
    return s


# ------------------------------------------------------------------ Filelight: a sunburst of disk usage
@icon("filelight", "org.kde.filelight")
def _():
    s = tray(("#a9b5cc", "#5d6a86", "#3d475d"), ("#11151d", "#3a4459"), "#2f3747",
             well_radial("#2a3142", "#171b25", "#0b0d12"))
    cx, cy = 64, 66
    s += ('<defs><radialGradient id="sbsh" cx="50" cy="46" r="44" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity=".45"/>'
          '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
          '<radialGradient id="sbdk" cx="64" cy="66" r="40" gradientUnits="userSpaceOnUse"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
          '<stop offset="1" stop-color="#000" stop-opacity=".3"/></radialGradient>'
          + rad("sbc", [(0, "#ffffff"), (1, "#cfd5de")], 0.4, 0.35, 0.7) + '</defs>')
    s += shadow(64, 104, 42)
    s += f'<circle cx="{cx}" cy="{cy+2.5}" r="40" fill="#000" opacity=".35"/>'
    ring1 = [(0, 150, "#3a8ef0"), (150, 250, "#ff8a3d"), (250, 315, "#3fc26f"), (315, 360, "#d95bd2")]
    ring2 = [(0, 70, "#62a8ff"), (70, 130, "#9cc8ff"), (150, 215, "#ffae6e"), (250, 300, "#7be09b"), (315, 345, "#ee8ee8")]
    ring3 = [(0, 40, "#a7cdff"), (150, 185, "#ffd0a8"), (250, 270, "#b6f0c7")]
    for a0, a1, c in ring1:
        s += f'<path d="{sector(cx, cy, 13, 24, a0 + 1, a1 - 1)}" fill="{c}"/>'
    for a0, a1, c in ring2:
        s += f'<path d="{sector(cx, cy, 25.5, 33, a0 + 1, a1 - 1)}" fill="{c}"/>'
    for a0, a1, c in ring3:
        s += f'<path d="{sector(cx, cy, 34.5, 40, a0 + 1, a1 - 1)}" fill="{c}"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="40" fill="url(#sbdk)"/><circle cx="{cx}" cy="{cy}" r="40" fill="url(#sbsh)"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="11.5" fill="url(#sbc)"/><circle cx="{cx}" cy="{cy}" r="11.5" fill="none" stroke="#fff" stroke-width="1"/>'
    s += f'<path d="M{cx-5} {cy+1}h10M{cx-5} {cy-3}h10" stroke="#7b8796" stroke-width="1.6" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ Info Center: a processor chip with an "i"
@icon("hwinfo", "org.kde.kinfocenter", "kinfocenter")
def _():
    s = tray(("#7fe8d6", "#16a08c", "#0c6f61"), ("#03241f", "#0f6b5e"), "#0b5a4f",
             well_linear("#0e5a4f", "#062e28"))
    # board traces in the well
    tr = ""
    for y in (36, 48, 84, 96):
        tr += f'<path d="M24 {y}h12l4 4" stroke="#2fd3b6" stroke-opacity=".35" stroke-width="1.2" fill="none"/>'
        tr += f'<path d="M104 {y}h-12l-4 -4" stroke="#2fd3b6" stroke-opacity=".35" stroke-width="1.2" fill="none"/>'
    s += tr
    s += "<defs>" + lin("die", [(0, "#f4f6f9"), (0.5, "#c9ced6"), (1, "#e8ebef")]) + lin("ibadge", [(0, "#7cc4ff"), (1, "#1f6fd6")]) + "</defs>"
    s += shadow(64, 102, 40)
    pins = ""
    for i in range(6):
        p = 41 + i * 9.2
        pins += f'<rect x="{p:.1f}" y="28" width="4.4" height="10" rx="1.2" fill="url(#brass)"/>'
        pins += f'<rect x="{p:.1f}" y="92" width="4.4" height="10" rx="1.2" fill="url(#brass)"/>'
        pins += f'<rect x="26" y="{p:.1f}" width="10" height="4.4" rx="1.2" fill="url(#brass)"/>'
        pins += f'<rect x="92" y="{p:.1f}" width="10" height="4.4" rx="1.2" fill="url(#brass)"/>'
    s += pins
    s += '<rect x="34" y="36" width="60" height="58" rx="7" fill="#000" opacity=".35" transform="translate(0 2)"/>'
    s += '<rect x="34" y="36" width="60" height="58" rx="7" fill="url(#blackclay)"/>'
    s += '<rect x="34.8" y="36.8" width="58.4" height="56.4" rx="6.3" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="1.2"/>'
    s += '<rect x="43" y="45" width="42" height="40" rx="4" fill="url(#die)"/>'
    s += '<circle cx="39.5" cy="88.5" r="2" fill="#6b727c"/>'
    s += '<circle cx="64" cy="65" r="13" fill="url(#ibadge)"/><circle cx="64" cy="65" r="13" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1"/>'
    s += '<circle cx="64" cy="58.5" r="2.4" fill="#fff"/><rect x="61.8" y="62.5" width="4.4" height="10.5" rx="2.2" fill="#fff"/>'
    s += '<path d="M54.5 59A11 11 0 0 1 66 54" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.4" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ Help Center: a lifebuoy on water
@icon("help-browser", "org.kde.khelpcenter", "khelpcenter")
def _():
    s = tray(("#9be9ff", "#26b8e8", "#167fae"), ("#04304a", "#137aa8"), "#0f6890",
             well_linear("#2a9fd6", "#0b4f7a"))
    for y in (44, 58, 92):
        s += f'<path d="M22 {y}q6 -4 12 0t12 0t12 0t12 0t12 0t12 0t12 0" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="1.4"/>'
    cx, cy = 64, 64
    s += ('<defs><radialGradient id="lbsh" cx="52" cy="48" r="44" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff" stop-opacity=".5"/>'
          '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
          '<linearGradient id="lbdk" x1="0" y1="26" x2="0" y2="102" gradientUnits="userSpaceOnUse"><stop offset=".45" stop-color="#000" stop-opacity="0"/>'
          '<stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient>'
          '<radialGradient id="lbtube" cx="64" cy="64" r="38" gradientUnits="userSpaceOnUse"><stop offset=".42" stop-color="#000" stop-opacity=".25"/>'
          '<stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset=".8" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".22"/></radialGradient></defs>')
    s += shadow(64, 104, 42)
    s += f'<path d="{sector(cx, cy + 3, 16, 38, 0, 359.99)}" fill="#000" opacity=".3"/>'
    for i in range(8):
        a0 = -22.5 + i * 45
        c = "#ee3b3b" if i % 2 == 0 else "#fbfbfb"
        s += f'<path d="{sector(cx, cy, 16, 38, a0, a0 + 45)}" fill="{c}"/>'
    ring = sector(cx, cy, 16, 38, 0, 359.99)
    s += f'<path d="{ring}" fill="url(#lbtube)"/><path d="{ring}" fill="url(#lbdk)"/><path d="{ring}" fill="url(#lbsh)"/>'
    # rope on the white bands
    for i in range(4):
        a = 22.5 + i * 90
        s += f'<path d="{sector(cx, cy, 26.2, 27.8, a - 18, a + 18)}" fill="#c9a66b"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="16" fill="none" stroke="#000" stroke-opacity=".2" stroke-width="1"/>'
    s += f'<path d="M34 50A33 33 0 0 1 58 31.5" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="2.2" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ Menu Editor: a menu card and a pencil
@icon("kmenuedit", "org.kde.kmenuedit")
def _():
    s = tray(("#e6a8f5", "#a64fd0", "#7a2fa3"), ("#2b0b3d", "#6e2a94"), "#5e2380",
             well_radial("#5a2a7a", "#371a4c", "#1d0d29"))
    s += "<defs>" + lin("pencil", [(0, "#ffe07a"), (0.5, "#f5b21f"), (1, "#c98a0c")], 0, 0, 1, 0) + "</defs>"
    s += shadow(60, 104, 40)
    g = '<g transform="rotate(-5 60 64)">'
    g += '<rect x="28" y="22" width="62" height="80" rx="7" fill="#000" opacity=".2" transform="translate(1 2.5)"/>'
    g += '<rect x="28" y="22" width="62" height="80" rx="7" fill="url(#clay)"/>'
    rows = [("#3a8ef0", 44), ("#3fc26f", 34), ("#ff8a3d", 40), ("#d95bd2", 30), ("#f2c02a", 38)]
    y = 30
    for i, (c, w) in enumerate(rows):
        if i == 2:
            g += f'<rect x="31" y="{y-3}" width="56" height="15" rx="4" fill="#3a6df0"/>'
            g += f'<rect x="31" y="{y-3}" width="56" height="7" rx="4" fill="#fff" opacity=".22"/>'
            g += f'<rect x="35" y="{y}" width="9" height="9" rx="2.5" fill="#fff"/>'
            g += f'<rect x="48" y="{y+3}" width="{w-10}" height="3.4" rx="1.7" fill="#fff"/>'
        else:
            g += f'<rect x="35" y="{y}" width="9" height="9" rx="2.5" fill="{c}"/>'
            g += f'<rect x="35" y="{y}" width="9" height="4" rx="2" fill="#fff" opacity=".35"/>'
            g += f'<rect x="48" y="{y+3}" width="{w-10}" height="3.4" rx="1.7" fill="#b9bfc9"/>'
        y += 14
    g += '</g>'
    s += g
    # pencil
    p = '<g transform="rotate(40 86 66)">'
    p += '<rect x="80" y="30" width="12" height="56" rx="2" fill="#000" opacity=".25" transform="translate(2 2)"/>'
    p += '<rect x="80" y="30" width="12" height="52" fill="url(#pencil)"/>'
    p += '<rect x="80" y="24" width="12" height="7" rx="2" fill="#ef7a8a"/><rect x="80" y="30" width="12" height="4" fill="url(#chrome)"/>'
    p += '<path d="M80 82h12l-6 12z" fill="#f3d2a2"/><path d="M84 90h4l-2 4z" fill="#333"/>'
    p += '<path d="M83 34v47" stroke="#fff" stroke-opacity=".55" stroke-width="1.4"/>'
    p += '</g>'
    s += p
    return s


# ------------------------------------------------------------------ KWallet Manager: a leather wallet with cards
@icon("kwalletmanager", "org.kde.kwalletmanager", "kwalletmanager2", "kwallet")
def _():
    s = tray(("#86e0b6", "#1fa874", "#117450"), ("#032a1b", "#0f6a47"), "#0c573a",
             well_radial("#155e43", "#0c3a29", "#051a12"))
    s += "<defs>" + lin("leather", [(0, "#c98c55"), (0.5, "#9a5f2d"), (1, "#6e3f18")]) \
        + lin("flap", [(0, "#b57a46"), (1, "#7d4a1f")]) + lin("cardA", [(0, "#7cc4ff"), (1, "#2a6fd6")]) \
        + lin("cardB", [(0, "#ffe27a"), (1, "#e5a514")]) + "</defs>"
    s += shadow(64, 104, 46)
    # cards behind
    s += '<g transform="rotate(-8 50 40)"><rect x="30" y="26" width="46" height="30" rx="4" fill="url(#cardB)"/><rect x="34" y="31" width="10" height="7" rx="1.5" fill="url(#brass)"/></g>'
    s += '<g transform="rotate(6 76 38)"><rect x="52" y="24" width="46" height="30" rx="4" fill="url(#cardA)"/><rect x="52" y="30" width="46" height="5" fill="#173f80" opacity=".8"/></g>'
    # body
    s += '<rect x="18" y="44" width="92" height="56" rx="10" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    s += '<rect x="18" y="44" width="92" height="56" rx="10" fill="url(#leather)"/>'
    s += '<rect x="22" y="48" width="84" height="48" rx="7" fill="none" stroke="#f3d9b0" stroke-opacity=".75" stroke-width="1.3" stroke-dasharray="3 2.4"/>'
    # flap with snap
    s += '<path d="M64 44H100A10 10 0 0 1 110 54V82H76A12 12 0 0 1 64 70Z" fill="#000" opacity=".25" transform="translate(-1.5 1.5)"/>'
    s += '<path d="M64 44H100A10 10 0 0 1 110 54V82H76A12 12 0 0 1 64 70Z" fill="url(#flap)"/>'
    s += '<path d="M67 47.5H99A7.5 7.5 0 0 1 106.5 55V78.5H77A9 9 0 0 1 67.5 69.5Z" fill="none" stroke="#f3d9b0" stroke-opacity=".75" stroke-width="1.2" stroke-dasharray="3 2.4"/>'
    s += '<circle cx="80" cy="63" r="6" fill="url(#brass)"/><circle cx="80" cy="63" r="2.4" fill="#a8761c"/>'
    s += '<path d="M24 46.5H98" stroke="#fff" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ Manual (NixOS manual entry): a Tanix-blue book
@icon("nix-snowflake", "nix-snowflake-white", "nixos-manual")
def _():
    s = tray(("#f8ebcf", "#dcbf8a", "#a9844a"), ("#3a250b", "#8f6a30"), "#7c5a26",
             well_radial("#6f5226", "#46321a", "#24190c"))
    s += "<defs>" + lin("cover", [(0, "#5a86f2"), (0.5, "#2c57cf"), (1, "#1c3c96")]) \
        + lin("pages", [(0, "#fffdf6"), (1, "#e7dfcb")], 0, 0, 1, 0) + "</defs>"
    s += shadow(64, 105, 40)
    s += '<rect x="30" y="18" width="70" height="88" rx="5" fill="#000" opacity=".3" transform="translate(1.5 2.5)"/>'
    # page block
    s += '<path d="M36 22H96A4 4 0 0 1 100 26V100A4 4 0 0 1 96 104H36Z" fill="url(#pages)"/>'
    for y in range(28, 102, 4):
        s += f'<path d="M93 {y}h6" stroke="#c9bea3" stroke-width=".7"/>'
    # cover
    s += '<rect x="28" y="18" width="66" height="86" rx="5" fill="url(#cover)"/>'
    s += '<rect x="28" y="18" width="10" height="86" rx="4" fill="#132c70" opacity=".55"/>'
    s += '<path d="M38.5 19V103" stroke="#fff" stroke-opacity=".25" stroke-width="1"/>'
    s += '<rect x="28" y="18" width="66" height="86" rx="5" fill="url(#clayside)" opacity=".6"/>'
    s += '<path d="M33 20.5H89" stroke="#fff" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round"/>'
    s += tanix_mark(66, 52, 34, "bm")
    s += '<rect x="50" y="76" width="32" height="3.6" rx="1.8" fill="#dbe6ff"/><rect x="55" y="83" width="22" height="2.6" rx="1.3" fill="#9db5f8"/>'
    # ribbon
    s += '<path d="M80 102V114L84 110.5L88 114V102Z" fill="#e2423f"/>'
    return s


# ------------------------------------------------------------------ Emoji Selector: a glossy smiley
@icon("preferences-desktop-emoticons", "org.kde.plasma.emojier")
def _():
    s = tray(("#ffb3c1", "#f2607a", "#bf3754"), ("#3d0614", "#9e2a46"), "#8a2039",
             well_radial("#7a2238", "#4a1222", "#250810"))
    s += ('<defs><radialGradient id="sun" cx="0.42" cy="0.36" r="0.68"><stop offset="0" stop-color="#fff6b0"/>'
          '<stop offset="0.45" stop-color="#ffd32a"/><stop offset="0.85" stop-color="#f2a200"/><stop offset="1" stop-color="#d68100"/></radialGradient></defs>')
    s += shadow(64, 104, 40)
    s += '<circle cx="64" cy="67" r="37" fill="#000" opacity=".3"/>'
    s += '<circle cx="64" cy="64" r="37" fill="url(#sun)"/>'
    s += '<ellipse cx="51" cy="57" rx="5" ry="7.5" fill="#5a3300"/><ellipse cx="77" cy="57" rx="5" ry="7.5" fill="#5a3300"/>'
    s += '<ellipse cx="52.4" cy="54.4" rx="1.8" ry="2.4" fill="#fff"/><ellipse cx="78.4" cy="54.4" rx="1.8" ry="2.4" fill="#fff"/>'
    s += '<ellipse cx="42" cy="73" rx="7" ry="4.5" fill="#ff6f6f" opacity=".35"/><ellipse cx="86" cy="73" rx="7" ry="4.5" fill="#ff6f6f" opacity=".35"/>'
    s += '<path d="M46 72Q64 92 82 72" fill="none" stroke="#5a3300" stroke-width="5" stroke-linecap="round"/>'
    s += '<ellipse cx="52" cy="39" rx="16" ry="8" fill="#fff" opacity=".55" transform="rotate(-20 52 39)"/>'
    return s


# ------------------------------------------------------------------ Qrca: a QR code being scanned
@icon("org.kde.qrca", "qrca")
def _():
    s = tray(("#f1f3f6", "#c3c9d1", "#8d96a2"), ("#2b3038", "#7b838f"), "#6c7480",
             well_radial("#4a515c", "#2c3139", "#16191e"))
    s += shadow(64, 104, 40)
    s += '<rect x="29" y="27" width="70" height="70" rx="8" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    s += '<rect x="29" y="27" width="70" height="70" rx="8" fill="url(#clay)"/>'
    q = ""
    def finder(x, y):
        return (f'<rect x="{x}" y="{y}" width="18" height="18" rx="3" fill="#20242b"/>'
                f'<rect x="{x+3}" y="{y+3}" width="12" height="12" rx="1.5" fill="#fff"/>'
                f'<rect x="{x+5.5}" y="{y+5.5}" width="7" height="7" rx="1" fill="#20242b"/>')
    q += finder(36, 34) + finder(74, 34) + finder(36, 72)
    rnd = random.Random(7)
    for gy in range(14):
        for gx in range(14):
            if (gx < 5 and gy < 5) or (gx > 8 and gy < 5) or (gx < 5 and gy > 8):
                continue
            if rnd.random() < 0.48:
                q += f'<rect x="{36 + gx * 4:.1f}" y="{34 + gy * 4:.1f}" width="3.6" height="3.6" rx=".6" fill="#20242b"/>'
    s += q
    # scan beam
    s += '<rect x="22" y="58" width="84" height="12" rx="6" fill="#ff3b4a" opacity=".12"/>'
    s += '<rect x="22" y="61" width="84" height="6" rx="3" fill="#ff3b4a" opacity=".25"/>'
    s += '<rect x="22" y="63" width="84" height="2" rx="1" fill="#ff4a58"/>'
    s += '<path d="M33 30H95" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ------------------------------------------------------------------ Crashed Processes Viewer: a ladybird
@icon("tools-report-bug", "org.kde.drkonqi")
def _():
    s = tray(("#c4f08f", "#62c22a", "#3a8a10"), ("#0f2e04", "#3c8a12"), "#2f7409",
             well_radial("#3f8f1c", "#245910", "#0f2a06"))
    s += ('<defs><radialGradient id="shell" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="#ff8a7a"/>'
          '<stop offset="0.5" stop-color="#e52b20"/><stop offset="1" stop-color="#9c120c"/></radialGradient>'
          + lin("head", [(0, "#4a4f57"), (1, "#111316")]) + '</defs>')
    s += shadow(64, 106, 38)
    # legs
    legs = ""
    for y, dx in ((60, 6), (74, 9), (88, 6)):
        legs += f'<path d="M40 {y}l-{dx+6} {-4}M88 {y}l{dx+6} {-4}" stroke="#16181b" stroke-width="3" stroke-linecap="round"/>'
    s += legs
    # antennae
    s += '<path d="M58 34Q52 22 44 20M70 34Q76 22 84 20" fill="none" stroke="#16181b" stroke-width="2.4" stroke-linecap="round"/>'
    s += '<circle cx="44" cy="20" r="3" fill="#16181b"/><circle cx="84" cy="20" r="3" fill="#16181b"/>'
    # head
    s += '<ellipse cx="64" cy="42" rx="16" ry="12" fill="url(#head)"/>'
    s += '<ellipse cx="57" cy="40" rx="3.6" ry="3" fill="#fff"/><ellipse cx="71" cy="40" rx="3.6" ry="3" fill="#fff"/>'
    # shell
    s += '<ellipse cx="64" cy="75" rx="30" ry="29" fill="#000" opacity=".3" transform="translate(0 2)"/>'
    s += '<ellipse cx="64" cy="75" rx="30" ry="29" fill="url(#shell)"/>'
    s += '<path d="M64 47V104" stroke="#16181b" stroke-width="2.6"/>'
    for x, y, r in ((50, 64, 5.5), (78, 64, 5.5), (46, 82, 4.5), (82, 82, 4.5), (56, 95, 3.6), (72, 95, 3.6)):
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#16181b"/>'
    s += '<ellipse cx="50" cy="58" rx="9" ry="4.5" fill="#fff" opacity=".55" transform="rotate(-30 50 58)"/>'
    return s


# ------------------------------------------------------------------ htop / btop: a terminal with live bars
@icon("htop", "btop", "org.kde.htop")
def _():
    s = tray(("#7b828c", "#4a5059", "#2c3036"), ("#101214", "#3a3f46"), "#25292e",
             '<defs><radialGradient id="crt" cx="0.5" cy="0.45" r="0.75"><stop offset="0" stop-color="#1b3326"/>'
             '<stop offset="0.7" stop-color="#0e1a13"/><stop offset="1" stop-color="#050a07"/></radialGradient></defs>'
             '<rect x="19" y="21" width="90" height="90" fill="url(#crt)"/>', black_lip=True)
    s += '<path d="M33 41h14" stroke="#5dffa0" stroke-width="3.4" stroke-linecap="round"/><path d="M51 41h8" stroke="#5dffa0" stroke-opacity=".5" stroke-width="3.4" stroke-linecap="round"/>'
    bars = [(34, 22, "#5dffa0"), (44, 34, "#5dffa0"), (54, 18, "#5dffa0"), (64, 44, "#ffd34d"), (74, 28, "#5dffa0"), (84, 50, "#ff6b5d"), (94, 30, "#5dffa0")]
    for x, h, c in bars:
        s += f'<rect x="{x-1}" y="{96-h-1}" width="8" height="{h+2}" rx="2" fill="{c}" opacity=".18"/>'
        s += f'<rect x="{x}" y="{96-h}" width="6" height="{h}" rx="1.4" fill="{c}"/>'
        s += f'<rect x="{x}" y="{96-h}" width="2" height="{h}" rx="1" fill="#fff" opacity=".35"/>'
    s += '<path d="M31 98.5h68" stroke="#5dffa0" stroke-opacity=".35" stroke-width="1"/>'
    s += '<path d="M28 36a10 10 0 0 1 10-6h52a10 10 0 0 1 10 6c-20 6-52 6-72 0z" fill="#fff" opacity=".06"/>'
    return s


# ------------------------------------------------------------------ Code editors (Helix, Vim): a dark editor window
@icon("text-editor-code", "helix", "gvim", "vim")
def _():
    s = tray(("#b0a3ff", "#5b45d6", "#3a2aa3"), ("#130b3d", "#3a2a9e"), "#2f2188",
             well_radial("#3a2f8a", "#221a55", "#100c2b"))
    s += "<defs>" + lin("ed", [(0, "#2c2f3d"), (1, "#181a23")]) + "</defs>"
    s += shadow(64, 104, 44)
    s += '<rect x="20" y="26" width="88" height="74" rx="9" fill="#000" opacity=".35" transform="translate(0 2.5)"/>'
    s += '<rect x="20" y="26" width="88" height="74" rx="9" fill="url(#ed)"/>'
    s += '<path d="M29 26H99A9 9 0 0 1 108 35V38H20V35A9 9 0 0 1 29 26Z" fill="#3a3e50"/>'
    s += '<circle cx="29" cy="32" r="2.2" fill="#8a90a6"/><circle cx="36" cy="32" r="2.2" fill="#8a90a6"/><circle cx="43" cy="32" r="2.2" fill="#8a90a6"/>'
    s += '<rect x="20.8" y="26.8" width="86.4" height="72.4" rx="8.3" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="1.2"/>'
    lines = [(0, [(14, "#c792ea"), (20, "#82aaff")]), (1, [(10, "#89ddff"), (24, "#c3e88d")]), (1, [(18, "#ffcb6b"), (12, "#f78c6c")]),
             (2, [(22, "#c3e88d")]), (1, [(8, "#c792ea"), (16, "#82aaff")]), (0, [(6, "#89ddff")]), (0, [(16, "#c792ea"), (10, "#ffcb6b")])]
    y = 45
    for i, (ind, toks) in enumerate(lines):
        s += f'<rect x="25" y="{y}" width="4" height="3" rx="1" fill="#4a4f66"/>'
        x = 34 + ind * 7
        for w, c in toks:
            s += f'<rect x="{x}" y="{y}" width="{w}" height="3.2" rx="1.6" fill="{c}"/>'
            x += w + 3
        if i == 4:
            s += f'<rect x="{x}" y="{y-2}" width="5" height="7.5" rx="1" fill="#f8f8f2"/>'
        y += 7.6
    s += '<path d="M31 41V96" stroke="#4a4f66" stroke-width=".8"/>'
    return s


# ------------------------------------------------------------------ write
if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(OUT, exist_ok=True)
    for name, fn in ICONS.items():
        open(os.path.join(OUT, name + ".svg"), "w").write(doc(fn()))
    # Plain aliases are symlinks, like the theme's existing ones; existing files are never replaced.
    EXTRA_LINKS = {"xterm-color_48x48": "utilities-terminal", "xterm": "utilities-terminal"}
    for alias, target in LINKS.items():
        p = os.path.join(OUT, alias + ".svg")
        if os.path.lexists(p):
            if os.path.islink(p):
                os.remove(p)
            else:
                continue
        os.symlink(target + ".svg", p)
    for alias, target in EXTRA_LINKS.items():
        p = os.path.join(OUT, alias + ".svg")
        if os.path.lexists(p):
            continue
        os.symlink(target + ".svg", p)
    print(f"{len(ICONS)} icons, {len(LINKS) + 2} links")
