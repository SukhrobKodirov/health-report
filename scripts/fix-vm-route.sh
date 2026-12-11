#!/usr/bin/env bash
# Repair the hr-lab VM connection on macOS: route first, then the repo mount.
# Needed after sleep/network changes while a Tailscale exit node is on.
set -euo pipefail

NET=192.168.252.0/24
VM_IP=192.168.252.8
REPO="$HOME/code/health-report"
MOUNT=/srv/health-report

current=$(route -n get "$VM_IP" 2>/dev/null | awk '/interface:/ {print $2}')

if [[ $current == bridge100 ]]; then
    echo "Route OK (bridge100)"
else
    echo "Route goes via ${current:-nothing}, fixing..."
    sudo route -n delete -net "$NET" >/dev/null 2>$1 || true
    sudo route -n add -net "$NET" -interface bridge100
fi


multipass exec hr-lab -- uptime

if multipass exec hr-lab -- test -d "$MOUNT/src"; then
    echo "Mount OK ($MOUNT)"
else
    echo "Mount broken, remounting..."
    multipass unmount "hr-lab:$MOUNT" 2>/dev/null || true
    multipass mount "$REPO" "hr-lab:$MOUNT"
fi