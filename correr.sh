set -x; modo=$1; mkdir -p m; ISO=$(ls iso/*.iso)
[ -e k/vmlinuz ] || { mkdir -p k; for f in $(xorriso -indev $ISO -find /live -maxdepth 1 -name 'vmlinuz*' -o -name 'initrd*' 2>/dev/null | tr -d "'"); do b=$(basename $f); xorriso -osirrox on -indev $ISO -extract $f k/${b%%[-.]*} 2>/dev/null; done; chmod -R u+rw k; ls -la k; }
A="boot=live components locales=pt_PT.UTF-8 keyboard-layouts=pt timezone=Europe/Lisbon systemd.debug_shell=ttyS0 quiet"; [ $modo = base ] || A="$A systemd.unit=multi-user.target"
rm -f /tmp/serie; sudo qemu-system-x86_64 -enable-kvm -cpu host -smp 4 -m 8192 -kernel k/vmlinuz -initrd k/initrd -append "$A" -cdrom $ISO -vga none -device virtio-vga -display none -nic user,model=virtio-net-pci -serial unix:/tmp/serie,server,nowait -monitor unix:/tmp/mon,server,nowait -audiodev none,id=x -device intel-hda -device hda-duplex,audiodev=x &
sleep 4; sudo chmod 777 /tmp/serie /tmp/mon; timeout 1300 python3 medir.py $modo > m/$modo.txt 2>&1
echo "screendump /tmp/f.ppm" | sudo socat - UNIX-CONNECT:/tmp/mon >/dev/null; sleep 2; sudo convert /tmp/f.ppm m/$modo.png; echo quit | sudo socat - UNIX-CONNECT:/tmp/mon; sleep 3
