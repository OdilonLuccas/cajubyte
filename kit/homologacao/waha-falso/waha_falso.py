#!/usr/bin/env python3
"""WhatsApp DE MENTIRA para a homologação da Cajubyte.

Finge ser o WAHA: os robôs "enviam" mensagens para cá e NADA sai para o WhatsApp de verdade.
Tela (http://127.0.0.1:3010): simula clientes mandando mensagem para os robôs e mostra o que os robôs responderiam.
Só biblioteca padrão do Python. Configuração por variáveis de ambiente (ver compose.yaml).
"""
import json, os, threading, time, urllib.request, urllib.parse, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

N8N = os.environ.get("N8N_URL", "http://n8n:5678")
SEGREDO = os.environ.get("SEGREDO_WEBHOOK", "")
EMPRESA = os.environ.get("NUMERO_EMPRESA", "5579000000000")
ODILON = os.environ.get("WHATSAPP_ODILON", "5579000000001@c.us")
ROBOS = {"atendente": "cajubyte-atendente", "suporte": "cajubyte-suporte-wpp"}

msgs, trava = [], threading.Lock()
planilhas = {}  # PLANILHA DE MENTIRA (robô da agenda): aba -> lista de linhas; a linha 1 é o cabeçalho, como no Google
ASAAS_CHAVE = "chave-falsa-asaas"
asaas = {"clientes": {}, "cobrancas": {}}  # ASAAS DE MENTIRA (robô da baixa automática): nada de dinheiro de verdade


def asaas_api(h, metodo, caminho, q, b):
    """Imita a API do Asaas (/v3) o suficiente para o robô da baixa automática."""
    if h.headers.get("access_token") != ASAAS_CHAVE:
        return {"errors": [{"description": "chave de API inválida"}]}, 401
    erro = lambda t: ({"errors": [{"description": t}]}, 400)
    with trava:
        if caminho == "customers" and metodo == "GET":
            cpf = q.get("cpfCnpj", [""])[0]
            d = [c for c in asaas["clientes"].values() if c["cpfCnpj"] == cpf]
            return {"object": "list", "totalCount": len(d), "data": d}, 200
        if caminho == "customers" and metodo == "POST":
            cpf = "".join(c for c in str(b.get("cpfCnpj", "")) if c.isdigit())
            if len(cpf) not in (11, 14):
                return erro("O CPF/CNPJ informado é inválido.")
            c = {"id": "cus_" + uuid.uuid4().hex[:12], "name": b.get("name"), "cpfCnpj": cpf, "mobilePhone": b.get("mobilePhone")}
            asaas["clientes"][c["id"]] = c
            return c, 200
        if caminho == "payments" and metodo == "POST":
            if b.get("customer") not in asaas["clientes"]:
                return erro("Cliente inexistente.")
            if not b.get("value") or float(b["value"]) < 5:
                return erro("O valor da cobrança não pode ser menor que R$ 5,00.")
            pid = "pay_" + uuid.uuid4().hex[:12]
            p = {"id": pid, "customer": b["customer"], "value": b["value"], "dueDate": b.get("dueDate"), "billingType": b.get("billingType"),
                 "description": b.get("description"), "externalReference": b.get("externalReference"), "status": "PENDING",
                 "invoiceUrl": f"https://sandbox.asaas.com/i/{pid[4:]}", "clientPaymentDate": None, "deleted": False}
            asaas["cobrancas"][pid] = p
            return p, 200
        if caminho.startswith("payments/") and metodo == "GET":
            p = asaas["cobrancas"].get(caminho.split("/", 1)[1])
            return (p, 200) if p else ({"errors": [{"description": "Cobrança não encontrada."}]}, 404)
    return erro("rota não existe no Asaas de mentira")


def guarda(de, para, texto, tipo, robo="", opcoes=None):
    with trava:
        msgs.append({"n": len(msgs) + 1, "em": time.time(), "de": de, "para": para, "texto": texto, "tipo": tipo, "robo": robo, "opcoes": opcoes or []})
        del msgs[:-2000]


def vota(chat, opcao):
    """Cliente tocou numa opção de enquete: manda para o atendente o mesmo formato do WAHA (evento poll.vote)."""
    eu = f"{EMPRESA}@c.us"
    corpo = {"id": "evt_" + uuid.uuid4().hex, "event": "poll.vote", "session": "default", "me": {"id": eu}, "engine": "FALSO",
             "payload": {"vote": {"id": f"false_{chat}_{uuid.uuid4().hex[:16].upper()}", "selectedOptions": [opcao] if opcao else [],
                                  "timestamp": int(time.time()), "from": chat, "to": eu, "fromMe": False},
                         "poll": {"id": f"true_{chat}_POLL", "to": chat, "from": eu, "fromMe": True}}}
    url = f"{N8N}/webhook/{ROBOS['atendente']}" + (f"?segredo={urllib.parse.quote(SEGREDO)}" if SEGREDO else "")
    guarda(chat, eu, f"🗳️ votou: {opcao}", "cliente", "atendente")
    try:
        urllib.request.urlopen(urllib.request.Request(url, json.dumps(corpo).encode(), {"Content-Type": "application/json"}), timeout=30).read()
        return True, ""
    except Exception as e:  # noqa: BLE001
        return False, str(e)


def chama_robo(robo, chat, nome, texto, da_equipe=False):
    """Manda para o n8n o mesmo formato que o WAHA manda."""
    eu = f"{EMPRESA}@c.us"
    p = {"id": f"{'true' if da_equipe else 'false'}_{chat}_{uuid.uuid4().hex[:16].upper()}", "timestamp": int(time.time()),
         "from": eu if da_equipe else chat, "to": chat if da_equipe else eu, "fromMe": da_equipe, "body": texto,
         "hasMedia": False, "_data": {"notifyName": nome}}
    corpo = {"id": "evt_" + uuid.uuid4().hex, "event": "message.any" if robo == "atendente" else "message",
             "session": "default", "me": {"id": eu, "pushName": "Empresa (homologação)"}, "payload": p, "engine": "FALSO"}
    url = f"{N8N}/webhook/{ROBOS[robo]}" + (f"?segredo={urllib.parse.quote(SEGREDO)}" if SEGREDO else "")
    guarda(eu if da_equipe else chat, chat if da_equipe else eu, texto, "equipe" if da_equipe else "cliente", robo)
    req = urllib.request.Request(url, json.dumps(corpo).encode(), {"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=30).read()
        return True, ""
    except Exception as e:  # noqa: BLE001
        return False, str(e)


PAGINA = r"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WhatsApp de mentira – Homologação</title><style>
:root{--navy:#12263F;--caju:#E8542F;--creme:#FFF7EC;--verde:#dcf8c6}
body{margin:0;font-family:system-ui,sans-serif;background:#ece5dd;color:#111}
header{background:#7a1f0f;color:#fff;padding:10px 16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
header b{font-size:17px} .faixa{background:#ffd54f;color:#000;padding:4px 16px;font-size:13px;font-weight:600}
form{display:flex;gap:6px;flex-wrap:wrap;padding:10px 16px;background:#fff;border-bottom:1px solid #ddd}
input,select,button{font-size:14px;padding:7px 9px;border:1px solid #ccc;border-radius:8px}
button{background:var(--navy);color:#fff;border:0;font-weight:700;cursor:pointer} button.sec{background:#888}
main{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px;padding:12px 16px}
.chat{background:#fff;border-radius:12px;overflow:hidden;box-shadow:0 1px 3px #0002;display:flex;flex-direction:column;max-height:520px}
.chat h3{margin:0;padding:8px 12px;background:#075e54;color:#fff;font-size:14px} .chat.od h3{background:var(--caju)}
.msgs{padding:8px;overflow-y:auto;display:flex;flex-direction:column;gap:5px;background:#ece5dd;flex:1}
.m{max-width:85%;padding:6px 9px;border-radius:8px;font-size:13px;white-space:pre-wrap;word-wrap:break-word;box-shadow:0 1px 1px #0001}
.m.cliente{background:#fff;align-self:flex-start} .m.robo{background:var(--verde);align-self:flex-end} .m.equipe{background:#cfe9ff;align-self:flex-end}
.h{font-size:10px;color:#666;margin-top:2px;text-align:right}
.op{display:block;width:100%;margin-top:5px;background:#fff;color:#075e54;border:1px solid #075e54;border-radius:6px;padding:5px;font-size:13px;text-align:left}
</style></head><body>
<header><b>🧪 WhatsApp de mentira</b><span>Homologação Cajubyte — nada sai para o WhatsApp de verdade</span></header>
<div class="faixa">Escreva como se fosse um cliente. As respostas dos robôs aparecem em verde; os avisos para o Odilon, no quadro laranja.</div>
<form id="f">
  <select id="robo"><option value="atendente">Robô: Atendente</option><option value="suporte">Robô: Suporte (GLPI)</option></select>
  <input id="fone" value="5579988887777" size="14" title="número do cliente (55+DDD+número)">
  <input id="nome" value="Cliente Teste" size="12">
  <input id="texto" placeholder="mensagem do cliente…" size="34" autofocus>
  <button>Enviar como cliente</button>
  <button type="button" class="sec" id="equipe" title="Simula alguém da empresa respondendo pelo celular">Equipe responde</button>
  <button type="button" class="sec" id="limpar">Limpar tela</button>
</form>
<main id="chats"></main>
<script>
const ODILON = __ODILON__, EMPRESA = __EMPRESA__;
const esc = t => String(t ?? '').replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const fmt = t => esc(t).replace(/\*([^*\n]+)\*/g, '<b>$1</b>').replace(/_([^_\n]+)_/g, '<i>$1</i>');
let ultimo = 0;
async function carregar() {
  const r = await fetch('/api/_mensagens'); const d = await r.json(); if (d.length === ultimo) return; ultimo = d.length;
  const grupos = {};
  for (const m of d) { const k = m.tipo === 'robo' ? m.para : (m.tipo === 'equipe' ? m.para : m.de); (grupos[k] = grupos[k] || []).push(m); }
  const ks = Object.keys(grupos).sort((a, b) => (a === ODILON) - (b === ODILON) || grupos[b].at(-1).n - grupos[a].at(-1).n);
  document.getElementById('chats').innerHTML = ks.map(k => `<div class="chat ${k === ODILON ? 'od' : ''}"><h3>${k === ODILON ? '📱 Odilon (avisos)' : '👤 ' + esc(k)}</h3>
    <div class="msgs">${grupos[k].map(m => `<div class="m ${m.tipo}">${fmt(m.texto)}${(m.opcoes || []).map(o => `<button class="op" data-chat="${esc(m.para)}" data-op="${esc(o)}">◯ ${esc(o)}</button>`).join('')}<div class="h">${m.tipo === 'robo' ? '🤖 robô' : m.tipo === 'equipe' ? '👩‍💼 equipe' : '👤 cliente'} · ${new Date(m.em * 1000).toLocaleTimeString('pt-BR')}</div></div>`).join('')}</div></div>`).join('')
    || '<p>Nenhuma conversa ainda. Mande uma mensagem como cliente (ex.: <b>oi</b>).</p>';
  document.querySelectorAll('.msgs').forEach(x => x.scrollTop = x.scrollHeight);
}
async function manda(equipe) {
  const t = document.getElementById('texto'); if (!t.value.trim()) return;
  const r = await fetch('/api/_simular', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
    robo: document.getElementById('robo').value, fone: document.getElementById('fone').value, nome: document.getElementById('nome').value, texto: t.value, equipe }) });
  const d = await r.json(); if (!d.ok) alert('O robô não respondeu: ' + d.erro); t.value = ''; t.focus(); setTimeout(carregar, 300);
}
document.getElementById('f').onsubmit = e => { e.preventDefault(); manda(false); };
document.getElementById('equipe').onclick = () => manda(true);
document.getElementById('limpar').onclick = async () => { await fetch('/api/_limpar', { method: 'POST' }); ultimo = -1; carregar(); };
document.getElementById('chats').onclick = async e => { const b = e.target.closest('.op'); if (!b) return;
  await fetch('/api/_votar', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ chat: b.dataset.chat, opcao: b.dataset.op }) }); setTimeout(carregar, 300); };
carregar(); setInterval(carregar, 1500);
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def responde(self, obj, status=200, ctype="application/json; charset=utf-8"):
        b = obj.encode() if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)

    def corpo(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return {}

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path in ("/", "/dashboard"):
            return self.responde(PAGINA.replace("__ODILON__", json.dumps(ODILON)).replace("__EMPRESA__", json.dumps(EMPRESA)), ctype="text/html; charset=utf-8")
        if u.path == "/api/_mensagens":
            desde = int(urllib.parse.parse_qs(u.query).get("desde", ["0"])[0])
            with trava:
                return self.responde([m for m in msgs if m["n"] > desde])
        if "/lids/" in u.path:  # descobre o número a partir do "lid" (aqui o número é o próprio chat)
            x = urllib.parse.unquote(u.path.split("/lids/", 1)[1]).replace("pn/", "")
            return self.responde({"lid": x if x.endswith("@lid") else None, "pn": x if x.endswith("@c.us") else x.split("@")[0] + "@c.us"})
        if u.path.startswith("/_asaas/v3/"):
            r, cod = asaas_api(self, "GET", u.path[len("/_asaas/v3/"):], urllib.parse.parse_qs(u.query), {})
            return self.responde(r, cod)
        if u.path == "/_asaas/_ver":  # (testes) lista as cobranças criadas
            with trava:
                return self.responde(list(asaas["cobrancas"].values()))
        if u.path.startswith("/_planilha/"):  # o robô "lê a planilha"
            aba = urllib.parse.unquote(u.path.split("/", 2)[2])
            with trava:
                return self.responde([{**l, "row_number": i + 2} for i, l in enumerate(planilhas.get(aba, []))])
        if u.path.startswith("/api/contacts/check-exists"):
            f = "".join(c for c in urllib.parse.parse_qs(u.query).get("phone", [""])[0] if c.isdigit())
            return self.responde({"numberExists": len(f) >= 10, "chatId": f + "@c.us" if len(f) >= 10 else None})
        if u.path.startswith("/api/sessions"):
            return self.responde({"name": "default", "status": "WORKING", "me": {"id": f"{EMPRESA}@c.us"}})
        return self.responde({"ok": True})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path); b = self.corpo()
        if u.path == "/api/_simular":
            fone = "".join(c for c in str(b.get("fone", "")) if c.isdigit())
            if b.get("robo") not in ROBOS or len(fone) < 10:
                return self.responde({"ok": False, "erro": "robô ou número inválido"})
            ok, erro = chama_robo(b["robo"], fone + "@c.us", str(b.get("nome", "")), str(b.get("texto", "")), bool(b.get("equipe")))
            return self.responde({"ok": ok, "erro": erro})
        if u.path == "/api/_votar":  # cliente toca numa opção da enquete
            ok, erro = vota(str(b.get("chat", "")), str(b.get("opcao", "")))
            return self.responde({"ok": ok, "erro": erro})
        if u.path.startswith("/_asaas/v3/"):
            r, cod = asaas_api(self, "POST", u.path[len("/_asaas/v3/"):], {}, b)
            return self.responde(r, cod)
        if u.path == "/_asaas/_pagar":  # (testes) o cliente "paga": {id, forma: PIX|BOLETO|CREDIT_CARD}
            with trava:
                p = asaas["cobrancas"].get(str(b.get("id")))
                if p:
                    p.update({"status": "RECEIVED", "billingType": b.get("forma", "PIX"), "clientPaymentDate": time.strftime("%Y-%m-%d")})
            return self.responde({"ok": bool(p)})
        if u.path == "/api/_limpar":
            with trava:
                msgs.clear()
            return self.responde({"ok": True})
        if u.path.startswith("/_planilha/"):  # /_planilha/<aba>/carregar {linhas:[...]}  |  /_planilha/<aba>/atualizar {row_number, ...}
            _, _, aba, acao = (u.path.split("/") + [""])[:4]; aba = urllib.parse.unquote(aba)
            with trava:
                if acao == "carregar":
                    planilhas[aba] = [dict(l) for l in b.get("linhas", [])]
                elif acao == "atualizar":
                    i = int(b.get("row_number") or 0) - 2; linhas = planilhas.setdefault(aba, [])
                    if 0 <= i < len(linhas):
                        linhas[i].update({k: v for k, v in b.items() if k != "row_number" and not k.startswith("_") and v is not None})
            return self.responde({"ok": True})
        if u.path.startswith("/api/send"):  # sendText, sendPoll, sendImage, sendSeen… : só guarda, não envia nada
            if u.path.endswith("/sendPoll"):
                p = b.get("poll") or {}
                guarda(f"{EMPRESA}@c.us", str(b.get("chatId", "")), "📊 " + str(p.get("name", "")), "robo", opcoes=[str(o) for o in p.get("options", [])])
            elif b.get("text") or b.get("caption"):
                guarda(f"{EMPRESA}@c.us", str(b.get("chatId", "")), str(b.get("text") or b.get("caption")), "robo")
            return self.responde({"id": "true_" + str(b.get("chatId", "")) + "_" + uuid.uuid4().hex[:16].upper(), "_falso": True}, 201)
        return self.responde({"ok": True})


if __name__ == "__main__":
    print("WhatsApp de mentira na porta 3000", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 3000), H).serve_forever()
