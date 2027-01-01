#!/bin/bash
# Arranca a ISO numa máquina virtual, em BIOS e em UEFI, e tira fotografias ao ecrã.
# Uso: scripts/testar.sh ISO PASTA [segundos...]
set -euo pipefail
ISO=$1
PASTA=$2
shift 2
TEMPOS=("$@")
if [ ${#TEMPOS[@]} -eq 0 ]; then TEMPOS=(8 25 40 70 120 180); fi
mkdir -p "$PASTA"

ACEL=(-accel tcg)
if [ -w /dev/kvm ]; then ACEL=(-accel kvm -cpu host); fi
OVMF=$(find /usr/share/OVMF /usr/share/ovmf -name 'OVMF_CODE*4M.fd' -o -name 'OVMF_CODE.fd' 2>/dev/null | head -n 1 || true)

teclas() { # socket tecla...
    python3 - "$@" <<'P'
import socket, sys, time
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
time.sleep(0.3)
for t in sys.argv[2:]:
    s.sendall(f"sendkey {t}\n".encode())
    time.sleep(0.25)
time.sleep(0.5)
P
}

foto() { # socket ficheiro
    python3 - "$1" "$2" <<'P'
import socket, sys, time
s = socket.socket(socket.AF_UNIX)
s.connect(sys.argv[1])
time.sleep(0.3)
s.sendall(f"screendump {sys.argv[2]}\n".encode())
time.sleep(1.5)
P
}

for modo in bios uefi; do
    extra=()
    if [ "$modo" = uefi ]; then
        if [ -z "$OVMF" ]; then echo "Sem firmware UEFI; teste ignorado."; continue; fi
        extra=(-drive "if=pflash,format=raw,readonly=on,file=$OVMF")
    fi
    tmp=$(mktemp -d)
    qemu-system-x86_64 -machine q35 "${ACEL[@]}" -smp 2 -m "${MEMORIA:-4096}" "${extra[@]}" \
        -vga none -device VGA,vgamem_mb=64,xres=1920,yres=1080 -cdrom "$ISO" -boot d \
        -nic user -display none -serial "file:$PASTA/$modo-serie.txt" \
        -monitor "unix:$tmp/mon,server,nowait" &
    P=$!
    inicio=$SECONDS
    for t in "${TEMPOS[@]}"; do
        espera=$((t - (SECONDS - inicio)))
        if [ "$espera" -gt 0 ]; then sleep "$espera"; fi
        if ! kill -0 "$P" 2>/dev/null; then echo "A máquina virtual ($modo) parou."; break; fi
        f="$tmp/foto.ppm"
        foto "$tmp/mon" "$f" || true
        if [ -s "$f" ]; then convert "$f" "$PASTA/$modo-$(printf %03d "$t")s.png"; fi
    done
    # com o ambiente aberto: menu, e depois a memoria usada num terminal
    if kill -0 "$P" 2>/dev/null; then
        teclas "$tmp/mon" alt-f4; sleep 2  # fecha a janela de boas-vindas
        teclas "$tmp/mon" meta_l; sleep 6
        foto "$tmp/mon" "$tmp/a.ppm" || true
        teclas "$tmp/mon" esc; sleep 2
        teclas "$tmp/mon" ctrl-alt-t; sleep 15
        # "slash" e o traco no teclado portugues
        teclas "$tmp/mon" f r e e ret
        teclas "$tmp/mon" p l a s m a slash a p p l y slash c o l o r s c h e m e spc slash slash a c c e n t slash c o l o r spc b l u e ret
        sleep 12
        teclas "$tmp/mon" l s spc dot i c o n s ret; sleep 3
        foto "$tmp/mon" "$tmp/b.ppm" || true
        teclas "$tmp/mon" p l a s m a slash a p p l y slash l o o k a n d f e e l spc slash a spc o r g dot t u g a d c dot c l a r o ret; sleep 15
        foto "$tmp/mon" "$tmp/d.ppm" || true
        if [ -s "$tmp/d.ppm" ]; then convert "$tmp/d.ppm" "$PASTA/$modo-claro.png"; fi
        teclas "$tmp/mon" s y s t e m c t l spc s t a t u s ret; sleep 5
        foto "$tmp/mon" "$tmp/c.ppm" || true
        if [ -s "$tmp/c.ppm" ]; then convert "$tmp/c.ppm" "$PASTA/$modo-servicos.png"; fi
        if [ -s "$tmp/a.ppm" ]; then convert "$tmp/a.ppm" "$PASTA/$modo-menu.png"; fi
        if [ -s "$tmp/b.ppm" ]; then convert "$tmp/b.ppm" "$PASTA/$modo-terminal.png"; fi
    fi
    kill "$P" 2>/dev/null || true
    wait "$P" 2>/dev/null || true
    rm -rf "$tmp"
done
ls -la "$PASTA"
