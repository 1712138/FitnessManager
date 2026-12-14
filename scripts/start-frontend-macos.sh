#!/bin/zsh
set -e
project_dir=${0:A:h:h}
if [[ -s "$HOME/.nvm/nvm.sh" ]]; then
  source "$HOME/.nvm/nvm.sh"
  nvm use 24 >/dev/null 2>&1 || true
fi
# Prefer the official macOS installer over an older nvm version.
if [[ -x /usr/local/bin/node ]] && [[ "$(/usr/local/bin/node -p 'Number(process.versions.node.split(".")[0])')" -ge 18 ]]; then
  export PATH="/usr/local/bin:$PATH"
fi
# Homebrew's versioned Node formula is keg-only and may not be on PATH.
if [[ -x /opt/homebrew/opt/node@24/bin/node ]]; then
  export PATH="/opt/homebrew/opt/node@24/bin:$PATH"
fi
if ! command -v node >/dev/null || [[ "$(node -p 'Number(process.versions.node.split(".")[0])')" -lt 18 ]]; then
  echo '需要 Node.js 18 或更新版本。请安装 Node.js 24 LTS。' >&2
  exit 1
fi
cd "$project_dir/frontend"
if [[ ! -x node_modules/.bin/vite || ! -f node_modules/@mediapipe/tasks-vision/wasm/vision_wasm_internal.js ]]; then
  npm ci --no-audit --fetch-retries=1 --fetch-timeout=30000
fi
exec npm run dev
