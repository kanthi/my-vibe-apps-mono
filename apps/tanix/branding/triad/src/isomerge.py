"""Seam-free isometric rendering: every visible face is split into triangles of the isometric lattice,
painted far-to-near, then same-region triangles are merged and their outlines traced into single paths.
Lattice coordinates: u = x - y, v = x + y - 2z; screen = (u * C * s, v * s / 2)."""
from collections import defaultdict
from iso import C, FACES

def _uv(p):
    x, y, z = p
    return (x - y, x + y - 2 * z)

def _tris(corners):
    p = [_uv(c) for c in corners]
    if abs(p[0][0] - p[2][0]) <= 1:      # diagonal p0-p2 is a lattice edge
        return [(p[0], p[1], p[2]), (p[0], p[2], p[3])]
    return [(p[1], p[2], p[3]), (p[1], p[3], p[0])]

def _ccw(t):
    (a, b), (c, d), (e, f) = t
    area = (c - a) * (f - b) - (d - b) * (e - a)
    return t if area > 0 else (t[0], t[2], t[1])

def regions(cubes):
    """Map each lattice triangle to the (face, plane) that is visible there."""
    cs = set(cubes)
    cell = {}
    for x, y, z in sorted(cs, key=lambda c: (sum(c), c[2])):
        for name, (n, corners) in FACES.items():
            if (x + n[0], y + n[1], z + n[2]) in cs:
                continue
            plane = {"top": z + 1, "right": x + 1, "left": y + 1}[name]
            for t in _tris([(x + a, y + b, z + c) for a, b, c in corners]):
                cell[frozenset(t)] = (name, plane, _ccw(t))
    return cell

def outlines(cell, key):
    """Trace outlines of each region; key(name, plane) chooses what counts as one region. Returns {region: [loops]}."""
    owner = {}
    for tri, (name, plane, t) in cell.items():
        owner[tri] = key(name, plane)
    edge_owner = defaultdict(list)
    for tri, (name, plane, t) in cell.items():
        k = owner[tri]
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            edge_owner[frozenset((a, b))].append(k)
    loops = defaultdict(list)
    nxt = defaultdict(lambda: defaultdict(list))
    for tri, (name, plane, t) in cell.items():
        k = owner[tri]
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if edge_owner[frozenset((a, b))].count(k) == 1:
                nxt[k][a].append(b)
    for k, graph in nxt.items():
        while any(graph.values()):
            start = next(a for a, bs in graph.items() if bs)
            loop = [start]
            cur = start
            while True:
                b = graph[cur].pop()
                if b == start:
                    break
                loop.append(b)
                cur = b
            loops[k].append(_simplify(loop))
    return loops

def _simplify(loop):
    out = []
    n = len(loop)
    for i in range(n):
        a, b, c = loop[i - 1], loop[i], loop[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) != 0:
            out.append(b)
    return out

def path_d(loops, s, ox, oy):
    parts = []
    for loop in loops:
        pts = [(ox + u * C * s, oy + v * s / 2) for u, v in loop]
        parts.append("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z")
    return "".join(parts)

def internal_edges(cell, key):
    """Segments between two different regions (not the outer silhouette)."""
    owner = {tri: key(n, p) for tri, (n, p, t) in cell.items()}
    by_edge = defaultdict(set)
    for tri, (n, p, t) in cell.items():
        for i in range(3):
            by_edge[frozenset((t[i], t[(i + 1) % 3]))].add(owner[tri])
    count = defaultdict(int)
    for tri, (n, p, t) in cell.items():
        for i in range(3):
            count[frozenset((t[i], t[(i + 1) % 3]))] += 1
    return [tuple(e) for e, ks in by_edge.items() if count[e] == 2 and len(ks) == 2]

def lattice_bounds(cell):
    us = [u for tri in cell for u, v in tri]
    vs = [v for tri in cell for u, v in tri]
    return min(us), min(vs), max(us), max(vs)
