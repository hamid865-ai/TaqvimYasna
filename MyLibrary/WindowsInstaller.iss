#define MyAppName "کتابخانه شخصی من"
#define MyAppVersion "1.0.0"
#define MyAppExeName "MyHomeLibrary.exe"

#ifndef SourceDir
  #error "SourceDir was not supplied by the build workflow."
#endif
#ifndef IconPath
  #error "IconPath was not supplied by the build workflow."
#endif
#ifndef OutputDir
  #error "OutputDir was not supplied by the build workflow."
#endif

[Setup]
AppId={{A28E7A61-1B34-4A1A-9C51-7A19C4D8A210}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=My Home Library
DefaultDirName={localappdata}\Programs\MyHomeLibrary
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
OutputDir={#OutputDir}
OutputBaseFilename=MyHomeLibrary_Setup
SetupIconFile={#IconPath}
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
VersionInfoCompany=My Home Library
VersionInfoDescription=Personal Library Manager
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

[Dirs]
Name: "{app}\data"; Flags: uninsneveruninstall

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Excludes: "data\library.db"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#SourceDir}\data\library.db"; DestDir: "{app}\data"; Flags: onlyifdoesntexist uninsneveruninstall

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "ایجاد میانبر روی دسکتاپ"; GroupDescription: "میانبرها:"; Flags: checkedonce

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "اجرای کتابخانه شخصی من"; Flags: postinstall skipifsilent
