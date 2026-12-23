#!/usr/bin/env bash
# Installs the Node pinned in versions.lock into .tools/node. Leaves the system Node alone.
set -euo pipefail
cd "$(dirname "$0")/.."
read -r version sha < <(python3 -c 'import tomllib; n=tomllib.load(open("versions.lock","rb"))["node"]; print(n["version"], n["sha256"])')
[[ -x .tools/node/bin/node && $(.tools/node/bin/node -v) == "v$version" ]] && { echo "Node v$version already installed"; exit 0; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
curl -fsSL "https://nodejs.org/dist/v$version/node-v$version-linux-x64.tar.xz" -o "$tmp/node.tar.xz"
echo "$sha  $tmp/node.tar.xz" | sha256sum -c --quiet
mkdir "$tmp/node"
tar -xJf "$tmp/node.tar.xz" -C "$tmp/node" --strip-components=1
mkdir -p .tools
rm -rf .tools/node
mv "$tmp/node" .tools/node
echo "Installed Node $(.tools/node/bin/node -v) in .tools/node"
