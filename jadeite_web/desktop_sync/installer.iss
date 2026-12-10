; (2.12) ملف تثبيت نسخة العميل: مجلد البرنامج (أسرع فتحاً من الملف الواحد) مع اختصاراتٍ باسمٍ عام.
; يُبنى من build_exe.py ‎--onedir --installer (ويمرّر AppVersion وAppSrc وAppExe وOutDir وOutName).
; التثبيت للمستخدم وحده (بلا صلاحيات مدير)، والبيانات في %LOCALAPPDATA%\JadeiteERP لا تُمسّ بالتثبيت ولا بإزالته.
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef OutName
  #define OutName "Factory-Client-Setup"
#endif

[Setup]
AppId={{8E4A1D2B-5C77-4E0B-9F1A-6B2D3C4E5F60}
AppName=نظام المصنع
AppVersion={#AppVersion}
AppVerName=نظام المصنع {#AppVersion}
AppPublisher=نظام المصنع
DefaultDirName={localappdata}\Programs\FactorySystem
DefaultGroupName=نظام المصنع
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=lowest
OutputDir={#OutDir}
OutputBaseFilename={#OutName}
SetupIconFile=jadeite.ico
UninstallDisplayIcon={app}\FactorySystem.exe
UninstallDisplayName=نظام المصنع
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "اختصار على سطح المكتب"; Flags: checkedonce

[InstallDelete]
; مكتبات الإصدار السابق تُحذف قبل نسخ الجديد — لا يختلط إصداران
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#AppSrc}\{#AppExe}"; DestDir: "{app}"; DestName: "FactorySystem.exe"; Flags: ignoreversion
Source: "{#AppSrc}\*"; Excludes: "{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\نظام المصنع"; Filename: "{app}\FactorySystem.exe"
Name: "{autodesktop}\نظام المصنع"; Filename: "{app}\FactorySystem.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\FactorySystem.exe"; Description: "تشغيل البرنامج الآن"; Flags: nowait postinstall skipifsilent
