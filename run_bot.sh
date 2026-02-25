#!/bin/bash
# Uruchamia bota bez proxy (pomocne gdy system ma ustawiony proxy)
cd "$(dirname "$0")"
export no_proxy="*"
export NO_PROXY="*"
unset http_proxy HTTP_PROXY https_proxy HTTPS_PROXY all_proxy ALL_PROXY 2>/dev/null
export PYTHONPATH=.
if [ -d ".venv" ]; then
    .venv/bin/python -m app.main "$@"
else
    python3 -m app.main "$@"
fi
