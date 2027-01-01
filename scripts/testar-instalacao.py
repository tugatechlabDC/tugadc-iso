#!/usr/bin/env python3
"""Instala a TUGADC numa máquina virtual, como faria uma pessoa, e verifica o resultado.
Uso: sudo testar-instalacao.py ISO CENARIO PASTA
Cenários: bios (apagar o disco, Btrfs), uefi (ao lado do Windows, arranque seguro), cifrado (ext4 encriptado)"""
import glob, json, os, re, shutil, socket, subprocess as sp, sys, time

iso, cenario, pasta = sys.argv[1:4]
os.makedirs(pasta, exist_ok=True)
T = '/var/tmp/vm-' + cenario; os.makedirs(T, exist_ok=True)
disco = T + '/disco.img'
UEFI = cenario == 'uefi'
SENHA = 'lisboa-porto-26'   # conta que só existe nesta máquina virtual de teste
FRASE = re.sub('[^A-Za-z0-9]', '', SENHA)  # o GRUB pede-a com o teclado americano
falhas = []

def corre(*a, **k): return sp.run(a, check=True, text=True, stdout=sp.PIPE, stderr=sp.STDOUT, **k).stdout
def diz(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def verifica(nome, ok, extra=''):
    diz(('OK    ' if ok else 'FALHA ') + nome, extra)
    if not ok: falhas.append(nome)

class Maquina:
    def __init__(s, cd, descartar=False, mais=()):
        for f in ('qmp', 'serie'):
            if os.path.exists(f'{T}/{f}'): os.remove(f'{T}/{f}')
        a = ['qemu-system-x86_64', '-machine', 'q35' + (',smm=on' if UEFI else ''), '-accel', 'kvm', '-cpu', 'host', '-smp', '4', '-m', '8192',
             '-vga', 'none', '-device', 'VGA,vgamem_mb=64,xres=1920,yres=1080', '-display', 'none', '-nic', 'user,model=virtio-net-pci',
             '-device', 'qemu-xhci', '-device', 'usb-tablet', '-drive', f'file={disco},format=raw,if=virtio,cache=unsafe' + (',snapshot=on' if descartar else ''),
             '-qmp', f'unix:{T}/qmp,server,nowait', '-serial', f'unix:{T}/serie,server,nowait']
        if UEFI:
            a += ['-global', 'driver=cfi.pflash01,property=secure,value=on',
                  '-drive', 'if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.ms.fd', '-drive', f'if=pflash,format=raw,file={T}/vars.fd']
        a += ['-cdrom', iso, '-boot', 'd'] if cd else ['-boot', 'c']
        if mais and not cd:  # com mais discos, arrancar sempre pelo do sistema
            i = next(i for i, x in enumerate(a) if x.startswith(f'file={disco}'))
            a[i] = a[i].replace('if=virtio', 'if=none,id=d0'); a[i + 1:i + 1] = ['-device', 'virtio-blk-pci,drive=d0,bootindex=0']
            a = a[:a.index('-boot')]
        a += list(mais)
        s.p = sp.Popen(a, stderr=sp.STDOUT, stdout=open(f'{pasta}/{cenario}-qemu.txt', 'a'))
        for _ in range(50):
            time.sleep(0.3)
            if os.path.exists(T + '/serie') and os.path.exists(T + '/qmp'): break
        s.q = socket.socket(socket.AF_UNIX); s.q.connect(T + '/qmp'); s.f = s.q.makefile('rw')
        s.f.readline(); s.qmp('qmp_capabilities')
        s.s = socket.socket(socket.AF_UNIX); s.s.connect(T + '/serie'); s.s.settimeout(1); s.log = ''
    def qmp(s, c, **a):
        s.f.write(json.dumps({'execute': c, 'arguments': a}) + '\n'); s.f.flush()
        while True:
            r = json.loads(s.f.readline())
            if 'return' in r or 'error' in r: return r
    def foto(s, nome):
        s.qmp('screendump', filename=T + '/f.ppm'); time.sleep(0.6)
        corre('convert', T + '/f.ppm', f'{pasta}/{cenario}-{nome}.png')
    def clica(s, x, y, espera=3):
        s.qmp('input-send-event', events=[{'type': 'abs', 'data': {'axis': 'x', 'value': int(x * 32767 / 1920)}}, {'type': 'abs', 'data': {'axis': 'y', 'value': int(y * 32767 / 1080)}}])
        time.sleep(0.5)
        for d in (True, False):
            s.qmp('input-send-event', events=[{'type': 'btn', 'data': {'down': d, 'button': 'left'}}]); time.sleep(0.12)
        time.sleep(espera)
    def tecla(s, *ks):
        for k in ks:
            s.qmp('send-key', keys=[{'type': 'qcode', 'data': c} for c in k.split('-')]); time.sleep(0.12)
    def escreve(s, t):  # teclado português
        m = {' ': 'spc', '-': 'slash', '.': 'dot', '/': 'shift-7'}
        s.tecla(*[m.get(c, 'shift-' + c.lower() if c.isupper() else c) for c in t])
    def le(s, t):
        f = time.time() + t; b = ''
        while time.time() < f:
            try: b += s.s.recv(65536).decode('utf8', 'replace')
            except socket.timeout: pass
        s.log += b; return b
    def cmd(s, c, t=60):  # na consola de testes (porta série)
        m = 'FIM%d' % int(time.time() * 1000)
        s.s.sendall((c + f'; echo {m[:3]}""{m[3:]}\n').encode()); b = ''; f = time.time() + t
        while m not in b and time.time() < f:
            try: b += s.s.recv(65536).decode('utf8', 'replace')
            except socket.timeout: pass
        s.log += b
        return re.sub(r'\x1b\[[0-9;?]*[a-zA-Z]|\x1b\][^\x07]*\x07', '', b.replace('\r', '')).replace(m, '').strip()
    def consola(s, t=150):
        f = time.time() + t
        while time.time() < f:
            if 'uid=0' in s.cmd('id', 5): s.cmd('stty -echo cols 200; export PS1= TERM=dumb PAGER=cat', 5); s.le(1); return True
        return False
    def espera(s, c, t):
        f = time.time() + t
        while time.time() < f:
            if 'SIM' in s.cmd(f'if {c}; then echo S""IM; fi', 15): return True
            time.sleep(3)
        return False
    def fim(s):
        try: s.qmp('quit')
        except Exception: pass
        try: s.p.wait(20)
        except Exception: s.p.kill()

def prepara():
    corre('truncate', '-s', '60G', disco)
    if not UEFI: return
    shutil.copy('/usr/share/OVMF/OVMF_VARS_4M.ms.fd', T + '/vars.fd')
    # um disco com o aspeto de um Windows instalado
    corre('sfdisk', '-q', disco, input='label: gpt\nsize=300M,type=U,name=EFI\nsize=16M,type=E3C9E316-0B5C-4DB8-817D-F92DF00215AE\ntype=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7,name=Windows\n')
    l = corre('losetup', '-Pf', '--show', disco).strip(); time.sleep(1)
    corre('mkfs.vfat', '-F32', '-n', 'SYSTEM', l + 'p1'); corre('mkfs.ntfs', '-Q', '-L', 'Windows', l + 'p3')
    os.makedirs(T + '/m', exist_ok=True)
    corre('mount', l + 'p1', T + '/m'); os.makedirs(T + '/m/EFI/Microsoft/Boot')
    shutil.copy('/bin/ls', T + '/m/EFI/Microsoft/Boot/bootmgfw.efi'); open(T + '/m/EFI/Microsoft/Boot/BCD', 'wb').write('BCD'.encode('utf-16'))
    corre('umount', T + '/m'); corre('mount', '-t', 'ntfs-3g', l + 'p3', T + '/m'); os.makedirs(T + '/m/Users/David')
    open(T + '/m/Users/David/foto.bin', 'wb').write(os.urandom(50_000_000))
    prepara.soma = corre('md5sum', T + '/m/Users/David/foto.bin').split()[0]
    corre('umount', T + '/m'); corre('losetup', '-d', l)

def abre_disco():
    l = corre('losetup', '-Pf', '--show', disco).strip(); time.sleep(1.5); os.makedirs(T + '/m', exist_ok=True)
    if cenario == 'cifrado':
        p = [x for x in sorted(glob.glob(l + 'p*')) if sp.run(['cryptsetup', 'isLuks', x]).returncode == 0][0]
        corre('cryptsetup', 'open', p, 'teste', input=FRASE); dev, op = '/dev/mapper/teste', 'defaults'
    else:
        dev = [x.split()[0].split(':')[0] for x in corre('blkid', *sorted(glob.glob(l + 'p*'))).splitlines() if 'TYPE="btrfs"' in x][0]; op = 'subvol=/@'
    return l, dev, op

def fecha_disco(l):
    if cenario == 'cifrado': corre('cryptsetup', 'close', 'teste')
    corre('losetup', '-d', l)

def abre_consola_de_testes():
    """acrescenta uma consola na porta série ao arranque do sistema instalado, para o verificar"""
    l, dev, op = abre_disco()
    corre('mount', '-o', op, dev, T + '/m')
    g = T + '/m/boot/grub/grub.cfg'; s = open(g).read()
    shutil.copy(g, f'{pasta}/{cenario}-grub.cfg'); shutil.copy(T + '/m/etc/fstab', f'{pasta}/{cenario}-fstab.txt')
    for f in glob.glob(T + '/m/boot/grub/tugadc-pontos.cfg'): shutil.copy(f, pasta + f'/{cenario}-pontos.cfg')
    if cenario == 'cifrado': diz(open(T + '/m/etc/crypttab').read(), corre('ls', '-la', T + '/m/'))
    verifica('kernel no menu', 'linux\t' in s); verifica('tema no menu', 'themes/tugadc' in s)
    if UEFI: verifica('Windows no menu', 'Windows' in s)
    s = re.sub(r'(?m)^(\s*linux\s.*)$', r'\1 systemd.debug_shell=ttyS0', s); open(g, 'w').write(s)
    corre('umount', T + '/m')
    if UEFI:
        corre('mount', '-t', 'ntfs-3g', '-o', 'ro', l + 'p3', T + '/m')
        verifica('ficheiros do Windows intactos', corre('md5sum', T + '/m/Users/David/foto.bin').split()[0] == prepara.soma); corre('umount', T + '/m')
        corre('mount', '-o', 'ro', l + 'p1', T + '/m'); diz(corre('find', T + '/m/EFI', '-type', 'f')); corre('umount', T + '/m')
    if cenario == 'cifrado': corre('cryptsetup', 'close', 'teste')
    corre('losetup', '-d', l)

SEG = (1325, 868)
def instala():
    m = Maquina(True)
    time.sleep(9); m.foto('01-menu-da-pen'); m.tecla('down'); time.sleep(0.7); m.foto('02-instalar'); m.tecla('ret')
    time.sleep(100); m.foto('03-boas-vindas')
    m.clica(*SEG, 5); m.foto('04-local'); m.clica(*SEG, 5); m.foto('05-teclado'); m.clica(*SEG, 9)
    if UEFI:
        m.clica(606, 246, 5); m.clica(1119, 709, 5)
    else:
        m.clica(606, 246, 5)
        if cenario == 'cifrado':
            m.clica(914, 304, 2); m.tecla('down', 'ret'); time.sleep(4); m.foto('06a-ext4')
            m.clica(606, 635, 3); m.foto('06b-cifrar')
            m.tecla('tab'); m.escreve(FRASE); m.tecla('tab'); m.escreve(FRASE); time.sleep(2)
    m.foto('06-disco'); m.clica(*SEG, 6)
    m.clica(690, 263, 1); m.escreve('David Teste'); time.sleep(1); m.foto('07a-utilizador')
    m.clica(690, 439, 1); m.escreve(SENHA); m.clica(910, 439, 1); m.escreve(SENHA); time.sleep(3); m.foto('07-utilizador')
    m.clica(*SEG, 6); m.foto('08-resumo'); m.clica(*SEG, 4); m.foto('09-confirmar'); m.tecla('alt-i'); time.sleep(25); m.foto('10-a-instalar')
    ini = time.time(); antes = None; iguais = 0
    # os banners mudam a cada 14 s; quando o ecrã pára, acabou (ou deu erro)
    while time.time() - ini < 1500:
        time.sleep(35); m.foto('11-fim'); b = corre('convert', f'{pasta}/{cenario}-11-fim.png', '-crop', '1100x640+400+180', '-resize', '64x64!', 'rgb:-') if False else sp.run(['convert', f'{pasta}/{cenario}-11-fim.png', '-crop', '1100x640+400+180', '-resize', '64x64!', '-depth', '8', 'rgb:-'], stdout=sp.PIPE).stdout
        n = int((time.time() - ini) / 35)
        if n in (2, 4): m.foto(f'10-a-instalar-{n}')
        iguais = iguais + 1 if b == antes else 0; antes = b
        if iguais >= 2: break
    diz('instalação: %d s' % (time.time() - ini + 25))
    m.foto('11-fim')
    # guarda o registo do instalador num disco? fica no ecrã; desliga como uma pessoa faria
    m.clica(*SEG, 1); m.fim()

def diagnostico(m, nome):
    diz('### DIAGNÓSTICO', m.cmd('uptime; systemctl get-default; ls -l /etc/systemd/system/display-manager.service; systemctl status sddm plymouth-quit plymouth-quit-wait plymouth-start --no-pager -l | head -70; systemctl list-jobs --no-pager; journalctl -b -u sddm --no-pager | tail -30; loginctl seat-status seat0 --no-pager | head -40; loginctl show-seat seat0; ls -l /dev/dri; lsmod | grep -iE "drm|bochs|vga"; pgrep -a "sddm|Xorg|plymouth"; journalctl -b --no-pager | grep -iE "drm|seat|sddm|fb0|bochs|crypt" | tail -60; cat /proc/cmdline'))
    diz('### MENU', m.cmd('locale -a | head; ls -l /usr/share/locale/pt*/LC_MESSAGES/grub.mo; env LC_ALL= LANG=pt_PT.UTF-8 LANGUAGE= gettext grub "Advanced options for %s"; grep -v "^#" /etc/default/grub; ls /etc/default/grub.d; cat /etc/dpkg/dpkg.cfg.d/* | grep -i locale'))

def arranca(nome):
    m = Maquina(False)
    if cenario == 'cifrado': time.sleep(10); m.foto(nome + '-0-palavra-passe'); m.escreve(FRASE); m.tecla('ret'); time.sleep(25)
    else: time.sleep(9)
    m.foto(nome + '-1-menu'); m.tecla('ret')
    ok = m.consola(); verifica(nome + ': arranca', ok)
    if not ok: m.foto(nome + '-erro'); return m
    entrada = m.espera('pgrep -f sddm-greeter >/dev/null', 90); verifica(nome + ': ecrã de entrada', entrada)
    if not entrada:
        m.foto(nome + '-sem-entrada'); diagnostico(m, nome)
        diz('### REINICIAR SDDM', m.cmd('systemctl restart sddm; sleep 15; pgrep -a "sddm|Xorg"; journalctl -b -u sddm --no-pager | tail -20', 60)); m.foto(nome + '-sddm-de-novo')
        diz('### UDEV', m.cmd('udevadm trigger -s drm -s graphics; sleep 10; pgrep -a "sddm|Xorg"; loginctl show-seat seat0', 60)); m.foto(nome + '-udev')
    r = m.cmd('cat /sys/class/leds/*numlock*/brightness'); verifica(nome + ': NumLock no ecrã de entrada', '1' in r and '0' not in r, r.replace('\n', ' '))
    time.sleep(6); m.foto(nome + '-2-entrada')
    m.escreve(SENHA); m.tecla('ret')
    verifica(nome + ': ambiente aberto', m.espera('pgrep plasmashell >/dev/null', 60)); time.sleep(25); m.foto(nome + '-3-ambiente'); verifica(nome + ': painéis visíveis', tem_paineis(nome + '-3-ambiente'))
    return m

def primeiros(n, com):
    """repete n vezes o primeiro arranque depois de instalar, sem gravar nada no disco"""
    maus = acudiu = marca = 0
    for i in range(n):
        m = Maquina(False, True)
        if cenario == 'cifrado': time.sleep(10); m.escreve(FRASE); m.tecla('ret'); time.sleep(14 + i % 4)
        else: time.sleep(9 + i % 3)
        m.tecla('ret'); time.sleep(16 if UEFI else 5)
        ok = m.consola(120)
        r = m.cmd('for i in $(seq 60); do pgrep -f sddm-greeter && break; sleep 1; done; echo; systemctl show -p ExecMainStatus plymouth-quit; journalctl -b --no-pager -u tugadc-entrada -u sddm -o cat | grep -E "nao (abriu|terminou)"; pgrep -af "sddm-greeter|Xorg"', 90) if ok else ''
        ok = 'sddm-greeter-qt6 --' in r; maus += not ok; acudiu += 'nao abriu' in r; marca += 'ExecMainStatus=2' in r
        diz(f'primeiro arranque {"com" if com else "sem"} correção, {i + 1}:', 'ok' if ok else 'SEM ECRÃ DE ENTRADA', '(marca do Plymouth)' if 'ExecMainStatus=2' in r else '', '(a vigia teve de reabrir)' if 'nao abriu' in r else '')
        if not ok: m.foto(f'60-{"com" if com else "sem"}-{i + 1}')
        m.fim()
    diz(f'### {"COM" if com else "SEM"} CORREÇÃO: {maus} falhas em {n}; marca do Plymouth {marca}; a vigia atuou {acudiu}')
    return maus

def tem_paineis(foto):
    b = sp.run(['convert', f'{pasta}/{cenario}-{foto}.png', '-crop', '330x44+795+1026', '-colorspace', 'Gray', '-format', '%[fx:standard_deviation]', 'info:'], stdout=sp.PIPE).stdout
    return float(b or 0) > 0.08

def primeiras_sessoes(n):
    """repete n vezes a primeira entrada no ambiente e confirma que os painéis aparecem"""
    maus = 0; ver = 0
    for i in range(n):
        m = Maquina(False, True)
        if cenario == 'cifrado': time.sleep(10); m.escreve(FRASE); m.tecla('ret'); time.sleep(16)
        else: time.sleep(9); m.tecla('ret'); time.sleep(16 if UEFI else 5)
        if not (m.consola(120) and m.espera('pgrep -f sddm-greeter >/dev/null', 60)): diz(f'sessão {i + 1}: não chegou ao ecrã de entrada'); m.fim(); maus += 1; continue
        time.sleep(6)
        carga = [sp.Popen(['sh', '-c', 'while :; do :; done']) for _ in range([0, 6, 14][i % 3])]  # imita um PC lento
        m.escreve(SENHA); m.tecla('ret'); t = 0; bom = False
        m.espera('pgrep plasmashell >/dev/null', 60); ini = time.time()
        while time.time() - ini < (90 if carga else 45) and not bom: time.sleep(2); m.foto('70-agora'); bom = tem_paineis('70-agora')
        t = int(time.time() - ini)
        for c in carga: c.kill()
        diz(f'primeira sessão {i + 1} (carga {len(carga)}):', f'painéis ao fim de {t} s' if bom else f'SEM PAINÉIS ao fim de {t} s')
        if not bom:
            maus += 1; m.foto(f'70-sem-paineis-{i + 1}')
            if ver < 2:
                ver += 1
                diz('### SESSÃO', m.cmd('journalctl -b --no-pager _UID=1000 -o short-monotonic | tail -150; ps -u davidt -o pid,etimes,stat,wchan:22,args | cut -c1-150; systemctl --user -M davidt@ list-jobs --no-pager; systemctl --user -M davidt@ --failed --no-pager; ls -la /home/davidt/.config; cat /home/davidt/.config/plasma-org.kde.plasma.desktop-appletsrc', 60))
                diz('### PILHA', m.cmd('apt-get update -qq; apt-get install -yqq gdb >/dev/null 2>&1; gdb -p $(pgrep -x plasmashell) -batch -ex "set width 220" -ex "thread apply all bt 45" 2>/dev/null | grep -vE "^\\[New|warning" | head -400', 240))
                m.foto(f'70-sem-paineis-{i + 1}-depois')
        m.fim()
    diz(f'### PRIMEIRAS SESSÕES: {maus} falhas em {n}'); return maus

def poe_correcao(por):
    l, dev, op = abre_disco(); corre('mount', '-o', op, dev, T + '/m'); o = 'pacotes/tugadc-definicoes/usr/lib/'; d = T + '/m/usr/lib/'
    for f in ('systemd/system/sddm.service.d/10-tugadc.conf', 'systemd/system/tugadc-entrada.service', 'tugadc/espera-plymouth', 'tugadc/vigia-entrada'):
        if por: os.makedirs(os.path.dirname(d + f), exist_ok=True); shutil.copy(o + f, d + f)
        elif os.path.exists(d + f): os.remove(d + f)
    w = d + 'systemd/system/graphical.target.wants/tugadc-entrada.service'
    if os.path.lexists(w): os.remove(w)
    if por: os.makedirs(os.path.dirname(w), exist_ok=True); os.symlink('../tugadc-entrada.service', w)
    corre('umount', T + '/m'); fecha_disco(l)

U = 'sudo -u davidt env HOME=/home/davidt XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus LANG=pt_PT.UTF-8 WAYLAND_DISPLAY=wayland-0 XDG_CURRENT_DESKTOP=KDE XDG_CONFIG_DIRS=/usr/share/tugadc/xdg:/etc/xdg '

def extras(m):
    """o que entrou na 0.4: afinações, app de kernels, NumLock, Fastfetch, Firefox"""
    r = m.cmd('sysctl vm.swappiness vm.vfs_cache_pressure vm.dirty_ratio vm.dirty_background_ratio vm.max_map_count vm.page-cluster net.core.default_qdisc net.ipv4.tcp_congestion_control; zramctl; swapon; lsmod | grep -E "^(ntsync|tcp_bbr|sch_fq) "; ls -l /dev/ntsync'); diz(r)
    for x in ('swappiness = 100', 'vfs_cache_pressure = 50', 'dirty_ratio = 10', 'dirty_background_ratio = 5', 'max_map_count = 2147483642', 'default_qdisc = fq', 'congestion_control = bbr'):
        verifica('sysctl ' + x, x in r)
    verifica('zram com zstd', 'zstd' in r and '/dev/zram0' in r.split('NAME')[-1]); verifica('ntsync', re.search(r'^ntsync ', r, re.M) and '/dev/ntsync' in r)
    r = m.cmd('for i in /sys/class/leds/*numlock*; do echo $i $(cat $i/brightness); done'); diz(r); verifica('NumLock ligado no ambiente', re.search(r'numlock 1', r) and not re.search(r'numlock 0', r))
    r = m.cmd('apt-get update 2>&1 | tail -12; echo ---; apt-cache policy tugadc-kernel-installer; ls /usr/share/applications | grep -iE "calam|instal|kernel|htop"; which htop fastfetch dkms', 180); diz(r)
    verifica('apt sem erros nem avisos', not re.search(r'^(E|W|Err|N):', r.split('---')[0], re.M)); verifica('app de kernels ligada ao repositório', 'tugatechlabdc.github.io' in r); verifica('sem outro instalador', 'calamares' not in r)
    m.cmd(f'({U} konsole --hold -e fastfetch &) >/dev/null 2>&1', 5); time.sleep(9); m.foto('50-fastfetch'); m.cmd('pkill konsole')
    m.cmd(f'({U} tugadc-kernel-installer &) >/dev/null 2>&1', 5); time.sleep(14); m.foto('51-app-kernels'); m.cmd('pkill -f tugadc_kernel; pkill -f tugadc-kernel-installer')
    m.cmd(f'({U} firefox-esr "about:preferences#general" &) >/dev/null 2>&1', 5); time.sleep(25); m.clica(485, 573, 4); m.foto('52-firefox'); m.clica(938, 197, 1); m.escreve('desempenho'); time.sleep(4); m.foto('52-firefox-desempenho')
    m.cmd(f'{U} firefox-esr about:addons >/dev/null 2>&1', 15); time.sleep(8); m.foto('53-firefox-extensoes')
    r = m.cmd('find /home/davidt -name extensions.json | head; python3 -c "import json,glob; [print(a[\'id\'],a[\'version\'],a[\'active\'],a[\'location\']) for f in glob.glob(\'/home/davidt/**/extensions.json\',recursive=True,include_hidden=True) for a in json.load(open(f))[\'addons\'] if a[\'type\']==\'extension\']"'); diz(r)
    diz('desempenho:', m.cmd('cat /etc/firefox-esr/tugadc.js | tail -3; grep -h defaultPerformance /home/davidt/.mozilla/firefox*/*/prefs.js /home/davidt/.config/mozilla/firefox/*/prefs.js'))
    verifica('uBlock Origin ativo no Firefox', re.search(r'uBlock0@raymondhill.net \S+ True', r)); verifica('Auto Tab Discard ativa no Firefox', re.search(re.escape(ATD) + r' \S+ True', r)); m.cmd('pkill firefox', 5); time.sleep(3)
    m.cmd(f'({U} systemsettings kcm_wallpaper &) >/dev/null 2>&1', 5); time.sleep(10); m.foto('54-wallpapers'); m.cmd('pkill systemsettings'); time.sleep(2)

ATD = '{c2c003ee-bd69-42a2-b0e9-6f34222cb046}'

def comuns(m, nome, utilizador):
    """o que entrou na 0.5 e tem de estar igual na pen e no sistema instalado"""
    u = U.replace('davidt', utilizador)
    r = m.cmd('for s in openvpn.service avahi-daemon.service avahi-daemon.socket bluetooth.service; do echo $s $(systemctl is-enabled $s) $(systemctl is-active $s); done; ps -eo args | grep -E "xembedsniproxy|drkonqi|xfs_healer|filter-chain|obexd|mpris-proxy|avahi|openvpn" | grep -v grep; echo ---; dpkg -l kwalletmanager 2>/dev/null | grep ^ii; systemctl --failed --no-legend --plain'); diz(r)
    verifica(nome + ': OpenVPN e Avahi desligados', r.count('disabled inactive') == 3); verifica(nome + ': Bluetooth ligado', 'bluetooth.service enabled' in r)
    verifica(nome + ': processos dispensáveis desligados', not re.search(r'xembedsniproxy|drkonqi|xfs_healer|filter-chain|obexd|mpris-proxy|avahi-daemon:|/openvpn', r.split('bluetooth.service')[1].split('---')[0]))
    verifica(nome + ': sem KWalletManager', 'kwalletmanager' not in r.split('---')[1])
    r = m.cmd('cat /run/user/1000/tugadc-leve/plasmashellrc; tr "\\0" "\\n" < /proc/$(pgrep -x plasmashell)/environ | grep -E "XDG_CONFIG_DIRS|QT_QUICK"; awk "/^Pss:/{print \\$2/1024}" /proc/$(pgrep -x plasmashell)/smaps_rollup; free -m; grep -E "^launchers" /home/' + utilizador + '/.config/plasma-org.kde.plasma.desktop-appletsrc'); diz(r)
    verifica(nome + ': modo leve na máquina virtual', 'SceneGraphBackend=software' in r)
    verifica(nome + ': ordem das apps no painel', re.search(r'launchers=applications:firefox-esr.desktop,applications:org.kde.dolphin.desktop,applications:org.kde.discover.desktop,applications:org.kde.konsole.desktop,applications:systemsettings.desktop\s*$', r, re.M))
    r = m.cmd(f'{u} XDG_MENU_PREFIX=plasma- kbuildsycoca6 --menutest 2>/dev/null | grep -iE "tugadc|pontos"', 60); diz(r)
    m.tecla('meta_l'); time.sleep(4); m.clica(100, 854, 3); m.foto(nome + '-menu'); return r

def ao_vivo():
    """arranca a pen e confirma a sessão live"""
    corre('mount', '-o', 'loop,ro', iso, '/mnt')
    linha = next(l for l in open('/mnt/boot/grub/grub.cfg') if re.match(r'\s*linux\s', l) and 'boot=live' in l and 'tugadc.instalar' not in l).split()
    diz('linha de arranque:', ' '.join(linha))
    for o, d in ((linha[1], 'k'), (glob.glob('/mnt/live/initrd*')[0].replace('/mnt', ''), 'i')): shutil.copy('/mnt' + o, f'{T}/{d}')
    corre('umount', '/mnt')
    opcoes = ' '.join(x for x in linha[2:] if '$' not in x) + ' locales=pt_PT.UTF-8 keyboard-layouts=pt timezone=Europe/Lisbon systemd.debug_shell=ttyS0'
    m = Maquina(True, True, ['-kernel', T + '/k', '-initrd', T + '/i', '-append', opcoes])
    if not m.consola(200): verifica('live: arranca', False); m.foto('live-erro'); m.fim(); return
    verifica('live: ambiente aberto', m.espera('pgrep -x plasmashell >/dev/null', 120))
    verifica('live: a Welcome Live abre sozinha', m.espera('pgrep -f tugadc_welcome\\|tugadc-welcome-live >/dev/null', 60)); time.sleep(20); m.foto('live-1-boas-vindas')
    diz(m.cmd('pgrep -af welcome; systemd-analyze; free -m; ps -eo pss,args --sort=-pss | head -12 | cut -c1-110'))
    dono = m.cmd('id -un 1000'); r = comuns(m, 'live', dono)
    for a in ('org.tugadc.WelcomeLive', 'tugadc-instalador', 'org.tugadc.KernelInstaller'): verifica('live: ' + a + ' em TUGADC Apps', re.search(r'TUGADC Apps/\s*' + re.escape(a), r))
    verifica('live: cada app só numa categoria', len([l for l in r.splitlines() if 'WelcomeLive' in l]) == 1); verifica('live: sem pontos de restauro', 'tugadc-pontos' not in r)
    m.tecla('esc'); m.cmd('pkill -f welcome'); time.sleep(120); diz('live sem a janela de boas-vindas:', m.cmd('free -m')); m.foto('live-2'); m.fim()

def outro_kernel(m):
    """instala o kernel de tempo real com a app da TUGADC, escolhe-o e arranca com ele"""
    H = '/usr/lib/tugadc-kernel-installer/helper'
    r = m.cmd(f'uname -r; {H} install debian-rt 2>&1 | tail -25; ls /boot; ls /etc/kernel/postinst.d', 900); diz(r)
    v = re.findall(r'vmlinuz-(\S*rt\S*)', r); verifica('kernel novo instalado', bool(v))
    if not v: return m
    r = m.cmd(f'ls -l /boot/initrd.img-{v[0]}; {H} default {v[0]}; grep -c "{v[0]}" /boot/grub/grub.cfg; cat /etc/default/grub.d/90-tugadc-kernel.cfg', 200); diz(r)
    m.cmd(r"sed -i -E 's/^(\s*linux\s.*)$/\1 systemd.debug_shell=ttyS0/' /boot/grub/grub.cfg")  # a consola de testes: o update-grub tirou-a
    m.cmd('sync; systemctl poweroff', 5); time.sleep(20); m.fim()
    m = arranca('55-outro-kernel'); r = m.cmd('uname -r; mokutil --sb-state; systemctl --failed --no-legend --plain; ls /lib/modules'); diz(r)
    verifica('arranca com o kernel novo', r.startswith(v[0]) or '\n' + v[0] in r.split('SecureBoot')[0])
    return m

def discos():
    """cada tipo de disco recebe o escalonador certo"""
    # um computador virtual com placa virtio sem 3D: também tem de usar o modo leve
    m = Maquina(False, True, ['-device', 'virtio-gpu-pci'])
    r = m.cmd('sleep 15; ls /dev/dri; for c in /sys/class/drm/renderD*; do basename $(readlink $c/device/driver); done; /usr/lib/tugadc/modo-leve; echo saida=$?', 60) if m.consola(120) else ''; diz(r); m.fim(); verifica('modo leve com placa virtio', 'saida=0' in r)
    for n in ('hdd', 'ssd', 'nvme'): corre('truncate', '-s', '64M', f'{T}/{n}.img')
    m = Maquina(False, True, ['-device', 'ich9-ahci,id=ah', '-drive', f'if=none,id=h,format=raw,file={T}/hdd.img', '-device', 'ide-hd,drive=h,bus=ah.0,rotation_rate=7200',
        '-drive', f'if=none,id=s,format=raw,file={T}/ssd.img', '-device', 'ide-hd,drive=s,bus=ah.1,rotation_rate=1', '-drive', f'if=none,id=n,format=raw,file={T}/nvme.img', '-device', 'nvme,drive=n,serial=teste'])
    r = m.cmd('for d in /sys/block/sd* /sys/block/nvme*; do echo $(basename $d) rot=$(cat $d/queue/rotational) $(cat $d/queue/scheduler); done') if m.consola(120) else ''; diz(r); m.fim()
    verifica('disco mecânico com bfq', re.search(r'sd\w rot=1 .*\[bfq\]', r)); verifica('SSD com mq-deadline', re.search(r'sd\w rot=0 .*\[mq-deadline\]', r)); verifica('NVMe com none', re.search(r'nvme\S+ .*\[none\]', r))

def main():
    prepara()
    if cenario == 'bios':
        try: ao_vivo()
        except Exception as e: verifica('sessão live', False, repr(e) + str(getattr(e, 'output', '')))
    instala()
    try: abre_consola_de_testes()
    except Exception as e: verifica('sistema instalado no disco', False, str(e) + str(getattr(e, 'output', ''))); return
    n = int(os.environ.get('REINICIOS') or 0)
    if n and os.environ.get('COMPARAR') == 'sim':
        poe_correcao(False); primeiros(n, False); poe_correcao(True)
    if n: verifica(f'{n} primeiros arranques com ecrã de entrada', primeiros(n, True) == 0)
    k = int(os.environ.get('SESSOES') or 0)
    if k:
        if os.environ.get('COMPARAR') == 'sim': poe_correcao(True)
        verifica(f'{k} primeiras sessões com painéis', primeiras_sessoes(k) == 0)
    m = arranca('20-primeiro')
    r = m.cmd('. /etc/os-release; echo $PRETTY_NAME; findmnt -no FSTYPE,SOURCE /; systemctl is-system-running --wait; systemctl --failed --no-legend --plain; dpkg -l | grep -E "live-|calamares|tugadc|grub-" | cut -c1-70; mokutil --sb-state 2>/dev/null; cat /etc/default/keyboard | grep LAYOUT; cat /etc/default/locale; cat /etc/apt/sources.list /etc/apt/sources.list.d/* 2>/dev/null | head; swapon', 120); diz(r)
    verifica('nome e versão do sistema', 'TUGADC ' + open('VERSAO').read().strip() in r); verifica('sem serviços a falhar', '.service' not in r.split('dpkg')[0].split('\nii')[0]); verifica('instalador retirado', 'calamares' not in r and 'live-boot' not in r)
    diz(m.cmd('cat /var/log/tugadc-instalacao.log | tail -60'))
    diz(m.cmd('journalctl -b -p err --no-pager | tail -25; cat /sys/kernel/mm/transparent_hugepage/enabled; id davidt; ls -la /boot /boot/efi/EFI 2>/dev/null'))
    r = comuns(m, 'instalado', 'davidt'); verifica('instalado: app de kernels em TUGADC Apps', re.search(r'TUGADC Apps/\s*org.tugadc.KernelInstaller', r)); verifica('instalado: sem Welcome Live nem instalador', 'WelcomeLive' not in r and 'tugadc-instalador' not in r)
    verifica('instalado: pacote da Welcome Live retirado', 'vazio' in m.cmd('dpkg -l tugadc-welcome-live 2>/dev/null | grep -q ^ii || echo va""zio; ls /etc/xdg/autostart /usr/share/applications | grep -i welcome'))
    m.tecla('esc'); time.sleep(1); m.tecla('esc')
    if cenario != 'bios': extras(m)
    if cenario == 'bios':
        time.sleep(150)
        r = m.cmd('free -m; ps -eo pss,args --sort=-pss | head -16 | cut -c1-110; echo CUPS=$(systemctl is-active cups.service); systemctl status cups.service cups.socket --no-pager -l | head -30; ss -xp | grep -i cups; for i in $(ss -xp | grep cups.sock | awk "{print \\$8}"); do ss -xp | awk -v i=$i "\\$6==i"; done; grep -l libcups /proc/[0-9]*/maps | cut -d/ -f3 | xargs ps -o pid,args -p | cut -c1-120'); diz(r)
        verifica('impressão só a pedido', 'CUPS=inactive' in r); verifica('avisador do Discover desligado', 'DiscoverNotifier' not in r)
        m.cmd('u=$(id -u davidt); alias U="sudo -u davidt env XDG_RUNTIME_DIR=/run/user/$u DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/$u/bus LANG=pt_PT.UTF-8"')
        U = 'sudo -u davidt env XDG_RUNTIME_DIR=/run/user/1000 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus LANG=pt_PT.UTF-8 WAYLAND_DISPLAY=wayland-0 '
        m.cmd(f'({U} tugadc-avisos --mostrar 12 &) >/dev/null 2>&1', 5); time.sleep(4); m.foto('21-aviso-atualizacoes')
        diz('avisos:', m.cmd(f'{U} systemctl --user list-timers --no-pager | cut -c1-120; {U} sh -c "tugadc-avisos; echo saida \\$?"', 120))
        # ponto de restauro criado pelo apt, e recuperacao
        r = m.cmd('apt-get update -qq; apt-get install -y -q sl 2>&1 | tail -3; which sl /usr/games/sl; tugadc-pontos lista', 300); diz(r); verifica('ponto criado antes de instalar', 'Antes de instalar' in r)
        p = re.findall(r'(\S+)\t.*Antes de instalar', r); 
        m.cmd(f'({U} tugadc-pontos-janela &) >/dev/null 2>&1', 5); time.sleep(6); m.foto('22-pontos-janela')
        m.cmd('sync; systemctl poweroff', 5); time.sleep(20); m.fim()
        # arrancar a partir do ponto, pelo menu
        m = Maquina(False)
        for _ in range(14): time.sleep(0.5); m.tecla('end')
        time.sleep(1); m.foto('30-menu-pontos'); m.tecla('ret'); time.sleep(1.5); m.foto('31-lista-de-pontos'); m.tecla('ret')
        ok = m.consola(60); 
        if not ok: m.foto('32-ponto'); time.sleep(60)
        m.foto('32-ponto'); r = m.cmd('tugadc-pontos atual; ls /usr/games/sl; findmnt -no SOURCE /') if ok else ''; diz('arranque pelo ponto:', r); verifica('arranca a partir de um ponto', '@pontos/' in r)
        if ok and p:
            m.espera('pgrep -f sddm-greeter >/dev/null', 60); time.sleep(5); m.escreve(SENHA); m.tecla('ret'); time.sleep(40); m.foto('33-pergunta')
            r = m.cmd(f'tugadc-pontos restaurar {p[0]}; tugadc-pontos lista', 60); diz(r); m.cmd('sync; systemctl poweroff', 5); time.sleep(20)
        m.fim()
        abre_consola_de_testes(); m = arranca('40-restaurado'); r = m.cmd('findmnt -no FSROOT /; ls /usr/games/sl 2>&1; systemctl --failed --no-legend --plain; tugadc-pontos lista'); diz(r)
        verifica('sistema recuperado', '/@\n' in r + '\n' and 'No such file' in r)
    else:
        diz(m.cmd('free -m; tugadc-pontos lista; efibootmgr 2>/dev/null; lsblk -f')); m.foto('25-fim'); m = outro_kernel(m)
    m.cmd('sync; systemctl poweroff', 5); time.sleep(12)
    open(f'{pasta}/{cenario}-serie.txt', 'w').write(m.log); m.fim()
    if cenario == 'bios': discos()

try: main()
finally:
    diz('FALHAS:', falhas or 'nenhuma')
    sp.run(['chmod', '-R', 'a+rwX', pasta])
sys.exit(1 if falhas else 0)
