#!/bin/sh
# Installs centsible-llm into its own environment and links the command into ~/.local/bin.
set -e
src=$(cd "$(dirname "$0")" && pwd)
env_dir="$HOME/.local/share/centsible-llm"
command -v claude >/dev/null 2>&1 || { echo "Install Claude Code first: https://claude.com/claude-code"; exit 1; }
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' || { echo "Python 3.9 or later is needed."; exit 1; }
python3 -m venv "$env_dir"
"$env_dir/bin/pip" install -q "$src"
mkdir -p "$HOME/.local/bin"
ln -sf "$env_dir/bin/centsible-llm" "$HOME/.local/bin/centsible-llm"
echo "Installed. Run: centsible-llm"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "Add $HOME/.local/bin to your PATH first." ;; esac
