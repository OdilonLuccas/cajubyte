#!/usr/bin/env python3
"""Gera logo e artes da Cajubyte.
Para mudar textos/telefone/preços: edite o bloco CONFIG e rode:
    python3 10-Gerador-de-Artes/gerar.py
Precisa do Google Chrome instalado (usa o modo sem janela para virar PNG)."""
import base64, os, pathlib, subprocess, tempfile, re

# ---------------- CONFIG ----------------
NOME = "Cajubyte"
INSTA = "@seu.instagram"
FONE = "(79) 99999-9999"
WA = "5579999999999"
CIDADE = "Aracaju/SE"
PLANOS = [  # (nome, descrição curta, preço)
    ("Essencial", "Suporte remoto + visita agendada · seg a sex, 8h às 18h", "a partir de R$ 290/mês"),
    ("Plantão 24h", "Tudo do Essencial + emergências remotas a qualquer hora, resposta em até 2 h", "a partir de R$ 490/mês"),
    ("Atendente no WhatsApp", "Robô que responde clientes e agenda horários sozinho", "a partir de R$ 990 + R$ 149/mês"),
    ("Empresa Protegida", "Backup, antivírus, senhas, Wi-Fi seguro, treinamento contra golpes e LGPD", "a partir de R$ 900"),
]
# Cores
NAVY, CAJU, AMARELO, CREME, CASTANHA = "#12263F", "#E8542F", "#F6B21A", "#FFF7EC", "#7A4A2A"
# ----------------------------------------

BASE = pathlib.Path(__file__).resolve().parent.parent
MARCA, ARTES, SITE = BASE / "06-Marca" / "logos", BASE / "07-Propagandas" / "artes", BASE / "09-Site"
FOTO = BASE / "06-Marca" / "foto" / "odilon-rosto-sem-cracha.jpg"
QR_PNG = BASE / "06-Marca" / "qr-whatsapp.png"  # se existir, tem prioridade
QR = QR_PNG if QR_PNG.exists() else BASE / "06-Marca" / "qr-whatsapp.svg"
PERFIL_CHROME = tempfile.mkdtemp(prefix="chrome-cajubyte-")  # perfil separado: evita travar com o Chrome aberto
FONT = "'Noto Sans','DejaVu Sans',sans-serif"


def icone(fundo=None, s=1.0):
    """Caju estilizado: fruto (com 3 'bits') + castanha embaixo."""
    bg = f'<rect x="-60" y="-60" width="120" height="120" rx="28" fill="{fundo}"/>' if fundo else ""
    return f'''<g transform="scale({s})">{bg}
<path d="M-4,-44 C6,-54 20,-52 24,-46 C14,-46 6,-42 2,-36 Z" fill="#2BB673"/>
<path d="M-30,-30 C-36,-6 -30,18 -10,24 C2,27 14,24 22,16 C34,2 36,-22 28,-34 C18,-46 -20,-46 -30,-30 Z" fill="{CAJU}"/>
<path d="M-22,-26 C-26,-12 -24,0 -18,8" stroke="#fff" stroke-opacity=".35" stroke-width="5" fill="none" stroke-linecap="round"/>
<rect x="-6" y="-22" width="9" height="9" rx="2" fill="#fff"/><rect x="8" y="-22" width="9" height="9" rx="2" fill="{AMARELO}"/><rect x="8" y="-8" width="9" height="9" rx="2" fill="#fff"/>
<path d="M-2,26 C-14,30 -16,46 -4,50 C4,53 8,46 14,48 C22,50 26,40 20,32 C14,24 6,23 -2,26 Z" fill="{CASTANHA}"/>
</g>'''


def logo(neg=False):
    """Logo escolhido (opção 1): só o nome, com o pingo do j em quadradinho amarelo."""
    t1 = "#fff" if neg else NAVY
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="190" viewBox="20 0 600 190">
<text x="40" y="120" font-family="{FONT}" font-size="104" font-weight="800" letter-spacing="-3"><tspan fill="{t1}">caȷu</tspan><tspan fill="{CAJU}">byte</tspan></text>
<rect x="171" y="26" width="23" height="23" rx="3" fill="{AMARELO}"/>
<text x="44" y="165" font-family="{FONT}" font-size="22" font-weight="700" fill="{AMARELO if neg else CASTANHA}" letter-spacing="6">TI &amp; AUTOMAÇÃO · ARACAJU</text></svg>'''


def svg_icone(fundo):
    """Ícone quadrado (perfil/favicon): nome em duas linhas sobre fundo azul."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<rect width="512" height="512" rx="{0 if fundo is None else 96}" fill="{NAVY}"/>
<text x="256" y="250" text-anchor="middle" font-family="{FONT}" font-size="150" font-weight="800" letter-spacing="-5" fill="#fff">caȷu</text>
<rect x="295" y="114" width="33" height="33" rx="5" fill="{AMARELO}"/>
<text x="256" y="390" text-anchor="middle" font-family="{FONT}" font-size="150" font-weight="800" letter-spacing="-5" fill="{CAJU}">byte</text></svg>'''


def data_uri(p, mime):
    return f"data:{mime};base64," + base64.b64encode(pathlib.Path(p).read_bytes()).decode()


CSS = f"""*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:{FONT};color:{NAVY};overflow:hidden}}
.pg{{position:relative;overflow:hidden;display:flex;flex-direction:column}}
.navy{{background:{NAVY};color:#fff}}.creme{{background:{CREME}}}
h1{{font-weight:800;letter-spacing:-.02em;line-height:1.05}} .c{{color:{CAJU}}} .a{{color:{AMARELO}}}
.pill{{display:inline-block;background:{CAJU};color:#fff;font-weight:800;border-radius:999px}}
.chk li{{list-style:none;font-weight:700}} .chk li:before{{content:"✓";color:{CAJU};font-weight:900;margin-right:.45em}}
.foot{{display:flex;justify-content:space-between;align-items:center;font-weight:700}}
.blob{{position:absolute;border-radius:50%;opacity:.12;background:{CAJU}}}"""


def pagina(w, h, corpo, extra=""):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}{extra}</style></head><body><div class="pg" style="width:{w}px;height:{h}px">{corpo}</div></body></html>'


def rodape(fs=34, cor="#fff"):
    return f'<div class="foot" style="font-size:{fs}px;color:{cor}"><span>💬 {FONE}</span><span>📷 {INSTA}</span></div>'


def logo_img(h, neg=True):
    return f'<img src="{data_uri_text(logo(neg))}" style="height:{h}px;align-self:flex-start">'


def data_uri_text(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def artes():
    foto = data_uri(FOTO, "image/jpeg") if FOTO.exists() else ""
    qr = data_uri(QR, "image/png" if QR.suffix == ".png" else "image/svg+xml") if QR.exists() else ""
    P = 80
    A = {}
    A["post-01-lancamento"] = (1080, 1080, f'''<div class="pg navy" style="width:1080px;height:1080px;padding:{P}px">
<div class="blob" style="width:700px;height:700px;right:-250px;top:-200px"></div>{logo_img(150)}
<h1 style="font-size:84px;margin-top:70px">Você cuida do negócio.<br><span class="a">A tecnologia cuida do resto.</span></h1>
<ul class="chk" style="font-size:38px;margin-top:50px;line-height:1.7"><li>WhatsApp que atende e agenda sozinho</li><li>Suporte de TI e backup</li><li>Segurança contra golpes</li></ul>
<div style="margin-top:auto"><span class="pill" style="font-size:36px;padding:18px 38px;margin-bottom:40px;margin-top:20px">Diagnóstico grátis</span>{rodape()}</div></div>''')
    A["post-02-faltas"] = (1080, 1080, f'''<div class="pg creme" style="width:1080px;height:1080px;padding:{P}px">
<h1 style="font-size:60px">5 faltas por semana × R$ 150</h1><h1 class="c" style="font-size:150px;margin:30px 0">R$ 3.000</h1>
<h1 style="font-size:60px">por mês que somem. 💸</h1>
<p style="font-size:38px;margin-top:50px;line-height:1.45">Um WhatsApp que <b>confirma o horário na véspera</b> e libera a vaga quando o cliente desmarca. No automático, 24 h por dia.</p>
<div style="margin-top:auto">{logo_img(115, False)}<div style="height:24px"></div>{rodape(32, NAVY)}</div></div>''')
    A["post-03-seguranca"] = (1080, 1080, f'''<div class="pg navy" style="width:1080px;height:1080px;padding:{P}px">
<p style="font-size:44px;opacity:.85">“Oi, sou do banco, preciso confirmar seu acesso…” 🚨</p>
<h1 style="font-size:80px;margin:40px 0">3 regras que protegem<br><span class="a">sua empresa hoje</span></h1>
<ol style="font-size:40px;line-height:1.6;padding-left:50px;font-weight:700"><li>Verificação em 2 etapas no WhatsApp e e-mail</li><li>Nunca passe código recebido por SMS</li><li>Backup fora do computador da empresa</li></ol>
<div style="margin-top:auto">{rodape()}</div></div>''')
    A["post-04-cobranca"] = (1080, 1080, f'''<div class="pg creme" style="width:1080px;height:1080px;padding:{P}px">
<h1 style="font-size:90px">Cobrar cliente é chato.<br><span class="c">Esquecer de cobrar é pior.</span></h1>
<p style="font-size:40px;margin-top:60px;line-height:1.5">Seu cliente recebe o <b>lembrete com Pix</b> antes do vencimento, e você recebe a <b>lista de quem pagou</b>. Sem constrangimento. 💚</p>
<div style="margin-top:auto">{logo_img(115, False)}<div style="height:24px"></div>{rodape(32, NAVY)}</div></div>''')
    linhas = "".join(f'<div style="background:#fff;border-radius:24px;padding:26px 32px;border-left:12px solid {CAJU}"><div style="display:flex;justify-content:space-between;gap:20px;align-items:baseline"><b style="font-size:40px">{n}</b><b class="c" style="font-size:30px;white-space:nowrap">{pr}</b></div><p style="font-size:27px;margin-top:6px;opacity:.85">{d}</p></div>' for n, d, pr in PLANOS)
    A["post-05-planos"] = (1080, 1350, f'''<div class="pg creme" style="width:1080px;height:1350px;padding:70px">
{logo_img(115, False)}<h1 style="font-size:70px;margin:36px 0 34px">Planos para a sua empresa</h1>
<div style="display:flex;flex-direction:column;gap:22px">{linhas}</div>
<p style="font-size:30px;margin-top:30px"><b>Diagnóstico de 30 min grátis</b> · presencial em Aracaju, remoto em qualquer lugar</p>
<div style="margin-top:auto">{rodape(32, NAVY)}</div></div>''')
    A["post-06-quem-sou"] = (1080, 1080, f'''<div class="pg navy" style="width:1080px;height:1080px;padding:{P}px">
<div style="display:flex;gap:50px;align-items:center"><img src="{foto}" style="width:330px;height:330px;border-radius:50%;border:10px solid {CAJU};object-fit:cover">
<h1 style="font-size:76px">Prazer,<br><span class="a">Odilon</span> 👋</h1></div>
<p style="font-size:37px;line-height:1.5;margin-top:50px">Analista de TI em Aracaju, Ciência da Computação, pós em Cloud e Segurança da Informação, ITIL 4 e Analista SOC.</p>
<p style="font-size:37px;line-height:1.5;margin-top:24px">Criei a <b class="a">Cajubyte</b> para levar às pequenas empresas a tecnologia das grandes, com preço justo.</p>
<div style="margin-top:auto">{rodape()}</div></div>''')
    A["story-diagnostico"] = (1080, 1920, f'''<div class="pg navy" style="width:1080px;height:1920px;padding:110px 90px">
<div class="blob" style="width:900px;height:900px;left:-300px;bottom:-300px"></div>{logo_img(170)}
<h1 style="font-size:110px;margin-top:180px">Diagnóstico<br><span class="a">tecnológico</span><br>grátis</h1>
<p style="font-size:48px;margin-top:60px;line-height:1.45">30 minutos para descobrir onde sua empresa perde <b>tempo</b>, <b>dinheiro</b> e <b>segurança</b>.</p>
<div style="margin-top:auto;display:flex;flex-direction:column;gap:40px"><span class="pill" style="font-size:52px;padding:30px 50px;text-align:center">Responda DIAGNÓSTICO 👆</span>{rodape(42)}</div></div>''')
    A["flyer-a5"] = (1748, 2480, f'''<div class="pg creme" style="width:1748px;height:2480px;padding:140px">
{logo_img(200, False)}<h1 style="font-size:150px;margin-top:120px">Você cuida do negócio.<br><span class="c">A tecnologia cuida do resto.</span></h1>
<ul class="chk" style="font-size:68px;line-height:1.75;margin-top:100px"><li>WhatsApp que atende e agenda sozinho</li><li>Suporte de TI mensal ou 24 h</li><li>Backup e proteção contra golpes</li><li>Site e Google Maps para ser encontrado</li></ul>
<div style="margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;gap:60px">
<div><span class="pill" style="font-size:72px;padding:34px 60px">Diagnóstico grátis</span><p style="font-size:62px;font-weight:800;margin-top:60px">💬 {FONE}<br>📷 {INSTA}</p></div>
<div style="text-align:center"><img src="{qr}" style="width:520px;background:#fff;padding:24px;border-radius:24px"><p style="font-size:44px;font-weight:700;margin-top:16px">Aponte a câmera</p></div></div></div>''')
    A["cartao-visita-frente"] = (1063, 591, f'''<div class="pg navy" style="width:1063px;height:591px;padding:70px;justify-content:center;align-items:center">
<img src="{data_uri_text(logo(True))}" style="height:220px"><p style="font-size:34px;margin-top:40px;opacity:.9">Você cuida do negócio. <span class="a">A tecnologia cuida do resto.</span></p></div>''')
    A["cartao-visita-verso"] = (1063, 591, f'''<div class="pg creme" style="width:1063px;height:591px;padding:60px 64px;flex-direction:row;gap:50px;align-items:center">
<div style="flex:1"><h1 style="font-size:52px">Odilon Luccas</h1><p class="c" style="font-size:28px;font-weight:800;margin:6px 0 30px">Analista de TI · Automação e Segurança</p>
<p style="font-size:30px;line-height:1.7;font-weight:700">💬 {FONE}<br>📷 {INSTA}<br>📍 {CIDADE} · presencial e remoto</p></div>
<div style="text-align:center"><img src="{qr}" style="width:300px;background:#fff;padding:14px;border-radius:16px"><p style="font-size:22px;font-weight:700">WhatsApp</p></div></div>''')
    A["perfil-instagram"] = (1080, 1080, f'''<div class="pg" style="width:1080px;height:1080px;background:{NAVY};align-items:center;justify-content:center">
<img src="{data_uri_text(svg_icone(None))}" style="width:860px"></div>''')
    return A


def render(nome, w, h, html, pasta):
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(pagina(w, h, html) if not html.startswith("<!doctype") else html)
    out = pasta / f"{nome}.png"
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", f"--user-data-dir={PERFIL_CHROME}", "--no-first-run", "--hide-scrollbars", f"--window-size={w},{h}",
                    "--virtual-time-budget=3000", f"--screenshot={out}", f"file://{f.name}"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=90)
    os.unlink(f.name)
    print("ok", out.relative_to(BASE))


def main():
    MARCA.mkdir(parents=True, exist_ok=True); ARTES.mkdir(parents=True, exist_ok=True)
    (MARCA / "cajubyte-logo.svg").write_text(logo(False), encoding="utf-8")
    (MARCA / "cajubyte-logo-negativo.svg").write_text(logo(True), encoding="utf-8")
    (MARCA / "cajubyte-icone.svg").write_text(svg_icone(CREME), encoding="utf-8")
    render("cajubyte-logo", 600, 190, f'<img src="{data_uri_text(logo(False))}">', MARCA)
    render("cajubyte-logo-negativo", 600, 190, f'<div style="background:{NAVY}"><img src="{data_uri_text(logo(True))}"></div>', MARCA)
    render("cajubyte-icone", 512, 512, f'<img src="{data_uri_text(svg_icone(CREME))}">', MARCA)
    for nome, (w, h, html) in artes().items():
        render(nome, w, h, html, ARTES)
    # site
    (SITE / "logo.svg").write_text(logo(True), encoding="utf-8")
    (SITE / "favicon.svg").write_text(svg_icone(CREME), encoding="utf-8")


if __name__ == "__main__":
    main()
