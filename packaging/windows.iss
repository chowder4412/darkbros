#ifndef AppVersion
  #error Pass /DAppVersion=<version> to ISCC.
#endif

[Setup]
AppId=Supabros.Darkbros
AppName=Darkbros
AppVersion={#AppVersion}
AppPublisher=Supabros
DefaultDirName={localappdata}\Programs\Darkbros
DefaultGroupName=Darkbros
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\LICENSE.txt
OutputDir=..\dist
OutputBaseFilename=Darkbros-{#AppVersion}-windows-x64-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\darkbros.exe

[Files]
Source: "..\build\windows\darkbros\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Icons]
Name: "{group}\Darkbros"; Filename: "{app}\darkbros.exe"; WorkingDir: "{userdocs}"
Name: "{autodesktop}\Darkbros"; Filename: "{app}\darkbros.exe"; WorkingDir: "{userdocs}"; Tasks: desktopicon
