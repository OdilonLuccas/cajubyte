#!/usr/bin/env python3
"""Ajusta os robôs gerados pelo kit para a HOMOLOGAÇÃO (senhas de teste, WhatsApp de mentira, GLPI de teste).
Uso (o homolog.sh chama sozinho):  python3 preparar_robos.py <pasta com os .json gerados> <homolog.env>
Os robôs NÃO são alterados no kit: só a cópia que vai para a homologação.
"""
import hashlib, json, sys, uuid
from pathlib import Path

pasta, env = Path(sys.argv[1]), sys.argv[2]
E = dict(l.strip().split("=", 1) for l in open(env) if "=" in l and not l.startswith("#"))
ODILON, EMPRESA = "5579000000001@c.us", "5579000000000"
AGENDA = E.get("AGENDA_CHAVE") or hashlib.sha256((E["SEGREDO_WEBHOOK"] + "-agenda").encode()).hexdigest()[:24]
CRED = {"httpHeaderAuth": {"id": "HomologWahaApi1", "name": "WAHA API"}}

# robôs que rodam na homologação (os que dependem de planilha Google entram desligados)
LIGAR = ["atendente-whatsapp", "fila-atendimento", "glpi-suporte-whatsapp", "glpi-avisos",
         "situacao-clientes", "monitor-pcs", "monitor-pcs-preparar", "lembrete-agenda", "baixa-pagamentos-asaas",
         "carteiro-email", "emails-agenda", "emails-cobranca", "relatorio-mensal-cliente",
         "consulta-whatsapp", "incidentes-monitor"]
DESLIGADOS = ["cobranca-automatica", "chamados-suporte", "mensalidades-cajubyte", "exemplo-robo-cliente"]

EMPRESAS_FILA = ("{ id: 'cafe-exemplo', nome: 'Café Exemplo', chave: 'TROQUE-ESTA-CHAVE' },",
                 f"{{ id: 'empresa-a', nome: 'Cliente Exemplo (teste)', chave: '{E['FILA_CHAVE_A']}' }},\n"
                 f"    {{ id: 'empresa-b', nome: 'Empresa B (teste)', chave: '{E['FILA_CHAVE_B']}' }},")
EMPRESAS_PCS = (EMPRESAS_FILA[0],
                f"{{ id: 'empresa-a', nome: 'Cliente Exemplo (teste)', chave: '{E['PCS_CHAVE_A']}' }},\n"
                f"    {{ id: 'empresa-b', nome: 'Empresa B (teste)', chave: '{E['PCS_CHAVE_B']}' }},")
RODAR = {"lembrete-agenda": "homolog-agenda-rodar", "baixa-pagamentos-asaas": "homolog-asaas-rodar",
         "emails-agenda": "homolog-emails-agenda-rodar", "emails-cobranca": "homolog-emails-cobranca-rodar",
         "relatorio-mensal-cliente": "homolog-relatorio-rodar"}  # relógio -> endereço
TROCAS = {  # robô -> [(texto do kit, texto da homologação, obrigatório?)]
    "*": [("'5579999999999@c.us'", f"'{ODILON}'", False),
          ("situacao_segredo: 'TROQUE-ESTE-SEGREDO'", f"situacao_segredo: '{E['SITUACAO_SEGREDO']}'", False),
          ("segredo_webhook: '',", f"segredo_webhook: '{E['SEGREDO_WEBHOOK']}',", False),
          ("numero_da_empresa: '',", f"numero_da_empresa: '{EMPRESA}',", False)],
    "atendente-whatsapp": [("fila_chave: 'TROQUE-ESTA-CHAVE'", f"fila_chave: '{E['FILA_CHAVE_A']}'", True),
                           ("agenda_url: '',", "agenda_url: 'http://localhost:5678/webhook/cajubyte-agenda-resposta',", True),
                           ("agenda_chave: 'TROQUE-ESTA-CHAVE'", f"agenda_chave: '{AGENDA}'", True)],
    "lembrete-agenda": [("chave: 'TROQUE-ESTA-CHAVE',", f"chave: '{AGENDA}',", True),
                        ("planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA'", "planilha_id: 'planilha-de-mentira'", True)],
    "baixa-pagamentos-asaas": [("asaas_url: 'https://api-sandbox.asaas.com/v3',", "asaas_url: 'http://waha:3000/_asaas/v3',", True),
                               ("asaas_chave: 'COLE_AQUI_A_CHAVE_DO_ASAAS',", "asaas_chave: 'chave-falsa-asaas',", True),
                               ("planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA'", "planilha_id: 'planilha-de-mentira'", True)],
    "glpi-suporte-whatsapp": [("COLE_AQUI_O_APP_TOKEN", E["GLPI_APP_TOKEN"], True), ("COLE_AQUI_O_USER_TOKEN", E["GLPI_USER_TOKEN"], True),
                              ("segredo_glpi: '',", f"segredo_glpi: '{E['GLPI_WEBHOOK_SEGREDO']}',", True),
                              ("'http://127.0.0.1:8090'", "'http://127.0.0.1:8091'", False)],
    "fila-atendimento": [(*EMPRESAS_FILA, True)],
    "situacao-clientes": [("segredo: 'TROQUE-ESTE-SEGREDO'", f"segredo: '{E['SITUACAO_SEGREDO']}'", True)],
    "monitor-pcs": [(*EMPRESAS_PCS, True), ("'TROQUE-ESTA-CHAVE-ADMIN'", f"'{E['PCS_ADMIN']}'", True),
                    ("glpi_url: '',", "glpi_url: 'http://glpi/apirest.php',", True),
                    ("glpi_app_token: '', glpi_user_token: '',", f"glpi_app_token: '{E['GLPI_APP_TOKEN']}', glpi_user_token: '{E['GLPI_USER_TOKEN']}',", True)],
}
CART = E.get("CARTEIRO_CHAVE") or hashlib.sha256((E["SEGREDO_WEBHOOK"] + "-carteiro").encode()).hexdigest()[:24]
INC = hashlib.sha256((E["SEGREDO_WEBHOOK"] + "-incidente").encode()).hexdigest()[:24]
TROCAS["glpi-avisos"] = TROCAS["glpi-suporte-whatsapp"] + [("email_ligado: false,", "email_ligado: true,", True),
    ("carteiro_chave: 'TROQUE-ESTA-CHAVE'", f"carteiro_chave: '{CART}'", True), ("email_odilon: '',", "email_odilon: 'odilon@homolog.teste',", True),
    ("email_responder_para: '',", "email_responder_para: 'suporte@homolog.teste',", True)]
TROCAS["consulta-whatsapp"] = [("COLE_AQUI_O_ID_DO_GRUPO@g.us", "grupo-homolog@g.us", True), ("meu_numero: '',", f"meu_numero: '{EMPRESA}',", True),
    ("glpi_app_token: '', glpi_user_token: '',", f"glpi_app_token: '{E['GLPI_APP_TOKEN']}', glpi_user_token: '{E['GLPI_USER_TOKEN']}',", True)]
TROCAS["incidentes-monitor"] = [("segredo: 'TROQUE-ESTE-SEGREDO'", f"segredo: '{INC}'", True),
    ("COLE_AQUI_O_APP_TOKEN", E["GLPI_APP_TOKEN"], True), ("COLE_AQUI_O_USER_TOKEN", E["GLPI_USER_TOKEN"], True)]
TROCAS["carteiro-email"] = [("id: 'cafe-exemplo', nome: 'Café Exemplo', chave: 'TROQUE-ESTA-CHAVE'", f"id: 'cafe-exemplo', nome: 'Café Exemplo', chave: '{CART}'", True),
                            ("id: 'cajubyte', nome: 'Cajubyte TI & Automação', chave: 'TROQUE-ESTA-CHAVE'", f"id: 'cajubyte', nome: 'Cajubyte TI & Automação', chave: '{CART}'", True),
                            ("senha_formulario: 'TROQUE-ESTA-SENHA'", f"senha_formulario: '{CART}'", True)]
TROCAS["emails-agenda"] = [("chave: 'TROQUE-ESTA-CHAVE',", f"chave: '{CART}',", True), ("planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA'", "planilha_id: 'planilha-de-mentira'", True),
                           ("aba: 'Agenda',", "aba: 'AgendaEmail',", True), ("  carteiro_url:", "  waha_url: 'http://waha:3000',  // (homologação: planilha de mentira)\n  carteiro_url:", True)]
TROCAS["emails-cobranca"] = [("chave: 'TROQUE-ESTA-CHAVE',", f"chave: '{CART}',", True), ("planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA'", "planilha_id: 'planilha-de-mentira'", True),
                             ("aba: 'Cobrancas',", "aba: 'CobrancasEmail',", True), ("  carteiro_url:", "  waha_url: 'http://waha:3000',  // (homologação: planilha de mentira)\n  carteiro_url:", True)]
TROCAS["relatorio-mensal-cliente"] = [("chave: 'TROQUE-ESTA-CHAVE',", f"chave: '{CART}',", True),
                                      ("glpi_app_token: 'COLE_AQUI_O_APP_TOKEN', glpi_user_token: 'COLE_AQUI_O_USER_TOKEN',", f"glpi_app_token: '{E['GLPI_APP_TOKEN']}', glpi_user_token: '{E['GLPI_USER_TOKEN']}',", True)]

publicar = []
for nome in LIGAR + DESLIGADOS:
    arq = pasta / f"{nome}.json"
    if not arq.exists():
        continue
    d = json.load(open(arq))
    for n in d["nodes"]:
        if n["name"] == "⚙️ CONFIG":
            c = n["parameters"]["jsCode"]
            for a, b, obrig in TROCAS["*"] + TROCAS.get(nome, []):
                if obrig and a not in c:
                    sys.exit(f"ERRO: em {nome}, não achei no ⚙️ CONFIG: {a[:60]}  (o molde mudou? ajuste homologacao/preparar_robos.py)")
                c = c.replace(a, b)
            n["parameters"]["jsCode"] = c
        if n["type"] == "n8n-nodes-base.httpRequest" and n["parameters"].get("genericAuthType") == "httpHeaderAuth":
            n["credentials"] = CRED
        if nome in RODAR:  # planilha Google -> planilha de mentira (no WhatsApp de mentira); relógio -> endereço com 'agora'
            cfgx = "$('⚙️ CONFIG').first().json"
            if n["type"] == "n8n-nodes-base.googleSheets":
                gravar = n["parameters"].get("operation") == "update"
                n.update({"type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2, "parameters": {
                    "method": "POST" if gravar else "GET",
                    "url": f"={{{{ {cfgx}.waha_url }}}}/_planilha/{{{{ {cfgx}.aba }}}}" + ("/atualizar" if gravar else ""),
                    **({"sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json) }}"} if gravar else {}),
                    "options": {}}})
            if n["type"] == "n8n-nodes-base.scheduleTrigger":
                n.update({"type": "n8n-nodes-base.webhook", "typeVersion": 2, "webhookId": str(uuid.uuid4()),
                          "parameters": {"httpMethod": "POST", "path": RODAR[nome], "options": {},
                                         **({"responseMode": "responseNode"} if nome == "lembrete-agenda" else {"responseMode": "lastNode"})}})
        if nome == "monitor-pcs-preparar" and n["type"] == "n8n-nodes-base.manualTrigger":  # na homologação, cria as tabelas por um endereço
            n.update({"type": "n8n-nodes-base.webhook", "typeVersion": 2, "webhookId": str(uuid.uuid4()),
                      "parameters": {"httpMethod": "POST", "path": "homolog-preparar-tabelas", "options": {}}})
    d["name"] = "[HOMOLOG] " + d["name"]
    json.dump(d, open(pasta / f"robo-{nome}.json", "w"), ensure_ascii=False)
    if nome in LIGAR:
        publicar.append(d["id"])

json.dump([{"id": "HomologWahaApi1", "name": "WAHA API", "type": "httpHeaderAuth", "data": {"name": "X-Api-Key", "value": "falso"}},
           {"id": "SmtpCajubyte0001", "name": "SMTP Cajubyte", "type": "smtp",   # correio de mentira (Mailpit)
            "data": {"user": "", "password": "", "host": "correio", "port": 1025, "secure": False, "disableStartTls": True}}],
          open(pasta / "credenciais.json", "w"))
(pasta / "publicar.txt").write_text(" ".join(publicar))
print(f"{len(publicar)} robôs ligados, {len(DESLIGADOS)} desligados (dependem de planilha Google)")
