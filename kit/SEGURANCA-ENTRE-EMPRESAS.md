# Segurança: uma empresa nunca acessa o WhatsApp de outra

No servidor da Cajubyte rodam robôs de várias empresas. Estas travas impedem que um cliente (ou um estranho)
veja ou use o WhatsApp, a fila ou os dados de outra empresa.

## 1. Cada empresa tem o seu WhatsApp isolado
- **Um WAHA (container) por empresa**, cada um com a sua `WAHA_API_KEY` e senha do painel (nunca repetir).
- O WAHA só escuta dentro do servidor (`127.0.0.1` / rede do Docker). Nunca abrir a porta 3000 na internet.
- No n8n, uma credencial por empresa: **"WAHA – Nome da Empresa"**. O cliente não tem acesso ao n8n.

## 2. Senha no endereço do webhook (`segredo_webhook`)
- Os endereços que recebem mensagens (atendente, suporte) são públicos. Sem trava, qualquer um poderia
  mandar uma "mensagem falsa" e fazer o robô enviar mensagens pelo WhatsApp da empresa.
- No ⚙️ CONFIG do robô: `segredo_webhook: '<openssl rand -hex 16>'`.
- No WAHA da empresa, a URL do webhook termina com `?segredo=<o mesmo valor>`.
- Pedido sem a senha certa é **ignorado**.

## 3. Trava de número (`numero_da_empresa`)
- No ⚙️ CONFIG: `numero_da_empresa: '55799XXXXXXXX'` (o número do WhatsApp DAQUELA empresa).
- Se o robô for ligado por engano na sessão de outra empresa, a mensagem chega com outro número
  e o robô **não responde**.

## 4. Fila do atendente separada por empresa
- O robô da fila tem a lista `empresas` com **uma chave por empresa** (mínimo 16 caracteres, `openssl rand -hex 16`).
- Com a chave da empresa A só se vê e só se mexe na fila da A.
- Quem errar a chave 10 vezes fica **bloqueado por 15 min** (pelo IP real, vindo do Cloudflare/proxy).
- O link do painel contém a chave: entregar só ao responsável da empresa. Vazou? Troque a chave no CONFIG
  (da fila e do atendente) e mande o link novo.

## Checklist ao cadastrar um cliente novo
- [ ] WAHA próprio, com API key e senha novas (guardar no Bitwarden, pasta Cajubyte/Clientes).
- [ ] Credencial "WAHA – Empresa" no n8n, usada só nos robôs dessa empresa.
- [ ] `segredo_webhook` novo + URL do webhook no WAHA com `?segredo=`.
- [ ] `numero_da_empresa` preenchido.
- [ ] Chave própria da fila (entrada nova em `empresas`) e `fila_chave` igual no atendente.
- [ ] `somente_numeros: []` (tirar o modo teste) só depois de testar.

Testado em 09/12/2026: sem senha → ignorado; número de outra empresa → ignorado; empresa B não vê nem altera a
fila da A; 10 chaves erradas → bloqueio 429, sem bloquear o próprio atendente.
