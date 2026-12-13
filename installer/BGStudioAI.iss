[Setup]
AppId=SkillToStartup.BGStudioAI
AppName=BG Studio AI
AppVersion=1.0.0
AppPublisher=Skill to Startup
DefaultDirName=D:\BG_Studio_AI_Installed
DefaultGroupName=BG Studio AI
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=D:\My python Projects\BG_Studio_AI\dist\Installer
OutputBaseFilename=BGStudioAI_Setup_1.0.0
UninstallDisplayIcon={app}\BGStudioAI.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "D:\My python Projects\BG_Studio_AI\dist\BGStudioAI\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\BG Studio AI"; Filename: "{app}\BGStudioAI.exe"
Name: "{autodesktop}\BG Studio AI"; Filename: "{app}\BGStudioAI.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\BGStudioAI.exe"; Description: "Launch BG Studio AI"; Flags: nowait postinstall skipifsilent
