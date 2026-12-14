# Manual: como adicionar um cliente no Servidor Cajubyte

Atualizado em 09/12/2026. Use junto com o **Manual do Kit de Automações**, que explica cada robô em detalhe.

**Resumo:** cada cliente ganha uma pasta de documentos, uma empresa no GLPI, os robôs dele no n8n e, se contratar o atendente, um WhatsApp próprio. Tudo no mesmo servidor, separado por cliente.

Tempo total: de 30 minutos a 1 hora por cliente.

---

## Passo 0 — Antes de começar
- [ ] Contrato assinado e plano escolhido. Os modelos estão em `08-Modelos/Contratos`.
- [ ] Tailscale ligado no seu PC.
- [ ] Bitwarden aberto. Crie a pasta **Cajubyte/Clientes/Nome do Cliente**.

## Passo 1 — Pasta do cliente no seu PC (kit)
1. Abra a pasta `13-Kit-Automacoes`, clique com o botão direito e escolha **Abrir terminal aqui**.
2. Digite: `./novo-cliente.sh "Nome da Empresa"`
3. Digite os números dos planos contratados (ex.: `1 3`) e aperte Enter.
4. Preencha a **ficha.md** que foi criada em `clientes/nome-da-empresa/`.

Resultado: a ficha, a checklist de cada plano, as planilhas modelo e os robôs já com o nome do cliente.

## Passo 2 — Pasta de documentos no servidor
1. Abra https://arquivos.cajubyte.com.br e entre como `odilon`.
2. Entre em **Clientes** e clique em **Nova pasta**. Use o nome da empresa.
3. Dentro dela, crie as pastas: `Contrato`, `Documentos`, `Relatórios`.
4. Envie o contrato assinado para a pasta `Contrato`.

Tudo o que fica ali entra no backup diário, no HD e no OneDrive.

## Passo 3 — Empresa no GLPI (planos de Suporte e Plantão)
1. Abra https://chamados.cajubyte.com.br.
2. Vá em **Administração → Entidades → Adicionar**. O nome é o nome da empresa, e a entidade fica dentro da raiz.
3. Ligue o prazo do plano em **Administração → Regras → Regras de negócio para chamados**. Duplique a regra de um cliente do mesmo plano e troque a entidade.
   **Atenção:** o GLPI do servidor ainda está zerado. Os prazos, os tipos de problema e as regras foram montados no GLPI de teste do seu PC. Na primeira vez, peça ao Claude para rodar o `configurar_glpi.py` no servidor. Os prazos são:
   - Suporte Essencial: 1ª resposta em 4 h e solução em 9 h, só no horário do contrato;
   - Plantão 24h: 1ª resposta em 2 h e solução em 8 h, 24 horas por dia.
4. Para cada pessoa do cliente que vai abrir chamado, vá em **Administração → Usuários → Adicionar**:
   - **login** = o número de WhatsApp com DDI, ex.: `5579999999999`;
   - **entidade** = a empresa.
5. Contato que escrever pela primeira vez sem estar cadastrado entra "sem empresa" e você recebe um aviso. É só mudar a entidade dele.

> Dica: o script `configurar_glpi.py` do kit cria empresas e prazos de uma vez. Peça ao Claude para rodá-lo apontando para o GLPI do servidor.

## Passo 4 — WhatsApp do cliente (plano Atendente)
**Importante:** a versão grátis do WAHA aceita **1 número por "caixinha"**. A caixinha `default` do servidor é o WhatsApp de suporte da Cajubyte. Cada cliente com atendente precisa de uma caixinha própria.

**Criar a caixinha do cliente** (ou peça ao Claude: "crie o WAHA do cliente X"):
1. No servidor, copie o bloco `waha:` do arquivo `/srv/cajubyte/compose.yaml` e cole como `waha-nomecliente:`, mudando:
   - a porta: `127.0.0.1:3100:3000` (use 3101, 3102... para os próximos clientes);
   - a pasta: `./dados/waha-nomecliente:/app/.sessions`;
   - `WAHA_BASE_URL=https://wpp-nomecliente.cajubyte.com.br`.
2. No Cloudflare, crie o registro **A** `wpp-nomecliente` apontando para `100.x.y.z`, **sem** a nuvem laranja.
3. No `/srv/cajubyte/Caddyfile`, acrescente:
   ```
   wpp-nomecliente.cajubyte.com.br {
   	import cjb
   	redir / /dashboard 302
   	reverse_proxy 127.0.0.1:3100
   }
   ```
4. Rode: `cd /srv/cajubyte && docker compose --profile tailscale up -d && docker restart cajubyte-caddy-1`

**Conectar o número:**
1. Abra `https://wpp-nomecliente.cajubyte.com.br` e entre como `odilon`, com a mesma senha do WhatsApp do servidor.
2. Em **Sessions**, inicie a sessão `default` e clique no ícone de QR.
3. No celular do cliente: **WhatsApp → Aparelhos conectados → Conectar aparelho** e leia o QR.
4. O status deve ficar **WORKING** (verde).
5. No monitor, adicione um teste HTTP para `http://waha-nomecliente:3000/ping`.

Use um chip **só da empresa**, de preferência com WhatsApp Business. O WhatsApp no celular do cliente continua funcionando normalmente.

## Passo 5 — Robôs do cliente no n8n
1. Abra https://automacoes.cajubyte.com.br.
2. Clique em **Create → Import from file** e escolha cada arquivo da pasta `clientes/nome-da-empresa/fluxos/` do kit.
3. Em cada robô, abra o nó **⚙️ CONFIG** e preencha os dados do cliente: nome, número, horários, planilha. Siga as 6 regras do Manual do Kit, capítulo 6.
4. Credencial **WAHA API**:
   - endereço `http://waha-nomecliente:3000` (ou `http://waha:3000` para o WhatsApp da Cajubyte);
   - chave = a `WAHA_API_KEY` do servidor.
5. **Atendente:** no nó "Mensagem recebida", mude o **Caminho** para `cajubyte-atendente-nomecliente`. Depois, no WAHA do cliente, vá em **Configure → Webhooks** e coloque:
   - URL `http://n8n:5678/webhook/cajubyte-atendente-nomecliente`;
   - evento `message.any`.
6. Teste com o **seu número de teste** (modo `somente_numeros`) antes de ativar.
7. Ative o robô (botão **Active**) e acompanhe as execuções na primeira semana.

## Passo 6 — Monitor e avisos
1. Abra https://monitor.cajubyte.com.br e clique em **Adicionar novo monitor**.
2. Para cada coisa importante do cliente (WhatsApp, site, sistema), crie um teste. O aviso no celular já vem ligado.
3. Se quiser, coloque o cliente na página de status.

## Passo 7 — Senhas e entrega
- [ ] No Bitwarden, em **Cajubyte/Clientes/Nome do Cliente**: chip, contas, planilhas e acessos.
- [ ] Na ficha.md: o que foi instalado e quando.
- [ ] Envie o **resumo de entrega** ao cliente (modelo em `08-Modelos`).

---

## Tirar um cliente (fim de contrato)
1. **n8n:** desative os robôs dele. Não apague por 30 dias.
2. **WAHA:** em **Sessions**, faça **Logout**. Depois remova o bloco do cliente do `compose.yaml` e do `Caddyfile`, e o registro no Cloudflare.
3. **GLPI:** desative os usuários do cliente. O histórico de chamados fica guardado.
4. **Arquivos:** entregue ao cliente uma cópia dos dados dele (LGPD). Depois mova a pasta para `Clientes/_Encerrados`.
5. **Bitwarden:** troque as senhas que você usava nas contas dele.

## Limites atuais
- **Os clientes não acessam o servidor diretamente.** Tudo só abre pelo Tailscale. O cliente fala com a Cajubyte pelo WhatsApp, e os robôs respondem.
- **Para receber avisos de sistemas de fora** (ex.: Asaas avisando que um pagamento caiu), é preciso ligar o **Cloudflare Tunnel** só para os endereços desses avisos. Peça ao Claude quando chegar a hora.
- **Capacidade:** o servidor tem 12 GB de RAM. Cada WhatsApp extra usa cerca de 300–500 MB, o que dá para uns 10–15 clientes com atendente.
