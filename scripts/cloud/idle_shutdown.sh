#!/usr/bin/env bash
# Cloud VM safety net, run by root cron every 10 min (setup_vm.sh installs it): power off after 30 min with no
# main.py, no SSH session and no open connection to the viewer server (a live page holds its stream open).
stamp=/tmp/adk_idle_since
if pgrep -f "main.py" >/dev/null || [ -n "$(who)" ] || [ -n "$(ss -Htn state established '( sport = :3100 )')" ]; then
  rm -f "$stamp"; exit 0
fi
[ -f "$stamp" ] || { date +%s > "$stamp"; exit 0; }
if (( $(date +%s) - $(cat "$stamp") >= 1800 )); then /sbin/shutdown -h now; fi
