# Homologação — testar sem risco antes de levar para os clientes

Uma cópia separada de tudo, só no seu PC, com **WhatsApp de mentira** (nada sai de verdade), **GLPI de teste** e **n8n de teste**.
Os robôs rodam exatamente como na produção (mesmos nomes internos), só com senhas e números de teste.

## Comandos (na pasta `homologacao`)
| Comando | O que faz |
|---|---|
| `./homolog.sh subir` | Liga tudo. Na 1ª vez cria as senhas, prepara o GLPI e importa os robôs (~5 min) |
| `./homolog.sh importar` | Leva a versão **atual** dos robôs do kit para a homologação (rode depois de mudar algo) |
| `./homolog.sh testar` | Bateria de testes automáticos (~3 min). `--rapido` pula a suspensão; `--completo` inclui o aviso real do GLPI |
| `./homolog.sh abrir` | Abre: WhatsApp de mentira, painel dos PCs, painel da fila e GLPI |
| `./homolog.sh status` / `parar` | Ver o que está ligado / desligar (dados guardados) |
| `./homolog.sh zerar` | Apaga tudo da homologação e começa do zero |

## Endereços (só neste PC)
- **WhatsApp de mentira:** http://127.0.0.1:3010 — escreva como cliente, escolha o robô (Atendente ou Suporte), veja as respostas em verde e os avisos do Odilon no quadro laranja. "Equipe responde" simula alguém da empresa respondendo pelo celular.
- **n8n:** http://127.0.0.1:5690 (na 1ª vez ele pede para criar um usuário — é só da homologação)
- **GLPI:** http://127.0.0.1:8091 — usuário `odilon`, senha `GLPI_ODILON_SENHA` em `~/.local/share/cajubyte-segredos/homolog.env`
- Senhas e chaves de teste: `~/.local/share/cajubyte-segredos/homolog.env`

## O que os testes conferem (30 com --completo)
Atendente (menu, senha do endereço, número de outra empresa) · Fila (entrar, sair quando a equipe responde, desfazer,
empresa B não vê, bloqueio de chaves erradas) · Suporte GLPI (abre chamado, 2ª mensagem no mesmo chamado, contato novo com 2 mensagens coladas, aviso falso
ignorado, formulário sem abuso, aviso real do GLPI) · Monitoramento (6 PCs ao mesmo tempo, separação por empresa, aviso
de administrador com quem fez, PC entra no GLPI na empresa certa e outra empresa não mexe nele) · Agenda em 2 etapas (pergunta das 10h só
para amanhã, respostas 1/2/"Cancelar" atualizam a planilha, remarcar pausa o robô e avisa o Odilon, lembrete e resumo das 18h, cancelamento
das 20h sem repetir, resposta depois do prazo, '1' de quem não tem horário cai no menu, chave errada) · Pagamentos Asaas (cria a cobrança com link só de quem vence em até 5 dias, aponta falta de CPF, dá baixa quando paga e avisa uma vez só) · Suspensão (fila e PCs da empresa suspensa bloqueados).

## Limites
- A **agenda** usa uma **planilha de mentira** (dentro do WhatsApp de mentira, em `/_planilha/Agenda`) e roda por um endereço
  (`homolog-agenda-rodar`, com a hora simulada) em vez do relógio.
- A **baixa automática (Asaas)** usa a mesma planilha de mentira (`/_planilha/Cobrancas`) e um **Asaas de mentira** (`/_asaas/v3`, chave `chave-falsa-asaas`); roda por `homolog-asaas-rodar`.
- Os outros robôs que usam **planilha Google** (cobrança, mensalidades, chamados por planilha) entram **desligados**
  (precisariam de planilhas de teste). Teste-os à mão com uma cópia da planilha.
- O vigia do Windows só é testado de verdade num PC Windows (use `-Url http://IP-DESTE-PC:5690/webhook/cajubyte-pcs` na rede local
  depois de liberar a porta, ou aguarde o servidor).
- Para testar uma **versão nova do n8n**: mude `N8N_VERSAO` no `homolog.env`, `./homolog.sh subir`, `./homolog.sh testar`.
