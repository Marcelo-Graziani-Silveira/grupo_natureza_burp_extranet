@echo off
REM Script para executar o extrator omni_quality
cd /d "D:\GrupoNatureza\Automação\burp_extranet\src"
set PYTHONPATH=D:\GrupoNatureza\Automação\burp_extranet\src
"D:\GrupoNatureza\Automação\burp_extranet\.venv\Scripts\python.exe" -m bots.omni_quality.extract

REM Log do resultado
if %ERRORLEVEL% EQU 0 (
    echo [%date% %time%] Extract executado com sucesso >> "D:\GrupoNatureza\Automação\burp_extranet\logs\extract_log.txt"
) else (
    echo [%date% %time%] Erro na execução do extract - Codigo: %ERRORLEVEL% >> "D:\GrupoNatureza\Automação\burp_extranet\logs\extract_log.txt"
)

