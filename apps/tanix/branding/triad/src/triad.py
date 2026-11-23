"""Tanix triad: production files. Usage: triad.py <out_dir>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iso import C, tri
from isomerge import regions, outlines, path_d, internal_edges, lattice_bounds

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
R = range

# ---------------------------------------------------------------- geometry
TRIAD = tri({(x, 0, 4) for x in R(5)} | {(2, 0, z) for z in R(1, 4)}, (2, 2, 2))
TRIAD_SMALL = tri({(x, 0, 2) for x in R(3)} | {(1, 0, 1)}, (1, 1, 1))   # fewer, chunkier cubes for 16-32 px

BY_FACE = lambda n, p: n
BY_PLANE = lambda n, p: (n, p)

# ---------------------------------------------------------------- colour
INK, PAPER, WHITE = "#15171C", "#F5F3EE", "#FFFFFF"
VIOLET_D, NAVY = "#1B0B33", "#0A1030"
WAYS = {   # top, left, right; tuples are gradients (from, to) across the mark
    "ember":   (("#FFD98A", "#FF9A3C"), ("#FF7A1A", "#F0306E"), "#3F1670"),
    "blue":    ("#C9D8FF", ("#6A9BFF", "#3D6BEA"), "#1A379E"),
    "crimson": ("#FF5C70", "#E3243B", "#2A5A66"),
    "gold":    ("#F4D98A", "#D8AE52", "#8A6420"),
    # The colours of the system's previous cube logo, so the triad fits the existing Tanix blue theme.
    # The Security Edition's build recolours these exact values to red.
    "frost":   (("#FFFFFF", "#E6EEFF"), ("#C9D8FF", "#9DB5F8"), ("#8AA6F2", "#5370D2")),
}
FLAT = {   # flat versions of the gradients, for motion and tiny sizes
    "ember": ("#FFC266", "#F5466A", "#3F1670"),
    "blue": ("#C9D8FF", "#5282F2", "#1A379E"),
}

def geometry(shape, h, x, y):
    """Scale so the mark is h tall with its top-left at (x, y). Returns (cell, s, ox, oy, w)."""
    cell = regions(shape)
    u0, v0, u1, v1 = lattice_bounds(cell)
    s = h / ((v1 - v0) / 2)
    w = (u1 - u0) * C * s
    return cell, s, x - u0 * C * s, y - v0 * s / 2, w

def size_of(shape, h):
    u0, v0, u1, v1 = lattice_bounds(regions(shape))
    return (u1 - u0) * C * h / ((v1 - v0) / 2), h

def mark(way, x, y, h, uid, shape=TRIAD):
    """Return (defs, body, w) for a colourway, drawn as three merged paths (or more for line art)."""
    cell, s, ox, oy, w = geometry(shape, h, x, y)
    defs, body = "", ""
    if way in WAYS:
        loops = outlines(cell, BY_FACE)
        for face, paint in zip(("top", "left", "right"), WAYS[way]):
            if isinstance(paint, tuple):
                gid = f"{uid}{face}"
                defs += (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x:.1f}" y1="{y:.1f}" x2="{x+w:.1f}" y2="{y+h:.1f}">'
                         f'<stop offset="0" stop-color="{paint[0]}"/><stop offset="1" stop-color="{paint[1]}"/></linearGradient>')
                paint = f"url(#{gid})"
            body += f'<path d="{path_d(loops[face], s, ox, oy)}" fill="{paint}"/>'
    elif way.startswith("flat-"):
        loops = outlines(cell, BY_FACE)
        for face, paint in zip(("top", "left", "right"), FLAT[way[5:]]):
            body += f'<path id="{uid}{face}" d="{path_d(loops[face], s, ox, oy)}" fill="{paint}"/>'
    elif way.startswith("line"):
        ink = INK if way == "line" else WHITE
        face_fill = {"top": WHITE, "left": WHITE, "right": "#D5D8DE"} if way == "line" else {"top": NAVY, "left": NAVY, "right": "#22305E"}
        loops = outlines(cell, BY_PLANE)
        sw = max(1.2, s * .085)
        fills = "".join(f'<path d="{path_d(l, s, ox, oy)}" fill="{face_fill[k[0]]}"/>' for k, l in loops.items())
        strokes = "".join(f'<path d="{path_d(l, s, ox, oy)}"/>' for l in loops.values())
        body = fills + f'<g fill="none" stroke="{ink}" stroke-width="{sw:.2f}" stroke-linejoin="round">{strokes}</g>'
    elif way.startswith("mono-"):
        # one colour; the faces are separated by knocked-out lines so it still reads as 3D
        colour = {"mono-ink": INK, "mono-white": WHITE}[way]
        loops = outlines(cell, BY_FACE)
        allp = "".join(path_d(l, s, ox, oy) for l in loops.values())
        segs = "".join(f"M{ox+a[0]*C*s:.2f} {oy+a[1]*s/2:.2f}L{ox+b[0]*C*s:.2f} {oy+b[1]*s/2:.2f}" for a, b in internal_edges(cell, BY_FACE))
        defs += (f'<mask id="{uid}m" maskUnits="userSpaceOnUse" x="{x-10:.1f}" y="{y-10:.1f}" width="{w+20:.1f}" height="{h+20:.1f}">'
                 f'<path d="{allp}" fill="#fff"/><path d="{segs}" stroke="#000" stroke-width="{max(1.0, s*.14):.2f}" stroke-linecap="round"/></mask>')
        body = f'<rect x="{x-10:.1f}" y="{y-10:.1f}" width="{w+20:.1f}" height="{h+20:.1f}" fill="{colour}" mask="url(#{uid}m)"/>'
    elif way.startswith("solid-"):
        colour = {"solid-ink": INK, "solid-white": WHITE}[way]
        loops = outlines(cell, lambda n, p: 0)
        body = f'<path d="{path_d(loops[0], s, ox, oy)}" fill="{colour}"/>'
    return defs, body, w

def svg(w, h, body, label, defs="", vb=None):
    vb = vb or f"0 0 {w:.0f} {h:.0f}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w:.0f}" height="{h:.0f}" role="img" aria-label="{label}">'
            + (f"<defs>{defs}</defs>" if defs else "") + f"{body}</svg>\n")

def save(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)

# ---------------------------------------------------------------- wordmark (same construction as the other rounds)
LETTERS = {
    "T": (84, [(0, 12, 84, 12), (42, 0, 42, 100)]),
    "A": (96, [(4, 118, 48, -18), (92, 118, 48, -18), (24, 72, 72, 72)]),
    "N": (92, [(12, -5, 12, 105), (80, -5, 80, 105), (6, -16, 86, 116)]),
    "I": (24, [(12, -5, 12, 105)]),
    "X": (90, [(2, -16, 88, 116), (88, -16, 2, 116)]),
}
TRACK = 30
WORD_W = sum(w for w, _ in LETTERS.values()) + TRACK * 4

def wordmark(x, y, h, fill, uid):
    s = h / 100; cx = 0; parts = []; clips = ""
    for i, c in enumerate("TANIX"):
        w, lines = LETTERS[c]
        clips += f'<clipPath id="{uid}c{i}"><rect x="{cx}" y="0" width="{w}" height="100"/></clipPath>'
        ls = "".join(f'<line x1="{cx+a}" y1="{b}" x2="{cx+c2}" y2="{d}"/>' for a, b, c2, d in lines)
        parts.append(f'<g clip-path="url(#{uid}c{i})" stroke="{fill}" stroke-width="24" stroke-linecap="square">{ls}</g>')
        cx += w + TRACK
    return f'<defs>{clips}</defs><g transform="translate({x:.1f},{y:.1f}) scale({s:.4f})">{"".join(parts)}</g>'

if __name__ == "__main__":
    # ------------------------------------------------------------ marks: tight viewBox, 1000 units tall
    for shape, tag in ((TRIAD, ""),):
        mw, mh = size_of(shape, 1000)
        for way in list(WAYS) + ["line", "line-white", "mono-ink", "mono-white", "solid-ink", "solid-white"]:
            d, b, _ = mark(way, 0, 0, 1000, f"t{way}", shape)
            save(f"mark/triad{tag}-{way}.svg", svg(mw, mh, b, f"Tanix triad mark{tag.replace('-', ', ')}, {way}", d, f"0 0 {mw:.1f} {mh:.1f}"))

    # ------------------------------------------------------------ app tile and favicons
    def tile(shape, size, bg, way, radius=.225, fill=.66):
        h = size * fill
        mw, _ = size_of(shape, h)
        d, b, _ = mark(way, (size - mw) / 2, (size - h) / 2, h, "tile", shape)
        return svg(size, size, f'<rect width="{size}" height="{size}" rx="{size*radius:.1f}" fill="{bg}"/>' + b, "Tanix", d)
    save("app/tile-ember.svg", tile(TRIAD, 1024, VIOLET_D, "ember"))
    save("app/tile-blue.svg", tile(TRIAD, 1024, NAVY, "blue"))
    save("app/tile-ink.svg", tile(TRIAD, 1024, PAPER, "mono-ink"))
    save("app/favicon-ember.svg", tile(TRIAD, 64, VIOLET_D, "flat-ember", .2, .8))

    # ------------------------------------------------------------ motion: the 3-fold symmetry lets it turn on the spot
    def spin(way, dur=1.5):
        size = 512
        h = 380
        mw, _ = size_of(TRIAD, h)
        _, b, _ = mark(way, (size - mw) / 2, (size - h) / 2 + 6, h, "s")
        top, left, right = FLAT[way[5:]]
        # rotating 120° clockwise carries top -> right, right -> left, left -> top; shade each face for where it lands
        anim = {"top": (top, right), "right": (right, left), "left": (left, top)}
        for face, (a, z) in anim.items():
            b = b.replace(f'fill="{a}"/>',
                          f'fill="{a}"><animate attributeName="fill" values="{a};{a};{z}" keyTimes="0;.35;1" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.6 0 .4 1"/></path>', 1)
        # find the visual centre: the symmetry axis projects to the centre of the hexagon of the shape
        _, _, gx, gy, _ = geometry(TRIAD, h, (size - mw) / 2, (size - h) / 2 + 6)
        cx, cy = gx, gy   # cube-index centre (2,2,2) + .5 projects to lattice (0, 0)
        return svg(size, size,
                   f'<g><animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};0 {cx} {cy};120 {cx} {cy}" keyTimes="0;.35;1" '
                   f'dur="{dur}s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.6 0 .4 1"/>{b}</g>', "Tanix triad turning")
    save("motion/spin-ember.svg", spin("flat-ember"))
    save("motion/spin-blue.svg", spin("flat-blue"))

    def glow(way, dur=2.4):
        """The shape stays still and the light travels round it."""
        size = 512
        h = 380
        mw, _ = size_of(TRIAD, h)
        _, b, _ = mark(way, (size - mw) / 2, (size - h) / 2 + 6, h, "g")
        top, left, right = FLAT[way[5:]]
        seq = {"top": [top, left, right], "left": [left, right, top], "right": [right, top, left]}
        for face, cols in seq.items():
            vals = ";".join(cols + [cols[0]])
            b = b.replace(f'fill="{cols[0]}"/>', f'fill="{cols[0]}"><animate attributeName="fill" values="{vals}" dur="{dur}s" repeatCount="indefinite"/></path>', 1)
        return svg(size, size, b, "Tanix triad with the light moving round it")
    save("motion/glow-ember.svg", glow("flat-ember"))

    # ------------------------------------------------------------ lockups
    def horizontal(way, wfill, bg, fname):
        W, H = 1800, 600
        mh = 380
        mw, _ = size_of(TRIAD, mh)
        wh, gap = 130, 100
        x = (W - (mw + gap + WORD_W * wh / 100)) / 2
        d, b, _ = mark(way, x, (H - mh) / 2, mh, "L")
        save(f"lockups/{fname}.svg", svg(W, H, (f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else "") + b
                                         + wordmark(x + mw + gap, (H - wh) / 2, wh, wfill, "w"), "Tanix", d))
    def stacked(way, wfill, bg, fname):
        W, H = 1200, 1200
        mh, wh = 520, 110
        mw, _ = size_of(TRIAD, mh)
        top = (H - (mh + 110 + wh)) / 2
        d, b, _ = mark(way, (W - mw) / 2, top, mh, "S")
        save(f"lockups/{fname}.svg", svg(W, H, (f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else "") + b
                                         + wordmark((W - WORD_W * wh / 100) / 2, top + mh + 110, wh, wfill, "w"), "Tanix", d))
    horizontal("ember", WHITE, VIOLET_D, "h-ember-on-violet")
    horizontal("ember", INK, PAPER, "h-ember-on-paper")
    horizontal("blue", WHITE, NAVY, "h-blue-on-navy")
    horizontal("mono-ink", INK, None, "h-mono-ink")
    horizontal("mono-white", WHITE, None, "h-mono-white")
    stacked("ember", WHITE, VIOLET_D, "s-ember-on-violet")
    stacked("line", INK, PAPER, "s-line-on-paper")
    stacked("blue", WHITE, NAVY, "s-blue-on-navy")
    print("ok")
