#!/usr/bin/env python3
"""Publica/atualiza a documentação na Base de conhecimento do GLPI do servidor (GLPI 12: árvore de artigos).
Uso: python3 scripts/publicar_kb_glpi.py ARQUIVO_COM_CHAVES   (o arquivo tem GLPI_APP_TOKEN= e GLPI_USER_TOKEN=; cópia em /root/.cajubyte-glpi-api e no Bitwarden)
Artigo que já existe (mesmo nome) é atualizado; o PDF só é anexado na criação."""
import json, sys, pathlib, urllib.request, uuid, re
sys.path.insert(0, str(pathlib.Path.home()/"Documentos/Cajubyte/10-Gerador-de-Artes"))
from gerar_guia import md2html
E = dict(l.strip().split("=",1) for l in open(sys.argv[1]) if "=" in l)
API = "https://chamados.cajubyte.com.br/apirest.php"
def req(m, path, body=None, ses=None, raw=None, ctype="application/json"):
    h = {"App-Token": E["GLPI_APP_TOKEN"], "Content-Type": ctype}
    h.update({"Session-Token": ses} if ses else {"Authorization": "user_token " + E["GLPI_USER_TOKEN"]})
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    r = urllib.request.Request(API + path, data, h, method=m)
    with urllib.request.urlopen(r, timeout=60) as x: t = x.read().decode(); return json.loads(t) if t else None
ses = req("GET", "/initSession")["session_token"]
H = pathlib.Path.home(); C = H/"Documentos/Cajubyte"; S = H/"Projetos/cajubyte-servidor/docs"
# artigo "pasta" (o GLPI 12 organiza a base como árvore de artigos, filho de "Home")
todos = req("GET", "/KnowbaseItem?range=0-500", ses=ses) or []
cat = next((k["id"] for k in todos if k["name"] == "Cajubyte - Documentação"), None)
if not cat:
    cat = req("POST", "/KnowbaseItem", {"input": {"name": "Cajubyte - Documentação", "answer": "<p>Documentação da Cajubyte (atualizada em 10/12/2026). Os artigos estão abaixo. Cópias também no servidor (Arquivos → Cajubyte/Documentacao) e no OneDrive (Cajubyte/Documentacao).</p>", "is_faq": 0, "entities_id": 0, "is_recursive": 1}}, ses)["id"]
    req("POST", "/Entity_KnowbaseItem", {"input": {"knowbaseitems_id": cat, "entities_id": 0, "is_recursive": 1}}, ses)
ARTIGOS = [
 ("00 · Documentação geral (índice de tudo)", C/"DOCUMENTACAO-CAJUBYTE.md", C/"DOCUMENTACAO-CAJUBYTE.pdf"),
 ("01 · Acessos do servidor", S/"ACESSOS.md", S/"pdf/MANUAL-SERVIDOR-CAJUBYTE.pdf"),
 ("02 · Servidor: guia técnico", S/"LEIA-ME.md", None),
 ("03 · Como colocar um cliente novo", S/"MANUAL-NOVO-CLIENTE.md", None),
 ("04 · Manual do kit de automações (robôs)", C/"13-Kit-Automacoes/MANUAL-DO-KIT.md", C/"13-Kit-Automacoes/MANUAL-DO-KIT.pdf"),
 ("05 · Manual da Cajubyte (site, e-mail, artes, preços)", C/"MANUAL-CAJUBYTE.md", C/"GUIA-COMPLETO-Campanha.pdf"),
 ("06 · Pacotes e preços", C/"PACOTES-E-PRECOS.md", C/"COMO-A-CAJUBYTE-FUNCIONA.pdf"),
 ("07 · Vendas: propostas e guia de pacotes", C/"14-Propostas/LEIA-ME.md", C/"14-Propostas/Guia-de-Pacotes-Cajubyte.pdf"),
 ("08 · Vendas: mensagens prontas", C/"14-Propostas/MENSAGENS-PRONTAS.md", None),
 ("09 · Vendas: 10 primeiras empresas", C/"14-Propostas/LISTA-10-PRIMEIRAS-EMPRESAS.md", None),
]
existentes = {k["name"]: k["id"] for k in (req("GET", "/KnowbaseItem?range=0-500", ses=ses) or [])}
for nome, md, pdf in ARTIGOS:
    html = md2html(md.read_text().replace("\\|", "\x00")).replace("\x00", "|")
    dados = {"name": nome, "answer": html, "is_faq": 0, "entities_id": 0, "is_recursive": 1}
    if nome in existentes:
        kid = existentes[nome]; req("PUT", f"/KnowbaseItem/{kid}", {"input": {"id": kid, **dados}}, ses); acao = "atualizado"
    else:
        kid = req("POST", "/KnowbaseItem", {"input": dados}, ses)["id"]; acao = "criado"
        req("POST", "/Entity_KnowbaseItem", {"input": {"knowbaseitems_id": kid, "entities_id": 0, "is_recursive": 1}}, ses)
        rel = [r for r in (req("GET", "/KnowbaseItem_KnowbaseItem?range=0-2000", ses=ses) or []) if r["knowbaseitems_id"] == kid]
        if rel: req("PUT", f"/KnowbaseItem_KnowbaseItem/{rel[0]['id']}", {"input": {"id": rel[0]["id"], "knowbaseitems_id_parent": cat}}, ses)
        else: req("POST", "/KnowbaseItem_KnowbaseItem", {"input": {"knowbaseitems_id": kid, "knowbaseitems_id_parent": cat}}, ses)
    if pdf and acao == "criado":
        b = "----cjb" + uuid.uuid4().hex
        man = json.dumps({"input": {"name": pdf.name, "_filename": [pdf.name], "itemtype": "KnowbaseItem", "items_id": kid}})
        corpo = (f"--{b}\r\nContent-Disposition: form-data; name=\"uploadManifest\"\r\nContent-Type: application/json\r\n\r\n{man}\r\n"
                 f"--{b}\r\nContent-Disposition: form-data; name=\"filename[0]\"; filename=\"{pdf.name}\"\r\nContent-Type: application/pdf\r\n\r\n").encode() + pdf.read_bytes() + f"\r\n--{b}--\r\n".encode()
        d = req("POST", "/Document", ses=ses, raw=corpo, ctype=f"multipart/form-data; boundary={b}")
        acao += f" + PDF (doc {d.get('id')})"
    print(f"{nome}: {acao}")
req("GET", "/killSession", ses=ses)
