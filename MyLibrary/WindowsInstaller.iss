#define MyAppName "خانه کتاب | HomeLib"
#define MyAppVersion "1.2.2"
#define MyAppExeName "HomeLib.exe"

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
AppPublisher=HomeLib
DefaultDirName={localappdata}\Programs\HomeLib
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
OutputDir={#OutputDir}
OutputBaseFilename=HomeLib_Setup
SetupIconFile={#IconPath}
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
VersionInfoCompany=HomeLib
VersionInfoDescription=Personal Library Manager
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}

[Dirs]
Name: "{app}\data"; Flags: uninsneveruninstall

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Excludes: "data\library.db"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#SourceDir}\data\library.db"; DestDir: "{app}\data"; Flags: onlyifdoesntexist uninsneveruninstall

[Icons]
Name: "{autoprograms}\خانه کتاب"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\خانه کتاب"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "ایجاد میانبر روی دسکتاپ"; GroupDescription: "میانبرها:"; Flags: checkedonce

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "اجرای خانه کتاب | HomeLib"; Flags: postinstall skipifsilent
