# Monitoramento dos PCs (vigia + painel central)

## Peças
| Peça | Onde | O que faz |
|---|---|---|
| Vigia | `scripts-windows/monitor/agente-monitor.ps1` | Roda no PC a cada 2 h (prioridade baixa, poucos segundos). Só LÊ e manda um resumo |
| Instalador | `scripts-windows/monitor/instalar-monitor.ps1` | Copia o vigia, liga a auditoria do Windows, agenda e testa |
| Removedor | `scripts-windows/monitor/remover-monitor.ps1` | Tira tudo do PC |
| Robô | `n8n-fluxos/monitor-pcs.json` | Recebe, compara com a vez anterior, avisa no WhatsApp e serve o painel |
| Preparo | `n8n-fluxos/monitor-pcs-preparar.json` | Cria as tabelas `monitor_pcs` e `monitor_mudancas` (rodar 1 vez) |
| Painel | `monitor-pcs/painel.html` | Vai dentro do robô (o `_gerar_fluxos.py` coloca) |

## O que o vigia confere
Disco (espaço e saúde), memória, Windows ligado há muitos dias, reinício pendente, antivírus, Defender e vacinas,
última atualização do Windows, firewall, desligamentos inesperados e tela azul, programas instalados.
**Mudanças e QUEM fez** (com a auditoria ligada): usuário criado/apagado, alguém entrou no grupo Administradores,
conta bloqueada, muitas senhas erradas, registro de segurança apagado, serviço instalado, programa instalado,
vírus encontrado, Defender desligado.

## Instalar no servidor (1 vez)
1. Importe `monitor-pcs-preparar.json` e clique **Executar fluxo** (cria as tabelas).
2. Importe `monitor-pcs.json`. No ⚙️ CONFIG: `chave_admin` (só sua), uma linha por empresa em `empresas` (chave própria),
   `whatsapp_odilon`, `situacao_segredo`. Credencial **WAHA API** no nó *Avisar o Odilon*. Ative.
3. Painel de todos os clientes: `https://SEU-N8N/webhook/cajubyte-pcs-painel?chave=CHAVE_ADMIN` (favoritos; nunca mande a ninguém).

## Instalar num PC do cliente (2 min por PC)
1. Copie a pasta `scripts-windows/monitor` para o PC (pen drive ou download).
2. Abra o **PowerShell como administrador** nessa pasta e rode:
   `powershell -ExecutionPolicy Bypass -File .\instalar-monitor.ps1 -Url "https://SEU-N8N/webhook/cajubyte-pcs" -Chave "CHAVE-DA-EMPRESA"`
3. Deve aparecer **"OK! O PC ... ja aparece no painel."**
- Vários PCs: o mesmo comando em cada um (a chave é a da empresa, igual para todos os PCs dela).
- PC formatado ou que saiu da empresa: rode `remover-monitor.ps1` (se ainda existir) e clique **esquecer PC** no painel.

## Lista de computadores no GLPI (automático)
Preencha `glpi_url`, `glpi_app_token` e `glpi_user_token` no ⚙️ CONFIG (os mesmos do robô de suporte). Cada PC com o vigia
entra sozinho em **GLPI › Parque › Computadores**, na entidade com o mesmo nome da empresa (ou `glpi_entidade`), com
fabricante, modelo, série, Windows, processador, memória, IP e último usuário. Atualiza na 1ª vez, quando muda e 1×/dia.
Precisa do vigia **1.1** (reinstale com o `instalar-monitor.ps1` novo nos PCs que já tinham o 1.0).

## Bom saber
- O vigia não deixa o PC lento: roda com prioridade baixa, leva poucos segundos e para sozinho se passar de 10 min.
- A chave fica em `C:\ProgramData\Cajubyte`, que só administradores conseguem abrir.
- Avisos só quando **muda** algo. Fora das 7h–21h só o que é grave chega na hora (vírus, acesso remoto, admin novo…).
- PC sem dar sinal por 72 h → aviso (desligado, sem internet ou vigia parado).
- Avise o cliente (contrato, cláusula 8): o monitoramento registra qual usuário fez alterações; ele informa os funcionários.
