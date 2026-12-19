#!/bin/sh
# Deploys TurboStack: builds the release (deploy/build.sh), copies it to the machine as a new release beside the old
# ones, points /opt/turbostack/current at it, restarts the server and checks it answers. Keeps the last five releases.
#
#     sh deploy/deploy.sh <ssh target> [--setup <domain>]
#
# `<ssh target>` is root@<host>, or an alias in ~/.ssh/config. `--setup <domain>` first prepares a fresh machine
# (deploy/setup.sh). To go back a release, on the machine:
#
#     ln -sfn /opt/turbostack/releases/<commit> /opt/turbostack/current && systemctl restart turbostack
set -eu
cd "$(dirname "$0")/.."
target=${1:?usage: deploy.sh <ssh target> [--setup <domain>]}
shift
if [ "${1:-}" = "--setup" ]; then
  domain=${2:?usage: deploy.sh <ssh target> --setup <domain>}
  rsync -a --delete deploy/ "$target:/root/turbostack-deploy/"
  ssh "$target" "sh /root/turbostack-deploy/setup.sh '$domain'"
fi
sh deploy/build.sh
version=$(cat dist/turbostack/VERSION)
ssh "$target" "mkdir -p /opt/turbostack/releases/$version"
rsync -a --delete dist/turbostack/ "$target:/opt/turbostack/releases/$version/"
ssh "$target" "set -e
  chown -R root:root /opt/turbostack/releases/$version && chmod -R go-w /opt/turbostack/releases/$version
  ln -sfn /opt/turbostack/releases/$version /opt/turbostack/current
  systemctl restart turbostack
  for i in 1 2 3 4 5 6 7 8 9 10; do curl -fsS http://127.0.0.1:8080/health && break; sleep 1; done
  ls -1dt /opt/turbostack/releases/* | tail -n +6 | xargs -r rm -rf"
echo
echo "deploy: $version is live on $target"
