# Extensão "Fila de atendimento – Cajubyte"

Funciona no **Firefox (121+)** e no **Chrome/Edge**. Mostra no ícone quantas pessoas pediram atendente,
avisa quando alguém novo entra e abre o painel (no clique ou numa janela fixa).

## Instalar
- **Chrome/Edge:** `chrome://extensions` → ligar *Modo do desenvolvedor* → **Carregar sem compactação** → esta pasta.
- **Firefox (teste):** `about:debugging` → *Este Firefox* → **Carregar extensão temporária** → `manifest.json`
  (some ao fechar o Firefox).
- **Firefox (fixa, PC do Odilon):** arquivo `~/.mozilla/firefox/<perfil>/extensions/fila@cajubyte.com.br`
  contendo o caminho desta pasta + assinatura desligada no `user.js`; reiniciar o Firefox.

## Configurar
- Ícone → ⚙️ → cole o link do painel (`https://SEU-N8N/webhook/fila-atendimento?chave=CHAVE`) → **Salvar e testar**.
- Ou crie `config-local.json` nesta pasta: `{ "painel": "LINK" }` (já vem configurada; o arquivo **não** vai para o GitHub).

## Arquivos
| Arquivo | O que faz |
|---|---|
| `manifest.json` | Nome, versão, permissões, ícones |
| `background.js` | Confere a fila a cada 20 s (`INTERVALO_MIN`), número/cor do ícone, avisos |
| `popup.html/js` | Janela do clique (mostra o painel) + botão "Abrir em janela fixa" |
| `opcoes.html/js` | Tela de configuração do link |
| `comum.js` | Lê a configuração e busca os dados da fila |

Depois de mudar um `.js`: Chrome → botão ↻ da extensão; Firefox → reiniciar (ou ↻ em `about:debugging`).
Mudou o `manifest.json`? Aumente a `version`.
