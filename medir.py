import socket,sys,time,re
s=socket.socket(socket.AF_UNIX);s.connect('/tmp/serie');s.settimeout(2)
def le(t):
    b=b'';f=time.time()+t
    while time.time()<f:
        try:b+=s.recv(65536)
        except socket.timeout:pass
    return b.decode('utf8','replace')
def cmd(c,t=60):
    m=f'FIM{int(time.time()*1000)}'
    s.sendall((c+f'; echo {m[:3]}""{m[3:]}\n').encode());b='';f=time.time()+t
    while time.time()<f and m not in b:
        try:b+=s.recv(65536).decode('utf8','replace')
        except socket.timeout:pass
    return re.sub(r'\x1b\[[0-9;?]*[a-zA-Z]|\x1b\][^\x07]*\x07','',b.replace('\r',''))
SCR=open('dentro.sh').read()
def envia(nome,txt):
    import base64
    d=base64.b64encode(txt.encode()).decode();cmd(f': > /run/{nome}.b')
    for i in range(0,len(d),500):cmd(f'echo -n {d[i:i+500]} >> /run/{nome}.b')
    cmd(f'base64 -d /run/{nome}.b > /run/{nome}')
modo=sys.argv[1];t0=time.time();le(40)
for i in range(20):
    if 'uid=0' in cmd('id',8):break
cmd('stty -echo cols 200; export TERM=dumb PS1=')
envia('dentro.sh',SCR)
if modo!='base':
    envia('ajustes.sh',open('ajustes.sh').read());print(cmd('sh /run/ajustes.sh '+modo,60));print(cmd('systemctl isolate graphical.target --no-block'))
envia('det.sh',open('detalhe.sh').read())
for alvo in (range(120,1561,240) if modo=='longa' else (60,180,300,420,540)):
    while True:
        r=cmd('p=$(pgrep -o plasmashell); [ -n "$p" ] && ps -o etimes= -p $p',10);n=re.findall(r'^\s*(\d+)\s*$',r,re.M)
        if (n and int(n[0])>=alvo) or time.time()-t0>(1900 if modo=='longa' else 1100):break
        time.sleep(3)
    print(re.findall(r'R .*',cmd('bash /run/dentro.sh',30)),flush=True)
    if modo=='longa':print(cmd('bash /run/det.sh',90),flush=True)
print(cmd('bash /run/det.sh',90))
print(cmd('p=$(pgrep -o plasmashell); grep -c . /proc/$p/maps; ls /proc/$p/fd | wc -l; ps -L -o comm=,time= -p $p | sort -k2 | tail -8; grep -A3 -m1 "heap" /proc/$p/smaps; journalctl -b --no-pager _COMM=plasmashell | tail -40',60))
