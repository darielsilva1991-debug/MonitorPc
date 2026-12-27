
import json,secrets,socket,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlparse,parse_qs
try: import psutil
except: psutil=None
TOKEN=secrets.token_urlsafe(12); PORT=8765;
def acesso():
 try: return json.load(open('config.json')).get('acesso',{})
 except: return {}
last=None; lt=time.time(); hist=[]
def ip():
 s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
 try: s.connect(('8.8.8.8',80)); return s.getsockname()[0]
 except: return '127.0.0.1'
 finally: s.close()
def metrics():
 global last,lt
 now=time.time(); net=psutil.net_io_counters(); down=up=0
 if last:
  dt=max(now-lt,.1); down=(net.bytes_recv-last.bytes_recv)/dt/1024; up=(net.bytes_sent-last.bytes_sent)/dt/1024
 last,lt=net,now; ram=psutil.virtual_memory(); disk=psutil.disk_usage('C:\\'); cpu=psutil.cpu_percent()
 hist.append(cpu); hist[:]=hist[-40:]
 return dict(cpu=cpu,ram=ram.percent,ram_u=round(ram.used/1024**3,1),ram_t=round(ram.total/1024**3,1),disco=disk.percent,livre=round(disk.free/1024**3,1),down=round(down),up=round(up),hist=hist,ts=int(now*1000))
HTML=r"""<!doctype html><meta name=viewport content='width=device-width,initial-scale=1'><meta name=theme-color content='#0b0f14'><title>MonitorPC Link</title>
<style>body{font-family:Arial;background:#0b0f14;color:#fff;margin:16px}.card{background:#151d27;border-radius:16px;padding:16px;margin:12px 0}.bar{height:14px;background:#263241;border-radius:99px;overflow:hidden}.fill{height:100%;background:#ed1c24;width:0;transition:.3s}.big{font-size:28px;font-weight:bold}button{width:100%;padding:16px;border:0;border-radius:14px;background:#263241;color:#888;font-size:16px;margin:6px 0}canvas{width:100%;height:60px}</style>
<h1>MonitorPC <span style=color:#ed1c24>Link</span></h1><div id=st>Conectando na rede...</div><div id=ping></div>
<div class=card>CPU<div class=big id=cpu>—</div><canvas id=g width=600 height=120></canvas></div>
<div class=card>RAM<div class=big id=ram>—</div><div class=bar><div class=fill id=br></div></div></div>
<div class=card>GPU<div class=big>RX 560D</div>Sensor de uso/temp na próxima etapa</div>
<div class=card>Disco C<div class=big id=disco>—</div><div id=rede></div></div>
<button disabled>▶ Stream pro celular (Sunshine/Moonlight)</button><button disabled>🔴 Live OBS</button>
<p style=color:#aaa;font-size:13px>Dica: no Chrome toque em ⋮ → Adicionar à tela inicial. Vira um app.</p>
<script>const t=new URLSearchParams(location.search).get('t');const pin=new URLSearchParams(location.search).get('pin')||'';let fails=0;
function draw(h){let c=g.getContext('2d');c.clearRect(0,0,600,120);c.strokeStyle='#ed1c24';c.lineWidth=4;c.beginPath();h.forEach((v,i)=>{let x=i/(39)*600,y=115-v;i?c.lineTo(x,y):c.moveTo(x,y)});c.stroke()}
function connect(){let es=new EventSource('/events?t='+t+'&pin='+pin);
es.onmessage=e=>{fails=0;let d=JSON.parse(e.data);st.textContent='● Conectado ao PC';ping.textContent='Ping da rede: '+Math.max(1,Date.now()-d.ts)+' ms';
cpu.textContent=d.cpu.toFixed(0)+'%';draw(d.hist);ram.textContent=d.ram.toFixed(0)+'% • '+d.ram_u+'/'+d.ram_t+' GB';br.style.width=d.ram+'%';
disco.textContent=d.disco.toFixed(0)+'% • '+d.livre+' GB livres';rede.textContent='↓ '+d.down+' KB/s  ↑ '+d.up+' KB/s'};
es.onerror=()=>{es.close();fails++;st.textContent='● Wi-Fi caiu? Reconectando em '+Math.min(fails*2,10)+'s...';setTimeout(connect,Math.min(fails*2000,10000))}}
connect()</script>"""
class H(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  u=urlparse(self.path);q=parse_qs(u.query)
  if q.get('t',[''])[0]!=TOKEN: self.send_response(401);self.end_headers();self.wfile.write(b'Escaneie o QR Code no PC');return
  ac=acesso()
  if not ac.get('celular',1): self.send_response(403);self.end_headers();self.wfile.write('Acesso pelo celular desligado nas Configuracoes do MonitorPC'.encode());return
  pin=str(ac.get('pin','') or '')
  if pin and q.get('pin',[''])[0]!=pin:
   self.send_response(401);self.send_header('Content-Type','text/html;charset=utf-8');self.end_headers()
   self.wfile.write(b"<meta name=viewport content='width=device-width,initial-scale=1'><body style='font-family:Arial;background:#0b0f14;color:#fff;text-align:center;padding:40px'><h2>MonitorPC</h2><p>Digite o PIN de acesso</p><input id=p type=password inputmode=numeric style='font-size:24px;padding:12px;width:160px;text-align:center;border-radius:12px;border:0'><br><br><button onclick=entrar() style='padding:14px 30px;font-size:18px;border:0;border-radius:12px;background:#ed1c24;color:#fff'>Entrar</button><script>function entrar(){let u=new URL(location);u.searchParams.set('pin',p.value);location=u}</script>");return
  if u.path=='/acao' and not ac.get('energia',1): self.send_response(403);self.end_headers();self.wfile.write('Comandos de energia desligados nas Configuracoes'.encode());return
  if u.path=='/events':
   self.send_response(200);self.send_header('Content-Type','text/event-stream');self.send_header('Cache-Control','no-cache');self.end_headers()
   try:
    while True: self.wfile.write(f"data: {json.dumps(metrics())}\n\n".encode());self.wfile.flush();time.sleep(1)
   except: pass
  else:
   self.send_response(200);self.send_header('Content-Type','text/html;charset=utf-8');self.end_headers();self.wfile.write(HTML.encode())
if __name__=='__main__':
 url=f'http://{ip()}:{PORT}/?t={TOKEN}';print('\nMonitorPC V0.2 - REDE LOCAL');print('Moto G60 no mesmo Wi-Fi, escaneie ou abra:\n',url)
 try:
  import qrcode;qr=qrcode.QRCode(border=1);qr.add_data(url);qr.print_ascii(invert=True)
 except: print('pip install qrcode para QR no terminal')
 print('Ctrl+C para parar');ThreadingHTTPServer(('0.0.0.0',PORT),H).serve_forever()
