# Fila do atendente (painel + extensão)

Quando o cliente escolhe **"Falar com uma pessoa"** no atendente do WhatsApp:
1. Ele entra na fila e recebe a **posição** e o **tempo estimado** ("Você é o 2º da fila. Tempo estimado: cerca de 6 min").
2. O painel e a extensão mostram a pessoa na hora (com som e aviso).
3. Quando alguém da equipe responde pelo celular, a pessoa **sai da fila sozinha**. Também dá para clicar **Atendido**.
4. A **espera média** usa os últimos 20 atendimentos; a previsão divide pelo número de atendentes.

## Peças
- `n8n-fluxos/fila-atendimento.json` — robô da fila (guarda a fila, calcula os tempos e serve o painel).
- `painel.html` — a tela (o gerador coloca dentro do robô; edite aqui e rode `_gerar_fluxos.py`).
- `extensao/` — extensão para **Firefox e Chrome**: número no ícone (verde/amarelo/vermelho pela maior espera),
  aviso na tela quando alguém entra, painel no clique e botão **"Abrir em janela fixa"** (janelinha sempre aberta).

## Instalar
1. Importe e ative `fila-atendimento.json`. No **⚙️ CONFIG**, cadastre a empresa em `empresas` com uma chave própria
   (`openssl rand -hex 16`). Um robô da fila serve todas as empresas; cada chave só enxerga a sua fila.
2. No atendente, preencha `fila_url` e `fila_chave` (a mesma chave) e ative.
3. Link do painel: `https://SEU-N8N/webhook/fila-atendimento?chave=SUA-CHAVE`
   (abra no PC/tablet da recepção — pode deixar em tela cheia).
4. Extensão:
   - **Chrome/Edge:** `chrome://extensions` → Modo do desenvolvedor → **Carregar sem compactação** → pasta `extensao`.
   - **Firefox ESR/Developer:** `about:debugging` → Este Firefox → **Carregar extensão temporária** → `manifest.json`
     (ou instalação fixa com assinatura desligada, como no PC do Odilon).
   - Clique no ícone → ⚙️ → cole o link do painel → **Salvar e testar**.

## Bom saber
- O link tem a chave: quem tiver o link vê nomes e telefones da fila. Não divulgue.
- Vários clientes: basta acrescentar uma linha em `empresas` (não precisa copiar o robô).
- Segurança entre empresas: veja `../SEGURANCA-ENTRE-EMPRESAS.md`.
- Quem fica esquecido na fila sai depois de 8 h (não conta na média).

## Histórico e desfazer
- Clicou **Atendido** ou **remover** sem querer → botão **Desfazer** no aviso (15 s) ou aba **Histórico → ↩️ Voltar para a fila** (até `desfazer_ate_min`, padrão 60 min). A pessoa volta no mesmo lugar e o registro sai da média.
- Aba **Histórico**: chegada, saída, espera e resultado (atendido / removido / expirou / desfeito), com filtros hoje, ontem e hoje, 7 e 30 dias.
- Endereço direto: `...webhook/fila-atendimento?acao=historico&dias=7&chave=CHAVE` (JSON).
- Uso no dia a dia: capítulo 19 do `MANUAL-DO-KIT.pdf`.

