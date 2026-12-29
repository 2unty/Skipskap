#!/bin/bash
if ((EUID != 0 )); then
  echo "Run as root"
  exit 1
fi
#PROJPATH=/home/hope/Skipskap
/usr/bin/nmcli dev set ${IFACE} managed no
/usr/bin/systemctl stop NetworkManager
/usr/bin/ip link set ${IFACE} down && \
/usr/sbin/iw ${IFACE} set type monitor && \
/usr/bin/ip link set ${IFACE} up
/usr/bin/systemctl start NetworkManager
"${PROJPATH}/Python/venv/bin/python3" "${PROJPATH}/Python/ScanScript.py"
