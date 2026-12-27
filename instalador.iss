
#define MyAppName "MonitorPC"
#define MyAppVersion "1.3"
[Setup]
AppId={{8F3A2B10-MONITORPC-2026}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\MonitorPC
DefaultGroupName=MonitorPC
DisableProgramGroupPage=yes
LicenseFile=termos.txt
OutputDir=saida
OutputBaseFilename=MonitorPC-Setup
SetupIconFile=icone.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na Area de Trabalho"; GroupDescription: "Atalhos:"
Name: "autostart"; Description: "Iniciar com o Windows, minimizado perto do relogio"; GroupDescription: "Inicializacao:"
[Files]
Source: "dist\MonitorPC\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "logo.png"; DestDir: "{app}"; Flags: ignoreversion
Source: "icone.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "versao.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "atualizacao.json"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\MonitorPC"; Filename: "{app}\MonitorPC.exe"
Name: "{autodesktop}\MonitorPC"; Filename: "{app}\MonitorPC.exe"; Tasks: desktopicon
Name: "{userstartup}\MonitorPC"; Filename: "{app}\MonitorPC.exe"; Parameters: "--minimizado"; Tasks: autostart
[Run]
Filename: "{app}\MonitorPC.exe"; Description: "Abrir o MonitorPC agora"; Flags: nowait postinstall skipifsilent
