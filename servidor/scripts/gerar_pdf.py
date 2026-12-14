#!/usr/bin/env python3
"""Gera docs/pdf/MANUAL-SERVIDOR-CAJUBYTE.pdf (Acessos + Novo cliente + Guia técnico) com o conversor do kit + Chrome."""
import pathlib, subprocess, sys, tempfile
AQUI = pathlib.Path(__file__).resolve().parent.parent / "docs"
sys.path.insert(0, str(pathlib.Path.home() / "Documentos/Cajubyte/10-Gerador-de-Artes"))
from gerar_guia import md2html, CSS
partes = ["MANUAL-NOVO-CLIENTE.md", "LEIA-ME.md"]
corpo = '<div style="page-break-after:always"></div>'.join(
    md2html((AQUI / p).read_text().replace("\\|", "\x00")).replace("\x00", "|") for p in partes)
capa = ('<div class="capa"><div class="n">caju<span>byte</span></div><h2>Servidor Cajubyte</h2>'
        '<p>Acessos · Como adicionar clientes · Guia técnico — atualizado em 10/12/2026</p></div><div style="page-break-after:always"></div>')
saida = AQUI / "pdf" / "MANUAL-SERVIDOR-CAJUBYTE.pdf"
with tempfile.TemporaryDirectory() as tmp:
    src = pathlib.Path(tmp) / "m.html"
    src.write_text(f"<!doctype html><meta charset='utf-8'><style>{CSS} h1{{margin-top:26px}} pre{{white-space:pre-wrap}}</style>{capa}{corpo}")
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={tmp}/perfil", f"--print-to-pdf={saida}", src.as_uri()],
                   check=True, capture_output=True, timeout=120)
print("ok:", saida)
