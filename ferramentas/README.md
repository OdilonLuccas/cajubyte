# Cajubyte — ferramentas de marca, artes e site

Scripts em Python que eu uso para gerar **toda a identidade visual e o site** da [Cajubyte](https://cajubyte.com.br), um projeto de serviço de suporte de TI e automação para pequenas empresas em Aracaju/SE.

Em vez de editar arte por arte num programa de design, mudo um bloco de configuração (nome, telefone, preços, cores) e rodo um comando: logos, posts do Instagram, cartões de visita e as páginas do site saem atualizados de uma vez.

<p align="center">
  <img src="exemplos/post-01-lancamento.png" width="260"/>
  <img src="exemplos/post-05-planos.png" width="260"/>
  <img src="exemplos/story-diagnostico.png" width="150"/>
</p>

## O que cada script faz

| Script | Gera |
|---|---|
| `10-Gerador-de-Artes/gerar.py` | Logos (SVG/PNG), posts e stories do Instagram, flyer A5 e cartão de visita |
| `10-Gerador-de-Artes/gerar_cartao.py` | Cartões prontos para gráfica (300 dpi), folha A4 com 10 cartões e placa A4 |
| `09-Site/gerar_planos.py` | Uma página por plano de serviço, com exemplos, perguntas frequentes, dados estruturados (JSON-LD) para o Google e o `sitemap.xml` |
| `09-Site/gerar_dicas.py` | Seção de artigos `/dicas/` (golpe do Pix, backup 3-2-1, custo de suporte de TI) |

## Como funciona

- O layout é escrito em **HTML/CSS** dentro do Python e convertido em **PNG/PDF pelo Google Chrome em modo headless**. Não precisa de Photoshop, Canva nem bibliotecas extras.
- Os textos ficam no topo de cada script (bloco `CONFIG`), então dá para reaproveitar para outra marca.
- O site é estático e publicado no **GitHub Pages** com domínio próprio, HTTPS e DNS no Cloudflare.

## Como usar

Requisitos: Python 3 e Google Chrome.

```bash
python3 10-Gerador-de-Artes/gerar.py          # logos e artes
python3 10-Gerador-de-Artes/gerar_cartao.py   # impressos
CAJUBYTE_SITE=/caminho/do/site python3 09-Site/gerar_planos.py   # páginas de planos + sitemap
CAJUBYTE_SITE=/caminho/do/site python3 09-Site/gerar_dicas.py    # artigos
```

As saídas vão para `06-Marca/`, `07-Propagandas/` e `11-Impressos/`.

## Tecnologias

Python · HTML/CSS · SVG · Chrome headless · SEO (JSON-LD, sitemap) · GitHub Pages · Cloudflare

---

Feito por [Odilon Luccas](https://odilonluccas.github.io) · [LinkedIn](https://www.linkedin.com/in/odilonluccas)
