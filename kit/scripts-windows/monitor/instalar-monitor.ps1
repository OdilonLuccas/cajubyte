# Cajubyte - Instalar o vigia do PC (monitoramento)
# Como usar (PowerShell COMO ADMINISTRADOR, na pasta deste arquivo):
#   powershell -ExecutionPolicy Bypass -File .\instalar-monitor.ps1 -Url "https://SEU-N8N/webhook/cajubyte-pcs" -Chave "CHAVE-DA-EMPRESA"
# O que faz:
#   1. Copia o vigia para C:\ProgramData\Cajubyte (so administradores e o sistema conseguem ler: a chave fica protegida)
#   2. Liga a auditoria do Windows (para saber QUEM criou usuario, virou administrador, etc.)
#   3. Agenda o vigia: 10 min depois de ligar o PC e a cada 2 horas, com prioridade baixa (nao deixa o PC lento)
#   4. Roda a primeira vez e mostra se o painel recebeu
# Para tirar: remover-monitor.ps1

param(
  [Parameter(Mandatory = $true)][string]$Url,
  [Parameter(Mandatory = $true)][string]$Chave,
  [int]$IntervaloHoras = 2
)
$ErrorActionPreference = 'Stop'
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Write-Host 'Abra o PowerShell como ADMINISTRADOR e rode de novo.' -ForegroundColor Red; exit 1 }
# a chave da empresa vai em cada envio: pela internet, so com cadeado (https). http so dentro da rede local (teste)
if ($Url -notmatch '^https://' -and $Url -notmatch '^http://(localhost|127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)') {
  Write-Host 'O -Url precisa comecar com https:// (cadeado). http so e aceito dentro da rede local.' -ForegroundColor Red; exit 1 }

$dir = Join-Path $env:ProgramData 'Cajubyte'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
Copy-Item (Join-Path $PSScriptRoot 'agente-monitor.ps1') $dir -Force

# mantem o mesmo codigo do PC se ja foi instalado antes
$arqCfg = Join-Path $dir 'monitor-config.json'
$pcId = [guid]::NewGuid().ToString()
if (Test-Path $arqCfg) { try { $velho = Get-Content $arqCfg -Raw | ConvertFrom-Json; if ($velho.pc_id) { $pcId = $velho.pc_id } } catch {} }
[ordered]@{ url = $Url; chave = $Chave; pc_id = $pcId } | ConvertTo-Json | Set-Content $arqCfg -Encoding UTF8

# pasta so para SYSTEM (S-1-5-18) e Administradores (S-1-5-32-544) - usa os codigos para funcionar em qualquer idioma
& icacls.exe $dir /inheritance:r /grant:r '*S-1-5-18:(OI)(CI)F' '*S-1-5-32-544:(OI)(CI)F' | Out-Null

# auditoria (codigos funcionam em Windows em portugues ou ingles)
& auditpol.exe /set /subcategory:'{0CCE9235-69AE-11D9-BED3-505054503030}' /success:enable /failure:enable | Out-Null  # contas de usuario
& auditpol.exe /set /subcategory:'{0CCE9237-69AE-11D9-BED3-505054503030}' /success:enable /failure:enable | Out-Null  # grupos (ex.: Administradores)
& auditpol.exe /set /subcategory:'{0CCE9215-69AE-11D9-BED3-505054503030}' /failure:enable | Out-Null                  # senha errada ao entrar

# tarefa agendada
$acao = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$dir\agente-monitor.ps1`""
$aoLigar = New-ScheduledTaskTrigger -AtStartup; $aoLigar.Delay = 'PT10M'
$repete = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(5) -RepetitionInterval (New-TimeSpan -Hours $IntervaloHoras)
$conf = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
          -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -Priority 7 -MultipleInstances IgnoreNew
$quem = New-ScheduledTaskPrincipal -UserId 'S-1-5-18' -LogonType ServiceAccount -RunLevel Highest
Register-ScheduledTask -TaskName 'Vigia do PC' -TaskPath '\Cajubyte\' -Action $acao -Trigger @($aoLigar, $repete) `
  -Settings $conf -Principal $quem -Description 'Cajubyte: confere a saude do PC e avisa o suporte. So le informacoes.' -Force | Out-Null

Write-Host 'Instalado. Rodando a primeira conferida (ate 1 minuto)...' -ForegroundColor Cyan
Start-ScheduledTask -TaskPath '\Cajubyte\' -TaskName 'Vigia do PC'
$arqEstado = Join-Path $dir 'monitor-estado.json'
foreach ($i in 1..30) { Start-Sleep -Seconds 3; if (Test-Path $arqEstado) { break } }
$est = if (Test-Path $arqEstado) { Get-Content $arqEstado -Raw | ConvertFrom-Json } else { $null }
if ($est -and $est.enviado) { Write-Host "OK! O PC $env:COMPUTERNAME ja aparece no painel." -ForegroundColor Green }
else { Write-Host 'O vigia rodou, mas o painel nao respondeu. Confira o -Url, a -Chave e a internet; ele tenta de novo a cada 2 horas.' -ForegroundColor Yellow }
