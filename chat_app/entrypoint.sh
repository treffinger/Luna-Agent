#!/bin/sh
set -eu

chown -R app:app /history || echo "Could not change the owner of /history." >&2

export HOME=/home/app
exec setpriv --reuid=app --regid=app --init-groups -- "$@"
