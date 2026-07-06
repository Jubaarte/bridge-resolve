@echo off
echo ================================================
echo   Bridge Resolve - Build Simplificado
echo   (PyInstaller + NSIS Installer)
echo ================================================
echo.

REM Verificar Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERRO: Python nao encontrado!
    echo Instale em: https://www.python.org/downloads/
    echo (Marque "Add Python to PATH")
    pause
    exit /b 1
)

echo [1/3] Instalando PyInstaller...
pip install pyinstaller pillow -q
if %errorlevel% neq 0 (
    echo ERRO ao instalar PyInstaller
    pause
    exit /b 1
)

echo [2/3] Gerando BridgeResolve.exe...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
pyinstaller resolve_asset_bridge.spec --noconfirm >nul
if not exist "dist\BridgeResolve.exe" (
    echo ERRO ao gerar executavel
    pause
    exit /b 1
)

echo [3/3] Criando instalador NSIS...
echo.
echo Para criar BridgeResolve-Setup.exe, voce precisa de NSIS instalado.
echo Instale em: https://nsis.sourceforge.io/Download
echo.
echo Depois, faça um de:
echo   A) Clique direito em installer.nsi ^> "Compile NSIS Script"
echo   B) Rode: makensis installer.nsi
echo.
echo Os arquivos estao prontos em: dist\
echo.
pause

