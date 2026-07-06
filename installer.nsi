; Bridge Resolve - Installer NSIS
; Uso: Instale NSIS (https://nsis.sourceforge.io)
; Coloque este arquivo na mesma pasta do BridgeResolve.exe
; Clique direito > Compile NSIS Script

!include "MUI2.nsh"
!include "x64.nsh"

; Configurações
Name "Bridge Resolve"
OutFile "BridgeResolve-Setup.exe"
InstallDir "$PROGRAMFILES\Bridge Resolve"
ShowInstDetails show
ShowUninstDetails show

; UI
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Portuguese"

; Instalação
Section "Bridge Resolve"
  SetOutPath "$INSTDIR"
  
  ; Copiar executável
  File "BridgeResolve.exe"
  File "icon.ico"
  
  ; Criar uninstaller
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  
  ; Entrada no Add/Remove Programs
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\BridgeResolve" \
    "DisplayName" "Bridge Resolve - a Jubart solution"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\BridgeResolve" \
    "UninstallString" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\BridgeResolve" \
    "DisplayIcon" "$INSTDIR\icon.ico"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\BridgeResolve" \
    "Publisher" "Jubart"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\BridgeResolve" \
    "HelpLink" "https://github.com/jubart/bridge-resolve"
  
  ; Atalho no menu Iniciar
  CreateDirectory "$SMPROGRAMS\Bridge Resolve"
  CreateShortCut "$SMPROGRAMS\Bridge Resolve\Bridge Resolve.lnk" "$INSTDIR\BridgeResolve.exe" "" "$INSTDIR\icon.ico"
  CreateShortCut "$SMPROGRAMS\Bridge Resolve\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  
  ; Atalho na área de trabalho (opcional)
  CreateShortCut "$DESKTOP\Bridge Resolve.lnk" "$INSTDIR\BridgeResolve.exe" "" "$INSTDIR\icon.ico"
SectionEnd

; Desinstalação
Section "Uninstall"
  Delete "$INSTDIR\BridgeResolve.exe"
  Delete "$INSTDIR\icon.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  
  Delete "$SMPROGRAMS\Bridge Resolve\Bridge Resolve.lnk"
  Delete "$SMPROGRAMS\Bridge Resolve\Uninstall.lnk"
  RMDir "$SMPROGRAMS\Bridge Resolve"
  
  Delete "$DESKTOP\Bridge Resolve.lnk"
  
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\BridgeResolve"
SectionEnd
