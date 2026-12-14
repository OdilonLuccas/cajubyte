#!/bin/bash
# ETAPA 2 — instala o Debian 13 do servidor no SSD 240 GB e prepara o HD 1 TB.
# Rodar no sistema portátil com: pkexec bash 2-instalar-servidor.sh
set -euo pipefail
exec > >(tee /home/odilon/Projetos/cajubyte-servidor/docs/log-instalacao.txt) 2>&1
SSD=/dev/disk/by-id/ata-KINGSTON_SA400S37240G_50026B7785C4FFAA
HD=/dev/disk/by-id/ata-WDC_WD1002FBYS-02A6B0_WD-WMATV6232055
P=/home/odilon/Projetos/cajubyte-servidor
BKP=/home/odilon/Backup-servidor-antigo-2026-12-09/servidor-debian960.tar.gz
T=/mnt/cajubyte
RAIZ=$(lsblk -no PKNAME "$(findmnt -no SOURCE /)")
for d in $SSD $HD; do [ "$(basename "$(readlink -f $d)")" = "$RAIZ" ] && { echo "ERRO: disco do sistema atual"; exit 1; }; done

echo ">> 1/6 Particionando"
sgdisk --zap-all $SSD; sgdisk -n1:0:+1G -t1:ef00 -c1:EFI -n2:0:0 -t2:8304 -c2:cajubyte-root $SSD
sgdisk --zap-all $HD;  sgdisk -n1:0:0 -t1:8300 -c1:cajubyte-dados $HD
partprobe; udevadm settle; sleep 2
mkfs.vfat -F32 -n CAJU-EFI ${SSD}-part1
mkfs.ext4 -F -q -L cajubyte-root ${SSD}-part2
mkfs.ext4 -F -q -m 1 -L cajubyte-dados ${HD}-part1
mkdir -p $T; mount ${SSD}-part2 $T; mkdir -p $T/boot/efi $T/srv/dados
mount ${SSD}-part1 $T/boot/efi; mount ${HD}-part1 $T/srv/dados

echo ">> 2/6 Baixando o Debian 13 (alguns minutos)"
debootstrap --arch amd64 --include=locales,ca-certificates,curl,gnupg trixie $T http://deb.debian.org/debian

echo ">> 3/6 Configuração básica"
U_ROOT=$(blkid -s UUID -o value ${SSD}-part2); U_EFI=$(blkid -s UUID -o value ${SSD}-part1); U_HD=$(blkid -s UUID -o value ${HD}-part1)
cat > $T/etc/fstab <<EOF
UUID=$U_ROOT /         ext4 errors=remount-ro,noatime 0 1
UUID=$U_EFI  /boot/efi vfat umask=0077 0 1
UUID=$U_HD   /srv/dados ext4 defaults,noatime,nofail 0 2
/swapfile    none      swap sw 0 0
EOF
echo cajubyte > $T/etc/hostname
printf '127.0.0.1 localhost\n127.0.1.1 cajubyte\n::1 localhost ip6-localhost ip6-loopback\n' > $T/etc/hosts
cat > $T/etc/apt/sources.list.d/debian.sources <<EOF
Types: deb
URIs: http://deb.debian.org/debian
Suites: trixie trixie-updates
Components: main contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

Types: deb
URIs: http://security.debian.org/debian-security
Suites: trixie-security
Components: main contrib non-free non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
EOF
rm -f $T/etc/apt/sources.list
mkdir -p $T/etc/apt/keyrings
cp /etc/apt/keyrings/docker.asc $T/etc/apt/keyrings/
cp /usr/share/keyrings/tailscale-archive-keyring.gpg $T/etc/apt/keyrings/
echo "deb [signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian trixie stable" > $T/etc/apt/sources.list.d/docker.list
echo "deb [signed-by=/etc/apt/keyrings/tailscale-archive-keyring.gpg] https://pkgs.tailscale.com/stable/debian trixie main" > $T/etc/apt/sources.list.d/tailscale.list
printf 'XKBMODEL="abnt2"\nXKBLAYOUT="br"\nXKBVARIANT=""\nXKBOPTIONS=""\nBACKSPACE="guess"\n' > $T/etc/default/keyboard
echo "pt_BR.UTF-8 UTF-8" > $T/etc/locale.gen; echo "LANG=pt_BR.UTF-8" > $T/etc/default/locale
ln -sf /usr/share/zoneinfo/America/Maceio $T/etc/localtime; echo America/Maceio > $T/etc/timezone
mkdir -p $T/etc/systemd/network
printf '[Match]\nName=en*\n\n[Network]\nDHCP=yes\nMulticastDNS=no\n' > $T/etc/systemd/network/20-cabo.network
printf '#!/bin/sh\nexit 101\n' > $T/usr/sbin/policy-rc.d; chmod +x $T/usr/sbin/policy-rc.d

for f in dev dev/pts proc sys sys/firmware/efi/efivars run; do mkdir -p $T/$f; mount --bind /$f $T/$f; done
cp /etc/resolv.conf $T/etc/resolv.conf.tmp; rm -f $T/etc/resolv.conf; cp $T/etc/resolv.conf.tmp $T/etc/resolv.conf
grep -q '^nameserver 127' $T/etc/resolv.conf && echo "nameserver 1.1.1.1" > $T/etc/resolv.conf

echo ">> 4/6 Instalando programas no servidor"
SENHA=$(cat $P/config/segredos/senha-servidor.txt)
chroot $T /bin/bash -e <<EOF
export DEBIAN_FRONTEND=noninteractive
locale-gen
apt-get update
apt-get install -y linux-image-amd64 grub-efi-amd64 efibootmgr intel-microcode firmware-realtek firmware-misc-nonfree \
  console-setup keyboard-configuration sudo openssh-server jq nftables unattended-upgrades apt-listchanges \
  smartmontools restic rclone sqlite3 htop nano rsync avahi-daemon libnss-mdns systemd-resolved systemd-timesyncd \
  needrestart bash-completion man-db less wget lm-sensors dosfstools
rm -f /etc/resolv.conf; echo "nameserver 1.1.1.1" > /etc/resolv.conf
apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin docker-buildx-plugin tailscale
useradd -m -s /bin/bash -u 1000 -G sudo,docker,adm odilon
echo "odilon:$SENHA" | chpasswd
passwd -l root
sed -i 's/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=3/' /etc/default/grub
grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=cajubyte
grub-install --target=x86_64-efi --efi-directory=/boot/efi --removable
update-grub
fallocate -l 4G /swapfile; chmod 600 /swapfile; mkswap /swapfile
echo "vm.swappiness=10" > /etc/sysctl.d/90-cajubyte.conf
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' > /etc/apt/apt.conf.d/20auto-upgrades
EOF

echo ">> 5/6 Configurando o servidor Cajubyte"
S=$P/config/sistema
install -m 755 $S/cajubyte-iniciar $S/cajubyte-backup $T/usr/local/sbin/
install -m 644 $S/cajubyte.service $S/cajubyte-backup.service $S/cajubyte-backup.timer $T/etc/systemd/system/
install -m 755 $S/nftables.conf $T/etc/nftables.conf
install -m 600 $P/config/segredos/senha-restic.txt $T/root/.restic-senha
mkdir -p $T/etc/docker; echo '{"log-driver":"local","live-restore":true}' > $T/etc/docker/daemon.json
mkdir -p $T/etc/ssh/sshd_config.d $T/etc/issue.d
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin no\n' > $T/etc/ssh/sshd_config.d/10-cajubyte.conf
install -d -m 700 -o 1000 -g 1000 $T/home/odilon/.ssh
install -m 600 -o 1000 -g 1000 /home/odilon/.ssh/id_ed25519.pub $T/home/odilon/.ssh/authorized_keys
# programas
C=$T/srv/cajubyte; mkdir -p $C/dados/{n8n,waha,uptime-kuma,vaultwarden,filebrowser,filebrowser-config,caddy}
cp -r $P/config/{compose.yaml,Caddyfile,painel,glpi} $C/; install -m 600 $P/config/segredos/.env $C/.env
cp -r $P/docs $C/documentacao 2>/dev/null || true
# cofre de senhas antigo (Vaultwarden) restaurado
TMP=$(mktemp -d); tar xzf $BKP -C $TMP opt/intranet/apps/vaultwarden && cp -a $TMP/opt/intranet/apps/vaultwarden/. $C/dados/vaultwarden/; rm -rf $TMP
chown -R 1000:1000 $C; chown -R root:root $C/dados/vaultwarden $C/dados/caddy
# HD de dados + arquivos da Cajubyte
mkdir -p $T/srv/dados/{arquivos/Cajubyte/Projetos,arquivos/Clientes,backups}
rsync -a /home/odilon/Documentos/Campanha-Pequenas-Empresas/ $T/srv/dados/arquivos/Cajubyte/Campanha/
for r in cajubyte-site cajubyte-ferramentas; do rsync -a /home/odilon/Projetos/$r/ $T/srv/dados/arquivos/Cajubyte/Projetos/$r/; done
rsync -a --exclude 'config/segredos/.env' --exclude 'config/segredos/senha-*' $P/ $T/srv/dados/arquivos/Cajubyte/Projetos/cajubyte-servidor/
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
