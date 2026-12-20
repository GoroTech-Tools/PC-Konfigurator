#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"

if [[ "$(uname -s)" != Linux ]]; then
    echo "Dieses Setup unterstützt nur Linux." >&2
    exit 1
fi

for tool in python3 npm node git curl sha256sum tar; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "Voraussetzung fehlt: $tool. Bitte vor dem Setup installieren." >&2
        exit 1
    fi
done

if ! python3 -c 'import tkinter' >/dev/null 2>&1; then
    echo "Voraussetzung fehlt: Python-Tkinter (z. B. python3-tk unter Ubuntu)." >&2
    exit 1
fi

if ! command -v pwsh >/dev/null 2>&1; then
    if [[ "$(uname -m)" != x86_64 ]]; then
        echo "PowerShell muss auf dieser Architektur bereits installiert sein." >&2
        exit 1
    fi
    version=7.7.1
    checksum=a65a8c81e51dbc4d4f492c737b0a0c635444107748bfb470b04819932dde79eb
    tools_dir="$repo_root/.tools"
    powershell_dir="$tools_dir/powershell-$version"
    archive="$tools_dir/powershell-$version-linux-x64.tar.gz"
    mkdir -p "$powershell_dir"
    if [[ ! -f "$powershell_dir/.installed" ]] || ! "$powershell_dir/pwsh" --version >/dev/null; then
        curl --fail --location --retry 3 --output "$archive" \
            "https://github.com/PowerShell/PowerShell/releases/download/v$version/powershell-$version-linux-x64.tar.gz"
        echo "$checksum  $archive" | sha256sum --check
        tar -xzf "$archive" -C "$powershell_dir"
        chmod +x "$powershell_dir/pwsh"
        "$powershell_dir/pwsh" --version
        touch "$powershell_dir/.installed"
        rm "$archive"
    fi
    export PATH="$powershell_dir:$PATH"
fi

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-build.txt
npm ci

export PATH="$repo_root/.venv/bin:$repo_root/node_modules/.bin:$PATH"
pwsh --version
python -c 'import customtkinter, openpyxl, docx, psutil, lxml, PyInstaller'
python -m unittest discover -s tests
pwsh -NoProfile -File src/tools/lint-markdown.ps1 -Quiet
echo "Setup abgeschlossen. Für neue Shells: source src/tools/activate-linux.sh"
