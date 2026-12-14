# Manual do Kit de Automações Cajubyte

Este manual explica **tudo** o que existe no kit, para você conseguir instalar, mudar e consertar as automações sozinho.
Leia os capítulos 1 e 2 uma vez com calma. Depois use o resto como consulta: vá direto ao capítulo do que precisa.

**Versão:** 09/12/2026 · n8n 2.48.8 · WAHA (WhatsApp HTTP API)

---

# 1. Entendendo as peças (sem tecniquês)

Pense numa automação como uma **linha de produção**: algo chega numa ponta, passa por estações e sai pronto na outra.

| Peça | O que é, em palavras simples |
|---|---|
| **n8n** | O "programa das automações". É ele que roda as linhas de produção. Você abre no navegador. |
| **Fluxo** (workflow) | Uma linha de produção completa. Ex.: "Cobrança automática". |
| **Nó** (node) | Cada caixinha do fluxo. Uma recebe a mensagem, outra decide, outra envia. |
| **Gatilho** (trigger) | A primeira caixinha: o que faz o fluxo começar. Pode ser um **horário** (todo dia 9h) ou uma **chegada** (chegou mensagem). |
| **⚙️ CONFIG** | Caixinha que eu criei em todos os fluxos com as informações do cliente. **É a única que você precisa mudar** na maioria dos casos. |
| **WAHA** | O "celular virtual". Fica conectado ao WhatsApp do cliente (como o WhatsApp Web) e deixa o n8n mandar e receber mensagens. |
| **Sessão** (WAHA) | Um número de WhatsApp conectado ao WAHA. Cada cliente = uma sessão. |
| **Webhook** | Um "endereço de entrega". O WAHA entrega cada mensagem recebida nesse endereço, e o n8n acorda o fluxo. |
| **Credencial** | Uma senha guardada **dentro do n8n**, de forma segura (chave do WAHA, acesso ao Google). Não fica escrita no fluxo. |
| **Docker** | Uma "caixa" que roda programas prontos (n8n, WAHA) sem precisar instalar um por um. |
| **Servidor / VPS** | Um computador alugado na internet, ligado 24 h. É onde o n8n e o WAHA do cliente vão morar. |
| **Google Sheets** | Planilha do Google. Funciona como o "caderno" das automações: agenda, cobranças, chamados. |
| **Conta de serviço** | Um "usuário robô" do Google. Você compartilha a planilha com ele, como faria com uma pessoa, e o n8n consegue ler e escrever. |

## Como as peças conversam

1. O cliente do seu cliente manda "oi" no WhatsApp.
2. O **WAHA** recebe e entrega no **webhook** do n8n.
3. O **fluxo** acorda: o nó ⚙️ CONFIG fornece as informações da empresa, o nó "Decidir resposta" escolhe o que responder.
4. O nó de envio pede ao **WAHA** para mandar a resposta (usando a **credencial** WAHA API).

Nos fluxos com horário (cobrança, lembrete, monitoramento) o começo é o **relógio** em vez do WhatsApp, e os dados vêm da **planilha**.

---

# 2. O que tem na pasta do kit

Pasta: `Documentos/Campanha-Pequenas-Empresas/13-Kit-Automacoes/`

| Item | Para que serve |
|---|---|
| `README.md` | Resumo de 1 página |
| `MANUAL-DO-KIT.md` / `.pdf` | Este manual |
| `novo-cliente.sh` | Cria a pasta de um cliente novo (capítulo 4) |
| `planos/` | Passo a passo (checklist) de cada plano, de 01 a 06 |
| `n8n-fluxos/*.json` | As 5 automações prontas para importar no n8n |
| `n8n-fluxos/_gerar_fluxos.py` | O "molde" que gera os 5 arquivos .json (capítulo 14) |
| `modelos/*.csv` | Planilhas modelo: agenda, cobranças, chamados |
| `scripts-windows/` | Diagnóstico do PC e auditoria de segurança (capítulo 12) |
| `servidor/` | Instalação do n8n + WAHA no servidor do cliente (capítulo 11) |
| `clientes/` | Uma pasta por cliente; `_MODELO` é a base |
| `gerar_manual.py` | Gera o PDF deste manual a partir do .md |

### Os fluxos

| Arquivo | Plano | Começa com | Precisa de |
|---|---|---|---|
| `atendente-whatsapp.json` | 03 Atendente | Mensagem no WhatsApp | WAHA |
| `lembrete-agenda.json` | 03 Atendente | A cada 15 min (10h, 18h e 20h) + respostas vindas do atendente | WAHA + planilha Agenda + Atendente |
| `cobranca-automatica.json` | 05 Cobrança | Seg a sáb às 9h | WAHA + planilha Cobrancas |
| `monitoramento-plantao.json` | 02 Plantão 24h | A cada 5 minutos | WAHA |
| `chamados-suporte.json` | 01 Suporte | Formulário/chamado | WAHA + planilha Chamados |
| `carteiro-email.json` | Todos (e-mail) | Pedido de outro robô ou formulário | SMTP (Gmail com senha de app) |
| `emails-agenda.json` | 03 Atendente | A cada 15 min | Carteiro + planilha Agenda (coluna email) |
| `emails-cobranca.json` | 05 Cobrança | Toda hora | Carteiro + planilha Cobrancas (coluna email) |
| `relatorio-mensal-cliente.json` | 01 Suporte | Dia 1 às 8h | Carteiro + GLPI |
| `consulta-whatsapp.json` | (Cajubyte) | Mensagem no grupo / "Mensagens para mim" | WAHA + estado do servidor |

Os outros robôs (GLPI, fila, PCs, mensalidades, Asaas…) estão no capítulo 10.

---

# 3. Seu ambiente de testes (no seu PC)

No seu computador já rodam o n8n e o WAHA. **Use para estudar e testar antes de mexer no cliente.**

| O quê | Endereço | Observação |
|---|---|---|
| n8n | http://localhost:5678 | Em português. Login com o seu e-mail. |
| Painel do WAHA | http://localhost:3000/dashboard | Usuário `wahaadmin`; a senha está no Bitwarden (ou veja abaixo) |
| Documentação do WAHA | http://localhost:3000/ | Lista de todos os comandos do WAHA |

Os dois ligam sozinhos quando o PC liga.

### Comandos úteis (no terminal)

| Para… | Digite |
|---|---|
| Ver se estão ligados | `docker ps` |
| Reiniciar o n8n | `docker restart n8n-local-n8n-1` |
| Reiniciar o WAHA | `docker restart waha-local` |
| Ver a chave da API do WAHA | `docker inspect waha-local \| grep WAHA_API_KEY` |
| Ver a senha do painel do WAHA | `docker inspect waha-local \| grep WAHA_DASHBOARD_PASSWORD` |
| Ver erros do n8n | `docker logs --tail 50 n8n-local-n8n-1` |

### Endereços entre eles (importante!)

O n8n e o WAHA estão na mesma "rede interna" do Docker, então um chama o outro **pelo nome**, não por "localhost":

| De → Para | Endereço a usar |
|---|---|
| n8n → WAHA (no seu PC) | `http://waha-local:3000` |
| WAHA → n8n (no seu PC) | `http://n8n:5678/webhook/...` |
| n8n → WAHA (servidor do cliente) | `http://waha:3000` (já é o padrão no ⚙️ CONFIG) |
| WAHA → n8n (servidor do cliente) | `http://n8n:5678/webhook/...` |

Então, **para testar no seu PC**, troque no ⚙️ CONFIG `waha_url: 'http://waha:3000'` por `waha_url: 'http://waha-local:3000'`.

Os modelos já estão importados no seu n8n com o nome "(MODELO)", **desligados**. Pode mexer à vontade; se estragar, reimporte (capítulo 5).

---

# 4. Do contrato à entrega: o roteiro geral

1. **Fechou o contrato** → rode o `novo-cliente.sh` (abaixo).
2. Preencha a **ficha.md** do cliente. Senhas só no **Bitwarden** (pasta com o nome do cliente).
3. Abra o arquivo do plano dentro da pasta do cliente (ex.: `03-Atendente-WhatsApp.md`) e siga a checklist.
4. Se o plano usa WhatsApp/automação: prepare o **servidor** (capítulo 11) e conecte o **WhatsApp** (capítulo 8).
5. **Importe** os fluxos da pasta `fluxos/` do cliente (capítulo 5).
6. Preencha o **⚙️ CONFIG** (capítulo 6) e as **credenciais** (capítulo 7).
7. **Teste** com o seu número (capítulo 9) e **ative**.
8. Acompanhe a primeira semana e entregue o resumo por escrito.

### Criar a pasta do cliente

1. Abra o **Dolphin** na pasta `13-Kit-Automacoes`, clique com o botão direito num espaço vazio → **Abrir terminal aqui**.
2. Digite (com as aspas): `./novo-cliente.sh "Café São José"`
3. Ele mostra a lista de planos. Digite os números contratados separados por espaço, ex.: `1 3`, e aperte Enter.

Resultado: `clientes/cafe-sao-jose/` com a ficha, o passo a passo dos planos, as planilhas modelo e a pasta `fluxos/` com as automações já com o nome do cliente.

Os fluxos da pasta do cliente são **cópias**: importar eles **não** apaga o modelo.

| Número | Plano | Fluxos copiados |
|---|---|---|
| 1 | Suporte Essencial | chamados-suporte |
| 2 | Plantão 24h | monitoramento-plantao |
| 3 | Atendente WhatsApp | atendente-whatsapp + lembrete-agenda |
| 4 | Empresa Protegida | (só checklist + script de segurança) |
| 5 | Cobrança no Automático | cobranca-automatica |
| 6 | Presença Digital | (só checklist) |

---

# 5. Importar um fluxo no n8n

1. Abra o n8n (local: http://localhost:5678; cliente: https://endereço-do-cliente).
2. Na tela inicial, clique em **Criar fluxo de trabalho** (ou o **+**).
3. No canto superior direito, clique nos **três pontinhos (…)** → **Importar do arquivo**.
4. Escolha o arquivo `.json` (da pasta `fluxos/` do cliente).
5. O fluxo aparece. Clique em **Salvar** (ou Ctrl+S).

Caixinhas com um **triângulo vermelho** precisam de credencial. Isso é normal após importar (capítulo 7).

### Reimportar o modelo no SEU PC (se estragou o modelo)

No terminal, na pasta `n8n-fluxos`:

`for f in *.json; do docker cp $f n8n-local-n8n-1:/tmp/$f; docker exec n8n-local-n8n-1 n8n import:workflow --input=/tmp/$f; done`

Os modelos têm um número de identificação fixo, então isso **substitui** os modelos antigos, sem duplicar.

---

# 6. Preenchendo o ⚙️ CONFIG

Dê **dois cliques** na caixinha **⚙️ CONFIG**. Aparece um texto assim:

> `empresa: 'Café Exemplo',`
> `whatsapp_dono: '5579999999999@c.us',`

### As 6 regras para não quebrar nada

1. **Mude só o que está entre aspas simples** `' '`, ou os números.
2. **Não apague** as vírgulas do fim da linha, nem os `{ }` e `[ ]`.
3. Se o seu texto tiver um apóstrofo (ex.: d'água), escreva `d\'água`.
4. Para **quebrar linha** dentro de uma mensagem, use `\n`. Para **negrito** no WhatsApp: `*texto*`. Itálico: `_texto_`.
5. Linhas que começam com `//` são comentários: não fazem nada, só explicam.
6. Depois de mudar: feche a caixinha e clique em **Salvar**.

### Formato do número de WhatsApp

Sempre: **55 + DDD + número + `@c.us`**, sem espaços nem traços.
Ex.: (79) 99876-5432 → `'5579998765432@c.us'`

Atenção: alguns números antigos de outros estados não têm o 9 a mais no WhatsApp. Se a mensagem não chegar, teste sem o 9 depois do DDD.

Nas **planilhas** o número pode ser escrito de qualquer jeito, ex. (79) 99876-5432: o fluxo limpa sozinho e coloca o 55.

### Conferir se ficou certo

Dentro da caixinha, clique em **Testar etapa** (ou "Execute step"). Se aparecer à direita a lista com os seus dados, está certo. Se aparecer erro em vermelho, geralmente é **vírgula ou aspas** faltando na linha indicada.

### Exemplo: adicionar uma opção no menu do atendente

Antes:

> `{ n: '4', titulo: 'Falar com uma pessoa', resposta: '...', avisar_dono: true },`

Adicione depois dela:

> `{ n: '5', titulo: 'Trabalhe conosco', resposta: 'Mande seu currículo para rh@empresa.com.br 📄' },`

### Exemplo: nova palavra-chave

Dentro de `palavras: [ ... ]`, adicione:

> `{ chaves: ['estacionamento','vaga'], resposta: 'Temos estacionamento gratuito ao lado. 🚗' },`

Use palavras **em minúsculas**. A resposta sai quando a mensagem do cliente **contém** qualquer uma delas.

---

# 7. Credenciais (as "senhas" do n8n)

## 7.1 WAHA API (todos os fluxos usam)

1. No n8n, menu da esquerda → **Credenciais** → **Adicionar credencial**.
2. Procure **Header Auth** (Autenticação por cabeçalho).
3. Preencha: **Nome da credencial** = `WAHA API` · **Name** = `X-Api-Key` · **Value** = a chave do WAHA.
   - No seu PC: veja com `docker inspect waha-local | grep WAHA_API_KEY` (o texto depois do `=`).
   - No cliente: o valor `WAHA_API_KEY` do arquivo `.env` do servidor.
4. Salve.
5. Em cada fluxo, abra cada caixinha de envio (ex.: "Responder cliente", "Aviso para o dono"), e em **Credencial** escolha `WAHA API`. Salve o fluxo.

## 7.2 Google Sheets (cobrança, lembrete, chamados)

Usamos uma **conta de serviço** (usuário robô). Você faz isso **uma vez** e usa para todos os clientes.

**No Google (uma vez só):**
1. Acesse **console.cloud.google.com** com a conta da Cajubyte.
2. Crie um projeto: "Cajubyte Automacoes".
3. Menu → **APIs e serviços** → **Biblioteca** → procure **Google Sheets API** → **Ativar**. Faça o mesmo com **Google Drive API**.
4. Menu → **IAM e administrador** → **Contas de serviço** → **Criar conta de serviço**. Nome: `n8n-cajubyte`. Conclua sem dar papéis.
5. Abra a conta criada → aba **Chaves** → **Adicionar chave** → **Criar nova chave** → **JSON**. Baixa um arquivo.
6. **Guarde esse arquivo no Bitwarden** (como anexo) e apague dos Downloads. Quem tem esse arquivo mexe nas planilhas compartilhadas.

**No n8n:**
1. Credenciais → Adicionar → **Google Service Account API**.
2. **Service Account Email**: o e-mail que termina em `iam.gserviceaccount.com` (está no arquivo, campo `client_email`).
3. **Private Key**: copie do arquivo o campo `private_key` inteiro (de `-----BEGIN PRIVATE KEY-----` até `-----END PRIVATE KEY-----`).
4. Salve com o nome `Google Cajubyte`.
5. Nos fluxos, na caixinha da planilha ("Ler planilha" / "Gravar na planilha"), escolha essa credencial.

**Para cada cliente:**
1. A planilha é criada no **Google do cliente** (os dados são dele, por causa da LGPD).
2. O cliente clica em **Compartilhar** e coloca o e-mail da conta de serviço (`robo@seu-projeto.iam.gserviceaccount.com`) como **Editor**.
3. Copie o **ID da planilha**: no link `https://docs.google.com/spreadsheets/d/`**`1AbCdEf...`**`/edit`, é o trecho entre `/d/` e `/edit`. Cole em `planilha_id` no ⚙️ CONFIG.

### Criar a planilha a partir do modelo

1. No Google Sheets: **Arquivo** → **Importar** → **Fazer upload** → escolha o `.csv` da pasta do cliente.
2. Escolha **Substituir planilha** e separador **Vírgula**.
3. **Renomeie a aba** (lá embaixo) exatamente como está no ⚙️ CONFIG: `Agenda`, `Cobrancas` ou `Chamados`.
4. Apague as linhas de exemplo (deixe a 1ª linha, a dos títulos).
5. **Não mude os títulos das colunas**: o fluxo procura por esses nomes.
6. Selecione a coluna de datas → **Formatar** → **Número** → **Texto simples**, para o Google não mudar o formato `dd/mm/aaaa`.

---

# 8. Conectando o WhatsApp do cliente (WAHA)

**Antes:** use um chip **só da empresa**, de preferência com WhatsApp Business. Avise o cliente que o WhatsApp do celular continua funcionando normalmente (como o WhatsApp Web).

1. Abra o painel do WAHA (seu PC: http://localhost:3000/dashboard · cliente: o endereço combinado no capítulo 11).
2. Se pedir, informe a **API Key** (a mesma da credencial).
3. Em **Sessions**, a sessão `default` já existe ou clique em **Start new**. Use o nome `default` (é o que está no ⚙️ CONFIG em `waha_sessao`). Se usar outro nome, mude lá também.
4. Clique no ícone de **câmera/QR**. No celular do cliente: WhatsApp → **Aparelhos conectados** → **Conectar aparelho** → leia o QR.
5. O status deve virar **WORKING** (verde).

### Ligar o webhook (só para o Atendente)

1. No n8n, abra o fluxo do atendente, dê dois cliques em **Mensagem recebida (WAHA)**.
2. Clique em **URL de produção** e copie. Ela termina em `/webhook/cajubyte-atendente`.
3. Troque o começo pelo endereço interno: `http://n8n:5678/webhook/cajubyte-atendente`.
4. No painel do WAHA, na sessão → **Configure** (engrenagem) → **Webhooks** → **Add**:
   - **URL**: o endereço acima.
   - **Events**: marque **`message.any`**. Esse evento inclui as mensagens enviadas pela equipe; é assim que o robô sabe quando ficar quieto.
5. Salve. A sessão reinicia sozinha.

**Dois atendentes no mesmo servidor?** Cada cliente precisa de um caminho diferente: na caixinha "Mensagem recebida", mude o **Caminho** (Path) para `cajubyte-atendente-cafe`, `cajubyte-atendente-loja` etc., e use o caminho certo no webhook de cada sessão.

---

# 9. Testar, ativar e acompanhar

### Testar antes de ativar

- **Fluxos de horário** (cobrança, lembrete, monitor): clique em **Testar fluxo** embaixo. Ele roda na hora, sem esperar o horário. Use o **seu número** na planilha para ver a mensagem chegar.
- **Atendente**: com o fluxo aberto, clique em **Testar fluxo** e mande uma mensagem de outro celular. Mas atenção: no modo teste o endereço é `/webhook-test/...`. Para testar assim, coloque esse endereço no webhook do WAHA temporariamente. Mais simples: **ative** e teste de verdade (passo abaixo).

### Ativar

Botão **Ativo/Inativo** no topo do fluxo → ligado (verde). A partir daí roda sozinho.

### Acompanhar (o que aconteceu?)

- Aba **Execuções** (no topo do fluxo, ou no menu da esquerda): lista cada vez que o fluxo rodou.
- Verde = deu certo. Vermelho = erro. Clique para ver **em qual caixinha** parou e a mensagem de erro.
- Dica: clique numa caixinha da execução para ver **o que entrou e o que saiu** dela.

### Receber aviso quando algo der erro

Em cada fluxo: **⋯** → **Configurações** → **Fluxo de erro**. Você pode criar um fluxo simples, "Gatilho de erro" + envio pelo WAHA para o seu número, e escolher ele aqui. Assim você sabe do problema antes do cliente.

---

# 10. Cada fluxo em detalhe

## 10.1 Atendente no WhatsApp

**O que faz:**
- Primeira mensagem do dia (ou após 12 h sem falar) → boas-vindas + menu.
- Número do menu (ou o título exato) → a resposta daquela opção.
- Mensagem com palavra-chave → a resposta da palavra-chave.
- Qualquer outra coisa → "Não entendi" + menu.
- Fora do horário → a resposta + o aviso de fora do horário.
- Opções com `avisar_dono: true` → avisa o dono no WhatsApp com o link da conversa, e o robô **fica quieto** naquele chat por `pausa_humano_horas`.
- Alguém da equipe responde pelo celular → o robô fica quieto naquele chat pelo mesmo tempo.
- Ignora **grupos** e **status**.
- Opção com `fila: true` ("Falar com uma pessoa") → o cliente **entra na fila** e recebe a posição e o tempo estimado (seção 10.7).
- Mensagem sem a **senha do endereço** ou vinda de **outro número de WhatsApp** → ignorada (capítulo 17).

**Campos do ⚙️ CONFIG:**

| Campo | Exemplo | O que é |
|---|---|---|
| `empresa` | `'Café Exemplo'` | Nome mostrado nas mensagens |
| `waha_url` | `'http://waha:3000'` | Endereço do WAHA (capítulo 3) |
| `waha_sessao` | `'default'` | Nome da sessão do WhatsApp |
| `whatsapp_dono` | `'5579…@c.us'` | Quem recebe os avisos |
| `horario` | `{ dias: [1,2,3,4,5,6], abre: 8, fecha: 18 }` | Dias: 0 = domingo, 1 = segunda … 6 = sábado. Horas cheias. |
| `pausa_humano_horas` | `2` | Tempo de silêncio do robô depois que um humano assume |
| `boas_vindas` | texto | 1ª mensagem |
| `fora_horario` | texto | Aviso fora do horário |
| `menu` | lista | Opções numeradas (`n`, `titulo`, `resposta`, `avisar_dono`) |
| `palavras` | lista | Palavras-chave (`chaves`, `resposta`) |
| `segredo_webhook` | `'a1b2…'` (32 letras/números) | Senha do endereço. A mesma vai no fim da URL do webhook no WAHA: `…/cajubyte-atendente?segredo=a1b2…` |
| `numero_da_empresa` | `'5579…'` | Número do WhatsApp **desta** empresa. Trava contra responder pelo número errado |
| `fila_url` | `'http://localhost:5678/webhook/fila-atendimento-acao'` | Endereço do robô da fila (vazio = sem fila) |
| `fila_chave` | `'c3d4…'` | Chave da fila **desta** empresa (a mesma cadastrada no robô da fila) |
| `agenda_url` | `'http://localhost:5678/webhook/cajubyte-agenda-resposta'` | Endereço do robô da agenda (seção 10.2). Vazio = empresa sem agenda |
| `agenda_chave` | `'e5f6…'` | A mesma `chave` do ⚙️ CONFIG da agenda |
| `teste_no_proprio_numero` | `false` | **Só para teste.** `true` = o robô responde ao que você escreve na conversa **"Você"** (consigo mesmo) do WhatsApp da empresa. Use junto com `somente_numeros` = o número da empresa. **Nunca deixe `true` em cliente** |

**Respostas da agenda:** quando a mensagem parece uma resposta ao pedido de confirmação (*1*, *2*, *3*, "sim", "confirmo", "remarcar", "cancelar", "não vou"…), o atendente pergunta primeiro ao robô da agenda. Se aquele número tem horário **aguardando resposta**, quem responde é a agenda (e a planilha é atualizada). Se não tem, segue o menu normal — por isso o *1* de quem não tem horário continua sendo "Horário e endereço". Isso vale até quando o robô está em pausa (equipe conversando).

**Limitações (para explicar ao cliente):** ele não "entende" frases como uma pessoa: funciona por número e palavra-chave. Não agenda sozinho na planilha: a opção "Agendar" avisa a equipe, que confirma.
Ideia de upgrade futuro: ligar uma IA para respostas livres (cobrar à parte).

## 10.2 Agenda: confirmação em 2 etapas + lembrete

**Para quê:** diminuir faltas. O cliente confirma, remarca ou cancela pelo WhatsApp, e a planilha se atualiza sozinha.

**Visual das mensagens:** cada aviso chega como um "cartão" organizado, no estilo das clínicas grandes: título `[Empresa] Confirmação de horário`, apresentação da assistente, data 📅, horário 🕒, serviço 💼, local 📍 com telefone, orientações e rodapé. No fim, as opções numeradas:
*1* – ✅ *Confirmar presença* · *2* – 🔁 *Remarcar* · *3* – ❌ *Cancelar*. O cliente responde com o número (ou escreve "confirmo", "cancelar", "não vou"… que também vale).
Os campos `assistente`, `endereco`, `telefone`, `orientacoes` e `rodape` do ⚙️ CONFIG montam o cartão (deixe `''` para esconder uma linha).

> **E botões de toque?** Botões de verdade (como o "Confirmar Presença" de clínicas grandes) só existem na **API oficial do WhatsApp (Meta)**: exige empresa verificada, modelos de mensagem aprovados pela Meta e cobra por conversa. O WAHA (que usamos) não mostra botões. Enquetes até funcionam, mas parecem amadoras e **não são usadas** (decisão de 09/12/2026). Se um cliente quiser botões oficiais, é um upgrade à parte.

**Como funciona (horários padrão, todos mudam no ⚙️ CONFIG):**

| Quando | O robô faz |
|---|---|
| **10h da véspera** (`hora_pergunta`) | Pergunta a cada cliente de amanhã: *1* Confirmo · *2* Quero remarcar · *3* Cancelar. Status vira `aguardando resposta`. O dono recebe "pedi confirmação a N clientes" |
| Cliente responde | *1* → `confirmado` · *2* → `remarcar` (dono avisado; o robô fica quieto para a equipe combinar o novo horário) · *3* → `cancelado` (dono avisado). A resposta chega pelo **Atendente** |
| **18h** (`hora_lembrete`) | Lembrete **conforme a escolha**: confirmado → "te esperamos amanhã às…"; remarcar → "a equipe fala com você"; cancelado → nada. Quem ainda não respondeu recebe um **último aviso**. O dono recebe o **resumo de amanhã** (confirmados, remarcar, cancelados, sem resposta) |
| **20h** (`hora_prazo`) | Quem não respondeu tem o horário **cancelado** (`cancelado sem resposta`) e recebe: "liberamos o horário; se quiser remarcar, responda 2". O dono recebe a lista dos horários liberados |
| Depois do prazo | Se a pessoa responder *1* ou *2*, vira `remarcar` e o dono é avisado (o horário já tinha sido liberado) |

O robô acorda **a cada 15 minutos**, mas só lê a planilha entre `hora_pergunta` e uma hora depois do último horário. Ele **nunca manda a mesma mensagem duas vezes** (guarda o que já fez por 5 dias e anota na planilha). Quem entrar na planilha depois das 10h (mas antes do prazo) recebe a pergunta na rodada seguinte.

**Planilha (aba `Agenda`):** `data` (dd/mm/aaaa) · `hora` · `nome` · `whatsapp` · `servico` · `status`.
O robô cria sozinho as colunas `perguntado_em`, `respondido_em`, `lembrete_em` e `obs` na primeira vez que escreve.

| `status` na planilha | O que significa / o que o robô faz |
|---|---|
| vazio ou `agendado` | Horário novo: o robô vai perguntar na véspera |
| `aguardando resposta` | Pergunta enviada, esperando o cliente |
| `confirmado` | Recebe lembrete às 18h. **A equipe pode escrever `confirmado` à mão** (cliente que já confirmou no balcão): o robô não pergunta, só lembra |
| `remarcar` | Cliente quer outro horário. **A equipe combina e muda a linha** (nova data/hora e status vazio ou `confirmado`) |
| `cancelado` / `cancelado sem resposta` | Horário livre. O robô não manda mais nada |
| `erro no envio` | A mensagem não saiu (número sem WhatsApp, WAHA fora do ar). Veja a coluna `obs` e fale com o cliente |
| `atendido`, `faltou`, outro texto | O robô não mexe |

**Campos do ⚙️ CONFIG:**

| Campo | Exemplo | O que é |
|---|---|---|
| `planilha_id` / `aba` | `'1AbC…'` / `'Agenda'` | Planilha do cliente (seção 7.2) |
| `chave` | 32 letras/números | Senha entre o atendente e a agenda. A **mesma** vai em `agenda_chave` do atendente. Gere com `openssl rand -hex 16` |
| `dias_antes` | `1` | 1 = pergunta na véspera; 2 = dois dias antes |
| `hora_pergunta` / `hora_lembrete` / `hora_prazo` | `10` / `18` / `20` | Pode usar meia hora: `18.5` = 18h30. O prazo pode vir antes do lembrete (ex.: prazo 18, lembrete 20): aí não existe "último aviso" |
| `somente_numeros` | `['5579…']` | **Modo teste:** só fala com esses números da planilha |
| `avisar_dono` | `{ confirmou: false, remarcar: true, … }` | O que o dono recebe no WhatsApp |
| `assistente` / `endereco` / `telefone` / `orientacoes` / `rodape` | `'a assistente digital'`… | Montam o cartão (apresentação, 📍 local, dicas como estacionamento/antecedência, rodapé). `''` esconde |
| `textos` | — | Todas as mensagens. Podem usar `{nome}` (primeiro nome), `{nome_completo}`, `{data}`, `{hora}`, `{servico}`, `{empresa}`, `{quando}` ("amanhã"), `{prazo}` ("20h") e os blocos `{apresentacao}`, `{linha_servico}`, `{bloco_local}`, `{bloco_orientacoes}`, `{opcoes}` (as 3 opções numeradas), `{rodape}`. Texto vazio `''` = não manda |

**Ligar num cliente (checklist):**
1. Planilha criada a partir de `modelos/agenda-modelo.csv`, compartilhada com o robô do Google, colunas `data` e `hora` como **Texto simples**.
2. Importe `lembrete-agenda.json`. Nos 3 nós de planilha escolha a credencial **Google Cajubyte**; nos nós "Quem sou eu", "Conferir número" e "Enviar WhatsApp", a **WAHA API**.
3. Preencha o ⚙️ CONFIG (empresa, `whatsapp_dono`, `planilha_id`, `chave`, horários) e **ative**.
4. No **atendente** do mesmo cliente: `agenda_url` = URL de **produção** do nó "Resposta do cliente" (normalmente `http://localhost:5678/webhook/cajubyte-agenda-resposta`) e `agenda_chave` = a `chave`. Salve.
5. Teste com o **seu número** na planilha e em `somente_numeros` dos dois robôs (seção abaixo). Depois esvazie `somente_numeros`.

**Testar sem esperar o dia seguinte:** coloque uma linha com a data de **amanhã** e o seu número, e mude `hora_pergunta` para a hora atual (ex.: `8.5` às 8h40). Em até 15 min chega a pergunta. Responda *1*, *2* ou *3* e confira a planilha. Volte o horário depois.
⚠️ O botão "Testar fluxo" roda fora da janela de horário (não faz nada) e **não guarda a memória** do robô (pode repetir mensagens). Prefira o teste acima, com o fluxo ativado.
Se o seu número for o **mesmo** do WhatsApp da empresa, ligue `teste_no_proprio_numero: true` no atendente e responda na conversa **"Você"** do WhatsApp (desligue depois).

**Cuidados:**
- Cada empresa tem a **sua** agenda e a **sua** chave (mesmo padrão da fila, capítulo 17).
- Se o cliente mudar de ideia depois de responder, ele escreve normalmente e a equipe resolve (o robô só trata a primeira resposta).
- Não use o *1/2/3* do menu do atendente para outra coisa achando que conflita: a agenda só "pega" a mensagem de quem tem horário aguardando resposta.
- Se a equipe apagar ou reordenar linhas **exatamente** durante uma rodada, a anotação pode cair na linha errada. Evite mexer na planilha às 10h/18h/20h em ponto.

## 10.3 Cobrança automática

Seg a sáb às **9h** lê a aba `Cobrancas` e, para cada linha **não paga**, calcula quantos dias faltam ou passaram do vencimento:

| Situação | Chave em `mensagens` |
|---|---|
| Faltam 3 dias | `'-3'` |
| Vence hoje | `'0'` |
| 3 dias de atraso | `'3'` |
| 7 dias de atraso | `'7'` |

Quer outro dia? Adicione uma linha, ex.: `'15': 'Olá, {cliente}...'` para 15 dias de atraso. Quer tirar um? Apague a linha.
Variáveis: `{cliente}`, `{descricao}`, `{valor}`, `{vencimento}`, `{pix}`, `{link}`.

**Planilha:** `cliente` · `whatsapp` · `descricao` · `valor` (150 ou 1.200,50) · `vencimento` (dd/mm/aaaa) · `pago` (SIM / NÃO) · `link_pagamento` (opcional).

O que começa com "S" em `pago` conta como pago. **A equipe do cliente precisa marcar SIM** quando receber, senão a pessoa é cobrada de novo. **Com o robô da baixa automática (10.10), o SIM é marcado sozinho** e o `link_pagamento` também é preenchido sozinho.

Espera **20 segundos** entre uma mensagem e outra para não parecer spam (caixinha "Esperar 20s"). Com 100 cobranças no dia, isso leva cerca de 35 minutos: normal.

Domingo não envia. Se o vencimento cair num domingo, o lembrete "do dia" não sai. Ajuste a regra (`1-6` → `*`) se o cliente quiser.

## 10.4 Monitoramento (Plantão 24h)

A cada **5 minutos** acessa cada endereço de `alvos`. Se der erro **2 vezes seguidas** (cerca de 10 min), manda 🚨 FORA DO AR. Quando voltar, manda ✅ VOLTOU. Não repete o alerta a cada 5 minutos.

**Adicionar um alvo:** em `alvos`, adicione:

> `{ cliente: 'Loja X', nome: 'Loja virtual', url: 'https://lojax.com.br' },`

`avisar` aceita vários números: `['5579…@c.us', '5579…@c.us']`.

Ele só testa **endereços da internet** (sites, sistemas online). Para vigiar um computador ou servidor **dentro** da empresa, é preciso uma VPN ou um programa no local. Isso é um passo futuro.

## 10.5 Chamados de suporte (planilha — modo simples/reserva)

> **Recomendado agora:** o GLPI (seção 10.6). A planilha continua servindo para cliente muito pequeno ou enquanto não há servidor.

Recebe um chamado por um endereço (webhook), grava na aba `Chamados` com número automático (ex.: CH-261208-347) e avisa você no WhatsApp. Responde para quem enviou com o número do chamado.

**Como o cliente abre chamado:** a forma mais simples hoje é pelo seu WhatsApp de suporte, e você mesmo registra. Para automatizar, pode-se ligar um formulário (site ou Google Forms com um script) que envie para o endereço de produção, com os campos `cliente`, `contato`, `problema`.

**Planilha:** `numero` · `data` · `cliente` · `contato` · `problema` · `status` · `solucao` · `minutos`. Preencha `solucao` e `minutos` ao resolver: é isso que vira o **relatório mensal**.

## 10.6 Chamados no GLPI (WhatsApp ⇄ GLPI)

**A ideia:** um GLPI só, no servidor da Cajubyte, para **todos** os clientes. Cada cliente é uma **empresa (entidade)** e só vê os chamados dele. O n8n é a ponte com o WhatsApp.

**O que o cliente vive (pelo WhatsApp de suporte da Cajubyte):**
1. Manda o problema → recebe "✅ Chamado #12 aberto… Primeira resposta até 10/12 às 19:00".
2. Manda mais mensagens → vão para o **chamado aberto** ("Anotei no seu chamado #12"). Se escrever **novo**, abre outro.
3. Você assume o chamado no GLPI → ele recebe "👨‍💻 está em atendimento".
4. Você escreve um **acompanhamento** (não privado) → chega no WhatsApp dele.
5. Você coloca a **solução** → ele recebe a solução e o pedido de **nota de 1 a 5**.
6. Ele responde o número → o chamado **fecha** e a nota fica na pesquisa de satisfação do GLPI.
Se, depois de resolvido, ele escrever outra coisa, o chamado é **reaberto**.

**O que você recebe:** aviso de todo chamado novo (com prazo e link), de mensagens novas e de chamados reabertos.

**Peças:**

| Peça | Onde |
|---|---|
| Instalação do GLPI | `servidor/glpi/` (veja o `LEIA-ME.md` de lá) |
| Configuração automática | `servidor/glpi/configurar_glpi.py` (empresas, tipos de problema, prazos, regras, avisos) |
| Robô "Suporte pelo WhatsApp (GLPI)" | `n8n-fluxos/glpi-suporte-whatsapp.json` |
| Robô "Avisos do GLPI" | `n8n-fluxos/glpi-avisos.json` |
| Tema com as cores da Cajubyte | `servidor/glpi/temas/cajubyte.scss` |

**Prazos (SLA) já configurados:** Suporte Essencial — 1ª resposta 4 h / solução 9 h, contadas só no horário do contrato (seg–sex 18–21h, sáb 8–12h). Plantão 24h — 1ª resposta 2 h / solução 8 h, 24 horas por dia. Cada cliente recebe o prazo do **plano dele** por uma regra criada pelo `configurar_glpi.py`.

**Cadastrar um cliente novo no GLPI:** abra `configurar_glpi.py`, acrescente em `CLIENTES` a linha `"Nome da Empresa": "Suporte Essencial",` e rode o script de novo (ele não duplica nada).

**Contato novo pelo WhatsApp** entra "sem empresa" e você recebe um aviso ⚠️. No GLPI: **Administração → Usuários →** o número → mude a **entidade** para a empresa certa. Da próxima vez ele já cai na empresa certa.

**Contato novo com mensagens coladas (correção de 09/12/2026):** na 1ª vez que alguém escreve, o robô cadastra a pessoa no GLPI. Se chegarem 2 mensagens ao mesmo tempo, as duas tentavam cadastrar e a 2ª se perdia; agora o robô reaproveita o cadastro recém-feito. Teste da homologação: "contato NOVO manda 2 mensagens coladas".

**Bom saber:** o GLPI manda os avisos ao n8n a cada ~1 minuto (não é instantâneo). Acompanhamentos **privados** não vão para o cliente — use-os para anotações internas.

## 10.7 Fila do atendente (painel + extensão)

**Para que serve:** a recepção vê, ao vivo, quem pediu "Falar com uma pessoa" no WhatsApp, há quanto tempo espera, e a **espera média**.

**O que o cliente recebe:** "Certo! Já chamei alguém da equipe… 📋 Você é o *2º* da fila. Tempo estimado de espera: *cerca de 6 min*."

**O painel** (`https://SEU-N8N/webhook/fila-atendimento?chave=CHAVE-DA-EMPRESA`):
- Cartões com posição, nome, telefone, mensagem, tempo esperando e **previsão** de cada um.
- Cores: verde → **amarelo** depois de 5 min → **vermelho piscando** depois de 15 min.
- Topo: **espera média** (últimos 20 atendimentos), **estimativa para quem chegar agora** e **atendidos hoje**.
- Botões: **Atendido** (conta na média), **WhatsApp** (abre a conversa), **remover** (tira sem contar na média).
- Som quando alguém entra. Pode ficar aberto em tela cheia num PC/tablet da recepção.

**Clicou sem querer? Desfazer:**
- Depois de **Atendido** ou **remover**, aparece embaixo um aviso com o botão **Desfazer** por **15 segundos**. Clicou → a pessoa volta para a fila **no mesmo lugar** (pela hora em que chegou) e o registro sai da média e da contagem de "atendidos hoje".
- Passou o aviso? Vá na aba **Histórico** → botão **↩️ Voltar para a fila** ao lado da pessoa. Vale por até **60 min** (`desfazer_ate_min`).
- Quem **expirou** (ficou esquecido) não tem desfazer: se ela voltar a escrever, entra na fila de novo normalmente.

**Aba Histórico:**
- Cada pessoa que passou pela fila: nome, telefone, mensagem, **hora que chegou**, **hora que saiu**, **quanto esperou** e o resultado:
  **atendido** (pelo painel ou *respondido no WhatsApp*), **removido**, **expirou** ou **desfeito** (apagadinho, não conta).
- Filtros: hoje · ontem e hoje · 7 dias · 30 dias. No topo, o resumo do período: atendidos, removidos, expirados e espera média.
- Guarda os últimos **2000** registros (`historico_max`). Cada empresa só vê o próprio histórico.

**Saída automática da fila:** quando alguém da equipe **responde pelo celular**, a pessoa sai da fila sozinha (conta como atendida).

**Extensão (Firefox e Chrome)** — pasta `fila-atendimento/extensao/`:
- Número de pessoas esperando no ícone (verde/amarelo/vermelho pela maior espera).
- Aviso na tela quando alguém novo entra (clique no aviso → abre o painel).
- Clique no ícone → painel; botão **Abrir em janela fixa** → janelinha que fica sempre aberta.
- Instalar: **Chrome/Edge:** `chrome://extensions` → Modo do desenvolvedor → **Carregar sem compactação** → pasta `extensao`. **Firefox:** `about:debugging` → Este Firefox → **Carregar extensão temporária** → `manifest.json`.
- Configurar: ícone → ⚙️ → cole o link do painel → **Salvar e testar**. Ou deixe um arquivo `config-local.json` na pasta (`{ "painel": "link" }`) para já vir configurada.

**Campos do ⚙️ CONFIG da fila:**

| Campo | O que é |
|---|---|
| `empresas` | Lista `{ id, nome, chave }` — **uma linha por empresa**, cada uma com chave própria |
| `atendentes` | Quantas pessoas atendem ao mesmo tempo (divide a estimativa) |
| `media_ultimos` | Quantos atendimentos entram na média (20) |
| `alerta_amarelo_min` / `alerta_vermelho_min` | Quando o cartão muda de cor (5 / 15) |
| `expira_horas` | Quem ficou esquecido sai sozinho (8 h, não conta na média) |
| `desfazer_ate_min` | Até quantos minutos dá para desfazer pelo Histórico (60) |
| `historico_max` | Quantos registros o histórico guarda (2000) |

**Atenção:** reimportar o robô da fila **zera a fila, a média e o histórico** (eles ficam guardados dentro do robô).

**Por que ninguém some da fila (correção de 09/12/2026):** o robô guarda a fila na própria memória, e o n8n regrava essa memória **inteira** no fim de cada uso. Antes, até uma simples consulta do painel (a cada 5 s) regravava tudo. Se alguém entrasse na fila no mesmo instante, essa entrada era apagada: num teste com o painel aberto, só 1 de 15 pessoas ficou. Agora **consultar não grava nada**; só entrar, atendido, remover e desfazer gravam. O teste de homologação "painel consultando sem parar enquanto 15 pessoas entram" garante isso.
- Efeito colateral aceitável: quando uma empresa é suspensa, o **painel aberto** pode levar até 5 min para mostrar o aviso. A fila deixa de aceitar gente em até 1 min.
- Ao mexer no robô da fila: **nunca** escreva na memória (`G`, `st`) em consultas (`painel`, `dados`, `historico`).

## 10.8 Mensalidades e suspensão de quem não paga

**Robôs:** "Cajubyte – Mensalidades e suspensão" (`mensalidades-cajubyte.json`) + "Cajubyte – Situação dos clientes" (`situacao-clientes.json`).
**Planilha:** *Clientes* (modelo em `modelos/clientes-cajubyte-modelo.csv`) — colunas `cliente | whatsapp | plano | valor | vencimento | pago | fluxos | status`.

**O que acontece sozinho (todo dia às 9h):**

| Dias em relação ao vencimento | O que o robô faz |
|---|---|
| 3 dias antes e no dia | Lembrete educado com o Pix |
| **5 dias** de atraso | Aviso: "regularize em até 5 dias para não interromper" |
| **10 dias** de atraso | **Suspende:** desliga os robôs do cliente (coluna `fluxos`), bloqueia a **fila** e o **suporte (GLPI)** dele, marca `status = suspenso` e avisa o cliente |
| Você marca **pago = SIM** | **Reativa** tudo, marca `status = ativo` e agradece |

Você recebe no WhatsApp um resumo do que foi feito no dia.

**O que o cliente suspenso vê:**
- Robôs dele (atendente, lembretes, cobrança): param de responder.
- **Painel da fila:** "⛔ Fila suspensa por pendência na mensalidade". A extensão mostra o mesmo aviso.
- **Suporte pelo WhatsApp:** recebe "O suporte… está temporariamente suspenso por pendência na mensalidade" e **nenhum chamado é aberto**. Você recebe um aviso ⛔ com a mensagem dele (para decidir se atende mesmo assim, ex.: emergência).
- **Nada é apagado:** planilhas, histórico, chamados e o WhatsApp dele continuam dele (contrato, cláusula 3.3).

**Regra importante: o MESMO NOME em todo lugar.** O nome na coluna `cliente` da planilha tem de ser igual ao nome da empresa na **fila** (`empresas → nome`) e no **GLPI** (entidade). Maiúsculas, acentos e espaços não importam ("Café São José" = "cafe sao jose").

**Comandos do dia a dia:**
- **Cliente pagou:** planilha → `pago = SIM` (e atualize o `vencimento` para o próximo mês). Para reativar **na hora** (sem esperar as 9h): n8n → robô Mensalidades → **Executar fluxo**.
- **Suspender na mão** (ex.: acordo quebrado): planilha → `status = suspenso` → Executar fluxo.
- **Dar mais prazo a alguém:** mude o `vencimento` dele na planilha.
- **Mudar os dias (5/10) ou os textos:** ⚙️ CONFIG do robô Mensalidades (`dias_aviso`, `dias_suspensao`, `mensagens`). Lembre de manter igual ao contrato.
- **Mudar o texto que o cliente suspenso recebe no suporte:** ⚙️ CONFIG do suporte GLPI → `msg_suspenso`.

**Instalação (uma vez):**
1. Importe e **ative** "Situação dos clientes". No ⚙️ CONFIG, troque o `segredo` (`openssl rand -hex 16`).
2. Coloque o mesmo segredo em `situacao_segredo` no ⚙️ CONFIG de: **Mensalidades**, **Fila** e **Suporte GLPI**.
3. Mensalidades: credenciais **WAHA API**, **Google Cajubyte** e **n8n API** (Configurações → n8n API → criar chave; Header Auth `X-N8N-API-KEY`).
4. Na planilha, coluna `fluxos`: os códigos dos robôs de cada cliente (o código fica na barra de endereço do n8n: `…/workflow/CODIGO`), separados por vírgula.
5. Ative o robô Mensalidades.

**Segurança:** a lista de suspensos só é lida/alterada com o segredo. Se o robô "Situação" estiver desligado ou fora do ar, **ninguém é bloqueado** (é melhor atender um devedor do que travar um cliente em dia), e o resumo do dia avisa você.

## 10.9 Monitoramento dos PCs (vigia + painel central)

**A ideia:** um **vigia** leve em cada PC do cliente confere a saúde do computador a cada 2 horas e manda um resumo para o n8n. O n8n compara com a vez anterior e **avisa você no WhatsApp só quando algo muda ou piora**. Um **painel** mostra todos os PCs de todos os clientes.

**O que você recebe no WhatsApp (exemplos):**
> 🖥️ *Café São José* – PC-RECEPCAO (👤 maria)
> ⛔ Unidade C:: 12 GB livres de 240 GB (5%)
> 🚩 *ACESSO REMOTO* instalado: AnyDesk (por maria)
> 🚨 'CAFE\estagiario' entrou no grupo 'Administradores' (por maria)

| Situação | Aviso no WhatsApp? |
|---|---|
| PC novo entrou no monitoramento | Sim |
| Algo ficou **vermelho** (disco quase cheio, antivírus desligado, firewall desligado, Windows sem atualizar há 45 dias, tela azul) | Sim |
| Problema resolvido (voltou ao verde) | Sim ✅ |
| Programa instalado (com quem instalou) | Sim; programas de **acesso remoto** (AnyDesk, TeamViewer…) com 🚩 e na hora |
| Usuário criado/apagado, alguém virou **administrador**, registro de segurança apagado, vírus, muitas senhas erradas | Sim, **na hora** (grave) |
| Amarelos (memória cheia, disco com menos de 20%, reinício pendente…) | Só no painel (mude `avisar_atencao`) |
| PC sem dar sinal há 72 h | Sim 💤 (e 🔌 quando voltar) |

Fora das **7h–21h**, só o que é grave chega na hora; o resto chega às 7h.

**O painel** (`https://SEU-N8N/webhook/cajubyte-pcs-painel?chave=…`):
- **Com a sua chave (`chave_admin`):** todos os PCs de todos os clientes, filtro por empresa, botão **esquecer PC**.
- **Com a chave da empresa:** só os PCs daquela empresa (dá para oferecer ao cliente).
- Cartões: verde (tudo certo), amarelo, vermelho, cinza 💤 (sem contato). Clique no cartão para ver tudo e as mudanças recentes daquele PC.
- No topo: quantos PCs, quantos com problema, pedem atenção e sem contato (clique para filtrar).
- **Últimas mudanças:** quem fez o quê, em qual PC.
- Botão **🖱️ Acesso remoto** aparece quando o PC tem link no ⚙️ CONFIG (`acesso_remoto`) — use com o **MeshCentral** (instalado junto com o servidor).

**Instalar:** veja `monitor-pcs/LEIA-ME.md`. Resumo: no servidor, rode 1 vez o fluxo *preparar tabelas*, configure e ative o robô; em cada PC, rode `instalar-monitor.ps1` como administrador com o endereço e a chave da empresa (2 min por PC).

**Não deixa o PC lento:** roda com prioridade baixa, leva poucos segundos a cada 2 h e para sozinho se passar de 10 min.

**Privacidade (contrato, cláusula 8):** o vigia **não** vê arquivos, telas, senhas nem sites visitados. Ele registra **qual usuário** fez alterações importantes (instalar programa, criar usuário, dar acesso de administrador). Combine com o cliente e peça que ele avise os funcionários.

**Na venda:** "Eu fico sabendo antes de virar problema: disco enchendo, antivírus desligado, alguém instalando programa de acesso remoto (golpe comum) — e sei quem fez."

**Suspensão:** cliente suspenso continua sendo monitorado, mas você não recebe avisos dele e o painel do cliente mostra "suspenso".

---


**PC entra sozinho no GLPI (Parque › Computadores).** No ⚙️ CONFIG do monitoramento, preencha `glpi_url` (`http://glpi/apirest.php`), `glpi_app_token` e `glpi_user_token` (os mesmos do robô de suporte). A partir daí, cada PC com o vigia aparece no GLPI **na entidade da empresa** (nome igual ao da linha da empresa, ou `glpi_entidade: 'Nome no GLPI'`), com fabricante, modelo, nº de série, Windows (aba Sistema operacional), processador, memória, IP e último usuário. Atualiza na 1ª vez, quando muda algo e 1 vez por dia. Ele só procura PCs **dentro da entidade daquela empresa**: um cliente nunca mexe no equipamento de outro. Se a entidade não existir, o PC vai para a raiz com um aviso no comentário. Assim, ao abrir um chamado, o técnico já vincula o computador certo.

**GLPI × o que a Cajubyte construiu:**
| Tarefa | Quem faz |
|---|---|
| Chamados, prazos (SLA), histórico, base de conhecimento, contratos | **GLPI** |
| Lista de equipamentos (inventário) | **GLPI** (alimentado pelo vigia) |
| Atender no WhatsApp, fila de atendimento, desfazer | **n8n** (o GLPI não fala WhatsApp) |
| Avisar na hora "virou administrador / instalou AnyDesk / disco cheio", com quem fez | **n8n + vigia** (o GLPI só guarda a lista, não vigia nem avisa) |
| Cobrança, suspensão de quem não paga, painel por cliente | **n8n** |

O GLPI tem um programa próprio de inventário (*GLPI Agent*), mais completo em peças (placas, monitores, licenças), mas ele não vigia segurança nem avisa no WhatsApp. Por isso o vigia da Cajubyte já alimenta o GLPI: um programa só no PC do cliente.


## 10.10 Baixa automática de pagamentos (Asaas)

Robô `baixa-pagamentos-asaas.json`. Acaba com o "esqueci de marcar SIM na planilha". Serve para a aba **Cobrancas** (clientes da empresa) e para a aba **Clientes** (mensalidades da Cajubyte): use uma cópia do robô para cada planilha.

**Toda hora, das 7h às 21h:**
1. **Cria a cobrança no Asaas** de quem vence nos próximos `gerar_dias_antes` dias (padrão 5) e grava na planilha o **link de pagamento** (Pix, boleto ou cartão, o cliente escolhe). Os robôs de cobrança/mensalidade já mandam esse link no WhatsApp (`{link}`).
2. **Confere no Asaas** quem pagou e marca `pago = SIM`, `pago_em` e `forma`. Como os outros robôs só cobram quem não pagou, a cobrança para sozinha; na mensalidade da Cajubyte, quem estava suspenso é **reativado** na rodada seguinte.
3. Manda para o dono um aviso só quando algo muda: 💚 recebidos, 🧾 cobranças criadas, ⚠️ o que precisa de atenção.

**Colunas:** as da cobrança + **`cpf_cnpj`** (o Asaas exige CPF ou CNPJ de quem paga). As colunas `link_pagamento`, `asaas_id`, `pago_em`, `forma` e `obs` o robô cria sozinho. Sem CPF, a linha fica com `obs = falta o CPF/CNPJ…` e entra no aviso.

**⚙️ CONFIG:**

| Campo | O que é |
|---|---|
| `asaas_url` | TESTE: `https://api-sandbox.asaas.com/v3` · DE VERDADE: `https://api.asaas.com/v3` |
| `asaas_chave` | Asaas → Integrações → Chaves de API → Gerar chave (sem permissão de saque) |
| `aba` | `Cobrancas` ou `Clientes` |
| `gerar_dias_antes` | quantos dias antes do vencimento a cobrança é criada |
| `forma` | `UNDEFINED` (cliente escolhe) · `PIX` · `BOLETO` |
| `multa_pct`, `juros_mes_pct` | multa e juros ao mês depois do vencimento (padrão 2% e 1%) |
| `avisar_dono`, `whatsapp_dono` | aviso no WhatsApp do dono |

**Custos (Asaas, dez/2026; confira em asaas.com/precos-e-taxas):** só paga quando recebe, cerca de R$ 1 a R$ 2 por cobrança paga (Pix ou boleto); cartão tem taxa em %. Aceita conta **pessoa física (CPF)**. Os avisos do próprio Asaas (e-mail/SMS) ficam **desligados** (`notificationDisabled`) porque os nossos robôs já avisam pelo WhatsApp, e SMS do Asaas é cobrado.

**Cuidados:**
- A chave do Asaas é como uma senha: fica só no ⚙️ CONFIG do n8n do cliente, nunca em planilha ou mensagem. **Não marque** "permitir saque" ao gerar a chave.
- Pagou em dinheiro ou fora do Asaas? Marque `pago = SIM` à mão (o robô respeita) ou use "Confirmar recebimento em dinheiro" no Asaas (aparece como *Dinheiro*).
- Apagou a cobrança no Asaas? A linha recebe `obs = cobrança apagada/estornada no Asaas`; apague `asaas_id` e `link_pagamento` para o robô criar outra.
- Mensalidade do mês seguinte: troque o `vencimento`, volte `pago` para NÃO e apague `asaas_id`, `link_pagamento`, `pago_em` e `forma`.

**Como testar:**
1. Crie uma conta grátis no **Asaas Sandbox** (sandbox.asaas.com: dinheiro de mentira) e gere a chave. Na tela pede um código: no sandbox é `000000`.
2. No ⚙️ CONFIG use a `asaas_url` de TESTE e uma cópia da planilha com uma linha vencendo em 2 dias e um CPF válido de teste.
3. Executar fluxo → a linha ganha `asaas_id` e `link_pagamento`.
4. Abra a cobrança no Asaas Sandbox → **Confirmar pagamento** (ou pela API: `POST /v3/sandbox/payment/{id}/confirm`).
5. Executar fluxo de novo → `pago = SIM` e o aviso "💚 Recebidos" chega.
6. Tudo certo? Troque para a URL e a chave DE VERDADE.

Testado em 09/12/2026 no Asaas Sandbox real (cobrança criada, paga e baixada) e na homologação (Asaas de mentira, 2 testes).

## 10.11 Carteiro de e-mails (todos os e-mails passam por ele)

Robô `carteiro-email.json`. É o **único** robô que manda e-mail. Os outros (agenda, cobrança, relatório) só pedem: "Carteiro, manda o modelo *recibo* para fulano com estes dados". Assim a aparência, o limite diário e a senha do Gmail ficam num lugar só.

**Como pede um e-mail:** `POST /webhook/cajubyte-carteiro` com `{empresa, chave, modelo, para, dados}`. Há também uma **página de envio manual** (formulário) em `/form/cajubyte-carteiro-manual`, protegida por senha.

**Modelos prontos:** `recibo` · `cobranca_antes` · `cobranca_hoje` · `cobranca_atraso` (com botão **Pagar agora**) · `agendamento_confirmado` · `agendamento_lembrete` (com **convite .ics**, que entra direto na agenda do celular) · `agendamento_remarcar` · `agendamento_cancelado` (o convite cancela o evento) · `boas_vindas` · `chamado_aberto` · `chamado_resolvido` · `relatorio_mensal` · `livre`.

**⚙️ CONFIG:**

| Campo | O que é |
|---|---|
| `remetente_email` | o e-mail que aparece como remetente (precisa estar em "Enviar e-mail como" no Gmail) |
| `copia_oculta` | recebe cópia de tudo (bom no começo, para conferir) |
| `limite_por_dia` | trava por empresa (o Gmail grátis aceita ~500/dia no total) |
| `senha_formulario` | senha da página de envio manual |
| `somente_emails` | **modo teste**: só envia para estes e-mails |
| `empresas` | uma linha por empresa: `id`, `nome`, `chave` (mín. 16 letras), `responder_para`, `cor`, `cor_escura`, `logo`, `telefone`, `whatsapp`, `site`, `endereco`, `assinatura`, `pix` |
| `modelos` | assunto, título e textos de cada modelo (pode mudar à vontade; `{nome}`, `{valor}`… são trocados) |

**Credencial:** **SMTP Cajubyte** (Gmail `smtp.gmail.com`, porta **465**, SSL, usuário = o Gmail, senha = **senha de app** do Google). Quando o cliente tiver e-mail próprio, crie outra credencial SMTP para ele.

**Segurança:** cada empresa tem a sua `chave`; pedido com chave errada recebe "chave errada" e nada é enviado. Endereço de e-mail inválido é recusado. O "Responder" do e-mail vai para o e-mail da empresa (`responder_para`), não para a Cajubyte.

## 10.12 E-mails da agenda (consultas, exames, horários)

Robô `emails-agenda.json`. Usa **a mesma planilha da agenda do WhatsApp** e só precisa de uma coluna a mais: **`email`**. A cada 15 min (7h–22h):

- horário novo → **confirmação** com convite para a agenda do celular;
- faltando `horas_lembrete` horas → **lembrete**;
- `status` = remarcar → e-mail pedindo novo horário; `status` = cancelado / sem resposta → **cancelamento** (o convite some da agenda).

Ele anota na planilha o que já mandou (`email_confirmacao_em`, `email_lembrete_em`, `email_status`), então **nunca repete**. O que falhar tenta de novo na próxima volta. Linha sem e-mail é ignorada.

⚙️ CONFIG: `empresa_id` e `chave` (iguais aos do Carteiro), `planilha_id`, `aba`, `enviar` (liga/desliga cada tipo), `horas_lembrete`, `duracao_min`, `orientacoes` (ex.: "venha em jejum"), `somente_emails` (modo teste). Credencial: **Google Cajubyte**.

## 10.13 E-mails de cobrança e recibo automático

Robô `emails-cobranca.json`. Usa a planilha **Cobrancas** (a mesma da cobrança pelo WhatsApp e do Asaas) com a coluna **`email`**. Toda hora (7h–21h):

- **Recibo**: quando `pago = SIM`, manda o recibo numerado (`REC-AAAAMM-0001`) na hora e grava `recibo_numero` e `recibo_enviado_em`;
- **Cobrança**: na `hora_envio`, nos dias de `dias` (padrão: 3 dias antes, no dia, 3 e 7 dias de atraso). Se a linha tem `link_pagamento` (o robô do Asaas preenche), o e-mail ganha o botão **Pagar agora**.

Nunca manda a mesma cobrança duas vezes (`email_cobranca_ultimo`). Quem pagou para de receber cobrança sozinho.

## 10.14 Relatório mensal do cliente

Robô `relatorio-mensal-cliente.json`. **Dia 1 às 8h** busca no GLPI os chamados do mês anterior **da entidade do cliente** e manda ao dono um e-mail com a marca da Cajubyte: quantos chamados abriram, quantos foram resolvidos, tempo médio e a tabela com cada chamado. Mostra ao cliente o valor do que você faz.

⚙️ CONFIG: `cliente`, `contato`, `para`, `copia`, `glpi_app_token`, `glpi_user_token`, `glpi_entidade_id`, `mensagem`. Um robô (cópia) por cliente.

## 10.15 Consulta pelo WhatsApp (só da Cajubyte)

Robô `consulta-whatsapp.json`, já **ligado no servidor**. Você pergunta e ele responde em blocos:

| Mande | Ele responde |
|---|---|
| `status` | tudo: bloco do servidor + um bloco por cliente |
| `servidor` | servidor em detalhe (programas, WhatsApp, backup, discos, memória, temperatura, atualizações) |
| `clientes` | um bloco por cliente (monitor, PCs, chamados abertos) |
| `backup` | último backup e cópia na nuvem |
| nome do cliente (ou apelido) | só aquele cliente |
| `ajuda` | a lista de comandos |

**Onde perguntar:** no grupo **Cajubyte · Servidor** ou na sua conversa **"Mensagens para mim"**. Em conversa com outras pessoas ele **nunca** responde.

**Para adicionar um cliente** na resposta: ⚙️ CONFIG → lista `clientes`, uma linha: `nome`, `apelidos`, `sessao` (WhatsApp dele no WAHA), `monitor` (nome no Uptime Kuma), `glpi_entidade_id`, `pcs_chave`. Para escolher o que aparece no "status", mude `blocos_status`.

**De onde vêm os dados:** Uptime Kuma (página pública), WAHA, painel dos PCs, GLPI e o **estado do servidor**, que o próprio servidor envia a cada 5 min (`cajubyte-estado.timer`, com senha em `/root/.cajubyte-estado-segredo`).

**Cuidado:** este robô e o WhatsApp usam o seu número (de teste) até a Cajubyte ter um número próprio. **Nunca deixe outro WhatsApp de teste (do PC) ligado no mesmo número**: em 10/12/2026 o teste antigo do PC ainda estava conectado e respondia como "Café Exemplo". Foi desligado.

## 10.16 Tudo conversando: GLPI ⇄ WhatsApp ⇄ E-mail ⇄ Monitor (10/12/2026)

```
 Cliente ── WhatsApp de suporte ──┐                     ┌── WhatsApp do cliente
 Cliente ── e-mail suporte@ ──────┼──►  GLPI (chamado) ─┼── e-mail do cliente  ([Cajubyte #0000012])
 Monitor caiu/voltou ─────────────┤        │            └── grupo Cajubyte · Servidor + seu e-mail
 Você no grupo do WhatsApp ───────┘        └── relatório mensal (dia 1)
```

**Do GLPI para as pessoas** (robô *Avisos do GLPI*, ligado no servidor):

| Acontece no GLPI | Você (grupo + e-mail) | Cliente (WhatsApp + e-mail cadastrados) |
|---|---|---|
| Chamado novo | 🆕 com prazo e link | "Abrimos o chamado #N" |
| Em atendimento / pendente | – | aviso da mudança |
| Técnico respondeu (acompanhamento não privado) | – | a resposta |
| **Cliente** respondeu (e-mail ou GLPI) | 💬 "Cliente respondeu no #N" | – |
| Solução | – | a solução + pedido de nota |

Todo e-mail de chamado sai com **`[Cajubyte #0000012]` no assunto** e "responder para" **suporte@cajubyte.com.br**. Quando o cliente responde, o e-mail cai no chamado certo.

**Do WhatsApp para o GLPI** (no grupo *Cajubyte · Servidor* ou em "Mensagens para mim", **só mensagens suas**):

| Mande | O que acontece |
|---|---|
| `chamados` | lista os chamados abertos (empresa, situação, prazo) |
| `ver 12` | detalhes e últimas mensagens do chamado 12 |
| `responder 12 texto` | resposta no seu nome → o cliente recebe no WhatsApp/e-mail |
| `resolver 12 texto` | solução → o cliente recebe e é convidado a dar nota |
| `chamado texto` | abre um chamado na Cajubyte, atribuído a você |

**Do e-mail para o GLPI:** o GLPI lê a pasta **Cajubyte/Suporte** do Gmail (só ela) a cada minuto (Configurar → Coletores: `suporte@cajubyte.com.br`). E-mail novo vira chamado; resposta com `[Cajubyte #N]` vira acompanhamento. Depois de lido, o e-mail vai para **Cajubyte/Suporte/No GLPI**; o que for recusado (resposta automática, "fora do escritório") vai para **Cajubyte/Suporte/Recusados**. A opção "chamado anônimo pelo coletor" está ligada para aceitar quem ainda não tem cadastro.

**Do Monitor para o GLPI** (robô *Monitor → chamados no GLPI*): caiu → chamado `[Monitor] Fora do ar: NOME` (urgência alta, atribuído a você); voltou → solução com o tempo fora do ar. O aviso no grupo continua vindo do próprio Monitor (não repete).

**Por que o robô de atendimento/suporte pelo WhatsApp NÃO está ligado no servidor:** ele responde todo mundo que manda mensagem para o número. Hoje o número é o **seu pessoal** (de teste). Ligue só quando a Cajubyte tiver um número próprio.

**Atualizar os robôs no servidor depois de mudar o kit:** rode a homologação e depois `python3 scripts/atualizar_robos.py` (no projeto *cajubyte-servidor*). Ele mantém o que já foi preenchido lá.

# 11. Servidor do cliente (VPS)

Para o cliente, as automações precisam rodar **24 h** num computador que não desliga. Opções:

| Opção | Custo aproximado | Quando usar |
|---|---|---|
| **VPS** (Hostinger, Contabo, Hetzner, Magalu Cloud) | R$ 30–60/mês | Padrão. Escolha **2 GB de RAM ou mais**, Ubuntu 24.04 ou Debian 12/13. |
| Mini-PC na empresa | R$ 600–1.200 uma vez | Se o cliente prefere não ter mensalidade. Depende da internet e da energia do local. |

**Quem paga o servidor é o cliente** (de preferência no cartão dele). Você só administra.

### Passo a passo (VPS)

1. Contrate a VPS. Anote o **IP** e a **senha de root** no Bitwarden.
2. **Domínio:** no DNS do cliente (ou da Cajubyte, ex.: `cafe.cajubyte.com.br`), crie um registro **A** apontando para o IP da VPS. No Cloudflare, deixe a **nuvem cinza** (sem proxy).
3. No seu PC, abra o terminal e entre na VPS: `ssh root@IP-DA-VPS`
4. Instale o Docker (copie e cole): `curl -fsSL https://get.docker.com | sh`
5. Copie a pasta `servidor/` para a VPS (do seu PC, em outro terminal):
   `scp -r servidor root@IP-DA-VPS:/opt/cajubyte`
6. Na VPS: `cd /opt/cajubyte && cp .env.exemplo .env && nano .env`
   - `DOMINIO=` o endereço do passo 2.
   - Para cada senha, gere uma com `openssl rand -hex 24` (rode em outro terminal e cole).
   - Salve: Ctrl+O, Enter, Ctrl+X. **Copie o .env inteiro para o Bitwarden.** Se perder `N8N_ENCRYPTION_KEY`, as credenciais do n8n são perdidas.
7. Suba tudo: `docker compose up -d`
8. Espere 1–2 minutos e abra `https://DOMINIO` → crie o usuário dono do n8n (use um e-mail da Cajubyte e uma senha forte, guardada no Bitwarden).
9. **Painel do WAHA** (só existe para dentro do servidor, por segurança). Do seu PC:
   `ssh -L 3001:127.0.0.1:3000 root@IP-DA-VPS`
   Deixe esse terminal aberto e abra http://localhost:3001/dashboard no navegador.
10. Siga os capítulos 8 (WhatsApp), 5 (importar), 7 (credenciais), 6 (CONFIG) e 9 (testar).

### Segurança mínima da VPS

- Firewall: `ufw allow 22 && ufw allow 80 && ufw allow 443 && ufw enable`
- Atualizações automáticas: `apt install -y unattended-upgrades`
- Depois, criar um usuário que não seja root e entrar com chave SSH (pesquise "ssh-copy-id"). Recomendado, mas não obrigatório no começo.

### Atualizar n8n e WAHA (a cada 1–2 meses)

Na VPS: `cd /opt/cajubyte && docker compose pull && docker compose up -d`
Antes, faça backup (abaixo). Depois, confira se os fluxos continuam verdes em Execuções.

### Backup

- **Fluxos:** no n8n, abra cada fluxo → **⋯** → **Baixar**. Guarde na pasta do cliente (`clientes/nome/fluxos/`). Faça sempre que mudar algo.
- **Tudo (fluxos + credenciais)**: na VPS: `docker compose exec n8n n8n export:workflow --all --output=/home/node/.n8n/backup.json`
- O `.env` no Bitwarden é essencial para restaurar.
- Se o WAHA perder a sessão (celular formatado, WhatsApp desconectado), é só ler o QR de novo.

---

# 12. Scripts do Windows

Dois programas que **só leem** o computador e geram um relatório em HTML na Área de Trabalho:

| Script | Para quê | Rodar como |
|---|---|---|
| `diagnostico-pc.ps1` | Visita inicial e todo mês (Suporte): sistema, disco, memória, antivírus, atualizações, internet, erros | Administrador (recomendado) |
| `auditoria-seguranca.ps1` | Empresa Protegida: nota de 0 a 100 + o que corrigir | **Administrador (obrigatório)** |

### Como rodar

1. Copie a pasta `scripts-windows` para um **pendrive**.
2. No PC do cliente, abra o **Menu Iniciar** → digite **PowerShell** → botão direito → **Executar como administrador**.
3. Digite `cd ` (com espaço) e arraste a pasta do pendrive para dentro da janela; aperte Enter.
4. Rode: `powershell -ExecutionPolicy Bypass -File .\diagnostico-pc.ps1`
   (ou `.\auditoria-seguranca.ps1`). O "Bypass" libera só essa execução, sem mudar a configuração do PC.
5. O relatório abre sozinho no navegador e fica salvo na Área de Trabalho. Copie para a pasta do cliente.

**Legenda:** verde = OK, laranja = atenção, vermelho = problema/corrigir.

⚠️ **Ainda não foram testados num Windows real.** Na primeira vez, rode no seu próprio PC com Windows (ou numa máquina virtual) e confira o relatório. Se algum item aparecer vazio, normalmente é falta de permissão de administrador ou um recurso que não existe naquela versão do Windows (ex.: BitLocker no Windows Home).

---

# 13. Problemas comuns e soluções

| Sintoma | Causa provável | Solução |
|---|---|---|
| Mensagem não chega no WhatsApp | Sessão do WAHA caiu | Painel do WAHA: status deve ser WORKING. Se não, leia o QR de novo |
| Erro "Credentials not found" / "Credenciais não encontradas" | Credencial não escolhida | Capítulo 7: escolha a credencial em cada caixinha com triângulo vermelho |
| Erro 500 no envio e, no log do WAHA, **"No LID for user"** | Mandando mensagem para o **próprio número** conectado (o WhatsApp novo exige um identificador interno) | Use o identificador `...@lid` do próprio número: painel do WAHA → sessão → ícone **i** (informações) → campo `lid`. Para outros números, o `55DDD...@c.us` funciona normalmente |
| Erro 401 / Unauthorized no envio | Chave do WAHA errada | Confira o Value da credencial WAHA API |
| Erro "ECONNREFUSED" ou "getaddrinfo" no envio | `waha_url` errado | No seu PC: `http://waha-local:3000`; no servidor: `http://waha:3000` |
| Atendente não responde nada | Fluxo inativo ou webhook errado | Fluxo **Ativo**? Em Execuções aparece algo? Se não aparece nada, o webhook do WAHA está errado (capítulo 8) |
| Atendente responde, mas não fica quieto quando a equipe fala | Evento errado | No webhook do WAHA use `message.any` (não só `message`) |
| Atendente parou de responder um cliente | Está em pausa (alguém da equipe falou) | Normal; volta após `pausa_humano_horas` |
| Erro no ⚙️ CONFIG "Unexpected token" | Vírgula/aspas faltando | Veja a linha indicada; compare com o modelo |
| Planilha: "Sheet not found" | Nome da aba diferente | A aba deve ter exatamente o nome do campo `aba` |
| Planilha: "The caller does not have permission" | Planilha não compartilhada | Compartilhar com o e-mail da conta de serviço como Editor |
| Cobrança não mandou para alguém | Data em outro formato, ou `pago` = SIM, ou o dia não é -3/0/3/7 | Data em Texto simples dd/mm/aaaa; confira a linha |
| Lembrete com data errada | Google converteu a data | Formate a coluna `data` como Texto simples |
| Agenda não pergunta nada | Fora da janela de horário, data não é a de amanhã, número fora de `somente_numeros` ou fluxo desligado | Confira `hora_pergunta`, a data (dd/mm/aaaa), o modo teste e se o fluxo está ativo |
| Cliente respondeu "1" e recebeu o menu | Atendente sem `agenda_url`/`agenda_chave`, chave diferente, ou a linha não estava `aguardando resposta` | Confira os dois ⚙️ CONFIG e a coluna `status` |
| Status `erro no envio` | Número sem WhatsApp ou WAHA fora do ar | Veja `obs`, corrija o número e apague o status para o robô tentar de novo |
| Monitor manda alerta falso | Site lento | Aumente `falhas_para_alertar` para 3 |
| WhatsApp do cliente foi bloqueado | Muitas mensagens para quem não o conhece | Use só para clientes; não faça disparos em massa. Considere a API oficial |
| n8n não abre no seu PC | Docker parado | `docker ps`; se vazio: `docker start n8n-local-n8n-1 waha-local` |
| n8n do cliente não abre (https) | DNS ou Caddy | O registro A aponta para o IP? Nuvem cinza no Cloudflare? Na VPS: `docker compose logs caddy` |

**Regra geral de diagnóstico:** abra **Execuções** → clique na execução vermelha → veja a caixinha com erro → leia a mensagem. 90% dos problemas são: credencial, endereço errado ou dado da planilha fora do padrão.

---

# 14. Mudando os modelos (para todos os clientes futuros)

Você tem dois caminhos:

**Caminho A: pelo n8n (mais fácil).**
1. No seu n8n local, abra o fluxo "(MODELO)" e faça a mudança.
2. Teste.
3. **⋯** → **Baixar** → salve por cima do arquivo em `n8n-fluxos/` com **o mesmo nome** (ex.: `cobranca-automatica.json`).
4. Pronto: os próximos clientes já recebem a versão nova.

Atenção: se usar o Caminho A, **não rode mais o `_gerar_fluxos.py`**, porque ele recria os arquivos a partir do molde antigo e apagaria a sua mudança. Ou faça a mesma mudança no `.py` também.

**Caminho B: pelo molde `_gerar_fluxos.py`** (para mudanças grandes ou com a ajuda do Claude).
O arquivo tem uma seção por fluxo (procure por `# ---- 1) ATENDENTE`, `2) COBRANÇA`…, `7) CHAMADOS NO GLPI`, `8) FILA DO ATENDENTE`). Os textos do ⚙️ CONFIG ficam nas variáveis `CONFIG_ATENDENTE`, `CONFIG_COBRANCA` etc. Depois de editar: na pasta `n8n-fluxos`, rode `python3 _gerar_fluxos.py` e reimporte (capítulo 5).

A **tela do painel da fila** fica em `fila-atendimento/painel.html`: edite lá e rode `_gerar_fluxos.py` (ele coloca a página dentro do robô). Veja o capítulo 18 para o passo a passo de cada tipo de mudança.

**Clientes que já estão rodando não mudam sozinhos.** Para levar uma melhoria a um cliente, faça a mesma mudança no n8n dele.

---

# 15. Rotina de manutenção

| Quando | O quê |
|---|---|
| Toda semana (5 min por cliente) | Execuções: tem algo vermelho? Sessão do WAHA está WORKING? |
| Todo mês | Diagnóstico dos PCs (Suporte); relatório mensal; baixar backup dos fluxos alterados |
| A cada 2 meses | Atualizar n8n e WAHA (capítulo 11) após o backup |
| A cada 6 meses | Rodar a auditoria de segurança de novo (bom motivo para conversar com o cliente) |
| Quando o cliente mudar algo (horário, preço, Pix) | Atualizar o ⚙️ CONFIG e salvar |

---

# 16. Folha de cola

| Preciso… | Onde / comando |
|---|---|
| Criar cliente | `./novo-cliente.sh "Nome"` na pasta do kit |
| Abrir n8n (meu PC) | http://localhost:5678 |
| Abrir WAHA (meu PC) | http://localhost:3000/dashboard |
| Chave do WAHA (meu PC) | `docker inspect waha-local \| grep WAHA_API_KEY` |
| Formato do número | `55` + DDD + número + `@c.us` |
| Endereço do WAHA no CONFIG | meu PC: `http://waha-local:3000` · servidor: `http://waha:3000` |
| Webhook do atendente | `http://n8n:5678/webhook/cajubyte-atendente?segredo=SENHA` + evento `message.any` |
| Webhook do suporte (GLPI) | `http://n8n:5678/webhook/cajubyte-suporte-wpp?segredo=SENHA` + evento `message` |
| Painel da fila | `https://SEU-N8N/webhook/fila-atendimento?chave=CHAVE-DA-EMPRESA` |
| GLPI (meu PC) | http://127.0.0.1:8090 · usuário `odilon` (senha no Bitwarden) |
| Configurar o GLPI de novo | `python3 servidor/glpi/configurar_glpi.py` |
| Gerar senha/chave nova | `openssl rand -hex 16` |
| Cliente pagou (reativar já) | planilha `pago = SIM` → Mensalidades → Executar fluxo |
| Painel dos PCs (todos) | `https://SEU-N8N/webhook/cajubyte-pcs-painel?chave=CHAVE_ADMIN` |
| Instalar vigia num PC | `powershell -ExecutionPolicy Bypass -File .\instalar-monitor.ps1 -Url "https://SEU-N8N/webhook/cajubyte-pcs" -Chave "CHAVE"` |
| Ver quem está suspenso | planilha *Clientes*, coluna `status` |
| Ver o que deu errado | Fluxo → Execuções → execução vermelha |
| Subir o servidor do cliente | `cd /opt/cajubyte && docker compose up -d` |
| Atualizar o servidor | `docker compose pull && docker compose up -d` |
| Painel WAHA do cliente | `ssh -L 3001:127.0.0.1:3000 root@IP` → http://localhost:3001/dashboard |
| Rodar script no Windows | `powershell -ExecutionPolicy Bypass -File .\diagnostico-pc.ps1` |
| Homologação: ligar / testar / abrir | `cd homologacao && ./homolog.sh subir` · `testar` · `abrir` |
| Regerar este PDF | `python3 gerar_manual.py` na pasta do kit |


---

# 16b. Homologação: toda mudança passa por aqui antes

**Regra:** nada vai para um cliente sem passar pela homologação. Ela é uma cópia separada de tudo no seu PC, com um **WhatsApp de mentira** (nada sai de verdade), GLPI e n8n de teste. Detalhes: `homologacao/LEIA-ME.md`. Hoje são **30 testes** (`./homolog.sh testar --completo`); o último relatório está em `homologacao/RELATORIO-TESTE-2026-12-09.md` (30 de 30).

**O caminho de toda mudança:**
1. **Mude no kit** (⚙️ CONFIG modelo, `_gerar_fluxos.py`, painel, vigia…).
2. `cd homologacao && ./homolog.sh importar` — leva a mudança para a homologação.
3. `./homolog.sh testar` — tem de dar **🎉 TUDO CERTO**. Se algo ficar ❌, corrija antes de seguir.
4. **Teste à mão o que mudou** no WhatsApp de mentira (http://127.0.0.1:3010) e nos painéis (`./homolog.sh abrir`).
5. Só então: salve no Git (`git commit` + `git push`) e leve ao cliente (importar no n8n dele / reinstalar o vigia).

**Atualizar n8n, GLPI ou WAHA:** primeiro na homologação (mude a versão no `homolog.env`, `subir`, `testar`); se passar, use **a mesma versão** no servidor.

**Mudou algo novo nos robôs?** Acrescente um teste em `homologacao/testes.py` — assim aquilo nunca mais quebra sem você saber.

---

# 17. Segurança entre empresas

No servidor da Cajubyte rodam robôs de **várias empresas**. Estas travas garantem que uma empresa (ou um estranho) **nunca** veja ou use o WhatsApp, a fila ou os dados de outra. Detalhes e checklist: `SEGURANCA-ENTRE-EMPRESAS.md`.

| Trava | O que impede | Onde se configura |
|---|---|---|
| **Um WAHA por empresa**, com chave e senha próprias | Um cliente entrar no WhatsApp de outro | `.env` do servidor + Bitwarden |
| **Senha no endereço** (`segredo_webhook`) | Alguém de fora mandar "mensagem falsa" e fazer o robô enviar mensagens pelo WhatsApp da empresa | ⚙️ CONFIG do atendente/suporte + `?segredo=` na URL do webhook no WAHA |
| **Trava de número** (`numero_da_empresa`) | Robô ligado por engano na sessão de outra empresa responder por ela | ⚙️ CONFIG do atendente/suporte |
| **Chave da fila por empresa** | Empresa A ver ou mexer na fila da B | Lista `empresas` no robô da fila + `fila_chave` no atendente |
| **Bloqueio de tentativas** | Alguém "chutar" chaves: 10 erros → 15 min bloqueado | Automático |

**Vazou um link ou uma senha?**
1. Gere outra: `openssl rand -hex 16`.
2. Troque no ⚙️ CONFIG (e, se for o `segredo_webhook`, também na URL do webhook do WAHA).
3. Salve, mande o link novo só para o responsável, e atualize o Bitwarden.

**Nunca:** abrir a porta do WAHA (3000) na internet; usar a mesma chave em duas empresas; mandar print do ⚙️ CONFIG para cliente.

---

# 18. Guia de modificações (o que mudar, onde e como)

**Regra de ouro:** mudança para **um cliente** → no n8n dele (⚙️ CONFIG). Mudança para **todos os clientes futuros** → no molde (`_gerar_fluxos.py` ou arquivos do kit) e depois `python3 _gerar_fluxos.py`. Depois de qualquer mudança: **teste com o número de teste** (`somente_numeros`) antes de liberar.

### Atendente e fila

| Quero… | Onde | Como |
|---|---|---|
| Mudar textos, menu, horário | ⚙️ CONFIG do atendente | Capítulo 6 |
| Outra opção do menu também entrar na fila | ⚙️ CONFIG do atendente | Na opção, acrescente `fila: true` |
| Mudar a frase da posição na fila | `_gerar_fluxos.py`, seção 8 | Procure `texto_posicao` |
| Dar mais (ou menos) tempo para desfazer | ⚙️ CONFIG da fila | `desfazer_ate_min` (o aviso de 15 s fica em `painel.html`, procure `15000`) |
| Guardar mais histórico | ⚙️ CONFIG da fila | `historico_max` |
| Mudar os filtros do histórico (hoje, 7 dias…) | `fila-atendimento/painel.html` | Botões `data-dias` (máx. 90) |
| Mudar quando o cartão fica amarelo/vermelho | ⚙️ CONFIG da fila | `alerta_amarelo_min` / `alerta_vermelho_min` |
| Considerar 2 atendentes na estimativa | ⚙️ CONFIG da fila | `atendentes: 2` |
| Adicionar uma empresa na fila | ⚙️ CONFIG da fila | Nova linha em `empresas` com chave nova; a mesma chave em `fila_chave` do atendente dela |
| Mudar horários/textos da agenda | ⚙️ CONFIG da agenda | `hora_pergunta`, `hora_lembrete`, `hora_prazo`, `textos` (seção 10.2) |
| Aceitar outras palavras como resposta da agenda | `_gerar_fluxos.py`, seção 1b, `E_RESPOSTA_AGENDA` | Listas de `confirmar`/`remarcar`/`cancelar`; e o filtro `consultar_agenda` no atendente (seção 1) |
| Mudar cores/visual do painel | `fila-atendimento/painel.html` | Cores no topo (`--navy`, `--caju`…); depois `python3 _gerar_fluxos.py` e reimportar |
| Mudar o tempo entre as conferências da extensão | `extensao/background.js` | `INTERVALO_MIN` (1/3 = 20 s) |
| Mudar nome/ícone da extensão | `extensao/manifest.json` e `extensao/icones/` | Troque e recarregue a extensão |

### Chamados (GLPI)

| Quero… | Onde | Como |
|---|---|---|
| Cadastrar cliente e plano | `servidor/glpi/configurar_glpi.py` | `CLIENTES` → rodar o script |
| Novo tipo de problema | `configurar_glpi.py` (`CATEGORIAS`) **e** ⚙️ CONFIG do suporte (`categorias`, palavras-chave) | Nome igual nos dois |
| Mudar prazos do plano | `configurar_glpi.py` (`PLANOS_SLA`) | Horas de 1ª resposta e solução → rodar o script |
| Mudar o horário de atendimento | `configurar_glpi.py` (`CALENDARIOS`) | Dia 0 = domingo … 6 = sábado |
| Palavras que marcam urgência | ⚙️ CONFIG do suporte | Lista `urgente` |
| Mudar as mensagens ao cliente | `_gerar_fluxos.py`, seção 7 | Procure o texto (ex.: `Chamado *#`) → regerar e reimportar |
| Cores do GLPI | `servidor/glpi/temas/cajubyte.scss` | Depois: Preferências → Personalização → Paleta |

### Monitoramento dos PCs

| Quero… | Onde | Como |
|---|---|---|
| Cadastrar empresa nova | ⚙️ CONFIG do Monitoramento | Linha nova em `empresas` com chave própria |
| Instalar num PC | PC do cliente (PowerShell admin) | `instalar-monitor.ps1 -Url … -Chave …` |
| Receber também os amarelos | ⚙️ CONFIG | `avisar_atencao: true` |
| Mudar o horário dos avisos | ⚙️ CONFIG | `avisos_de` / `avisos_ate` |
| Mudar o tempo de "sem contato" | ⚙️ CONFIG | `sem_contato_horas` |
| Mais programas suspeitos | ⚙️ CONFIG | `programas_suspeitos` (minúsculas) |
| Botão de acesso remoto | ⚙️ CONFIG | `acesso_remoto: { 'empresa-id/NOME-DO-PC': 'link' }` |
| Mudar o que o vigia confere ou os limites (ex.: disco 10%/20%) | `scripts-windows/monitor/agente-monitor.ps1` | Reinstale nos PCs (rode o instalador de novo) |
| Conferir com mais/menos frequência | Instalador | `-IntervaloHoras 4` |
| Mudar o visual do painel | `monitor-pcs/painel.html` | `python3 _gerar_fluxos.py` e reimportar |

### Mensalidades e suspensão

| Quero… | Onde | Como |
|---|---|---|
| Reativar quem pagou na hora | Planilha *Clientes* + n8n | `pago = SIM` → robô Mensalidades → Executar fluxo |
| Suspender alguém na mão | Planilha *Clientes* | `status = suspenso` → Executar fluxo |
| Mudar os dias de aviso/suspensão | ⚙️ CONFIG do Mensalidades | `dias_aviso` / `dias_suspensao` (igual ao contrato!) |
| Mudar textos de cobrança | ⚙️ CONFIG do Mensalidades | `mensagens` |
| Mudar o aviso do suporte suspenso | ⚙️ CONFIG do suporte GLPI | `msg_suspenso` (`{empresa}` vira o nome) |
| Incluir um robô novo na suspensão | Planilha *Clientes* | Código do robô na coluna `fluxos` |
| Não marcar mais SIM à mão | Robô *Baixa automática (Asaas)* | Coluna `cpf_cnpj` + chave do Asaas no ⚙️ CONFIG (manual 10.10) |

### Segurança

| Quero… | Onde | Como |
|---|---|---|
| Trocar a senha do endereço | ⚙️ CONFIG (`segredo_webhook`) **e** URL do webhook no WAHA | Os dois iguais |
| Trocar a chave da fila de uma empresa | ⚙️ CONFIG da fila **e** `fila_chave` do atendente **e** link do painel/extensão | Os três iguais |
| Tirar o modo teste | ⚙️ CONFIG (`somente_numeros: []`) | Só depois de testar |

### Depois de mudar (sempre)

1. Clique **Testar etapa** no ⚙️ CONFIG (se der vermelho: vírgula ou aspas).
2. **Salvar** e conferir que o fluxo está **ativo**.
3. Mandar uma mensagem do número de teste e olhar **Execuções**.
4. Se mudou o molde: `git add -A && git commit -m "o que mudou"` e `git push` na pasta do kit.

---

# 19. A fila na prática (como usar no dia a dia)

**Montando o posto da recepção**
1. Num PC ou tablet da recepção, abra o link do painel e salve nos favoritos (Ctrl+D). Deixe em tela cheia (F11).
2. Nos PCs dos atendentes, instale a **extensão**: o número no ícone avisa sem precisar olhar o painel.
3. Deixe o **som** ligado no PC da recepção; nos outros, marque **avisos na tela**.

**Combine com a equipe (regras simples)**
- **Quem pega o cliente, clica "Atendido" na hora** — é isso que faz a espera média ficar certa.
- Respondeu pelo celular? Não precisa clicar: sai da fila sozinho.
- **"remover"** só para quem desistiu, era engano ou spam (não entra na média).
- Clicou errado? **Desfazer** no aviso (15 s) ou **Histórico → Voltar para a fila** (até 60 min).
- Cartão **vermelho** = alguém esperando há mais de 15 min: prioridade.

**Rotina**
- **Fim do dia (2 min):** aba Histórico → *hoje*: quantos atendidos, espera média, alguém expirou? (Expirou = cliente esquecido: ligar de volta.)
- **Toda semana:** Histórico → *7 dias*. Compare a espera média com a semana anterior; anote no relatório do cliente.
- **Todo mês:** use o resumo de *30 dias* no relatório mensal ("atendemos 312 pedidos, espera média 4 min") — é um ótimo argumento de valor do serviço.

**Na venda (o que dizer ao cliente)**
- "Ninguém mais fica esquecido no WhatsApp: a recepção vê quem está esperando e há quanto tempo."
- "O cliente recebe a posição na fila e o tempo estimado — reduz o 'oi?? alguém aí?'."
- "Você acompanha quantos foram atendidos e em quanto tempo, todo dia."

**Ajustes comuns depois da 1ª semana**
- Estimativa alta demais com 2 atendentes → `atendentes: 2`.
- Cartão ficando vermelho rápido demais para o ramo do cliente → aumente `alerta_vermelho_min`.
- Equipe esquecendo de clicar "Atendido" → reforce a regra ou deixe que respondam pelo celular (sai sozinho).

