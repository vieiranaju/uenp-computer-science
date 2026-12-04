@echo off
echo ============================================
echo  Compilando RMI-Sort...
echo ============================================

if not exist "..\bin" mkdir "..\bin"

javac -d ..\bin SortService.java SortServiceImpl.java Server.java Client.java

if %ERRORLEVEL% == 0 (
    echo.
    echo [OK] Compilacao concluida com sucesso!
    echo      Arquivos .class gerados em: ..\bin\
) else (
    echo.
    echo [ERRO] Falha na compilacao.
)

pause
