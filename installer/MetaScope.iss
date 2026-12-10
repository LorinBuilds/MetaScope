#define AppVersion "1.0.0"

#define AppName "MetaScope"
#define AppPublisher "MetaScope"
#define AppExeName "MetaScope.exe"

[Setup]

AppId={{B1A2F8C7-5E42-4D9A-9D53-7A2C91F6E8B4}

AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}

AppPublisher={#AppPublisher}

DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}

DisableProgramGroupPage=yes

; Installer output goes to the dist folder
OutputDir=..\dist
OutputBaseFilename=MetaScope-Setup-{#AppVersion}-x64

SetupIconFile=..\assets\icons\MetaScope_App_Icon_1024.ico

UninstallDisplayIcon={app}\{#AppExeName}

ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64

PrivilegesRequired=admin

Compression=lzma2
SolidCompression=yes

WizardStyle=modern

Uninstallable=yes

CloseApplications=yes
RestartApplications=no

VersionInfoCompany={#AppPublisher}
VersionInfoDescription=MetaScope Setup
VersionInfoProductName={#AppName}
VersionInfoProductVersion={#AppVersion}


[Languages]

Name: "english"; MessagesFile: "compiler:Default.isl"


[Tasks]

Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: checkedonce


[Files]

Source: "..\dist\MetaScope.exe"; DestDir: "{app}"; Flags: ignoreversion


[Icons]

Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"

Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon


[Run]

Filename: "{app}\{#AppExeName}"; Description: "Launch MetaScope"; Flags: nowait postinstall skipifsilent
