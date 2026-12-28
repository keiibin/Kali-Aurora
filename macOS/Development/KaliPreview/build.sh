#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
root=$PWD
if (( $# > 1 )); then
  exit 2
fi
if (( $# == 1 )); then
  [[ $1 =~ ^beta1-[a-z0-9_]+$ ]] || exit 2
  (cd ".build/kali-beta1/$1" && shasum -a 256 -c SHA256SUMS)
fi
mkdir -p "$root/.build/KaliPreview"
work=$(mktemp -d "$root/.build/KaliPreview/stage.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
mkdir -p "$work/Packaging" "$work/Recovery"
cp -R Package.swift Sources Tests Plugins Development "$work/"
cp Packaging/identity.conf "$work/Packaging/"
cp -R Recovery/{Native,Sources} "$work/Recovery/"
# The staged target has a single entry point and no live launch menu.
target="$work/Sources/AuroraAppleInstallerApp"
mv "$target/AuroraAppleInstallerApp.swift" "$target/Playground" "$work/"
cp Development/KaliPreview/KaliPreview.swift Development/PlaygroundFixtures/DistributionFixtures.swift "$target/"
cd "$work"
export AURORA_FLAVOUR=aurora AURORA_PLAYGROUND=0
swift build -c debug -j "${AURORA_BUILD_JOBS:-10}" --product AuroraAppleInstallerApp
mkdir -p "$root/.build/KaliPreview"
out=$(mktemp -d "$root/.build/KaliPreview/build.XXXXXXXX")
app="$out/Aurora Kali Preview.app"
mkdir -p "$app/Contents/MacOS"
cp .build/debug/AuroraAppleInstallerApp "$app/Contents/MacOS/KaliPreview"
cp -R "$root/Resources" "$app/Contents/"
if (( $# == 1 )); then
  cp "$root/.build/kali-beta1/$1/validation.json" "$app/Contents/Resources/"
fi
cat > "$app/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>CFBundleName</key><string>Aurora Kali Preview</string>
<key>CFBundleIdentifier</key><string>local.aurora.kali-preview</string>
<key>CFBundleExecutable</key><string>KaliPreview</string>
<key>CFBundlePackageType</key><string>APPL</string>
<key>CFBundleVersion</key><string>1</string>
<key>AuroraPreviewOnly</key><true/>
</dict></plist>
PLIST
codesign --force --sign - "$app"
codesign --verify --strict "$app"
printf '%s\n' "$app"
