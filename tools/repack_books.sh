#!/bin/zsh
# Repack an exploded EPUB folder from the Apple Books iCloud library into a normal .epub file.
# Usage: repack_books.sh <book folder> <out.epub>
src="$1"; out="$2"
tmp=$(mktemp -d)
cp -R "$src/" "$tmp/"
rm -rf "$tmp/iTunesMetadata.plist" "$tmp/iTunesMetadata-original.plist" "$tmp/.DS_Store"
mkdir -p "$(dirname "$out")"
rm -f "$out"
(cd "$tmp" && zip -X0q "$out" mimetype && zip -Xr9Dq "$out" . -x mimetype -x '.*')
rm -rf "$tmp"
unzip -tq "$out" && echo "OK $out"
