# Deploying TurboStack

TurboStack is the page `web/game.wac` and its server `server/server.wac`. It runs on one ordinary Linux machine,
with nothing specific to any vendor:

- **Caddy** terminates TLS (it gets and renews the certificate from Let's Encrypt itself) and passes every request to
  the server on 127.0.0.1:8080.
- **The server** is a `wac app`, run by node under systemd as the `turbostack` user (`turbostack.service`). It serves the page
  and the about page, and keeps each account's moves, saved game, finished games and nickname as files in `/var/lib/turbostack`, which only
  it can read.
- **A daily backup** (`turbostack-backup.timer`) tars `/var/lib/turbostack` into `/var/backups/turbostack` and keeps 14 days of them.
- **Releases** go to `/opt/turbostack/releases/<commit>`, with `/opt/turbostack/current` pointing at the live one; the last
  five are kept, so going back is one symlink and a restart.

## What Andrew provides

1. **A machine.** Any small VM: 1 vCPU, 1 GB of RAM, 20 GB of disk, Debian 12 or Ubuntu 24.04, with a public IPv4
   address (IPv6 too, if the provider gives one). The server needs little: a move is under 8 KB and is appended to a
   file. Ports 22, 80 and 443 open to the internet; 80 is needed for the certificate and redirects to 443.
2. **SSH access as root** from the machine that deploys, by key. (A user with passwordless `sudo` works too, with the
   scripts' `ssh` commands run through `sudo`; root is simpler for a machine that does one thing.)
3. **A domain name**, such as `turbostack.example.org`, with DNS records pointing at the machine: an `A` record for its
   IPv4 address and an `AAAA` record for its IPv6 one, if it has one. They must resolve before the first deploy, or
   Caddy cannot get a certificate.
4. **Nothing secret.** Accounts are anonymous: an account is a random key the server hands out, kept in the
   browser's cookie, with nothing to sign and no email or password behind it. So the server needs no keys, tokens or
   passwords; the only secret is SSH access to the machine.
5. **A decision on retention**, if not the defaults: games are deleted 12 months after they started
   (`RETENTION_DAYS`), and at most 10 GB is kept in all and 20 MB for one player (`MAX_TOTAL_MB`, `MAX_PLAYER_MB`),
   in `/etc/turbostack/turbostack.env`. The about page says 12 months and 14 days of backups; change it with them.
6. **Optionally, off-machine backups.** The daily backups stay on the machine. Copying `/var/backups/turbostack` elsewhere
   (the provider's snapshots, or `rsync` to another host) would survive losing the machine; they hold players' moves,
   so keep them where only Andrew can read them, and no longer than 14 days.

## How to deploy

The machine that deploys needs this repository, `wac` (`~/.wac/bin/wac`, at the commit `wac.json5` pins),
`node`, `rsync` and `ssh`.

The first time, which also prepares the machine (`setup.sh`: node 22 and Caddy from their own apt repositories, the
`turbostack` user, the units, the Caddyfile and the firewall):

```sh
sh deploy/deploy.sh root@<host> --setup turbostack.example.org
```

Every time after that:

```sh
sh deploy/deploy.sh root@<host>
```

It builds the release (`deploy/build.sh`: the pages, the server as a `wac app`, and the `wac` that runs it), copies
it, switches `/opt/turbostack/current` to it, restarts the server and checks that `/health` answers.

To go back to an earlier release, on the machine:

```sh
ls -1t /opt/turbostack/releases
ln -sfn /opt/turbostack/releases/<commit> /opt/turbostack/current && systemctl restart turbostack
```

Logs are in the journal: `journalctl -u turbostack`. They say what was asked and how it was answered, and for which account (its
directory under `players/` and its nickname), never an account key, a link code, an address or a body. To list the
accounts with nicknames: `grep -H . /var/lib/turbostack/players/*/profile.json`. Caddy writes no access log.

## Checking it

- `https://<domain>/health` answers `{"ok":true}`.
- The game loads at `https://<domain>/` with no account, offering "Play with an account".
- Creating an account saves the game as it is played; moves appear under `/var/lib/turbostack/players/`.
- "Link another device" gives a link code that signs a second browser in to the same account and picks up the game.
- "Delete my data" removes the account's files.
- Rooms: "Room" in the page's mode menu makes a room or joins one by its code; `/#room-CODE` is the invitation and
  `/watch#CODE` the same room for a television. They need the proxy to pass WebSocket upgrades on `/api/room/`.
  A match under way lives in the server's memory, so a restart ends it; finished matches are files in
  `DATA_DIR/matches`. `tools/roombots.mjs` fills a room with scripted players for trying it.

## Trying it locally

```sh
sh tools/site.sh
wac update && PORT=8080 DATA_DIR=/tmp/turbostack-data \
  wac run --allow-read --allow-write --allow-net --allow-env server/server.wac dist/site/index.html dist/site/about.html dist/site/watch.html
```

Then open `http://localhost:8080/`. Behind a reverse proxy on another host, set `TRUST_PROXY=1` so the server
rate-limits by the `X-Forwarded-For` address; on the same machine it trusts the header from loopback anyway. Browsers accept its `Secure` cookie on `localhost` without TLS.

### Installing it as an app

The site build uses OpenSSL to hash the browser install helper for the page's content security policy.
Keep `manifest.webmanifest` and the three `stack-*.png` icons beside `index.html`. The server serves those four
files from that directory. Relative URLs also work on a static site under a path prefix.

Open the HTTPS site on a phone. Use **Install TurboStack** on the mode picker when offered, or open
**Settings** after choosing a mode for browser-specific installation options. Launching from the home
screen opens `/` without a room code or replay fragment. Launch requires connectivity.
No service worker caches pages, account data or API responses.

For a local smoke test use the loopback server above. Check the browser's Manifest panel for the
standalone display mode and icons. In Timer, switch to Analysis, then back to Play and confirm the board
is paused. In a room, the match continues when viewing other tabs.
