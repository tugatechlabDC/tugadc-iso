#!/usr/bin/env python3
"""Arranca uma ISO em live numa máquina virtual (8 GB, 4 núcleos) e mede-a parada. Uso: sudo medir.py ISO NOME PASTA"""
import glob, os, re, subprocess as sp, sys, time
iso, nome, pasta = sys.argv[1:4]
src = open(os.path.join(os.path.dirname(__file__), 'testar-instalacao.py')).read()
src = src[:src.index('SEGUINTE')] if 'SEGUINTE' in src else src
i = src.index('def corre('); j = src.index("    def fim(s):"); k = src.index('\ndef ', j + 20) if '\ndef ' in src[j + 20:] else len(src)
k = min([x for x in (src.find('\ndef ', j), src.find('\nSEG', j), src.find('\n# ', j), src.find('\nl = ', j)) if x > 0])
import json, shutil, socket
cenario = nome; UEFI = False; T = '/var/tmp/vm-' + nome; os.makedirs(T, exist_ok=True); os.makedirs(pasta, exist_ok=True); disco = T + '/disco.img'; falhas = []; SENHA = 'x'
exec(src[i:k])
corre('truncate', '-s', '20G', disco)
m_ = T + '/iso'; os.makedirs(m_, exist_ok=True); sp.run(['mount', '-o', 'loop,ro', iso, m_], check=True)
print(corre('find', m_, '-maxdepth', '2')); cfg = ''
for f in sorted(glob.glob(m_ + '/boot/grub/**/*.cfg', recursive=True) + glob.glob(m_ + '/isolinux/*.cfg') + glob.glob(m_ + '/EFI/**/*.cfg', recursive=True)):
    t = open(f, errors='replace').read(); print('##', f); print(t[:1800]); cfg += t + '\n'
L = [l.strip() for l in cfg.splitlines() if re.match(r'\s*linux(efi)?\s', l)]
args = ' '.join(x for x in L[0].split()[2:] if '$' not in x and not x.startswith('/')) if L else 'boot=live components quiet splash'
args = args.replace('---', '').strip()
if nome == 'tugadc': args += ' locales=pt_PT.UTF-8 keyboard-layouts=pt'
ker = sorted(glob.glob(m_ + '/live/vmlinuz*') + glob.glob(m_ + '/boot/vmlinuz*'))[0]; ini = sorted(glob.glob(m_ + '/live/initrd*') + glob.glob(m_ + '/boot/initrd*'))[0]
diz('KERNEL', ker, 'ARGS', args)
orig = sp.Popen
def P(a, **kw):
    if a and a[0] == 'qemu-system-x86_64': a = a + ['-kernel', ker, '-initrd', ini, '-append', args + ' systemd.debug_shell=ttyS0']
    return orig(a, **kw)
sp.Popen = P
m = Maquina(True); ini_t = time.time()
ok = m.consola(240); diz('consola', ok)
m.espera('pgrep -x plasmashell >/dev/null', 240); diz('plasmashell ao fim de', int(time.time() - ini_t), 's'); time.sleep(170); m.foto('parado')
diz('### MEM'); diz(m.cmd('free -m; grep -E "^(MemTotal|MemFree|MemAvailable|Cached|Shmem|Slab|SUnreclaim|AnonPages|Mapped|KernelStack|PageTables|Percpu|AnonHuge|Active.anon.)" /proc/meminfo; cat /sys/kernel/mm/transparent_hugepage/enabled; uname -a; systemd-analyze; systemctl get-default'))
PY = r'''python3 - <<'X'
import os,time,glob
def s():
    r={}
    for d in glob.glob('/proc/[0-9]*'):
        try:
            a=open(d+'/stat').read(); c=a[a.index('(')+1:a.rindex(')')]; f=a[a.rindex(')')+2:].split(); r[d[6:]]=(c,int(f[11])+int(f[12]))
        except Exception: pass
    c=[int(x) for x in open('/proc/stat').readline().split()[1:]]; w=[l for l in open('/proc/stat') if l.startswith(('ctxt','intr'))]
    return r,sum(c[:8]),c[3]+c[4],[int(x.split()[1]) for x in w]
a=s(); time.sleep(60); b=s()
print('CPU ocupado em repouso: %.2f %%  interrupcoes/s %d  trocas/s %d'%(100*(1-(b[2]-a[2])/(b[1]-a[1])),(b[3][0]-a[3][0])/60,(b[3][1]-a[3][1])/60))
l=sorted(((v[1]-a[0].get(k,(0,0))[1],v[0]) for k,v in b[0].items()),reverse=True)
for x in l[:14]:
    if x[0]: print('  %5.2f %% de um nucleo  %s'%(x[0]/60,x[1]))
T=0;P=[]
for d in glob.glob('/proc/[0-9]*'):
    try:
        o={k.split(':')[0]:int(k.split()[1]) for k in open(d+'/smaps_rollup').read().splitlines()[1:]}
        u=os.stat(d).st_uid; c=open(d+'/cmdline').read().replace('\0',' ')[:95]; P.append((o['Pss'],o['Private_Dirty'],u,c)); T+=o['Pss']
    except Exception: pass
P.sort(reverse=True); print('PROCESSOS',len(P),'PSS total MB',T//1024)
for x in P[:75]: print('%7.1f MB  priv %6.1f  uid %5d  %s'%(x[0]/1024,x[1]/1024,x[2],x[3]))
X
true'''
diz('### PROC'); diz(m.cmd(PY, 120))
diz('### SERVICOS'); diz(m.cmd('systemctl list-units --type=service --state=running --no-legend --plain | cut -c1-110; echo; systemctl list-timers --no-legend | cut -c1-170; echo; systemctl list-unit-files --state=enabled --no-legend --plain | cut -c1-90'))
diz(m.cmd('U=$(ps -o user= -C plasmashell | head -1); echo U=$U; systemctl --user -M $U@ list-units --type=service --state=running --no-legend --plain | cut -c1-110; ls /etc/xdg/autostart /home/$U/.config/autostart; systemctl --user -M $U@ list-timers --no-legend | cut -c1-150'))
diz('### CONFIG'); diz(m.cmd('for f in /etc/sysctl.conf /etc/sysctl.d/* /usr/lib/sysctl.d/* /etc/default/zramswap /etc/systemd/*.conf.d/* /etc/systemd/journald.conf /etc/tmpfiles.d/* /etc/environment /etc/environment.d/* /etc/modprobe.d/* /etc/modules-load.d/* /etc/udev/rules.d/* /etc/NetworkManager/conf.d/* /etc/security/limits.d/*; do [ -f $f ] && echo "== $f" && grep -vE "^\\s*(#|;|$)" $f | head -40; done', 60))
diz(m.cmd('U=$(ps -o user= -C plasmashell | head -1); cd /home/$U/.config; ls; for f in kwinrc kdeglobals plasmarc baloofilerc ksmserverrc kded5rc kded6rc krunnerrc kscreenlockerrc kwalletrc plasmashellrc powerdevilrc powermanagementprofilesrc plasma-org.kde.plasma.desktop-appletsrc; do [ -f $f ] && echo "== $f" && head -c 5000 $f; done; ls /etc/skel/.config /etc/skel; tr "\\0" "\\n" < /proc/$(pgrep -x plasmashell | head -1)/environ | grep -E "^(QT|QSG|KDE|PLASMA|KWIN|XDG_C|MESA|QML)"', 60))
diz('### PACOTES'); open(f'{pasta}/{nome}-pacotes.txt', 'w').write(m.cmd("dpkg-query -W -f '${Package} ${Version} ${Installed-Size}\\n'", 90)); diz(m.cmd('dpkg-query -W | wc -l; swapon; zramctl; lsmod | wc -l; cat /proc/cmdline; systemd-analyze blame --no-pager | head -25; ls -la /boot; cat /etc/initramfs-tools/initramfs.conf 2>/dev/null | grep -vE "^#|^$"'))

open(T + '/mem.py', 'w').write("""import glob,os
T=0;N={}
for d in glob.glob('/proc/[0-9]*'):
    try:
        v=int(open(d+'/smaps_rollup').read().split('Pss:')[1].split()[0]); n=os.path.basename(open(d+'/cmdline').read().split(chr(0))[0]); T+=v; N[n]=N.get(n,0)+v
    except Exception: pass
m={l.split(':')[0]:int(l.split()[1]) for l in open('/proc/meminfo')}
g=lambda n:N.get(n,0)/1024
print('usada %d MB | PSS %d | plasmashell %d kwin %d Xwayland %d firefox %d'%((m['MemTotal']-m['MemAvailable'])/1024,T/1024,g('plasmashell'),g('kwin_wayland'),g('Xwayland'),g('firefox-esr')))
""")
def poe(loc, rem):
    import base64
    b = base64.b64encode(open(loc, 'rb').read()).decode(); m.cmd(f'echo "{b}" | base64 -d > {rem}', 10)
poe(T + '/mem.py', '/root/mem.py')
def mede(): return m.cmd('sync; echo 3 > /proc/sys/vm/drop_caches; sleep 2; python3 /root/mem.py', 30)
if nome == 'tugadc':
    diz('### SESSOES')
    def entra(rot, espera=75):
        m.cmd('systemctl stop sddm; systemctl stop user@1000.service; sleep 3; systemctl reset-failed; systemctl start sddm', 60)
        m.espera('pgrep -x plasmashell >/dev/null', 90); time.sleep(espera); diz('SESSAO', rot, '=>', mede())
    diz('como arrancou =>', mede()); entra('igual'); entra('igual outra vez')
    m.cmd('systemctl disable --now bluetooth avahi-daemon.socket avahi-daemon openvpn cups.path cups.socket cups; systemctl mask --now bluetooth', 40); entra('sem bluetooth avahi openvpn cups')
    M = 'mkdir -p /etc/systemd/user; for u in {}; do ln -sf /dev/null /etc/systemd/user/$u; done'
    m.cmd(M.format('obex.service mpris-proxy.service dbus-org.bluez.obex.service')); entra('+ sem obex mpris-proxy')
    m.cmd(M.format('plasma-xembedsniproxy.service "app-xembedsniproxy@autostart.service"')); entra('+ sem xembedsniproxy')
    m.cmd(M.format('plasma-kaccess.service "app-kaccess@autostart.service"')); entra('+ sem kaccess'); diz(m.cmd('pgrep -a Xwayland; ls -la /proc/$(pgrep -x kwin_wayland)/fd | wc -l'))
    m.cmd(M.format('drkonqi-coredump-pickup.service filter-chain.service "app-pam_kwallet_init@autostart.service"') + '; systemctl disable --now xfs_healer_start accounts-daemon udisks2', 30); entra('+ sem drkonqi filter-chain xfs_healer')
    m.cmd('mkdir -p /etc/systemd/user.conf.d; printf "[Manager]\\nDefaultEnvironment=MALLOC_ARENA_MAX=2 MALLOC_TRIM_THRESHOLD_=131072\\n" > /etc/systemd/user.conf.d/a.conf'); entra('+ MALLOC_ARENA_MAX=2'); m.foto('sessao-leve')
    m.cmd('rm /etc/systemd/user.conf.d/a.conf')
    K = 'K=/home/tugadc/.config/kwinrc; '
    diz('efeitos', m.cmd('grep -A40 "Plugins" /usr/share/tugadc/xdg/kwinrc'))
    m.cmd(K + 'cp $K /root/kwinrc 2>/dev/null; for e in blur contrast slidingpopups fadingpopups wobblywindows translucency overview windowview desktopgrid screenedge slide squash scale login logout maximize morphingpopups frozenapp fullscreen sessionquit dialogparent diminactive; do sudo -u tugadc kwriteconfig6 --file kwinrc --group Plugins --key ${e}Enabled false; done'); entra('+ kwin sem efeitos')
    m.cmd('rm -f /home/tugadc/.config/kwinrc; cp /root/kwinrc /home/tugadc/.config/kwinrc; chown tugadc: /home/tugadc/.config/kwinrc')
    diz('### PLASMASHELL')
    A = '/home/tugadc/.config/plasma-org.kde.plasma.desktop-appletsrc'; V = 'systemctl --user -M tugadc@ '
    m.cmd(f'cp {A} /root/applets; cp /home/tugadc/.config/plasmarc /root/plasmarc 2>/dev/null')
    def casca(rot, c):
        m.cmd(V + f'stop plasma-plasmashell; sleep 1; cp /root/applets {A}; ' + c + f'; chown tugadc: {A}; rm -rf /home/tugadc/.cache/plasma* ; ' + V + 'start plasma-plasmashell', 40); time.sleep(28); diz('CASCA', rot, '=>', mede())
    casca('igual', 'true'); casca('igual', 'true')
    for p in ('com.mike.desktop', 'local.laetum.controlcenter', 'ChatAI-Plasmoid', 'org.kde.plasma.systemtray', 'org.kde.plasma.digitalclock', 'org.kde.plasma.icontasks', 'org.kde.plasma.kickoff'):
        casca('sem ' + p, f'sed -i "s/^plugin={p}$/plugin=org.kde.plasma.marginsseparator/" {A}')
    casca('tema default', 'sudo -u tugadc kwriteconfig6 --file plasmarc --group Theme --key name default'); m.cmd('sudo -u tugadc kwriteconfig6 --file plasmarc --group Theme --key name --delete')
    casca('icones breeze-dark', 'sudo -u tugadc kwriteconfig6 --file kdeglobals --group Icons --key Theme breeze-dark'); m.cmd('sudo -u tugadc kwriteconfig6 --file kdeglobals --group Icons --key Theme --delete')
    casca('wallpaper cor lisa', f'sed -i "s/^wallpaperplugin=.*/wallpaperplugin=org.kde.color/" {A}')
    for e in ('QSG_RENDER_LOOP=basic', 'QT_QUICK_BACKEND=software', 'MALLOC_ARENA_MAX=1', 'QML_FORCE_DISK_CACHE=1', 'QT_SCALE_FACTOR_ROUNDING_POLICY=Round'):
        casca(e, V + 'set-environment ' + e); m.cmd(V + 'unset-environment ' + e.split('=')[0])
    diz('### FIREFOX')
    F = 'sudo -u tugadc env HOME=/home/tugadc XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus WAYLAND_DISPLAY=wayland-0 '
    S = 'https://www.publico.pt https://www.wikipedia.org https://www.rtp.pt https://github.com https://www.sapo.pt https://www.debian.org'
    for rot, pref in (('processCount 8', ''), ('processCount 2', 'pref("dom.ipc.processCount", 2);'), ('processCount 8 repetido', ''), ('processCount 2 repetido', 'pref("dom.ipc.processCount", 2);')):
        m.cmd(f"echo '{pref}' > /etc/firefox-esr/zz.js; rm -rf /home/tugadc/.mozilla /home/tugadc/.config/mozilla /home/tugadc/.cache/mozilla; ({F} firefox-esr {S} &) >/dev/null 2>&1", 8); time.sleep(75); diz('FIREFOX', rot, '=>', mede(), m.cmd('pgrep -fc firefox-esr')); m.cmd('pkill -f firefox-esr; sleep 4')
else:
    diz('MEDIDA', mede())
m.fim()
