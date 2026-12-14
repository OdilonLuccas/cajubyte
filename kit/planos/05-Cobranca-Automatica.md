# 05 — Cobrança no Automático

## Pergunte ao cliente
1. Onde ele controla hoje quem deve (caderno, planilha, sistema)?
2. Chave Pix / link de pagamento.
3. Em que dias quer o lembrete: padrão = 3 dias antes, no dia, 3 e 7 dias depois.
4. Quem marca "pago" na planilha? (precisa ser alguém da equipe dele)

## Implantação
- [ ] Servidor n8n + WAHA (igual ao plano 03; se ele já tem o atendente, usa o mesmo).
- [ ] Criar a planilha "Cobrancas" no Google **do cliente** a partir de `cobrancas-modelo.csv`.
- [ ] Importar `fluxos/cobranca-automatica.json`, preencher o ⚙️ CONFIG e ajustar os textos com o cliente.
- [ ] Teste: colocar o **seu** número numa linha com vencimento daqui a 3 dias e executar manualmente.
- [ ] Ativar. O fluxo espera 20 segundos entre as mensagens para não parecer spam.

## Regras
- Mensagens educadas; nunca ameaçar nem expor a dívida para outras pessoas.
- Só mandar para clientes que forneceram o WhatsApp para contato.
