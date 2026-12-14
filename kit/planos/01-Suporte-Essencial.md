# 01 — Suporte Essencial (R$ 290/mês, horário comercial)

## Dia 1: visita inicial (cerca de 2 h)
- [ ] Rodar `scripts-windows/diagnostico-pc.ps1` em **cada computador**. Guardar os HTML na pasta do cliente.
- [ ] Anotar na ficha: roteador, internet, impressoras, sistemas usados.
- [ ] Instalar acesso remoto **RustDesk** (gratuito) em cada PC, com senha fixa. Guardar o ID e a senha no Bitwarden.
- [ ] Conferir se há backup. Se não houver, anotar como recomendação (pode virar venda do plano Empresa Protegida).

## Abertura de chamados
- [ ] Criar no Google Drive **do cliente** a planilha "Chamados" a partir de `chamados-modelo.csv` e compartilhar com você.
- [ ] Importar `fluxos/chamados-suporte.json` no n8n e preencher o ⚙️ CONFIG.
- [ ] Dar ao cliente um jeito fácil de abrir chamado: o seu WhatsApp de suporte e/ou um formulário que envia para o fluxo.

## Todo mês
- [ ] Rodar de novo o diagnóstico (pode ser pelo RustDesk).
- [ ] Enviar o **relatório mensal**: nº de chamados, tempo gasto, o que foi resolvido, recomendações.

## Modelo de mensagem do relatório
> Olá, {nome}! Segue o resumo de {mês}: {n} chamados resolvidos ({horas} h no total). Destaques: {itens}. Recomendação para o próximo mês: {recomendação}. Qualquer dúvida, é só chamar. — Odilon, Cajubyte
