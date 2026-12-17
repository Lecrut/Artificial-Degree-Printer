#!/usr/bin/env bash
# Cloud VM (Ubuntu 24.04): everything around the harness, run once after the repo, .venv and .env are in place,
# and again after a `git pull` that changes the viewer. Idempotent. Usage: bash scripts/cloud/setup_vm.sh
#   - git LFS (benchmark_summary.json), tectonic (the thesis PDF), bun, the viewer built for production
#   - adk-viewer.service: the viewer server on port 3100 (the gateway reaches it inside the VPC)
#   - adk-save.service: pushes the results to `cloud-runs` whenever the VM shuts down
#   - cron: idle_shutdown.sh every 10 min
set -euo pipefail
REPO=$(cd "$(dirname "$0")/../.." && pwd)
ME=$(whoami)

# libgraphite2, harfbuzz, fontconfig, icu: tectonic's shared libraries (the thesis PDF)
sudo apt-get install -y git-lfs unzip libgraphite2-3 libharfbuzz0b libfontconfig1 libicu74 >/dev/null
git -C "$REPO" lfs install >/dev/null && git -C "$REPO" lfs pull
# tectonic itself: the repo only bundles the Windows tectonic.exe; without this every PDF on the VM failed (17.12)
command -v tectonic >/dev/null || (cd "$(mktemp -d)" && curl --proto '=https' --tlsv1.2 -fsSL https://drop-sh.fullyjustified.net | sh && sudo mv tectonic /usr/local/bin/)
[ -x "$HOME/.bun/bin/bun" ] || curl -fsSL https://bun.sh/install | bash
BUN="$HOME/.bun/bin/bun"
export PATH="$HOME/.bun/bin:$PATH" # the viewer's scripts call `bunx`; a fresh install only puts it in ~/.bashrc
export NUXT_TELEMETRY_DISABLED=1 # nuxt prepare would ask about telemetry and wait for an answer
(cd "$REPO/viewer" && "$BUN" install && "$BUN" run build)

sudo tee /etc/systemd/system/adk-viewer.service >/dev/null <<EOF
[Unit]
Description=ADK viewer server (Nitro)
After=network-online.target
Wants=network-online.target

[Service]
User=$ME
WorkingDirectory=$REPO/viewer
Environment=HOST=0.0.0.0 PORT=3100 ADK_CLOUD=1 PATH=$HOME/.bun/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=$BUN .output/server/index.mjs
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo tee /etc/systemd/system/adk-save.service >/dev/null <<EOF
[Unit]
Description=Push ADK results to cloud-runs on shutdown
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
RemainAfterExit=yes
User=$ME
ExecStart=/bin/true
ExecStop=/bin/bash $REPO/scripts/cloud/save_results.sh
TimeoutStopSec=80

[Install]
WantedBy=multi-user.target
EOF

echo "*/10 * * * * root /bin/bash $REPO/scripts/cloud/idle_shutdown.sh" | sudo tee /etc/cron.d/adk-idle >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now adk-save.service
sudo systemctl enable adk-viewer.service && sudo systemctl restart adk-viewer.service
sleep 3 && curl -fsS -o /dev/null http://127.0.0.1:3100/api/launch && echo "viewer: OK (port 3100)"
