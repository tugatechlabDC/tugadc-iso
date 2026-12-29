[ $1 = longa ] || sed -i '$a Hidden=true' /etc/xdg/autostart/org.kde.discover.notifier.desktop
L=/usr/share/plasma/look-and-feel/org.tugadc.escuro/contents/layouts/org.kde.plasma.desktop-layout.js
tira(){ python3 - "$1" "$L" <<'P'
import sys,re
s=open(sys.argv[2]).read();i=s.index('por(d, "'+sys.argv[1]) if 'por(d, "'+sys.argv[1] in s else s.index('por(e, "'+sys.argv[1]);j=s.index(');\n',i)+3
open(sys.argv[2],'w').write(s[:i]+s[j:]);print('tirado',sys.argv[1])
P
}
E=/etc/xdg/plasma-workspace/env/zz-tugadc.sh
[ $1 = longa ] || echo 'export PLASMA_PRELOAD_POLICY=none' >> $E
case $1 in
 arena) echo 'export MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=131072' >> $E;;
 xway) for f in xembedsniproxy kaccess; do ls /etc/xdg/autostart/$f.desktop && sed -i '$a Hidden=true' /etc/xdg/autostart/$f.desktop; ln -sf /dev/null /etc/systemd/user/plasma-$f.service; done;;
 papel) find /usr/share/wallpapers/TUGADC -name '*.jpg' -delete;;
 dream) sed -i 's/^name=.*/name=default/' /usr/share/tugadc/xdg/plasmarc; D=/usr/share/plasma/look-and-feel/org.tugadc.escuro/contents/defaults; sed -i 's/name=Dream-Color-Plasma/name=default/;s/^Theme=kora.*/Theme=breeze-dark/' $D; sed -i 's/kora-chameleon-tugadc-escuro/breeze-dark/' /usr/share/tugadc/xdg/kdeglobals;;
esac
cat $E
