# Script para executar o bot omni_quality
# Uso: .\run_omni_quality.ps1 [extract|transform|load]

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("extract", "transform", "load")]
    [string]$Action,
    
    [string]$StartDate = "",
    [string]$EndDate = ""
)

# Configurar variáveis de ambiente
$PROJECT_ROOT = Split-Path -Parent $MyInvocation.MyCommand.Path
$SRC_DIR = Join-Path $PROJECT_ROOT "src"
$PYTHON_EXE = "D:\GrupoNatureza\Automação\etl_natureza_git\.venv\Scripts\python.exe"

# Definir PYTHONPATH
$env:PYTHONPATH = $SRC_DIR

# Mudar para o diretório src
Set-Location $SRC_DIR

try {
    switch ($Action) {
        "extract" {
            if ($StartDate -and $EndDate) {
                Write-Host "Executando extract com datas: $StartDate - $EndDate"
                & $PYTHON_EXE -m bots.omni_quality.extract $StartDate $EndDate
            } else {
                Write-Host "Executando extract com dados de hoje"
                & $PYTHON_EXE -m bots.omni_quality.extract
            }
        }
        "transform" {
            Write-Host "Executando transform"
            & $PYTHON_EXE -m bots.omni_quality.transform
        }
        "load" {
            Write-Host "Executando load"
            & $PYTHON_EXE -m bots.omni_quality.load
        }
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Execução concluída com sucesso!" -ForegroundColor Green
    } else {
        Write-Host "❌ Erro na execução (código: $LASTEXITCODE)" -ForegroundColor Red
    }
} catch {
    Write-Host "❌ Erro: $($_.Exception.Message)" -ForegroundColor Red
} finally {
    # Voltar ao diretório original
    Set-Location $PROJECT_ROOT
}

