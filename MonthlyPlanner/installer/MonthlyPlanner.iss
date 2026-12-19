#define MyAppName "برنامه‌ریز ماهانه"
#define MyAppVersion "1.0.1"
#define MyAppPublisher "MonthlyPlanner"
#define MyAppExeName "MonthlyPlanner.exe"

[Setup]
AppId={{A7F2B319-6C4D-4D65-9F27-82B9E6C14011}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf64}\MonthlyPlanner
DefaultGroupName={#MyAppName}
OutputDir=Output
OutputBaseFilename=MonthlyPlanner-Setup-Windows7
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
MinVersion=6.1sp1
UninstallDisplayIcon={app}\{#MyAppExeName}
PrivilegesRequired=admin
DisableProgramGroupPage=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "ایجاد میان‌بر روی دسکتاپ"; GroupDescription: "میان‌برها:"; Flags: unchecked

[Files]
Source: "..\dist\MonthlyPlanner\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "اجرای برنامه‌ریز ماهانه"; Flags: postinstall nowait skipifsilent
