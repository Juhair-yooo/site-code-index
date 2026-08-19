#!/usr/bin/env bash
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if command -v python3 &> /dev/null; then
    python3 "$DIR/show.py" "$@"
else
    python "$DIR/show.py" "$@"
fi
