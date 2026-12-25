#!/bin/bash
set -eu
cd "$(dirname "$0")"
python=".build/mi-mobile/bin/python"
if [ ! -x "$python" ]; then
    echo '找不到本项目的 pymobiledevice3 环境，请查看 Docs/ClashMi-local.md。'
    exit 1
fi
# Only this process needs a direct connection to the image host and Apple.
unset http_proxy https_proxy all_proxy HTTP_PROXY HTTPS_PROXY ALL_PROXY
exec "$python" Scripts/mi-services.py "$@"
