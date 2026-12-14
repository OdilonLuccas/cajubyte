#!/usr/bin/env python3
"""Gera a seção /dicas/ do site (artigos curtos que ajudam o Google a achar a Cajubyte).

Uso:  python3 gerar_dicas.py      (depois rode gerar_planos.py para atualizar o sitemap)
Para criar um artigo novo: copie um item da lista ARTIGOS, mude slug/título/texto e rode de novo.
"""
import os, json, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gerar_planos import wa, WA_SVG, URL, SITE

ARTIGOS = [
  dict(slug="quanto-custa-suporte-de-ti-aracaju", data="2026-12-08",
       titulo="Quanto custa suporte de TI para pequena empresa em Aracaju?",
       resumo="Avulso ou mensal? Veja quanto custa manter computadores, rede e WhatsApp funcionando numa pequena empresa e quando cada modelo compensa.",
       corpo="""
<p>Quem tem uma pequena empresa em Aracaju normalmente só lembra da TI quando algo quebra: o computador do caixa trava, a impressora para, o Wi-Fi cai no meio do atendimento. Nessa hora, o custo não é só o conserto, é o <b>tempo parado</b>.</p>
<h2>Os dois jeitos de contratar</h2>
<h3>1. Atendimento avulso (só quando quebra)</h3>
<p>Você chama um técnico quando dá problema e paga por visita ou por serviço. Em Aracaju, serviços simples como formatação ou limpeza costumam começar em torno de R$ 100 a R$ 150 por equipamento. Parece barato, mas:</p>
<ul><li>ninguém cuida da prevenção (backup, atualização, antivírus);</li><li>cada técnico encontra uma situação diferente e cobra o diagnóstico de novo;</li><li>o problema volta, porque a causa não foi tratada.</li></ul>
<h3>2. Plano mensal (para não quebrar)</h3>
<p>Você paga um valor fixo por mês e tem alguém que conhece sua estrutura, acompanha e resolve rápido, muitas vezes de forma remota, sem esperar visita. Na Cajubyte, o <a href="/planos/suporte-essencial/">Suporte Essencial</a> começa em <b>R$ 290/mês</b>, com suporte remoto e visita agendada em Aracaju.</p>
<h2>Quando o plano mensal compensa?</h2>
<ul><li>Você tem <b>3 ou mais computadores</b> ou depende do sistema para vender/atender;</li><li>já perdeu arquivos ou teve vírus;</li><li>usa WhatsApp e e-mail para fechar negócio (se cair, você perde cliente);</li><li>precisa cumprir a LGPD (clínicas, escritórios de contabilidade e advocacia).</li></ul>
<h2>O que perguntar antes de contratar qualquer empresa de TI</h2>
<ol><li>O preço é fechado antes de começar?</li><li>Quanto tempo leva para responder um chamado?</li><li>Quem faz o backup e com que frequência ele é testado?</li><li>O atendimento é feito por quem, e de onde? (empresa de fora × alguém local)</li><li>Tem contrato com cláusula de proteção de dados?</li></ol>
<p>Se quiser uma avaliação do seu caso, a Cajubyte faz um <b>diagnóstico gratuito de 30 minutos</b> e diz o que realmente precisa, sem empurrar plano.</p>"""),
  dict(slug="golpe-do-pix-whatsapp-empresas", data="2026-12-08",
       titulo="Golpe do Pix e WhatsApp clonado: 7 cuidados para pequenas empresas",
       resumo="Os golpes mais comuns contra pequenas empresas em 2026 e 7 medidas simples, que qualquer equipe consegue aplicar hoje.",
       corpo="""
<p>"Oi, sou do banco, preciso confirmar seu acesso…" Essa mensagem, ou uma variação dela, chega todo dia em empresas de Aracaju. Os golpistas sabem que pequenos negócios têm pouca gente, pouca proteção e muita pressa.</p>
<h2>Os golpes mais comuns</h2>
<ul><li><b>WhatsApp clonado:</b> o golpista pede o código de 6 dígitos que chegou por SMS e assume o número da empresa;</li><li><b>Falso funcionário do banco:</b> liga ou manda mensagem pedindo para "confirmar" dados ou instalar um aplicativo;</li><li><b>Boleto ou Pix adulterado:</b> e-mail parecido com o de um fornecedor, com dados bancários trocados;</li><li><b>Falso cliente:</b> manda "comprovante" de Pix que nunca caiu.</li></ul>
<h2>7 cuidados que resolvem a maior parte</h2>
<ol><li>Ative a <b>confirmação em duas etapas</b> no WhatsApp (Configurações › Conta) e no e-mail.</li><li><b>Nunca</b> passe para ninguém um código recebido por SMS, nem para "o suporte do WhatsApp".</li><li>Confirme por <b>telefone conhecido</b> qualquer pedido de mudança de conta bancária de fornecedor.</li><li>Só libere mercadoria depois de ver o Pix <b>no extrato do banco</b>, não no comprovante.</li><li>Tenha <b>backup fora do computador</b> da empresa (nuvem), para o caso de vírus que sequestra arquivos.</li><li>Use senhas diferentes e um <b>gerenciador de senhas</b>.</li><li>Faça um treinamento rápido com a equipe: 15 minutos evitam o prejuízo.</li></ol>
<p>Quer saber se a sua empresa está protegida? O plano <a href="/planos/empresa-protegida/">Empresa Protegida</a> faz esse ajuste completo: backup, antivírus, senhas, Wi-Fi seguro e treinamento contra golpes.</p>"""),
  dict(slug="backup-3-2-1-pequena-empresa", data="2026-12-08",
       titulo="Backup 3-2-1: como não perder os dados da sua empresa",
       resumo="Se o computador queimasse hoje, o que você perderia? A regra 3-2-1 explicada de forma simples para pequenas empresas.",
       corpo="""
<p>Planilhas de clientes, notas fiscais, fotos, contratos, o sistema de agendamento… Em muitas pequenas empresas tudo isso fica <b>num único computador</b>. Se ele queimar, for roubado ou pegar vírus, o prejuízo é enorme.</p>
<h2>A regra 3-2-1</h2>
<ul><li><b>3 cópias</b> dos dados (o original + 2 cópias);</li><li>em <b>2 lugares diferentes</b> (por exemplo, o computador e um HD externo);</li><li>sendo <b>1 fora da empresa</b> (na nuvem), para o caso de roubo, incêndio ou vírus.</li></ul>
<h2>Os erros mais comuns</h2>
<ul><li>Backup que <b>nunca foi testado</b>: no dia que precisa, não funciona;</li><li>HD externo <b>sempre ligado</b> no computador: o vírus criptografa ele também;</li><li>Depender da memória de alguém para "fazer o backup na sexta".</li></ul>
<h2>Como fazer sem depender de ninguém lembrar</h2>
<p>O backup precisa ser <b>automático</b> e <b>monitorado</b>: roda sozinho todo dia, e se falhar alguém é avisado. É assim que a Cajubyte configura nos planos <a href="/planos/suporte-essencial/">Suporte Essencial</a> e <a href="/planos/empresa-protegida/">Empresa Protegida</a>.</p>
<p>Não sabe se o seu backup está funcionando? Peça o diagnóstico gratuito: em 30 minutos dá para descobrir.</p>"""),
]

CSS_EXTRA = """<style>.art{max-width:760px;margin:0 auto}.art h2{margin-top:28px}.art p,.art li{font-size:1.05rem;line-height:1.7}
.art ul,.art ol{padding-left:22px}.meta{color:#7A4A2A;font-size:.9rem;margin:6px 0 22px}.art>p:last-of-type{margin-top:16px}.lista a{display:block;padding:18px 20px;border:1px solid #e6e1d8;border-radius:14px;margin:12px 0;text-decoration:none;color:inherit;background:#fff}
.lista a b{display:block;font-size:1.15rem;color:#12263F}.lista a span{color:#555}</style>"""

def cab(titulo, desc, url, ld, extra=""):
    e = html.escape
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)} | Cajubyte</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#12263F">
<meta property="og:type" content="article"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Cajubyte">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{URL}/og.png"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/planos/planos.css">{CSS_EXTRA}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head><body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<div class="top"><div class="wrap"><nav aria-label="Principal">
<a class="logo" href="/" aria-label="Cajubyte — início"><img src="/logo.svg" alt="Cajubyte TI &amp; Automação" width="160" height="52"></a>
<ul><li><a href="/#servicos">Serviços</a></li><li><a href="/#como">Como funciona</a></li><li><a href="/dicas/">Dicas</a></li><li><a href="/#duvidas">Dúvidas</a></li></ul>
<a class="btn" href="{wa("Olá! Li uma dica no site e quero o diagnóstico gratuito.")}">Fale comigo</a></nav></div></div>
'''

RODAPE = f'''<section class="cta"><div class="wrap"><h2>Quer ajuda com isso na sua empresa?</h2>
<p>Diagnóstico gratuito de 30 minutos, sem compromisso. Presencial em Aracaju, remoto para qualquer lugar.</p>
<a class="btn" href="{wa("Olá! Li uma dica no site e quero o diagnóstico gratuito.")}">Quero meu diagnóstico gratuito</a></div></section>
</main>
<footer><div class="wrap">© 2026 Cajubyte — TI &amp; Automação · Aracaju/SE · <a href="/">cajubyte.com.br</a> · <a href="/dicas/">Dicas</a> · <a href="https://www.instagram.com//" rel="noopener" target="_blank">@seu.instagram</a> · <a href="mailto:contato@cajubyte.com.br">contato@cajubyte.com.br</a></div></footer>
<a class="wa" href="{wa("Olá! Li uma dica no site e quero o diagnóstico gratuito.")}" aria-label="Conversar no WhatsApp">{WA_SVG}<span>WhatsApp</span></a>
</body></html>
'''

def artigo(a):
    url = f"{URL}/dicas/{a['slug']}/"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": a["titulo"], "description": a["resumo"],
          "datePublished": a["data"], "dateModified": a["data"], "inLanguage": "pt-BR", "mainEntityOfPage": url,
          "image": URL + "/og.png", "author": {"@type": "Person", "name": "Odilon Luccas"},
          "publisher": {"@type": "Organization", "name": "Cajubyte", "logo": {"@type": "ImageObject", "url": URL + "/logo.svg"}}}
    d = a["data"].split("-")
    return cab(a["titulo"], a["resumo"], url, ld) + f'''<main id="conteudo"><section><div class="wrap art">
<div class="crumb"><a href="/">Início</a> › <a href="/dicas/">Dicas</a></div>
<h1>{html.escape(a["titulo"])}</h1><p class="meta">Por Odilon Luccas, especialista em TI · {d[2]}/{d[1]}/{d[0]}</p>
{a["corpo"]}
</div></section>
''' + RODAPE

def indice():
    url = f"{URL}/dicas/"
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Dicas Cajubyte", "url": url,
          "blogPost": [{"@type": "BlogPosting", "headline": a["titulo"], "url": f"{URL}/dicas/{a['slug']}/"} for a in ARTIGOS]}
    itens = "".join(f'<a href="/dicas/{a["slug"]}/"><b>{html.escape(a["titulo"])}</b><span>{html.escape(a["resumo"])}</span></a>' for a in ARTIGOS)
    return cab("Dicas de TI e segurança para pequenas empresas", "Dicas práticas de tecnologia, segurança e automação para pequenas empresas de Aracaju.", url, ld) + f'''<main id="conteudo"><section><div class="wrap art">
<div class="crumb"><a href="/">Início</a> › Dicas</div>
<h1>Dicas de TI e segurança para pequenas empresas</h1>
<p>Conteúdo direto ao ponto, sem "tecniquês", para quem tem um negócio e quer que a tecnologia funcione.</p>
<div class="lista">{itens}</div></div></section>
''' + RODAPE

def main():
    os.makedirs(os.path.join(SITE, "dicas"), exist_ok=True)
    open(os.path.join(SITE, "dicas", "index.html"), "w").write(indice())
    for a in ARTIGOS:
        d = os.path.join(SITE, "dicas", a["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(artigo(a))
        print("ok", a["slug"])

if __name__ == "__main__":
    main()
