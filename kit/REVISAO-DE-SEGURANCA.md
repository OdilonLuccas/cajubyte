# Revisão de segurança — 09/12/2026

Tudo o que foi construído até aqui: atendente, fila, GLPI e avisos, mensalidades e suspensão, monitoramento dos PCs,
extensão, servidor, site e GitHub.

## ✅ Conferido e OK
| Item | Resultado |
|---|---|
| Portas no PC de testes | n8n, WAHA e GLPI só escutam no próprio PC (127.0.0.1); banco do GLPI sem porta aberta |
| Arquivos de senhas | `~/.local/share/cajubyte-segredos` e `.env` só o dono lê (600/700) |
| GitHub (kit privado) | Nenhuma senha, chave ou telefone pessoal em **nenhuma** versão do histórico |
| GitHub (site público) | Só páginas e contatos públicos; fotos sem localização escondida |
| Endereços dos robôs | Atendente e suporte pelo WhatsApp: senha no endereço + trava de número; fila e monitoramento: chave por empresa, 10 erros = bloqueio de 15 min; situação: segredo |
| Separação entre empresas | Testado: empresa B não vê nem mexe em fila, histórico ou PCs da A |
| Painéis | Tudo que vem de fora é "escapado" (não dá para injetar código na página) |
| Vigia do Windows | Pasta só para SYSTEM/Administradores (ninguém troca o script que roda como sistema); só lê |

## 🔧 Problemas encontrados e já corrigidos
| Risco | O que podia acontecer | Correção |
|---|---|---|
| **Aviso do GLPI sem senha** | Alguém de fora fingir ser o GLPI e mandar texto de golpe para um cliente de verdade, pelo WhatsApp da Cajubyte | Senha no endereço (`segredo_glpi` / `GLPI_WEBHOOK_SEGREDO`); os textos das mensagens agora vêm **do GLPI**, nunca de quem chamou |
| **Formulário de chamado** | Digitar qualquer número e fazer o robô mandar WhatsApp para estranhos (risco de banir o número); escolher a empresa e se passar por cliente | Formulário **não** manda WhatsApp para número digitado; contato entra "sem empresa" (você confirma); limite 5/hora por IP e 3/dia por número; aviso "não verificado" para você |
| Chamados por planilha (modo simples) | Spam na planilha | Senha opcional no endereço (`segredo_formulario`) |
| **Tela do n8n no servidor** | Ficaria aberta na internet (só a senha do n8n protegendo) | Caddyfile: só `/webhook/*` fica aberto; a tela pede **uma 2ª senha** antes; cabeçalhos de segurança |
| IP real atrás do proxy | Bloqueio de tentativas pegando o IP errado | `N8N_PROXY_HOPS=1` |
| Página de testes da API do WAHA | Ligada | Desligada no servidor (`WHATSAPP_SWAGGER_ENABLED=False`) |
| Vigia aceitava `http://` | Chave da empresa viajando sem cadeado | Instalador exige `https://` (http só na rede local) |
| Backup do robô de mensalidades | Outros usuários do PC conseguiam ler | Permissão corrigida (600) |

Testado depois da correção: aviso falso sem senha → ignorado; aviso com texto de golpe → saiu o título real do chamado;
formulário → nenhum WhatsApp para o número digitado, empresa ignorada, 4º pedido bloqueado.

## 📝 Limitação conhecida
- **Bloqueio por chaves erradas** (fila e monitoramento): quando as tentativas chegam muito rápidas, o contador pode
  perder algumas e bloquear depois de mais de 10 erros (achado pelos testes da homologação). Risco baixo: as chaves têm
  32 caracteres aleatórios (adivinhar é impossível na prática). Melhoria futura: guardar o contador numa tabela do n8n
  ou limitar no Caddy/Cloudflare.

## ⚠️ Recomendações (dependem de você)
1. **Ligar a verificação em 2 etapas** no n8n (Configurações → Pessoal → MFA), no GLPI (Minhas preferências) e no GitHub/Cloudflare. **Trocar a senha mestra do Bitwarden** (pendente).
2. **Firefox:** a checagem de assinatura de extensões está desligada (para a extensão da fila). Melhor: assinar a extensão
   gratuitamente na Mozilla (modo "não listado") e religar a checagem.
3. **Chaves do GLPI dentro do ⚙️ CONFIG:** quem entra no n8n vê. Mantenha o n8n só com você e nunca mande print/arquivo do CONFIG.
4. **Versões fixas no servidor:** trocar `:latest` por versões testadas na homologação antes de atualizar.
5. **Extensão para clientes:** antes de instalar num cliente, restringir `host_permissions` ao domínio do n8n.
6. **LGPD:** fila, GLPI e monitoramento guardam nome/telefone/usuário. Contrato já prevê; apague histórico de cliente que sair.
