#!/usr/bin/env python3
"""Gera cartão de visita (PDF A4 para imprimir em casa + PNG para gráfica) e placa A4 da Cajubyte."""
import base64, pathlib, subprocess, tempfile
PERFIL_CHROME = tempfile.mkdtemp(prefix="chrome-cajubyte-")

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / "11-Impressos"
OUT.mkdir(exist_ok=True)
NAVY, CAJU, AMARELO, CREME, CASTANHA = "#12263F", "#E8542F", "#F6B21A", "#FFF7EC", "#7A4A2A"
FONT = "'Noto Sans','DejaVu Sans',sans-serif"
QR = "data:image/svg+xml;base64," + base64.b64encode((BASE / "06-Marca" / "qr-whatsapp.svg").read_bytes()).decode()

def logo(neg, size):
    t1 = "#fff" if neg else NAVY
    return f'''<svg viewBox="20 0 600 190" style="width:{size}">
<text x="40" y="120" font-family="{FONT}" font-size="104" font-weight="800" letter-spacing="-3"><tspan fill="{t1}">caȷu</tspan><tspan fill="{CAJU}">byte</tspan></text>
<rect x="171" y="26" width="23" height="23" rx="3" fill="{AMARELO}"/>
<text x="44" y="165" font-family="{FONT}" font-size="22" font-weight="700" fill="{AMARELO if neg else CASTANHA}" letter-spacing="6">TI &amp; AUTOMAÇÃO · ARACAJU</text></svg>'''

FRENTE = f'''<div class="c frente">{logo(True, "62mm")}
<div class="slogan">Tecnologia que não deixa<br>sua empresa parar.</div><div class="barra"></div></div>'''
VERSO = f'''<div class="c verso"><div class="info">
<div class="nome">Odilon Luccas</div><div class="cargo">Especialista em TI &amp; Automação</div>
<div class="lin"><b>WhatsApp</b> (79) 99999-9999</div>
<div class="lin"><b>E-mail</b> contato@cajubyte.com.br</div>
<div class="lin"><b>Site</b> cajubyte.com.br</div>
<div class="lin"><b>Instagram</b> @seu.instagram</div>
<div class="serv">Suporte · Segurança · WhatsApp automático · Sites</div></div>
<div class="qr"><img src="{QR}"><span>Chame no<br>WhatsApp</span></div></div>'''

CSS = f'''*{{margin:0;padding:0;box-sizing:border-box}}body{{font-family:{FONT};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.c{{width:90mm;height:50mm;position:relative;overflow:hidden}}
.frente{{background:{NAVY};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3mm}}
.slogan{{color:#fff;font-size:8.5pt;text-align:center;line-height:1.35;opacity:.9}}
.barra{{position:absolute;bottom:0;left:0;right:0;height:2.2mm;background:linear-gradient(90deg,{CAJU} 70%,{AMARELO} 70%)}}
.verso{{background:#fff;color:{NAVY};display:flex;padding:5mm 5mm 5mm 6mm;gap:3mm;border-left:2.2mm solid {CAJU}}}
.info{{flex:1}}.nome{{font-size:12pt;font-weight:800}}.cargo{{font-size:7pt;color:{CASTANHA};font-weight:700;margin-bottom:2.2mm}}
.lin{{font-size:7.2pt;line-height:1.55}}.lin b{{display:inline-block;width:15mm;color:{CAJU};font-weight:700}}
.serv{{font-size:5.8pt;margin-top:2mm;color:#555}}
.qr{{width:22mm;text-align:center;display:flex;flex-direction:column;justify-content:center}}.qr img{{width:22mm;height:22mm}}
.qr span{{font-size:6pt;font-weight:700;margin-top:1mm}}
'''

def html(body, extra=""):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}{extra}</style></head><body>{body}</body></html>"

def chrome(src, *args):
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", f"--user-data-dir={PERFIL_CHROME}", "--no-first-run", "--hide-scrollbars", *args, src.as_uri()],
                   check=True, capture_output=True, timeout=90)

def pdf(name, content, extra):
    src = OUT / f"_{name}.html"; src.write_text(html(content, extra))
    chrome(src, "--no-pdf-header-footer", f"--print-to-pdf={OUT / (name + '.pdf')}")
    src.unlink()

def png(name, card):
    # 90x50mm a 300 dpi ≈ 1063x591 px; renderiza com zoom
    src = OUT / f"_{name}.html"
    src.write_text(html(card, "body{zoom:3.125}"))  # 3.125 * 3.78px/mm ≈ 11.8 px/mm = 300 dpi
    chrome(src, "--window-size=1063,591", f"--screenshot={OUT / (name + '.png')}")
    src.unlink()

# Folha A4 com 10 cartões (2 x 5), com linhas de corte. Página 1 = frentes, página 2 = versos (espelhados p/ frente e verso).
grade = '@page{size:A4;margin:0}.pg{width:210mm;height:297mm;display:grid;grid-template-columns:90mm 90mm;grid-auto-rows:50mm;justify-content:center;align-content:center;gap:0;page-break-after:always}.pg .c{outline:.1mm dashed #bbb}'
pdf("cartoes-A4-imprimir", f'<div class="pg">{FRENTE * 10}</div><div class="pg">{VERSO * 10}</div>', grade)
png("cartao-frente-grafica", FRENTE)
png("cartao-verso-grafica", VERSO)

# Placa A4 (paisagem) para mostrar no vídeo de verificação / mesa de trabalho
PLACA = f'''<div class="placa">{logo(False, "220mm")}
<div class="pl1">Suporte de TI e Automação para pequenas empresas</div>
<div class="pl2">WhatsApp (79) 99999-9999 · cajubyte.com.br · @seu.instagram</div><div class="barra"></div></div>'''
pdf("placa-A4", PLACA, f'@page{{size:A4 landscape;margin:0}}.placa{{width:297mm;height:210mm;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8mm;position:relative;background:{CREME}}}.placa .barra{{height:8mm}}.pl1{{font-size:22pt;font-weight:700;color:{NAVY}}}.pl2{{font-size:16pt;color:{CASTANHA}}}')
print("ok:", *sorted(p.name for p in OUT.iterdir()))
