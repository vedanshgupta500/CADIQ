#!/bin/zsh
set -eu
project_dir="${0:A:h}"
cd "$project_dir"
swift build
mkdir -p fabiq.app/Contents/MacOS fabiq.app/Contents/Resources
cp data/product-family.json fabiq.app/Contents/Resources/product-family.json
cp assets/fabiq.icns fabiq.app/Contents/Resources/fabiq.icns
cp .build/debug/Fabiq fabiq.app/Contents/MacOS/Fabiq
cat > fabiq.app/Contents/Info.plist <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?><!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd"><plist version="1.0"><dict><key>CFBundleExecutable</key><string>Fabiq</string><key>CFBundleIdentifier</key><string>com.fabiq.app</string><key>CFBundleName</key><string>fabiq</string><key>CFBundleDisplayName</key><string>fabiq</string><key>CFBundleIconFile</key><string>fabiq</string><key>CFBundlePackageType</key><string>APPL</string><key>NSHighResolutionCapable</key><true/><key>LSMinimumSystemVersion</key><string>14.0</string></dict></plist>
PLIST
# Finder can reattach its display metadata while iCloud observes the bundle.
for signing_attempt in 1 2 3; do
 xattr -d com.apple.FinderInfo fabiq.app 2>/dev/null || true
 if codesign --force --sign - fabiq.app; then
  break
 fi
 if [[ "$signing_attempt" == 3 ]]; then
  exit 1
 fi
done
open fabiq.app
