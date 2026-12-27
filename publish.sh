#!/bin/sh
# Run from a clean release commit on the maintainer's Mac.
set -eu
cd "$(dirname "$0")"
repo=VTOAI/product-design-mentor
version=$(cat VERSION)
tag=v$version
archive=product-design-mentor-v$version.zip
test -z "$(git status --porcelain)" || { echo 'Commit release files first' >&2; exit 1; }
test "$(git rev-parse HEAD)" = "$(git rev-parse "$tag^{commit}")"
test "$(git rev-parse HEAD)" = "$(gh api "repos/$repo/commits/$tag" --jq .sha)"
python3 -B sync.py all
python3 -B -m unittest discover -s tests
if [ "$#" -ne 2 ] || [ "$1" != "--apply" ]; then
    echo 'Preview only. Usage: sh publish.sh --apply /path/to/release-notes.md'
    exit 0
fi
test -s "$2"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
mkdir "$build/source"
git archive HEAD -o "$build/source.tar"
tar -xf "$build/source.tar" -C "$build/source"
python3 -B "$build/source/pack.py"
cmp portable.md "$build/source/portable.md"
gh release create "$tag" "$build/$archive" --repo "$repo" --verify-tag --latest --title "Product Design Mentor $tag" --notes-file "$2"
python3 -B update.py sync-release all --apply
