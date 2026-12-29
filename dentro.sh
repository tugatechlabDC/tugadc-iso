free -m; grep -E '^(MemTotal|MemAvailable|AnonPages|Shmem|Slab|SUnreclaim|KernelStack|PageTables|Mapped):' /proc/meminfo
echo "-- ficheiros em memoria (modo live)"; df -m -t tmpfs -t overlay | awk '$3>0'
[ "$1" = tudo ] || exit 0
echo "-- maiores pastas escritas"; for d in /run/live/overlay/rw /usr/lib/live/mount/overlay/rw; do [ -d $d ] && du -xm $d 2>/dev/null | sort -rn | awk '$1>=5' | head -40; done
echo "-- processos (PSS MB)"
for p in /proc/[0-9]*; do r=$(awk '/^Pss:/{a=$2}/^Pss_Anon/{b=$2}/^Pss_Shmem/{c=$2}END{print int(a/1024)+0, int(b/1024)+0, int(c/1024)+0}' $p/smaps_rollup 2>/dev/null) || continue; set -- $r; [ "${1:-0}" -ge 3 ] && echo "$1 anon=$2 shm=$3 $(tr '\0' ' ' < $p/cmdline | cut -c1-110)"; done | sort -rn
echo "-- total PSS"; cat /proc/[0-9]*/smaps_rollup 2>/dev/null | awk '/^Pss:/{a+=$2}/^Pss_Anon/{b+=$2}END{print int(a/1024),int(b/1024)}'
echo "-- servicos"; systemctl list-units --type=service --state=running --no-legend --plain | awk '{print $1}' | tr '\n' ' '
echo; dmesg | grep -iE 'drm|virtio' | head -4
