#!/bin/bash

# Start order should be: ControlPanelInit.sh, BackendInit.sh, DisplayInit.sh

set -e

if ((EUID != 0 )); then
  echo "Run as root"
  exit 1
fi
trap 'trap - EXIT; kill 0' EXIT

export IFACE="wlan1"                    # The interface assigned to your network adapter
export RUNUSER="hope"                   # The user that's running this instance
export HOMEDIR="/home/$RUNUSER"         # The user's home director
export PROJPATH="${HOMEDIR}/Skipskap"   # The path where the repository is located
export DISPLAY=":0"
export XAUTHORITY="${HOMEDIR}/.Xauthority"

"${PROJPATH}/Python/venv/bin/python3" "${PROJPATH}/Python/ControlPanel.py" &
"${PROJPATH}/Python/venv/bin/python3" "${PROJPATH}/Python/Endpoints.py" &

sudo rfkill unblock all
sudo --preserve-env=RUNUSER,HOMEDIR,DISPLAY,XAUTHORITY,PROJPATH -u $RUNUSER "${PROJPATH}/Shell/DisplayInit.sh"

wait
