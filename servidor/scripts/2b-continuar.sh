#!/bin/bash
# ETAPA 2b — continua a etapa 2 a partir da cópia dos arquivos (após o erro do rsync).
# Rodar no sistema portátil com: pkexec bash 2b-continuar.sh
set -euo pipefail
exec > >(tee /home/odilon/Projetos/cajubyte-servidor/docs/log-instalacao-continuacao.txt) 2>&1
SSD=/dev/disk/by-id/ata-KINGSTON_SA400S37240G_50026B7785C4FFAA
HD=/dev/disk/by-id/ata-WDC_WD1002FBYS-02A6B0_WD-WMATV6232055
P=/home/odilon/Projetos/cajubyte-servidor
T=/mnt/cajubyte; P=/home/odilon/Projetos/cajubyte-servidor; C=$T/srv/cajubyte
findmnt $T/srv/dados >/dev/null || { echo "ERRO: discos não montados"; exit 1; }
# HD de dados + arquivos da Cajubyte
mkdir -p $T/srv/dados/{arquivos/Cajubyte/Projetos,arquivos/Clientes,backups}
rsync -a /home/odilon/Documentos/Campanha-Pequenas-Empresas/ $T/srv/dados/arquivos/Cajubyte/Campanha/
for r in cajubyte-site cajubyte-ferramentas; do rsync -a /home/odilon/Projetos/$r/ $T/srv/dados/arquivos/Cajubyte/Projetos/$r/; done
rsync -a --exclude 'config/segredos/' $P/ $T/srv/dados/arquivos/Cajubyte/Projetos/cajubyte-servidor/
chown -R 1000:1000 $T/srv/dados/arquivos
chroot $T /bin/bash -e <<'EOF'
systemctl enable systemd-networkd systemd-resolved ssh docker tailscaled nftables smartmontools avahi-daemon cajubyte.service cajubyte-backup.timer unattended-upgrades
EOF

echo ">> 6/6 Finalizando"
rm -f $T/usr/sbin/policy-rc.d $T/etc/resolv.conf.tmp
ln -sf /run/systemd/resolve/stub-resolv.conf $T/etc/resolv.conf
for f in run sys/firmware/efi/efivars sys proc dev/pts dev; do umount $T/$f; done
umount $T/srv/dados $T/boot/efi $T
efibootmgr | grep -iE "BootOrder|cajubyte|debian" || true
echo ">> ETAPA 2 concluída. Pode desligar, tirar o SSD portátil e ligar o servidor."
