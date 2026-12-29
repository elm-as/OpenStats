; OpenStats : installateur Windows (Inno Setup 6.6 ou plus récent).
; Les images viennent de frontend/scripts/build-brand.mjs.
; Compilation : python scripts/build_installer.py

#define MyAppName "OpenStats"
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0-rc.5"
#endif
#define MyAppPublisher "ElmasCore"
#define MyAppURL "https://openstats.elmas.solutions"
#define MyAppExeName "OpenStats Desktop.exe"
#define SourceDir "frontend\release\win-unpacked"

[Setup]
; Ne jamais changer AppId : il relie les mises à jour à l'installation existante.
AppId={{B58F7824-34DF-4B6A-91C7-C58F9A10DE24}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
VersionInfoDescription=Installation de {#MyAppName}
VersionInfoProductName={#MyAppName}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
OutputDir=frontend\release
OutputBaseFilename=OpenStats_Setup_v{#MyAppVersion}
SetupIconFile=frontend\electron\icon.ico
Compression=lzma2/max
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
CloseApplications=yes
RestartApplications=no

; Apparence : suit le thème clair ou sombre de Windows.
WizardStyle=modern dynamic windows11
WizardImageFile=installer\wizard-100.png,installer\wizard-150.png,installer\wizard-200.png
WizardSmallImageFile=installer\small-100.png,installer\small-150.png,installer\small-200.png
WizardImageFileDynamicDark=installer\wizard-100.png,installer\wizard-150.png,installer\wizard-200.png
WizardSmallImageFileDynamicDark=installer\small-100.png,installer\small-150.png,installer\small-200.png
WizardImageBackColor=#171b2b
WizardImageBackColorDynamicDark=#171b2b

; Parcours court : accueil, dossier (première installation seulement), options, installation.
DisableWelcomePage=no
DisableDirPage=auto
DisableProgramGroupPage=yes
DisableReadyPage=yes

[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
french.WelcomeLabel1=Bienvenue dans OpenStats
french.WelcomeLabel2=OpenStats va être installé sur cet ordinateur.%n%n•  Données : importer un fichier, vérifier chaque variable, nettoyer.%n%n•  Analyser : tests, régressions, ACP, séries temporelles, avec un verdict clair en tête de chaque résultat.%n%n•  Automatique : OpenStats enchaîne seul tests et modèles.%n%n•  Rapport : un document PDF ou Word prêt à rendre.%n%nVos données restent sur votre machine.
french.FinishedHeadingLabel=OpenStats est prêt
french.FinishedLabel=L’installation est terminée.%n%nPour commencer, ouvrez OpenStats et importez un fichier CSV, Excel ou Parquet.
french.ClickFinish=Cliquez sur Terminer pour fermer l’assistant.
english.WelcomeLabel1=Welcome to OpenStats
english.WelcomeLabel2=OpenStats will be installed on this computer.%n%n•  Data: import a file, check every variable, clean it.%n%n•  Analyze: tests, regressions, PCA, time series, each result led by a clear verdict.%n%n•  Automatic: OpenStats chains tests and models on its own.%n%n•  Report: a PDF or Word document ready to hand in.%n%nYour data stays on your machine.
english.FinishedHeadingLabel=OpenStats is ready
english.FinishedLabel=Setup is complete.%n%nTo get started, open OpenStats and import a CSV, Excel or Parquet file.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; Moteur de la version précédente, à effacer en entier : ses bibliothèques, mélangées
; aux nouvelles, empêchent OpenStats de démarrer. Les données sont dans %APPDATA%.
Type: filesandordirs; Name: "{app}\resources\openstats-backend"

; Raccourcis des versions précédentes, nommées « OpenStats Desktop ».
Type: files; Name: "{autoprograms}\OpenStats Desktop.lnk"
Type: files; Name: "{autodesktop}\OpenStats Desktop.lnk"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[Code]
// Un OpenStats encore ouvert verrouille ses fichiers : on l'arrête avant de copier.
procedure StopRunningOpenStats();
var
  ResultCode: Integer;
begin
  Exec('taskkill.exe', '/F /IM "OpenStats Desktop.exe" /T', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec('taskkill.exe', '/F /IM "openstats-backend.exe" /T', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
end;

function InitializeSetup(): Boolean;
begin
  StopRunningOpenStats();
  Result := True;
end;

function InitializeUninstall(): Boolean;
begin
  StopRunningOpenStats();
  Result := True;
end;
