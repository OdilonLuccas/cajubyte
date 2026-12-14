#!/bin/bash
# ETAPA 1 — copia o servidor antigo para o SSD portátil e ZERA os 3 discos internos.
# Rodar no sistema portátil (SSD USB) com: sudo bash 1-backup-e-zerar.sh
set -euo pipefail
HD=/dev/disk/by-id/ata-WDC_WD1002FBYS-02A6B0_WD-WMATV6232055
SSD240=/dev/disk/by-id/ata-KINGSTON_SA400S37240G_50026B7785C4FFAA
SSD960=/dev/disk/by-id/ata-KINGSTON_SA400S37960G_50026B7784AA110B
DEST=/home/odilon/Backup-servidor-antigo-$(date +%F)
# segurança: nunca mexer no disco onde o sistema atual roda
RAIZ=$(lsblk -no PKNAME "$(findmnt -no SOURCE /)")
for d in $HD $SSD240 $SSD960; do
  [ "$(basename "$(readlink -f $d)")" = "$RAIZ" ] && { echo "ERRO: $d é o disco do sistema atual!"; exit 1; }
done
mkdir -p "$DEST"; chmod 700 "$DEST"
echo ">> Copiando dados antigos para $DEST ..."
M=$(mktemp -d)
copiar() { # $1=partição $2=nome $3...=pastas
  local p=$1 n=$2; shift 2
  mkdir -p "$M/$n"; mount -o ro "$p" "$M/$n"
  ( cd "$M/$n" && tar --ignore-failed-read -czpf "$DEST/$n.tar.gz" "$@" 2>/dev/null || true )
  umount "$M/$n"
}
for p in ${HD}-part1 ${SSD240}-part2 ${SSD960}-part2; do umount "$p" 2>/dev/null || true; done
copiar ${SSD960}-part2 servidor-debian960 etc opt/intranet home/odilon srv var/lib/docker/volumes
copiar ${SSD240}-part2 server-pandora-ubuntu240 etc home srv opt
copiar ${HD}-part1 hd-srv-dados .
chown -R odilon:odilon "$DEST"
ls -lh "$DEST"
echo ">> Zerando discos ..."
for d in $SSD240 $SSD960; do wipefs -a "$d"-part* 2>/dev/null || true; wipefs -a "$d"; blkdiscard -f "$d" || sgdisk --zap-all "$d"; done
wipefs -a ${HD}-part* 2>/dev/null || true; wipefs -a $HD; sgdisk --zap-all $HD
dd if=/dev/zero of=$HD bs=1M count=200 status=none
partprobe 2>/dev/null || true
lsblk -o NAME,SIZE,MODEL,FSTYPE
echo ">> ETAPA 1 concluída."
