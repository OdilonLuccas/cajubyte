# Kit de Automações Cajubyte — COMECE AQUI

📘 **Manual completo:** `MANUAL-DO-KIT.md`: explica tudo, passo a passo, para mexer sozinho.

Objetivo: fechou contrato → em minutos você tem a pasta do cliente com os fluxos, planilhas e o passo a passo do plano contratado.

## Fechou um contrato? Faça assim
1. Abra o terminal nesta pasta e rode:
   `./novo-cliente.sh "Nome da Empresa"`
   e digite os números dos planos (ex.: `1 3`).
2. Ele cria `clientes/nome-da-empresa/` com a ficha, o passo a passo de cada plano e os fluxos do n8n.
3. Preencha a **ficha.md**. Senhas vão só para o **Bitwarden**.
4. Siga o arquivo do plano (`01-...md`, `03-...md` etc.) do começo ao fim.

## O que tem aqui
| Pasta | Para que serve |
|---|---|
| `planos/` | Passo a passo de implantação de cada plano (01 a 06) |
| `n8n-fluxos/` | Automações prontas para importar no n8n (geradas por `_gerar_fluxos.py` e `_gerar_novos.py`; testadas na homologação: 34 testes) |
| `modelos/` | Planilhas modelo (agenda, cobranças, chamados) — importe no Google Sheets |
| `scripts-windows/` | Diagnóstico do PC e auditoria de segurança (geram relatório em HTML) |
| `servidor/` | Instalação do n8n + WhatsApp no servidor (VPS ou mini-PC); `servidor/glpi/` = sistema de chamados |
| `fila-atendimento/` | Painel da fila de espera + extensão para Firefox/Chrome |
| `homologacao/` | **Teste antes de entregar:** cópia separada com WhatsApp de mentira + 16 testes automáticos (`./homolog.sh`) |
| `monitor-pcs/` | Painel central dos PCs (o vigia fica em `scripts-windows/monitor/`) |
| `clientes/` | Uma pasta por cliente (`_MODELO` é a base) |

## Fluxos do n8n
| Fluxo | Plano | O que faz |
|---|---|---|
| `atendente-whatsapp.json` | Atendente WhatsApp | Menu, respostas por palavra-chave, aviso fora do horário, chama o dono, fica quieto quando a equipe assume |
| `lembrete-agenda.json` | Atendente WhatsApp | Agenda em 2 etapas: 10h manda cartão de confirmação (1 confirmar / 2 remarcar / 3 cancelar), 18h lembrete conforme a escolha, 20h cancela quem não respondeu; planilha atualizada sozinha (manual 10.2) |
| `cobranca-automatica.json` | Cobrança no Automático | Lembrete 3 dias antes, no dia, 3 e 7 dias depois + resumo para o dono |
| `baixa-pagamentos-asaas.json` | Cobrança / (Cajubyte) | Cria a cobrança no Asaas (link Pix/boleto/cartão na planilha) e marca pago = SIM sozinho quando o cliente paga (manual 10.10) |
| `monitoramento-plantao.json` | Plantão 24h | Testa sites/sistemas a cada 5 min e avisa no WhatsApp se cair e quando voltar |
| `chamados-suporte.json` | Suporte Essencial | (modo simples) Recebe chamado, grava na planilha e avisa você no WhatsApp |
| `glpi-suporte-whatsapp.json` | Suporte / Plantão | Abre e acompanha chamados no GLPI pelo WhatsApp; recebe a nota de 1 a 5 |
| `glpi-avisos.json` | Suporte / Plantão | Avisa o cliente (em atendimento, resposta, solução) e você (chamado novo) |
| `mensalidades-cajubyte.json` | (Cajubyte) | Cobra as mensalidades dos SEUS clientes; com 10 dias de atraso suspende robôs, fila e suporte; reativa quando pago |
| `monitor-pcs.json` + `monitor-pcs-preparar.json` | Suporte / Plantão | Monitoramento dos PCs: avisa no WhatsApp quando algo piora ou muda (e quem fez) + painel central |
| `situacao-clientes.json` | (Cajubyte) | Lista central de quem está suspenso (consultada pela fila e pelo suporte) |
| `fila-atendimento.json` | Atendente WhatsApp | Fila de espera com posição e tempo estimado + painel para a recepção |
| `carteiro-email.json` | Todos | Envia TODOS os e-mails com a marca de cada empresa: recibo, cobrança, agendamento (com convite para a agenda), boas-vindas, chamados, relatório (manual 10.11) |
| `emails-agenda.json` | Atendente / Agenda | Confirmação, lembrete, remarcação e cancelamento de consultas/exames por e-mail (manual 10.12) |
| `emails-cobranca.json` | Cobrança | Cobrança por e-mail (com botão Pagar) + recibo automático quando pago = SIM (manual 10.13) |
| `relatorio-mensal-cliente.json` | Suporte / Plantão | Dia 1: relatório do mês com os chamados do GLPI para o dono da empresa (manual 10.14) |
| `consulta-whatsapp.json` | (Cajubyte) | Você pergunta "status", "servidor", "clientes"… no WhatsApp e ele responde em blocos (manual 10.15) |

Todos têm um quadro **⚙️ CONFIG** no início: é o **único lugar que você muda** para cada cliente (nome, números, horários, textos).

Estão importados no seu n8n (http://localhost:5678) como "(MODELO)" e **desligados**, para você estudar e testar.

## Documentação
- **`MANUAL-DO-KIT.pdf`** — manual completo (cap. 10.6 GLPI, 10.7 Fila, 17 Segurança, **18 Guia de modificações**).
- **`SEGURANCA-ENTRE-EMPRESAS.md`** — travas e checklist para nenhuma empresa acessar o WhatsApp de outra.
- `servidor/glpi/LEIA-ME.md` e `fila-atendimento/LEIA-ME.md` — instalação de cada peça.

## Regras de ouro
- **Toda mudança passa pela homologação** (`homologacao/homolog.sh testar` = 🎉 TUDO CERTO) antes de ir para um cliente.
- **Uma empresa nunca vê a outra**: WAHA próprio, `segredo_webhook`, `numero_da_empresa` e chave da fila próprios para cada cliente.
- **WhatsApp não oficial (WAHA)**: use um número dedicado do cliente, sem mandar mensagens em massa para quem não é cliente. Se o número for bloqueado, o WhatsApp não devolve. Para empresas maiores, ofereça a API oficial (Meta).
- **LGPD**: dados dos clientes do seu cliente ficam na conta Google **do cliente**, não na sua.
- **Cobrança educada**: nada de ameaçar ou expor o devedor (Código de Defesa do Consumidor, art. 42).
- Sempre entregue ao cliente um **resumo por escrito** do que foi feito (modelo no fim de cada plano).
