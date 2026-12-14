# Relatório do teste geral — 09/12/2026

**Resultado final: 30 de 30 testes passaram** (homologação completa: `./homolog.sh testar --completo`, ~5 min).

Ambiente: cópia separada no PC (n8n 2.48.8 de teste, GLPI de teste, WhatsApp de mentira, planilha de mentira, Asaas de mentira).
Nada saiu para o WhatsApp de verdade. Além disso, o robô de pagamentos foi testado no **Asaas Sandbox real**.

## 1ª rodada: 28 de 29 — 1 falha
- ❌ "GLPI → n8n: Odilon recebe o aviso de chamado novo".
- Investigação: o GLPI entregou todos os avisos (código 200). O problema era outro: o teste manda 2 mensagens coladas de um
  contato **novo**; as duas tentavam cadastrar a mesma pessoa no GLPI ao mesmo tempo, o GLPI recusou a 2ª (erro 400) e
  **essa mensagem se perdia sem resposta**.
- Correção (robô `glpi-suporte-whatsapp`): se o cadastro falhar, o robô procura a pessoa recém-cadastrada e segue normalmente.
- Novo teste: "contato NOVO manda 2 mensagens coladas → nenhuma se perde".

## 2ª rodada: 30 de 30 ✅

| Área | Testes | O que foi conferido |
|---|---|---|
| Atendente WhatsApp | 3 | menu; ignora mensagem sem senha e de número de outra empresa |
| Fila de atendimento | 5 | entrar com posição; sair quando a equipe responde; desfazer; empresa B não vê; 15 pessoas entrando com painel aberto |
| Suporte (GLPI) | 6 | abre chamado e avisa; 2ª mensagem no mesmo chamado; 2 mensagens coladas; aviso falso ignorado; formulário sem abuso; aviso real do GLPI |
| Monitoramento dos PCs | 4 | 6 PCs ao mesmo tempo; separação por empresa; aviso de administrador; PC entra no GLPI na empresa certa |
| Agenda (2 etapas) | 9 | cartão 10h; respostas 1/2/Cancelar; lembrete 18h; cancelamento 20h sem repetir; resposta fora do prazo; chave errada |
| Pagamentos (Asaas) | 2 | cria cobrança com link só de quem vence em até 5 dias; falta de CPF; baixa quando paga; aviso sem repetir |
| Suspensão | 1 | empresa suspensa bloqueada na fila e nos PCs; volta ao normal |

Asaas Sandbox real: cobrança de R$ 290 criada (link), pagamento simulado, planilha marcada **pago = SIM** e aviso "💚 Recebidos".

## O que este teste NÃO cobre (precisa do servidor ou de algo real)
- Funcionar **24 horas** sem o PC ligado (hoje tudo roda no PC do Odilon).
- O **vigia em PCs Windows de verdade** de clientes, enviando pela internet.
- **WhatsApp de verdade** de um cliente (o número de teste já foi testado com atendente, agenda e fila).
- Planilhas Google reais de cobrança/mensalidades e a **conta Asaas de verdade**.
- Acesso de fora (painéis da fila e dos PCs abertos pelo cliente na internet).
