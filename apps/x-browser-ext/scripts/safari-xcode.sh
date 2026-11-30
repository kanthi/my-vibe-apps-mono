#!/bin/sh
# Sync shared/ -> safari/, wrap safari/ in a macOS Safari app, build it, and launch it.
# Requires full Xcode (not just Command Line Tools).
# Optional: set DEVELOPMENT_TEAM=<your_team_id> to sign with your Apple Development team.
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
app_name="X to Eagle"
bundle_id="com.kanthi.X-to-Eagle"
proj_dir="$root/safari-xcode/$app_name"
proj="$proj_dir/$app_name.xcodeproj"
build_dir="$root/safari-xcode/build"
app_path="$build_dir/Build/Products/Debug/$app_name.app"

if ! xcrun --find safari-web-extension-converter >/dev/null 2>&1; then
  echo "safari-web-extension-converter was not found." >&2
  echo "Install Xcode, then run this script again from apps/x-browser-ext." >&2
  exit 1
fi

if command -v node >/dev/null 2>&1; then
  node "$root/scripts/sync.js"
else
  mkdir -p "$root/safari/src" "$root/safari/icons"
  cp -R "$root/shared/src/." "$root/safari/src/"
  cp -R "$root/shared/icons/." "$root/safari/icons/"
fi

xcrun safari-web-extension-converter "$root/safari" \
  --project-location "$root/safari-xcode" \
  --app-name "$app_name" \
  --bundle-identifier "$bundle_id" \
  --swift \
  --macos-only \
  --force \
  --no-open \
  --no-prompt

if [ -n "${DEVELOPMENT_TEAM:-}" ]; then
  xcodebuild \
    -project "$proj" \
    -scheme "$app_name" \
    -configuration Debug \
    -derivedDataPath "$build_dir" \
    DEVELOPMENT_TEAM="$DEVELOPMENT_TEAM" \
    build
else
  xcodebuild \
    -project "$proj" \
    -scheme "$app_name" \
    -configuration Debug \
    -derivedDataPath "$build_dir" \
    CODE_SIGN_IDENTITY="-" \
    CODE_SIGN_STYLE=Manual \
    DEVELOPMENT_TEAM="" \
    build
fi

pluginkit -a "$app_path/Contents/PlugIns/$app_name Extension.appex"
open "$app_path"

cat <<EOF

Built and launched: $app_path

Next steps in Safari:
1. If you didn't pass DEVELOPMENT_TEAM, enable Develop -> Allow Unsigned Extensions
   (turn on Safari -> Settings -> Advanced -> Show features for web developers first).
2. Open Safari -> Settings -> Extensions and enable "$app_name".
3. Grant website access for x.com (and any other sites you want to save images from).
EOF
