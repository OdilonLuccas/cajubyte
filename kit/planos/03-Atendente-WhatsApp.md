# 03 — Atendente no WhatsApp (R$ 990 de implantação + R$ 149/mês)

## Antes de começar, pergunte ao cliente
1. Horário de funcionamento e endereço.
2. As 5 a 10 perguntas que ele mais recebe, com as respostas.
3. Ele trabalha com agendamento? Usa alguma planilha ou sistema de agenda?
4. Qual número vai ser usado? (de preferência um **chip só para a empresa**, com WhatsApp Business)
5. Quem recebe os avisos de "falar com uma pessoa"?

## Implantação (cerca de 1 dia)
- [ ] Servidor: usar `servidor/compose.yaml` numa VPS (cerca de R$ 30–40/mês, paga pelo cliente) ou num mini-PC na empresa.
- [ ] Abrir o painel do WAHA, criar a sessão e **ler o QR Code com o celular do cliente**.
- [ ] Importar `fluxos/atendente-whatsapp.json` e preencher o ⚙️ CONFIG com as respostas do cliente.
- [ ] Criar a credencial **WAHA API** no n8n (Header Auth: `X-Api-Key` = chave do .env).
- [ ] No WAHA, apontar o webhook da sessão para a URL de produção do fluxo, com o evento `message.any`.
- [ ] Se tiver agenda: criar a planilha a partir de `agenda-modelo.csv`, importar `fluxos/lembrete-agenda.json` e conectar o Google Sheets **com a conta do cliente**.
- [ ] Agenda: preencher `chave` e horários (10h/18h/20h) no ⚙️ CONFIG da agenda e `agenda_url` + `agenda_chave` no atendente (manual 10.2).
- [ ] Agenda: testar com o seu número (pergunta → responder 1, 2 e 3 → conferir a planilha) e depois esvaziar `somente_numeros`.
- [ ] Explicar ao cliente: status `remarcar` = a equipe liga/escreve para combinar; pode marcar `confirmado` à mão para quem confirmou no balcão.
- [ ] Testar com o seu celular: "oi", cada número do menu, uma palavra-chave, mensagem fora do horário.
- [ ] Ativar e acompanhar a primeira semana; ajustar as respostas.

## Explicar ao cliente
- Quando ele responder pelo celular, o robô fica quieto naquele chat por 2 h.
- Os R$ 149/mês cobrem servidor, ajustes de texto e acompanhamento.
- Não usar o número para mandar promoções em massa, porque o WhatsApp pode bloquear.
