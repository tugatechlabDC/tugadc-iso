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
args = ' '.join(x for x in L[0].split()[2:] if '$' not in x) if L else 'boot=live components quiet splash'
args = args.replace('---', '').strip()
if nome == 'tugadc': args += ' locales=pt_PT.UTF-8 keyboard-layouts=pt'
ker = sorted(glob.glob(m_ + '/live/vmlinuz*'))[0]; ini = sorted(glob.glob(m_ + '/live/initrd*'))[0]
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
if nome == 'tugadc':
    diz('### EXPERIENCIAS')
    S = "$(ps -o user= -C plasmashell | head -1)"
    med = r"""sleep 25; free -m | awk '/Mem/{print "usada",$3}'; for p in plasmashell kwin_wayland; do awk -v p=$p '/^Pss:/{print p,$2/1024}' /proc/$(pgrep -x $p | head -1)/smaps_rollup; done"""
    diz('antes', m.cmd(med, 60))
    for s in ('avahi-daemon.socket avahi-daemon', 'bluetooth', 'packagekit', 'udisks2', 'colord', 'ModemManager', 'accounts-daemon', 'upower', 'rtkit-daemon', 'tugadc-entrada', 'switcheroo-control', 'power-profiles-daemon', 'openvpn', 'wpa_supplicant'):
        diz('parar', s, m.cmd(f'systemctl is-active {s} | tr "\\n" " "; systemctl stop {s} 2>/dev/null; sync; echo 3 > /proc/sys/vm/drop_caches; sleep 4; free -m | awk \'/Mem/{{print "usada",$3,"livre+cache",$7}}\'', 40))
    R = "U=" + S + "; A=/home/$U/.config/plasma-org.kde.plasma.desktop-appletsrc; "
    V = 'systemctl --user -M $U@ restart plasma-plasmashell; '
    diz('applets', m.cmd(R + 'grep "^plugin=" $A'))
    diz('plasmashell reiniciado igual', m.cmd(R + V + med, 90)); m.foto('igual')
    for nomes in (['ChatAI'], ['ChatAI', 'aetum'], ['ChatAI', 'aetum', 'ike'], ['ChatAI', 'aetum', 'ike', 'systemtray']):
        r = '|'.join(nomes)
        diz('sem', r, m.cmd(R + f'systemctl --user -M $U@ stop plasma-plasmashell; sleep 2; grep -iE "^plugin=.*({r})" $A; sed -i -E "s/^plugin=.*({r}).*/plugin=org.kde.plasma.marginsseparator/I" $A; ' + V + med, 90)); m.foto('sem-' + str(len(nomes)))
m.fim()
