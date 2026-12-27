
import subprocess,json,psutil
def ps(cmd):
 try:
  r=subprocess.run(['powershell','-NoProfile','-Command',cmd],capture_output=True,text=True,timeout=20,creationflags=0x08000000)
  return json.loads(r.stdout) if r.stdout.strip() else None
 except:return None
def lista(x):return x if isinstance(x,list) else ([x] if x else [])
def info():
 linhas=[]
 cpu=ps("Get-CimInstance Win32_Processor | Select Name,NumberOfCores,NumberOfLogicalProcessors,MaxClockSpeed | ConvertTo-Json")
 for c in lista(cpu):linhas.append(f"CPU: {c.get('Name','?').strip()}  |  {c.get('NumberOfCores')} nucleos / {c.get('NumberOfLogicalProcessors')} threads")
 gpu=ps("Get-CimInstance Win32_VideoController | Select Name,DriverVersion | ConvertTo-Json")
 for g in lista(gpu):linhas.append(f"GPU: {g.get('Name','?')}  |  driver {g.get('DriverVersion','?')}")
 mem=lista(ps("Get-CimInstance Win32_PhysicalMemory | Select Capacity,Speed,Manufacturer | ConvertTo-Json"))
 arr=lista(ps("Get-CimInstance Win32_PhysicalMemoryArray | Select MemoryDevices | ConvertTo-Json"))
 slots=arr[0].get('MemoryDevices','?') if arr else '?'
 total=sum(int(m.get('Capacity') or 0) for m in mem)/1024**3
 detalhes=' + '.join(f"{int(m.get('Capacity') or 0)/1024**3:.0f}GB {m.get('Speed','?')}MHz" for m in mem)
 linhas.append(f"MEMORIA: {len(mem)} pente(s) de {slots} slots  |  {detalhes}  |  total {total:.0f}GB")
 for part in psutil.disk_partitions():
  try:
   u=psutil.disk_usage(part.mountpoint)
   linhas.append(f"DISCO {part.device}  {u.percent:.0f}% usado  |  {u.free/1024**3:.1f}GB livres de {u.total/1024**3:.0f}GB")
  except:pass
 for nome,st in psutil.net_if_stats().items():
  if st.isup and st.speed:
   linhas.append(f"REDE: {nome}  |  link habilitado a {st.speed} Mbps ({'1 Gbps' if st.speed>=1000 else str(st.speed)+' Mbps'})")
 return '\n'.join(linhas) or 'Nao consegui ler o hardware'

def bios_info():
 linhas=[]
 bios=lista(ps("Get-CimInstance Win32_BIOS | Select Manufacturer,SMBIOSBIOSVersion,ReleaseDate | ConvertTo-Json"))
 for b in bios:
  data=str(b.get('ReleaseDate',''))[:10]
  linhas.append(f"BIOS: {b.get('Manufacturer','?')}")
  linhas.append(f"Versao: {b.get('SMBIOSBIOSVersion','?')}")
  linhas.append(f"Data: {data}")
 placa=lista(ps("Get-CimInstance Win32_BaseBoard | Select Manufacturer,Product | ConvertTo-Json"))
 for p in placa: linhas.append(f"Placa-mae: {p.get('Manufacturer','?')} {p.get('Product','?')}")
 pc=lista(ps("Get-CimInstance Win32_ComputerSystem | Select Manufacturer,Model | ConvertTo-Json"))
 for c in pc: linhas.append(f"Computador: {c.get('Manufacturer','?')} {c.get('Model','?')}")
 return '\n'.join(linhas) or 'Nao consegui ler a BIOS'
