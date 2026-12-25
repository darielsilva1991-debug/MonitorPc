
# Sistema de atualizacao automatica do MonitorPC
# Fluxo: app le versao.json local -> busca versao.json no servidor ->
# se houver versao nova, baixa o zip, extrai numa pasta temporaria,
# cria um .bat que troca os arquivos com o app fechado e reabre.
import json, os, sys, zipfile, urllib.request, pathlib, subprocess, shutil
BASE=pathlib.Path(__file__).parent
def versao_local():
    try: return json.loads((BASE/'versao.json').read_text())
    except: return {"versao":"0.0","url_atualizacao":""}
def verificar():
    cfg=versao_local(); url=cfg.get('url_atualizacao','').strip()
    if not url: return None,'Servidor de atualizacao ainda nao configurado'
    urls=[url,url.replace('/principal/','/main/'),url.replace('/main/','/principal/')]
    novo=None; erro=None
    for u in dict.fromkeys(urls):
        try:
            with urllib.request.urlopen(u,timeout=10) as r: novo=json.loads(r.read()); break
        except Exception as e: erro=e
    if novo is None: return None,f'Nao consegui falar com o servidor: {erro}'
    if novo.get('versao','')>cfg.get('versao',''): return novo,f"Versao {novo['versao']} disponivel: {novo.get('notas','')}"
    return None,'Voce ja esta na versao mais nova ('+cfg.get('versao','?')+')'
def baixar_e_instalar(novo):
    zip_url=novo['zip']; tmp=BASE/'_update'; tmp.mkdir(exist_ok=True)
    destino=tmp/'update.zip'
    for u in dict.fromkeys([zip_url,zip_url.replace('principal','main'),zip_url.replace('/main','/principal')]):
        try: urllib.request.urlretrieve(u,destino); break
        except: continue
    with zipfile.ZipFile(destino) as z: z.extractall(tmp/'novo')
    # acha a pasta com app_pc.py dentro do zip
    origem=next((p.parent for p in (tmp/'novo').rglob('app_pc.py')),tmp/'novo')
    bat=BASE/'_aplicar_update.bat'
    bat.write_text('@echo off\r\ntimeout /t 2 >nul\r\nxcopy /E /Y "'+str(origem)+'\\*" "'+str(BASE)+'\\"\r\nstart "" pythonw "'+str(BASE/'app_pc.py')+'"\r\ndel "%~f0"\r\n')
    subprocess.Popen(['cmd','/c',str(bat)],creationflags=0x08000000)
    return 'Atualizacao baixada. O app vai fechar, trocar os arquivos e reabrir sozinho.'
if __name__=='__main__':
    novo,msg=verificar(); print(msg)
    if novo: print(baixar_e_instalar(novo))
