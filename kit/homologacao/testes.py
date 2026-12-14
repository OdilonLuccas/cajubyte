#!/usr/bin/env python3
"""Bateria de testes da HOMOLOGAÇÃO (rode com ./homolog.sh testar). Leva ~3 min.
Cada teste usa números/PCs próprios; nada sai para o WhatsApp de verdade.
Para incluir o teste lento do aviso do GLPI (~2 min a mais):  ./homolog.sh testar --completo
"""
import json, sys, threading, time, uuid, urllib.request, urllib.error, concurrent.futures as cf

E = dict(l.strip().split("=", 1) for l in open(sys.argv[1]) if "=" in l and not l.startswith("#"))
COMPLETO = "--completo" in sys.argv
N8N, WAHA = "http://127.0.0.1:5690/webhook", "http://127.0.0.1:3010"
ODILON, EMPRESA = "5579000000001@c.us", "5579000000000"
RUN = str(int(time.time()))[-5:]          # deixa os números de cada rodada diferentes
res = []


def http(metodo, url, corpo=None, cab=None):
    req = urllib.request.Request(url, json.dumps(corpo).encode() if corpo is not None else None,
                                 {"Content-Type": "application/json", **(cab or {})}, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            t = r.read().decode(); return r.status, (json.loads(t) if t[:1] and t[:1] in "[{" else t)
    except urllib.error.HTTPError as e:
        t = e.read().decode(); return e.code, (json.loads(t) if t[:1] and t[:1] in "[{" else t)


def fone(n): return f"55799{RUN}{n:03d}"[:13]
def simular(robo, f, texto, equipe=False): return http("POST", f"{WAHA}/api/_simular", {"robo": robo, "fone": f, "nome": "Teste Auto", "texto": texto, "equipe": equipe})[1]
def msgs(): return http("GET", f"{WAHA}/api/_mensagens")[1]
def ultimo_n(): m = msgs(); return m[-1]["n"] if m else 0
def robo_para(chat, desde): return [m for m in msgs() if m["n"] > desde and m["tipo"] == "robo" and m["para"] == chat]


def espera(fn, seg=20):
    fim = time.time() + seg
    while time.time() < fim:
        v = fn()
        if v: return v
        time.sleep(1)
    return fn()


def teste(nome):
    def dec(f):
        t0 = time.time()
        try:
            ok, det = f()
        except Exception as e:  # noqa: BLE001
            ok, det = False, f"erro: {e}"
        res.append((ok, nome)); print(f"{'✅' if ok else '❌'} {nome}  ({time.time()-t0:.0f}s){'' if ok else '  → ' + str(det)}", flush=True)
        return f
    return dec


def waha_bruto(path, f, texto, segredo=True, me=EMPRESA):
    corpo = {"event": "message.any", "session": "default", "me": {"id": f"{me}@c.us"},
             "payload": {"id": f"false_{f}@c.us_{uuid.uuid4().hex[:12]}", "from": f"{f}@c.us", "fromMe": False, "body": texto, "hasMedia": False, "_data": {"notifyName": "X"}}}
    return http("POST", f"{N8N}/{path}" + (f"?segredo={E['SEGREDO_WEBHOOK']}" if segredo else ""), corpo)


print("🧪 Testes da homologação\n")

# ---------------- ATENDENTE
@teste("Atendente responde 'oi' com o menu")
def _():
    f, n0 = fone(1), ultimo_n(); simular("atendente", f, "oi")
    r = espera(lambda: robo_para(f + "@c.us", n0)); return bool(r) and "1" in r[0]["texto"], r[:1]

@teste("Segurança: mensagem SEM a senha do endereço é ignorada")
def _():
    f, n0 = fone(2), ultimo_n(); waha_bruto("cajubyte-atendente", f, "oi", segredo=False); time.sleep(6)
    return not robo_para(f + "@c.us", n0), "o robô respondeu sem senha"

@teste("Segurança: mensagem vinda do número de OUTRA empresa é ignorada")
def _():
    f, n0 = fone(3), ultimo_n(); waha_bruto("cajubyte-atendente", f, "oi", me="5579111112222"); time.sleep(6)
    return not robo_para(f + "@c.us", n0), "o robô respondeu pelo número errado"

# ---------------- FILA
def fila(chave): return http("GET", f"{N8N}/fila-atendimento?acao=dados&chave={chave}")[1].get("fila", [])
def fila_acao(d): return http("POST", f"{N8N}/fila-atendimento-acao", d)[1]

@teste("Fila: 'Falar com uma pessoa' entra na fila com posição; empresa B não vê")
def _():
    f, n0 = fone(4), ultimo_n(); simular("atendente", f, "oi"); espera(lambda: robo_para(f + "@c.us", n0)); n1 = ultimo_n()
    simular("atendente", f, "4"); r = espera(lambda: robo_para(f + "@c.us", n1))
    naA = any(p.get("chat") == f + "@c.us" or p.get("fone") == f for p in fila(E["FILA_CHAVE_A"]))
    naB = any(p.get("fone") == f for p in fila(E["FILA_CHAVE_B"]))
    return bool(r) and "fila" in " ".join(m["texto"] for m in r).lower() and naA and not naB, (r[:1], naA, naB)

@teste("Fila: equipe respondeu pelo celular → pessoa sai da fila")
def _():
    f = fone(4); simular("atendente", f, "Oi, já vou te atender", equipe=True)
    return espera(lambda: not any(p.get("fone") == f for p in fila(E["FILA_CHAVE_A"])), 15), "continuou na fila"

@teste("Fila: 'Atendido' sem querer → Desfazer volta no mesmo lugar")
def _():
    ch = E["FILA_CHAVE_A"]; c = f"desf{RUN}@c.us"
    fila_acao({"chave": ch, "acao": "entrar", "chat": c, "nome": f"Desfazer {RUN}", "fone": fone(99)})  # número novo a cada rodada
    # a memória do robô é gravada logo DEPOIS da resposta: espera aparecer em vez de ler na mesma hora
    achou = espera(lambda: [p["id"] for p in fila(ch) if p.get("nome") == f"Desfazer {RUN}"], 8)
    if not achou: return False, "não entrou na fila"
    pid = achou[0]
    fila_acao({"chave": ch, "acao": "atendido", "id": pid}); saiu = espera(lambda: all(p["id"] != pid for p in fila(ch)), 5)
    fila_acao({"chave": ch, "acao": "desfazer", "id": pid}); voltou = espera(lambda: any(p["id"] == pid for p in fila(ch)), 5)
    fila_acao({"chave": ch, "acao": "remover", "id": pid})
    return saiu and voltou, (saiu, voltou)

@teste("Segurança: chaves erradas seguidas de fora → bloqueio; uso interno continua")
def _():
    # o contador pode perder algumas tentativas quando chegam muito rápido; o importante é bloquear logo
    ip = f"203.0.113.{int(RUN) % 250}"; cs = []
    for i in range(40):
        cs.append(http("GET", f"{N8N}/fila-atendimento?acao=dados&chave=x{i}", cab={"X-Forwarded-For": ip})[0])
        if cs[-1] == 429: break
    interno = http("GET", f"{N8N}/fila-atendimento?acao=dados&chave={E['FILA_CHAVE_A']}")[0]
    return cs[-1] == 429 and interno == 200, (f"bloqueou na tentativa {len(cs)}" if cs[-1] == 429 else "não bloqueou", interno)

@teste("Fila: painel consultando sem parar enquanto 15 pessoas entram → ninguém se perde")
def _():
    ch = E["FILA_CHAVE_A"]; para = threading.Event()
    def painel():
        while not para.is_set(): http("GET", f"{N8N}/fila-atendimento?acao=dados&chave={ch}")
    ths = [threading.Thread(target=painel) for _ in range(3)]; [t.start() for t in ths]
    nomes = [f"Corrida {RUN} {i}" for i in range(15)]
    for i, nm in enumerate(nomes):
        fila_acao({"chave": ch, "acao": "entrar", "chat": f"corr{RUN}{i}@c.us", "nome": nm, "fone": fone(200 + i)}); time.sleep(0.3)
    para.set(); [t.join() for t in ths]; time.sleep(2)
    dentro = [p for p in fila(ch) if p.get("nome") in nomes]
    for p in dentro: fila_acao({"chave": ch, "acao": "remover", "id": p["id"]})
    return len(dentro) == 15, f"{len(dentro)} de 15 continuaram na fila"

# ---------------- SUPORTE (GLPI)
@teste("Suporte: mensagem abre chamado no GLPI e avisa o Odilon")
def _():
    f, n0 = fone(5), ultimo_n(); simular("suporte", f, "o computador está muito lento")
    r = espera(lambda: robo_para(f + "@c.us", n0), 30); o = robo_para(ODILON, n0)
    return bool(r) and "Chamado" in r[0]["texto"] and bool(o), (r[:1], len(o))

@teste("Suporte: 2ª mensagem vai para o MESMO chamado")
def _():
    f, n0 = fone(5), ultimo_n(); simular("suporte", f, "esqueci de dizer: é o PC da recepção")
    r = espera(lambda: robo_para(f + "@c.us", n0), 30); return bool(r) and "#" in r[0]["texto"], r[:1]

@teste("Suporte: contato NOVO manda 2 mensagens coladas → nenhuma se perde")
def _():
    f, n0 = fone(8), ultimo_n()
    with cf.ThreadPoolExecutor(2) as ex:
        list(ex.map(lambda t: simular("suporte", f, t), ["oi, a impressora parou", "e o wifi também"]))
    r = espera(lambda: len(robo_para(f + "@c.us", n0)) >= 2 or None, 30)
    rs = robo_para(f + "@c.us", n0)
    return len(rs) >= 2 and all("#" in m["texto"] for m in rs), [m["texto"][:80] for m in rs]

@teste("Segurança: aviso FALSO do GLPI (sem senha) é ignorado")
def _():
    n0 = ultimo_n()
    http("POST", f"{N8N}/glpi-evento?tipo=Ticket", {"event": "new", "item": {"id": 1, "name": "GOLPE pague o Pix", "status": {"id": 1}}})
    time.sleep(6); return not [m for m in msgs() if m["n"] > n0 and "GOLPE" in m["texto"]], "mensagem falsa saiu"

@teste("Segurança: formulário não manda WhatsApp para número digitado; 4º pedido bloqueado")
def _():
    f, n0 = fone(6), ultimo_n()
    rs = [http("POST", f"{N8N}/cajubyte-abrir-chamado", {"nome": "X", "telefone": f[2:], "empresa": "Empresa B (teste)", "problema": f"teste {i}"}, cab={"X-Forwarded-For": f"198.51.100.{int(RUN) % 250}"})[1] for i in range(4)]
    time.sleep(4); zap = robo_para(f + "@c.us", n0)
    return not zap and rs[3].get("ok") is False and rs[0].get("ok") is True, ([r.get("ok") for r in rs], len(zap))

# ---------------- MONITORAMENTO DOS PCs
def pcs(chave): return http("GET", f"{N8N}/cajubyte-pcs-painel?acao=dados&chave={chave}")[1]
def relatorio(chave, pid, nome, itens=None, eventos=None, progs=None):
    return http("POST", f"{N8N}/cajubyte-pcs", {"chave": chave, "pc_id": pid, "pc": nome, "usuario": "EMP\\ana",
        "itens": itens or [{"area": "Disco", "item": "Unidade C:", "valor": "50%", "status": "ok"}], "eventos": eventos or [], "programas": progs or ["Chrome"]})

@teste("Monitoramento: 6 PCs mandando ao mesmo tempo → todos guardados")
def _():
    with cf.ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda i: relatorio(E["PCS_CHAVE_A"] if i < 4 else E["PCS_CHAVE_B"], f"t{RUN}-{i}", f"PC-{RUN}-{i}"), range(6)))
    time.sleep(3); nomes = {p["pc"] for p in pcs(E["PCS_ADMIN"])["pcs"]}
    faltam = [i for i in range(6) if f"PC-{RUN}-{i}" not in nomes]; return not faltam, f"faltaram {faltam}"

@teste("Monitoramento: empresa B só vê os PCs dela")
def _():
    d = pcs(E["PCS_CHAVE_B"]); return {p["empresa"] for p in d["pcs"]} <= {"Empresa B (teste)"} and len(d["pcs"]) >= 2, {p["empresa"] for p in d["pcs"]}

@teste("Monitoramento: alguém virou administrador → aviso na hora, com quem fez")
def _():
    n0 = ultimo_n()
    relatorio(E["PCS_CHAVE_A"], f"t{RUN}-0", f"PC-{RUN}-0", eventos=[{"tipo": "grupo", "texto": "'EMP\\estagiario' entrou no grupo 'Administradores'", "quem": "ana", "quando": "2026-12-09T10:00:00-03:00", "grave": True}])
    o = espera(lambda: [m for m in robo_para(ODILON, n0) if "Administradores" in m["texto"]], 15)
    return bool(o) and "ana" in o[0]["texto"], o[:1]

def glpi(path):
    base, cab = "http://127.0.0.1:8091/apirest.php", {"App-Token": E["GLPI_APP_TOKEN"]}
    tok = http("GET", base + "/initSession", cab={**cab, "Authorization": "user_token " + E["GLPI_USER_TOKEN"]})[1]["session_token"]
    cab["Session-Token"] = tok; http("POST", base + "/changeActiveEntities", {"entities_id": 0, "is_recursive": True}, cab)
    r = http("GET", base + path, cab=cab)[1]; http("GET", base + "/killSession", cab=cab); return r

@teste("GLPI: PC monitorado entra sozinho em Computadores, na empresa certa, com o Windows")
def _():
    serie = f"HML{RUN}X"; hw = {"fabricante": "Dell Inc.", "modelo": "OptiPlex 3080", "serie": serie, "so": "Microsoft Windows 11 Pro",
        "so_versao": "10.0.22631", "cpu": "Intel Core i5", "ram_gb": 8, "ip": "192.168.0.50"}
    http("POST", f"{N8N}/cajubyte-pcs", {"chave": E["PCS_CHAVE_A"], "pc_id": f"g{RUN}", "pc": f"PC-GLPI-{RUN}", "usuario": "EMP\\ana",
        "itens": [], "eventos": [], "programas": [], "hw": hw})
    pc = espera(lambda: [c for c in glpi(f"/Computer?range=0-200&searchText[serial]={serie}&expand_dropdowns=true") if isinstance(c, dict) and c.get("serial") == serie], 20)
    if not pc: return False, "não apareceu no GLPI"
    so = glpi(f"/Computer/{pc[0]['id']}/Item_OperatingSystem?expand_dropdowns=true")
    ok = "Cliente Exemplo" in str(pc[0]["entities_id"]) and "Dell" in str(pc[0]["manufacturers_id"]) and "Windows 11" in str(so)
    # empresa B mandando o MESMO número de série não mexe no PC da empresa A
    http("POST", f"{N8N}/cajubyte-pcs", {"chave": E["PCS_CHAVE_B"], "pc_id": f"g{RUN}", "pc": "INVASOR", "usuario": "x", "itens": [], "eventos": [], "programas": [], "hw": hw})
    time.sleep(4); depois = glpi(f"/Computer/{pc[0]['id']}")
    return ok and depois.get("name") == f"PC-GLPI-{RUN}", (pc[0]["entities_id"], pc[0]["manufacturers_id"], str(so)[:80], depois.get("name"))

# ---------------- AGENDA (confirmação em 2 etapas + lembrete) — planilha de mentira no WhatsApp de mentira
import hashlib, datetime as _dt
from zoneinfo import ZoneInfo
AGENDA = E.get("AGENDA_CHAVE") or hashlib.sha256((E["SEGREDO_WEBHOOK"] + "-agenda").encode()).hexdigest()[:24]
_hoje = _dt.datetime.now(ZoneInfo("America/Sao_Paulo")).date()
_amanha, _depois = (_hoje + _dt.timedelta(days=d) for d in (1, 2))
def _br(d): return d.strftime("%d/%m/%Y")
def rodar_agenda(hora, esquecer=False): return http("POST", f"{N8N}/homolog-agenda-rodar", {"agora": f"{_hoje.isoformat()}T{hora}:00-03:00", "esquecer": esquecer})
def planilha(): return {l["nome"]: l for l in http("GET", f"{WAHA}/_planilha/Agenda")[1]}
AG = {k: fone(20 + i) for i, k in enumerate(["Ana", "Bruno", "Carla", "Davi", "Eva", "Fabio", "Gil"])}
def ag_chat(k): return AG[k] + "@c.us"
def falou(k, n0, trecho): return [m for m in robo_para(ag_chat(k), n0) if trecho.lower() in (m["texto"] + " " + " ".join(m.get("opcoes") or [])).lower()]

@teste("Agenda 10h: manda o cartão de confirmação (1/2/3) só a quem tem horário amanhã; avisa o Odilon")
def _():
    linhas = [{"data": _br(_amanha), "hora": "09:00", "nome": "Ana Teste", "whatsapp": f"({AG['Ana'][2:4]}) {AG['Ana'][4:9]}-{AG['Ana'][9:]}", "servico": "Corte", "status": ""},
              {"data": _br(_amanha), "hora": "10:30", "nome": "Bruno Teste", "whatsapp": AG["Bruno"], "servico": "Barba", "status": "agendado"},
              {"data": _br(_amanha), "hora": "14h", "nome": "Carla Teste", "whatsapp": AG["Carla"], "servico": "", "status": ""},
              {"data": _br(_amanha), "hora": "16:00", "nome": "Davi Teste", "whatsapp": AG["Davi"], "servico": "Corte", "status": ""},
              {"data": _br(_amanha), "hora": "17:00", "nome": "Eva Teste", "whatsapp": AG["Eva"], "servico": "Unha", "status": "confirmado"},
              {"data": _br(_depois), "hora": "09:00", "nome": "Fabio Teste", "whatsapp": AG["Fabio"], "servico": "Corte", "status": ""}]
    http("POST", f"{WAHA}/_planilha/Agenda/carregar", {"linhas": linhas})
    n0 = ultimo_n(); rodar_agenda("10:00", esquecer=True)
    ok = espera(lambda: all(falou(k, n0, "Confirmar presença") and falou(k, n0, "Confirmação de horário") for k in ["Ana", "Bruno", "Carla", "Davi"]), 30)
    time.sleep(3); p = planilha()
    outros = falou("Eva", n0, "") + falou("Fabio", n0, "")
    dono = [m for m in robo_para(ODILON, n0) if "pedi confirmação a 4" in m["texto"]]
    st = {k: p[k + " Teste"].get("status") for k in ["Ana", "Bruno", "Carla", "Davi", "Eva", "Fabio"]}
    return bool(ok) and not outros and bool(dono) and all(st[k] == "aguardando resposta" for k in ["Ana", "Bruno", "Carla", "Davi"]) \
        and st["Eva"] == "confirmado" and st["Fabio"] == "", (bool(ok), len(outros), len(dono), st)

@teste("Agenda: cliente responde '1' → confirmado na planilha (sem menu do atendente)")
def _():
    n0 = ultimo_n(); simular("atendente", AG["Ana"], "1")
    r = espera(lambda: falou("Ana", n0, "Presença confirmada"), 30); time.sleep(2)
    menu = falou("Ana", n0, "Abrimos")
    return bool(r) and not menu and planilha()["Ana Teste"]["status"] == "confirmado", (r[:1], len(menu), planilha()["Ana Teste"])

@teste("Agenda: '2' → remarcar, Odilon avisado e robô fica quieto para a equipe conversar")
def _():
    n0 = ultimo_n(); simular("atendente", AG["Bruno"], "2")
    r = espera(lambda: falou("Bruno", n0, "novo horário"), 30)
    o = espera(lambda: [m for m in robo_para(ODILON, n0) if "REMARCAR" in m["texto"] and "Bruno" in m["texto"]], 15)
    n1 = ultimo_n(); simular("atendente", AG["Bruno"], "oi, pode ser sexta?"); time.sleep(6)
    return bool(r) and bool(o) and not robo_para(ag_chat("Bruno"), n1) and planilha()["Bruno Teste"]["status"] == "remarcar", \
        (bool(r), bool(o), len(robo_para(ag_chat("Bruno"), n1)), planilha()["Bruno Teste"]["status"])

@teste("Agenda: 'Cancelar' (por extenso) → cancelado e Odilon avisado")
def _():
    n0 = ultimo_n(); simular("atendente", AG["Carla"], "Cancelar")
    r = espera(lambda: falou("Carla", n0, "Cancelamos"), 30)
    o = espera(lambda: [m for m in robo_para(ODILON, n0) if "Cancelou" in m["texto"] and "Carla" in m["texto"]], 15)
    return bool(r) and bool(o) and planilha()["Carla Teste"]["status"] == "cancelado", (bool(r), bool(o), planilha()["Carla Teste"]["status"])

@teste("Agenda 18h: lembrete conforme a escolha + último aviso a quem não respondeu + resumo")
def _():
    n0 = ultimo_n(); rodar_agenda("18:00")
    ok = espera(lambda: falou("Ana", n0, "Lembrete") and falou("Eva", n0, "Lembrete") and falou("Bruno", n0, "novo horário")
                and falou("Davi", n0, "ainda não recebemos"), 30)
    resumo = espera(lambda: [m for m in robo_para(ODILON, n0) if "Resumo da agenda" in m["texto"]], 10)
    time.sleep(2); carla = falou("Carla", n0, "")
    return bool(ok) and bool(resumo) and not carla and bool(planilha()["Ana Teste"].get("lembrete_em")), \
        (bool(ok), bool(resumo), len(carla), planilha()["Ana Teste"].get("lembrete_em"))

@teste("Agenda 20h: sem resposta → horário cancelado e convite para remarcar; rodar de novo não repete")
def _():
    n0 = ultimo_n(); rodar_agenda("20:00")
    r = espera(lambda: falou("Davi", n0, "liberamos"), 30)
    o = espera(lambda: [m for m in robo_para(ODILON, n0) if "LIBERADOS" in m["texto"]], 10)
    st = planilha()["Davi Teste"]["status"]
    n1 = ultimo_n(); rodar_agenda("20:00"); rodar_agenda("18:00"); time.sleep(8)
    nossos = {ag_chat(k) for k in AG}
    repetidas = [m for m in msgs() if m["n"] > n1 and m["tipo"] == "robo" and (m["para"] in nossos or (m["para"] == ODILON and "agenda" in m["texto"].lower()))]
    return bool(r) and bool(o) and st == "cancelado sem resposta" and not repetidas, (bool(r), bool(o), st, [m["texto"][:40] for m in repetidas])

@teste("Agenda: respondeu '2' depois do prazo → vira pedido de remarcação")
def _():
    n0 = ultimo_n(); simular("atendente", AG["Davi"], "2")
    r = espera(lambda: falou("Davi", n0, "já tinha sido liberado"), 30)
    return bool(r) and planilha()["Davi Teste"]["status"] == "remarcar", (r[:1], planilha()["Davi Teste"]["status"])

@teste("Agenda: quem NÃO tem horário pendente e manda '1' recebe o menu normal")
def _():
    n0 = ultimo_n(); simular("atendente", AG["Gil"], "1")
    r = espera(lambda: falou("Gil", n0, "Abrimos"), 30); return bool(r), r[:1]

@teste("Segurança: agenda com chave errada não mexe em nada")
def _():
    c1, r1 = http("POST", f"{N8N}/cajubyte-agenda-resposta", {"chave": "chave-errada-123456789", "fone": AG["Fabio"], "texto": "3"})
    c2, r2 = http("POST", f"{N8N}/cajubyte-agenda-resposta", {"chave": AGENDA, "fone": AG["Fabio"], "texto": "3"})  # Fabio não foi perguntado
    return r1 == {"tratado": False} and r2 == {"tratado": False} and planilha()["Fabio Teste"]["status"] == "", (r1, r2)

# ---------------- BAIXA AUTOMÁTICA DE PAGAMENTOS (Asaas de mentira)
def rodar_asaas(): return http("POST", f"{N8N}/homolog-asaas-rodar", {})
def cobrancas(): return {l["cliente"]: l for l in http("GET", f"{WAHA}/_planilha/Cobrancas")[1]}
def dono_asaas(n0, trecho): return [m for m in robo_para(ODILON, n0) if "Pagamentos (Asaas)" in m["texto"] and trecho in m["texto"]]

@teste("Asaas: cria a cobrança (com link) de quem vence em até 5 dias; ignora pago, vencimento longe e falta de CPF")
def _():
    em = lambda d: _br(_hoje + _dt.timedelta(days=d))
    linhas = [{"cliente": "Ana Pagadora", "whatsapp": AG["Ana"], "cpf_cnpj": "123.456.789-09", "descricao": "Mensalidade", "valor": "150,00", "vencimento": em(3), "pago": "NÃO"},
              {"cliente": "Bruno Longe", "whatsapp": AG["Bruno"], "cpf_cnpj": "98765432100", "descricao": "Mensalidade", "valor": "150", "vencimento": em(20), "pago": "NÃO"},
              {"cliente": "Carla Paga", "whatsapp": AG["Carla"], "cpf_cnpj": "11122233396", "descricao": "Parcela", "valor": "80", "vencimento": em(0), "pago": "SIM"},
              {"cliente": "Davi SemCPF", "whatsapp": AG["Davi"], "cpf_cnpj": "", "descricao": "Parcela", "valor": "90", "vencimento": em(1), "pago": "NÃO"}]
    http("POST", f"{WAHA}/_planilha/Cobrancas/carregar", {"linhas": linhas})
    n0 = ultimo_n(); rodar_asaas(); time.sleep(2); p = cobrancas()
    a, b, c, d = (p[k] for k in ["Ana Pagadora", "Bruno Longe", "Carla Paga", "Davi SemCPF"])
    aviso = espera(lambda: dono_asaas(n0, "Cobranças criadas"), 15)
    ok = str(a.get("asaas_id", "")).startswith("pay_") and str(a.get("link_pagamento", "")).startswith("https://") \
        and not b.get("asaas_id") and not c.get("asaas_id") and "CPF" in str(d.get("obs", "")) \
        and bool(aviso) and "Ana Pagadora" in aviso[0]["texto"] and "Davi SemCPF" in aviso[0]["texto"]
    return ok, ({k: {x: v.get(x) for x in ("asaas_id", "link_pagamento", "obs")} for k, v in p.items()}, len(aviso))

@teste("Asaas: cliente paga no Pix → pago = SIM com data e forma; Odilon avisado uma vez só")
def _():
    pid = cobrancas()["Ana Pagadora"]["asaas_id"]
    http("POST", f"{WAHA}/_asaas/_pagar", {"id": pid, "forma": "PIX"})
    n0 = ultimo_n(); rodar_asaas(); time.sleep(2); a = cobrancas()["Ana Pagadora"]
    aviso = espera(lambda: dono_asaas(n0, "Recebidos"), 15)
    n1 = ultimo_n(); rodar_asaas(); time.sleep(4); repetiu = dono_asaas(n1, "")
    ok = a.get("pago") == "SIM" and a.get("forma") == "Pix" and a.get("pago_em") == _br(_hoje) and bool(aviso) \
        and "Ana Pagadora" in aviso[0]["texto"] and not repetiu
    return ok, ({x: a.get(x) for x in ("pago", "forma", "pago_em")}, len(aviso), len(repetiu))

# ---------------- E-MAILS (Carteiro + robôs de e-mail) — correio de mentira em http://127.0.0.1:8025
import hashlib as _hl
CART = E.get("CARTEIRO_CHAVE") or _hl.sha256((E["SEGREDO_WEBHOOK"] + "-carteiro").encode()).hexdigest()[:24]
MP = "http://127.0.0.1:8025/api/v1"
def emails(para):  # e-mails que chegaram para este endereço (mais novo primeiro)
    return [m for m in http("GET", f"{MP}/messages?limit=200")[1].get("messages", []) if any(t["Address"] == para for t in m["To"])]
def email_txt(m): return http("GET", f"{MP}/message/{m['ID']}")[1]
def carteiro(modelo, para, dados, chave=CART, empresa="cafe-exemplo"):
    return http("POST", f"{N8N}/cajubyte-carteiro", {"empresa": empresa, "chave": chave, "modelo": modelo, "para": para, "dados": dados})
def em_(nome): return f"{nome.lower()}.{RUN}@teste.com"

@teste("Carteiro: recibo sai com a marca da empresa, valor formatado e resposta para o e-mail da empresa")
def _():
    c, r = carteiro("recibo", em_("rec"), {"nome_completo": "Maria Souza", "descricao": "Mensalidade", "valor": "1234,5", "numero_recibo": "REC-1"})
    m = espera(lambda: emails(em_("rec")), 15)
    if not m: return False, (c, r, "e-mail não chegou")
    d = email_txt(m[0])
    ok = c == 200 and r == {"ok": True} and m[0]["From"]["Name"] == "Café Exemplo" and "R$ 1.234,50" in d["HTML"] \
        and "REC-1" in d["Text"] and any(x["Address"] == "contato@cafeexemplo.com.br" for x in d.get("ReplyTo", []))
    return ok, (c, r, m[0]["From"], d.get("ReplyTo"))

@teste("Carteiro: recusa chave errada, empresa desconhecida e e-mail inválido (nada é enviado)")
def _():
    a = carteiro("recibo", em_("rec2"), {}, chave="chave-errada-com-mais-de-16")[0]
    b = carteiro("recibo", em_("rec2"), {}, empresa="nao-existe")[0]
    c = carteiro("recibo", "isso-nao-e-email", {})[0]
    time.sleep(2)
    return (a, b, c) == (401, 400, 400) and not emails(em_("rec2")), (a, b, c)

def rodar_em_agenda(hora, dia=None): return http("POST", f"{N8N}/homolog-emails-agenda-rodar", {"agora": f"{(dia or _hoje).isoformat()}T{hora}:00-03:00"})
def ag_em(): return {l["nome"]: l for l in http("GET", f"{WAHA}/_planilha/AgendaEmail")[1]}

@teste("E-mails da agenda: confirmação com convite (.ics) na hora; lembrete na véspera; nada repetido")
def _():
    amanha, depois = _hoje + _dt.timedelta(days=1), _hoje + _dt.timedelta(days=3)
    http("POST", f"{WAHA}/_planilha/AgendaEmail/carregar", {"linhas": [
        {"data": _br(depois), "hora": "10:00", "nome": "Lia Teste", "email": em_("lia"), "servico": "Consulta", "status": ""},
        {"data": _br(amanha), "hora": "15:00", "nome": "Rui Teste", "email": em_("rui"), "servico": "Exame", "status": ""},
        {"data": _br(depois), "hora": "11:00", "nome": "Sem Email", "email": "", "servico": "X", "status": ""}]})
    rodar_em_agenda("08:00"); time.sleep(3)
    lia, rui = espera(lambda: emails(em_("lia")), 10), espera(lambda: emails(em_("rui")), 10)
    conv = lia and lia[0]["Attachments"] == 1 and "confirmado" in lia[0]["Subject"].lower()
    p = ag_em(); marcou = p["Lia Teste"].get("email_confirmacao_em") and not p["Lia Teste"].get("email_lembrete_em")
    rodar_em_agenda("09:00"); time.sleep(3); repetiu = len(emails(em_("lia"))) > 1 or len(emails(em_("rui"))) > 1
    # 2 dias depois, a Lia está a menos de 24 h: recebe o lembrete
    rodar_em_agenda("12:00", _hoje + _dt.timedelta(days=2)); time.sleep(3)
    lem = espera(lambda: [m for m in emails(em_("lia")) if "Lembrete" in m["Subject"]], 10)
    ok = bool(conv and rui and marcou and not repetiu and lem and not ag_em()["Sem Email"].get("email_confirmacao_em"))
    return ok, {"conv": conv, "rui": len(rui or []), "marcou": marcou, "repetiu": repetiu, "lembrete": len(lem or [])}

@teste("E-mails da agenda: status 'cancelado' na planilha → e-mail de cancelamento (uma vez só)")
def _():
    http("POST", f"{WAHA}/_planilha/AgendaEmail/atualizar", {"row_number": 2, "status": "Cancelado"})
    rodar_em_agenda("13:00"); time.sleep(3); rodar_em_agenda("13:15"); time.sleep(3)
    canc = [m for m in emails(em_("lia")) if "cancelado" in m["Subject"].lower()]
    return len(canc) == 1 and canc[0]["Attachments"] == 1 and ag_em()["Lia Teste"].get("email_status") == "cancelado", (len(canc), ag_em()["Lia Teste"].get("email_status"))

def rodar_em_cob(hora, dia=None): return http("POST", f"{N8N}/homolog-emails-cobranca-rodar", {"agora": f"{(dia or _hoje).isoformat()}T{hora}:00-03:00"})
def cob_em(): return {l["cliente"]: l for l in http("GET", f"{WAHA}/_planilha/CobrancasEmail")[1]}

@teste("E-mails de cobrança: lembrete 3 dias antes (com botão Pagar), atraso de 3 dias e RECIBO de quem pagou; nada repetido")
def _():
    em = lambda d: _br(_hoje + _dt.timedelta(days=d))
    http("POST", f"{WAHA}/_planilha/CobrancasEmail/carregar", {"linhas": [
        {"cliente": "Ana Cob", "email": em_("anac"), "descricao": "Mensalidade", "valor": "150", "vencimento": em(3), "pago": "NÃO", "link_pagamento": "https://pagar.exemplo/1"},
        {"cliente": "Beto Cob", "email": em_("betoc"), "descricao": "Parcela 2", "valor": "80", "vencimento": em(-3), "pago": "NÃO", "link_pagamento": ""},
        {"cliente": "Caio Pago", "email": em_("caiop"), "descricao": "Parcela 1", "valor": "90", "vencimento": em(-1), "pago": "SIM", "cpf_cnpj": "123.456.789-09"},
        {"cliente": "Dani Longe", "email": em_("danil"), "descricao": "Parcela 3", "valor": "70", "vencimento": em(10), "pago": "NÃO"}]})
    rodar_em_cob("14:05"); time.sleep(3)   # fora da hora das cobranças: só o recibo sai
    so_recibo = bool(emails(em_("caiop"))) and not emails(em_("anac"))
    rodar_em_cob("09:05"); time.sleep(4); rodar_em_cob("09:05"); time.sleep(3)
    a, b, c, d = emails(em_("anac")), emails(em_("betoc")), emails(em_("caiop")), emails(em_("danil"))
    botao = a and "https://pagar.exemplo/1" in email_txt(a[0])["HTML"]
    p = cob_em()
    ok = so_recibo and len(a) == 1 and len(b) == 1 and len(c) == 1 and not d and botao and "Recibo" in c[0]["Subject"] \
        and str(p["Caio Pago"].get("recibo_numero", "")).startswith("REC-") and "aberto" in b[0]["Subject"].lower()
    return ok, {"so_recibo": so_recibo, "a": len(a), "b": len(b), "c": len(c), "d": len(d), "botao": botao, "num": p["Caio Pago"].get("recibo_numero")}

@teste("Relatório mensal: junta os chamados do GLPI do mês e manda o e-mail com resumo e tabela")
def _():
    prox = (_hoje.replace(day=1) + _dt.timedelta(days=32)).replace(day=1)   # dia 1 do mês que vem => relatório deste mês
    c, r = http("POST", f"{N8N}/homolog-relatorio-rodar", {"agora": f"{prox.isoformat()}T08:00:00-03:00"})
    m = espera(lambda: [x for x in emails("dono@cafeexemplo.com.br") if "Relatório" in x["Subject"]], 20)
    if not m: return False, (c, str(r)[:200])
    h = email_txt(m[0])["HTML"]
    return "chamados abertos" in h and "Chamado" in h and "Café Exemplo" in m[0]["Subject"], m[0]["Subject"]

# ---------------- GLPI ⇄ WhatsApp ⇄ E-mail (avisos, comandos no grupo, Monitor)
def glpi_req(m, path, corpo=None):
    base, cab = "http://127.0.0.1:8091/apirest.php", {"App-Token": E["GLPI_APP_TOKEN"]}
    tok = http("GET", base + "/initSession", cab={**cab, "Authorization": "user_token " + E["GLPI_USER_TOKEN"]})[1]["session_token"]
    cab["Session-Token"] = tok; http("POST", base + "/changeActiveEntities", {"entities_id": 0, "is_recursive": True}, cab)
    r = http(m, base + path, corpo, cab)[1]; http("GET", base + "/killSession", cab=cab); return r
def evento(tipo, ev, item): return http("POST", f"{N8N}/glpi-evento?tipo={tipo}&segredo={E['GLPI_WEBHOOK_SEGREDO']}", {"event": ev, "item": item})
GRUPO = "grupo-homolog@g.us"
def no_grupo(texto):   # você escreve no grupo (fromMe)
    corpo = {"event": "message.any", "session": "default", "me": {"id": f"{EMPRESA}@c.us"},
             "payload": {"id": f"true_{GRUPO}_{uuid.uuid4().hex[:12]}", "from": GRUPO, "fromMe": True, "body": texto, "hasMedia": False}}
    n0 = ultimo_n(); http("POST", f"{N8N}/cajubyte-consulta?segredo={E['SEGREDO_WEBHOOK']}", corpo)
    r = espera(lambda: robo_para(GRUPO, n0), 30); return r[0]["texto"] if r else ""
def tag(n): return f"[Cajubyte #{int(n):07d}]"
CH = {}

@teste("Grupo → GLPI: 'chamado texto' abre chamado atribuído ao Odilon; 'chamados' lista; aviso de chamado novo vai p/ WhatsApp e e-mail do Odilon com a etiqueta")
def _():
    r = no_grupo(f"chamado Teste integração {RUN}: impressora do caixa"); import re as _re
    m = _re.search(r"#(\d+)", r)
    if not m: return False, r[:200]
    CH["interno"] = n = int(m.group(1)); n0 = ultimo_n()
    lista = no_grupo("chamados")
    evento("Ticket", "new", {"id": n, "status": {"id": 2}, "user_recipient": {"username": "n8n-robo"}})
    w = espera(lambda: [x for x in robo_para(ODILON, n0) if f"#{n}" in x["texto"]], 20)
    em = espera(lambda: [x for x in emails("odilon@homolog.teste") if tag(n) in x["Subject"]], 20)
    tk = glpi_req("GET", f"/Ticket/{n}/Ticket_User")
    atrib = any(t["type"] == 2 for t in tk) if isinstance(tk, list) else False
    return bool(w) and bool(em) and atrib and f"#{n}" in lista, {"wpp": len(w or []), "email": len(em or []), "atribuido": atrib, "lista": lista[:120]}

@teste("Técnico responde pelo grupo ('responder N') → cliente recebe no WhatsApp E no e-mail (assunto com [Cajubyte #N], responder para suporte@)")
def _():
    f = fone(11); simular("suporte", f, f"a internet caiu {RUN}")
    tid = espera(lambda: [t["id"] for t in glpi_req("GET", "/Ticket?range=0-500&sort=id&order=DESC") if isinstance(t, dict) and f"caiu {RUN}" in str(t.get("content", "")) + str(t.get("name", ""))], 30)
    if not tid: return False, "chamado do WhatsApp não apareceu"
    CH["cliente"] = n = tid[0]; CH["fone"] = f
    req = [t for t in glpi_req("GET", f"/Ticket/{n}/Ticket_User") if t["type"] == 1][0]["users_id"]; CH["req"] = req
    CH["email"] = em_cli = f"cliente.{RUN}@teste.com"; glpi_req("POST", "/UserEmail", {"input": {"users_id": req, "email": em_cli, "is_default": 1}})
    r = no_grupo(f"responder {n} Oi! Já estou vendo, reinicie o roteador por favor.")
    fu = espera(lambda: [x for x in glpi_req("GET", f"/Ticket/{n}/ITILFollowup") if "reinicie o roteador" in x["content"]], 15)
    if not fu: return False, ("follow-up não entrou", r[:100])
    n0 = ultimo_n(); evento("ITILFollowup", "new", {"id": fu[0]["id"]})
    w = espera(lambda: [x for x in robo_para(f + "@c.us", n0) if "reinicie o roteador" in x["texto"]], 20)
    em = espera(lambda: [x for x in emails(em_cli) if tag(n) in x["Subject"]], 20)
    rt = email_txt(em[0]).get("ReplyTo", []) if em else []
    autor_odilon = glpi_req("GET", f"/User/{fu[0]['users_id']}").get("name") == "odilon"
    return bool(w) and bool(em) and any(x["Address"] == "suporte@homolog.teste" for x in rt) and autor_odilon, {"wpp": len(w or []), "email": len(em or []), "reply": rt, "autor_odilon": autor_odilon}

@teste("Cliente responde (e-mail/GLPI) → Odilon avisado no WhatsApp e no e-mail; cliente NÃO recebe eco")
def _():
    n, f = CH["cliente"], CH["fone"]
    fu = glpi_req("POST", "/ITILFollowup", {"input": {"itemtype": "Ticket", "items_id": n, "content": f"<p>Reiniciei e nada {RUN}</p>", "is_private": 0, "users_id": CH["req"]}})
    n0 = ultimo_n(); evento("ITILFollowup", "new", {"id": fu["id"]})
    w = espera(lambda: [x for x in robo_para(ODILON, n0) if "Cliente respondeu" in x["texto"] and f"#{n}" in x["texto"]], 20)
    em = espera(lambda: [x for x in emails("odilon@homolog.teste") if tag(n) in x["Subject"] and "respondeu" in x["Subject"].lower()], 20)
    eco = [x for x in robo_para(f + "@c.us", n0) if f"nada {RUN}" in x["texto"]]
    return bool(w) and bool(em) and not eco, {"wpp": len(w or []), "email": len(em or []), "eco": len(eco)}

@teste("'resolver N texto' pelo grupo → solução no GLPI; cliente recebe 'resolvido' no WhatsApp e no e-mail")
def _():
    n, f = CH["cliente"], CH["fone"]
    no_grupo(f"resolver {n} Troquei o cabo do roteador.")
    so = espera(lambda: [x for x in glpi_req("GET", f"/Ticket/{n}/ITILSolution") if "cabo do roteador" in x["content"]], 15)
    if not so: return False, "solução não entrou"
    n0 = ultimo_n(); evento("ITILSolution", "new", {"id": so[0]["id"]})
    w = espera(lambda: [x for x in robo_para(f + "@c.us", n0) if "resolvido" in x["texto"]], 20)
    em = espera(lambda: [x for x in emails(CH["email"]) if tag(n) in x["Subject"] and "resolvido" in x["Subject"]], 20)
    return bool(w) and bool(em), {"wpp": len(w or []), "email": len(em or [])}

@teste("Grupo: comandos de chamado só valem para VOCÊ (mensagem de outra pessoa no grupo é ignorada)")
def _():
    corpo = {"event": "message.any", "session": "default", "me": {"id": f"{EMPRESA}@c.us"},
             "payload": {"id": f"false_{GRUPO}_{uuid.uuid4().hex[:12]}", "from": GRUPO, "participant": "5579888887777@c.us", "fromMe": False, "body": f"chamado invasor {RUN}", "hasMedia": False}}
    http("POST", f"{N8N}/cajubyte-consulta?segredo={E['SEGREDO_WEBHOOK']}", corpo); time.sleep(5)
    achou = [t for t in glpi_req("GET", "/Ticket?range=0-500&sort=id&order=DESC") if isinstance(t, dict) and f"invasor {RUN}" in str(t.get("name", ""))]
    return not achou, f"{len(achou)} chamado(s) criado(s)"

INC = __import__("hashlib").sha256((E["SEGREDO_WEBHOOK"] + "-incidente").encode()).hexdigest()[:24]
@teste("Monitor → GLPI: caiu abre '[Monitor] Fora do ar' (uma vez só); voltou resolve com o tempo fora; senha errada não faz nada")
def _():
    mon = f"Site teste {RUN}"; hb = lambda s: {"heartbeat": {"status": s, "msg": "timeout"}, "monitor": {"name": mon}}
    http("POST", f"{N8N}/cajubyte-incidente?segredo=errada", hb(0)); time.sleep(2)
    http("POST", f"{N8N}/cajubyte-incidente?segredo={INC}", hb(0)); time.sleep(4); http("POST", f"{N8N}/cajubyte-incidente?segredo={INC}", hb(0)); time.sleep(3)
    ts = espera(lambda: [t for t in glpi_req("GET", "/Ticket?range=0-500&sort=id&order=DESC") if isinstance(t, dict) and t.get("name") == f"[Monitor] Fora do ar: {mon}"], 15) or []
    http("POST", f"{N8N}/cajubyte-incidente?segredo={INC}", hb(1))
    so = espera(lambda: glpi_req("GET", f"/Ticket/{ts[0]['id']}/ITILSolution") if ts else [], 15) if ts else []
    return len(ts) == 1 and bool(so) and "fora do ar" in so[0]["content"], {"chamados": len(ts), "solucao": bool(so)}

# ---------------- AVISO REAL DO GLPI (lento)
if COMPLETO:
    @teste("GLPI → n8n: Odilon recebe o aviso de chamado novo (até 2,5 min)")
    def _():
        n0 = ultimo_n(); simular("suporte", fone(7), "novo")  # força chamado novo
        simular("suporte", fone(7), "a internet caiu aqui")
        o = espera(lambda: [m for m in robo_para(ODILON, n0) if "🆕" in m["texto"]], 150); return bool(o), "aviso do GLPI não chegou"

# ---------------- SUSPENSÃO (por último: espera 1 min por causa da memória de 1 min)
if "--rapido" not in sys.argv:
  @teste("Suspensão: empresa B suspensa → fila e PCs dela bloqueados; A normal (~2 min)")
  def _():
      sit = lambda lista: http("POST", f"{N8N}/cajubyte-situacao", {"segredo": E["SITUACAO_SEGREDO"], "acao": "definir", "suspensos": lista})
      sit(["Empresa B (teste)"]); time.sleep(62)
      # o painel só consulta (renova a situação a cada 5 min); uma ação como 'entrar' renova na hora
      fila_acao({"chave": E["FILA_CHAVE_B"], "acao": "entrar", "chat": f"susp{RUN}@c.us", "nome": "Teste suspensão", "fone": fone(98)}); time.sleep(3)  # a memória é gravada logo depois da resposta
      b1 = http("GET", f"{N8N}/fila-atendimento?acao=dados&chave={E['FILA_CHAVE_B']}")[0]
      b2 = http("GET", f"{N8N}/cajubyte-pcs-painel?acao=dados&chave={E['PCS_CHAVE_B']}")[0]
      a1 = http("GET", f"{N8N}/fila-atendimento?acao=dados&chave={E['FILA_CHAVE_A']}")[0]
      sit([]); time.sleep(62)
      fila_acao({"chave": E["FILA_CHAVE_B"], "acao": "remover", "chat": f"susp{RUN}@c.us"}); time.sleep(3)
      volta = http("GET", f"{N8N}/fila-atendimento?acao=dados&chave={E['FILA_CHAVE_B']}")[0]
      return (b1, b2, a1, volta) == (403, 403, 200, 200), {"B fila": b1, "B pcs": b2, "A fila": a1, "B depois": volta}

ok = sum(1 for r in res if r[0])
print(f"\n{'🎉 TUDO CERTO' if ok == len(res) else '⚠️  ATENÇÃO'}: {ok} de {len(res)} testes passaram.")
if ok != len(res):
    print("Não leve para produção até corrigir. Veja o que falhou acima e as execuções em http://127.0.0.1:5690")
sys.exit(0 if ok == len(res) else 1)
