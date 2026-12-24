[Setup]
AppId={{A4A7B1F8-4E1A-4E23-9E9A-0B6D2B9E0F21}
AppName=ZERO HELP
AppVersion=0.3.0
DefaultDirName={autopf}\ZERO HELP
DefaultGroupName=ZERO HELP
OutputDir=..\..\dist
OutputBaseFilename=ZERO-HELP-Setup-0.3.0
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "..\..\dist\ZeroHelp\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\ZERO HELP"; Filename: "{app}\ZeroHelp.exe"
Name: "{autodesktop}\ZERO HELP"; Filename: "{app}\ZeroHelp.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительные ярлыки:"
