Name:           tanux-desktop-kdekute
Version:        45.0
Release:        1%{?dist}
Summary:        Tanux KDEKute desktop layout, global themes, and minimal defaults
License:        MIT
BuildArch:      noarch

Requires:       tanux-backgrounds
Requires:       tanux-icons-skue
Requires:       plasma-workspace
Requires:       systemd
Conflicts:      tanux-desktop-kde

BuildRequires:  librsvg2-tools

%description
Configures minimal KDE Plasma 6 with the Tanux KDEKute layout (Cutefish and
macOS-inspired slim top menu bar with global menu and single-line clock,
centered floating bottom dock with application dashboard, pinned apps, and
trash, plus left window buttons), Tanux Minimal Skue icons, and both Dark
and Light Global Themes using only stock Plasma components.

%install
install -d %{buildroot}%{_datadir}/tanux
cat > %{buildroot}%{_datadir}/tanux/kdekute-layout.js << 'EOF'
// KDEKute Plasma 6 layout: Cutefish / macOS-inspired desktop built purely
// from widgets that ship with Plasma (no external extensions or plugins).
var old = panels();
for (var i = 0; i < old.length; i++) {
  old[i].remove();
}

var bar = new Panel;
bar.location = "top";
bar.height = 26;
bar.floating = false;
bar.hiding = "none";

var menu = bar.addWidget("org.kde.plasma.kicker");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "tanux");
menu.reloadConfig();

bar.addWidget("org.kde.plasma.appmenu");
bar.addWidget("org.kde.plasma.panelspacer");
bar.addWidget("org.kde.plasma.systemtray");

var clock = bar.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", true);
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.reloadConfig();

var dock = new Panel;
dock.location = "bottom";
dock.height = 56;
dock.lengthMode = "fit";
dock.alignment = "center";
dock.floating = true;
dock.hiding = "dodgewindows";

var dash = dock.addWidget("org.kde.plasma.kickerdash");
dash.currentConfigGroup = ["General"];
dash.writeConfig("icon", "start-here");
dash.reloadConfig();

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
var launchers = [
  "applications:org.kde.dolphin.desktop",
  "applications:org.kde.konsole.desktop",
  "applications:org.mozilla.firefox.desktop",
  "applications:systemsettings.desktop",
  "applications:org.kde.kate.desktop",
  "applications:org.kde.kcalc.desktop"
].join(",");
tasks.writeConfig("launchers", launchers);
tasks.writeConfig("launchers", launchers);
tasks.reloadConfig();

dock.addWidget("org.kde.plasma.marginsseparator");
dock.addWidget("org.kde.plasma.trash");

if (typeof desktopsForActivity === "function") {
  var desktopsArray = desktopsForActivity(currentActivity());
  for (var j = 0; j < desktopsArray.length; j++) {
    desktopsArray[j].wallpaperPlugin = "org.kde.image";
  }
}
EOF

render_preview() {
  local out="$1" bg0="$2" bg1="$3" bar_bg="$4" bar_fg="$5" win_bg="$6" win_bar="$7" dock_bg="$8"
  cat > /tmp/kdekute-preview.svg <<EOF
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="$bg0"/>
      <stop offset="1" stop-color="$bg1"/>
    </linearGradient>
  </defs>
  <rect width="800" height="500" fill="url(#bg)"/>
  <rect x="0" y="0" width="800" height="24" fill="$bar_bg" fill-opacity="0.82"/>
  <circle cx="14" cy="12" r="5" fill="#6C42BD"/>
  <rect x="28" y="9" width="28" height="6" rx="3" fill="$bar_fg" fill-opacity="0.75"/>
  <rect x="64" y="9" width="24" height="6" rx="3" fill="$bar_fg" fill-opacity="0.5"/>
  <rect x="730" y="9" width="54" height="6" rx="3" fill="$bar_fg" fill-opacity="0.75"/>
  <rect x="130" y="74" width="540" height="330" rx="12" fill="$win_bg" fill-opacity="0.96"/>
  <path d="M142 74 H658 A12 12 0 0 1 670 86 V106 H130 V86 A12 12 0 0 1 142 74 Z" fill="$win_bar"/>
  <circle cx="150" cy="90" r="5" fill="#E05252"/>
  <circle cx="166" cy="90" r="5" fill="#E6B450"/>
  <circle cx="182" cy="90" r="5" fill="#4DB866"/>
  <rect x="150" y="128" width="130" height="250" rx="8" fill="$bar_fg" fill-opacity="0.06"/>
  <rect x="300" y="136" width="220" height="14" rx="4" fill="$bar_fg" fill-opacity="0.22"/>
  <rect x="300" y="166" width="330" height="10" rx="4" fill="$bar_fg" fill-opacity="0.12"/>
  <rect x="300" y="188" width="290" height="10" rx="4" fill="$bar_fg" fill-opacity="0.12"/>
  <rect x="240" y="432" width="320" height="52" rx="16" fill="$dock_bg" fill-opacity="0.82"/>
  <rect x="256" y="442" width="32" height="32" rx="8" fill="#6C42BD"/>
  <rect x="298" y="442" width="32" height="32" rx="8" fill="#4BA3F2"/>
  <rect x="340" y="442" width="32" height="32" rx="8" fill="#2C3036"/>
  <rect x="382" y="442" width="32" height="32" rx="8" fill="#FF7A2F"/>
  <rect x="424" y="442" width="32" height="32" rx="8" fill="#6E7785"/>
  <rect x="466" y="442" width="32" height="32" rx="8" fill="#7D54E8"/>
  <rect x="514" y="442" width="30" height="32" rx="8" fill="#CBD2DC"/>
</svg>
EOF
  rsvg-convert -w 800 -h 500 /tmp/kdekute-preview.svg -o "$out"
  rm -f /tmp/kdekute-preview.svg
}

install_theme() {
  local id="$1" name="$2" desc="$3" scheme="$4" wall="$5"
  local bg0="$6" bg1="$7" bar_bg="$8" bar_fg="$9" win_bg="${10}" win_bar="${11}" dock_bg="${12}"
  local dir="%{buildroot}%{_datadir}/plasma/look-and-feel/$id"

  install -d "$dir/contents/layouts" "$dir/contents/previews"

  cat > "$dir/metadata.json" <<EOF
{
  "KPackageStructure": "Plasma/LookAndFeel",
  "KPlugin": {
    "Id": "$id",
    "Name": "$name",
    "Description": "$desc",
    "License": "MIT"
  }
}
EOF

  cat > "$dir/contents/defaults" <<EOF
[kdeglobals][KDE]
widgetStyle=Breeze
LookAndFeelPackage=$id

[kdeglobals][General]
ColorScheme=$scheme
AccentColor=108,66,189

[kdeglobals][Icons]
Theme=tanux-minimal-skue

[plasmarc][Theme]
name=default

[Wallpaper]
Image=$wall

[kcminputrc][Mouse]
cursorTheme=breeze_cursors

[kwinrc][org.kde.kdecoration2]
library=org.kde.breeze
theme=Breeze
ButtonsOnLeft=XIA
ButtonsOnRight=

[KSplash]
Theme=org.kde.Breeze
EOF

  cp %{buildroot}%{_datadir}/tanux/kdekute-layout.js "$dir/contents/layouts/org.kde.plasma.desktop-layout.js"
  render_preview "$dir/contents/previews/preview.png" "$bg0" "$bg1" "$bar_bg" "$bar_fg" "$win_bg" "$win_bar" "$dock_bg"
}

install_theme \
  "org.tanux.kdekute.dark" \
  "KDEKute Dark" \
  "Minimal KDE Plasma with Cutefish/macOS layout, dark theme, and Tanux Minimal Skue icons" \
  "BreezeDark" \
  "Tanux-dark" \
  "#120826" "#5B35A4" "#18102A" "#FFFFFF" "#1F232B" "#2A2F3A" "#1D162E"

install_theme \
  "org.tanux.kdekute.light" \
  "KDEKute Light" \
  "Minimal KDE Plasma with Cutefish/macOS layout, light theme, and Tanux Minimal Skue icons" \
  "BreezeLight" \
  "Tanux-light" \
  "#F1E9FF" "#CDB7F6" "#F7F4FC" "#1A1625" "#FFFFFF" "#F0ECF8" "#F5F2FA"

install -d %{buildroot}%{_libexecdir}
cat > %{buildroot}%{_libexecdir}/tanux-kdekute-setup << 'EOF'
#!/bin/sh
set -eu
stamp="${XDG_STATE_HOME:-$HOME/.local/state}/tanux/kdekute-setup-done"
[ -e "$stamp" ] && exit 0

for attempt in $(seq 1 30); do
  sleep 2
  if plasma-apply-wallpaperimage /usr/share/backgrounds/tanux/tanux-dark.png; then
    plasma-apply-lookandfeel -a org.tanux.kdekute.dark --resetLayout || true
    plasma-apply-wallpaperimage /usr/share/backgrounds/tanux/tanux-dark.png || true
    /usr/libexec/plasma-changeicons tanux-minimal-skue || true
    mkdir -p "$(dirname "$stamp")"
    touch "$stamp"
    exit 0
  fi
done
exit 1
EOF
chmod 0755 %{buildroot}%{_libexecdir}/tanux-kdekute-setup

install -d %{buildroot}%{_sysconfdir}/xdg/autostart
cat > %{buildroot}%{_sysconfdir}/xdg/autostart/tanux-kdekute-setup.desktop << 'EOF'
[Desktop Entry]
Type=Application
Name=Tanux KDEKute desktop setup
Exec=/usr/libexec/tanux-kdekute-setup
OnlyShowIn=KDE;
NoDisplay=true
X-KDE-autostart-phase=2
EOF

cat > %{buildroot}%{_sysconfdir}/xdg/kwinrc << 'EOF'
[org.kde.kdecoration2]
ButtonsOnLeft=XIA
ButtonsOnRight=
EOF

cat > %{buildroot}%{_sysconfdir}/xdg/kdeglobals << 'EOF'
[General]
AccentColor=108,66,189
ColorScheme=BreezeDark

[Icons]
Theme=tanux-minimal-skue

[KDE]
LookAndFeelPackage=org.tanux.kdekute.dark
EOF

cat > %{buildroot}%{_sysconfdir}/xdg/kscreenlockerrc << 'EOF'
[Greeter][Wallpaper][org.kde.image][General]
Image=file:///usr/share/backgrounds/tanux/tanux-dark.png
EOF

cat > %{buildroot}%{_sysconfdir}/xdg/baloofilerc << 'EOF'
[Basic Settings]
Indexing-Enabled=false
EOF

%files
%{_datadir}/tanux/kdekute-layout.js
%{_datadir}/plasma/look-and-feel/org.tanux.kdekute.dark/
%{_datadir}/plasma/look-and-feel/org.tanux.kdekute.light/
%{_libexecdir}/tanux-kdekute-setup
%{_sysconfdir}/xdg/autostart/tanux-kdekute-setup.desktop
%config(noreplace) %{_sysconfdir}/xdg/kwinrc
%config(noreplace) %{_sysconfdir}/xdg/kdeglobals
%config(noreplace) %{_sysconfdir}/xdg/kscreenlockerrc
%config(noreplace) %{_sysconfdir}/xdg/baloofilerc
