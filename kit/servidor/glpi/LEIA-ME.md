# GLPI da Cajubyte (chamados)

Um GLPI só para todos os clientes. Cada cliente é uma **entidade** (empresa) e só vê os próprios chamados.
O n8n faz a ponte com o WhatsApp (fluxos `glpi-suporte-whatsapp.json` e `glpi-avisos.json`).

## Instalar
1. `openssl rand -hex 16` → crie `.env` com `GLPI_DB_PASSWORD=<valor>` (chmod 600).
2. `docker compose up -d` (precisa da rede do n8n: ajuste `n8n-local_default` no compose para o nome da rede do servidor).
3. Primeiro acesso: troque/desative os usuários padrão (`glpi`, `tech`, `normal`, `post-only`) e crie o seu admin:
   `docker exec <glpi> php bin/console user:create odilon -p '<senha>'` e `user:grant odilon -p 4 -e 0 -r`.
4. Crie o usuário do robô (`n8n-robo`, perfil Super-Admin) e ligue a API (Configurar > Geral > API).
   **Atenção:** os tokens (app_token do cliente da API e api_token do usuário) ficam **criptografados** no banco —
   gere-os pela tela do GLPI (ou com GLPIKey) e guarde no Bitwarden.
5. Rode `python3 configurar_glpi.py <arquivo .env com GLPI_URL, GLPI_APP_TOKEN, GLPI_USER_TOKEN>`.
   Pode rodar de novo quando quiser: ele não duplica nada.

## O que o configurar_glpi.py cria
- Empresa raiz "Cajubyte" + clientes (lista `CLIENTES` no topo: cliente → plano).
- Tipos de problema (impressora, internet, e-mail, senha, vírus…).
- Calendários: atendimento do contrato (seg–sex 18–21h, sáb 8–12h) e 24 horas (Plantão).
- Prazos (SLA): Suporte Essencial 1ª resposta 4 h / solução 9 h; Plantão 24h 1ª resposta 2 h / solução 8 h.
- Regra por cliente que aplica o prazo do plano ao abrir o chamado.
- Origens "WhatsApp" e "Formulário"; pesquisa de satisfação ao fechar.
- Webhooks do GLPI → n8n (chamado novo/alterado, resposta do técnico, solução), enviados como JSON.

## Cuidados (aprendidos nos testes de 09/12/2026)
- **Fuso horário:** `php-fuso.ini` + `TZ` no banco. Sem isso o GLPI grava em UTC (3 h adiantado) e os prazos saem errados.
- **local_define.php:** libera o GLPI para mandar avisos ao n8n na rede interna do Docker (o padrão bloqueia).
- **Nota da pesquisa (TicketSatisfaction):** na API, o "id" é o **número do chamado** e o `tickets_id` precisa ir no corpo.
- **Tema:** `temas/cajubyte.scss` (cores da marca). Escolha em Preferências > Personalização > Paleta.
