@echo off
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Startup')+'\MonitorPC Link.lnk');$s.TargetPath='pythonw.exe';$s.Arguments='"%~dp0app_pc.py" --minimizado';$s.WorkingDirectory='%~dp0';$s.Save()"
echo Pronto! Liga com o Windows direto na bandeja, perto do relogio.
pause
