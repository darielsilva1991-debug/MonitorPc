
import tkinter as tk, threading, time, socket, sys, webbrowser
import psutil
MINIMIZADO='--minimizado' in sys.argv
import servidor_celular as srv
from http.server import ThreadingHTTPServer
threading.Thread(target=lambda: ThreadingHTTPServer(('0.0.0.0',srv.PORT),srv.H).serve_forever(),daemon=True).start()
LINK=f'http://{srv.ip()}:{srv.PORT}/?t={srv.TOKEN}'
import json,os
CFG={'tema':'Escuro','sensores':{'CPU':1,'RAM':1,'GPU':1,'DISCO':1,'REDE':1,'PROCESSOS':1},'acesso':{'pin':'','celular':1,'energia':1}}
try: CFG.update(json.load(open('config.json')))
except: pass
TEMAS={'Escuro':('#0b0f14','#151d27','#ed1c24','#fff','#9fb0c0'),'Vermelho AMD':('#140b0d','#241418','#ed1c24','#fff','#c0a0a6'),'Azul':('#081120','#12233d','#00a2ff','#fff','#9fc0e0'),'Claro':('#eef2f6','#ffffff','#ed1c24','#14202e','#5a6b7a')}
BG,CARD,RED,TXT,SUB=TEMAS.get(CFG.get('tema'),TEMAS['Escuro'])
root=tk.Tk(); root.title('MonitorPC Link')
try: root.iconbitmap('icone.ico')
except: pass; root.geometry('1120x650'); root.configure(bg=BG)
tk.Label(root,text='MonitorPC ',font=('Segoe UI',26,'bold'),bg=BG,fg=TXT).place(x=24,y=14)
tk.Label(root,text='Link',font=('Segoe UI',26,'bold'),bg=BG,fg=RED).place(x=218,y=14)
tk.Label(root,text='RX 560D • monitorando seu PC',font=('Segoe UI',10),bg=BG,fg=SUB).place(x=26,y=58)

# ---- AREA DO QR CODE ----
qrbox=tk.Frame(root,bg=CARD,width=300,height=534); qrbox.place(x=796,y=84)
tk.Label(qrbox,text='📱 CONECTAR CELULAR',font=('Segoe UI',13,'bold'),bg=CARD,fg=TXT).place(x=20,y=16)
tk.Label(qrbox,text='Aponte a camera do Moto G60\npra esse QR Code',font=('Segoe UI',10),bg=CARD,fg=SUB,justify='left').place(x=20,y=46)
try:
    import qrcode
    from PIL import ImageTk
    img=qrcode.make(LINK).convert('RGB').resize((200,200))
    foto=ImageTk.PhotoImage(img)
    lbl=tk.Label(qrbox,image=foto,bg='white'); lbl.image=foto; lbl.place(x=50,y=88)
except Exception as e:
    tk.Label(qrbox,text='QR nao carregou\n'+LINK,bg=CARD,fg=TXT,wraplength=260).place(x=20,y=110)
tk.Label(qrbox,text=LINK,font=('Consolas',8),bg=CARD,fg=SUB,wraplength=260,justify='left').place(x=20,y=300)
tk.Label(qrbox,text='● Celular e PC no mesmo Wi-Fi\n● Nao compartilhe esse link',font=('Segoe UI',9),bg=CARD,fg=SUB,justify='left').place(x=20,y=345)
tk.Button(qrbox,text='Abrir painel neste PC',command=lambda:webbrowser.open(LINK),bg=RED,fg=TXT,bd=0,padx=14,pady=10).place(x=20,y=395)
tk.Button(qrbox,text='🔄 Verificar atualização',command=lambda:__import__('threading').Thread(target=lambda:__import__('tkinter.messagebox',fromlist=['showinfo']).showinfo('Atualização',__import__('atualizador').verificar()[1]),daemon=True).start(),bg='#263241',fg=TXT,bd=0,padx=14,pady=10).place(x=20,y=440)
tk.Button(qrbox,text='🌙 Hibernar PC',command=lambda:(__import__('tkinter.messagebox',fromlist=['askyesno']).askyesno('Hibernar','Hibernar o PC agora? Ele desliga salvando tudo aberto.') and __import__('os').system('shutdown /h')),bg='#263241',fg=TXT,bd=0,padx=14,pady=10).place(x=20,y=490)
tk.Button(qrbox,text='Minimizar pra bandeja ↓',command=lambda:esconder(),bg='#263241',fg=TXT,bd=0,padx=14,pady=10).place(x=170,y=440)

cards={}; frames={}
def card(x,y,titulo):
    f=tk.Frame(root,bg=CARD,width=240,height=118); f.place(x=x,y=y)
    tk.Label(f,text=titulo,font=('Segoe UI',11,'bold'),bg=CARD,fg=SUB).place(x=16,y=10)
    v=tk.Label(f,text='—',font=('Segoe UI',26,'bold'),bg=CARD,fg=TXT); v.place(x=16,y=36)
    d=tk.Label(f,text='',font=('Segoe UI',10),bg=CARD,fg=SUB,justify='left'); d.place(x=16,y=80)
    bar=tk.Canvas(f,width=208,height=12,bg='#263241',highlightthickness=0); bar.place(x=16,y=96)
    cards[titulo]=(v,d,bar); frames[titulo]=f
card(24,84,'CPU');card(280,84,'RAM');card(536,84,'GPU RX 560D')
card(24,212,'DISCO C');card(280,212,'REDE');card(536,212,'PC')
gf=tk.Frame(root,bg=CARD,width=496,height=118); gf.place(x=24,y=340)
tk.Label(gf,text='CPU - ULTIMOS 60 SEGUNDOS',font=('Segoe UI',11,'bold'),bg=CARD,fg=SUB).place(x=16,y=10)
graf=tk.Canvas(gf,width=464,height=72,bg=CARD,highlightthickness=0); graf.place(x=16,y=36)
pf=tk.Frame(root,bg=CARD,width=240,height=118); pf.place(x=536,y=340)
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
    root.after(1500,atualizar)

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
ficha=tk.Frame(root,bg=CARD,width=752,height=150);ficha.place(x=24,y=468)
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

# ---- CONFIGURACOES ----
def aplicar_sensores():
    mapa={'CPU':'CPU','RAM':'RAM','GPU':'GPU RX 560D','DISCO':'DISCO C','REDE':'REDE'}
    for nome,titulo in mapa.items():
        if titulo in frames:
            if CFG['sensores'].get(nome,1): frames[titulo].place_configure()
            else: frames[titulo].place_forget()
    if CFG['sensores'].get('PROCESSOS',1): pf.place_configure()
    else: pf.place_forget()
def abrir_config():
    win=tk.Toplevel(root); win.title('Configurações - MonitorPC'); win.geometry('520x760'); win.configure(bg=BG); win.transient(root)
    tk.Label(win,text='⚙️ Configurações',font=('Segoe UI',20,'bold'),bg=BG,fg=TXT).place(x=24,y=18)
    tk.Label(win,text='TEMA',font=('Segoe UI',12,'bold'),bg=BG,fg=RED).place(x=24,y=70)
    tema=tk.StringVar(value=CFG.get('tema','Escuro'))
    for i,nome in enumerate(TEMAS):
        tk.Radiobutton(win,text=nome,variable=tema,value=nome,bg=BG,fg=TXT,selectcolor=CARD,activebackground=BG,activeforeground=TXT,font=('Segoe UI',11)).place(x=24+(i%2)*220,y=100+(i//2)*34)
    tk.Label(win,text='SENSORES',font=('Segoe UI',12,'bold'),bg=BG,fg=RED).place(x=24,y=185)
    vars_s={}
    for i,nome in enumerate(['CPU','RAM','GPU','DISCO','REDE','PROCESSOS']):
        v=tk.IntVar(value=CFG['sensores'].get(nome,1)); vars_s[nome]=v
        tk.Checkbutton(win,text=nome,variable=v,bg=BG,fg=TXT,selectcolor=CARD,activebackground=BG,activeforeground=TXT,font=('Segoe UI',11)).place(x=24+(i%2)*220,y=215+(i//2)*34)
    tk.Label(win,text='CONTROLE DE ACESSO',font=('Segoe UI',12,'bold'),bg=BG,fg=RED).place(x=24,y=330)
    ac=CFG.setdefault('acesso',{'pin':'','celular':1,'energia':1})
    v_cel=tk.IntVar(value=ac.get('celular',1)); v_ene=tk.IntVar(value=ac.get('energia',1))
    tk.Checkbutton(win,text='Permitir acesso pelo celular',variable=v_cel,bg=BG,fg=TXT,selectcolor=CARD,activebackground=BG,activeforeground=TXT,font=('Segoe UI',11)).place(x=24,y=360)
    tk.Checkbutton(win,text='Permitir hibernar/desligar pelo celular',variable=v_ene,bg=BG,fg=TXT,selectcolor=CARD,activebackground=BG,activeforeground=TXT,font=('Segoe UI',11)).place(x=24,y=390)
    tk.Label(win,text='PIN de acesso (vazio = sem PIN):',bg=BG,fg=TXT,font=('Segoe UI',11)).place(x=24,y=425)
    pin_entry=tk.Entry(win,show='•',font=('Segoe UI',14),width=12); pin_entry.insert(0,ac.get('pin','')); pin_entry.place(x=280,y=422)
    tk.Label(win,text='INFORMAÇÕES DA BIOS',font=('Segoe UI',12,'bold'),bg=BG,fg=RED).place(x=24,y=465)
    bios_txt=tk.Label(win,text='Lendo BIOS e placa-mãe...',font=('Consolas',10),bg=CARD,fg=TXT,justify='left',anchor='nw',width=58,height=8)
    bios_txt.place(x=24,y=495)
    def carregar_bios():
        try:
            import hardware; dados=hardware.bios_info()
        except Exception as e: dados='Erro ao ler BIOS: '+str(e)
        win.after(0,lambda:bios_txt.config(text=dados))
    threading.Thread(target=carregar_bios,daemon=True).start()
    def salvar():
        CFG['tema']=tema.get(); CFG['sensores']={k:v.get() for k,v in vars_s.items()}; CFG['acesso']={'pin':pin_entry.get().strip(),'celular':v_cel.get(),'energia':v_ene.get()}
        json.dump(CFG,open('config.json','w'),indent=2)
        aplicar_sensores()
        from tkinter import messagebox
        messagebox.showinfo('Configurações','Salvo! Os sensores já foram aplicados.\nO tema novo entra quando reabrir o MonitorPC.',parent=win)
        win.destroy()
    tk.Button(win,text='💾 Salvar configurações',command=salvar,bg=RED,fg='#fff',bd=0,padx=18,pady=12,font=('Segoe UI',11,'bold')).place(x=24,y=680)
tk.Button(root,text='⚙️ Configurações',command=abrir_config,bg=CARD,fg=TXT,bd=0,padx=14,pady=9,font=('Segoe UI',11,'bold')).place(x=900,y=16)
aplicar_sensores()
root.mainloop()
