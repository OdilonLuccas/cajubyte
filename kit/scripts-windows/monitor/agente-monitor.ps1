# Cajubyte - Vigia do PC (monitoramento leve)
# Roda sozinho pelo Agendador de Tarefas (instale com instalar-monitor.ps1). Nao altera nada no computador:
# so LE informacoes e manda um resumo para o painel da Cajubyte. Leva poucos segundos e roda com prioridade baixa.
# Sem acentos de proposito (o PowerShell 5.1 do Windows le arquivos sem BOM como ANSI).

$ErrorActionPreference = 'SilentlyContinue'
try { [System.Diagnostics.Process]::GetCurrentProcess().PriorityClass = 'BelowNormal' } catch {}
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$dir = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfg = Get-Content (Join-Path $dir 'monitor-config.json') -Raw | ConvertFrom-Json
$arqEstado = Join-Path $dir 'monitor-estado.json'
$estado = if (Test-Path $arqEstado) { Get-Content $arqEstado -Raw | ConvertFrom-Json } else { $null }
$desde = if ($estado -and $estado.ultimo) { [datetime]$estado.ultimo } else { (Get-Date).AddHours(-24) }
if ($desde -lt (Get-Date).AddDays(-7)) { $desde = (Get-Date).AddDays(-7) }
$agora = Get-Date

$itens = New-Object System.Collections.ArrayList
function Add($area, $item, $valor, $status) { [void]$itens.Add([ordered]@{ area = $area; item = $item; valor = "$valor"; status = $status }) }
$eventos = New-Object System.Collections.ArrayList
function Ev($tipo, $texto, $quem, $quando, $grave) { [void]$eventos.Add([ordered]@{ tipo = $tipo; texto = "$texto"; quem = "$quem"; quando = $quando.ToString('o'); grave = [bool]$grave }) }
function Nome($sid) { if (-not $sid) { return '' }; try { (New-Object System.Security.Principal.SecurityIdentifier("$sid")).Translate([System.Security.Principal.NTAccount]).Value } catch { "$sid" } }
function Campo($e, $nome) { try { (([xml]$e.ToXml()).Event.EventData.Data | Where-Object { $_.Name -eq $nome } | Select-Object -First 1).'#text' } catch { '' } }
function Busca($log, $ids, $max) { try { @(Get-WinEvent -FilterHashtable @{ LogName = $log; Id = $ids; StartTime = $desde } -MaxEvents $max -ErrorAction Stop) } catch { @() } }

# --- Sistema
$os = Get-CimInstance Win32_OperatingSystem
$cs = Get-CimInstance Win32_ComputerSystem
$usuario = "$($cs.UserName)"
Add 'Sistema' 'Windows' "$($os.Caption) ($($os.Version))" 'info'
Add 'Sistema' 'Modelo' "$($cs.Manufacturer) $($cs.Model)" 'info'
$ram = [math]::Round($cs.TotalPhysicalMemory / 1GB, 1)
$usoRam = if ($os.TotalVisibleMemorySize) { [math]::Round(100 - 100 * $os.FreePhysicalMemory / $os.TotalVisibleMemorySize) } else { 0 }
# dados do equipamento (para a lista de computadores do GLPI)
$bios = Get-CimInstance Win32_BIOS -ErrorAction SilentlyContinue
$proc = Get-CimInstance Win32_Processor -ErrorAction SilentlyContinue | Select-Object -First 1
$ip = (Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue | Where-Object { $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' } | Select-Object -First 1).IPAddress
$hw = [ordered]@{ fabricante = "$($cs.Manufacturer)".Trim(); modelo = "$($cs.Model)".Trim(); serie = "$($bios.SerialNumber)".Trim()
  so = "$($os.Caption)".Trim(); so_versao = "$($os.Version)"; cpu = "$($proc.Name)".Trim(); ram_gb = $ram; ip = "$ip" }
Add 'Desempenho' 'Memoria em uso' "$usoRam% de $ram GB" $(if ($usoRam -ge 95) { 'atencao' } else { 'ok' })
$cpu = (Get-CimInstance Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average
Add 'Desempenho' 'Processador em uso' "$([math]::Round($cpu))%" 'info'
$dias = [math]::Round(($agora - $os.LastBootUpTime).TotalDays, 1)
Add 'Sistema' 'Ligado ha' "$dias dias" $(if ($dias -gt 14) { 'atencao' } else { 'ok' })
$reinicio = (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired') -or
            (Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending')
if ($reinicio) { Add 'Sistema' 'Reinicio pendente' 'Atualizacao esperando reiniciar' 'atencao' }

# --- Discos
Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object {
  $livre = [math]::Round($_.FreeSpace / 1GB, 1); $total = [math]::Round($_.Size / 1GB, 1)
  $pct = if ($total) { [math]::Round(100 * $livre / $total) } else { 0 }
  Add 'Disco' "Unidade $($_.DeviceID)" "$livre GB livres de $total GB ($pct%)" $(if ($pct -lt 10) { 'problema' } elseif ($pct -lt 20) { 'atencao' } else { 'ok' })
}
Get-PhysicalDisk | ForEach-Object {
  Add 'Disco' "Saude do disco $($_.FriendlyName)" "$($_.HealthStatus)" $(if ($_.HealthStatus -and $_.HealthStatus -ne 'Healthy') { 'problema' } else { 'ok' })
}

# --- Seguranca
$av = Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct
if ($av) { Add 'Seguranca' 'Antivirus' (($av | ForEach-Object displayName) -join ', ') 'ok' } else { Add 'Seguranca' 'Antivirus' 'Nenhum encontrado' 'problema' }
$def = Get-MpComputerStatus
if ($def) {
  Add 'Seguranca' 'Defender - protecao em tempo real' $(if ($def.RealTimeProtectionEnabled) { 'ligada' } else { 'DESLIGADA' }) $(if ($def.RealTimeProtectionEnabled) { 'ok' } else { 'problema' })
  Add 'Seguranca' 'Defender - vacinas' "atualizadas ha $($def.AntivirusSignatureAge) dias" $(if ($def.AntivirusSignatureAge -gt 3) { 'atencao' } else { 'ok' })
}
$hot = Get-HotFix | Where-Object InstalledOn | Sort-Object InstalledOn -Descending | Select-Object -First 1
if ($hot) {
  $d = [math]::Round(($agora - $hot.InstalledOn).TotalDays)
  Add 'Seguranca' 'Ultima atualizacao do Windows' "ha $d dias" $(if ($d -gt 45) { 'problema' } elseif ($d -gt 30) { 'atencao' } else { 'ok' })
}
$fw = Get-NetFirewallProfile | Where-Object { -not $_.Enabled }
Add 'Seguranca' 'Firewall do Windows' $(if ($fw) { 'desligado em: ' + (($fw | ForEach-Object Name) -join ', ') } else { 'ligado' }) $(if ($fw) { 'problema' } else { 'ok' })

# --- Estabilidade (desde a ultima conferida)
$erros = Busca 'System' @(41, 6008) 20
if ($erros.Count) { Add 'Estabilidade' 'Desligamentos inesperados' "$($erros.Count) desde a ultima conferida" 'atencao' }
$telaAzul = @(Busca 'System' @(1001) 20 | Where-Object { $_.ProviderName -match 'WER-SystemErrorReporting' })
if ($telaAzul.Count) { Add 'Estabilidade' 'Tela azul' "$($telaAzul.Count) desde a ultima conferida" 'problema' }

# --- Mudancas importantes e QUEM fez (precisa da auditoria ligada pelo instalador)
foreach ($e in (Busca 'Security' @(4720) 20)) { Ev 'usuario_criado' "Usuario '$(Campo $e 'TargetUserName')' foi criado" (Campo $e 'SubjectUserName') $e.TimeCreated $true }
foreach ($e in (Busca 'Security' @(4726) 20)) { Ev 'usuario_apagado' "Usuario '$(Campo $e 'TargetUserName')' foi apagado" (Campo $e 'SubjectUserName') $e.TimeCreated $true }
foreach ($e in (Busca 'Security' @(4732) 20)) {
  $grupo = Campo $e 'TargetUserName'; $membro = Nome (Campo $e 'MemberSid')
  Ev 'grupo' "'$membro' entrou no grupo '$grupo'" (Campo $e 'SubjectUserName') $e.TimeCreated ($grupo -match 'Admin')
}
foreach ($e in (Busca 'Security' @(4740) 10)) { Ev 'bloqueio' "Conta '$(Campo $e 'TargetUserName')' bloqueada por senha errada" '' $e.TimeCreated $false }
$falhas = (Busca 'Security' @(4625) 500).Count
if ($falhas -ge 20) { Ev 'senha_errada' "$falhas tentativas de entrar com senha errada" '' $agora $true }
foreach ($e in (Busca 'Security' @(1102) 5)) {
  $quem = try { ([xml]$e.ToXml()).Event.UserData.LogFileCleared.SubjectUserName } catch { '' }
  Ev 'log_apagado' 'O registro de seguranca do Windows foi APAGADO' $quem $e.TimeCreated $true
}
foreach ($e in (Busca 'System' @(7045) 20)) { Ev 'servico' "Servico instalado: $(Campo $e 'ServiceName')" (Nome $e.UserId) $e.TimeCreated $false }
foreach ($e in (Busca 'Application' @(11707) 30)) {
  $prog = ($e.Message -replace '^Product:\s*', '' -replace '\s*--.*$', '')
  Ev 'programa' "Programa instalado: $prog" (Nome $e.UserId) $e.TimeCreated $false
}
foreach ($e in (Busca 'Microsoft-Windows-Windows Defender/Operational' @(1116, 1117) 10)) {
  $ameaca = Campo $e 'Threat Name'; Ev 'virus' "Antivirus encontrou: $ameaca" (Campo $e 'Detection User') $e.TimeCreated $true
}
foreach ($e in (Busca 'Microsoft-Windows-Windows Defender/Operational' @(5001) 5)) { Ev 'defender_off' 'Protecao em tempo real do Defender foi DESLIGADA' '' $e.TimeCreated $true }

# --- Programas instalados (o painel compara com a vez anterior)
$chaves = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*', 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*'
$programas = @(Get-ItemProperty $chaves | Where-Object { $_.DisplayName -and $_.SystemComponent -ne 1 -and -not $_.ParentKeyName } |
  ForEach-Object { "$($_.DisplayName)".Trim() } | Sort-Object -Unique | Select-Object -First 400)

# --- Envia
$rel = [ordered]@{
  chave = $cfg.chave; pc_id = $cfg.pc_id; pc = $env:COMPUTERNAME; usuario = $usuario; versao = '1.1'
  quando = $agora.ToString('s'); desde = $desde.ToString('s'); itens = $itens; eventos = $eventos; programas = $programas; hw = $hw
}
$json = $rel | ConvertTo-Json -Depth 5 -Compress
$ok = $false
foreach ($t in 1..3) {
  try {
    $null = Invoke-RestMethod -Uri $cfg.url -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($json)) -TimeoutSec 30 -ErrorAction Stop
    $ok = $true; break
  } catch { Start-Sleep -Seconds (20 * $t) }
}
# so avanca a "ultima conferida" se o envio deu certo (assim nenhum evento se perde)
$novo = [ordered]@{ ultimo = $(if ($ok) { $agora.ToString('s') } else { $desde.ToString('s') }); enviado = $ok; tentativa = $agora.ToString('s') }
$novo | ConvertTo-Json | Set-Content $arqEstado -Encoding UTF8
