#!/usr/bin/env python3
"""Atualiza no n8n do SERVIDOR os robôs da Cajubyte a partir do kit, SEM perder o que já foi preenchido lá.

- Gera os robôs com os geradores do kit (13-Kit-Automacoes/n8n-fluxos).
- Para cada robô da lista ROBOS: baixa a versão do servidor, mantém o ⚙️ CONFIG de lá (e acrescenta os campos novos
  que o kit ganhou), mantém credenciais e endereços (webhookId), e liga/desliga conforme a lista.
- As senhas são lidas no servidor (/root/.cajubyte-*) e nunca são mostradas.

Uso:  python3 scripts/atualizar_robos.py            (todos da lista)
      python3 scripts/atualizar_robos.py glpi-avisos (só um)
Rode a homologação (homolog.sh testar) ANTES.
"""
import json, re, subprocess, sys, tempfile, pathlib

KIT = pathlib.Path.home() / "Documentos/Cajubyte/13-Kit-Automacoes/n8n-fluxos"
GRUPO = "COLE_AQUI_O_ID_DO_GRUPO@g.us"
WAHA_CRED = {"httpHeaderAuth": {"id": "WahaServidor0001", "name": "WAHA API"}}


def ssh(cmd, entrada=None):
    return subprocess.run(["ssh", "cajubyte", cmd], input=entrada, capture_output=True, text=True, check=True).stdout


def segredos():
    t = ssh("sudo sh -c 'cat /root/.cajubyte-glpi-api /root/.cajubyte-carteiro; printf \"GLPI_WEBHOOK_SEGREDO=%s\\n\" \"$(cat /root/.cajubyte-glpi-webhook)\"; "
            "test -s /root/.cajubyte-incidente || (umask 077; openssl rand -hex 16 > /root/.cajubyte-incidente); printf \"INCIDENTE=%s\\n\" \"$(cat /root/.cajubyte-incidente)\"'")
    return dict(l.split("=", 1) for l in t.splitlines() if "=" in l)


S = segredos()
# campo do ⚙️ CONFIG -> valor no servidor (só usados quando o campo ainda está com o valor de exemplo do kit)
PREENCHER = {
    "glpi-avisos": [("COLE_AQUI_O_APP_TOKEN", S["GLPI_APP_TOKEN"]), ("COLE_AQUI_O_USER_TOKEN", S["GLPI_USER_TOKEN"]),
                    ("segredo_glpi: '',", f"segredo_glpi: '{S['GLPI_WEBHOOK_SEGREDO']}',"),
                    ("glpi_link: 'http://127.0.0.1:8090',", "glpi_link: 'https://chamados.cajubyte.com.br',"),
                    ("whatsapp_odilon: '5579999999999@c.us',", f"whatsapp_odilon: '{GRUPO}',   // grupo Cajubyte · Servidor"),
                    ("email_ligado: false,", "email_ligado: true,"),
                    ("carteiro_chave: 'TROQUE-ESTA-CHAVE'", f"carteiro_chave: '{S['CARTEIRO_CHAVE']}'"),
                    ("email_odilon: '',", "email_odilon: 'seu@email.com',"),
                    ("email_responder_para: '',", "email_responder_para: 'suporte@cajubyte.com.br',")],
    "incidentes-monitor": [("segredo: 'TROQUE-ESTE-SEGREDO'", f"segredo: '{S['INCIDENTE']}'"),
                           ("COLE_AQUI_O_APP_TOKEN", S["GLPI_APP_TOKEN"]), ("COLE_AQUI_O_USER_TOKEN", S["GLPI_USER_TOKEN"])],
    "consulta-whatsapp": [("glpi_app_token: '', glpi_user_token: '',", f"glpi_app_token: '{S['GLPI_APP_TOKEN']}', glpi_user_token: '{S['GLPI_USER_TOKEN']}',")],
}
# robô -> (id no n8n, ligado?)
ROBOS = {"carteiro-email": ("CjbCarteiroEmail1", True), "consulta-whatsapp": ("CjbConsultaWpp001", True),
         "glpi-avisos": ("CjbGlpiAvisos01", True), "incidentes-monitor": ("CjbIncidentesMon1", True)}


def campos_novos(cfg_srv, cfg_kit):
    """Acrescenta no CONFIG do servidor as linhas 'campo: ...' do kit que ainda não existem lá, e os modelos de e-mail novos."""
    tem = set(re.findall(r"^\s*(\w+):", cfg_srv, re.M))
    for linha in cfg_kit.splitlines():
        m = re.match(r"^  (\w+):", linha)
        if m and m.group(1) not in tem and m.group(1) != "entrada":
            ancora = re.search(r"^  entrada:", cfg_srv, re.M) or re.search(r"^  // palavra-chave", cfg_srv, re.M)
            i = ancora.start() if ancora else cfg_srv.rindex("}}];")
            cfg_srv = cfg_srv[:i] + linha + "\n" + cfg_srv[i:]; tem.add(m.group(1))
    nomes_kit = re.findall(r"^    (\w+): \{ assunto", cfg_kit, re.M)
    for i, nome in enumerate(nomes_kit):
        if f"    {nome}: {{" in cfg_srv or "    livre:" not in cfg_srv: continue
        ini = cfg_kit.index(f"    {nome}: {{")
        fim = cfg_kit.index(f"    {nomes_kit[i + 1]}: {{") if i + 1 < len(nomes_kit) else cfg_kit.index("\n  },", ini) + 1
        cfg_srv = cfg_srv.replace("    livre:", cfg_kit[ini:fim] + "    livre:", 1)
    return cfg_srv


def main(so=None):
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        for g in ("_gerar_fluxos.py", "_gerar_novos.py"):
            subprocess.run([sys.executable, str(KIT / g), tmp], check=True, capture_output=True)
        saida = []
        for nome, (wid, ligado) in ROBOS.items():
            if so and nome != so: continue
            kit = json.load(open(t / f"{nome}.json"))
            atual = ssh(f"docker exec cajubyte-n8n-1 sh -c 'n8n export:workflow --id={wid} --output=/tmp/x.json >/dev/null 2>&1 && cat /tmp/x.json; rm -f /tmp/x.json'")
            srv = (json.loads(atual) if atual.strip() else None)
            srv = srv[0] if isinstance(srv, list) else srv
            velhos = {n["name"]: n for n in (srv or {}).get("nodes", [])}
            for n in kit["nodes"]:
                o = velhos.get(n["name"])
                if n["name"] == "⚙️ CONFIG":
                    c = n["parameters"]["jsCode"]
                    if o and "COLE_AQUI" not in o["parameters"]["jsCode"] and "TROQUE-ESTA-CHAVE'" not in o["parameters"]["jsCode"].split("empresas")[0]:
                        c = campos_novos(o["parameters"]["jsCode"], c)   # já configurado no servidor: mantém
                    for a, b in PREENCHER.get(nome, []):
                        c = c.replace(a, b)
                    n["parameters"]["jsCode"] = c
                if o and o.get("webhookId"): n["webhookId"] = o["webhookId"]
                if o and o.get("credentials"): n["credentials"] = o["credentials"]
                elif n["type"] == "n8n-nodes-base.httpRequest" and n["parameters"].get("genericAuthType") == "httpHeaderAuth":
                    n["credentials"] = WAHA_CRED
            if srv: kit["name"] = srv["name"].replace(" (MODELO)", "")
            kit["name"] = kit["name"].replace(" (MODELO)", "")
            kit["active"] = ligado
            if any("COLE_AQUI" in n["parameters"].get("jsCode", "") for n in kit["nodes"] if n["name"] == "⚙️ CONFIG"):
                sys.exit(f"ERRO: {nome} ainda tem COLE_AQUI no CONFIG")
            (t / f"up-{nome}.json").write_text(json.dumps(kit, ensure_ascii=False))
            if ENSAIO:
                c = next(n for n in kit["nodes"] if n["name"] == "⚙️ CONFIG")["parameters"]["jsCode"]
                c = re.sub(r"'[0-9a-f]{24,}'", "'***'", c)
                print(f"=== {nome} ({'liga' if ligado else 'desligado'}) — campos:", ", ".join(re.findall(r"^  (\w+):", c, re.M)))
                print("    modelos:", ", ".join(re.findall(r"^    (\w+): \{ assunto", c, re.M)) or "-")
                print("    TROQUE restantes:", c.count("TROQUE"), "| whatsapp_odilon:", (re.findall(r"whatsapp_odilon: '([^']*)'", c) or ["-"])[0])
            saida.append((nome, wid, ligado))
        if ENSAIO: return
        subprocess.run(["scp", "-q"] + [str(t / f"up-{n}.json") for n, _, _ in saida] + ["cajubyte:/tmp/"], check=True)
        cmds = " ; ".join(f"chmod a+r /tmp/up-{n}.json; docker cp /tmp/up-{n}.json cajubyte-n8n-1:/tmp/up.json; rm /tmp/up-{n}.json; "
                          f"docker exec cajubyte-n8n-1 n8n import:workflow --input=/tmp/up.json 2>&1 | tail -1; "
                          + (f"docker exec cajubyte-n8n-1 n8n publish:workflow --id={w} >/dev/null 2>&1; " if lig else "")
                          + "docker exec -u 0 cajubyte-n8n-1 rm -f /tmp/up.json" for n, w, lig in saida)
        print(ssh(cmds + " ; cd /srv/cajubyte && docker compose restart n8n >/dev/null 2>&1; sleep 20; docker exec cajubyte-n8n-1 n8n list:workflow --active=true 2>/dev/null"))


ENSAIO = "--ensaio" in sys.argv
if __name__ == "__main__":
    sys.argv = [a for a in sys.argv if a != "--ensaio"]
    main(sys.argv[1] if len(sys.argv) > 1 else None)
