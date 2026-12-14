#!/usr/bin/env bash
# Build the release archives into dist/.
#
#   tools/build.sh            build
#   tools/build.sh v1.2.0     build and check that the tag matches plugin.json "version"
#
# dist/4dev-skills.zip        the whole plugin: every skill, the connector entry, README.
#                             Claude: Customize -> Add -> Upload plugin. Other assistants: unzip.
# dist/<skill>.zip            one skill each, e.g. 4dev-onboarding.zip, the folder at the top level of the zip.
#                             Claude or ChatGPT: Upload skill.
#
# Needs bash, zip and bun. Run bun tools/check-skills.ts first; this script runs it too.
set -euo pipefail
cd "$(dirname "$0")/.."

tag="${1:-}"
version=$(bun -e 'console.log(JSON.parse(await Bun.file(".claude-plugin/plugin.json").text()).version)')
if [[ -n "$tag" && "$tag" != "v$version" ]]; then
  echo "tag $tag does not match plugin.json version $version: bump .claude-plugin/plugin.json first" >&2
  exit 1
fi

bun tools/check-skills.ts

rm -rf dist
mkdir -p dist/stage/4dev-skills
stage=dist/stage/4dev-skills

cp -R .claude-plugin "$stage/"
rm -f "$stage/.claude-plugin/marketplace.json"
cp .mcp.json README.md "$stage/"
[[ -f README.ru.md ]] && cp README.ru.md "$stage/"
[[ -f LICENSE ]] && cp LICENSE "$stage/"
cp -R skills "$stage/"

exclude=(-x '*/__pycache__/*' -x '*.pyc' -x '*/.DS_Store' -x '*/Thumbs.db')

(cd dist/stage && zip -qrX ../4dev-skills.zip 4dev-skills "${exclude[@]}")

for dir in skills/*/; do
  name=$(basename "$dir")
  if [[ -f LICENSE ]]; then cp LICENSE "$stage/skills/$name/LICENSE"; fi
  (cd "$stage/skills" && zip -qrX "../../../$name.zip" "$name" "${exclude[@]}")
done

rm -rf dist/stage
(cd dist && sha256sum -- *.zip > SHA256SUMS)
echo "built v$version:"
ls -1 dist
