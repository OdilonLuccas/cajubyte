# Servidor Cajubyte

Servidor caseiro da Cajubyte TI & Automação (Debian 13 + Docker + Tailscale), montado em 09/12/2026.
Painel: https://painel.cajubyte.com.br (só abre com o Tailscale ligado).

## Comece por aqui
| Documento | Para quê |
|---|---|
| [docs/MANUAL-NOVO-CLIENTE.md](docs/MANUAL-NOVO-CLIENTE.md) | Passo a passo para colocar (e tirar) um cliente |
| [docs/LEIA-ME.md](docs/LEIA-ME.md) | Guia técnico completo: backup, avisos, segurança, manutenção |

## Pastas
| Pasta | O que tem |
|---|---|
| `config/` | Cópia do que roda no servidor (`/srv/cajubyte`): compose.yaml, Caddyfile, painel, GLPI, Caddy com Cloudflare |
| `config/sistema/` | Scripts e timers do sistema: backup, saúde, atualizações, firewall, início automático |
| `config/segredos/` | **Senhas e chaves. Nunca vai para o GitHub** (.gitignore). Cópia também no Bitwarden. |
| `scripts/` | Instalação do zero (1, 2, 2b, 3) e `gerar_pdf.py` (refaz o PDF do manual) |
| `docs/` | Documentação; `docs/historico/` = registros da instalação |

## Regras
- Senha nunca no git, no e-mail nem no WhatsApp: só no Bitwarden (pasta Cajubyte/Servidor) e em `config/segredos/`.
- Mudou algo no servidor? Atualize a cópia em `config/`, o `docs/LEIA-ME.md` e rode `python3 scripts/gerar_pdf.py`.
