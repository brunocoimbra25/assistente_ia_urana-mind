$ErrorActionPreference = 'Stop'

$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location $projectRoot

$venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (Test-Path $venvPython) {
    $python = $venvPython
} else {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCommand) {
        throw 'Python não foi encontrado. Instale o Python 3.11 ou mais recente e siga a preparação em assistente\COMO_RODAR.md.'
    }
    $python = $pythonCommand.Source
    Write-Host 'Ambiente virtual não encontrado; usando o Python disponível no sistema.' -ForegroundColor Yellow
}

& $python -c 'import fastapi, uvicorn, chromadb, pypdf, openpyxl, multipart, dotenv' 2>$null
if ($LASTEXITCODE -ne 0) {
    throw 'Faltam dependências do backend. Siga as etapas 1 e 2 de assistente\COMO_RODAR.md e execute este script novamente.'
}

$url = 'http://127.0.0.1:8000'
$listener = Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue
if ($listener) {
    try {
        $health = Invoke-RestMethod "$url/health" -TimeoutSec 3
    } catch {
        throw 'A porta 8000 já está ocupada por outro processo. Feche-o ou libere a porta antes de iniciar o site.'
    }
    if ($health.status -ne 'ok') {
        throw 'A porta 8000 responde, mas não parece ser o backend Urana Mind. Feche o processo que a ocupa antes de iniciar o site.'
    }
    Write-Host "O site já está ativo: $url" -ForegroundColor Green
    Write-Host 'Mantenha o processo que iniciou o servidor aberto.'
    exit 0
}

Write-Host "Iniciando Urana Mind em $url" -ForegroundColor Cyan
Write-Host 'Mantenha esta janela aberta enquanto usar o site. Pressione Ctrl+C para encerrar.'
Write-Host 'O Ollama é necessário para gerar respostas; se estiver parado, a página ainda abre, mas o chat pode não responder.' -ForegroundColor Yellow
& $python -m uvicorn assistente.backend.app:app --host 127.0.0.1 --port 8000
