#define MyAppName "Yasna Planner"
#define MyAppVersion "0.1.0"
#define MyAppPublisher "Yasna Planner"
#define MyAppExeName "YasnaPlanner.exe"

[Setup]
AppId={{B1A34F17-8D4C-4D2B-9B9D-52C1E5A14F07}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Yasna Planner
DefaultGroupName={#MyAppName}
OutputDir=output
OutputBaseFilename=YasnaPlanner-Setup-Windows
Compression=lzma
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "dist\YasnaPlanner\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Yasna Planner"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Yasna Planner"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch Yasna Planner"; Flags: postinstall nowait skipifsilent
