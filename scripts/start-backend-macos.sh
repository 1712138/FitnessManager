#!/bin/zsh
set -e
project_dir=${0:A:h:h}
cd "$project_dir/backend"
if [[ ! -f .env ]]; then
  echo '缺少 backend/.env；请先复制 backend/.env.example 并填写配置。' >&2
  exit 1
fi
python_supported() {
  "$1" -c 'import sys; raise SystemExit(sys.version_info < (3, 10))' >/dev/null 2>&1
}
if [[ ! -x .venv/bin/python ]]; then
  for candidate in python3 python3.14 python3.13 python3.12 python3.11 python3.10; do
    if command -v "$candidate" >/dev/null 2>&1 && python_supported "$candidate"; then
      "$candidate" -m venv .venv
      break
    fi
  done
fi
if [[ ! -x .venv/bin/python ]] || ! python_supported .venv/bin/python; then
  echo '后端需要 Python 3.10 或更新版本。请安装后删除旧的 backend/.venv，再重新启动。' >&2
  exit 1
fi
if ! .venv/bin/python -c 'import fastapi, multipart, tencentcloud' >/dev/null 2>&1; then
  .venv/bin/python -m pip install -r requirements.txt
fi
exec .venv/bin/python app.py
