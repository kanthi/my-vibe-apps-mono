"""Tanix Glass: app icons as pale glass discs with a thin line glyph.

The look: a frosted disc tinted with one colour, sitting in a white bevel ring with a
soft shadow underneath. The rim catches the tint on its sides and goes white at the
top and bottom, a sheen sits on the upper half, and the glyph is a thin rounded line
drawing in a deeper shade of the tint with a faint white emboss under it. The glyphs
are original drawings of generic objects (no app logos).

Every icon is a real file for the 49 hero icons of Tanix Minimal Skue, and every alias
link of that theme is mirrored, so both themes cover the same apps. The tray (menu bar)
icons come from branding/skue-extras/gen_skue_status.py in its glass style.

Usage (from apps/tanix):
    python3 branding/glass-icons/gen_glass.py \\
        modules/tanix/assets/icons/tanix-minimal-skue modules/tanix/assets/icons/tanix-glass

Only SVG that Qt's SVG renderer (SVG Tiny) draws: gradients, paths, transforms,
opacity. No filters, masks, clip paths or patterns."""
import math, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MARK_SVG = os.path.join(HERE, "..", "..", "modules", "tanix", "assets", "tanix-mark.svg")
STATUS_GEN = os.path.join(HERE, "..", "skue-extras", "gen_skue_status.py")

# ------------------------------------------------------------------ tints: rim, ink (glyph), top and bottom of the disc
T = {
    "cyan":   dict(rim="#78cfe3", ink="#1d9cb8", top="#f4fdff", bot="#ccedf6"),
    "sky":    dict(rim="#86b8e6", ink="#2d73c0", top="#f5f9ff", bot="#d5e5f7"),
    "orange": dict(rim="#f5a06a", ink="#ef7a2b", top="#fff9f3", bot="#fde4d0"),
    "pink":   dict(rim="#e597ea", ink="#cf5ad8", top="#fff6fe", bot="#f8daf6"),
    "violet": dict(rim="#b29ff0", ink="#7653d8", top="#f9f6ff", bot="#e3dbfb"),
    "green":  dict(rim="#86d29b", ink="#27984f", top="#f5fff7", bot="#d4f2dc"),
    "red":    dict(rim="#ef9595", ink="#d83c3c", top="#fff7f7", bot="#fad8d8"),
    "amber":  dict(rim="#efc463", ink="#c0860a", top="#fffbf0", bot="#faebc2"),
    "teal":   dict(rim="#74d3c0", ink="#159a82", top="#f3fffc", bot="#cdf1e9"),
    "slate":  dict(rim="#9fb2c6", ink="#20354d", top="#f8fafc", bot="#d9e1ea"),
}

def _mix(a, b, k):
    ca = [int(a[i:i+2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(ca, cb))


for _t in T.values():
    _t["bot"] = _mix(_t["bot"], _t["rim"], .22)

CX, CY = 64, 62          # disc centre (a little high, to leave room for the shadow)
SW = 4.9                 # glyph line width before the glyph is scaled to GS
GS = .84                 # glyph scale around the disc centre (lines end up about 1.6 px at 48 px)


def disc(t):
    return f'''<defs>
<radialGradient id="sh" cx=".5" cy=".5" r=".5"><stop offset=".76" stop-color="#0e2235" stop-opacity=".2"/><stop offset="1" stop-color="#0e2235" stop-opacity="0"/></radialGradient>
<radialGradient id="cs" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#0e2235" stop-opacity=".22"/><stop offset="1" stop-color="#0e2235" stop-opacity="0"/></radialGradient>
<linearGradient id="bev" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#f3f5f8"/><stop offset="1" stop-color="#dfe5ec"/></linearGradient>
<linearGradient id="grv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d3dbe4"/><stop offset=".5" stop-color="#eef1f5"/><stop offset="1" stop-color="#ffffff"/></linearGradient>
<linearGradient id="face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['top']}"/><stop offset=".45" stop-color="{t['top']}"/><stop offset="1" stop-color="{t['bot']}"/></linearGradient>
<radialGradient id="glow" cx=".4" cy=".3" r=".62"><stop offset="0" stop-color="#ffffff" stop-opacity=".9"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
<linearGradient id="rimh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['rim']}"/><stop offset=".3" stop-color="{t['rim']}" stop-opacity=".6"/><stop offset=".5" stop-color="{t['rim']}" stop-opacity="0"/><stop offset=".7" stop-color="{t['rim']}" stop-opacity=".6"/><stop offset="1" stop-color="{t['rim']}"/></linearGradient>
<linearGradient id="rimv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset=".22" stop-color="#ffffff" stop-opacity="0"/><stop offset=".7" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#ffffff"/></linearGradient>
<radialGradient id="sheen" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffffff" stop-opacity=".75"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
</defs>
<circle cx="{CX}" cy="{CY+5}" r="60" fill="url(#sh)"/>
<ellipse cx="{CX}" cy="{CY+51}" rx="36" ry="6" fill="url(#cs)"/>
<circle cx="{CX}" cy="{CY}" r="55" fill="url(#bev)"/>
<circle cx="{CX}" cy="{CY}" r="54.6" fill="none" stroke="#b9c4d0" stroke-opacity=".4" stroke-width=".8"/>
<circle cx="{CX}" cy="{CY}" r="51.4" fill="url(#grv)"/>
<circle cx="{CX}" cy="{CY}" r="49.4" fill="url(#face)"/>
<circle cx="{CX}" cy="{CY}" r="49.4" fill="url(#glow)"/>
<circle cx="{CX}" cy="{CY}" r="47.6" fill="none" stroke="url(#rimh)" stroke-width="4"/>
<circle cx="{CX}" cy="{CY}" r="47.6" fill="none" stroke="url(#rimv)" stroke-width="4"/>
<ellipse cx="{CX}" cy="{CY-30}" rx="31" ry="13" fill="url(#sheen)"/>
'''


def glyph(t, body):
    """The line drawing twice: a faint white emboss 1.2 below, then the ink."""
    a = f'fill="none" stroke-width="{SW}" stroke-linecap="round" stroke-linejoin="round"'
    under = body.replace("INK", "#ffffff").replace("FACE", "#ffffff")
    over = body.replace("INK", t["ink"]).replace("FACE", _mix(t["top"], t["bot"], .5))
    k = f"translate({CX*(1-GS):.2f} {CY*(1-GS):.2f}) scale({GS})"
    return (f'<g {a} stroke="#ffffff" opacity=".8" transform="translate(0 1.1) {k}">{under}</g>'
            f'<g {a} stroke="{t["ink"]}" transform="{k}">{over}</g>')


# ------------------------------------------------------------------ glyph pieces (INK is swapped for the colour)
def L(d):                       # a line
    return f'<path d="{d}"/>'


def S(d, o=.16):                # a line with a soft tinted fill inside
    return f'<path d="{d}" fill="INK" fill-opacity="{o}"/>'


def O(d):                       # a solid backing in the disc colour, so shapes behind are hidden
    return f'<path d="{d}" fill="FACE" stroke="none"/>'


def D(cx, cy, r):               # a solid dot
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="INK" stroke="none"/>'


def C(cx, cy, r, o=0):
    f = f' fill="INK" fill-opacity="{o}"' if o else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}"{f}/>'


def R(x, y, w, h, rx=5, o=0):
    f = f' fill="INK" fill-opacity="{o}"' if o else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"{f}/>'


def arc(cx, cy, r, a0, a1):
    """Arc from angle a0 to a1 in degrees, clockwise, 0 = up."""
    p = lambda a: (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))
    (x0, y0), (x1, y1) = p(a0), p(a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f} {y0:.2f}A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}"


def gear(cx, cy, teeth=8, ro=23, ri=17.5):
    pts = []
    step = 360 / teeth
    for i in range(teeth):
        a = i * step
        for da, r in ((-step * .5, ri), (-step * .22, ri), (-step * .14, ro), (step * .14, ro), (step * .22, ri)):
            ang = math.radians(a + da)
            pts.append(f"{cx + r*math.sin(ang):.2f} {cy - r*math.cos(ang):.2f}")
    return "M" + "L".join(pts) + "Z"


def tanix_mark(cx, cy, size, prefix="m"):
    t = open(MARK_SVG).read()
    inner = re.search(r"<svg[^>]*>(.*)</svg>", t, re.S).group(1)
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', inner)
    # the mark is drawn for dark backgrounds; on pale glass use a deeper blue triad
    for a, b in (("#FFFFFF", "#e4ecff"), ("#E6EEFF", "#b7c9f5"), ("#C9D8FF", "#7f9be8"),
                 ("#9DB5F8", "#5672cf"), ("#8AA6F2", "#3b56b0"), ("#5370D2", "#22357f")):
        inner = inner.replace(f'"{a}"', f'"{b}"')
    k = size / 512
    return f'<g transform="translate({cx - 256*k:.2f} {cy - 256*k:.2f}) scale({k:.4f})">{inner}</g>'


ICONS = {}


def icon(name, tint):
    def reg(fn):
        ICONS[name] = (tint, fn)
        return fn
    return reg


# ------------------------------------------------------------------ the glyphs (drawn around 64,62; roughly x 38-90, y 36-88)
@icon("system-file-manager", "cyan")
def _():
    return (L("M40 78V43.5a4 4 0 0 1 4-4h10.6l5.4 6H80a4 4 0 0 1 4 4V56")
            + S("M40 79.5l6.4-20.6A4.4 4.4 0 0 1 50.6 56h37.5a3 3 0 0 1 2.9 3.9L85 77a4.4 4.4 0 0 1-4.2 3H41a1 1 0 0 1-1-.5z"))


@icon("internet-web-browser", "cyan")
def _():
    return (C(64, 62, 24, .1) + L("M64 38c-7 6.4-10.5 14.4-10.5 24S57 79.6 64 86c7-6.4 10.5-14.4 10.5-24S71 44.4 64 38z")
            + L("M40.5 62h47M44 49.5h40M44 74.5h40"))


@icon("gwenview", "teal")
def _():
    return (R(38, 41, 52, 42, 7, .1) + C(76, 53.5, 4.6, .3)
            + L("M40.5 76.5L54.5 62.5L65 73L71.5 66.5L87.5 80"))


@icon("elisa", "pink")
def _():
    return (L("M57 76V46.5l27-6.5v30") + L("M57 54l27-6.5")
            + C(51.5, 76.5, 6, .22) + C(78.5, 70.5, 6, .22))


@icon("multimedia-video-player", "red")
def _():
    return R(37, 42, 54, 40, 9, .08) + S("M58 52.5v19.4a1 1 0 0 0 1.5.8l15.5-9.7a1 1 0 0 0 0-1.7l-15.5-9.6a1 1 0 0 0-1.5.8z", .3)


@icon("kdenlive", "orange")
def _():
    return (R(40, 56, 48, 28, 5, .1)
            + S("M40.4 55.6l-1.6-8.4a2 2 0 0 1 1.6-2.3l42.2-7.6a2 2 0 0 1 2.3 1.6l1.5 8.4z", .08)
            + L("M52.5 43.4l6.2 9.4M65.3 41.1l6.2 9.4M78 38.8l6.2 9.4") + L("M48 68h32M48 76h18"))


@icon("com.obsproject.Studio", "red")
def _():
    return R(36, 48, 38, 30, 7, .1) + S("M74 58.5l15.2-8.2a1 1 0 0 1 1.5.9v23.6a1 1 0 0 1-1.5.9L74 67.5z", .1) + D(47, 58, 3.6)


@icon("internet-chat", "pink")
def _():
    return (S("M52 41h30a5 5 0 0 1 5 5v14a5 5 0 0 1-5 5h-1v6l-7-6", .1)
            + O("M44 52h28a5 5 0 0 1 5 5v15a5 5 0 0 1-5 5H56l-9 7v-7h-3a5 5 0 0 1-5-5V57a5 5 0 0 1 5-5z") + S("M44 52h28a5 5 0 0 1 5 5v15a5 5 0 0 1-5 5H56l-9 7v-7h-3a5 5 0 0 1-5-5V57a5 5 0 0 1 5-5z", .22)
            + D(50.5, 64.5, 2.6) + D(58, 64.5, 2.6) + D(65.5, 64.5, 2.6))


@icon("internet-mail", "sky")
def _():
    return R(37, 43, 54, 38, 7, .1) + L("M40 47.5l21.6 16.4a4 4 0 0 0 4.8 0L88 47.5") + L("M40.5 78l16-14.5M87.5 78l-16-14.5")


@icon("office-calendar", "red")
def _():
    dots = "".join(D(x, y, 2.7) for y in (67, 77) for x in (51, 64, 77) if (x, y) != (77, 77))
    return (R(38, 43, 52, 44, 7, .06) + S("M38 57V50a7 7 0 0 1 7-7h38a7 7 0 0 1 7 7v7z", .2)
            + L("M52 38v10M76 38v10") + dots + R(72.5, 72.5, 9, 9, 2.5, .3))


@icon("kclock", "orange")
def _():
    ticks = "".join(D(64 + 19 * math.sin(math.radians(a)), 62 - 19 * math.cos(math.radians(a)), 1.9) for a in (0, 90, 180, 270))
    return C(64, 62, 25, .1) + ticks + L("M64 49v13l9 6.5") + D(64, 62, 2.6)


@icon("kweather", "sky")
def _():
    rays = "".join(L(f"M{52 + 13*math.sin(math.radians(a)):.1f} {50 - 13*math.cos(math.radians(a)):.1f}"
                     f"L{52 + 17.5*math.sin(math.radians(a)):.1f} {50 - 17.5*math.cos(math.radians(a)):.1f}")
                   for a in (-90, -45, 0, 45))
    return (C(52, 50, 8, .25) + rays
            + S("M50 84h29a11 11 0 0 0 1.4-21.9A15 15 0 0 0 52 66.3 9 9 0 0 0 50 84z", .14))


@icon("accessories-calculator", "amber")
def _():
    keys = "".join(D(x, y, 2.9) for y in (64, 73.5) for x in (53, 64, 75)) + D(53, 83, 2.9) + D(64, 83, 2.9)
    return R(42, 37, 44, 51, 8, .06) + R(49, 44, 30, 11, 3, .22) + keys + L("M75 79.5v7")


@icon("accessories-text-editor", "sky")
def _():
    return (R(41, 43, 46, 45, 7, .08) + L("M52 37v11M64 37v11M76 37v11")
            + L("M50 60h28M50 69h28M50 78h17"))


@icon("kate", "violet")
def _():
    return (S("M46 38h22l10 10v12M58 86H46a5 5 0 0 1-5-5V43a5 5 0 0 1 5-5", .06) + L("M68 38v7a3 3 0 0 0 3 3h7")
            + L("M49 55h17M49 63h22M49 71h12")
            + S("M66 86.5l1.6-7.4L84 62.7a3.3 3.3 0 0 1 4.7 0l.6.6a3.3 3.3 0 0 1 0 4.7L72.9 84.4z", .2))


@icon("libreoffice-writer", "sky")
def _():
    return (S("M47 37h22.5L83 50.5V83a5 5 0 0 1-5 5H47a5 5 0 0 1-5-5V42a5 5 0 0 1 5-5z", .07)
            + L("M69.5 37v9a4.5 4.5 0 0 0 4.5 4.5h9") + L("M51 52h11") + L("M51 62h23M51 70h23M51 78h15"))


@icon("libreoffice-calc", "green")
def _():
    return (R(37, 40, 54, 44, 7, .06) + S("M37 54V47a7 7 0 0 1 7-7h40a7 7 0 0 1 7 7v7z", .2)
            + L("M37 54h54M37 69h54M55 40v44M73 40v44") + R(74.5, 70.5, 15, 12, 1.5, .28).replace('rx="1.5"', 'rx="1.5" stroke="none"'))


@icon("libreoffice-impress", "orange")
def _():
    return (R(37, 39, 54, 36, 6, .08) + L("M64 75v8M53 87l5-12M75 87l-5-12")
            + L("M50 66v-7M59 66V51M68 66v-10M77 66V48"))


@icon("applications-graphics", "pink")
def _():
    return (S("M64 38a24 24 0 1 0 0 48c4.5 0 6-3.4 4-7.2s.2-8.3 5-8.3h6.3a8.7 8.7 0 0 0 8.7-8.7C88 48.6 77.3 38 64 38z", .1)
            + C(52, 54, 3.8, .5) + C(64, 47.5, 3.8, .5) + C(76, 52.5, 3.8, .5) + C(49.5, 67, 3.8, .5))


@icon("inkscape", "violet")
def _():
    return (L("M42 80C48 52 76 74 86 44") + L("M42 80L52 54M86 44L78 72").replace("<path", '<path stroke-width="2.4"')
            + R(37.5, 75.5, 9, 9, 2, .3) + R(81.5, 39.5, 9, 9, 2, .3) + C(52, 54, 3.4, .5) + C(78, 72, 3.4, .5))


@icon("applications-games", "violet")
def _():
    return (S("M50.5 49h27a12 12 0 0 1 11.8 9.9l3 16.4a6.2 6.2 0 0 1-10.5 5.4L76 74.4H52l-5.8 6.3a6.2 6.2 0 0 1-10.5-5.4l3-16.4A12 12 0 0 1 50.5 49z", .1)
            + L("M51 57.5v11M45.5 63h11") + D(75.5, 59.5, 3) + D(82, 66, 3))


@icon("ktorrent", "green")
def _():
    return L("M53 39v42M43.5 71.5L53 81l9.5-9.5") + L("M75 85V43M65.5 52.5L75 43l9.5 9.5")


@icon("keepassxc", "green")
def _():
    return (L("M50.5 58v-7.5a13.5 13.5 0 0 1 27 0V58") + R(43, 58, 42, 30, 7, .14)
            + C(64, 70, 3.8, .5) + L("M64 74v6"))


@icon("kwalletmanager", "amber")
def _():
    return (L("M41 51.5l31-12.4a3.5 3.5 0 0 1 4.8 3.2v7.4")
            + S("M41 50h43a5 5 0 0 1 5 5v25a5 5 0 0 1-5 5H46a5 5 0 0 1-5-5z", .08)
            + S("M89 60H77a7 7 0 0 0 0 14h12z", .22) + D(77.5, 67, 2.6))


@icon("ark", "amber")
def _():
    return (R(37, 40, 54, 13, 4, .22) + S("M41.5 53v26a6 6 0 0 0 6 6h33a6 6 0 0 0 6-6V53", .07)
            + L("M57 64h14"))


@icon("filelight", "teal")
def _():
    a = lambda r, a0, a1, w, o=1: f'<path d="{arc(64, 62, r, a0, a1)}" stroke-width="{w}" stroke-opacity="{o}"/>'
    return (C(64, 62, 7, .3) + a(15, 8, 160, 6) + a(15, 172, 300, 6, .55) + a(15, 312, 356, 6, .3)
            + a(24.5, 10, 95, 6) + a(24.5, 107, 140, 6, .7) + a(24.5, 152, 250, 6, .45) + a(24.5, 262, 348, 6, .8))


@icon("partitionmanager", "teal")
def _():
    return (C(64, 62, 25, .06) + S(f"M64 62V37A25 25 0 0 1 85.65 74.5Z", .25) + C(64, 62, 4, .5))


@icon("gparted", "green")
def _():
    return (R(36, 46, 56, 33, 7, .07) + R(44, 53, 40, 9, 2.5, .2) + L("M58 53v9M71 53v9")
            + L("M45 71h18") + D(80, 71, 2.8))


@icon("utilities-system-monitor", "pink")
def _():
    return (L("M60 38H49a10 10 0 0 0-10 10v28a10 10 0 0 0 10 10h30a10 10 0 0 0 10-10V48a10 10 0 0 0-10-10h-11")
            + L("M47 63h7l4.5-9 7 17 4.5-8H81"))


@icon("htop", "green")
def _():
    return R(37, 41, 54, 43, 7, .06) + "".join(L(f"M{x} 75V{y}") for x, y in ((48, 66), (56, 53), (64, 60), (72, 50), (80, 58)))


@icon("utilities-terminal", "slate")
def _():
    return S("M44 39h40a7 7 0 0 1 7 7v32a7 7 0 0 1-7 7H44a7 7 0 0 1-7-7V46a7 7 0 0 1 7-7z", .07) + L("M48 55l9 8-9 8") + L("M63 72h16")


@icon("text-editor-code", "violet")
def _():
    return L("M51 50L39 62l12 12M77 50l12 12-12 12") + L("M68.5 43.5L59.5 80.5")


@icon("hwinfo", "slate")
def _():
    pins = "".join(L(f"M{x} 38.5v5M{x} 80.5v5") for x in (55, 64, 73)) + "".join(L(f"M40.5 {y}h5M82.5 {y}h5") for y in (53, 62, 71))
    return R(45.5, 43.5, 37, 37, 7, .1) + pins + D(64, 54, 2.8) + L("M64 61v11")


@icon("help-browser", "sky")
def _():
    return C(64, 62, 25, .1) + L("M55.8 55a8.4 8.4 0 1 1 12 7.6c-2.3 1.1-3.8 2.9-3.8 5.4v1.5") + D(64, 77.5, 3)


@icon("nix-snowflake", "cyan")
def _():
    return (S("M64 47c-6.4-5.4-14.4-7.4-24-6.4v38c9.6-1 17.6 1 24 6.4z", .1)
            + S("M64 47c6.4-5.4 14.4-7.4 24-6.4v38c-9.6-1-17.6 1-24 6.4z", .2)
            + L("M46 52.5c5-.2 9 .7 12 2.6M46 61.5c5-.2 9 .7 12 2.6M70 55.1c3-1.9 7-2.8 12-2.6M70 64.1c3-1.9 7-2.8 12-2.6"))


@icon("okular", "red")
def _():
    return (S("M44 37h25a5 5 0 0 1 5 5v8M58 85H44a5 5 0 0 1-5-5V42a5 5 0 0 1 5-5", .06)
            + L("M47 50h19M47 58h14M47 66h9") + C(74, 70, 10, .16) + L("M81.3 77.3l7.5 7.5"))


@icon("org.kde.qrca", "slate")
def _():
    fz = lambda x, y: R(x, y, 15, 15, 3.5) + D(x + 7.5, y + 7.5, 3)
    mods = "".join(R(x - 2.2, y - 2.2, 4.4, 4.4, 1).replace("<rect", '<rect fill="INK" stroke="none"')
                   for x, y in ((68, 72), (76, 72), (84, 72), (72, 80), (84, 82), (68, 86), (76, 86), (64, 64), (72, 64)))
    return fz(40, 38) + fz(73, 38) + fz(40, 71) + mods


@icon("plasmadiscover", "sky")
def _():
    return (S("M42.5 52h43l-3.2 29.6a5 5 0 0 1-5 4.4H50.7a5 5 0 0 1-5-4.4z", .12)
            + L("M54.5 58v-10a9.5 9.5 0 0 1 19 0v10"))


@icon("preferences-desktop-emoticons", "amber")
def _():
    return C(64, 62, 25, .14) + D(55.5, 56.5, 3.1) + D(72.5, 56.5, 3.1) + L("M53.5 68.5a12.5 12.5 0 0 0 21 0")


@icon("preferences-system", "slate")
def _():
    return S(gear(64, 62), .1) + C(64, 62, 7.5)


@icon("skanpage", "teal")
def _():
    return (L("M40 55.5L84 42.5") + R(37, 59, 54, 25, 6, .1) + L("M45 67.5h38").replace("<path", '<path stroke-opacity=".55"')
            + D(81, 76.5, 2.6) + L("M45 76.5h13"))


@icon("spectacle", "violet")
def _():
    return (L("M39 52v-6a7 7 0 0 1 7-7h6M76 39h6a7 7 0 0 1 7 7v6M89 72v6a7 7 0 0 1-7 7h-6M52 85h-6a7 7 0 0 1-7-7v-6")
            + C(64, 62, 11, .16) + D(64, 62, 3.4))


@icon("kdeconnect", "teal")
def _():
    return (R(41, 38, 25, 48, 6, .1) + L("M50 44.5h7") + D(53.5, 79, 2.4)
            + L("M74 54a11 11 0 0 1 0 16M80.5 48a19.5 19.5 0 0 1 0 28"))


@icon("kmenuedit", "slate")
def _():
    return (D(44, 46, 2.8) + D(44, 57.5, 2.8) + D(44, 69, 2.8) + L("M52 46h28M52 57.5h24M52 69h12")
            + S("M65 86.5l1.6-7.4L83 62.7a3.3 3.3 0 0 1 4.7 0l.6.6a3.3 3.3 0 0 1 0 4.7L71.9 84.4z", .2))


@icon("krdc", "sky")
def _():
    return (R(37, 39, 54, 36, 6, .08) + L("M55 87h18M64 75v12")
            + L("M56.5 65l14-14M60 51h10.5v10.5"))


@icon("tools-report-bug", "red")
def _():
    return (S("M64 50c7.2 0 11.5 6 11.5 14.5S70.5 84 64 84s-11.5-11-11.5-19.5S56.8 50 64 50z", .14)
            + L("M57 51.5a7 7 0 0 1 14 0") + L("M64 60v24") + L("M52.5 62H44M52.5 72.5L45 77M75.5 62H84M75.5 72.5L83 77M54.5 54L48 49M73.5 54L80 49"))


@icon("virt-manager", "sky")
def _():
    return (R(48, 37, 42, 32, 6).replace("<rect", '<rect stroke-opacity=".5"')
            + O("M44 49h32a6 6 0 0 1 6 6v24a6 6 0 0 1-6 6H44a6 6 0 0 1-6-6V55a6 6 0 0 1 6-6z") + S("M44 49h32a6 6 0 0 1 6 6v24a6 6 0 0 1-6 6H44a6 6 0 0 1-6-6V55a6 6 0 0 1 6-6z", .12)
            + L("M38 58h44") + D(44, 53.5, 1.7) + D(49.5, 53.5, 1.7))


@icon("calamares", "sky")
def _():
    return (L("M64 37v28M53.5 54.5L64 65l10.5-10.5")
            + S("M40 66v12a6 6 0 0 0 6 6h36a6 6 0 0 0 6-6V66", .1) + D(79, 76, 2.6))


@icon("start-here-kde-plasma", "slate")
def _():
    return ""                       # the Tanix mark is drawn on top in build()


def build(name):
    tint, fn = ICONS[name]
    t = T[tint]
    body = disc(t) + glyph(t, fn())
    if name == "start-here-kde-plasma":
        body += tanix_mark(64, 62, 58)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 128 128">{body}</svg>\n'


INDEX = """[Icon Theme]
Name=Tanix Glass
Comment=Frosted glass discs with thin line glyphs; everything else falls back to Breeze
Inherits=breeze,hicolor
Example=system-file-manager
DisplayDepth=32
LinkOverlay=link
LockOverlay=lockoverlay
ShareOverlay=share
ZipOverlay=zip
FollowsColorScheme=true

Directories=scalable/apps,scalable/status

[scalable/apps]
Size=48
Context=Applications
Type=Scalable
MinSize=16
MaxSize=512

[scalable/status]
Size=22
Context=Status
Type=Scalable
MinSize=8
MaxSize=512
"""


if __name__ == "__main__":
    SKUE, OUT = sys.argv[1], sys.argv[2]
    apps = os.path.join(OUT, "scalable", "apps")
    os.makedirs(apps, exist_ok=True)
    open(os.path.join(OUT, "index.theme"), "w").write(INDEX)
    for name in ICONS:
        p = os.path.join(apps, name + ".svg")
        if os.path.islink(p):
            os.remove(p)
        open(p, "w").write(build(name))
    # mirror every alias link of the Skue theme
    src = os.path.join(SKUE, "scalable", "apps")
    n = 0
    for f in sorted(os.listdir(src)):
        s = os.path.join(src, f)
        if not os.path.islink(s):
            if f[:-4] not in ICONS:
                sys.exit(f"Skue has a real icon Glass does not draw: {f}")
            continue
        target = os.readlink(s)
        if not os.path.exists(os.path.join(apps, target)):
            sys.exit(f"missing target {target} for {f}")
        p = os.path.join(apps, f)
        if os.path.lexists(p):
            if not os.path.islink(p):
                continue
            os.remove(p)
        os.symlink(target, p)
        n += 1
    print(f"{len(ICONS)} app icons, {n} links")
    # tray icons: the Skue status set in its glass style
    env = dict(os.environ, TANIX_TRAY_STYLE="glass")
    subprocess.run([sys.executable, STATUS_GEN, os.path.join(OUT, "scalable", "status")], env=env, check=True)
