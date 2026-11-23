"""Isometric voxel engine for Tanix marks. Cubes are (x,y,z) ints; +x draws down-right, +y down-left, +z up."""
import itertools

C = 0.8660254

def proj(p, s):
    x, y, z = p
    return ((x - y) * C * s, (x + y) * 0.5 * s - z * s)

FACES = {
    "top":   ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
    "right": ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
    "left":  ((0, 1, 0), [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)]),
}

def bounds(cubes, s=1):
    pts = [proj((x + dx, y + dy, z + dz), s) for x, y, z in cubes for dx, dy, dz in itertools.product((0, 1), repeat=3)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)

def render(cubes, s, fills, ox=0, oy=0, seam=True, outline=None):
    """Return SVG polygons for the visible faces, painter-sorted. fills: dict face->paint."""
    cs = set(cubes)
    out = []
    for x, y, z in sorted(cs, key=lambda c: (c[0] + c[1] + c[2], c[2])):
        for name, (n, corners) in FACES.items():
            if (x + n[0], y + n[1], z + n[2]) in cs:
                continue
            pts = [proj((x + a, y + b, z + c), s) for a, b, c in corners]
            d = " ".join(f"{ox+px:.2f},{oy+py:.2f}" for px, py in pts)
            f = fills[name]
            if outline:
                out.append(f'<polygon points="{d}" fill="{f}" stroke="{outline[0]}" stroke-width="{outline[1]}" stroke-linejoin="round"/>')
            elif seam:
                out.append(f'<polygon points="{d}" fill="{f}" stroke="{f}" stroke-width="{max(1, s*.03):.2f}" stroke-linejoin="round"/>')
            else:
                out.append(f'<polygon points="{d}" fill="{f}"/>')
    return "".join(out)

def rot(c, k):
    """Rotate about the (1,1,1) axis k times: (x,y,z)->(y,z,x)... centred on 0."""
    for _ in range(k % 3):
        c = (c[2], c[0], c[1])
    return c

def tri(piece, centre):
    """3-fold symmetric set from one piece, about the given integer centre."""
    cx, cy, cz = centre
    out = set()
    for k in range(3):
        for x, y, z in piece:
            r = rot((x - cx, y - cy, z - cz), k)
            out.add((r[0] + cx, r[1] + cy, r[2] + cz))
    return out

def render_line(cubes, s, fills, ox=0, oy=0, ink="#111", w=2.0):
    """Faces filled, plus only the real edges (seams between coplanar neighbours are skipped)."""
    cs = set(cubes)
    vis = []
    for x, y, z in cs:
        for name, (n, corners) in FACES.items():
            if (x + n[0], y + n[1], z + n[2]) not in cs:
                vis.append(((x, y, z), name, [(x + a, y + b, z + c) for a, b, c in corners]))
    count = {}
    for _, name, pts in vis:
        for i in range(4):
            k = (name, frozenset((pts[i], pts[(i + 1) % 4])))
            count[k] = count.get(k, 0) + 1
    out = []
    for c, name, pts in sorted(vis, key=lambda v: (sum(v[0]), v[0][2])):
        p2 = [proj(p, s) for p in pts]
        d = " ".join(f"{ox+px:.2f},{oy+py:.2f}" for px, py in p2)
        out.append(f'<polygon points="{d}" fill="{fills[name]}" stroke="{fills[name] if "hatch" not in fills[name] else "none"}" stroke-width="{max(1, s*.03):.2f}" stroke-linejoin="round"/>')
        segs = []
        for i in range(4):
            if count[(name, frozenset((pts[i], pts[(i + 1) % 4])))] == 1:
                a, b = p2[i], p2[(i + 1) % 4]
                segs.append(f"M{ox+a[0]:.2f} {oy+a[1]:.2f}L{ox+b[0]:.2f} {oy+b[1]:.2f}")
        if segs:
            out.append(f'<path d="{"".join(segs)}" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" fill="none"/>')
    return "".join(out)

def render_blocks(cubes, s, fills, ox=0, oy=0, k=0.8, ink=None, w=2.0):
    """Every cube drawn whole and shrunk about its centre, so the shape reads as separate blocks."""
    out = []
    o = (1 - k) / 2
    for x, y, z in sorted(set(cubes), key=lambda c: (sum(c), c[2])):
        for name, (n, corners) in FACES.items():
            pts = [proj((x + o + a * k, y + o + b * k, z + o + c * k), s) for a, b, c in corners]
            d = " ".join(f"{ox+px:.2f},{oy+py:.2f}" for px, py in pts)
            st = f'stroke="{ink}" stroke-width="{w:.2f}"' if ink else f'stroke="{fills[name]}" stroke-width="{max(.8, s*.02):.2f}"'
            out.append(f'<polygon points="{d}" fill="{fills[name]}" {st} stroke-linejoin="round"/>')
    return "".join(out)
