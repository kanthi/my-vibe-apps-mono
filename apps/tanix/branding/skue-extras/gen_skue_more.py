"""Second batch of Tanix Minimal Skue app icons: apps people commonly add after install
(office, mail, chat, games, media, graphics, utilities), drawn as generic objects in the
Skue tray, plus aliases that point popular third-party app ids at the matching Skue icon.

Usage (from apps/tanix):
    python3 branding/skue-extras/gen_skue_more.py modules/tanix/assets/icons/tanix-minimal-skue/scalable/apps

Same rules as gen_skue_extras.py: Qt SVG Tiny only; the theme's own files are never replaced."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_skue_extras import tray, well_linear, well_radial, shadow, lin, rad, sector, doc

ICONS, LINKS = {}, {}


def icon(name, *aliases):
    def reg(fn):
        ICONS[name] = fn
        for a in aliases:
            LINKS[a] = name
        return fn
    return reg


def paper(x, y, w, h, rx=4, fill="url(#clay)", lift=2.5):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#000" opacity=".22" transform="translate(1 {lift})"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>')


def bar(x, y, w, c="#c3cad2", h=3):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{c}"/>'


# ================================================================== mail: an envelope with a stamp
@icon("internet-mail", "kmail", "kmail2", "org.kde.kmail2", "thunderbird", "org.mozilla.Thunderbird",
      "net.thunderbird.Thunderbird", "evolution", "org.gnome.Evolution", "geary", "org.gnome.Geary", "mail-client")
def _():
    s = tray(("#ffd27a", "#f2a41f", "#c27a0a"), ("#3d2302", "#a06512"), "#8a560c",
             well_radial("#7a4c10", "#4a2d08", "#241503"))
    s += "<defs>" + lin("env", [(0, "#ffffff"), (1, "#e3e7ee")]) + lin("envin", [(0, "#c9d2de"), (1, "#eef1f5")]) + "</defs>"
    s += shadow(64, 102, 46)
    s += '<rect x="18" y="38" width="92" height="62" rx="7" fill="#000" opacity=".28" transform="translate(0 2.5)"/>'
    s += '<rect x="18" y="38" width="92" height="62" rx="7" fill="url(#env)"/>'
    s += '<path d="M20 98L56 68H72L108 98Z" fill="#dde2ea"/>'
    s += '<path d="M18 45L64 76L110 45V44A6 6 0 0 0 104 38H24A6 6 0 0 0 18 44Z" fill="url(#envin)"/>'
    s += '<path d="M19 43L64 74L109 43" fill="none" stroke="#b3bcc9" stroke-width="1.4" stroke-linejoin="round"/>'
    # stamp
    s += '<rect x="86" y="46" width="16" height="19" rx="1.5" fill="#fff" stroke="#e1a52c" stroke-width="1.6" stroke-dasharray="2 1.4"/>'
    s += '<rect x="89" y="49" width="10" height="13" rx="1" fill="#3a8ef0"/><circle cx="94" cy="54" r="3" fill="#ffd34d"/>'
    s += '<path d="M24 40.5H104" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ================================================================== calendar: a tear-off page
@icon("office-calendar", "org.kde.merkuro.calendar", "merkuro-calendar", "korganizer", "org.kde.korganizer",
      "org.gnome.Calendar", "calendar")
def _():
    s = tray(("#ff9e9e", "#ee4a4a", "#b82828"), ("#3d0505", "#a32020"), "#8a1a1a",
             well_radial("#7a1c1c", "#4a1010", "#250606"))
    s += "<defs>" + lin("calhead", [(0, "#ff7a6e"), (1, "#d92b25")]) + "</defs>"
    s += shadow(64, 104, 42)
    s += '<rect x="26" y="26" width="76" height="78" rx="9" fill="#000" opacity=".28" transform="translate(0 2.5)"/>'
    s += '<rect x="26" y="26" width="76" height="78" rx="9" fill="url(#clay)"/>'
    s += '<path d="M35 26H93A9 9 0 0 1 102 35V48H26V35A9 9 0 0 1 35 26Z" fill="url(#calhead)"/>'
    s += '<path d="M33 28.5H95" stroke="#fff" stroke-opacity=".6" stroke-width="1.2" stroke-linecap="round"/>'
    for x in (44, 84):
        s += f'<rect x="{x-3}" y="18" width="6" height="16" rx="3" fill="url(#chrome)"/>'
    s += bar(44, 38, 40, "#ffd9d6", 3.4)
    # day number as blocks (no font): a big "17"
    s += '<path d="M47 58h6v34h-6z" fill="#2b2f36"/><path d="M44 61l5-4h4v5z" fill="#2b2f36"/>'
    s += '<path d="M62 57h22v5L71 92h-6.5l12.5-30H62z" fill="#2b2f36"/>'
    s += '<path d="M28 96h72" stroke="#cfcbdc" stroke-width="1"/>'
    return s


# ================================================================== video player: film frame with a play button
@icon("multimedia-video-player", "vlc", "org.videolan.VLC", "mpv", "io.mpv.Mpv", "haruna", "org.kde.haruna",
      "dragonplayer", "org.kde.dragonplayer", "celluloid", "io.github.celluloid_player.Celluloid", "totem",
      "org.gnome.Totem", "smplayer", "video-player")
def _():
    s = tray(("#9fb4ff", "#4a6cf0", "#2c46b8"), ("#0b1440", "#2a43a8"), "#22388f",
             well_radial("#1c2a6a", "#101942", "#070b20"))
    s += "<defs>" + lin("screen", [(0, "#5ec2ff"), (0.6, "#3b6ee8"), (1, "#7a3bd6")]) + lin("play", [(0, "#ffffff"), (1, "#dfe6f2")]) + "</defs>"
    s += shadow(64, 102, 46)
    s += '<rect x="16" y="32" width="96" height="66" rx="8" fill="#000" opacity=".35" transform="translate(0 2.5)"/>'
    s += '<rect x="16" y="32" width="96" height="66" rx="8" fill="url(#blackclay)"/>'
    for i in range(7):
        x = 22 + i * 12.6
        s += f'<rect x="{x:.1f}" y="35.5" width="7" height="5" rx="1.4" fill="#e9edf2" opacity=".85"/>'
        s += f'<rect x="{x:.1f}" y="89.5" width="7" height="5" rx="1.4" fill="#e9edf2" opacity=".85"/>'
    s += '<rect x="20" y="44" width="88" height="42" rx="3" fill="url(#screen)"/>'
    s += '<path d="M20 74L44 60L62 72L80 58L108 76V83A3 3 0 0 1 105 86H23A3 3 0 0 1 20 83Z" fill="#1d2b6e" opacity=".55"/>'
    s += '<rect x="20" y="44" width="88" height="18" rx="3" fill="#fff" opacity=".18"/>'
    s += '<circle cx="64" cy="65" r="15" fill="#000" opacity=".25" transform="translate(0 1.5)"/>'
    s += '<circle cx="64" cy="65" r="15" fill="url(#play)"/>'
    s += '<path d="M59 57.5V72.5L72 65Z" fill="#3b56d6"/>'
    return s


# ================================================================== word processor
@icon("libreoffice-writer", "org.libreoffice.LibreOffice.writer", "abiword", "com.abisource.AbiWord",
      "libreoffice-startcenter", "libreoffice-main", "org.libreoffice.LibreOffice", "applications-office",
      "onlyoffice-desktopeditors", "org.onlyoffice.desktopeditors", "calligrawords", "org.kde.calligrawords")
def _():
    s = tray(("#8ec5ff", "#2f86e8", "#1b5cad"), ("#06213f", "#1a5799"), "#154a85",
             well_linear("#1a5799", "#0a2a4f"))
    s += "<defs>" + lin("wcap", [(0, "#4aa3ff"), (1, "#1f6fd6")]) + "</defs>"
    s += shadow(64, 105, 38)
    s += '<g transform="rotate(-4 64 64)">' + paper(32, 18, 64, 86, 5) + '</g>'
    s += paper(32, 20, 64, 86, 5)
    s += '<rect x="40" y="29" width="28" height="9" rx="2" fill="url(#wcap)"/>'
    y = 45
    for w in (48, 44, 48, 30, 0, 48, 46, 40, 48, 22):
        if w:
            s += bar(40, y, w)
        y += 5.6
    s += '<path d="M36 22.5H92" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ================================================================== spreadsheet
@icon("libreoffice-calc", "org.libreoffice.LibreOffice.calc", "gnumeric", "org.gnome.Gnumeric",
      "calligrasheets", "org.kde.calligrasheets")
def _():
    s = tray(("#9ff0a8", "#2fb84a", "#1c8231"), ("#05290c", "#1b7a2e"), "#156a26",
             well_linear("#1b7a2e", "#0a3a14"))
    s += "<defs>" + lin("cbar1", [(0, "#7cc4ff"), (1, "#2a7ae0")]) + lin("cbar2", [(0, "#8ff0a6"), (1, "#24a852")]) \
        + lin("cbar3", [(0, "#ffc27a"), (1, "#f07a1a")]) + "</defs>"
    s += shadow(64, 105, 40)
    s += paper(24, 22, 80, 82, 6)
    s += '<rect x="30" y="28" width="68" height="9" rx="2" fill="#dff3e3"/>'
    for i in range(1, 4):
        s += f'<path d="M{30 + i*17} 28V98" stroke="#d3d9e0" stroke-width="1"/>'
    for j in range(5):
        s += f'<path d="M30 {37 + j*7}H98" stroke="#d3d9e0" stroke-width="1"/>'
    s += '<path d="M30 37H98" stroke="#2fb84a" stroke-width="1.4"/>'
    for x, h, g in ((40, 18, "cbar1"), (56, 30, "cbar2"), (72, 24, "cbar3"), (88, 36, "cbar2")):
        s += f'<rect x="{x-5}" y="{96-h}" width="10" height="{h}" rx="2" fill="url(#{g})"/>'
        s += f'<rect x="{x-5}" y="{96-h}" width="3.5" height="{h}" rx="1.5" fill="#fff" opacity=".35"/>'
    return s


# ================================================================== presentation: an easel slide
@icon("libreoffice-impress", "org.libreoffice.LibreOffice.impress", "calligrastage", "org.kde.calligrastage")
def _():
    s = tray(("#ffc08a", "#f27a2b", "#c2531a"), ("#3f1805", "#a34a14"), "#8a3d0e",
             well_radial("#6a2e10", "#40190a", "#1e0b04"))
    s += shadow(64, 106, 34)
    s += '<path d="M64 84L46 108M64 84L82 108M64 84V104" stroke="url(#chrome)" stroke-width="4" stroke-linecap="round"/>'
    s += '<path d="M64 84L46 108M64 84L82 108" stroke="#5a616b" stroke-width="1" stroke-linecap="round" opacity=".4"/>'
    s += paper(20, 24, 88, 60, 6)
    s += '<rect x="18" y="20" width="92" height="7" rx="3.5" fill="url(#chrome)"/>'
    cx, cy = 48, 56
    s += f'<path d="{sector(cx, cy, 0, 17, 0, 250)}" fill="#f27a2b"/>'
    s += f'<path d="{sector(cx + 2.5, cy - 1.5, 0, 17, 250, 360)}" fill="#3a8ef0"/>'
    s += f'<circle cx="{cx}" cy="{cy}" r="17" fill="url(#gloss)" opacity=".7"/>'
    for i, w in enumerate((30, 24, 28, 18)):
        s += bar(72, 42 + i * 8, w)
    return s


# ================================================================== painting: a palette and brush
@icon("applications-graphics", "krita", "org.kde.krita", "gimp", "org.gimp.GIMP", "kolourpaint",
      "org.kde.kolourpaint", "pinta", "com.github.PintaProject.Pinta", "mypaint", "org.mypaint.MyPaint")
def _():
    s = tray(("#f0b3ff", "#c25de0", "#8f33ad"), ("#2d0838", "#7f2a99"), "#6c2385",
             well_radial("#5a2470", "#371545", "#1a0921"))
    s += "<defs>" + lin("wood", [(0, "#f6d7a8"), (0.5, "#e2b273"), (1, "#c08945")]) \
        + lin("handle", [(0, "#ff7a6e"), (1, "#c42b25")], 0, 0, 1, 0) + "</defs>"
    s += shadow(62, 104, 44)
    pal = ("M64 26C88 26 108 40 108 60C108 74 98 78 90 76C82 74 78 80 82 88C86 98 76 104 62 104"
           "C38 104 20 88 20 64C20 42 40 26 64 26Z")
    s += f'<path d="{pal}" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    s += f'<path d="{pal}" fill="url(#wood)"/>'
    s += f'<path d="{pal}" fill="url(#gloss)" opacity=".6"/>'
    s += '<ellipse cx="70" cy="88" rx="7" ry="5.5" fill="#9c6a32" opacity=".7"/>'
    for x, y, c in ((40, 52, "#ee3b3b"), (56, 40, "#ffcf2a"), (76, 40, "#3fc26f"), (92, 54, "#3a8ef0"), (38, 72, "#b04fe0"), (52, 88, "#ffffff")):
        s += f'<circle cx="{x}" cy="{y}" r="7" fill="{c}"/><ellipse cx="{x-2}" cy="{y-2.5}" rx="3" ry="2" fill="#fff" opacity=".55"/>'
    b = '<g transform="rotate(38 76 66)">'
    b += '<rect x="72" y="28" width="9" height="46" rx="4" fill="url(#handle)"/>'
    b += '<rect x="71" y="72" width="11" height="12" fill="url(#chrome)"/>'
    b += '<path d="M71 84H82C82 92 79 98 76.5 102C74 98 71 92 71 84Z" fill="#2b2f36"/>'
    b += '<path d="M74 30V72" stroke="#fff" stroke-opacity=".5" stroke-width="1.4"/></g>'
    s += b
    return s


# ================================================================== vector drawing: a pen nib on a curve
@icon("inkscape", "org.inkscape.Inkscape", "karbon", "org.kde.karbon", "draw.io", "com.jgraph.drawio.desktop")
def _():
    s = tray(("#a6f0e6", "#1fbfa8", "#11877a"), ("#032b26", "#0f7a6d"), "#0c665b",
             well_radial("#14594f", "#0b3631", "#041915"))
    s += shadow(64, 104, 40)
    s += '<path d="M24 92C36 52 64 96 104 44" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/>'
    s += '<path d="M24 92L40 62M104 44L84 40" stroke="#9adfd5" stroke-width="1.2"/>'
    for x, y in ((24, 92), (104, 44)):
        s += f'<rect x="{x-4}" y="{y-4}" width="8" height="8" rx="1" fill="#fff" stroke="#11877a" stroke-width="1.4"/>'
    for x, y in ((40, 62), (84, 40)):
        s += f'<circle cx="{x}" cy="{y}" r="3.4" fill="#fff"/>'
    nib = "M64 24L82 50C84 54 82 58 78 62L70 78H58L50 62C46 58 44 54 46 50Z"
    s += '<g transform="rotate(-18 64 50)">'
    s += f'<path d="{nib}" fill="#000" opacity=".3" transform="translate(1 2.5)"/>'
    s += f'<path d="{nib}" fill="url(#brass)"/>'
    s += f'<path d="{nib}" fill="url(#clayside)" opacity=".7"/>'
    s += '<path d="M64 24V54" stroke="#6b4a12" stroke-width="1.6"/><circle cx="64" cy="56" r="3.4" fill="#6b4a12"/>'
    s += '<rect x="56" y="77" width="16" height="9" rx="2" fill="url(#chrome)"/></g>'
    return s


# ================================================================== chat: two speech bubbles
@icon("internet-chat", "neochat", "org.kde.neochat", "telegram", "telegram-desktop", "org.telegram.desktop",
      "signal-desktop", "org.signal.Signal", "discord", "com.discordapp.Discord", "element-desktop", "im.riot.Riot",
      "konversation", "org.kde.konversation", "slack", "com.slack.Slack", "whatsapp", "fractal", "org.gnome.Fractal")
def _():
    s = tray(("#8ae6ff", "#1fb0e8", "#1078ad"), ("#03283d", "#0f6e9e"), "#0c5f88",
             well_linear("#137aa8", "#063650"))
    s += "<defs>" + lin("bub1", [(0, "#ffffff"), (1, "#dfe6ee")]) + lin("bub2", [(0, "#7cd8ff"), (0.5, "#2a9ff0"), (1, "#1468c4")]) + "</defs>"
    s += shadow(64, 104, 44)
    b1 = "M30 28H74A10 10 0 0 1 84 38V60A10 10 0 0 1 74 70H44L32 80V70H30A10 10 0 0 1 20 60V38A10 10 0 0 1 30 28Z"
    s += f'<path d="{b1}" fill="#000" opacity=".25" transform="translate(0 2.5)"/><path d="{b1}" fill="url(#bub1)"/>'
    s += bar(30, 40, 40) + bar(30, 48, 32) + bar(30, 56, 22)
    b2 = "M56 54H98A10 10 0 0 1 108 64V84A10 10 0 0 1 98 94H96V104L84 94H56A10 10 0 0 1 46 84V64A10 10 0 0 1 56 54Z"
    s += f'<path d="{b2}" fill="#000" opacity=".3" transform="translate(0 2.5)"/><path d="{b2}" fill="url(#bub2)"/>'
    s += f'<path d="{b2}" fill="url(#gloss)" opacity=".5"/>'
    for x in (64, 77, 90):
        s += f'<circle cx="{x}" cy="74" r="4.2" fill="#fff"/>'
    return s


# ================================================================== games: a controller
@icon("applications-games", "steam", "com.valvesoftware.Steam", "lutris", "net.lutris.Lutris", "heroic",
      "com.heroicgameslauncher.hgl", "bottles", "com.usebottles.bottles", "retroarch", "org.libretro.RetroArch")
def _():
    s = tray(("#b6a8ff", "#7a5cf0", "#5236c2"), ("#170b45", "#4a30b0"), "#3d2799",
             well_radial("#3a2a8a", "#22185a", "#0f0a2b"))
    s += "<defs>" + lin("pad", [(0, "#585e68"), (0.5, "#33373e"), (1, "#1b1d21")]) + "</defs>"
    s += shadow(64, 100, 48)
    pad = ("M38 40H90C102 40 110 50 112 66L114 82C115 92 104 98 96 90L86 80H42L32 90C24 98 13 92 14 82L16 66C18 50 26 40 38 40Z")
    s += f'<path d="{pad}" fill="#000" opacity=".35" transform="translate(0 3)"/><path d="{pad}" fill="url(#pad)"/>'
    s += f'<path d="{pad}" fill="url(#gloss)" opacity=".45"/>'
    s += '<path d="M33 60h6v-6h6v6h6v6h-6v6h-6v-6h-6z" fill="#14161a"/><path d="M39 54h6v4h-6z" fill="#fff" opacity=".15"/>'
    for x, y, c in ((90, 54, "#ffcf2a"), (99, 63, "#ee3b3b"), (81, 63, "#3a8ef0"), (90, 72, "#3fc26f")):
        s += f'<circle cx="{x}" cy="{y}" r="4.8" fill="{c}"/><circle cx="{x-1.4}" cy="{y-1.6}" r="1.8" fill="#fff" opacity=".6"/>'
    s += '<rect x="57" y="58" width="6" height="3" rx="1.5" fill="#8a909b"/><rect x="66" y="58" width="6" height="3" rx="1.5" fill="#8a909b"/>'
    s += '<path d="M40 42.5H88" stroke="#fff" stroke-opacity=".35" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ================================================================== video editor: a clapperboard
@icon("kdenlive", "org.kde.kdenlive", "shotcut", "org.shotcut.Shotcut", "openshot-qt", "org.openshot.OpenShot",
      "pitivi", "org.pitivi.Pitivi", "video-editor", "davinci-resolve")
def _():
    s = tray(("#9be0ff", "#2a9ad6", "#1a6c9e"), ("#05223a", "#185f8f"), "#134f78",
             well_radial("#1a4a6e", "#0f2c44", "#06131f"))
    s += shadow(64, 104, 46)
    s += '<rect x="20" y="52" width="88" height="50" rx="6" fill="#000" opacity=".35" transform="translate(0 2.5)"/>'
    s += '<rect x="20" y="52" width="88" height="50" rx="6" fill="url(#blackclay)"/>'
    s += '<rect x="20" y="52" width="88" height="12" rx="3" fill="#e9edf2"/>'
    for i in range(5):
        x = 26 + i * 18
        s += f'<path d="M{x} 52H{x+9}L{x+3} 64H{x-6}Z" fill="#20242b"/>'
    s += bar(28, 74, 40, "#7b828c") + bar(28, 84, 28, "#7b828c") + bar(60, 84, 16, "#ff6b5d")
    g = '<g transform="rotate(-16 22 46)">'
    g += '<rect x="20" y="34" width="88" height="12" rx="3" fill="#000" opacity=".3" transform="translate(0 2)"/>'
    g += '<rect x="20" y="34" width="88" height="12" rx="3" fill="#e9edf2"/>'
    for i in range(5):
        x = 26 + i * 18
        g += f'<path d="M{x} 34H{x+9}L{x+3} 46H{x-6}Z" fill="#20242b"/>'
    g += '</g>'
    s += g
    s += '<circle cx="22" cy="49" r="4" fill="url(#chrome)"/>'
    return s


# ================================================================== recorder / webcam: a camera eye with a record dot
@icon("com.obsproject.Studio", "obs", "kamoso", "org.kde.kamoso", "cheese", "org.gnome.Cheese",
      "org.gnome.Snapshot", "simplescreenrecorder", "com.github.vkohaupt.vokoscreenNG", "vokoscreenng")
def _():
    s = tray(("#e6e9ee", "#b5bcc6", "#868f9b"), ("#24282e", "#717a86"), "#5f6772",
             well_radial("#3c424b", "#24282e", "#121417"))
    s += ('<defs><radialGradient id="lens" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="#5a8fd6"/>'
          '<stop offset="0.35" stop-color="#1a2e66"/><stop offset="1" stop-color="#05070d"/></radialGradient>'
          + rad("rec", [(0, "#ff9a8e"), (0.5, "#ee3b3b"), (1, "#a8140e")], 0.4, 0.35, 0.7) + '</defs>')
    s += shadow(64, 104, 40)
    s += '<path d="M46 92L40 104H88L82 92Z" fill="url(#chrome)"/>'
    s += '<circle cx="64" cy="57" r="36" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    s += '<circle cx="64" cy="57" r="36" fill="url(#clay)"/>'
    s += '<circle cx="64" cy="57" r="36" fill="url(#clayside)" opacity=".6"/>'
    s += '<circle cx="64" cy="57" r="24" fill="url(#blackclay)"/>'
    s += '<circle cx="64" cy="57" r="17" fill="url(#lens)"/>'
    s += '<circle cx="64" cy="57" r="8" fill="#05070d"/>'
    s += '<ellipse cx="57" cy="50" rx="5" ry="3" fill="#fff" opacity=".7" transform="rotate(-30 57 50)"/>'
    s += '<circle cx="93" cy="30" r="9" fill="#000" opacity=".3" transform="translate(0 1.5)"/><circle cx="93" cy="30" r="9" fill="url(#rec)"/>'
    s += '<ellipse cx="90.5" cy="27" rx="3.5" ry="2.2" fill="#fff" opacity=".6"/>'
    return s


# ================================================================== torrent / downloads: a magnet
@icon("ktorrent", "org.kde.ktorrent", "qbittorrent", "org.qbittorrent.qBittorrent", "transmission",
      "transmission-qt", "transmission-gtk", "com.transmissionbt.Transmission", "deluge", "fragments",
      "de.haeckerfelix.Fragments")
def _():
    s = tray(("#ff9fb0", "#ee4a66", "#b82844"), ("#3d0612", "#a2203c"), "#8a1a32",
             well_radial("#6e1c2e", "#43101c", "#20070d"))
    s += "<defs>" + lin("mag", [(0, "#ff8a7a"), (0.45, "#e52b20"), (1, "#9c120c")], 0, 0, 1, 0) + "</defs>"
    s += shadow(64, 104, 40)
    m = "M30 30H50V66A14 14 0 0 0 78 66V30H98V66A34 34 0 0 1 30 66Z"
    s += f'<path d="{m}" fill="#000" opacity=".3" transform="translate(0 3)"/><path d="{m}" fill="url(#mag)"/>'
    s += f'<path d="{m}" fill="url(#gloss)" opacity=".55"/>'
    s += '<rect x="30" y="24" width="20" height="16" rx="2" fill="url(#chrome)"/><rect x="78" y="24" width="20" height="16" rx="2" fill="url(#chrome)"/>'
    s += '<path d="M33 28H47M81 28H95" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>'
    s += '<path d="M64 76V102M56 94L64 102L72 94" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    return s


# ================================================================== password manager: a safe
@icon("keepassxc", "org.keepassxc.KeePassXC", "bitwarden", "com.bitwarden.desktop", "1password",
      "keysmith", "org.kde.keysmith", "seahorse", "org.gnome.seahorse.Application", "password-manager")
def _():
    s = tray(("#c9ced6", "#8a929e", "#5e6672"), ("#1b1f25", "#5a626e"), "#4c535e",
             well_radial("#3a4048", "#22262c", "#0f1114"))
    s += "<defs>" + lin("safe", [(0, "#6a717c"), (0.5, "#454b54"), (1, "#2a2e34")]) + "</defs>"
    s += shadow(64, 106, 40)
    s += '<rect x="24" y="24" width="80" height="78" rx="9" fill="#000" opacity=".35" transform="translate(0 2.5)"/>'
    s += '<rect x="24" y="24" width="80" height="78" rx="9" fill="url(#safe)"/>'
    s += '<rect x="30" y="30" width="68" height="66" rx="6" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="1.6"/>'
    s += '<rect x="30.8" y="30.8" width="66.4" height="64.4" rx="5.4" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width="1"/>'
    s += '<rect x="96" y="40" width="7" height="12" rx="2" fill="url(#chrome)"/><rect x="96" y="74" width="7" height="12" rx="2" fill="url(#chrome)"/>'
    s += '<circle cx="62" cy="63" r="20" fill="url(#chrome)"/>'
    for i in range(12):
        a = math.radians(i * 30)
        x0, y0 = 62 + 15 * math.sin(a), 63 - 15 * math.cos(a)
        x1, y1 = 62 + 18 * math.sin(a), 63 - 18 * math.cos(a)
        s += f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="#5a616b" stroke-width="1.4"/>'
    s += '<circle cx="62" cy="63" r="11" fill="url(#blackclay)"/><path d="M62 54V60" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'
    s += '<circle cx="85" cy="63" r="3.4" fill="url(#brass)"/>'
    s += '<rect x="30" y="102" width="12" height="5" rx="2" fill="#2a2e34"/><rect x="86" y="102" width="12" height="5" rx="2" fill="#2a2e34"/>'
    s += '<path d="M33 26.5H95" stroke="#fff" stroke-opacity=".4" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ================================================================== clock: a brass alarm clock
@icon("kclock", "org.kde.kclock", "org.gnome.clocks", "clock", "alarm-clock")
def _():
    s = tray(("#a9dcff", "#3a9be8", "#2069ad"), ("#06213f", "#1a5a99"), "#154a85",
             well_linear("#1a5799", "#0a2a4f"))
    s += shadow(64, 106, 38)
    s += '<path d="M40 92L32 104M88 92L96 104" stroke="url(#brass)" stroke-width="5" stroke-linecap="round"/>'
    for cx in (36, 92):
        s += f'<path d="{sector(cx, 34, 0, 14, -60 if cx < 64 else -30, 30 if cx < 64 else 60)}" fill="url(#brass)"/>'
    s += '<circle cx="64" cy="66" r="36" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    s += '<circle cx="64" cy="66" r="36" fill="url(#brass)"/>'
    s += '<circle cx="64" cy="66" r="29" fill="url(#clay)"/>'
    for i in range(12):
        a = math.radians(i * 30)
        r0 = 22 if i % 3 == 0 else 24
        s += f'<path d="M{64 + r0*math.sin(a):.1f} {66 - r0*math.cos(a):.1f}L{64 + 26*math.sin(a):.1f} {66 - 26*math.cos(a):.1f}" stroke="#2b2f36" stroke-width="{2.2 if i % 3 == 0 else 1.2}" stroke-linecap="round"/>'
    s += '<path d="M64 66L64 48" stroke="#2b2f36" stroke-width="3.4" stroke-linecap="round"/>'
    s += '<path d="M64 66L79 74" stroke="#2b2f36" stroke-width="2.6" stroke-linecap="round"/>'
    s += '<path d="M64 66L52 86" stroke="#ee3b3b" stroke-width="1.4" stroke-linecap="round"/>'
    s += '<circle cx="64" cy="66" r="3" fill="#ee3b3b"/>'
    s += '<path d="M43 47A29 29 0 0 1 75 39" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="2" stroke-linecap="round"/>'
    return s


# ================================================================== weather: sun behind a cloud
@icon("kweather", "org.kde.kweather", "org.gnome.Weather", "weather")
def _():
    s = tray(("#9fe3ff", "#3cb4f0", "#1f80bf"), ("#05304a", "#1a72a8"), "#145f8f",
             well_linear("#58b8f2", "#1f6fae"))
    s += ('<defs><radialGradient id="sunb" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="#fff6b0"/>'
          '<stop offset="0.5" stop-color="#ffcf2a"/><stop offset="1" stop-color="#f29a00"/></radialGradient>'
          + lin("cloud", [(0, "#ffffff"), (1, "#d9e2ee")]) + '</defs>')
    s += shadow(64, 104, 44)
    for i in range(8):
        a = math.radians(i * 45)
        s += f'<path d="M{78 + 24*math.sin(a):.1f} {46 - 24*math.cos(a):.1f}L{78 + 31*math.sin(a):.1f} {46 - 31*math.cos(a):.1f}" stroke="#ffd34d" stroke-width="4" stroke-linecap="round"/>'
    s += '<circle cx="78" cy="46" r="19" fill="url(#sunb)"/>'
    cl = "M34 98H90A16 16 0 0 0 92 66A22 22 0 0 0 50 60A18 18 0 0 0 34 98Z"
    s += f'<path d="{cl}" fill="#000" opacity=".2" transform="translate(0 3)"/><path d="{cl}" fill="url(#cloud)"/>'
    s += '<path d="M44 66A16 16 0 0 1 60 58" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'
    return s


# ================================================================== scanner: a flatbed with its light bar
@icon("skanpage", "org.kde.skanpage", "skanlite", "org.kde.skanlite", "simple-scan", "org.gnome.SimpleScan",
      "scanner")
def _():
    s = tray(("#c3f0a0", "#6cc23a", "#468a1f"), ("#132e06", "#3e7a1a"), "#336a14",
             well_radial("#3a6e1e", "#234412", "#0f1f08"))
    s += "<defs>" + lin("glass", [(0, "#c8f2ff"), (1, "#5ab8e8")]) + "</defs>"
    s += shadow(64, 102, 48)
    s += paper(38, 22, 52, 40, 3, "#ffffff", 1)
    s += bar(44, 30, 30) + bar(44, 37, 38) + bar(44, 44, 34)
    s += '<path d="M16 66H112V90A8 8 0 0 1 104 98H24A8 8 0 0 1 16 90Z" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    s += '<path d="M16 66H112V90A8 8 0 0 1 104 98H24A8 8 0 0 1 16 90Z" fill="url(#blackclay)"/>'
    s += '<path d="M24 56H104L112 66H16Z" fill="url(#chrome)"/>'
    s += '<path d="M30 58H98L103 64H25Z" fill="url(#glass)"/>'
    s += '<rect x="58" y="57" width="6" height="8" fill="#b6ff7a" opacity=".85"/><rect x="54" y="56" width="14" height="10" fill="#b6ff7a" opacity=".25"/>'
    s += '<circle cx="100" cy="82" r="2.6" fill="#38e07a"/><rect x="24" y="80" width="30" height="3" rx="1.5" fill="#5a616b"/>'
    return s


# ================================================================== remote desktop: a monitor with a link
@icon("krdc", "org.kde.krdc", "remmina", "org.remmina.Remmina", "preferences-desktop-remote-desktop",
      "org.gnome.Connections", "rustdesk", "com.rustdesk.RustDesk", "anydesk", "krfb", "org.kde.krfb")
def _():
    s = tray(("#b0f0e0", "#2fc49a", "#1a8a6a"), ("#04291f", "#16785c"), "#12664e",
             well_radial("#145a46", "#0b372b", "#041812"))
    s += "<defs>" + lin("scr", [(0, "#7ad0ff"), (1, "#2f6fd6")]) + lin("arw", [(0, "#ffd27a"), (1, "#f29a00")]) + "</defs>"
    s += shadow(64, 104, 36)
    s += '<path d="M54 86L50 100H78L74 86Z" fill="url(#chrome)"/><rect x="44" y="98" width="40" height="5" rx="2.5" fill="url(#chrome)"/>'
    s += '<rect x="18" y="28" width="92" height="60" rx="7" fill="#000" opacity=".35" transform="translate(0 2.5)"/>'
    s += '<rect x="18" y="28" width="92" height="60" rx="7" fill="url(#blackclay)"/>'
    s += '<rect x="23" y="33" width="82" height="50" rx="3" fill="url(#scr)"/>'
    s += '<rect x="23" y="33" width="82" height="20" rx="3" fill="#fff" opacity=".18"/>'
    # a small window inside: the remote desktop
    s += '<rect x="32" y="40" width="40" height="28" rx="3" fill="#ffffff" opacity=".9"/><rect x="32" y="40" width="40" height="6" rx="3" fill="#1f4fae"/>'
    s += '<path d="M78 74C86 74 94 68 94 56" fill="none" stroke="url(#arw)" stroke-width="5" stroke-linecap="round"/>'
    s += '<path d="M88 58L94 50L100 58Z" fill="#f29a00"/>'
    return s


# ================================================================== virtual machines: a computer inside a box
@icon("virt-manager", "org.virt_manager.virt-manager", "gnome-boxes", "org.gnome.Boxes", "virtualbox",
      "VirtualBox", "quickemu", "qemu", "utm", "virtual-machines")
def _():
    s = tray(("#ffd0a0", "#f29a4a", "#c26a1f"), ("#3f1f05", "#a35a14"), "#8a4a0e",
             well_radial("#6a3a10", "#40230a", "#1e1004"))
    s += "<defs>" + lin("cardb", [(0, "#e9eef4"), (0.5, "#b9c3cf"), (1, "#8794a5")]) + lin("vscr", [(0, "#8ae6ff"), (1, "#2a7ae0")]) + "</defs>"
    s += shadow(64, 104, 46)
    # open box (back)
    s += '<path d="M22 54L36 38H92L106 54Z" fill="#4a5462"/>'
    s += '<path d="M22 54H106V96A6 6 0 0 1 100 102H28A6 6 0 0 1 22 96Z" fill="#000" opacity=".3" transform="translate(0 2.5)"/>'
    # computer sitting in the box
    s += '<rect x="40" y="24" width="48" height="36" rx="4" fill="url(#blackclay)"/><rect x="44" y="28" width="40" height="27" rx="2" fill="url(#vscr)"/>'
    s += '<path d="M48 48L56 40L62 46L70 36L80 48Z" fill="#1f4fae" opacity=".55"/>'
    # front of box
    s += '<path d="M22 54H106V96A6 6 0 0 1 100 102H28A6 6 0 0 1 22 96Z" fill="url(#cardb)"/>'
    s += '<path d="M22 54H106V96A6 6 0 0 1 100 102H28A6 6 0 0 1 22 96Z" fill="url(#clayside)" opacity=".7"/>'
    s += '<path d="M22 54L10 70H38Z" fill="#d5dce5"/><path d="M106 54L118 70H90Z" fill="#aab5c3"/>'
    s += '<rect x="52" y="70" width="24" height="8" rx="2" fill="#f29a4a"/><circle cx="96" cy="92" r="2.4" fill="#38e07a"/>'
    s += '<path d="M24 56.5H104" stroke="#fff" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"/>'
    return s


# ================================================================== aliases onto the theme's existing icons
EXISTING = {
    "internet-web-browser": ["chromium", "chromium-browser", "org.chromium.Chromium", "google-chrome", "com.google.Chrome",
                             "brave-browser", "com.brave.Browser", "librewolf", "io.gitlab.librewolf-community", "vivaldi",
                             "com.vivaldi.Vivaldi", "org.gnome.Epiphany", "falkon", "org.kde.falkon", "konqueror",
                             "org.kde.konqueror", "microsoft-edge", "com.microsoft.Edge", "zen", "app.zen_browser.zen",
                             "floorp", "one.ablaze.floorp", "web-browser"],
    "text-editor-code": ["code", "vscode", "visual-studio-code", "com.visualstudio.code", "codium", "vscodium",
                         "com.vscodium.codium", "zed", "dev.zed.Zed", "nvim", "neovim", "emacs", "sublime-text",
                         "com.sublimetext.three", "lapce", "dev.lapce.lapce"],
    "elisa": ["spotify", "com.spotify.Client", "multimedia-audio-player", "audacious", "strawberry",
              "org.strawberrymusicplayer.strawberry", "rhythmbox", "org.gnome.Rhythmbox3", "amarok", "org.kde.amarok",
              "lollypop", "org.gnome.Lollypop", "tauon", "com.github.taiko2k.tauonmb"],
    "utilities-terminal": ["org.wezfurlong.wezterm", "kitty", "Alacritty", "alacritty", "foot", "com.mitchellh.ghostty",
                           "ghostty", "yakuake", "org.kde.yakuake", "org.gnome.Console", "org.gnome.Terminal",
                           "gnome-terminal", "tilix", "com.gexperts.Tilix", "terminator", "warp"],
    "system-file-manager": ["nautilus", "org.gnome.Nautilus", "thunar", "org.xfce.thunar", "nemo", "pcmanfm",
                            "pcmanfm-qt", "krusader", "org.kde.krusader"],
    "gwenview": ["eog", "org.gnome.eog", "org.gnome.Loupe", "image-viewer", "nomacs", "org.nomacs.ImageLounge",
                 "qimgv", "imv", "feh", "digikam", "org.kde.digikam", "shotwell", "org.gnome.Shotwell"],
    "okular": ["evince", "org.gnome.Evince", "org.gnome.Papers", "zathura", "org.pwmt.zathura", "atril",
               "com.github.xournalpp.xournalpp", "masterpdfeditor"],
    "ark": ["file-roller", "org.gnome.FileRoller", "peazip", "io.github.peazip.PeaZip", "xarchiver"],
    "accessories-calculator": ["org.gnome.Calculator", "gnome-calculator", "qalculate", "qalculate-qt",
                               "qalculate-gtk", "io.github.Qalculate", "kalk", "org.kde.kalk", "galculator"],
    "accessories-text-editor": ["gedit", "org.gnome.gedit", "org.gnome.TextEditor", "mousepad", "org.xfce.mousepad",
                                "featherpad", "notepadqq"],
    "utilities-system-monitor": ["missioncenter", "io.missioncenter.MissionCenter", "gnome-system-monitor",
                                 "org.gnome.SystemMonitor", "resources", "net.nokyan.Resources", "ksysguardd"],
    "spectacle": ["flameshot", "org.flameshot.Flameshot", "org.gnome.Screenshot", "gnome-screenshot", "ksnip",
                  "org.ksnip.ksnip"],
    "kwalletmanager": ["gnome-keyring"],
    "plasmadiscover": ["org.gnome.Software", "gnome-software", "io.github.flattool.Warehouse", "warehouse",
                       "flathub", "io.github.kolunmi.Bazaar"],
}

if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(OUT, exist_ok=True)
    made = 0
    for name, fn in ICONS.items():
        p = os.path.join(OUT, name + ".svg")
        if os.path.lexists(p) and not os.path.islink(p) and name not in ICONS:
            continue
        if os.path.islink(p):
            os.remove(p)
        open(p, "w").write(doc(fn()))
        made += 1
    links = dict(LINKS)
    for target, aliases in EXISTING.items():
        for a in aliases:
            links.setdefault(a, target)
    n = 0
    for alias, target in links.items():
        p = os.path.join(OUT, alias + ".svg")
        if not os.path.exists(os.path.join(OUT, target + ".svg")):
            sys.exit(f"missing target {target} for {alias}")
        if os.path.lexists(p):
            if os.path.islink(p):
                os.remove(p)
            else:
                continue          # a real icon already has this name: keep it
        os.symlink(target + ".svg", p)
        n += 1
    print(f"{made} icons, {n} links")
