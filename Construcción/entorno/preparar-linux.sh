#!/usr/bin/env bash
# Prepara Linux o WSL para desarrollar el proyecto. Se puede ejecutar varias veces.
set -euo pipefail

if ! command -v uv >/dev/null; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
fi
export PATH="$HOME/.local/bin:$PATH"

if ! command -v node >/dev/null || [[ "$(command -v node)" == /mnt/* ]]; then
    version=$(curl -fsSL https://nodejs.org/dist/index.json \
        | grep -o '"version":"v22\.[0-9.]*"' | head -1 | cut -d'"' -f4)
    mkdir -p "$HOME/.local/node"
    curl -fsSL "https://nodejs.org/dist/$version/node-$version-linux-x64.tar.xz" \
        | tar -xJ --strip-components=1 -C "$HOME/.local/node"
fi

# WSL antepone el PATH de Windows: el node y el npm de Windows no deben ganar.
linea='export PATH="$HOME/.local/node/bin:$HOME/.local/bin:$PATH"'
grep -qxF "$linea" "$HOME/.bashrc" || echo "$linea" >> "$HOME/.bashrc"
export PATH="$HOME/.local/node/bin:$PATH"

uv --version
node --version
