# Cajubyte — TI & Automação para pequenas empresas

Projeto pessoal de **portfólio** (dezembro de 2026): a estrutura técnica completa de um serviço de suporte de TI e automação para pequenas empresas, feita do zero por mim, Odilon Luccas.
O projeto foi encerrado antes de atender clientes. O código fica aberto para estudo e como demonstração.

> Todos os telefones, e-mails, endereços e IDs neste repositório são **fictícios** (ex.: `5579999999999`, `seu@email.com`, `100.x.y.z`). Nenhuma senha ou chave está aqui.

## O que tem aqui

| Pasta | O que é | Tecnologias |
|---|---|---|
| [`site/`](site/) | Site institucional estático: páginas de planos, artigos, "monte seu pacote" em JavaScript puro, SEO (JSON-LD, sitemap) | HTML, CSS, JS, GitHub Pages, Cloudflare |
| [`ferramentas/`](ferramentas/) | Geradores de identidade visual: logos, posts, cartões e páginas do site saem de um bloco de configuração | Python, Chrome headless |
| [`kit/`](kit/) | Kit de automações: atendente e agenda pelo WhatsApp, cobrança, fila de atendimento, chamados (GLPI), monitoramento de PCs Windows, **homologação com 40+ testes automáticos** | n8n, WAHA, GLPI, Docker, PowerShell, Python |
| [`servidor/`](servidor/) | Servidor caseiro: Docker Compose, proxy com HTTPS automático, acesso só pela VPN, backup criptografado, alertas e firewall | Debian, Docker, Caddy, Tailscale, restic, rclone, nftables, systemd |

## Destaques

- **Automação de atendimento** no WhatsApp com agenda, lembretes e fila de espera com painel e extensão de navegador.
- **Ambiente de homologação** isolado, com WhatsApp, e-mail e gateway de pagamento simulados: toda mudança passa pelos testes antes de ir para produção.
- **Segurança:** segredos fora do git, chaves por empresa nos webhooks, bloqueio por tentativas, firewall com política de bloqueio padrão, serviços expostos só pela VPN e revisão de segurança documentada (`kit/REVISAO-DE-SEGURANCA.md`).
- **Operação:** backup diário (local + nuvem), monitoramento com Uptime Kuma, relatório diário e aviso semanal de atualizações.

## Exemplos

<p align="center">
  <img src="ferramentas/exemplos/post-01-lancamento.png" width="260"/>
  <img src="ferramentas/exemplos/post-05-planos.png" width="260"/>
  <img src="ferramentas/exemplos/story-diagnostico.png" width="150"/>
</p>

## Licença

MIT. Pode usar e adaptar à vontade.
