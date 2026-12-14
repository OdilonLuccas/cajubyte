# Cajubyte - Auditoria de seguranca (Empresa Protegida)
# Rode como ADMINISTRADOR em cada computador ANTES e DEPOIS do projeto, para o relatorio "antes e depois".
# Apenas LE as configuracoes. Nao altera nada.

$ErrorActionPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Web
$pc = $env:COMPUTERNAME
$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) { Write-Host 'ATENCAO: rode como administrador para o resultado completo.' -ForegroundColor Yellow }
$r = New-Object System.Collections.ArrayList
function Chk($item, $ok, $detalhe, $correcao) { [void]$r.Add([pscustomobject]@{Item=$item;OK=[bool]$ok;Detalhe=$detalhe;Correcao=$correcao}) }

# 1. Firewall
$fw = Get-NetFirewallProfile
$fwOff = ($fw | Where-Object { -not $_.Enabled }).Name -join ', '
Chk 'Firewall do Windows ligado' (-not $fwOff) $(if ($fwOff) {"Desligado em: $fwOff"} else {'Ligado em todos os perfis'}) 'Ligar em Seguranca do Windows > Firewall'

# 2. Antivirus
$mp = Get-MpComputerStatus
Chk 'Antivirus com protecao em tempo real' $mp.RealTimeProtectionEnabled "Tempo real: $($mp.RealTimeProtectionEnabled)" 'Ativar Defender ou outro antivirus'
Chk 'Vacinas do antivirus atualizadas (<= 3 dias)' ($mp.AntivirusSignatureAge -le 3) "$($mp.AntivirusSignatureAge) dias" 'Rodar Windows Update'
$pref = Get-MpPreference
Chk 'Protecao contra ransomware (pastas controladas)' ($pref.EnableControlledFolderAccess -eq 1) $(if ($pref.EnableControlledFolderAccess -eq 1) {'Ligada'} else {'Desligada'}) 'Seguranca do Windows > Protecao contra ransomware'

# 3. Atualizacoes
$hot = Get-HotFix | Where-Object InstalledOn | Sort-Object InstalledOn -Descending | Select-Object -First 1
$d = if ($hot) { [math]::Round(((Get-Date) - $hot.InstalledOn).TotalDays) } else { 999 }
Chk 'Windows atualizado (ultimos 30 dias)' ($d -le 30) "Ultima atualizacao ha $d dias" 'Rodar Windows Update e reiniciar'

# 4. Criptografia do disco
$bl = Get-BitLockerVolume -MountPoint $env:SystemDrive
Chk 'Disco criptografado (BitLocker)' ($bl.ProtectionStatus -eq 'On') "Status: $($bl.ProtectionStatus)" 'Ativar BitLocker e GUARDAR a chave de recuperacao (Windows Pro)'

# 5. Contas
$admins = Get-LocalGroupMember -SID 'S-1-5-32-544' | ForEach-Object { $_.Name }
Chk 'Poucos administradores (<= 2)' (@($admins).Count -le 2) ($admins -join ', ') 'Usuarios do dia a dia como conta PADRAO; admin separado'
$guest = Get-LocalUser -Name 'Convidado','Guest' | Where-Object Enabled
Chk 'Conta Convidado desativada' (-not $guest) $(if ($guest) {'Ativa'} else {'Desativada'}) 'Desativar a conta Convidado'
$semSenha = Get-LocalUser | Where-Object { $_.Enabled -and -not $_.PasswordRequired }
Chk 'Todas as contas exigem senha' (-not $semSenha) (($semSenha.Name) -join ', ') 'Definir senha em todas as contas'
$uac = (Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System').EnableLUA
Chk 'Controle de Conta de Usuario (UAC) ligado' ($uac -eq 1) $(if ($uac -eq 1) {'Ligado'} else {'Desligado'}) 'Ligar o UAC'

# 6. Bloqueio de tela
$to = (Get-ItemProperty 'HKCU:\Control Panel\Desktop').ScreenSaveTimeOut
$sec = (Get-ItemProperty 'HKCU:\Control Panel\Desktop').ScreenSaverIsSecure
Chk 'Tela bloqueia sozinha (<= 10 min)' ($sec -eq '1' -and [int]$to -gt 0 -and [int]$to -le 600) $(if (-not $to -or [int]$to -eq 0) {'Nao configurado'} else {"Apos $([math]::Round([int]$to/60)) min, pede senha: $(if ($sec -eq '1') {'sim'} else {'nao'})"}) 'Configurar bloqueio automatico de tela'

# 7. Protocolos e acesso remoto
$smb1 = (Get-SmbServerConfiguration).EnableSMB1Protocol
Chk 'SMBv1 desativado (protocolo antigo e inseguro)' (-not $smb1) "SMB1: $smb1" 'Desativar SMB1 nos Recursos do Windows'
$rdp = (Get-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server').fDenyTSConnections
$nla = (Get-ItemProperty 'HKLM:\System\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp').UserAuthentication
Chk 'Area de Trabalho Remota desligada ou protegida' ($rdp -eq 1 -or $nla -eq 1) "RDP negado=$rdp, NLA=$nla" 'Desligar RDP ou exigir NLA; nunca expor na internet'
$compart = Get-SmbShare | Where-Object { $_.Name -notmatch '\$$' }
Chk 'Pastas compartilhadas revisadas' (@($compart).Count -eq 0) (($compart.Name) -join ', ') 'Conferir quem acessa cada pasta compartilhada'

# 8. Backup
$fh = Get-ScheduledTask -TaskPath '\Microsoft\Windows\FileHistory\' | Where-Object State -ne 'Disabled'
$od = Get-Process OneDrive
Chk 'Algum backup em funcionamento' ($fh -or $od) $(if ($od) {'OneDrive em execucao'} elseif ($fh) {'Historico de Arquivos'} else {'Nenhum encontrado'}) 'Configurar backup 3-2-1 (ver roteiro Empresa Protegida)'

# --- Relatorio
$nota = [math]::Round(100 * @($r | Where-Object OK).Count / @($r).Count)
$linhas = ($r | ForEach-Object {
  $s = if ($_.OK) { "<td style='color:#1E8E3E'><b>OK</b></td><td></td>" } else { "<td style='color:#D93025'><b>Corrigir</b></td><td>$([System.Web.HttpUtility]::HtmlEncode($_.Correcao))</td>" }
  "<tr><td>$($_.Item)</td><td>$([System.Web.HttpUtility]::HtmlEncode([string]$_.Detalhe))</td>$s</tr>" }) -join "`n"
$html = @"
<!DOCTYPE html><html lang="pt-br"><meta charset="utf-8"><title>Seguranca $pc</title>
<style>body{font-family:Segoe UI,Arial;margin:30px;color:#12263F}table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #ddd;padding:8px;text-align:left}
th{background:#12263F;color:#fff}.nota{font-size:42px;font-weight:bold;color:$(if ($nota -ge 80) {'#1E8E3E'} elseif ($nota -ge 50) {'#E37400'} else {'#D93025'})}</style>
<h1>Cajubyte - Auditoria de seguranca</h1><p>Computador <b>$pc</b> - $(Get-Date -Format 'dd/MM/yyyy HH:mm')</p>
<p>Nota de seguranca: <span class="nota">$nota/100</span></p>
<table><tr><th>Verificacao</th><th>Encontrado</th><th>Resultado</th><th>Como corrigir</th></tr>
$linhas
</table><p style="color:#888">Cajubyte TI &amp; Automacao - cajubyte.com.br</p></html>
"@
$arq = Join-Path ([Environment]::GetFolderPath('Desktop')) "Seguranca-$pc-$(Get-Date -Format yyyyMMdd).html"
$html | Out-File -FilePath $arq -Encoding utf8
Write-Host "Nota: $nota/100 - relatorio em $arq" -ForegroundColor Green
Start-Process $arq
