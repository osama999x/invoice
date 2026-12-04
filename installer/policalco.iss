; Inno Setup script. Install Inno Setup 6, then compile this file.
; It wraps the PyInstaller folder into one Setup.exe.

#define AppName "POLICALCO Invoice Organization"
#define AppExe "POLICALCO Invoice Organization.exe"
#define SourceDir "..\dist\POLICALCO Invoice Organization"

[Setup]
AppId={{A7B1C2E4-91D0-4E5A-8C11-6F0A1B2C3D4E}
AppName={#AppName}
AppVersion=1.0.0
DefaultDirName={autopf}\POLICALCO Invoice Organization
DefaultGroupName=POLICALCO
OutputDir=..\dist
OutputBaseFilename=POLICALCO-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\{#AppExe}

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\license.json.example"; DestDir: "{app}"; DestName: "license.json"; Flags: onlyifdoesntexist

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"

[Run]
Filename: "{app}\{#AppExe}"; Description: "Open POLICALÇO Invoice Organization"; Flags: nowait postinstall skipifsilent
