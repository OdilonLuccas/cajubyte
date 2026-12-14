#!/bin/bash
# ETAPA 3 — coloca o acesso ao OneDrive no servidor (para o backup ir para a nuvem).
set -euo pipefail
SSD=/dev/disk/by-id/ata-KINGSTON_SA400S37240G_50026B7785C4FFAA
T=$(mktemp -d); mount ${SSD}-part2 $T
install -d -m 700 $T/root/.config/rclone
install -m 600 /home/odilon/Projetos/cajubyte-servidor/config/segredos/rclone-servidor.conf $T/root/.config/rclone/rclone.conf
umount $T; echo ">> OneDrive ligado no servidor."
