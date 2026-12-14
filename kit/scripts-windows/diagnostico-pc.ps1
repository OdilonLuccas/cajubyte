# Cajubyte - Diagnostico do computador (Suporte Essencial / visita inicial)
# Como usar: clique com o botao direito > "Executar com o PowerShell" (de preferencia como administrador).
# Gera um relatorio HTML na Area de Trabalho. Nao altera nada no computador.

$ErrorActionPreference = 'SilentlyContinue'
$pc   = $env:COMPUTERNAME
$data = Get-Date -Format 'dd/MM/yyyy HH:mm'
$itens = New-Object System.Collections.ArrayList
function Add($area, $item, $valor, $status) { [void]$itens.Add([pscustomobject]@{Area=$area;Item=$item;Valor=$valor;Status=$status}) }

# --- Sistema
$os  = Get-CimInstance Win32_OperatingSystem
$cs  = Get-CimInstance Win32_ComputerSystem
$cpu = (Get-CimInstance Win32_Processor | Select-Object -First 1).Name
$bios = Get-CimInstance Win32_BIOS
Add 'Sistema' 'Windows' "$($os.Caption) ($($os.Version))" 'info'
Add 'Sistema' 'Fabricante / modelo' "$($cs.Manufacturer) $($cs.Model)" 'info'
Add 'Sistema' 'Numero de serie' $bios.SerialNumber 'info'
Add 'Sistema' 'Processador' $cpu 'info'
$ram = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
Add 'Sistema' 'Memoria RAM' "$ram GB" $(if ($ram -lt 8) {'atencao'} else {'ok'})
$dias = [math]::Round(((Get-Date) - $os.LastBootUpTime).TotalDays, 1)
Add 'Sistema' 'Ligado ha' "$dias dias" $(if ($dias -gt 14) {'atencao'} else {'ok'})

# --- Discos
Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object {
  $livre = [math]::Round($_.FreeSpace / 1GB, 1); $total = [math]::Round($_.Size / 1GB, 1)
  $pct = if ($total) { [math]::Round(100 * $livre / $total) } else { 0 }
  Add 'Disco' "Unidade $($_.DeviceID)" "$livre GB livres de $total GB ($pct%)" $(if ($pct -lt 10) {'problema'} elseif ($pct -lt 20) {'atencao'} else {'ok'})
}
Get-PhysicalDisk | ForEach-Object {
  Add 'Disco' "$($_.FriendlyName) ($($_.MediaType))" "Saude: $($_.HealthStatus)" $(if ($_.HealthStatus -ne 'Healthy') {'problema'} else {'ok'})
}

# --- Seguranca basica
$av = Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct
if ($av) { Add 'Seguranca' 'Antivirus' (($av | ForEach-Object displayName) -join ', ') 'ok' } else { Add 'Seguranca' 'Antivirus' 'Nenhum encontrado' 'problema' }
$def = Get-MpComputerStatus
if ($def) {
  Add 'Seguranca' 'Defender - protecao em tempo real' $def.RealTimeProtectionEnabled $(if ($def.RealTimeProtectionEnabled) {'ok'} else {'problema'})
  $idade = $def.AntivirusSignatureAge
  Add 'Seguranca' 'Defender - vacinas atualizadas ha' "$idade dias" $(if ($idade -gt 3) {'atencao'} else {'ok'})
}
$hot = Get-HotFix | Where-Object InstalledOn | Sort-Object InstalledOn -Descending | Select-Object -First 1
if ($hot) {
  $d = [math]::Round(((Get-Date) - $hot.InstalledOn).TotalDays)
  Add 'Seguranca' 'Ultima atualizacao do Windows' "$($hot.InstalledOn.ToString('dd/MM/yyyy')) ($d dias)" $(if ($d -gt 45) {'problema'} elseif ($d -gt 30) {'atencao'} else {'ok'})
}

# --- Rede
Get-NetIPConfiguration | Where-Object IPv4DefaultGateway | ForEach-Object {
  Add 'Rede' "Placa $($_.InterfaceAlias)" "IP $($_.IPv4Address.IPAddress) / roteador $($_.IPv4DefaultGateway.NextHop)" 'info'
}
$ping = Test-Connection 8.8.8.8 -Count 4
if ($ping) { $ms = [math]::Round(($ping | Measure-Object -Property ResponseTime -Average).Average); Add 'Rede' 'Internet (ping Google)' "$ms ms" $(if ($ms -gt 100) {'atencao'} else {'ok'}) }
else {
  # algumas redes bloqueiam o ping; confere abrindo um site de verdade
  try { $null = Invoke-WebRequest 'https://www.google.com' -UseBasicParsing -TimeoutSec 10 -ErrorAction Stop; Add 'Rede' 'Internet (site do Google)' 'Funcionando (a rede bloqueia ping)' 'ok' }
  catch { Add 'Rede' 'Internet (site do Google)' 'Sem acesso a internet' 'problema' }
}

# --- Programas de inicializacao e impressoras
$ini = Get-CimInstance Win32_StartupCommand
Add 'Desempenho' 'Programas que abrem com o Windows' @($ini).Count $(if (@($ini).Count -gt 12) {'atencao'} else {'ok'})
Get-Printer | Where-Object { $_.Type -eq 'Local' -and $_.Name -notmatch 'PDF|XPS|OneNote|Fax' } | ForEach-Object {
  Add 'Impressoras' $_.Name "Status: $($_.PrinterStatus)" 'info'
}

# --- Erros graves recentes (7 dias)
$erros = Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2; StartTime=(Get-Date).AddDays(-7)} -MaxEvents 200
Add 'Estabilidade' 'Erros graves no sistema (7 dias)' @($erros).Count $(if (@($erros).Count -gt 30) {'atencao'} else {'ok'})

# --- Relatorio HTML
Add-Type -AssemblyName System.Web
$cor = @{ ok='#1E8E3E'; atencao='#E37400'; problema='#D93025'; info='#4A5A6E' }
$txt = @{ ok='OK'; atencao='Atencao'; problema='Problema'; info='-' }
$linhas = ($itens | ForEach-Object { "<tr><td>$($_.Area)</td><td>$($_.Item)</td><td>$([System.Web.HttpUtility]::HtmlEncode([string]$_.Valor))</td><td style='color:$($cor[$_.Status]);font-weight:bold'>$($txt[$_.Status])</td></tr>" }) -join "`n"
$nprob = @($itens | Where-Object Status -eq 'problema').Count; $nat = @($itens | Where-Object Status -eq 'atencao').Count
$html = @"
<!DOCTYPE html><html lang="pt-br"><meta charset="utf-8"><title>Diagnostico $pc</title>
<style>body{font-family:Segoe UI,Arial;margin:30px;color:#12263F}h1{margin:0}table{border-collapse:collapse;width:100%;margin-top:16px}
td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left}th{background:#12263F;color:#fff}.res{background:#FFF4E5;padding:12px;border-radius:8px;margin-top:12px}</style>
<h1>Cajubyte - Diagnostico do computador</h1><p>Computador: <b>$pc</b> - $data</p>
<div class="res">Resumo: <b style="color:#D93025">$nprob problema(s)</b> e <b style="color:#E37400">$nat ponto(s) de atencao</b>.</div>
<table><tr><th>Area</th><th>Item</th><th>Valor</th><th>Status</th></tr>
$linhas
</table><p style="color:#888">Cajubyte TI &amp; Automacao - cajubyte.com.br</p></html>
"@
$arq = Join-Path ([Environment]::GetFolderPath('Desktop')) "Diagnostico-$pc-$(Get-Date -Format yyyyMMdd).html"
$html | Out-File -FilePath $arq -Encoding utf8
Write-Host "Relatorio salvo em: $arq" -ForegroundColor Green
Start-Process $arq
