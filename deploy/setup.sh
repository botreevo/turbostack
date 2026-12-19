#!/bin/sh
# Prepares a fresh Debian 12 or Ubuntu 24.04 machine for TurboStack, once, as root: node 22 and Caddy from their own
# apt repositories, a `turbostack` user that owns nothing but its data, the systemd units, Caddy's site and a daily backup.
# deploy.sh runs it (`sh deploy/deploy.sh root@<host> --setup <domain>`); running it again changes nothing that is
# already set up, except that it rewrites the Caddyfile and the units from this directory.
#
#     sh setup.sh <domain>
set -eu
domain=${1:?usage: setup.sh <domain>}
case "$domain" in
  *[!a-z0-9.-]* | "" | .* | *..*) echo "setup: \"$domain\" is not a domain name" >&2; exit 2 ;;
esac
here=$(cd "$(dirname "$0")" && pwd)
export DEBIAN_FRONTEND=noninteractive

apt-get update
apt-get install -y ca-certificates curl gnupg rsync debian-keyring debian-archive-keyring apt-transport-https unattended-upgrades
install -d -m 0755 /etc/apt/keyrings
if [ ! -f /etc/apt/keyrings/nodesource.gpg ]; then
  curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg
  echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_22.x nodistro main" > /etc/apt/sources.list.d/nodesource.list
fi
if [ ! -f /usr/share/keyrings/caddy-stable-archive-keyring.gpg ]; then
  curl -fsSL https://dl.cloudsmith.io/public/caddy/stable/gpg.key | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -fsSL https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt -o /etc/apt/sources.list.d/caddy-stable.list
fi
apt-get update
apt-get install -y nodejs caddy

id turbostack >/dev/null 2>&1 || useradd --system --home-dir /nonexistent --shell /usr/sbin/nologin turbostack
install -d -m 0755 /opt/turbostack /opt/turbostack/releases
install -d -m 0750 /etc/turbostack
[ -f /etc/turbostack/turbostack.env ] || sed "s/SITE_DOMAIN/$domain/" "$here/turbostack.env.example" > /etc/turbostack/turbostack.env
install -m 0644 "$here/turbostack.service" "$here/turbostack-backup.service" "$here/turbostack-backup.timer" /etc/systemd/system/
sed "s/SITE_DOMAIN/$domain/" "$here/Caddyfile" > /etc/caddy/Caddyfile
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile

systemctl daemon-reload
systemctl enable turbostack
systemctl enable --now turbostack-backup.timer
systemctl reload caddy || systemctl restart caddy
if command -v ufw >/dev/null 2>&1; then
  ufw allow OpenSSH && ufw allow 80/tcp && ufw allow 443/tcp && ufw --force enable
fi
echo "setup: ready for $domain; TurboStack starts with the first deploy"
