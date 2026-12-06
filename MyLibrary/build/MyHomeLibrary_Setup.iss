#define MyAppName "My Home Library"
#define MyAppVersion "1.2.1"
#define MyAppExeName "MyHomeLibrary.exe"

[Setup]
AppId={{A1C7F57D-3D87-4B5D-9F61-1C0E82A1D921}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\MyHomeLibrary
DefaultGroupName={#MyAppName}
OutputDir=..\installer
OutputBaseFilename=MyHomeLibrary_Setup_1.2.1
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Files]
Source: "..\dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\My Home Library"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\My Home Library"; Filename: "{app}\{#MyAppExeName}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch My Home Library"; Flags: postinstall nowait skipifsilent
