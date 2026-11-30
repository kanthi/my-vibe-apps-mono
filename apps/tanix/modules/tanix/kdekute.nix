# Tanix KDEKute edition.
#
# A minimal KDE Plasma 6 desktop styled after Cutefish and macOS using ONLY
# stock Plasma components (no external widgets, extensions, or plugins):
#
#   - Minimal Plasma package set (same base exclusions as security.nix, keeping
#     Dolphin, Konsole, Kate, Ark, Spectacle, KCalc, and Firefox)
#   - Slim top bar with compact app menu, global menu, tray, and single-line clock
#   - Centered floating pill dock with Application Dashboard, pinned apps, and Trash
#   - Left window buttons (close, minimize, maximize)
#   - Tanix Minimal Skue icons by default
#   - Both "KDEKute Dark" (default) and "KDEKute Light" Global Themes ready in
#     System Settings > Global Theme
{
  config,
  lib,
  pkgs,
  ...
}:

let
  cfg = config.tanix.kdekute;
  branding = config.tanix.branding;

  # Same minimal Plasma exclusions as security.nix so KDEKute stays lean.
  minimalPlasma = with pkgs.kdePackages; [
    elisa
    gwenview
    okular
    khelpcenter
    krdp
    plasma-browser-integration
    plasma-workspace-wallpapers
    plasma-keyboard
    qtvirtualkeyboard
    ffmpegthumbs
    dolphin-plugins
  ];

  # Simple SVG previews for System Settings > Global Theme.
  previewSvg =
    {
      bg0,
      bg1,
      barBg,
      barFg,
      winBg,
      winBar,
      dockBg,
    }:
    pkgs.writeText "kdekute-preview.svg" ''
      <svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500">
        <defs>
          <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stop-color="${bg0}"/>
            <stop offset="1" stop-color="${bg1}"/>
          </linearGradient>
        </defs>
        <rect width="800" height="500" fill="url(#bg)"/>
        <!-- Top bar -->
        <rect x="0" y="0" width="800" height="24" fill="${barBg}" fill-opacity="0.82"/>
        <circle cx="14" cy="12" r="5" fill="#1A379E"/>
        <rect x="28" y="9" width="28" height="6" rx="3" fill="${barFg}" fill-opacity="0.75"/>
        <rect x="64" y="9" width="24" height="6" rx="3" fill="${barFg}" fill-opacity="0.5"/>
        <rect x="730" y="9" width="54" height="6" rx="3" fill="${barFg}" fill-opacity="0.75"/>
        <!-- Sample window -->
        <rect x="130" y="74" width="540" height="330" rx="12" fill="${winBg}" fill-opacity="0.96"/>
        <path d="M142 74 H658 A12 12 0 0 1 670 86 V106 H130 V86 A12 12 0 0 1 142 74 Z" fill="${winBar}"/>
        <circle cx="150" cy="90" r="5" fill="#E05252"/>
        <circle cx="166" cy="90" r="5" fill="#E6B450"/>
        <circle cx="182" cy="90" r="5" fill="#4DB866"/>
        <rect x="150" y="128" width="130" height="250" rx="8" fill="${barFg}" fill-opacity="0.06"/>
        <rect x="300" y="136" width="220" height="14" rx="4" fill="${barFg}" fill-opacity="0.22"/>
        <rect x="300" y="166" width="330" height="10" rx="4" fill="${barFg}" fill-opacity="0.12"/>
        <rect x="300" y="188" width="290" height="10" rx="4" fill="${barFg}" fill-opacity="0.12"/>
        <!-- Floating pill dock -->
        <rect x="240" y="432" width="320" height="52" rx="16" fill="${dockBg}" fill-opacity="0.82"/>
        <rect x="256" y="442" width="32" height="32" rx="8" fill="#3A56D4"/>
        <rect x="298" y="442" width="32" height="32" rx="8" fill="#4BA3F2"/>
        <rect x="340" y="442" width="32" height="32" rx="8" fill="#2C3036"/>
        <rect x="382" y="442" width="32" height="32" rx="8" fill="#FF7A2F"/>
        <rect x="424" y="442" width="32" height="32" rx="8" fill="#6E7785"/>
        <rect x="466" y="442" width="32" height="32" rx="8" fill="#7D54E8"/>
        <rect x="514" y="442" width="30" height="32" rx="8" fill="#CBD2DC"/>
      </svg>
    '';

  darkPreview = previewSvg {
    bg0 = "#0A1030";
    bg1 = "#1A379E";
    barBg = "#141824";
    barFg = "#FFFFFF";
    winBg = "#1F232B";
    winBar = "#2A2F3A";
    dockBg = "#1B202C";
  };

  lightPreview = previewSvg {
    bg0 = "#DCE6FF";
    bg1 = "#9DB5F8";
    barBg = "#F4F6FA";
    barFg = "#1A1E29";
    winBg = "#FFFFFF";
    winBar = "#EEF1F6";
    dockBg = "#F5F7FA";
  };

  # Both KDEKute Dark and KDEKute Light Global Theme packages.
  kdekuteThemes =
    pkgs.runCommand "tanix-kdekute-themes"
      {
        nativeBuildInputs = [ pkgs.resvg ];
      }
      ''
        install_theme() {
          local id="$1"
          local name="$2"
          local desc="$3"
          local scheme="$4"
          local wall="$5"
          local preview="$6"
          local dir="$out/share/plasma/look-and-feel/$id"

          mkdir -p "$dir/contents/layouts" "$dir/contents/previews"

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
        AccentColor=${branding.accentColor}

        [kdeglobals][Icons]
        Theme=tanix-minimal-skue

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

          cp ${./assets/kdekute-layout.js} "$dir/contents/layouts/org.kde.plasma.desktop-layout.js"
          resvg --width 800 "$preview" "$dir/contents/previews/preview.png"
        }

        install_theme \
          "org.tanix.kdekute.dark" \
          "KDEKute Dark" \
          "Minimal KDE Plasma with Cutefish/macOS layout, dark theme, and Tanix Minimal Skue icons" \
          "BreezeDark" \
          "Tanix-dark" \
          "${darkPreview}"

        install_theme \
          "org.tanix.kdekute.light" \
          "KDEKute Light" \
          "Minimal KDE Plasma with Cutefish/macOS layout, light theme, and Tanix Minimal Skue icons" \
          "BreezeLight" \
          "Tanix-light" \
          "${lightPreview}"
      '';
in
{
  options.tanix.kdekute.enable = lib.mkEnableOption "Tanix KDEKute (minimal KDE Plasma with Cutefish/macOS-style layout and Dark/Light global themes)";

  config = lib.mkIf cfg.enable {
    system.nixos.variantName = lib.mkDefault "KDEKute";
    system.nixos.variant_id = lib.mkDefault "kdekute";

    tanix.branding.wallpaper = lib.mkDefault "dark";
    tanix.desktop.iconTheme = lib.mkDefault "tanix-minimal-skue";
    tanix.desktop.extras.enable = lib.mkDefault false;

    environment.plasma6.excludePackages = minimalPlasma;
    environment.systemPackages = [
      pkgs.kdePackages.kcalc
      kdekuteThemes
    ];
    environment.pathsToLink = [ "/share/plasma" ];

    services.orca.enable = lib.mkOverride 900 false;
    programs.kde-pim.enable = lib.mkOverride 900 false;
    environment.etc."xdg/baloofilerc".text = ''
      [Basic Settings]
      Indexing-Enabled=false
    '';
  };
}
