#!/bin/bash
# Constrói a ISO da TUGADC. Tem de correr como root num Debian (ver README).
set -euo pipefail
cd "$(dirname "$0")/.."
RAIZ=$PWD
VERSAO=$(cat VERSAO)
AREAS="main contrib non-free non-free-firmware"

if [ "$(id -u)" -ne 0 ]; then echo "Corre com sudo." >&2; exit 1; fi

echo "::group::Preparar ferramentas"
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8
rm -f /etc/apt/sources.list.d/debian.sources
echo "deb http://deb.debian.org/debian testing $AREAS" > /etc/apt/sources.list
apt-get update
apt-get install -y --no-install-recommends live-build debootstrap ca-certificates \
    xorriso mtools dosfstools squashfs-tools rsync file cpio qt6-l10n-tools curl jq unzip
echo "::endgroup::"

# tudo o que é gerado fica em construcao/
if [ -d construcao ]; then
    (cd construcao && lb clean --purge) || true
    rm -rf construcao
fi
mkdir -p construcao/config saida
cp VERSAO construcao/
cp -r pacotes/tugadc-visual/usr/share/grub/themes/tugadc construcao/tema-grub
cp -r config/. construcao/config/
chmod 755 construcao/config/hooks/normal/*

echo "::group::Verificar pacotes"
scripts/verificar-pacotes.sh
echo "::endgroup::"

echo "::group::App de kernels e uBlock Origin"
# A app de kernels vem do repositório APT próprio; o apt confirma a assinatura.
# O .deb já traz a ligação ao repositório e a chave, por isso não se usa config/archives:
# a mesma ligação em dois ficheiros faz o apt parar com "Conflicting values set for option Signed-By".
REPO=$(sed -n 's/^URIs: *//p' repositorio/tugadc-kernel-installer.sources)
mkdir -p construcao/config/packages.chroot construcao/config/includes.chroot
curl -fsSL --retry 5 --retry-delay 10 -o /dev/null "$REPO/dists/stable/InRelease" \
    || { echo "::error::O repositório $REPO não responde. Confirma que está público e com o GitHub Pages ligado."; exit 1; }
install -m 644 repositorio/tugadc.gpg /usr/share/keyrings/tugadc-kernel-installer.gpg
install -m 644 repositorio/tugadc-kernel-installer.sources /etc/apt/sources.list.d/
apt-get update
(cd construcao/config/packages.chroot && apt-get download tugadc-kernel-installer && ls -l)
rm /etc/apt/sources.list.d/tugadc-kernel-installer.sources
apt-get update -qq

# uBlock Origin: a extensão oficial, assinada pela Mozilla. Em cada perfil novo o Firefox
# instala-a a partir daqui, sem internet; depois atualiza-se sozinha. O pacote do Debian
# saiu do testing em dezembro de 2026, com uma falha de segurança por corrigir.
UBO=uBlock0@raymondhill.net
curl -fsSL --retry 5 https://addons.mozilla.org/api/v5/addons/addon/ublock-origin/ -o /tmp/ubo.json
[ "$(jq -r .guid /tmp/ubo.json)" = "$UBO" ]
curl -fsSL --retry 5 "$(jq -r .current_version.file.url /tmp/ubo.json)" -o /tmp/ubo.xpi
echo "$(jq -r .current_version.file.hash /tmp/ubo.json | sed 's/^sha256://')  /tmp/ubo.xpi" | sha256sum -c
unzip -l /tmp/ubo.xpi | grep -q 'META-INF/mozilla.rsa'
echo "uBlock Origin $(jq -r .current_version.version /tmp/ubo.json)"
install -D -m 644 /tmp/ubo.xpi "construcao/config/includes.chroot/usr/lib/firefox-esr/distribution/extensions/$UBO.xpi"
echo "::endgroup::"

echo "::group::Pacotes TUGADC"
mkdir -p construcao/config/packages.chroot
for p in pacotes/*/; do
    p=${p%/}
    tmp=$(mktemp -d)
    cp -r "$p" "$tmp/pacote"
    # o GitHub não guarda todas as permissões; repõem-se aqui
    find "$tmp/pacote" -type d -exec chmod 755 {} +
    find "$tmp/pacote" -type f -exec chmod 644 {} +
    for f in preinst postinst prerm postrm; do
        [ ! -e "$tmp/pacote/DEBIAN/$f" ] || chmod 755 "$tmp/pacote/DEBIAN/$f"
    done
    for ts in "$tmp"/pacote/usr/share/calamares/branding/*/lang/*.ts; do
        [ -f "$ts" ] || continue
        /usr/lib/qt6/bin/lrelease -silent "$ts" && rm "$ts"
    done
    for d in usr/bin usr/sbin usr/lib/tugadc etc/grub.d usr/lib/live/config; do
        [ ! -d "$tmp/pacote/$d" ] || chmod 755 "$tmp/pacote/$d"/*
    done
    tamanho=$(du -sk --exclude=DEBIAN "$tmp/pacote" | cut -f1)
    sed -i "/^Installed-Size:/d; /^Architecture:/a Installed-Size: $tamanho" "$tmp/pacote/DEBIAN/control"
    dpkg-deb --root-owner-group -b "$tmp/pacote" "$tmp"
    cp "$tmp"/*.deb construcao/config/packages.chroot/
    rm -rf "$tmp"
done
ls -la construcao/config/packages.chroot
echo "::endgroup::"

cd construcao
lb config noauto \
    --mode debian \
    --distribution testing \
    --architecture amd64 \
    --archive-areas "$AREAS" \
    --mirror-bootstrap http://deb.debian.org/debian/ \
    --mirror-chroot http://deb.debian.org/debian/ \
    --mirror-binary http://deb.debian.org/debian/ \
    --security true \
    --updates false \
    --backports false \
    --apt-recommends false \
    --firmware-chroot true \
    --firmware-binary false \
    --debian-installer none \
    --binary-image iso-hybrid \
    --bootloaders "grub-pc,grub-efi" \
    --uefi-secure-boot enable \
    --memtest none \
    --win32-loader false \
    --chroot-squashfs-compression-type zstd \
    --chroot-squashfs-compression-level 19 \
    --checksums sha256 \
    --image-name "tugadc-$VERSAO" \
    --iso-application "TUGADC" \
    --iso-publisher "David Caixinha; https://github.com/tugatechlabDC" \
    --iso-volume "TUGADC $VERSAO" \
    --cache-packages false \
    --source false

lb build

ISO=$(find . -maxdepth 1 -name '*.iso' | head -n 1)
if [ -z "$ISO" ]; then echo "::error::A ISO não foi criada."; exit 1; fi
FINAL="tugadc-$VERSAO-amd64.iso"
mv "$ISO" "$RAIZ/saida/$FINAL"
cp chroot.packages.live "$RAIZ/saida/pacotes.txt" 2>/dev/null \
    || chroot chroot dpkg-query -W > "$RAIZ/saida/pacotes.txt" || true
cd "$RAIZ/saida"
sha256sum "$FINAL" > "$FINAL.sha256"
ls -lh
