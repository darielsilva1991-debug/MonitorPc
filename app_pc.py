
import tkinter as tk, threading, time, socket, sys, webbrowser
import psutil
MINIMIZADO='--minimizado' in sys.argv
import servidor_celular as srv
from http.server import ThreadingHTTPServer
threading.Thread(target=lambda: ThreadingHTTPServer(('0.0.0.0',srv.PORT),srv.H).serve_forever(),daemon=True).start()
LINK=f'http://{srv.ip()}:{srv.PORT}/?t={srv.TOKEN}'
BG='#0b0f14'; CARD='#151d27'; RED='#ed1c24'; TXT='#fff'; SUB='#9fb0c0'
root=tk.Tk(); root.title('MonitorPC Link'); root.geometry('1120x860'); root.configure(bg=BG)
tk.Label(root,text='MonitorPC ',font=('Segoe UI',26,'bold'),bg=BG,fg=TXT).place(x=24,y=14)
tk.Label(root,text='Link',font=('Segoe UI',26,'bold'),bg=BG,fg=RED).place(x=218,y=14)
tk.Label(root,text='RX 560D • monitorando seu PC',font=('Segoe UI',10),bg=BG,fg=SUB).place(x=26,y=58)

# ---- AREA DO QR CODE ----
qrbox=tk.Frame(root,bg=CARD,width=300,height=560); qrbox.place(x=796,y=96)
tk.Label(qrbox,text='📱 CONECTAR CELULAR',font=('Segoe UI',13,'bold'),bg=CARD,fg=TXT).place(x=20,y=16)
tk.Label(qrbox,text='Aponte a camera do Moto G60\npra esse QR Code',font=('Segoe UI',10),bg=CARD,fg=SUB,justify='left').place(x=20,y=46)
try:
    import qrcode
    from PIL import ImageTk
    img=qrcode.make(LINK).convert('RGB').resize((240,240))
    foto=ImageTk.PhotoImage(img)
    lbl=tk.Label(qrbox,image=foto,bg='white'); lbl.image=foto; lbl.place(x=30,y=96)
except Exception as e:
    tk.Label(qrbox,text='QR nao carregou\n'+LINK,bg=CARD,fg=TXT,wraplength=260).place(x=20,y=110)
tk.Label(qrbox,text=LINK,font=('Consolas',8),bg=CARD,fg=SUB,wraplength=260,justify='left').place(x=20,y=352)
tk.Label(qrbox,text='● Celular e PC no mesmo Wi-Fi\n● Nao compartilhe esse link',font=('Segoe UI',9),bg=CARD,fg=SUB,justify='left').place(x=20,y=410)
tk.Button(qrbox,text='Abrir painel neste PC',command=lambda:webbrowser.open(LINK),bg=RED,fg=TXT,bd=0,padx=14,pady=10).place(x=20,y=438)
tk.Button(qrbox,text='🔄 Verificar atualização',command=lambda:__import__('threading').Thread(target=lambda:__import__('tkinter.messagebox',fromlist=['showinfo']).showinfo('Atualização',__import__('atualizador').verificar()[1]),daemon=True).start(),bg='#263241',fg=TXT,bd=0,padx=14,pady=10).place(x=20,y=478)
tk.Button(qrbox,text='Minimizar pra bandeja ↓',command=lambda:esconder(),bg='#263241',fg=TXT,bd=0,padx=14,pady=10).place(x=170,y=478)

cards={}
def card(x,y,titulo):
    f=tk.Frame(root,bg=CARD,width=240,height=150); f.place(x=x,y=y)
    tk.Label(f,text=titulo,font=('Segoe UI',11,'bold'),bg=CARD,fg=SUB).place(x=16,y=10)
    v=tk.Label(f,text='—',font=('Segoe UI',26,'bold'),bg=CARD,fg=TXT); v.place(x=16,y=36)
    d=tk.Label(f,text='',font=('Segoe UI',10),bg=CARD,fg=SUB,justify='left'); d.place(x=16,y=88)
    bar=tk.Canvas(f,width=208,height=12,bg='#263241',highlightthickness=0); bar.place(x=16,y=122)
    cards[titulo]=(v,d,bar)
card(24,96,'CPU');card(280,96,'RAM');card(536,96,'GPU RX 560D')
card(24,262,'DISCO C');card(280,262,'REDE');card(536,262,'PC')
gf=tk.Frame(root,bg=CARD,width=496,height=150); gf.place(x=24,y=428)
tk.Label(gf,text='CPU - ULTIMOS 60 SEGUNDOS',font=('Segoe UI',11,'bold'),bg=CARD,fg=SUB).place(x=16,y=10)
graf=tk.Canvas(gf,width=464,height=100,bg=CARD,highlightthickness=0); graf.place(x=16,y=38)
pf=tk.Frame(root,bg=CARD,width=240,height=150); pf.place(x=536,y=428)
tk.Label(pf,text='MAIS USANDO CPU',font=('Segoe UI',11,'bold'),bg=CARD,fg=SUB).place(x=16,y=10)
procs=tk.Label(pf,text='',font=('Consolas',9),bg=CARD,fg=TXT,justify='left'); procs.place(x=16,y=38)

def setcard(n,valor,det,pct=None):
    v,d,bar=cards[n];v.config(text=valor);d.config(text=det);bar.delete('all')
    if pct is not None:bar.create_rectangle(0,0,208*min(pct,100)/100,12,fill=RED,width=0)
hist=[];last=psutil.net_io_counters();lt=time.time()
def atualizar():
    global last,lt
    cpu=psutil.cpu_percent();hist.append(cpu);hist[:]=hist[-60:]
    fr=psutil.cpu_freq();setcard('CPU',f'{cpu:.0f}%',f'{psutil.cpu_count()} nucleos • {fr.current/1000:.2f} GHz' if fr else '',cpu)
    ram=psutil.virtual_memory();setcard('RAM',f'{ram.percent:.0f}%',f'{ram.used/1024**3:.1f} / {ram.total/1024**3:.0f} GB',ram.percent)
    setcard('GPU RX 560D','RX 560D','Uso/temp: proxima etapa')
    disk=psutil.disk_usage('C:\\');setcard('DISCO C',f'{disk.percent:.0f}%',f'{disk.free/1024**3:.1f} GB livres',disk.percent)
    now=time.time();net=psutil.net_io_counters();dt=max(now-lt,.1)
    setcard('REDE',f"↓ {(net.bytes_recv-last.bytes_recv)/dt/1024:.0f} KB/s",f"↑ {(net.bytes_sent-last.bytes_sent)/dt/1024:.0f} KB/s")
    last,lt=net,now;up=int(now-psutil.boot_time());setcard('PC',f'{up//3600}h {(up%3600)//60}min','tempo ligado')
    graf.delete('all')
    if len(hist)>1:
        pts=[]
        for i,v in enumerate(hist):pts+=[i/59*464,98-v*.95]
        graf.create_line(*pts,fill=RED,width=3,smooth=True)
    top=sorted([p for p in psutil.process_iter(['name','cpu_percent']) if p.info['name']!='System Idle Process'],key=lambda p:p.info['cpu_percent'] or 0,reverse=True)[:5]
    procs.config(text='\n'.join(f"{(p.info['name'] or '?')[:20]:20} {p.info['cpu_percent'] or 0:.0f}%" for p in top))
    root.after(1000,atualizar)

# ---- BANDEJA (cantinho perto do relogio) ----
icone=None
def mostrar(icon=None,item=None): root.after(0,lambda:(root.deiconify(),root.lift(),root.focus_force()))
def sair(icon=None,item=None):
    if icone: icone.stop()
    root.after(0,root.destroy)
def esconder():
    root.withdraw()  # some da barra, fica so o iconinho na bandeja
    criar_icone()
def criar_icone():
    global icone
    if icone: return
    try:
        import pystray
        from PIL import Image,ImageDraw
        img=Image.new('RGB',(64,64),(11,15,20));d=ImageDraw.Draw(img)
        d.ellipse((6,6,58,58),fill=(237,28,36));d.text((24,20),'M',fill='white')
        menu=pystray.Menu(pystray.MenuItem('Abrir MonitorPC',mostrar,default=True),
                          pystray.MenuItem('Painel no celular (QR)',mostrar),
                          pystray.MenuItem('Sair de verdade',sair))
        icone=pystray.Icon('MonitorPC',img,'MonitorPC Link - clique pra abrir',menu)
        threading.Thread(target=icone.run,daemon=True).start()
    except Exception:
        root.iconify()  # se a bandeja falhar, minimiza normal
root.protocol('WM_DELETE_WINDOW',esconder)  # X tambem vai pra bandeja, nao fecha
# ---- FICHA DO PC ----
ficha=tk.Frame(root,bg=CARD,width=1072,height=150);ficha.place(x=24,y=592)
tk.Label(ficha,text='🖥️ MEU PC - DETALHES DO HARDWARE',font=('Segoe UI',12,'bold'),bg=CARD,fg=TXT).place(x=16,y=10)
txt=tk.Label(ficha,text='Lendo seu hardware...',font=('Consolas',10),bg=CARD,fg=SUB,justify='left');txt.place(x=16,y=40)
def carregar_ficha():
    try:
        import hardware; dados=hardware.info()
    except Exception as e: dados='Erro ao ler hardware: '+str(e)
    root.after(0,lambda:txt.config(text=dados))
threading.Thread(target=carregar_ficha,daemon=True).start()
atualizar()
if MINIMIZADO: root.after(300,esconder)
root.mainloop()
