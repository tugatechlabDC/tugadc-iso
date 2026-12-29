# experiencias, por ordem: a = sem notificador do Discover (so nesta sessao)
case $1 in a*)
 for f in /etc/xdg/autostart/org.kde.discover.notifier.desktop; do [ -e $f ] && printf 'Hidden=true\n' >> $f && echo "notificador fora"; done
 systemctl --global mask app-org.kde.discover.notifier@autostart.service;; esac
