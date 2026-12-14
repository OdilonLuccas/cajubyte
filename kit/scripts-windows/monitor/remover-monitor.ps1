# Cajubyte - Remover o vigia do PC
# Como usar (PowerShell COMO ADMINISTRADOR): powershell -ExecutionPolicy Bypass -File .\remover-monitor.ps1
# Tira a tarefa agendada e apaga C:\ProgramData\Cajubyte. A auditoria do Windows continua ligada (nao faz mal; desligue com -DesligarAuditoria).
param([switch]$DesligarAuditoria)
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Write-Host 'Abra o PowerShell como ADMINISTRADOR e rode de novo.' -ForegroundColor Red; exit 1 }
Unregister-ScheduledTask -TaskPath '\Cajubyte\' -TaskName 'Vigia do PC' -Confirm:$false -ErrorAction SilentlyContinue
Remove-Item (Join-Path $env:ProgramData 'Cajubyte') -Recurse -Force -ErrorAction SilentlyContinue
if ($DesligarAuditoria) {
  & auditpol.exe /set /subcategory:'{0CCE9235-69AE-11D9-BED3-505054503030}' /success:disable /failure:disable | Out-Null
  & auditpol.exe /set /subcategory:'{0CCE9237-69AE-11D9-BED3-505054503030}' /success:disable /failure:disable | Out-Null
}
Write-Host 'Vigia removido. Lembre de clicar "esquecer PC" no painel.' -ForegroundColor Green
