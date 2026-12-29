#!/bin/bash

# Start order should be: ControlPanelInit.sh, BackendInit.sh, startDisplay.sh*
#
# In-display options are: MonitorInit.sh (For scanning) and StartBeacon.sh* (For node graph)
set -e
if ((EUID != 0 )); then
  echo "Run as root"
  exit 1
fi
trap 'trap - EXIT; kill 0' EXIT
export RUNUSER="hope"
export HOMEDIR="/home/$RUNUSER"
export DISPLAY=":0"
export XAUTHORITY="${HOMEDIR}/.Xauthority"
export PROJPATH="${HOMEDIR}/Skipskap"
"${PROJPATH}/Python/venv/bin/python3" "${PROJPATH}/Python/ControlPanel.py" &
"${PROJPATH}/Python/venv/bin/python3" "${PROJPATH}/Python/Endpoints.py" &
sudo rfkill unblock all
sudo --preserve-env=RUNUSER,HOMEDIR,DISPLAY,XAUTHORITY,PROJPATH -u $RUNUSER "${PROJPATH}/Shell/DisplayInit.sh"
wait
