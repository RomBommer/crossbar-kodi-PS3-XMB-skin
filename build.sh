#!/bin/bash
# Build installable Kodi zips into dist/ (Kodi: Add-ons > Install from zip file).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p dist
for a in skin.crossbar resource.uisounds.crossbar; do
  v=$(grep -o 'version="[0-9.]*"' "$a/addon.xml" | sed -n 2p | cut -d'"' -f2)
  rm -f "dist/$a-$v.zip"
  zip -qr -X "dist/$a-$v.zip" "$a" -x '*/.*'
  echo "dist/$a-$v.zip $(du -h "dist/$a-$v.zip" | cut -f1)"
done
