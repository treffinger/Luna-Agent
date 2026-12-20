#!/bin/sh
set -eu

chown -R app:app /mnt/memories || echo "Could not change the owner of /mnt/memories." >&2

export HOME=/home/app
exec setpriv --reuid=app --regid=app --init-groups -- "$@"
