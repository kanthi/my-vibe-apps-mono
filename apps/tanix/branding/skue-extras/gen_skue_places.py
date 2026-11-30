"""Place icons (trash) for Tanix Minimal Skue, Qt SVG Tiny compatible.

Draws user-trash.svg and user-trash-full.svg in the skeuomorphic style
matching the Cutefish/macOS-style dock trash can, without filters or masks.

Usage (from apps/tanix):
    python3 branding/skue-extras/gen_skue_places.py modules/tanix/assets/icons/tanix-minimal-skue/scalable/places
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_skue_extras import doc, lin, shadow


def trash_body(full=False):
    s = (
        "<defs>"
        + lin("bin", [(0, "#f5f7fa"), (0.35, "#dce2ea"), (0.75, "#b7c0cc"), (1, "#cbd2dc")], 0, 0, 1, 0)
        + lin("rim", [(0, "#ffffff"), (0.5, "#cfd6e0"), (1, "#f0f3f7")], 0, 0, 1, 0)
        + lin("inside", [(0, "#646d7a"), (1, "#9aa3b0")], 0, 0, 0, 1)
        + lin("paper1", [(0, "#ffffff"), (1, "#dce3ec")], 0, 0, 0, 1)
        + lin("paper2", [(0, "#f6f8fb"), (1, "#cfd7e3")], 0, 0, 0, 1)
        + "</defs>"
    )
    # Soft floor shadow
    s += shadow(64, 114, 34)
    # Back rim & inner well
    s += '<ellipse cx="64" cy="28" rx="34" ry="9.5" fill="url(#rim)" stroke="#9fa8b5" stroke-width="1.2"/>'
    s += '<ellipse cx="64" cy="28.5" rx="30" ry="7.2" fill="url(#inside)"/>'
    if full:
        # Crumpled paper sheets sitting inside the rim
        s += '<path d="M40 28 L46 15 L60 19 L58 31 Z" fill="url(#paper2)" stroke="#b8c2d0" stroke-width="1"/>'
        s += '<path d="M55 29 L63 13 L79 18 L73 31 Z" fill="url(#paper1)" stroke="#b8c2d0" stroke-width="1"/>'
        s += '<path d="M70 30 L78 17 L89 23 L83 31 Z" fill="url(#paper2)" stroke="#b8c2d0" stroke-width="1"/>'
        s += '<path d="M48 29 L56 21 L69 24 L65 31 Z" fill="#ffffff" opacity="0.9"/>'
    # Tapered metallic/frosted bin body
    s += (
        '<path d="M30 28 C30 33.5 98 33.5 98 28 L90 104 C89.2 110 38.8 110 38 104 Z" '
        'fill="url(#bin)" stroke="#9aa4b2" stroke-width="1.2"/>'
    )
    # Subtle vertical ribs for depth
    for x0, x1 in ((44, 48), (54, 56), (64, 64), (74, 72), (84, 80)):
        s += f'<path d="M{x0} 37 L{x1} 102" stroke="#8993a2" stroke-opacity="0.32" stroke-width="2" stroke-linecap="round"/>'
        s += f'<path d="M{x0 + 1.6} 37 L{x1 + 1.4} 102" stroke="#ffffff" stroke-opacity="0.55" stroke-width="1" stroke-linecap="round"/>'
    # Specular highlight along left side and front rim
    s += '<path d="M34 35 L41 102" stroke="#ffffff" stroke-opacity="0.65" stroke-width="3.2" stroke-linecap="round"/>'
    s += '<path d="M31 28.5 C34 34.5 94 34.5 97 28.5" fill="none" stroke="#ffffff" stroke-opacity="0.85" stroke-width="1.8" stroke-linecap="round"/>'
    return s


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "user-trash.svg"), "w", encoding="utf-8") as fh:
        fh.write(doc(trash_body(full=False)))
    with open(os.path.join(out, "user-trash-full.svg"), "w", encoding="utf-8") as fh:
        fh.write(doc(trash_body(full=True)))

    links = {
        "emptytrash": "user-trash",
        "gnome-stock-trash": "user-trash",
        "gnome-stock-trash-full": "user-trash-full",
    }
    for alias, target in links.items():
        p = os.path.join(out, alias + ".svg")
        if os.path.lexists(p):
            os.remove(p)
        os.symlink(target + ".svg", p)
    print("2 places icons, 3 links")
