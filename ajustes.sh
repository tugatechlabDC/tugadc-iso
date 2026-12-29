sed -i '$a Hidden=true' /etc/xdg/autostart/org.kde.discover.notifier.desktop
L=/usr/share/plasma/look-and-feel/org.tugadc.escuro/contents/layouts/org.kde.plasma.desktop-layout.js
tira(){ python3 - "$1" "$L" <<'P'
import sys,re
s=open(sys.argv[2]).read();i=s.index('por(d, "'+sys.argv[1]) if 'por(d, "'+sys.argv[1] in s else s.index('por(e, "'+sys.argv[1]);j=s.index(');\n',i)+3
open(sys.argv[2],'w').write(s[:i]+s[j:]);print('tirado',sys.argv[1])
P
}
case $1 in
 semlaetum) tira local.laetum;;
 semchat) tira ChatAI;;
 semmike) tira com.mike;;
 semtray) tira org.kde.plasma.systemtray;;
 semrelogio) tira org.kde.plasma.digitalclock;;
 semnenhum) tira local.laetum; tira ChatAI; tira com.mike;;
 stock) rm -f /etc/xdg/plasma-workspace/env/zz-tugadc.sh; chmod -x /usr/share/tugadc/xdg;;
esac
