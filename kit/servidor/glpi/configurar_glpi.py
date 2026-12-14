#!/usr/bin/env python3
"""Configura o GLPI da Cajubyte pela API (pode rodar de novo sem duplicar).

Uso:  python3 configurar_glpi.py [arquivo .env com GLPI_URL, GLPI_APP_TOKEN, GLPI_USER_TOKEN]
Padrão: ~/.local/share/cajubyte-segredos/glpi-local-api.env, com GLPI_URL trocado para o endereço local.
"""
import json, os, sys, urllib.request, urllib.error

ENV = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.local/share/cajubyte-segredos/glpi-local-api.env")
cfg = dict(l.strip().split("=", 1) for l in open(ENV) if "=" in l)
URL = os.environ.get("GLPI_URL_EXTERNA", "http://127.0.0.1:8090/apirest.php")

# ====== O QUE SERÁ CONFIGURADO ======
EMPRESA = "Cajubyte"
# cliente → plano (o plano define os prazos que cada chamado recebe automaticamente)
CLIENTES = {"Cliente Exemplo (teste)": "Suporte Essencial"}
# no .env, GLPI_CLIENTES={"Empresa X": "Plantão 24h"} troca a lista acima ({} = nenhum cliente ainda)
if cfg.get("GLPI_CLIENTES", "").strip(): CLIENTES = json.loads(cfg["GLPI_CLIENTES"])
CATEGORIAS = [
    "Computador lento ou travando", "Computador não liga", "Impressora", "Internet e rede (Wi-Fi)",
    "E-mail", "Senha e acesso", "Programas e sistemas", "Vírus e segurança", "Backup",
    "WhatsApp e robôs (automação)", "Site e redes sociais", "Instalação de equipamento", "Outros",
]
# dia: 0=domingo ... 6=sábado (igual ao contrato: seg–sex 18h–21h e sáb 8h–12h)
CALENDARIOS = {
    "Cajubyte – Atendimento (contrato)": [(d, "18:00:00", "21:00:00") for d in range(1, 6)] + [(6, "08:00:00", "12:00:00")],
    "Cajubyte – 24 horas (Plantão)": [(d, "00:00:00", "24:00:00") for d in range(0, 7)],
}
# (nome do plano, calendário, 1ª resposta em h, solução em h)
PLANOS_SLA = [
    ("Suporte Essencial", "Cajubyte – Atendimento (contrato)", 4, 9),
    ("Plantão 24h", "Cajubyte – 24 horas (Plantão)", 2, 8),
]
WEBHOOK_N8N = "http://n8n:5678/webhook/glpi-evento"
WEBHOOKS = [("Chamado alterado → n8n", "Ticket", "update"),
            ("Chamado novo → n8n", "Ticket", "new"),
            ("Resposta do técnico → n8n", "ITILFollowup", "new"),
            ("Solução do chamado → n8n", "ITILSolution", "new")]
# =====================================

H = {"App-Token": cfg["GLPI_APP_TOKEN"], "Content-Type": "application/json"}


def api(method, path, body=None):
    req = urllib.request.Request(URL + path, method=method, headers=H,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req) as r:
            t = r.read().decode()
            return json.loads(t) if t else None
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ERRO {method} {path}: {e.code} {e.read().decode()[:300]}")


def todos(itemtype, **filtro):
    itens = api("GET", f"/{itemtype}?range=0-999&expand_dropdowns=false") or []
    return [i for i in itens if all(i.get(k) == v for k, v in filtro.items())]


def garantir(itemtype, chave, dados):
    """Cria se não existir (procura pelos campos de `chave`); devolve o id."""
    achados = todos(itemtype, **chave)
    if achados:
        api("PUT", f"/{itemtype}/{achados[0]['id']}", {"input": dados})
        return achados[0]["id"]
    r = api("POST", f"/{itemtype}", {"input": {**chave, **dados}})
    print(f"  + {itemtype}: {chave}")
    return r["id"]


H["Authorization"] = "user_token " + cfg["GLPI_USER_TOKEN"]
H["Session-Token"] = api("GET", "/initSession")["session_token"]
del H["Authorization"]
api("POST", "/changeActiveEntities", {"entities_id": 0, "is_recursive": True})

print("Empresa e clientes")
api("PUT", "/Entity/0", {"input": {"name": EMPRESA,
    # pesquisa de satisfação interna, enviada logo que o chamado fecha
    "inquest_config": 1, "inquest_rate": 100, "inquest_delay": 0,
    "inquest_duration": 7}})
ent_ids = {c: garantir("Entity", {"name": c, "entities_id": 0}, {"comment": f"Plano: {p}"})
           for c, p in CLIENTES.items()}

print("Tipos de problema")
for c in CATEGORIAS:
    garantir("ITILCategory", {"name": c}, {"entities_id": 0, "is_recursive": 1,
                                           "is_incident": 1, "is_request": 1, "is_helpdeskvisible": 1})

print("Origens do chamado")
for o in ("WhatsApp", "Formulário", "E-mail", "Monitor (automático)"):
    garantir("RequestType", {"name": o}, {"is_active": 1, "is_ticketheader": 1, "is_itilfollowup": 1})

print("Calendários")
cal_ids = {}
for nome, faixas in CALENDARIOS.items():
    cid = garantir("Calendar", {"name": nome}, {"entities_id": 0, "is_recursive": 1})
    cal_ids[nome] = cid
    existentes = {(s["day"], s["begin"], s["end"]) for s in todos("CalendarSegment", calendars_id=cid)}
    for d, b, e in faixas:
        if (d, b, e) not in existentes:
            api("POST", "/CalendarSegment", {"input": {"calendars_id": cid, "entities_id": 0,
                                                     "is_recursive": 1, "day": d, "begin": b, "end": e}})

print("Prazos (SLA)")
for plano, cal, h_resp, h_sol in PLANOS_SLA:
    slm = garantir("SLM", {"name": plano}, {"entities_id": 0, "is_recursive": 1,
                                           "calendars_id": cal_ids[cal], "use_ticket_calendar": 0})
    # type 1 = tempo para 1ª resposta (TTO); type 0 = tempo para solução (TTR)
    for tipo, horas, rot in ((1, h_resp, "1ª resposta"), (0, h_sol, "solução")):
        garantir("SLA", {"name": f"{plano} – {rot} em até {horas} h", "slms_id": slm},
                 {"type": tipo, "number_time": horas, "definition_time": "hour",
                  "entities_id": 0, "is_recursive": 1, "calendars_id": cal_ids[cal],
                  "use_ticket_calendar": 0, "end_of_working_day": 0})

print("Regras: prazo do plano de cada cliente")
slas = {s["name"]: s["id"] for s in todos("SLA")}
for cliente, plano in CLIENTES.items():
    nome = f"Prazos – {cliente}"
    regra = todos("RuleTicket", name=nome)
    if regra:
        continue
    rid = api("POST", "/RuleTicket", {"input": {"name": nome, "sub_type": "RuleTicket", "entities_id": 0,
              "is_recursive": 1, "is_active": 1, "match": "AND", "condition": 1,  # 1 = ao abrir o chamado
              "description": f"Plano {plano}"}})["id"]
    api("POST", "/RuleCriteria", {"input": {"rules_id": rid, "criteria": "entities_id",
                                            "condition": 0, "pattern": str(ent_ids[cliente])}})
    for campo, rot in (("slas_id_tto", "1ª resposta"), ("slas_id_ttr", "solução")):
        sla = next(i for n, i in slas.items() if n.startswith(f"{plano} – {rot}"))
        api("POST", "/RuleAction", {"input": {"rules_id": rid, "action_type": "assign",
                                              "field": campo, "value": str(sla)}})
    print(f"  + regra: {cliente} → {plano}")

print("Avisos para o n8n (webhooks)")
# senha que o robô "Avisos do GLPI" confere (segredo_glpi no ⚙️ CONFIG). Coloque GLPI_WEBHOOK_SEGREDO no arquivo .env
SEGREDO = cfg.get("GLPI_WEBHOOK_SEGREDO", "").strip()
if not SEGREDO: print("  ⚠️  sem GLPI_WEBHOOK_SEGREDO no .env: os avisos vão SEM senha (só para teste)")
for nome, tipo, evento in WEBHOOKS:
    garantir("Webhook", {"name": nome}, {"entities_id": 0, "is_recursive": 1, "itemtype": tipo,
             "event": evento, "url": f"{WEBHOOK_N8N}?tipo={tipo}" + (f"&segredo={SEGREDO}" if SEGREDO else ""), "http_method": "post", "is_active": 1,
             "use_default_payload": 1, "sent_try": 3,
             "custom_headers": {"Content-Type": "application/json"}, "expiration": 0, "log_in_item_history": 0})

api("GET", "/killSession")
print("Pronto.")
