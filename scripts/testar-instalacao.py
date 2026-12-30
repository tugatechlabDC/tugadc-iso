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
    def __init__(s, cd, descartar=False):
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

def main():
    prepara(); instala()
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
    verifica('nome do sistema', 'TUGADC' in r); verifica('sem serviços a falhar', '.service' not in r.split('dpkg')[0].split('\nii')[0]); verifica('instalador retirado', 'calamares' not in r and 'live-boot' not in r)
    diz(m.cmd('cat /var/log/tugadc-instalacao.log | tail -60'))
    diz(m.cmd('journalctl -b -p err --no-pager | tail -25; cat /sys/kernel/mm/transparent_hugepage/enabled; id davidt; ls -la /boot /boot/efi/EFI 2>/dev/null'))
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
        diz(m.cmd('free -m; tugadc-pontos lista; efibootmgr 2>/dev/null; lsblk -f')); m.foto('25-fim')
    m.cmd('sync; systemctl poweroff', 5); time.sleep(12)
    open(f'{pasta}/{cenario}-serie.txt', 'w').write(m.log); m.fim()

try: main()
finally:
    diz('FALHAS:', falhas or 'nenhuma')
    sp.run(['chmod', '-R', 'a+rwX', pasta])
sys.exit(1 if falhas else 0)
