#!/usr/bin/env python3
"""Gera MANUAL-DO-KIT.pdf a partir do MANUAL-DO-KIT.md (usa o conversor do gerar_guia.py + Chrome)."""
import pathlib, subprocess, sys, tempfile
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "10-Gerador-de-Artes"))
from gerar_guia import md2html, CSS

txt = (AQUI / "MANUAL-DO-KIT.md").read_text().replace("\\|", "\x00")  # barra dentro de tabela
corpo = md2html(txt).replace("\x00", "|")
css = CSS + "h1{page-break-before:auto;margin-top:26px}"
capa = ('<div class="capa"><div class="n">caju<span>byte</span></div><h2>Manual do Kit de Automações</h2>'
        '<p>Como instalar, mudar e consertar as automações — sem depender de ninguém</p></div><div style="page-break-after:always"></div>')
with tempfile.TemporaryDirectory() as tmp:
    src = pathlib.Path(tmp) / "manual.html"
    src.write_text(f"<!doctype html><meta charset='utf-8'><style>{css}</style>{capa}{corpo}")
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={tmp}/perfil", f"--print-to-pdf={AQUI / 'MANUAL-DO-KIT.pdf'}", src.as_uri()],
                   check=True, capture_output=True, timeout=120)
print("ok:", AQUI / "MANUAL-DO-KIT.pdf")
