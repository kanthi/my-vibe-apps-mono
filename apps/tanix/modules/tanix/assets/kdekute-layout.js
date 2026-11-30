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
menu.writeConfig("icon", "tanix");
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
  "applications:firefox.desktop",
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
