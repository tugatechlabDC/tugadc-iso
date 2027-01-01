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

echo "::group::App de kernels, Welcome Live e extensões do Firefox"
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

# TUGADC Welcome Live: vai sempre buscar a última release do repositório.
# Para a atualizar na ISO basta publicar uma release nova com o .deb.
WL=tugatechlabDC/tugadc-welcome-live
curl -fsSL --retry 5 --retry-delay 10 ${GH_TOKEN:+-H "Authorization: Bearer $GH_TOKEN"} \
    "https://api.github.com/repos/$WL/releases/latest" -o /tmp/wl.json
jq -r '[.assets[] | select(.name | test("^tugadc-welcome-live_.*\\.deb$"))][0] | .browser_download_url, (.digest // "")' /tmp/wl.json > /tmp/wl.txt
{ read -r WL_URL; read -r WL_SOMA || true; } < /tmp/wl.txt
if [ "$WL_URL" = null ]; then echo "::error::A última release de $WL não tem o ficheiro .deb."; exit 1; fi
curl -fsSL --retry 5 "$WL_URL" -o /tmp/wl.deb
[ -z "$WL_SOMA" ] || echo "${WL_SOMA#sha256:}  /tmp/wl.deb" | sha256sum -c
[ "$(dpkg-deb -f /tmp/wl.deb Package)" = tugadc-welcome-live ]
WL_VERSAO=$(dpkg-deb -f /tmp/wl.deb Version)
cp /tmp/wl.deb "construcao/config/packages.chroot/tugadc-welcome-live_${WL_VERSAO}_all.deb"
echo "TUGADC Welcome Live $WL_VERSAO"

# Extensões do Firefox: as oficiais, assinadas pela Mozilla. Em cada perfil novo o Firefox
# instala-as a partir daqui, sem internet; depois atualizam-se sozinhas.
extensao() { # nome na loja, identificador
    curl -fsSL --retry 5 "https://addons.mozilla.org/api/v5/addons/addon/$1/" -o /tmp/ext.json
    [ "$(jq -r .guid /tmp/ext.json)" = "$2" ]
    curl -fsSL --retry 5 "$(jq -r .current_version.file.url /tmp/ext.json)" -o /tmp/ext.xpi
    echo "$(jq -r .current_version.file.hash /tmp/ext.json | sed 's/^sha256://')  /tmp/ext.xpi" | sha256sum -c
    unzip -l /tmp/ext.xpi | grep -q 'META-INF/mozilla.rsa'
    echo "$1 $(jq -r .current_version.version /tmp/ext.json)"
    install -D -m 644 /tmp/ext.xpi "construcao/config/includes.chroot/usr/lib/firefox-esr/distribution/extensions/$2.xpi"
}
# o uBlock do Debian saiu do testing em dezembro de 2026, com uma falha de segurança por corrigir
extensao ublock-origin uBlock0@raymondhill.net
extensao auto-tab-discard '{c2c003ee-bd69-42a2-b0e9-6f34222cb046}'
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
    # a versão da TUGADC vem sempre do ficheiro VERSAO
    { grep -rlIF '@VERSAO@' "$tmp/pacote" || true; } | xargs -r sed -i "s/@VERSAO@/$VERSAO/g"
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
