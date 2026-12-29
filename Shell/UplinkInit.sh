#!/bin/bash
if ((EUID != 0 )); then
  echo "Run as root"
  exit 1
fi
/usr/bin/systemctl stop NetworkManager && \
/usr/sbin/iw ${IFACE} set type managed && \
/usr/bin/ip link set ${IFACE} up && \
/usr/bin/systemctl start NetworkManager
