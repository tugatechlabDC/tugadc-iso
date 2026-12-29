[ $1 = thpaviso ] || sed -i '$a Hidden=true' /etc/xdg/autostart/org.kde.discover.notifier.desktop
L=/usr/share/plasma/look-and-feel/org.tugadc.escuro/contents/layouts/org.kde.plasma.desktop-layout.js
tira(){ python3 - "$1" "$L" <<'P'
import sys,re
s=open(sys.argv[2]).read();i=s.index('por(d, "'+sys.argv[1]) if 'por(d, "'+sys.argv[1] in s else s.index('por(e, "'+sys.argv[1]);j=s.index(');\n',i)+3
open(sys.argv[2],'w').write(s[:i]+s[j:]);print('tirado',sys.argv[1])
P
}
E=/etc/xdg/plasma-workspace/env/zz-tugadc.sh
T=/sys/kernel/mm/transparent_hugepage
cat $T/enabled $T/khugepaged/max_ptes_none
case $1 in thp|thpaviso|final|hd|finalnada) echo madvise > $T/enabled;; ptes) echo 0 > $T/khugepaged/max_ptes_none;; esac
case $1 in final|hd|finalnada) echo 'export MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=131072' >> $E;; esac
case $1 in finalnada) echo 'export PLASMA_PRELOAD_POLICY=none' >> $E;; esac
case $1 in hd) mkdir -p /mnt/x; mount /dev/vda /mnt/x; D=/usr/share/wallpapers/TUGADC/contents; rm -f $D/images/3840x2160.jpg $D/images_dark/3840x2160.jpg; cp /mnt/x/images/* $D/images/; cp /mnt/x/images_dark/* $D/images_dark/; ls $D/*;; esac
cat $T/enabled
