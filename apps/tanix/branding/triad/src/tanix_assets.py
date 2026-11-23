"""Write the triad into the Tanix system module: logo, mark, wallpaper centrepiece and Plymouth images.
Usage: python3 tanix_assets.py <path to apps/tanix>

Uses the "frost" colourway: the exact colours of the old cube logo, so the triad fits the existing blue theme
and the Security Edition's colour swap (in modules/tanix/default.nix) still turns it red."""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from triad import TRIAD, mark, size_of, geometry, outlines, path_d, BY_FACE, C

APP = sys.argv[1]
ASSETS = os.path.join(APP, "modules", "tanix", "assets")

def write(rel, text):
    p = os.path.join(ASSETS, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)

def centred(cx, cy, h, uid):
    mw, _ = size_of(TRIAD, h)
    d, b, _ = mark("frost", cx - mw / 2, cy - h / 2, h, uid)
    return f"<defs>{d}</defs>{b}"

# ---------------------------------------------------------------- tanix-mark.svg: the mark alone, transparent, square
write("tanix-mark.svg",
      '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512" role="img" aria-label="Tanix">'
      + centred(256, 256, 440, "m") + "</svg>\n")

# ---------------------------------------------------------------- tanix-logo.svg: keep the tile, swap the cube for the triad
logo_path = os.path.join(ASSETS, "tanix-logo.svg")
logo = open(logo_path).read()
new_group = f'<g filter="url(#ds)">{centred(512, 512, 560, "logo")}</g>'
logo, n = re.subn(r'<g filter="url\(#ds\)">.*?</g>(?=\n)', lambda m: new_group, logo, count=1, flags=re.S)
if n != 1:
    sys.exit("tanix-logo.svg: could not find the mark group to replace")
logo = logo.replace('aria-label="Tanix distro icon"', 'aria-label="Tanix"')
open(logo_path, "w").write(logo)

# ---------------------------------------------------------------- wallpapers: the centre cube becomes the triad
for name in ("tanix-dark.svg", "tanix-light.svg"):
    p = os.path.join(ASSETS, "wallpapers", name)
    t = open(p).read()
    old = re.search(r'<use href="#cube" transform="translate\(1920,1040\) scale\(1\.15\)"/>|<g id="centre">.*?</g></g>', t, re.S)
    if not old:
        sys.exit(f"{name}: centre mark not found")
    t = t[:old.start()] + f'<g id="centre"><g>{centred(1920, 1040, 660, "wp")}</g></g>' + t[old.end():]
    open(p, "w").write(t)

# ---------------------------------------------------------------- Plymouth: two square images centred on the turning axis
# Flat colours (no gradients) so b turned 120° matches a exactly. Hex values are ones the Security Edition swap knows.
TOP, LEFT, RIGHT = "#FFFFFF", "#9DB5F8", "#5370D2"
def plymouth_image(fills, label):
    h = 1000
    cell, s, ox, oy, w = geometry(TRIAD, h, 0, 0)
    loops = outlines(cell, BY_FACE)
    r = max(math.hypot(u * C * s, v * s / 2) for tri in cell for u, v in tri)
    half = r * 1.03
    body = "".join(f'<path d="{path_d(loops[f], s, ox, oy)}" fill="{fills[f]}"/>' for f in ("top", "left", "right"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{2*half:.0f}" height="{2*half:.0f}" '
            f'viewBox="{ox-half:.2f} {oy-half:.2f} {2*half:.2f} {2*half:.2f}" role="img" aria-label="{label}">{body}</svg>\n')
write("plymouth/triad-a.svg", plymouth_image({"top": TOP, "left": LEFT, "right": RIGHT}, "Tanix triad at rest"))
# turning clockwise by 120° carries the top faces to the right, the right faces to the left, the left faces to the top
write("plymouth/triad-b.svg", plymouth_image({"top": RIGHT, "right": LEFT, "left": TOP}, "Tanix triad, shading after a third of a turn"))
print("ok")
