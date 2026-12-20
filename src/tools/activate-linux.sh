#!/usr/bin/env bash
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
if [[ ! -f "$repo_root/.venv/bin/activate" ]]; then
    echo "Setup fehlt: zuerst bash src/tools/setup-linux.sh ausführen." >&2
    return 1
fi
source "$repo_root/.venv/bin/activate"
export PATH="$repo_root/.tools/powershell-7.7.1:$repo_root/node_modules/.bin:$PATH"
for tool in pwsh markdownlint; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "$tool fehlt: bash src/tools/setup-linux.sh erneut ausführen." >&2
        return 1
    fi
done
