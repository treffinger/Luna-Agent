#!/bin/sh
set -eu

chown -R app:app /mnt/memories || echo "Could not change the owner of /mnt/memories." >&2
chown -R app:app /mnt/agents || echo "Could not change the owner of /mnt/agents." >&2
chown -R app:app /mnt/mcp-auth || echo "Could not change the owner of /mnt/mcp-auth." >&2
chmod 700 /mnt/mcp-auth || echo "Could not change the permissions of /mnt/mcp-auth." >&2
chown -R app:app /mnt/mcp-permissions || echo "Could not change the owner of /mnt/mcp-permissions." >&2

export HOME=/home/app
exec setpriv --reuid=app --regid=app --init-groups -- "$@"
