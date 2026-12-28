; (2.12) ملف التثبيت: مجلد البرنامج (أسرع فتحاً من الملف الواحد) مع اختصاراتٍ باسمٍ عام — للعميل وللمدير، لكلٍّ مجلده واسمه.
; يُبنى من build_exe.py ‎--onedir --installer (ويمرّر AppVersion وAppSrc وAppExe وOutDir وOutName وAppGuid وAppTitle وAppFolder وAppKind).
; التثبيت للمستخدم وحده (بلا صلاحيات مدير)، والبيانات في %LOCALAPPDATA%\JadeiteERP لا تُمسّ بالتثبيت ولا بإزالته.
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{{#AppGuid}}
AppName={#AppTitle}
AppVersion={#AppVersion}
AppVerName={#AppTitle} {#AppVersion}
AppPublisher=نظام المصنع
VersionInfoVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\{#AppFolder}
DefaultGroupName={#AppTitle}
DisableProgramGroupPage=yes
DisableDirPage=yes
ShowLanguageDialog=no
PrivilegesRequired=lowest
OutputDir={#OutDir}
OutputBaseFilename={#OutName}
SetupIconFile=jadeite.ico
UninstallDisplayIcon={app}\{#AppFolder}.exe
UninstallDisplayName={#AppTitle}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

; واجهة التثبيت بالعربية متى حملها Inno Setup
#if FileExists(AddBackslash(CompilerPath) + "Languages\Arabic.isl")
[Languages]
Name: "ar"; MessagesFile: "compiler:Languages\Arabic.isl"
#else
  #pragma message "ARABIC-ISL-MISSING"
#endif

[InstallDelete]
; مكتبات الإصدار السابق تُحذف قبل نسخ الجديد — لا يختلط إصداران
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "{#AppSrc}\{#AppExe}"; DestDir: "{app}"; DestName: "{#AppFolder}.exe"; Flags: ignoreversion
Source: "{#AppSrc}\*"; Excludes: "{#AppExe}"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppTitle}"; Filename: "{app}\{#AppFolder}.exe"
Name: "{autodesktop}\{#AppTitle}"; Filename: "{app}\{#AppFolder}.exe"

[Run]
Filename: "{app}\{#AppFolder}.exe"; Description: "{cm:LaunchProgram,{#AppTitle}}"; Flags: nowait postinstall skipifsilent

#if AppKind == "admin"
[Code]
// مفتاح المدير يُقرأ من مجلد البيانات أو من جانب البرنامج. من كان ملفه بجانب برنامجه القديم (سطح المكتب أو التنزيلات أو
// المستندات أو مجلدٍ داخلها) يُنسخ إلى مجلد البيانات على الجهاز نفسه، فلا يفقده برنامجه بعد التثبيت. لا يُستبدل مفتاحٌ محفوظ.
function KeyIn(const Dir: String): String;
var
  Rec: TFindRec;
begin
  Result := '';
  if FileExists(Dir + '\admin_secret.key') then
    Result := Dir + '\admin_secret.key'
  else if FindFirst(Dir + '\*', Rec) then
  try
    repeat
      if (Rec.Attributes and FILE_ATTRIBUTE_DIRECTORY <> 0) and (Rec.Name <> '.') and (Rec.Name <> '..')
         and FileExists(Dir + '\' + Rec.Name + '\admin_secret.key') then
        Result := Dir + '\' + Rec.Name + '\admin_secret.key';
    until (Result <> '') or not FindNext(Rec);
  finally
    FindClose(Rec);
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Target, Found: String;
begin
  if CurStep <> ssPostInstall then exit;
  Target := ExpandConstant('{localappdata}\JadeiteERP');
  if FileExists(Target + '\admin_secret.key') then exit;
  Found := KeyIn(ExpandConstant('{src}'));
  if Found = '' then Found := KeyIn(ExpandConstant('{userdesktop}'));
  if Found = '' then Found := KeyIn(ExpandConstant('{%USERPROFILE}\Downloads'));
  if Found = '' then Found := KeyIn(ExpandConstant('{userdocs}'));
  if (Found <> '') and ForceDirectories(Target) then
    CopyFile(Found, Target + '\admin_secret.key', True);
end;
#endif
