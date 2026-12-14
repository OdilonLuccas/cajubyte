# Servidor Cajubyte — documentação

Montado em 09/12/2026. Nome na rede: **cajubyte**.

## O computador
- **Processador / rede:** Intel i5-7400, placa de rede Realtek (cabo).
- **SSD Kingston 240 GB:** sistema Debian 13 + programas (`/srv/cajubyte`).
- **HD WD 1 TB:** dados (`/srv/dados`): arquivos, clientes e backups.
- **SSD Kingston 960 GB:** zerado e **sem uso** (reserva).
- **Cópia do servidor antigo:** no SSD portátil, em `~/Backup-servidor-antigo-2026-12-09`. Inclui Vaultwarden, Home Assistant, Immich e o Ubuntu "server-pandora".

## Como acessar
Todo o acesso é pela **rede privada Tailscale**. Nada fica aberto na internet.
Instale o app Tailscale no celular e no PC e entre na mesma conta.

| O quê | Endereço |
|---|---|
| Painel inicial | https://painel.cajubyte.com.br |
| Automações (n8n) | https://automacoes.cajubyte.com.br |
| WhatsApp (WAHA) | https://whatsapp.cajubyte.com.br (usuário `odilon`) |
| Monitor (Uptime Kuma) | https://monitor.cajubyte.com.br (status: /status/cajubyte) |
| Cofre de senhas (Vaultwarden) | https://cofre.cajubyte.com.br (no app Bitwarden: "servidor auto-hospedado") |
| Chamados (GLPI) | https://chamados.cajubyte.com.br |
| Arquivos (Filebrowser) | https://arquivos.cajubyte.com.br |

**Como esses nomes funcionam:**
- No Cloudflare, cada nome aponta para o IP do servidor no Tailscale (100.x.y.z), no modo "DNS only", sem a nuvem laranja.
- Quem não está no Tailscale até descobre o nome, mas **não consegue abrir**.
- O cadeado (https) é gerado pelo Caddy com a chave `CF_API_TOKEN` do `.env`. Essa chave é o token "Servidor Cajubyte - certificados" do Cloudflare, que só pode mexer no DNS de cajubyte.com.br. Cópia em `config/segredos/senha-cloudflare-token.txt`.
- O Caddy usa uma imagem própria com o módulo do Cloudflare (`config/caddy/Dockerfile`). Ela é montada por `docker compose --profile tailscale build caddy`.
- **Para criar um nome novo:** crie o registro A no Cloudflare apontando para 100.x.y.z, sem proxy. Depois adicione um bloco no `Caddyfile` com `import cjb`.

Os endereços antigos (`https://HOST:porta`, tabela abaixo) continuam funcionando como reserva:

| O quê | Endereço antigo (troque HOST pelo nome do Tailscale) |
|---|---|
| Painel inicial | https://HOST |
| Automações (n8n) | https://HOST:8443 |
| WhatsApp (WAHA) | https://HOST:8444/dashboard |
| Monitor (Uptime Kuma) | https://HOST:8445 |
| Cofre de senhas (Vaultwarden) | https://HOST:8446 |
| Chamados (GLPI) | https://HOST:8447 |
| Arquivos (Filebrowser) | https://HOST:8448 |

HOST atual: **cajubyte.seu-tailnet.ts.net** (IP no Tailscale: 100.x.y.z).
Se a rede do Tailscale mudar, ele fica parecido com `cajubyte.tailXXXX.ts.net`. Ele aparece:
- na tela do servidor, quando está ligado a um monitor;
- no arquivo `/srv/cajubyte/.env` (linha `TS_HOST`).

**SSH (manutenção):**
- Na rede de casa: `ssh odilon@cajubyte.local`.
- Pelo Tailscale: `ssh odilon@cajubyte` ou `ssh odilon@100.x.y.z`.
- Só entra com a chave do SSD portátil (`~/.ssh/id_ed25519`). Login por senha no SSH está desligado.
- A senha do usuário `odilon` serve para entrar no teclado do próprio servidor.
- O `sudo` do usuário `odilon` **não pede senha** (`/etc/sudoers.d/90-odilon`), para o Claude administrar pelo SSH. O SSH só aceita chave, então só entra quem tem a chave.
- No PC de casa existe o atalho `ssh cajubyte` (arquivo `~/.ssh/config`).
- No Tailscale, a "expiração da chave" do servidor está **desligada**, para ele não sair da rede depois de 180 dias.

## Senhas
Todas estão em `/srv/cajubyte/.env` no servidor e em `config/` deste projeto. Os arquivos de senha **não** vão para o GitHub.
Guarde no Bitwarden:
- senha do usuário odilon (`senha-servidor.txt`);
- senha do backup (`senha-restic.txt`); **sem ela o backup não abre**;
- `VW_ADMIN_TOKEN` (página /admin do cofre);
- `WAHA_SENHA_PAINEL`.

- logins dos programas (`senha-contas-apps.txt`, também em `/srv/cajubyte/senha-contas-apps.txt`).

### Contas dos programas (feitas em 09/12/2026)
| Programa | Login | Observação |
|---|---|---|
| n8n | e-mail do Odilon (`N8N_EMAIL`) | dono da conta |
| Monitor (Uptime Kuma) | `odilon` | banco SQLite |
| GLPI | `odilon` | antigo usuário `glpi`, renomeado; `tech`, `normal` e `post-only` desativados |
| Arquivos (Filebrowser) | `odilon` | antes era `admin` |
| WhatsApp (WAHA) | `odilon` | senha = `WAHA_SENHA_PAINEL` do `.env` |
| Cofre (Vaultwarden) | sua conta de antes | dados restaurados do servidor antigo |

O monitor já vigia: Painel, n8n, WhatsApp, Cofre, GLPI e Arquivos (teste a cada 60 s), o **Backup diário** e a **Saúde do servidor**.

### Painel e página de status (09/12/2026)
- O painel tem **Atalhos rápidos** (abrir chamado, execuções dos robôs, situação do servidor, pasta de clientes), o logo da Cajubyte e cartões do mesmo tamanho.
- O painel (https://HOST) mostra uma bolinha verde ou vermelha em cada programa e um resumo do monitor. Também tem atalhos para o site, o Instagram, o guia, o Tailscale, o Bitwarden e o OneDrive. A configuração fica em `/srv/cajubyte/painel` (cópia em `config/painel/`).
- Página de status: https://HOST:8445/status/cajubyte. Ela separa os itens em Trabalho, Administração e Segurança dos dados.
- Arquivos (Filebrowser): nome "Arquivos Cajubyte", tema escuro, em português.
- WhatsApp do servidor: a sessão `default` já foi criada e espera a leitura do QR Code (painel WAHA > default > QR).

### Endereços no monitor
- O monitor testa os 7 endereços *.cajubyte.com.br a cada 5 minutos, no grupo "Endereços" da página de status.
- Avisa se algum cair ou se o certificado estiver perto de vencer (o Caddy renova sozinho).

### Aviso de atualizações (toda segunda, 9h)
- O script `/usr/local/sbin/cajubyte-atualizacoes` + `cajubyte-atualizacoes.timer` baixa as versões novas dos programas, **sem instalar**.
- Se houver novidade, avisa no celular. O resultado fica em `/srv/cajubyte/ULTIMAS-ATUALIZACOES.txt`.
- Para aplicar: `cd /srv/cajubyte && docker compose --profile tailscale up -d` (leva cerca de 1 minuto).

### Checagem de saúde (a cada 30 min)
- Script `/usr/local/sbin/cajubyte-saude` + `cajubyte-saude.timer` (cópias em `config/sistema/`).
- Confere: disco acima de 85%, defeito nos discos (SMART), CPU acima de 85 °C e programas parados ou doentes.
- Resultado em `/srv/cajubyte/ULTIMA-SAUDE.txt`. Se houver problema, chega alerta no celular.
- Código do aviso: `/root/.kuma-push-saude` (cópia em `config/segredos/senha-kuma-push-saude.txt`).

### Avisos no celular
- Quando algo cai, o monitor manda aviso pelo app **ntfy** no celular (mesmo tópico dos avisos do Claude, em `~/.config/claude-phone/topic` no PC).
- O backup avisa o monitor no fim de cada execução. Se o backup falhar, ou não rodar por 25 horas, chega um alerta.
- O código desse aviso fica em `/root/.kuma-push-backup` no servidor (cópia em `config/segredos/senha-kuma-push-backup.txt`).

Todos os logins também estão no **Bitwarden**, na pasta **Servidor Cajubyte**.

## Primeira vez ligado
1. O servidor liga sozinho no SSD de 240 GB e baixa os programas, o que leva uns 5 a 10 minutos.
2. Na tela dele (e no arquivo `/srv/cajubyte/TAILSCALE-LOGIN.txt`) aparece um link do Tailscale. Abra o link e entre na sua conta.
3. Logo depois ele ativa o https e o painel fica no ar.

## Backup (automático, todo dia às 03:30)
1. Para os programas por cerca de 1 minuto.
2. Faz um backup criptografado (restic) no HD, em `/srv/dados/backups/restic`. Entra:
   - `/srv/cajubyte`;
   - os bancos de dados do Docker;
   - `/srv/dados/arquivos`;
   - `/etc`.
3. Copia o backup para o **OneDrive**, na pasta `Cajubyte/Backup-Servidor` (quando o OneDrive estiver ligado no servidor).
4. Guarda 7 cópias diárias, 4 semanais e 12 mensais. Todo domingo confere se o backup está íntegro.
5. Resultado: `/srv/cajubyte/ULTIMO-BACKUP.txt`.
6. Avisa o monitor (e o celular, se der erro).

**Importante:** o rclone do Debian (1.60) é antigo e manda arquivos **vazios** para o OneDrive.
No servidor está instalado o rclone oficial (1.76). Se reinstalar, use:
`curl -fsSLO https://downloads.rclone.org/rclone-current-linux-amd64.deb && sudo dpkg -i rclone-current-linux-amd64.deb`
O serviço do backup precisa da linha `Environment=HOME=/root` (já está em `config/sistema/cajubyte-backup.service`).

Comandos:
- Rodar agora: `sudo systemctl start cajubyte-backup`
- Ver as cópias: `sudo RESTIC_PASSWORD_FILE=/root/.restic-senha restic -r /srv/dados/backups/restic snapshots`
- Recuperar um arquivo: `... restic restore latest --target /tmp/recuperado --include /caminho`

Os arquivos da Cajubyte (campanha, site, ferramentas) também ficam:
- no OneDrive, em `Cajubyte/Arquivos` (cópia legível);
- no servidor, em `/srv/dados/arquivos/Cajubyte`.

## Segurança
- Firewall (`/etc/nftables.conf`): só aceita conexões do Tailscale, mais SSH da rede local.
- Todos os programas escutam apenas dentro do servidor (127.0.0.1). O Caddy é a única porta de entrada, com https.
- As atualizações de segurança do Debian são instaladas sozinhas (unattended-upgrades).
- O SMART vigia a saúde dos discos (smartd).
- O cofre de senhas não aceita cadastro novo. Contas novas só por convite, na página /admin.

## Manutenção
- Atualizar os programas: `cd /srv/cajubyte && docker compose --profile tailscale pull && docker compose --profile tailscale up -d`
- Ver o que está rodando: `docker compose --profile tailscale ps`
- Reiniciar tudo: `sudo systemctl restart cajubyte`

## Peças do sistema
- `/usr/local/sbin/cajubyte-iniciar` + `cajubyte.service`: liga o Tailscale e os programas a cada boot.
- `/usr/local/sbin/cajubyte-backup` + `cajubyte-backup.timer`: o backup diário.
- `/srv/cajubyte/compose.yaml`: todos os programas.
- `/srv/cajubyte/Caddyfile`: o https.
- `/srv/cajubyte/painel/`: o painel inicial.

### Robôs no n8n do servidor (10/12/2026)
- **Ligados:** Consulta pelo WhatsApp e Carteiro de e-mails.
- **Desligados (modelos, prontos para cada cliente):** os 14 robôs do kit + E-mails da agenda, E-mails de cobrança e recibo, Relatório mensal.
- Credenciais: Google Cajubyte, WAHA API (`WahaServidor0001`), SMTP Cajubyte.
- `cajubyte-estado` + `.timer` (5 em 5 min): manda discos, backup, temperatura… ao robô de consulta (senha em `/root/.cajubyte-estado-segredo`).
- O WhatsApp (WAHA, sessão `default`) manda as mensagens para o webhook `cajubyte-consulta` do n8n.

## Pendências
- [x] Ligar o OneDrive no servidor (rclone) para o backup ir à nuvem (feito 09/12).
- [x] Senha de app do Gmail na credencial **SMTP Cajubyte** do n8n (10/12).
- [x] API do GLPI ligada (só por chave), usuários `cajubyte-emergencia` e `n8n-robo` (10/12).
- [ ] (Opcional) Cloudflare Tunnel em `n8n.cajubyte.com.br`, só para os webhooks que precisam ser públicos.
- [ ] Reservar no roteador um IP fixo para o servidor.

## Como refazer a configuração (passo a passo)
Use isto se precisar reinstalar ou se algum programa voltar "zerado".

**0. Ligar o PC de casa ao Tailscale** (para acessar o servidor)
1. No PC, rode uma vez: `sudo tailscale set --operator=$USER` (no Claude: `!pkexec tailscale set --operator=odilon`).
2. Depois: `tailscale up`. Abra o link que aparecer e entre na conta do Tailscale.
3. Teste: `ssh odilon@100.x.y.z`.

**1. Entrar no servidor pelo teclado dele**
- Usuário `odilon`, senha do arquivo `config/segredos/senha-servidor.txt`.

**2. n8n** (https://HOST:8443)
- Na 1ª visita, pede e-mail, nome e senha. Preencha e pronto: essa é a conta dona.

**3. Monitor** (https://HOST:8445)
1. Escolha o banco **SQLite** e clique em Próximo. Espere cerca de 1 minuto.
2. Crie o usuário `odilon` com a senha.
3. Clique em "Adicionar novo monitor", tipo HTTP, e cadastre:
   - Painel: `http://painel:3000` (em Cabeçalhos coloque `{"Host":"HOST"}`);
   - n8n: `http://n8n:5678/healthz`;
   - WhatsApp: `http://waha:3000/ping`;
   - Cofre: `http://cofre:80/alive`;
   - GLPI: `http://glpi:80`;
   - Arquivos: `http://arquivos:80/health`.

**4. GLPI** (https://HOST:8447)
1. Entre com `glpi` / `glpi`.
2. Vá em Administração > Usuários e troque a senha do `glpi` (se quiser, troque o nome para `odilon`).
3. Desative os usuários `tech`, `normal` e `post-only`.
4. Em Configurar > Geral, coloque o idioma em Português (Brasil). No painel inicial, clique em "Disable demonstration".
- Se o GLPI ficar reiniciando sem parar (no log aparece `Permission denied` em `/var/glpi/files`), rode no servidor:
  `docker run --rm -v cajubyte_glpi_dados:/v alpine chown 33:33 /v /v/files` e depois `docker restart cajubyte-glpi-1`.

**5. Arquivos / Filebrowser** (https://HOST:8448)
1. Pegue a senha inicial: `docker logs cajubyte-arquivos-1 | grep -i password`.
2. Entre como `admin`, troque a senha e o nome de usuário para `odilon` em Configurações > Perfil.

**6. Cofre** (https://HOST:8446)
- Entre com sua conta. Novos usuários só por convite na página `/admin`, usando o `VW_ADMIN_TOKEN`.

**7. Avisos no celular (monitor)**
1. No monitor, vá em Configurações > Notificações > Configurar notificação.
2. Tipo **ntfy**, servidor `https://ntfy.sh`, tópico do arquivo `~/.config/claude-phone/topic`. Marque "Ativado por padrão" e "Aplicar em todos os monitores".
3. Crie um monitor do tipo **Push** chamado "Backup diário", com intervalo de 90000 segundos. Copie o código do link e grave em `/root/.kuma-push-backup` no servidor.

**8. Guardar tudo no cofre**
- Salve no Bitwarden cada login acima e as senhas da seção "Senhas".
