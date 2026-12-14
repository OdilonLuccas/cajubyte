#!/usr/bin/env python3
"""Gera os fluxos n8n (JSON) do kit Cajubyte."""
import json, sys, uuid, os

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

def node(name, typ, ver, pos, params, **extra):
    n = {"parameters": params, "id": str(uuid.uuid4()), "name": name, "type": typ,
         "typeVersion": ver, "position": pos}
    n.update(extra)
    return n

def note(text, pos, w=420, h=300, color=5):
    return node("Nota " + str(uuid.uuid4())[:4], "n8n-nodes-base.stickyNote", 1, pos,
                {"content": text, "width": w, "height": h, "color": color})

def wf(name, nodes, links):
    conns = {}
    for a, b, *idx in links:
        out = idx[0] if idx else 0
        c = conns.setdefault(a, {"main": []})["main"]
        while len(c) <= out:
            c.append([])
        c[out].append({"node": b, "type": "main", "index": 0})
    return {"name": name, "nodes": nodes, "connections": conns, "active": False,
            "settings": {"executionOrder": "v1", "timezone": "America/Sao_Paulo"},
            "pinData": {}}

def waha_send(name, pos, chat_expr, text_expr):
    """Envia texto pelo WAHA. Credencial 'WAHA API' (Header Auth: X-Api-Key)."""
    return node(name, "n8n-nodes-base.httpRequest", 4.2, pos, {
        "method": "POST",
        "url": "={{ $('⚙️ CONFIG').first().json.waha_url }}/api/sendText",
        "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth",
        "sendBody": True, "specifyBody": "json",
        "jsonBody": "={{ JSON.stringify({ session: $('⚙️ CONFIG').first().json.waha_sessao, chatId: "
                    + chat_expr + ", text: " + text_expr + " }) }}",
        "options": {}}, onError="continueRegularOutput")

IDS = {"atendente-whatsapp.json": "R9qKeXEgOFWd114y", "chamados-suporte.json": "1odaCkjcI3GfJAGg",
       "cobranca-automatica.json": "mPoZeRLnRcFWhmWx", "lembrete-agenda.json": "eSFiaCbAXgM9Fx4Q",
       "monitoramento-plantao.json": "O56FrcYfzhkE4i9y"}  # ids fixos: reimportar SUBSTITUI o modelo no n8n

def save(fn, data):
    data = {"id": IDS[fn], **data}
    with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ---------------------------------------------------------------- 1) ATENDENTE
CONFIG_ATENDENTE = r"""// ====== PREENCHA AQUI PARA CADA CLIENTE ======
return [{ json: {
  empresa: 'Café Exemplo',
  waha_url: 'http://waha:3000',          // endereço do WAHA
  waha_sessao: 'default',                // nome da sessão no WAHA
  whatsapp_dono: '5579999999999@c.us',   // recebe avisos de "falar com atendente"
  horario: { dias: [1,2,3,4,5,6], abre: 8, fecha: 18 }, // 0=domingo
  pausa_humano_horas: 2,                 // depois que alguém da equipe responde, o robô fica quieto
  // ---- SEGURANÇA (obrigatório em produção) ----
  segredo_webhook: '',      // senha do endereço: coloque a mesma no fim da URL do webhook no WAHA (...?segredo=ESTA-SENHA). Vazio = sem trava (só teste)
  numero_da_empresa: '',    // número do WhatsApp DESTA empresa (ex. '5579999999999'). Mensagem que chegar por outro número é ignorada
  fila_url: 'http://localhost:5678/webhook/fila-atendimento-acao', // robô 'Fila do atendente' (vazio = sem fila)
  fila_chave: 'TROQUE-ESTA-CHAVE',       // a mesma chave do ⚙️ CONFIG da fila
  somente_numeros: [],                   // MODO TESTE: ex. ['5579999998888'] => só responde esses números. Vazio [] = responde todos
  teste_no_proprio_numero: false,        // SÓ PARA TESTE: true = o robô responde ao que você escreve na conversa "Você" (consigo mesmo) do WhatsApp da empresa
  // ---- AGENDA (robô 'Agenda: confirmação e lembrete') ----
  agenda_url: '',                        // URL de produção do nó 'Resposta do cliente' da agenda (ex. 'http://localhost:5678/webhook/cajubyte-agenda-resposta'). Vazio = sem agenda
  agenda_chave: 'TROQUE-ESTA-CHAVE',     // a mesma 'chave' do ⚙️ CONFIG da agenda
  boas_vindas: 'Olá! 👋 Você está falando com o atendimento da *Café Exemplo*.',
  fora_horario: 'Estamos fora do horário agora (seg a sáb, 8h às 18h), mas já anotei sua mensagem e respondemos assim que abrirmos. 😉',
  menu: [
    { n: '1', titulo: 'Horário e endereço', resposta: 'Abrimos de seg a sáb, 8h às 18h. Rua Exemplo, 123 – Aracaju. 📍 https://maps.google.com/?q=Aracaju' },
    { n: '2', titulo: 'Cardápio / preços',  resposta: 'Veja nosso cardápio: https://exemplo.com/cardapio' },
    { n: '3', titulo: 'Agendar / reservar', resposta: 'Me diga *dia, horário e nome* que a equipe confirma com você. 📅', avisar_dono: true },
    { n: '4', titulo: 'Falar com uma pessoa', resposta: 'Certo! Já chamei alguém da equipe, é só aguardar um pouquinho. 🙋', avisar_dono: true, fila: true },
  ],
  palavras: [ // respostas automáticas por palavra-chave (sem o cliente usar o menu)
    { chaves: ['pix','pagamento','cartão','cartao'], resposta: 'Aceitamos Pix, cartão e dinheiro. 💳' },
    { chaves: ['entrega','delivery'], resposta: 'Fazemos entrega em Aracaju pelo iFood e pelo nosso WhatsApp. 🛵' },
  ],
}}];"""

LOGICA_ATENDENTE = r"""// Decide o que responder. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json;
// ---- travas de segurança: endereço com senha + número da empresa ----
const _w = $('Mensagem recebida (WAHA)').first().json;
if (cfg.segredo_webhook && String((_w.query || {}).segredo || '') !== String(cfg.segredo_webhook)) return [];
if (cfg.numero_da_empresa) {
  const _meu = String(((_w.body || {}).me || {}).id || '').replace(/\D/g, ''), _esp = String(cfg.numero_da_empresa).replace(/\D/g, '');
  if (!_meu || _meu.slice(-8) !== _esp.slice(-8)) return [];   // sessão de outro número: não responde
}
const b = $('Mensagem recebida (WAHA)').first().json.body || {};
const p = b.payload || {};
const st = $getWorkflowStaticData('global');
st.pausa = st.pausa || {}; st.visto = st.visto || {};
// MODO TESTE no próprio número: mensagem escrita por você na conversa consigo mesmo vira "mensagem de cliente"
const _dg = x => String(x || '').replace(/\D/g, ''); const _eu = [(b.me || {}).id, (b.me || {}).lid].map(_dg).filter(Boolean);
const autoconversa = !!cfg.teste_no_proprio_numero && !!p.fromMe && p.source !== 'api' && _eu.includes(_dg(p.from)) && _eu.includes(_dg(p.to || p.from));
const chat = autoconversa ? (p.to || p.from) : (p.from || '');
const agora = Date.now();
// o WhatsApp novo identifica contatos por um código interno (@lid); o nó anterior descobre o número real
const pn = String(($('Descobrir número').first().json || {}).pn || chat);
const fone = pn.replace(/\D/g, '');

// ignora: grupos, status, mensagens sem texto
if (!chat || chat.endsWith('@g.us') || chat.includes('status@')) return [];

// mensagem enviada pela própria empresa (equipe respondeu pelo celular) => pausa o robô nesse chat
if (p.fromMe && p.source === 'api') return [];   // mensagem enviada pelo próprio robô: ignora
if (p.fromMe && !autoconversa) { st.pausa[p.to || chat] = agora + cfg.pausa_humano_horas * 3600e3;
  return [{ json: { chat: p.to || chat, resposta: '', avisar: false, fila: 'atendido' } }]; }  // equipe respondeu: sai da fila
const teste = (cfg.somente_numeros || []).map(n => String(n).replace(/\D/g, '')).filter(n => n.length >= 8);
if ((cfg.somente_numeros || []).length && !teste.some(n => fone.endsWith(n.slice(-8)))) return [];

const txt = String(p.body || '').trim();
// pode ser resposta ao pedido de confirmação da agenda (1/2/3, sim, cancelar...)? Quem decide é o robô da agenda
const consultar_agenda = !!cfg.agenda_url && /^\s*\*?(1|2|3|sim|ok|confirm\w*|remarc\w*|reagend\w*|cancel\w*|desmarc\w*|n[aã]o (vou|posso|poderei|consigo))\b/i.test(txt);
if ((st.pausa[chat] || 0) > agora) {   // equipe conversando: o robô fica quieto (só a agenda ainda pode responder)
  if (!consultar_agenda) return [];
  return [{ json: { chat, resposta: '', avisar: false, fila: '', pausado: true, consultar_agenda, fone, mensagem: txt, nome: p._data?.notifyName || '' } }];
}
const t = txt.toLowerCase();
const d = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
const aberto = cfg.horario.dias.includes(d.getDay()) && d.getHours() >= cfg.horario.abre && d.getHours() < cfg.horario.fecha;
const menuTxt = cfg.menu.map(m => `*${m.n}* – ${m.titulo}`).join('\n');

let resposta, avisar = false;
const op = cfg.menu.find(m => t === m.n || t === m.titulo.toLowerCase());
const kw = cfg.palavras.find(k => k.chaves.some(c => t.includes(c)));
if (op) { resposta = op.resposta; avisar = !!op.avisar_dono; }
else if (kw) { resposta = kw.resposta; }
else {
  const novo = !st.visto[chat] || agora - st.visto[chat] > 12 * 3600e3;
  resposta = novo ? `${cfg.boas_vindas}\n\nComo posso ajudar? Responda com o número:\n${menuTxt}`
                  : `Não entendi 😅. Responda com o número:\n${menuTxt}`;
}
if (!aberto) { resposta = `${resposta}\n\n_${cfg.fora_horario}_`; }
st.visto[chat] = agora;
const fila = op && op.fila && cfg.fila_url ? 'entrar' : '';
return [{ json: { chat, resposta, avisar, fila, consultar_agenda, nome: p._data?.notifyName || '', fone, mensagem: txt,
  aviso_dono: `🔔 Cliente pediu atendimento (${op ? op.titulo : ''})\nNome: ${p._data?.notifyName || '-'}\nNúmero: wa.me/${fone}\nMensagem: ${txt}` } }];"""

RESPOSTA_FINAL = r"""// Junta a decisão do atendente com a da agenda (se a mensagem era resposta a um pedido de confirmação).
const d = $('Decidir resposta').first().json;
const cfg = $('⚙️ CONFIG').first().json;
const st = $getWorkflowStaticData('global'); st.pausa = st.pausa || {};
const pausar = () => { st.pausa[d.chat] = Date.now() + cfg.pausa_humano_horas * 3600e3; };
let a = {};
if (d.consultar_agenda) { try { a = $('Agenda: é resposta?').first().json || {}; } catch (e) { a = {}; } }
if (a.tratado === true && a.resposta) {
  if (a.pausar) pausar();   // cliente quer remarcar: a equipe assume a conversa
  return [{ json: { ...d, resposta: a.resposta, avisar: !!a.aviso_dono, aviso_dono: a.aviso_dono || '', fila: '', agenda: true } }];
}
if (d.pausado) return [];
if (d.avisar) pausar();
return [{ json: d }];"""

n = [
    note("## 💬 Atendente no WhatsApp\n1. Preencha o nó **⚙️ CONFIG**.\n2. Crie a credencial **WAHA API** (Header Auth → Name `X-Api-Key`, Value = chave do WAHA) e escolha nos nós de envio.\n3. No WAHA, configure o webhook da sessão para a **URL de produção** do nó 'Mensagem recebida' com o evento `message.any`.\n4. Ative o fluxo e teste mandando 'oi' de outro número.\n\nQuando alguém da equipe responde pelo celular, o robô fica quieto naquele chat por 2 h.\n**Modo teste:** coloque números em `somente_numeros` para o robô responder só eles.", [-60, -340], 460, 300),
    node("Mensagem recebida (WAHA)", "n8n-nodes-base.webhook", 2, [0, 0],
         {"httpMethod": "POST", "path": "cajubyte-atendente", "options": {}},
         webhookId=str(uuid.uuid4())),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_ATENDENTE}),
    node("Descobrir número", "n8n-nodes-base.httpRequest", 4.2, [440, 0], {
        "url": "={{ $json.waha_url }}/api/{{ $json.waha_sessao }}/lids/{{ (f => String(f).endsWith('@lid') ? f : 'pn/' + f)(($('Mensagem recebida (WAHA)').first().json.body.payload || {}).from || '') }}",
        "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth", "options": {"timeout": 8000}},
        onError="continueRegularOutput", alwaysOutputData=True),
    node("Decidir resposta", "n8n-nodes-base.code", 2, [660, 0], {"jsCode": LOGICA_ATENDENTE}),
    node("Perguntar à agenda?", "n8n-nodes-base.if", 2, [660, 260], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.consultar_agenda ? true : false }}", "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}}),
    node("Agenda: é resposta?", "n8n-nodes-base.httpRequest", 4.2, [660, 460], {
        "method": "POST", "url": "={{ $('⚙️ CONFIG').first().json.agenda_url }}",
        "sendBody": True, "specifyBody": "json",
        "jsonBody": "={{ JSON.stringify({ chave: $('⚙️ CONFIG').first().json.agenda_chave, fone: $json.fone, texto: $json.mensagem, chat: $json.chat }) }}",
        "options": {"timeout": 20000}}, onError="continueRegularOutput", alwaysOutputData=True),
    node("Resposta final", "n8n-nodes-base.code", 2, [880, 260], {"jsCode": RESPOSTA_FINAL}),
    node("Responder agora?", "n8n-nodes-base.if", 2, [1340, -80], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.resposta && !$json.fila ? true : false }}", "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}}),
    waha_send("Responder cliente", [1560, -120], "$json.chat", "$json.resposta"),
    node("Fila?", "n8n-nodes-base.if", 2, [1340, -300], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.fila ? true : false }}", "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}}),
    node("Fila: entrar/sair", "n8n-nodes-base.httpRequest", 4.2, [1560, -320], {
        "method": "POST", "url": "={{ $('⚙️ CONFIG').first().json.fila_url }}",
        "sendBody": True, "specifyBody": "json",
        "jsonBody": "={{ JSON.stringify({ chave: $('⚙️ CONFIG').first().json.fila_chave, acao: $json.fila, chat: $json.chat, nome: $json.nome, fone: $json.fone, mensagem: $json.mensagem, por: 'celular' }) }}",
        "options": {"timeout": 8000}}, onError="continueRegularOutput", alwaysOutputData=True),
    node("Entrou na fila?", "n8n-nodes-base.if", 2, [1780, -320], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $('Resposta final').first().json.fila }}", "rightValue": "entrar",
                                       "operator": {"type": "string", "operation": "equals"}}],
                       "combinator": "and"}, "options": {}}),
    waha_send("Responder com posição na fila", [2000, -340], "$('Resposta final').first().json.chat",
              "$('Resposta final').first().json.resposta + ($json.texto_posicao ? '\\n\\n' + $json.texto_posicao : '')"),
    node("Avisar o dono?", "n8n-nodes-base.if", 2, [1340, 120], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.avisar }}", "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}}),
    waha_send("Aviso para o dono", [1560, 100], "$('⚙️ CONFIG').first().json.whatsapp_dono", "$('Resposta final').first().json.aviso_dono"),
]
save("atendente-whatsapp.json", wf("Cajubyte – Atendente WhatsApp (MODELO)", n, [
    ("Mensagem recebida (WAHA)", "⚙️ CONFIG"), ("⚙️ CONFIG", "Descobrir número"), ("Descobrir número", "Decidir resposta"),
    ("Decidir resposta", "Perguntar à agenda?"), ("Perguntar à agenda?", "Agenda: é resposta?", 0), ("Perguntar à agenda?", "Resposta final", 1),
    ("Agenda: é resposta?", "Resposta final"),
    ("Resposta final", "Responder agora?"), ("Responder agora?", "Responder cliente", 0), ("Resposta final", "Avisar o dono?"),
    ("Resposta final", "Fila?"), ("Fila?", "Fila: entrar/sair", 0), ("Fila: entrar/sair", "Entrou na fila?"),
    ("Entrou na fila?", "Responder com posição na fila", 0),
    ("Avisar o dono?", "Aviso para o dono", 0)]))

# ---------------------------------------------------------------- 1b) AGENDA: CONFIRMAÇÃO EM 2 ETAPAS + LEMBRETE
# Um robô só, com duas entradas:
#   (a) "A cada 15 min": pergunta (10h), último aviso/lembrete (18h), cancela quem não respondeu (20h) — horários no ⚙️ CONFIG
#   (b) "Resposta do cliente": o ATENDENTE manda para cá as respostas 1/2/3; aqui a planilha é atualizada
CONFIG_LEMBRETE = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  empresa: 'Café Exemplo',
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  whatsapp_dono: '5579999999999@c.us',      // recebe: remarcações, cancelamentos e o resumo do dia
  planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA', // trecho entre /d/ e /edit no link
  aba: 'Agenda',  // colunas: data (dd/mm/aaaa) | hora | nome | whatsapp | servico | status
                  // o robô cria sozinho as colunas: perguntado_em | respondido_em | lembrete_em | obs
  chave: 'TROQUE-ESTA-CHAVE',  // senha entre o atendente e a agenda: a MESMA em agenda_chave no ⚙️ CONFIG do atendente (mín. 16 letras/números)
  // ---- HORÁRIOS (pode usar meia hora: 18.5 = 18h30) ----
  dias_antes: 1,       // com quantos dias de antecedência pedir a confirmação (1 = na véspera)
  hora_pergunta: 10,   // ETAPA 1: pergunta "confirmar, remarcar ou cancelar?"
  hora_lembrete: 18,   // ETAPA 3: lembrete conforme a escolha (ex.: 18 ou 20)
  hora_prazo: 20,      // ETAPA 2: quem não respondeu até aqui tem o horário CANCELADO (e recebe convite para remarcar)
  somente_numeros: [], // MODO TESTE: ex. ['5579999998888'] => só fala com esses números. Vazio [] = todos da planilha
  avisar_dono: { confirmou: false, remarcar: true, cancelou: true, sem_resposta: true, resumo: true },
  // ---- VISUAL DAS MENSAGENS (deixe '' para não mostrar a linha) ----
  assistente: 'a assistente digital',   // "Sou {assistente} da Café Exemplo". '' = não se apresenta
  endereco: 'Rua Exemplo, 123 – Centro – Aracaju/SE',
  telefone: '(79) 99999-9999',
  orientacoes: 'Pedimos que chegue com *10 minutos de antecedência*.',   // dicas: estacionamento, documento, preparo...
  rodape: 'Café Exemplo • atendimento com carinho 💛',
  // ---- TEXTOS. Pode usar: {nome} {nome_completo} {data} {hora} {servico} {empresa} {quando} {prazo}
  //      e os blocos prontos: {apresentacao} {linha_servico} {bloco_local} {bloco_orientacoes} {opcoes} {rodape}
  textos: {
    pergunta: '*[{empresa}] Confirmação de horário*\n\nOlá, {nome}! 😊\n{apresentacao}Seu horário está chegando:\n\n📅 *Data:* {quando}, {data}\n🕒 *Horário:* {hora}{linha_servico}\n{bloco_local}{bloco_orientacoes}\nPor favor, confirme respondendo com o *número*:\n\n{opcoes}\n\n_Se não tivermos resposta até as {prazo}, o horário será liberado._\n\n_{rodape}_',
    ultimo_aviso: '*[{empresa}] Falta só você confirmar* 🙏\n\n{nome}, ainda não recebemos sua resposta sobre:\n\n📅 *Data:* {quando}, {data}\n🕒 *Horário:* {hora}{linha_servico}\n\nResponda com o *número*:\n\n{opcoes}\n\n⚠️ *Importante:* sem resposta até as *{prazo}*, o horário será liberado para outra pessoa.',
    sem_resposta: '*[{empresa}] Horário liberado*\n\nOi, {nome}. Como não tivemos sua confirmação, liberamos o horário de {quando} ({data}) às {hora}. 😕\n\nSe quiser remarcar, é só responder *2*.',
    resp_confirmado: '✅ *Presença confirmada!*\n\nObrigado, {nome}! Te esperamos:\n\n📅 *Data:* {quando}, {data}\n🕒 *Horário:* {hora}{linha_servico}\n{bloco_local}{bloco_orientacoes}\nQualquer imprevisto, é só avisar por aqui. 💙',
    resp_remarcar: '🔁 *Pedido de remarcação recebido*\n\nCombinado, {nome}! Alguém da nossa equipe vai falar com você *por aqui* para escolher o novo horário. 😉',
    resp_cancelado: '❌ *Horário cancelado*\n\nTudo bem, {nome}. Cancelamos seu horário de {quando} ({data}) às {hora}.\n\nQuando quiser marcar de novo, é só chamar aqui. 😉',
    resp_remarcar_depois: '🔁 *Pedido de remarcação recebido*\n\nCerto, {nome}! Como o horário já tinha sido liberado, a equipe vai falar com você por aqui para combinar um novo. 😉',
    lembrete_confirmado: '*[{empresa}] Lembrete do seu horário* ⏰\n\nOlá, {nome}! Passando para lembrar:\n\n📅 *Data:* {quando}, {data}\n🕒 *Horário:* {hora}{linha_servico}\n{bloco_local}{bloco_orientacoes}\nSe surgir algum imprevisto, avise por aqui. Até lá! 💙\n\n_{rodape}_',
    lembrete_remarcar: '🔁 Oi, {nome}! Ainda vamos combinar seu novo horário – a equipe fala com você em breve. 😉',
    lembrete_cancelado: '',  // vazio = não manda nada para quem cancelou
  },
}}];"""

AGENDA_UTIL = r"""// ---- ajudantes (iguais nos nós da agenda; não precisa mexer) ----
const _sem = s => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
const _dig = s => String(s ?? '').replace(/\D/g, '');
const _sp = ms => new Date(new Date(ms).toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
const _diaNum = d => d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate();
const _dataNum = s => { s = String(s ?? '').trim();   // 10/12/2026, 10/12/26, 2026-12-10 -> 20261210 (0 = inválida)
  let m = s.match(/^(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{2,4})/); if (m) { let a = +m[3]; if (a < 100) a += 2000; return a * 10000 + +m[2] * 100 + +m[1]; }
  m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/); return m ? +m[1] * 10000 + +m[2] * 100 + +m[3] : 0; };
const _numData = n => `${String(n % 100).padStart(2, '0')}/${String(Math.floor(n / 100) % 100).padStart(2, '0')}/${Math.floor(n / 10000)}`;
const _hora = s => { const m = String(s ?? '').match(/(\d{1,2})\s*[:hH]\s*(\d{2})?/); return m ? `${m[1].padStart(2, '0')}:${m[2] || '00'}` : String(s ?? '').trim(); };
const _hTxt = h => { h = Number(h); const hh = Math.floor(h), mm = Math.round((h - hh) * 60); return mm ? `${hh}h${String(mm).padStart(2, '0')}` : `${hh}h`; };
const _encher = (modelo, v) => String(modelo || '').replace(/\{(\w+)\}/g, (x, k) => v[k] ?? x);
const _numero = s => { const f = _dig(s); return f.length < 10 ? '' : (f.startsWith('55') && f.length >= 12 ? f : '55' + f); };
const _status = s => { const t = _sem(s);   // texto livre da planilha -> situação
  if (!t || ['agendado', 'pendente', 'novo', 'marcado'].includes(t)) return 'novo';
  if (t.includes('sem resposta')) return 'sem_resposta'; if (t.startsWith('aguard')) return 'aguardando';
  if (t.startsWith('confirm')) return 'confirmado'; if (t.startsWith('remarc') || t.startsWith('reagend')) return 'remarcar';
  if (t.startsWith('cancel') || t.startsWith('desmarc')) return 'cancelado'; if (t.startsWith('erro')) return 'erro';
  return 'outro'; };   // atendido, faltou, concluído...: o robô não mexe
const _quando = (alvo, hoje) => { const dd = Math.round((Date.UTC(Math.floor(alvo / 1e4), Math.floor(alvo / 100) % 100 - 1, alvo % 100) - Date.UTC(Math.floor(hoje / 1e4), Math.floor(hoje / 100) % 100 - 1, hoje % 100)) / 864e5);
  return dd === 0 ? 'hoje' : dd === 1 ? 'amanhã' : `no dia ${_numData(alvo).slice(0, 5)}`; };
const _vars = (r, cfg, hojeN) => { const dn = _dataNum(r.data); const nc = String(r.nome || '').trim();
  return { nome: nc.split(/\s+/)[0] || 'tudo bem', nome_completo: nc, data: _numData(dn), hora: _hora(r.hora), servico: String(r.servico || '').trim(),
           servico_tr: String(r.servico || '').trim() ? ' – ' + String(r.servico).trim() : '',
           linha_servico: String(r.servico || '').trim() ? '\n💼 *Serviço:* ' + String(r.servico).trim() : '',
           apresentacao: cfg.assistente ? `Sou ${cfg.assistente} da *${cfg.empresa}*.\n` : '',
           bloco_local: (cfg.endereco || cfg.telefone) ? `\n📍 *Local do atendimento*\n${cfg.empresa}${cfg.endereco ? '\n' + cfg.endereco : ''}${cfg.telefone ? '\n📞 ' + cfg.telefone : ''}\n` : '',
           bloco_orientacoes: cfg.orientacoes ? `\n${cfg.orientacoes}\n` : '',
           rodape: cfg.rodape || cfg.empresa,
           opcoes: '*1* – ✅ *_Confirmar presença_*\n*2* – 🔁 *_Remarcar_*\n*3* – ❌ *_Cancelar_*',
           empresa: cfg.empresa, quando: _quando(dn, hojeN), prazo: _hTxt(cfg.hora_prazo) }; };
"""

JANELA_AGENDA = AGENDA_UTIL + r"""
// Só trabalha perto dos horários do ⚙️ CONFIG (economiza leituras da planilha).
if ($('Resposta do cliente').isExecuted) return [];       // esta execução veio do atendente
const cfg = $('⚙️ CONFIG').first().json;
const gat = $('A cada 15 min').first().json || {};
const agora = (gat.body && gat.body.agora) ? Date.parse(gat.body.agora) : Date.now();   // 'agora' só existe na homologação
const d = _sp(agora); const h = d.getHours() + d.getMinutes() / 60;
const ini = Number(cfg.hora_pergunta), fim = Math.max(Number(cfg.hora_prazo), Number(cfg.hora_lembrete)) + 1;
if (!(h >= ini && h < fim)) return [];
if (!cfg.planilha_id || String(cfg.planilha_id).startsWith('COLE_AQUI')) throw new Error('Preencha planilha_id no ⚙️ CONFIG');
return [{ json: { agora, esquecer: !!(gat.body && gat.body.esquecer) } }];   // 'esquecer' só existe na homologação"""

DECIDIR_AGENDA = AGENDA_UTIL + r"""
// Decide, linha por linha, o que fazer AGORA. Não precisa mexer aqui (horários e textos ficam no ⚙️ CONFIG).
const cfg = $('⚙️ CONFIG').first().json; const T = cfg.textos || {};
const agora = $('Na janela?').first().json.agora;
const d = _sp(agora); const h = d.getHours() + d.getMinutes() / 60; const hojeN = _diaNum(d);
const a = new Date(d); a.setDate(a.getDate() + Number(cfg.dias_antes ?? 1)); const alvoN = _diaNum(a);
const st = $getWorkflowStaticData('global'); st.feito = st.feito || {};
if ($('Na janela?').first().json.esquecer) st.feito = {};   // só na homologação: começa o teste do zero
for (const k of Object.keys(st.feito)) if (Math.abs(agora - st.feito[k]) > 5 * 864e5) delete st.feito[k];   // memória de 5 dias
const teste = (cfg.somente_numeros || []).map(_dig).filter(n => n.length >= 8).map(n => n.slice(-8));
const HP = Number(cfg.hora_pergunta), HL = Number(cfg.hora_lembrete), HZ = Number(cfg.hora_prazo);

const acoes = [], pend = {}, perguntados = [], liberados = [];
const resumo = { confirmado: [], remarcar: [], cancelado: [], aguardando: [], sem_resposta: [], erro: [], novo: [] };
for (const it of $input.all()) {
  const r = it.json; const dn = _dataNum(r.data); const num = _numero(r.whatsapp);
  if (!dn || !num || !r.row_number) continue;
  const f8 = num.slice(-8);
  if (teste.length && !teste.includes(f8)) continue;            // modo teste: ignora os outros números
  let s = _status(r.status);
  const v = _vars(r, cfg, hojeN); const key = `${dn}|${v.hora}|${f8}`;
  const base = { row_number: r.row_number, key, numero: num, v };
  const msg = tipo => acoes.push({ ...base, tipo, texto: _encher(T[tipo], v) });
  if (dn === alvoN) {
    if (s === 'novo' && h >= HP && h < HZ && !st.feito['p|' + key]) {
      msg('pergunta'); s = 'aguardando'; perguntados.push(v);
    } else if (s === 'aguardando' && h >= HZ && !st.feito['c|' + key] && (st.feito['p|' + key] || String(r.perguntado_em || '').trim())) {
      msg('sem_resposta'); s = 'sem_resposta'; liberados.push(v);
    } else if (s === 'aguardando' && h >= HL && h < HZ && T.ultimo_aviso && !st.feito['u|' + key] && agora - (st.feito['p|' + key] || 0) > 3600e3) {
      msg('ultimo_aviso');
    } else if (['confirmado', 'remarcar', 'cancelado'].includes(s) && h >= HL && T['lembrete_' + s]
               && !st.feito['l|' + key] && !String(r.lembrete_em || '').trim()) {
      acoes.push({ ...base, tipo: 'lembrete', texto: _encher(T['lembrete_' + s], v) });
    }
    if (resumo[s]) resumo[s].push(v);
  }
  // índice rápido para o atendente: quem pode estar respondendo à agenda (aguardando ou liberado sem resposta)
  if ((s === 'aguardando' || s === 'sem_resposta') && dn >= hojeN) pend[f8] = Math.max(pend[f8] || 0, dn);
}
st.pend = pend; st.indice_em = agora;

const ad = cfg.avisar_dono || {}; const lista = arr => arr.map(v => `• ${v.hora} – ${v.nome_completo}${v.servico ? ' (' + v.servico + ')' : ''}`).join('\n');
const dono = texto => acoes.push({ tipo: 'dono', chat: cfg.whatsapp_dono, texto, key: '', v: {} });
const quando = _quando(alvoN, hojeN);
if (perguntados.length && ad.resumo) dono(`📅 Agenda de ${quando} (${_numData(alvoN)}): pedi confirmação a ${perguntados.length} cliente(s).\n${lista(perguntados)}`);
if (liberados.length && ad.sem_resposta) dono(`⌛ Sem resposta até as ${_hTxt(HZ)} – horários LIBERADOS (${_numData(alvoN)}):\n${lista(liberados)}`);
if (h >= HL && ad.resumo && !st.feito['r|' + alvoN] && Object.values(resumo).some(x => x.length)) {
  st.feito['r|' + alvoN] = agora;
  const partes = [['✅ Confirmados', resumo.confirmado], ['🔁 Remarcar (falar com o cliente)', resumo.remarcar], ['❌ Cancelados', resumo.cancelado],
                  ['⏳ Ainda sem resposta (prazo ' + _hTxt(HZ) + ')', resumo.aguardando], ['⌛ Liberados sem resposta', resumo.sem_resposta],
                  ['⚠️ Mensagem não enviada (ver coluna obs)', resumo.erro], ['❔ Sem pergunta (status vazio)', resumo.novo]]
    .filter(p => p[1].length).map(p => `*${p[0]}:* ${p[1].length}\n${lista(p[1])}`);
  dono(`📋 Resumo da agenda de ${quando} (${_numData(alvoN)}):\n\n${partes.join('\n\n')}`);
}
return acoes.map(j => ({ json: j }));"""

MONTAR_ENVIO_AGENDA = r"""// Escolhe o endereço certo no WhatsApp de cada pessoa. Não precisa mexer aqui.
const _dig = s => String(s ?? '').replace(/\D/g, '');
const me = $('Quem sou eu').first().json.me || {};
const conf = $input.all();
return $('Decidir etapas').all().map((a, i) => {
  const j = a.json; const c = (conf[i] || {}).json || {};
  const semWhats = !j.chat && c.numberExists === false;
  let chat = j.chat || (semWhats ? '' : (c.chatId || j.numero + '@c.us'));
  if (chat && me.lid && _dig(chat) === _dig(me.id)) chat = me.lid;   // para o PRÓPRIO número o WhatsApp exige o código @lid
  return { json: { ...j, chat, sem_whatsapp: semWhats } };
});"""

REGISTRAR_AGENDA = r"""// Anota na planilha o que foi feito (e lembra, para nunca mandar duas vezes). Não precisa mexer aqui.
const st = $getWorkflowStaticData('global'); st.feito = st.feito || {};
const agora = $('Na janela?').first().json.agora;
const d = new Date(new Date(agora).toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
const p2 = n => String(n).padStart(2, '0');
const carimbo = `${p2(d.getDate())}/${p2(d.getMonth() + 1)} ${p2(d.getHours())}:${p2(d.getMinutes())}`;
const env = $input.all(); const out = [];
const letra = { pergunta: 'p', sem_resposta: 'c', ultimo_aviso: 'u', lembrete: 'l' };
$('Montar envio').all().forEach((a, i) => {
  const j = a.json; if (j.tipo === 'dono') return;
  const e = (env[i] || {}).json || {}; const ok = !j.sem_whatsapp && !!j.chat && !e.error;
  st.feito[letra[j.tipo] + '|' + j.key] = agora;
  const falha = j.sem_whatsapp ? 'número sem WhatsApp' : `falha ao enviar ${carimbo}`;
  const row = { row_number: j.row_number };
  if (j.tipo === 'pergunta') Object.assign(row, ok ? { status: 'aguardando resposta', perguntado_em: carimbo, respondido_em: '', lembrete_em: '', obs: '' }
                                                  : { status: 'erro no envio', obs: falha });
  if (j.tipo === 'sem_resposta') Object.assign(row, { status: 'cancelado sem resposta', obs: ok ? `liberado ${carimbo}` : `liberado ${carimbo} (aviso: ${falha})` });
  if (j.tipo === 'ultimo_aviso') Object.assign(row, { obs: ok ? `último aviso ${carimbo}` : `último aviso: ${falha}` });
  if (j.tipo === 'lembrete') Object.assign(row, { lembrete_em: ok ? carimbo : falha });
  out.push({ json: row });
});
return out;"""

E_RESPOSTA_AGENDA = AGENDA_UTIL + r"""
// Chegou uma mensagem pelo atendente: é resposta a um pedido de confirmação? (rápido: não lê a planilha à toa)
if (!$('Resposta do cliente').isExecuted) return [];       // esta execução é a rotina de 15 em 15 min
const cfg = $('⚙️ CONFIG').first().json;
const b = $('Resposta do cliente').first().json.body || {};
const nao = motivo => [{ json: { tratar: false, motivo } }];
const chave = String(cfg.chave || '');
if (chave.length < 16 || chave.startsWith('TROQUE') || String(b.chave || '') !== chave) return nao('chave');
const fone = _dig(b.fone); const f8 = fone.slice(-8);
if (f8.length < 8) return nao('numero');
const teste = (cfg.somente_numeros || []).map(_dig).filter(n => n.length >= 8).map(n => n.slice(-8));
if (teste.length && !teste.includes(f8)) return nao('modo teste');
const t = _sem(b.texto).replace(/[*_.!,;:)(-]+/g, ' ').trim();
const p1 = t.split(/\s+/)[0] || '';
let escolha = '';
if (['1', 'sim', 'confirmo', 'confirmar', 'confirmado', 'confirma', 'ok'].includes(p1) || /^(pode confirmar|vou sim|estarei)/.test(t)) escolha = 'confirmar';
else if (['2', 'remarcar', 'remarca', 'remarco', 'reagendar', 'reagenda', 'mudar', 'trocar'].includes(p1)) escolha = 'remarcar';
else if (['3', 'cancelar', 'cancela', 'cancelo', 'cancelado', 'desmarcar', 'desmarca'].includes(p1) || /^nao (vou|posso|poderei|consigo)/.test(t)) escolha = 'cancelar';
if (!escolha) return nao('texto');
const st = $getWorkflowStaticData('global');
const hojeN = _diaNum(_sp(Date.now()));
if (st.indice_em && !((st.pend || {})[f8] >= hojeN)) return nao('sem pedido');   // ninguém com esse número aguardando
return [{ json: { tratar: true, escolha, f8, fone, chat: b.chat || '' } }];"""

APLICAR_RESPOSTA_AGENDA = AGENDA_UTIL + r"""
// Aplica a escolha do cliente nas linhas dele que estão aguardando resposta. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const T = cfg.textos || {}; const ad = cfg.avisar_dono || {};
const q = $('É resposta da agenda?').first().json;
const agora = Date.now(); const d = _sp(agora); const hojeN = _diaNum(d);
const p2 = n => String(n).padStart(2, '0');
const carimbo = `${p2(d.getDate())}/${p2(d.getMonth() + 1)} ${p2(d.getHours())}:${p2(d.getMinutes())}`;
const linhas = $input.all().map(i => i.json).filter(r => r.row_number && _numero(r.whatsapp).slice(-8) === q.f8 && _dataNum(r.data) >= hojeN
  && ['aguardando', 'sem_resposta'].includes(_status(r.status)))
  .sort((x, y) => _dataNum(x.data) - _dataNum(y.data) || _hora(x.hora).localeCompare(_hora(y.hora)));
if (!linhas.length) return [{ json: { _tratado: false } }];
// responde sobre o horário mais próximo; se houver outros no mesmo dia, entram juntos
const dia = _dataNum(linhas[0].data); const alvo = linhas.filter(r => _dataNum(r.data) === dia);
const sit = _status(alvo[0].status);
const v = _vars(alvo[0], cfg, hojeN); v.hora = alvo.map(r => _hora(r.hora)).join(' e ');
const servs = [...new Set(alvo.map(r => String(r.servico || '').trim()).filter(Boolean))]; v.servico = servs.join(' + ');
let novo, resposta, aviso = '', pausar = false;
const quem = `${v.nome_completo} (wa.me/${q.fone})`, oque = `${v.data} às ${v.hora}${v.servico ? ' – ' + v.servico : ''}`;
if (sit === 'aguardando') {
  if (q.escolha === 'confirmar') { novo = 'confirmado'; resposta = T.resp_confirmado; if (ad.confirmou) aviso = `✅ *Confirmou:* ${quem}\n${oque}`; }
  if (q.escolha === 'remarcar') { novo = 'remarcar'; resposta = T.resp_remarcar; pausar = true; if (ad.remarcar) aviso = `🔁 *Quer REMARCAR:* ${quem}\nHorário atual: ${oque}\n👉 Combine o novo horário com o cliente e atualize a planilha.`; }
  if (q.escolha === 'cancelar') { novo = 'cancelado'; resposta = T.resp_cancelado; if (ad.cancelou) aviso = `❌ *Cancelou:* ${quem}\n${oque} – horário livre.`; }
} else {   // horário já liberado por falta de resposta
  if (q.escolha === 'cancelar') { novo = ''; resposta = T.resp_cancelado; }
  else { novo = 'remarcar'; resposta = T.resp_remarcar_depois; pausar = true;
         if (ad.remarcar) aviso = `🔁 *Quer REMARCAR* (respondeu depois do prazo; o horário já tinha sido liberado): ${quem}\nEra: ${oque}`; }
}
const _resposta = _encher(resposta, v), _aviso = aviso;
return alvo.map(r => ({ json: { row_number: r.row_number, ...(novo ? { status: novo } : {}), respondido_em: `${carimbo} (${q.escolha})`,
  _tratado: true, _resposta, _aviso, _pausar: pausar } }));"""

AGENDA_IF = lambda nome, pos, expr: node(nome, "n8n-nodes-base.if", 2, pos, {
    "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                   "conditions": [{"leftValue": expr, "rightValue": True,
                                   "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                   "combinator": "and"}, "options": {}})

def planilha_ler(nome, pos, **extra):
    return node(nome, "n8n-nodes-base.googleSheets", 4.5, pos, {
        "authentication": "serviceAccount",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $('⚙️ CONFIG').first().json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $('⚙️ CONFIG').first().json.aba }}"}, "options": {}}, **extra)

def planilha_gravar(nome, pos, extra):
    return node(nome, "n8n-nodes-base.googleSheets", 4.5, pos, {
        "operation": "update", "authentication": "serviceAccount",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $('⚙️ CONFIG').first().json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $('⚙️ CONFIG').first().json.aba }}"},
        "columns": {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": ["row_number"], "schema": []},
        "options": {"cellFormat": "RAW", "handlingExtraData": extra}}, onError="continueRegularOutput", alwaysOutputData=True)

n = [
    note("## 📅 Agenda: confirmação em 2 etapas + lembrete\n"
         "**10h** (véspera): pergunta ao cliente *1 confirmo / 2 remarcar / 3 cancelar*.\n"
         "**18h**: lembrete conforme a escolha (e último aviso para quem não respondeu).\n"
         "**20h**: quem não respondeu tem o horário **cancelado** e recebe convite para remarcar.\n"
         "As respostas chegam pelo **Atendente** (ele chama 'Resposta do cliente') e a **planilha é atualizada** sozinha.\n"
         "Horários e textos: ⚙️ CONFIG. Planilha modelo: `modelos/agenda-modelo.csv`.\n"
         "Credenciais: **Google Cajubyte** (3 nós de planilha) e **WAHA API**.\n"
         "No atendente: `agenda_url` = URL de produção de 'Resposta do cliente' e `agenda_chave` = `chave` daqui.", [-80, -420], 620, 330),
    node("A cada 15 min", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0],
         {"rule": {"interval": [{"field": "cronExpression", "expression": "*/15 * * * *"}]}}),
    node("Resposta do cliente", "n8n-nodes-base.webhook", 2, [0, 420],
         {"httpMethod": "POST", "path": "cajubyte-agenda-resposta", "responseMode": "responseNode", "options": {}},
         webhookId=str(uuid.uuid4())),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 200], {"jsCode": CONFIG_LEMBRETE}),
    # ---- (a) rotina de 15 em 15 min
    node("Na janela?", "n8n-nodes-base.code", 2, [440, 0], {"jsCode": JANELA_AGENDA}),
    node("Quem sou eu", "n8n-nodes-base.httpRequest", 4.2, [660, 0], {
        "url": "={{ $('⚙️ CONFIG').first().json.waha_url }}/api/sessions/{{ $('⚙️ CONFIG').first().json.waha_sessao }}",
        "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth", "options": {"timeout": 10000}},
        onError="continueRegularOutput", alwaysOutputData=True),
    planilha_ler("Ler planilha", [880, 0]),
    node("Decidir etapas", "n8n-nodes-base.code", 2, [1100, 0], {"jsCode": DECIDIR_AGENDA}),
    node("Conferir número", "n8n-nodes-base.httpRequest", 4.2, [1320, 0], {
        "url": "={{ $('⚙️ CONFIG').first().json.waha_url }}/api/contacts/check-exists",
        "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth",
        "sendQuery": True, "queryParameters": {"parameters": [
            {"name": "phone", "value": "={{ $json.numero || String($json.chat || '').replace(/\\D/g, '') }}"},
            {"name": "session", "value": "={{ $('⚙️ CONFIG').first().json.waha_sessao }}"}]},
        "options": {"timeout": 10000}}, onError="continueRegularOutput", alwaysOutputData=True),
    node("Montar envio", "n8n-nodes-base.code", 2, [1540, 0], {"jsCode": MONTAR_ENVIO_AGENDA}),
    waha_send("Enviar WhatsApp", [1760, 0], "$json.chat", "$json.texto"),
    node("Registrar", "n8n-nodes-base.code", 2, [1980, 0], {"jsCode": REGISTRAR_AGENDA}),
    planilha_gravar("Atualizar planilha", [2200, 0], "insertInNewColumn"),
    # ---- (b) resposta do cliente (vem do atendente)
    node("É resposta da agenda?", "n8n-nodes-base.code", 2, [440, 420], {"jsCode": E_RESPOSTA_AGENDA}),
    AGENDA_IF("Tratar?", [660, 420], "={{ $json.tratar }}"),
    planilha_ler("Ler planilha (resposta)", [880, 340], onError="continueRegularOutput", alwaysOutputData=True),
    node("Aplicar resposta", "n8n-nodes-base.code", 2, [1100, 340], {"jsCode": APLICAR_RESPOSTA_AGENDA}),
    AGENDA_IF("Achou o horário?", [1320, 340], "={{ $json._tratado }}"),
    planilha_gravar("Gravar resposta", [1540, 260], "ignoreIt"),
    node("Responder: tratado", "n8n-nodes-base.respondToWebhook", 1.1, [1760, 260], {
        "respondWith": "json", "options": {},
        "responseBody": "={{ JSON.stringify({ tratado: true, resposta: $('Aplicar resposta').first().json._resposta, "
                        "aviso_dono: $('Aplicar resposta').first().json._aviso + ($('Gravar resposta').first().json.error ? '\\n⚠️ Não consegui gravar na planilha – atualize à mão.' : ''), "
                        "pausar: $('Aplicar resposta').first().json._pausar }) }}"}),
    node("Responder: não é da agenda", "n8n-nodes-base.respondToWebhook", 1.1, [1540, 520], {
        "respondWith": "json", "options": {}, "responseBody": "={{ JSON.stringify({ tratado: false }) }}"}),
]
save("lembrete-agenda.json", wf("Cajubyte – Agenda: confirmação e lembrete (MODELO)", n, [
    ("A cada 15 min", "⚙️ CONFIG"), ("Resposta do cliente", "⚙️ CONFIG"),
    ("⚙️ CONFIG", "Na janela?"), ("Na janela?", "Quem sou eu"), ("Quem sou eu", "Ler planilha"), ("Ler planilha", "Decidir etapas"),
    ("Decidir etapas", "Conferir número"), ("Conferir número", "Montar envio"), ("Montar envio", "Enviar WhatsApp"),
    ("Enviar WhatsApp", "Registrar"), ("Registrar", "Atualizar planilha"),
    ("⚙️ CONFIG", "É resposta da agenda?"), ("É resposta da agenda?", "Tratar?"),
    ("Tratar?", "Ler planilha (resposta)", 0), ("Tratar?", "Responder: não é da agenda", 1),
    ("Ler planilha (resposta)", "Aplicar resposta"), ("Aplicar resposta", "Achou o horário?"),
    ("Achou o horário?", "Gravar resposta", 0), ("Achou o horário?", "Responder: não é da agenda", 1),
    ("Gravar resposta", "Responder: tratado")]))

# ---------------------------------------------------------------- 2) COBRANÇA
CONFIG_COBRANCA = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  empresa: 'Loja Exemplo',
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  whatsapp_dono: '5579999999999@c.us',
  planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA',
  aba: 'Cobrancas',  // colunas: cliente | whatsapp | descricao | valor | vencimento (dd/mm/aaaa) | pago (SIM/NÃO) | link_pagamento
  pix: 'contato@lojaexemplo.com.br',
  mensagens: {
    '-3': 'Olá, {cliente}! 😊 Lembrete amigável: {descricao} no valor de R$ {valor} vence em {vencimento}.\nPix: {pix} {link}',
    '0':  'Olá, {cliente}! Hoje ({vencimento}) é o vencimento de {descricao} – R$ {valor}.\nPix: {pix} {link}\nSe já pagou, desconsidere. 🙏',
    '3':  'Olá, {cliente}. Não identificamos o pagamento de {descricao} (R$ {valor}), vencido em {vencimento}. Aconteceu algo? Podemos ajudar a resolver. 🤝\nPix: {pix} {link}',
    '7':  'Olá, {cliente}. {descricao} (R$ {valor}) está em aberto desde {vencimento}. Por favor, entre em contato para combinarmos o pagamento.',
  },
}}];"""

FILTRO_COBRANCA = r"""// Calcula quantos dias faltam/passaram e escolhe a mensagem certa.
const cfg = $('⚙️ CONFIG').first().json;
const hoje = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' })); hoje.setHours(0,0,0,0);
const out = [];
for (const it of $input.all()) {
  const r = it.json;
  if (/^s/i.test(String(r.pago || ''))) continue;           // já pago
  const [dd, mm, aa] = String(r.vencimento || '').split('/').map(Number);
  if (!dd || !mm || !aa) continue;
  const venc = new Date(aa, mm - 1, dd);
  const dias = Math.round((hoje - venc) / 864e5);           // negativo = falta, positivo = atrasado
  const modelo = cfg.mensagens[String(dias)];
  if (!modelo) continue;
  const fone = String(r.whatsapp || '').replace(/\D/g, '');
  if (fone.length < 10) continue;
  // a planilha pode entregar número (320.5) ou texto ("320,50" / "1.320,50")
  const num = typeof r.valor === 'number' ? r.valor : Number(String(r.valor).replace(/[^\d,.-]/g, '').replace(/\.(?=\d{3}(\D|$))/g, '').replace(',', '.'));
  if (!num) continue;
  const valor = num.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const texto = modelo.replace('{cliente}', r.cliente).replace('{descricao}', r.descricao || 'sua parcela')
    .replace('{valor}', valor).replace('{vencimento}', r.vencimento).replace('{pix}', cfg.pix)
    .replace('{link}', r.link_pagamento ? `\nLink: ${r.link_pagamento}` : '');
  out.push({ json: { chat: (fone.startsWith('55') ? fone : '55' + fone) + '@c.us', texto, cliente: r.cliente, valor, dias } });
}
return out;"""

RESUMO_COBRANCA = r"""const itens = $('Escolher quem cobrar hoje').all();
const fmt = i => `• ${i.json.cliente} – R$ ${i.json.valor} (${i.json.dias < 0 ? 'vence em ' + (-i.json.dias) + ' dias' : i.json.dias === 0 ? 'vence hoje' : i.json.dias + ' dias de atraso'})`;
return [{ json: { texto: `💰 Cobranças enviadas hoje (${itens.length}):\n${itens.map(fmt).join('\n')}\n\nLembre de marcar *pago = SIM* na planilha quando receber.` } }];"""

n = [
    note("## 💰 Cobrança no automático\nTodo dia às 9h (seg–sáb) lê a planilha de cobranças e manda lembrete 3 dias antes, no dia, 3 e 7 dias depois do vencimento. Quem tem **pago = SIM** não recebe nada.\nNo fim manda um resumo para o dono.\n\nPlanilha modelo: `modelos/cobrancas-modelo.csv`.\nCredenciais: **Google Sheets** e **WAHA API**.\n⚠️ Mensagens educadas: cobrança abusiva é proibida (CDC art. 42).", [-60, -340], 480, 290),
    node("Seg a sáb 9h", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0],
         {"rule": {"interval": [{"field": "cronExpression", "expression": "0 9 * * 1-6"}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_COBRANCA}),
    node("Ler planilha", "n8n-nodes-base.googleSheets", 4.5, [440, 0], {
        "authentication": "serviceAccount",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $json.aba }}"}, "options": {}}),
    node("Escolher quem cobrar hoje", "n8n-nodes-base.code", 2, [660, 0], {"jsCode": FILTRO_COBRANCA}),
    node("Esperar 20s entre envios", "n8n-nodes-base.wait", 1.1, [880, 0], {"amount": 20}, webhookId=str(uuid.uuid4())),
    waha_send("Enviar cobrança", [1100, 0], "$json.chat", "$json.texto"),
    node("Montar resumo", "n8n-nodes-base.code", 2, [1320, 0], {"jsCode": RESUMO_COBRANCA}, executeOnce=True),
    waha_send("Resumo para o dono", [1540, 0], "$('⚙️ CONFIG').first().json.whatsapp_dono", "$json.texto"),
]
save("cobranca-automatica.json", wf("Cajubyte – Cobrança automática (MODELO)", n, [
    ("Seg a sáb 9h", "⚙️ CONFIG"), ("⚙️ CONFIG", "Ler planilha"), ("Ler planilha", "Escolher quem cobrar hoje"),
    ("Escolher quem cobrar hoje", "Esperar 20s entre envios"), ("Esperar 20s entre envios", "Enviar cobrança"),
    ("Enviar cobrança", "Montar resumo"), ("Montar resumo", "Resumo para o dono")]))

# ---------------------------------------------------------------- 3) MONITORAMENTO (Plantão 24h)
CONFIG_MONITOR = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  avisar: ['5579999999999@c.us'],          // WhatsApp do Odilon (e do cliente, se quiser)
  ntfy_topico: '',                          // opcional: tópico ntfy para notificação no celular
  falhas_para_alertar: 2,                   // evita alarme falso: só avisa após 2 checagens seguidas com falha
  alvos: [
    { cliente: 'Café Exemplo', nome: 'Site',            url: 'https://exemplo.com.br' },
    { cliente: 'Café Exemplo', nome: 'Sistema de vendas', url: 'https://sistema.exemplo.com.br/login' },
  ],
}}];"""

ITENS_MONITOR = r"""return $('⚙️ CONFIG').first().json.alvos.map(a => ({ json: a }));"""

AVALIA_MONITOR = r"""// Compara com a última checagem e só alerta quando muda (caiu / voltou).
const cfg = $('⚙️ CONFIG').first().json;
const st = $getWorkflowStaticData('global'); st.f = st.f || {};
const alvos = $('Lista de alvos').all();
const resp = $input.all();
const alertas = [];
alvos.forEach((a, i) => {
  const r = resp[i]?.json || {};
  const code = r.statusCode || 0;
  const ok = !r.error && code >= 200 && code < 400;
  const k = a.json.cliente + '|' + a.json.nome;
  const antes = st.f[k] || 0;
  if (ok) {
    if (antes >= cfg.falhas_para_alertar) alertas.push(`✅ VOLTOU: ${a.json.cliente} – ${a.json.nome}`);
    st.f[k] = 0;
  } else {
    st.f[k] = antes + 1;
    if (st.f[k] === cfg.falhas_para_alertar)
      alertas.push(`🚨 FORA DO AR: ${a.json.cliente} – ${a.json.nome}\n${a.json.url}\nErro: ${r.error?.message || 'HTTP ' + code}`);
  }
});
if (!alertas.length) return [];
const texto = alertas.join('\n\n');
return cfg.avisar.map(chat => ({ json: { chat, texto, ntfy: cfg.ntfy_topico } }));"""

n = [
    note("## 🌙 Plantão 24h – Monitoramento\nA cada 5 minutos testa os sites/sistemas dos clientes. Se cair (2 falhas seguidas) avisa no WhatsApp; quando voltar, avisa de novo.\n\nPara servidores internos sem site, use a URL do painel/roteador acessível pela VPN.\nCredencial: **WAHA API**.", [-60, -320], 460, 250),
    node("A cada 5 min", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0],
         {"rule": {"interval": [{"field": "minutes", "minutesInterval": 5}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_MONITOR}),
    node("Lista de alvos", "n8n-nodes-base.code", 2, [440, 0], {"jsCode": ITENS_MONITOR}),
    node("Testar", "n8n-nodes-base.httpRequest", 4.2, [660, 0], {
        "url": "={{ $json.url }}", "options": {"timeout": 15000, "allowUnauthorizedCerts": True,
        "response": {"response": {"fullResponse": True, "neverError": True}}}},
        onError="continueRegularOutput", alwaysOutputData=True),
    node("Mudou algo?", "n8n-nodes-base.code", 2, [880, 0], {"jsCode": AVALIA_MONITOR}),
    waha_send("Alerta no WhatsApp", [1100, 0], "$json.chat", "$json.texto"),
]
save("monitoramento-plantao.json", wf("Cajubyte – Monitoramento Plantão 24h (MODELO)", n, [
    ("A cada 5 min", "⚙️ CONFIG"), ("⚙️ CONFIG", "Lista de alvos"), ("Lista de alvos", "Testar"),
    ("Testar", "Mudou algo?"), ("Mudou algo?", "Alerta no WhatsApp")]))

# ---------------------------------------------------------------- 4) CHAMADOS (Suporte Essencial)
CONFIG_CHAMADO = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  whatsapp_odilon: '5579999999999@c.us',
  planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA_DE_CHAMADOS',
  aba: 'Chamados', // colunas: numero | data | cliente | contato | problema | status | solucao | minutos
  segredo_formulario: '',  // senha do endereço (o formulário chama ...?segredo=ESTA-SENHA). Vazio = sem trava (só teste)
}}];"""

MONTA_CHAMADO = r"""// Recebe o formulário (Google Forms/site) e monta o chamado.
const _cfg = $('⚙️ CONFIG').first().json, _w = $('Novo chamado').first().json;
if (_cfg.segredo_formulario && String((_w.query || {}).segredo || '') !== String(_cfg.segredo_formulario)) throw new Error('senha do endereço errada');
const b = $('Novo chamado').first().json.body || {};
const agora = new Date().toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', dateStyle: 'short', timeStyle: 'short' }).replace(',', '');   // ex.: 08/12/2026 21:51
const sp = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));   // data de Brasília
const numero = 'CH-' + String(sp.getFullYear()).slice(2) + String(sp.getMonth() + 1).padStart(2, '0') + String(sp.getDate()).padStart(2, '0') + '-' + Math.floor(Math.random() * 900 + 100);
return [{ json: { numero, data: agora, cliente: b.cliente || '?', contato: b.contato || '?',
  problema: b.problema || '?', status: 'Aberto', solucao: '', minutos: '' } }];"""

n = [
    note("## 🖥️ Suporte – Abertura de chamado\nRecebe um chamado (formulário do site, Google Forms ou atalho no celular do cliente), grava na planilha de chamados e avisa o Odilon no WhatsApp.\n\nTeste: `curl -X POST <url> -H 'Content-Type: application/json' -d '{\"cliente\":\"Café\",\"contato\":\"Ana\",\"problema\":\"Impressora parou\"}'`\nA planilha alimenta o relatório mensal.", [-60, -320], 480, 260),
    node("Novo chamado", "n8n-nodes-base.webhook", 2, [0, 0],
         {"httpMethod": "POST", "path": "cajubyte-chamado", "responseMode": "lastNode", "options": {}},
         webhookId=str(uuid.uuid4())),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_CHAMADO}),
    node("Montar chamado", "n8n-nodes-base.code", 2, [440, 0], {"jsCode": MONTA_CHAMADO}),
    node("Gravar na planilha", "n8n-nodes-base.googleSheets", 4.5, [660, 0], {
        "authentication": "serviceAccount", "operation": "append",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $('⚙️ CONFIG').first().json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $('⚙️ CONFIG').first().json.aba }}"},
        "columns": {"mappingMode": "autoMapInputData", "value": {}}, "options": {}}),
    waha_send("Avisar Odilon", [880, 0], "$('⚙️ CONFIG').first().json.whatsapp_odilon",
              "`🆕 Chamado ${$('Montar chamado').first().json.numero}\\n${$('Montar chamado').first().json.cliente} (${$('Montar chamado').first().json.contato})\\n${$('Montar chamado').first().json.problema}`"),
    node("Responder", "n8n-nodes-base.code", 2, [1100, 0], {"jsCode":
        "return [{ json: { ok: true, numero: $('Montar chamado').first().json.numero, mensagem: 'Chamado aberto! Em breve entraremos em contato.' } }];"}),
]
save("chamados-suporte.json", wf("Cajubyte – Chamados de suporte (MODELO)", n, [
    ("Novo chamado", "⚙️ CONFIG"), ("⚙️ CONFIG", "Montar chamado"), ("Montar chamado", "Gravar na planilha"),
    ("Gravar na planilha", "Avisar Odilon"), ("Avisar Odilon", "Responder")]))
print("ok")

# ---------------------------------------------------------------- 6) MENSALIDADES DA CAJUBYTE + SUSPENSÃO
IDS["mensalidades-cajubyte.json"] = "CjbMensalSuspensa"
IDS["exemplo-robo-cliente.json"] = "CjbExemploCliente"

CONFIG_MENSAL = r"""// ====== PREENCHA AQUI (uma vez só – é a cobrança dos clientes da CAJUBYTE) ======
return [{ json: {
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  whatsapp_odilon: '5579999999999@c.us',     // recebe o resumo do dia (para o próprio número use o @lid)
  n8n_url: 'http://localhost:5678',          // o próprio n8n (não mude)
  planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA',
  aba: 'Clientes',  // colunas: cliente | whatsapp | plano | valor | vencimento (dd/mm/aaaa) | pago (SIM/NÃO) | fluxos (ids) | status (ativo/suspenso)
  pix: 'contato@cajubyte.com.br',
  dias_aviso: 5,        // aviso de suspensão
  dias_suspensao: 10,   // desliga os robôs do cliente
  // ---- avisa a fila e o suporte (GLPI) quem está suspenso ----
  situacao_url: 'http://localhost:5678/webhook/cajubyte-situacao',  // robô "Situação dos clientes" (não mude)
  situacao_segredo: 'TROQUE-ESTE-SEGREDO',   // o mesmo segredo do robô "Situação dos clientes"
  mensagens: {
    '-3': 'Olá, {cliente}! 😊 Lembrete: a mensalidade da Cajubyte ({plano}) de R$ {valor} vence em {vencimento}.\nPix: {pix}',
    '0':  'Olá, {cliente}! Hoje ({vencimento}) vence a mensalidade da Cajubyte ({plano}) – R$ {valor}.\nPix: {pix}\nSe já pagou, desconsidere. 🙏',
    aviso: 'Olá, {cliente}. A mensalidade da Cajubyte ({plano}, R$ {valor}) está em aberto desde {vencimento}. ⚠️ Para não interromper seus serviços automáticos, regularize em até {faltam} dias.\nPix: {pix}\nSe já pagou, me mande o comprovante. 🤝',
    suspenso: 'Olá, {cliente}. Como a mensalidade de {vencimento} (R$ {valor}) segue em aberto, os serviços automáticos da Cajubyte foram *suspensos*. Seus dados e seu WhatsApp continuam normais. Assim que o pagamento for feito, reativo tudo.\nPix: {pix}',
    reativado: 'Olá, {cliente}! ✅ Pagamento confirmado e serviços *reativados*. Obrigado pela confiança!',
  },
}}];"""

DECIDE_MENSAL = r"""// Decide, para cada cliente, se lembra, avisa, suspende ou reativa.
const cfg = $('⚙️ CONFIG').first().json;
const hoje = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' })); hoje.setHours(0,0,0,0);
const meuId = $workflow.id;
const out = [];
for (const it of $input.all()) {
  const r = it.json;
  if (!r.cliente) continue;
  const status = String(r.status || 'ativo').toLowerCase();
  const suspenso = status.includes('suspen');
  const pago = /^s/i.test(String(r.pago || ''));
  const fluxos = String(r.fluxos || '').split(/[\s,;]+/).filter(x => x && x !== meuId);
  const fone = String(r.whatsapp || '').replace(/\D/g, '');
  const chat = fone.length >= 10 ? (fone.startsWith('55') ? fone : '55' + fone) + '@c.us' : '';
  const num = typeof r.valor === 'number' ? r.valor : Number(String(r.valor).replace(/[^\d,.-]/g, '').replace(/\.(?=\d{3}(\D|$))/g, '').replace(',', '.'));
  const valor = (num || 0).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const [dd, mm, aa] = String(r.vencimento || '').split('/').map(Number);
  const dias = (dd && mm && aa) ? Math.round((hoje - new Date(aa, mm - 1, dd)) / 864e5) : null;
  let acao = '', modelo = '', novo_status = '';
  if (pago) {
    if (suspenso) { acao = 'reativar'; modelo = cfg.mensagens.reativado; novo_status = 'ativo'; }
  } else if (!suspenso && dias !== null) {
    if (dias >= cfg.dias_suspensao) { acao = 'suspender'; modelo = cfg.mensagens.suspenso; novo_status = 'suspenso'; }
    else if (dias === cfg.dias_aviso) { acao = 'avisar'; modelo = cfg.mensagens.aviso; }
    else if (cfg.mensagens[String(dias)]) { acao = 'lembrar'; modelo = cfg.mensagens[String(dias)]; }
  }
  if (!acao) continue;
  const texto = modelo.replace('{cliente}', r.cliente).replace('{plano}', r.plano || 'plano').replace('{valor}', valor)
    .replace('{vencimento}', r.vencimento).replace('{pix}', cfg.pix).replace('{faltam}', cfg.dias_suspensao - cfg.dias_aviso);
  out.push({ json: { cliente: r.cliente, chat, texto, acao, fluxos, novo_status, dias } });
}
// avisa o robô "Situação dos clientes": lista completa de quem fica suspenso depois de hoje
// (a planilha manda: marcar status = suspenso à mão também suspende; pago = SIM reativa)
const _norm = (t) => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const fica = {};
for (const it of $input.all()) if (it.json.cliente) fica[_norm(it.json.cliente)] = String(it.json.status || '').toLowerCase().includes('suspen');
for (const o of out) if (o.json.novo_status) fica[_norm(o.json.cliente)] = o.json.novo_status === 'suspenso';
if (cfg.situacao_url && cfg.situacao_segredo && cfg.situacao_segredo !== 'TROQUE-ESTE-SEGREDO') {
  const suspensos = $input.all().filter(it => it.json.cliente && fica[_norm(it.json.cliente)]).map(it => String(it.json.cliente));
  try { await this.helpers.httpRequest({ method: 'POST', url: cfg.situacao_url, json: true, timeout: 8000,
          body: { segredo: cfg.situacao_segredo, acao: 'definir', suspensos } }); }
  catch (err) { out.push({ json: { cliente: '⚠️ Situação dos clientes', chat: '', texto: '', acao: 'erro_situacao', fluxos: [], novo_status: '', dias: 0 } }); }
}
return out;"""

ACOES_FLUXOS = r"""// Um item por robô a ligar/desligar.
const out = [];
for (const it of $input.all()) {
  const a = it.json;
  if (a.acao !== 'suspender' && a.acao !== 'reativar') continue;
  for (const id of a.fluxos) out.push({ json: { cliente: a.cliente, id, rota: a.acao === 'suspender' ? 'deactivate' : 'activate' } });
}
return out;"""

STATUS_PLANILHA = r"""// Só as linhas cujo status muda (suspenso/ativo).
return $input.all().filter(i => i.json.novo_status).map(i => ({ json: { cliente: i.json.cliente, status: i.json.novo_status } }));"""

RESUMO_MENSAL = r"""const nomes = { lembrar: '🔔 lembrete', avisar: '⚠️ aviso de suspensão', suspender: '⛔ SUSPENSO', reativar: '✅ reativado',
                erro_situacao: 'não consegui avisar a fila/suporte (robô "Situação dos clientes" está ligado?)' };
const itens = $('Decidir o que fazer').all();
const lin = itens.map(i => `• ${i.json.cliente}: ${nomes[i.json.acao]}${i.json.dias > 0 ? ' (' + i.json.dias + ' dias de atraso)' : ''}${i.json.chat || i.json.acao === 'erro_situacao' ? '' : ' – SEM WHATSAPP NA PLANILHA'}`);
return [{ json: { texto: `💼 Mensalidades da Cajubyte – hoje (${itens.length}):\n${lin.join('\n')}` } }];"""

n = [
    note("## 💼 Mensalidades da Cajubyte + suspensão automática\nTodo dia às 9h lê a planilha **Clientes** (os clientes da Cajubyte):\n- 3 dias antes e no vencimento: lembrete\n- **5 dias** de atraso: aviso de suspensão\n- **10 dias** de atraso: **desliga os robôs** do cliente (coluna `fluxos`) e avisa\n- Quando você marca **pago = SIM** num cliente suspenso: **religa** tudo e avisa\n\nCredenciais: **WAHA API**, **Google Cajubyte** e **n8n API** (Header Auth `X-N8N-API-KEY`).\nPlanilha modelo: `modelos/clientes-cajubyte-modelo.csv`.\nOs dias e textos ficam no ⚙️ CONFIG.", [-60, -360], 520, 320),
    node("Todo dia 9h", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0],
         {"rule": {"interval": [{"field": "cronExpression", "expression": "0 9 * * *"}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_MENSAL}),
    node("Ler planilha", "n8n-nodes-base.googleSheets", 4.5, [440, 0], {
        "authentication": "serviceAccount",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $json.aba }}"}, "options": {}}),
    node("Decidir o que fazer", "n8n-nodes-base.code", 2, [660, 0], {"jsCode": DECIDE_MENSAL}),
    # ramo 1: ligar/desligar os robôs
    node("Robôs a ligar/desligar", "n8n-nodes-base.code", 2, [900, -220], {"jsCode": ACOES_FLUXOS}),
    node("Ligar/desligar robô", "n8n-nodes-base.httpRequest", 4.2, [1120, -220], {
        "method": "POST",
        "url": "={{ $('⚙️ CONFIG').first().json.n8n_url }}/api/v1/workflows/{{ $json.id }}/{{ $json.rota }}",
        "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth", "options": {}},
        onError="continueRegularOutput"),
    # ramo 2: atualizar status na planilha
    node("Status a gravar", "n8n-nodes-base.code", 2, [900, 220], {"jsCode": STATUS_PLANILHA}),
    node("Atualizar planilha", "n8n-nodes-base.googleSheets", 4.5, [1120, 220], {
        "authentication": "serviceAccount", "operation": "update",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $('⚙️ CONFIG').first().json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $('⚙️ CONFIG').first().json.aba }}"},
        "columns": {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": ["cliente"]}, "options": {}}),
    # ramo 3: mensagens + resumo
    node("Esperar 15s", "n8n-nodes-base.wait", 1.1, [900, 0], {"amount": 15}),
    waha_send("Mensagem ao cliente", [1120, 0], "$json.chat", "$json.texto"),
    node("Montar resumo", "n8n-nodes-base.code", 2, [1340, 0], {"jsCode": RESUMO_MENSAL}, executeOnce=True),
    waha_send("Resumo para o Odilon", [1560, 0], "$('⚙️ CONFIG').first().json.whatsapp_odilon", "$json.texto"),
]
save("mensalidades-cajubyte.json", wf("Cajubyte – Mensalidades e suspensão", n, [
    ("Todo dia 9h", "⚙️ CONFIG"), ("⚙️ CONFIG", "Ler planilha"), ("Ler planilha", "Decidir o que fazer"),
    ("Decidir o que fazer", "Robôs a ligar/desligar"), ("Robôs a ligar/desligar", "Ligar/desligar robô"),
    ("Decidir o que fazer", "Status a gravar"), ("Status a gravar", "Atualizar planilha"),
    ("Decidir o que fazer", "Esperar 15s"), ("Esperar 15s", "Mensagem ao cliente"),
    ("Mensagem ao cliente", "Montar resumo"), ("Montar resumo", "Resumo para o Odilon")]))

# robô de exemplo (para testar a suspensão sem mexer em nada real)
n = [
    note("## 🧪 Robô de exemplo de cliente\nSó existe para testar a suspensão: não faz nada (roda 1x por dia e termina).", [-60, -200], 380, 160),
    node("1x por dia", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0],
         {"rule": {"interval": [{"field": "cronExpression", "expression": "0 3 * * *"}]}}),
    node("Não faz nada", "n8n-nodes-base.noOp", 1, [220, 0], {}),
]
save("exemplo-robo-cliente.json", wf("Cliente Teste – Robô de exemplo", n, [("1x por dia", "Não faz nada")]))
print("ok mensalidades")

# ================================================================ 7) CHAMADOS NO GLPI (WhatsApp ⇄ GLPI)
IDS["glpi-suporte-whatsapp.json"] = "CjbGlpiSuporteWpp"
IDS["glpi-avisos.json"] = "CjbGlpiAvisos01"

# trecho comum: conversa com a API do GLPI (usado nos 2 fluxos)
GLPI_HELPERS = r"""
const _req = (cfg, method, path, body, extra = {}) => this.helpers.httpRequest({
  method, url: cfg.glpi_url + path, json: true, body,
  headers: { 'App-Token': cfg.glpi_app_token, 'Content-Type': 'application/json', ...extra } });
const _sess = await _req(cfg, 'GET', '/initSession', undefined, { Authorization: 'user_token ' + cfg.glpi_user_token });
const api = (m, p, b) => _req(cfg, m, p, b, { 'Session-Token': _sess.session_token });
const lista = async (p) => { try { const r = await api('GET', p); return Array.isArray(r) ? r : []; } catch (e) { return []; } };
const fechar = () => api('GET', '/killSession').catch(() => {});
await api('POST', '/changeActiveEntities', { entities_id: 0, is_recursive: true });
const html2txt = (h) => String(h || '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#0?39;/g, "'")
  .replace(/<br\s*\/?>/gi, '\n').replace(/<\/p>/gi, '\n').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&')
  .replace(/\n{3,}/g, '\n\n').trim();
const txt2html = (t) => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\n/g, '<br>');
const quando = (d) => d ? `${d.slice(8, 10)}/${d.slice(5, 7)} às ${d.slice(11, 16)}` : '';
"""

CONFIG_GLPI = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  glpi_url: 'http://glpi/apirest.php',        // API do GLPI (dentro do Docker)
  glpi_app_token: 'COLE_AQUI_O_APP_TOKEN',     // GLPI > Configurar > Geral > API > cliente da API
  glpi_user_token: 'COLE_AQUI_O_USER_TOKEN',   // token do usuário n8n-robo
  glpi_usuario_robo: 'n8n-robo',
  glpi_link: 'http://127.0.0.1:8090',          // endereço do GLPI no navegador (vai no aviso ao Odilon)
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  whatsapp_odilon: '5579999999999@c.us',
  somente_numeros: [],   // MODO TESTE: ex. ['5579999998888'] => só atende esses números. Vazio = todos
  // ---- SEGURANÇA (obrigatório em produção) ----
  segredo_webhook: '',      // senha do endereço: coloque a mesma no fim da URL do webhook no WAHA (...?segredo=ESTA-SENHA). Vazio = sem trava (só teste)
  numero_da_empresa: '',    // número do WhatsApp DESTA empresa (ex. '5579999999999'). Mensagem que chegar por outro número é ignorada
  // ---- SUSPENSÃO (cliente com mensalidade atrasada) ----
  situacao_url: 'http://localhost:5678/webhook/cajubyte-situacao',  // robô "Situação dos clientes" (não mude)
  situacao_segredo: 'TROQUE-ESTE-SEGREDO',   // o mesmo segredo do robô "Situação dos clientes"
  segredo_glpi: '',          // senha dos avisos do GLPI (a mesma de GLPI_WEBHOOK_SEGREDO no configurar_glpi.py). Vazio = sem trava (só teste)
  formulario_max_por_hora: 5,    // chamados pelo formulário vindos do mesmo lugar (IP) por hora
  formulario_max_por_numero: 3,  // chamados pelo formulário para o mesmo telefone por dia
  msg_suspenso: 'Olá! O suporte da Cajubyte para a *{empresa}* está temporariamente suspenso por pendência na mensalidade. Assim que for regularizado, voltamos a atender normalmente. Dúvidas sobre o pagamento? Responda aqui que o Odilon fala com você. 🤝',
  // ---- E-MAIL (os avisos de chamado também vão por e-mail, pelo robô Carteiro) ----
  email_ligado: false,          // true = também manda e-mail (precisa do Carteiro ligado)
  carteiro_url: 'http://localhost:5678/webhook/cajubyte-carteiro',
  carteiro_empresa: 'cajubyte', carteiro_chave: 'TROQUE-ESTA-CHAVE',   // id e chave da empresa no ⚙️ CONFIG do Carteiro
  email_odilon: '',             // recebe e-mail de todo chamado novo e de toda resposta de cliente (vazio = só WhatsApp)
  email_responder_para: '',     // ex. 'suporte@cajubyte.com.br' (caixa lida pelo coletor do GLPI): a resposta do cliente entra no chamado
  etiqueta_assunto: 'Cajubyte', // vira "[Cajubyte #0000012]" no assunto: o GLPI reconhece e junta a resposta ao chamado certo
  // palavra-chave → tipo de problema (nome igual ao do GLPI)
  categorias: [
    { chaves: ['impressora', 'imprim', 'scanner', 'digitaliz'], nome: 'Impressora' },
    { chaves: ['internet', 'wifi', 'wi-fi', 'rede', 'roteador', 'sem sinal'], nome: 'Internet e rede (Wi-Fi)' },
    { chaves: ['e-mail', 'email', 'outlook', 'gmail'], nome: 'E-mail' },
    { chaves: ['senha', 'login', 'acesso', 'bloquead'], nome: 'Senha e acesso' },
    { chaves: ['vírus', 'virus', 'hacker', 'invadi', 'golpe', 'phishing'], nome: 'Vírus e segurança' },
    { chaves: ['backup', 'cópia', 'copia de seguranca'], nome: 'Backup' },
    { chaves: ['não liga', 'nao liga', 'tela preta'], nome: 'Computador não liga' },
    { chaves: ['lento', 'travando', 'trava', 'demorando'], nome: 'Computador lento ou travando' },
    { chaves: ['whatsapp', 'robô', 'robo', 'automação', 'automacao'], nome: 'WhatsApp e robôs (automação)' },
    { chaves: ['site', 'instagram', 'google'], nome: 'Site e redes sociais' },
    { chaves: ['instalar', 'instalação', 'instalacao', 'programa', 'sistema'], nome: 'Programas e sistemas' },
  ],
  urgente: ['urgente', 'parad', 'sem internet', 'não liga', 'nao liga', 'vírus', 'virus', 'invadi'],
  entrada: $input.first().json, wpp: !!(($input.first().json.body || {}).payload) }}];"""

NORMALIZA_WPP = r"""// Organiza a mensagem do WhatsApp. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json;
// ---- travas de segurança: endereço com senha + número da empresa ----
const _w = cfg.entrada;
if (cfg.segredo_webhook && String((_w.query || {}).segredo || '') !== String(cfg.segredo_webhook)) return [];
if (cfg.numero_da_empresa) {
  const _meu = String(((_w.body || {}).me || {}).id || '').replace(/\D/g, ''), _esp = String(cfg.numero_da_empresa).replace(/\D/g, '');
  if (!_meu || _meu.slice(-8) !== _esp.slice(-8)) return [];   // sessão de outro número: não responde
}
const b = $('⚙️ CONFIG').first().json.entrada.body || {};
const p = b.payload || {};
const chat = p.from || '';
if (!['message', 'message.any'].includes(b.event)) return [];
if (!chat || chat.endsWith('@g.us') || chat.includes('status@') || chat.includes('@newsletter')) return [];
if (p.fromMe) return [];
const pn = String(($('Descobrir número').first().json || {}).pn || chat);
const d = p._data || {};
return [{ json: { origem: 'whatsapp', chat, telefone: pn.replace(/\D/g, ''),
  nome: d.notifyName || (d.Info || {}).PushName || '', texto: String(p.body || '').trim(),
  midia: !!p.hasMedia, msg_id: p.id || '' } }];"""

NORMALIZA_FORM = r"""// Formulário do site / Google Forms / atalho: { nome, telefone, empresa, problema }
const b = $('⚙️ CONFIG').first().json.entrada.body || {};
const fone = String(b.telefone || b.whatsapp || '').replace(/\D/g, '');
return [{ json: { origem: 'formulario', chat: fone ? fone + '@c.us' : '', telefone: fone,
  nome: b.nome || b.contato || '', empresa: b.empresa || b.cliente || '',
  texto: String(b.problema || b.mensagem || '').trim(), midia: false, msg_id: '' } }];"""

LOGICA_SUPORTE = r"""// Abre chamado, anota mensagens no chamado aberto e recebe a nota de 1 a 5. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const e = $input.first().json;
const _norm = (t) => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const _G = $getWorkflowStaticData('global');
const estaSuspenso = async (nome) => {
  if (!cfg.situacao_url || !cfg.situacao_segredo || cfg.situacao_segredo === 'TROQUE-ESTE-SEGREDO') return false;
  if (!_G.sit || Date.now() - _G.sit.em > 60e3) {
    try {
      const r = await this.helpers.httpRequest({ method: 'POST', url: cfg.situacao_url, json: true, timeout: 4000,
        body: { segredo: cfg.situacao_segredo, acao: 'consultar' } });
      _G.sit = { em: Date.now(), lista: r.suspensos || [] };
    } catch (err) { if (!_G.sit) return false; }
  }
  return (_G.sit.lista || []).includes(_norm(nome));
};
const st = $getWorkflowStaticData('global'); st.vistos = st.vistos || []; st.novo = st.novo || {};
if (e.msg_id) { if (st.vistos.includes(e.msg_id)) return []; st.vistos.push(e.msg_id); st.vistos = st.vistos.slice(-300); }
const so = (cfg.somente_numeros || []).map(n => String(n).replace(/\D/g, '')).filter(n => n.length >= 8);
if (e.origem === 'whatsapp' && so.length && !so.some(n => e.telefone.endsWith(n.slice(-8)))) return [];
if (!e.telefone) return [{ json: { ok: false, chat: '', resposta: 'Informe o telefone/WhatsApp para abrir o chamado.' } }];
if (e.origem === 'formulario') {
  // proteção contra abuso: limite por lugar (IP) e por telefone
  st.form = st.form || { ip: {}, fone: {} }; const agoraMs = Date.now();
  const hh = (cfg.entrada || {}).headers || {}, xff = String(hh['x-forwarded-for'] || '').split(',').map(x => x.trim()).filter(Boolean);
  const ipf = String(hh['cf-connecting-ip'] || xff[xff.length - 1] || 'local');
  const conta = (m, k, janela) => { m[k] = (m[k] || []).filter(t => agoraMs - t < janela); m[k].push(agoraMs); return m[k].length; };
  for (const m of [st.form.ip, st.form.fone]) for (const k of Object.keys(m)) if (!m[k].some(t => agoraMs - t < 864e5)) delete m[k];
  if (conta(st.form.ip, ipf, 3600e3) > (cfg.formulario_max_por_hora || 5) || conta(st.form.fone, e.telefone, 864e5) > (cfg.formulario_max_por_numero || 3))
    return [{ json: { ok: false, chat: '', origem: e.origem, resposta: 'Recebemos muitos pedidos seguidos. Tente de novo mais tarde ou chame no WhatsApp.' } }];
  if (e.telefone.length < 10 || e.telefone.length > 13) return [{ json: { ok: false, chat: '', origem: e.origem, resposta: 'Telefone inválido. Use DDD + número.' } }];
}
if (!e.texto && !e.midia) return [];
""" + GLPI_HELPERS + r"""
const agora = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
const sql = `${agora.getFullYear()}-${String(agora.getMonth() + 1).padStart(2, '0')}-${String(agora.getDate()).padStart(2, '0')} ${agora.toTimeString().slice(0, 8)}`;
const fone = e.telefone, t = e.texto.toLowerCase();
let resposta = '', aviso = '', ticket_id = null;
try {
  // 1) contato (usuário do GLPI com login = número do WhatsApp)
  let u = (await lista(`/User?searchText[name]=${fone}&range=0-20`)).find(x => x.name === fone);
  const entidades = await lista('/Entity?range=0-500');
  if (!u) {
    // pelo formulário qualquer um digita qualquer empresa: o contato entra "sem empresa" e o Odilon confirma no GLPI
    const ent = e.origem === 'formulario' ? 0 : (entidades.find(x => e.empresa && x.name.toLowerCase() === e.empresa.toLowerCase()) || { id: 0 }).id;
    try {
      const r = await api('POST', '/User', { input: { name: fone, realname: e.nome || 'Contato WhatsApp', mobile: fone,
        phone2: e.chat, entities_id: ent, is_active: 1, _profiles_id: 1, _entities_id: ent, _is_recursive: 0,
        comment: 'Criado pelo robô de suporte (WhatsApp/formulário)' } });
      u = await api('GET', `/User/${r.id}`);
    } catch (err) {
      // 2 mensagens seguidas do mesmo contato novo: a outra execução acabou de cadastrar a pessoa → usa esse cadastro
      for (let i = 0; i < 5 && !u; i++) {
        await new Promise(ok => setTimeout(ok, 800));
        u = (await lista(`/User?searchText[name]=${fone}&range=0-20`)).find(x => x.name === fone);
      }
      if (!u) throw err;
    }
  } else if (e.origem !== 'formulario' && e.chat && u.phone2 !== e.chat) {
    await api('PUT', `/User/${u.id}`, { input: { phone2: e.chat } });
  }
  const ent = u.entities_id || 0;
  const empresa = (entidades.find(x => x.id === ent) || {}).name || 'sem empresa';
  // empresa suspensa (mensalidade atrasada): não abre nem anota chamado; avisa o contato e o Odilon
  if (ent && await estaSuspenso(empresa)) {
    return [{ json: { ok: true, chat: e.chat, ticket_id: null, origem: e.origem,
      resposta: String(cfg.msg_suspenso || '').replace('{empresa}', empresa),
      aviso: `⛔ *${empresa}* está SUSPENSA e ${e.nome || fone} escreveu no suporte:\n"${e.texto.slice(0, 300)}"\n(nenhum chamado foi aberto)` } }];
  }

  // 2) chamados desse contato
  const ids = [...new Set((await lista(`/User/${u.id}/Ticket_User?range=0-500`)).filter(x => x.type === 1).map(x => x.tickets_id))];
  const tks = [];
  for (const id of ids.sort((a, b) => b - a).slice(0, 15)) { try { tks.push(await api('GET', `/Ticket/${id}`)); } catch (err) {} }
  const aberto = tks.find(x => x.status >= 1 && x.status <= 4);
  const resolvido = tks.find(x => x.status === 5);
  const nota = /^\s*([1-5])\s*(⭐|estrelas?)?\s*$/i.exec(e.texto);
  const pediuNovo = /^(novo|novo chamado|abrir chamado|outro chamado)$/i.test(t);
  const forcarNovo = e.origem === 'formulario' || st.novo[fone];

  if (e.origem === 'whatsapp' && nota && resolvido) {  // número 1-5 com chamado resolvido = nota (mesmo havendo outro aberto)
    // 3a) nota da pesquisa de satisfação → encerra o chamado
    ticket_id = resolvido.id;
    await api('PUT', `/Ticket/${resolvido.id}`, { input: { status: 6 } }).catch(() => {});
    // a pesquisa do GLPI é identificada pelo número do chamado; só quem abriu o chamado pode responder,
    // então, se o chamado não foi aberto pelo robô, ele entra como solicitante só para gravar a nota
    const tid = resolvido.id, dados = { tickets_id: tid, satisfaction: Number(nota[1]), comment: 'Nota dada pelo WhatsApp' };
    if (!(await lista(`/Ticket/${tid}/TicketSatisfaction`)).length)
      await api('POST', '/TicketSatisfaction', { input: { tickets_id: tid, type: 1, date_begin: sql } }).catch(() => {});
    try { await api('PUT', `/TicketSatisfaction/${tid}`, { input: dados }); }
    catch (err) {
      const robo = (await lista(`/User?searchText[name]=${cfg.glpi_usuario_robo}`)).find(x => x.name === cfg.glpi_usuario_robo);
      const tu = await api('POST', '/Ticket_User', { input: { tickets_id: tid, users_id: robo.id, type: 1 } });
      try { await api('PUT', `/TicketSatisfaction/${tid}`, { input: dados }); }
      finally { await api('DELETE', `/Ticket_User/${tu.id}`).catch(() => {}); }
    }
    resposta = `Obrigado pela nota *${nota[1]}*! ⭐ O chamado #${resolvido.id} foi encerrado. Precisando, é só chamar aqui.`;
    aviso = `⭐ Nota ${nota[1]} no chamado #${resolvido.id} (${empresa})`;
  } else if (pediuNovo) {
    st.novo[fone] = true;
    resposta = 'Certo! Descreva o novo problema numa mensagem (ex.: _"a impressora do caixa não imprime"_) que eu abro outro chamado. 📝';
  } else if (!forcarNovo && (aberto || resolvido) && e.origem === 'whatsapp') {
    // 3b) acrescenta a mensagem ao chamado em andamento
    const alvo = aberto || resolvido; ticket_id = alvo.id;
    const conteudo = e.texto ? txt2html(e.texto) : '📎 Enviou um arquivo/foto pelo WhatsApp (ver no celular).';
    await api('POST', '/ITILFollowup', { input: { itemtype: 'Ticket', items_id: alvo.id, is_private: 0,
      content: `<p><b>${txt2html(u.realname || fone)} (WhatsApp):</b><br>${conteudo}</p>` } });
    if (alvo.status === 5) {
      await api('PUT', `/Ticket/${alvo.id}`, { input: { status: 2 } }).catch(() => api('PUT', `/Ticket/${alvo.id}`, { input: { status: 1 } }).catch(() => {}));
      resposta = `Entendi, reabri o chamado *#${alvo.id}* e vamos olhar de novo. 🔄`;
      aviso = `🔄 Chamado #${alvo.id} REABERTO (${empresa}): ${e.texto || '(arquivo)'}`;
    } else {
      resposta = `Anotei no seu chamado *#${alvo.id}* ✅. Para abrir um chamado diferente, envie *novo*.`;
      aviso = `💬 Nova mensagem no chamado #${alvo.id} (${empresa}): ${e.texto || '(arquivo)'}`;
    }
  } else if (e.origem === 'whatsapp' && e.texto.length < 15 && !e.midia) {
    // 3c) "oi", "bom dia"... pede a descrição
    resposta = `Olá${u.realname && u.realname !== 'Contato WhatsApp' ? ', ' + u.realname.split(' ')[0] : ''}! 👋 Aqui é o suporte da *Cajubyte*.\nDescreva o problema numa mensagem (ex.: _"o computador da recepção está muito lento"_) que eu abro o chamado na hora.`;
  } else {
    // 3d) abre o chamado
    delete st.novo[fone];
    const cats = await lista('/ITILCategory?range=0-300');
    const regra = (cfg.categorias || []).find(c => c.chaves.some(k => t.includes(k)));
    const cat = regra ? (cats.find(c => c.name === regra.nome) || {}).id : (cats.find(c => c.name === 'Outros') || {}).id;
    const tipos = await lista('/RequestType?range=0-100');
    const origemNome = e.origem === 'whatsapp' ? 'WhatsApp' : 'Formulário';
    const reqtype = (tipos.find(x => x.name === origemNome) || {}).id;
    const urg = (cfg.urgente || []).some(k => t.includes(k)) ? 4 : 3;
    const titulo = (e.texto.split('\n')[0] || 'Chamado pelo WhatsApp').slice(0, 80);
    const r = await api('POST', '/Ticket', { input: { name: titulo, entities_id: ent, type: 1, urgency: urg,
      content: `<p>${txt2html(e.texto) || '📎 Arquivo/foto enviado pelo WhatsApp.'}</p><p><i>Aberto por ${txt2html(u.realname || fone)} – ${fone} (${origemNome})</i></p>`,
      itilcategories_id: cat || 0, requesttypes_id: reqtype || 1, _users_id_requester: u.id } });
    ticket_id = r.id;
    const tk = await api('GET', `/Ticket/${r.id}`);
    resposta = `✅ Chamado *#${r.id}* aberto: _${titulo}_` +
      (tk.time_to_own ? `\n⏱️ Primeira resposta até *${quando(tk.time_to_own)}*.` : '') +
      `\nSe quiser mandar mais detalhes ou uma foto, é só enviar aqui.`;
    if (!ent) aviso = `⚠️ Chamado #${r.id} de contato SEM EMPRESA (${fone} – ${u.realname}). No GLPI, mova o contato para a empresa certa.`;
  }
} finally { await fechar(); }
// formulário: a confirmação aparece no site; o robô NÃO manda WhatsApp para número digitado por alguém
if (e.origem === 'formulario' && aviso) aviso += `\n⚠️ Veio do formulário (não verificado)${e.empresa ? ': disse ser da ' + e.empresa : ''}. Confira o contato antes de responder.`;
return [{ json: { ok: true, chat: e.origem === 'formulario' ? '' : e.chat, resposta, aviso, ticket_id, origem: e.origem } }];"""

n = [
    note("## 🎫 Suporte pelo WhatsApp → GLPI\nO cliente manda mensagem no **WhatsApp de suporte da Cajubyte**:\n- 1ª mensagem com o problema → **abre chamado** no GLPI (na empresa do contato, com tipo e prazo).\n- Mensagens seguintes → vão para o **chamado aberto**. *novo* abre outro.\n- Depois de resolvido, a resposta **1 a 5** vira a **nota** e encerra o chamado.\n\nTambém aceita **formulário/site** (POST `nome, telefone, empresa, problema`).\nContato novo entra *sem empresa*: no GLPI, mova o contato para a empresa certa.\n\n1. Preencha o **⚙️ CONFIG** (tokens do GLPI).\n2. Credencial **WAHA API** nos nós do WhatsApp.\n3. No WAHA da Cajubyte, webhook da sessão → URL de produção de 'Mensagem recebida', evento `message`.", [-80, -420], 560, 380),
    node("Mensagem recebida (WAHA)", "n8n-nodes-base.webhook", 2, [0, 0],
         {"httpMethod": "POST", "path": "cajubyte-suporte-wpp", "responseMode": "responseNode", "options": {}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "cajubyte-suporte-wpp"))),
    node("É WhatsApp?", "n8n-nodes-base.if", 2, [440, 100], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.wpp }}", "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}}),
    node("Descobrir número", "n8n-nodes-base.httpRequest", 4.2, [660, 0], {
        "url": "={{ $json.waha_url }}/api/{{ $json.waha_sessao }}/lids/{{ String($json.entrada.body.payload.from || '').endsWith('@lid') ? $json.entrada.body.payload.from : 'pn/' + $json.entrada.body.payload.from }}",
        "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth", "options": {"timeout": 8000}},
        onError="continueRegularOutput", alwaysOutputData=True),
    node("Organizar mensagem", "n8n-nodes-base.code", 2, [880, 0], {"jsCode": NORMALIZA_WPP}),
    node("OK para o WAHA", "n8n-nodes-base.respondToWebhook", 1.1, [110, -160], {
        "respondWith": "json", "responseBody": "={{ JSON.stringify({ ok: true }) }}", "options": {}}),
    node("Formulário (site)", "n8n-nodes-base.webhook", 2, [0, 260],
         {"httpMethod": "POST", "path": "cajubyte-abrir-chamado", "responseMode": "responseNode", "options": {}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "cajubyte-abrir-chamado"))),
    node("Organizar formulário", "n8n-nodes-base.code", 2, [880, 260], {"jsCode": NORMALIZA_FORM}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 100], {"jsCode": CONFIG_GLPI}),
    node("Tratar no GLPI", "n8n-nodes-base.code", 2, [1100, 100], {"jsCode": LOGICA_SUPORTE}),
    node("Tem WhatsApp?", "n8n-nodes-base.if", 2, [1320, 0], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.chat && $json.resposta ? true : false }}", "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}}),
    waha_send("Responder no WhatsApp", [1540, -40], "$json.chat", "$json.resposta"),
    node("Avisar Odilon?", "n8n-nodes-base.if", 2, [1320, 200], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.aviso ? true : false }}", "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}}),
    waha_send("Aviso para o Odilon", [1540, 200], "$('⚙️ CONFIG').first().json.whatsapp_odilon", "$('Tratar no GLPI').first().json.aviso"),
    node("Veio do formulário?", "n8n-nodes-base.if", 2, [1320, 400], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.origem }}", "rightValue": "formulario",
                                       "operator": {"type": "string", "operation": "equals"}}],
                       "combinator": "and"}, "options": {}}),
    node("Responder formulário", "n8n-nodes-base.respondToWebhook", 1.1, [1540, 400], {
        "respondWith": "json", "responseBody": "={{ JSON.stringify({ ok: $json.ok, chamado: $json.ticket_id, mensagem: $json.resposta }) }}", "options": {}}),
]
save("glpi-suporte-whatsapp.json", wf("Cajubyte – Suporte pelo WhatsApp (GLPI)", n, [
    ("Mensagem recebida (WAHA)", "OK para o WAHA"), ("OK para o WAHA", "⚙️ CONFIG"), ("Formulário (site)", "⚙️ CONFIG"), ("⚙️ CONFIG", "É WhatsApp?"),
    ("É WhatsApp?", "Descobrir número", 0), ("Descobrir número", "Organizar mensagem"), ("Organizar mensagem", "Tratar no GLPI"),
    ("É WhatsApp?", "Organizar formulário", 1), ("Organizar formulário", "Tratar no GLPI"),
    ("Tratar no GLPI", "Tem WhatsApp?"), ("Tem WhatsApp?", "Responder no WhatsApp", 0),
    ("Tratar no GLPI", "Avisar Odilon?"), ("Avisar Odilon?", "Aviso para o Odilon", 0),
    ("Tratar no GLPI", "Veio do formulário?"), ("Veio do formulário?", "Responder formulário", 0)]))

LOGICA_AVISOS = r"""// Transforma o aviso do GLPI em mensagens de WhatsApp e e-mail. Não precisa mexer aqui.
const cfg = { ...$('⚙️ CONFIG').first().json };
const w = $('Aviso do GLPI').first().json;
const tipo = (w.query || {}).tipo || 'Ticket';
const b = w.body || {}; const ev = b.event; const it = b.item || {};
// trava: só o GLPI (com a senha certa) pode chamar este robô
if (cfg.segredo_glpi && String((w.query || {}).segredo || '') !== String(cfg.segredo_glpi)) return [];
if (!/^\d+$/.test(String(it.id || ''))) return [];
const st = $getWorkflowStaticData('global'); st.status = st.status || {};
""" + GLPI_HELPERS + r"""
const saida = [];
const wpp = (chat, texto) => { if (chat && texto) saida.push({ tipo: 'wpp', chat, texto }); };
const semMd = t => String(t || '').replace(/[*_]/g, '');
const mail = (tid, para, modelo, dados) => {
  if (!cfg.email_ligado || !para || String(cfg.carteiro_chave || '').startsWith('TROQUE')) return;
  saida.push({ tipo: 'email', email: { empresa: cfg.carteiro_empresa, chave: cfg.carteiro_chave, modelo, para,
    responder_para: cfg.email_responder_para || '', assunto_prefixo: `[${cfg.etiqueta_assunto || 'GLPI'} #${String(tid).padStart(7, '0')}]`,
    dados: { numero: tid, ...dados } } }); };
const contatos = async (tid) => {
  const out = [];
  for (const tu of (await lista(`/Ticket/${tid}/Ticket_User`)).filter(x => x.type === 1)) {
    if (!tu.users_id) { if (tu.alternative_email) out.push({ chat: '', id: 0, nome: '', email: tu.alternative_email }); continue; }
    try { const u = await api('GET', `/User/${tu.users_id}`);
      if (u.name === cfg.glpi_usuario_robo) continue;
      const chat = u.phone2 || (u.mobile ? String(u.mobile).replace(/\D/g, '') + '@c.us' : '');
      const ems = await lista(`/User/${u.id}/UserEmail`);
      const email = tu.alternative_email || ((ems.find(x => x.is_default) || ems[0] || {}).email) || '';
      out.push({ chat, id: u.id, nome: u.realname || u.firstname || '', email });
    } catch (err) {}
  }
  return out;
};
try {
  const robo = (await lista(`/User?searchText[name]=${cfg.glpi_usuario_robo}`)).find(x => x.name === cfg.glpi_usuario_robo) || {};
  if (tipo === 'Ticket') {
    const id = it.id, s = (it.status || {}).id, antes = st.status[id] ?? 1;  // sem registro = tratava como novo
    st.status[id] = s;
    const tk = await api('GET', `/Ticket/${id}`);
    it.name = tk.name; it.entity = { name: (await api('GET', `/Entity/${tk.entities_id}`).catch(() => ({}))).name || '' };  // textos vêm do GLPI, não de quem chamou
    const pelo_robo = (it.user_editor || {}).username === cfg.glpi_usuario_robo;
    if (ev === 'new') {
      const link = `${cfg.glpi_link}/front/ticket.form.php?id=${id}`;
      if (!String(tk.name || '').startsWith('[Monitor]')) wpp(cfg.whatsapp_odilon, `🆕 *Chamado #${id}* – ${(it.entity || {}).name || ''}\n${it.name}` +
        (tk.time_to_own ? `\n⏱️ 1ª resposta até ${quando(tk.time_to_own)}` : '') + `\n${link}`);
      mail(id, cfg.email_odilon, 'chamado_atualizado', { nome: 'Odilon', assunto_chamado: it.name, titulo_aviso: 'Chamado novo',
        mensagem: `Empresa: ${(it.entity || {}).name || '-'}\n${html2txt(tk.content).slice(0, 1500)}` + (tk.time_to_own ? `\n\n1ª resposta até ${quando(tk.time_to_own)}.` : '') + `\n\nAbrir no GLPI: ${link}` });
      const viaWpp = (it.user_recipient || {}).username === cfg.glpi_usuario_robo;   // o robô do WhatsApp já respondeu no WhatsApp
      for (const c of await contatos(id)) {
        if (!viaWpp) wpp(c.chat, `📋 Abrimos o chamado *#${id}*: _${it.name}_.\nVocê pode mandar detalhes respondendo aqui.`);
        mail(id, c.email, 'chamado_aberto', { nome_completo: c.nome, assunto_chamado: it.name, prazo: quando(tk.time_to_own) });
      }
    } else if (ev === 'update' && antes !== s && !pelo_robo) {
      let msg = '', tit = '';
      if ([2, 3].includes(s) && ![2, 3].includes(antes)) { tit = 'Em atendimento'; msg = `👨‍💻 Seu chamado *#${id}* (_${it.name}_) está em atendimento.`; }
      if (s === 4) { tit = 'Pendente'; msg = `⏸️ Seu chamado *#${id}* está *pendente* (aguardando retorno, peça ou agenda). Avisamos quando andar.`; }
      if (msg) for (const c of await contatos(id)) { wpp(c.chat, msg);
        mail(id, c.email, 'chamado_atualizado', { nome_completo: c.nome, assunto_chamado: it.name, titulo_aviso: tit, mensagem: semMd(msg) }); }
    }
  } else if (tipo === 'ITILFollowup' && ev === 'new') {
    const f = await api('GET', `/ITILFollowup/${it.id}`);
    if (f.itemtype === 'Ticket' && !f.is_private && f.users_id !== robo.id) {
      const tk = await api('GET', `/Ticket/${f.items_id}`).catch(() => ({}));
      const cs = await contatos(f.items_id); const txt = html2txt(f.content);
      if (cs.some(c => c.id === f.users_id)) {   // quem escreveu foi o CLIENTE (e-mail ou GLPI): avisa o Odilon
        wpp(cfg.whatsapp_odilon, `💬 *Cliente respondeu no chamado #${f.items_id}* (${tk.name || ''}):\n${txt.slice(0, 700)}\n\nPara responder: *responder ${f.items_id} sua mensagem*`);
        mail(f.items_id, cfg.email_odilon, 'chamado_atualizado', { nome: 'Odilon', assunto_chamado: tk.name || '', titulo_aviso: 'Cliente respondeu', mensagem: txt });
      } else for (const c of cs) {               // quem escreveu foi o técnico: avisa o cliente
        wpp(c.chat, `💬 *Resposta no chamado #${f.items_id}:*\n${txt}\n\n_Para responder, é só escrever aqui._`);
        mail(f.items_id, c.email, 'chamado_atualizado', { nome_completo: c.nome, assunto_chamado: tk.name || '', titulo_aviso: 'Nova resposta no seu chamado', mensagem: txt });
      }
    }
  } else if (tipo === 'ITILSolution' && ev === 'new') {
    const so = await api('GET', `/ITILSolution/${it.id}`);
    if (so.itemtype === 'Ticket') {
      const tk = await api('GET', `/Ticket/${so.items_id}`).catch(() => ({}));
      for (const c of await contatos(so.items_id)) {
        wpp(c.chat, `✅ *Chamado #${so.items_id} resolvido!*\n${html2txt(so.content)}\n\nDe *1 a 5*, que nota você dá para o atendimento? Responda só com o número.\nSe o problema continuar, é só escrever aqui que reabrimos.`);
        mail(so.items_id, c.email, 'chamado_resolvido', { nome_completo: c.nome, assunto_chamado: tk.name || '', solucao: html2txt(so.content) });
      }
    }
  }
} finally { await fechar(); }
return saida.map(j => ({ json: j }));"""

n = [
    note("## 🔔 Avisos do GLPI → WhatsApp e e-mail\nO GLPI chama este fluxo quando um chamado é criado, muda de situação, recebe resposta do técnico ou é resolvido.\n- **Odilon** recebe todo chamado novo (com prazo e link).\n- **Cliente** recebe: em atendimento, pendente, respostas públicas do técnico (acompanhamentos não privados) e a solução com o pedido de **nota 1 a 5**.\n\nO GLPI envia os avisos a cada ~1 min (tarefa automática *queuedwebhook*).\n1. Preencha o **⚙️ CONFIG**.\n2. Credencial **WAHA API** no nó de envio.\n3. No GLPI, os webhooks apontam para `http://n8n:5678/webhook/glpi-evento?tipo=...` (criados pelo `configurar_glpi.py`).", [-80, -400], 560, 340),
    node("Aviso do GLPI", "n8n-nodes-base.webhook", 2, [0, 0], {"httpMethod": "POST", "path": "glpi-evento", "options": {}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "glpi-evento"))),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_GLPI}),
    node("Montar mensagens", "n8n-nodes-base.code", 2, [440, 0], {"jsCode": LOGICA_AVISOS}),
    node("WhatsApp ou e-mail?", "n8n-nodes-base.if", 2, [660, 0], {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": "={{ $json.tipo }}", "rightValue": "wpp",
                                       "operator": {"type": "string", "operation": "equals"}}],
                       "combinator": "and"}, "options": {}}),
    waha_send("Enviar WhatsApp", [880, -100], "$json.chat", "$json.texto"),
    node("Enviar e-mail (Carteiro)", "n8n-nodes-base.httpRequest", 4.2, [880, 100], {
        "method": "POST", "url": "={{ $('⚙️ CONFIG').first().json.carteiro_url }}",
        "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json.email) }}",
        "options": {"timeout": 60000}}, onError="continueRegularOutput"),
]
save("glpi-avisos.json", wf("Cajubyte – Avisos do GLPI", n, [
    ("Aviso do GLPI", "⚙️ CONFIG"), ("⚙️ CONFIG", "Montar mensagens"), ("Montar mensagens", "WhatsApp ou e-mail?"),
    ("WhatsApp ou e-mail?", "Enviar WhatsApp", 0), ("WhatsApp ou e-mail?", "Enviar e-mail (Carteiro)", 1)]))
print("ok glpi")

# ================================================================ 8) FILA DO ATENDENTE (painel + extensão)
IDS["fila-atendimento.json"] = "CjbFilaAtendimento"
_PAINEL = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fila-atendimento", "painel.html"), encoding="utf-8").read()

CONFIG_FILA = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  // Cada empresa tem a SUA chave (longa e aleatória: `openssl rand -hex 16`). Com a chave de uma empresa
  // só se vê e só se mexe na fila DELA. Use a mesma chave no atendente dessa empresa (fila_chave) e na extensão.
  empresas: [
    { id: 'cafe-exemplo', nome: 'Café Exemplo', chave: 'TROQUE-ESTA-CHAVE' },
  ],
  atendentes: 1,                // quantas pessoas atendem ao mesmo tempo (divide a estimativa)
  media_ultimos: 20,            // a espera média usa os últimos N atendimentos
  alerta_amarelo_min: 5,        // cartão fica amarelo depois de X min esperando
  alerta_vermelho_min: 15,      // e vermelho (piscando) depois de Y min
  expira_horas: 8,              // quem ficou esquecido na fila sai sozinho depois disso (não conta na média)
  desfazer_ate_min: 60,         // até quantos minutos depois dá para desfazer um "Atendido"/"remover"
  historico_max: 2000,          // quantos registros o histórico guarda (os mais antigos saem)
  // ---- SUSPENSÃO (cliente com mensalidade atrasada) ----
  situacao_url: 'http://localhost:5678/webhook/cajubyte-situacao',  // robô "Situação dos clientes" (não mude)
  situacao_segredo: 'TROQUE-ESTE-SEGREDO',   // o mesmo segredo do robô "Situação dos clientes"
  entrada: $input.first().json,
}}];"""

LOGICA_FILA = r"""// Guarda a fila e calcula os tempos. Não precisa mexer aqui.
const cfg = $input.first().json; const w = cfg.entrada || {};
const q = { ...(w.query || {}), ...(w.body && typeof w.body === 'object' ? w.body : {}) };
// IMPORTANTE: só consultar (painel a cada 5 s, extensão a cada 20 s) NÃO pode gravar nada na memória do robô.
// O n8n regrava a memória inteira no fim de toda execução que mexe nela; uma consulta que gravasse
// apagaria quem entrou na fila no mesmo instante. Por isso, abaixo, só se escreve quando algo muda de verdade.
const G = $getWorkflowStaticData('global'); if (!G.filas) G.filas = {}; if (!G.falhas) G.falhas = {};
const LEITURA = ['painel', 'dados', 'historico'].includes(q.acao || 'painel');
const agora = Date.now();
const resp = (o, status = 200, ctype = 'application/json; charset=utf-8') =>
  [{ json: { status, ctype, corpo: typeof o === 'string' ? o : JSON.stringify(o) } }];
// --- segurança: chave por empresa + bloqueio de quem erra muito ---
const h = w.headers || {};
// IP de quem chamou: o do Cloudflare ou o ÚLTIMO do x-forwarded-for (posto pelo nosso proxy; o 1º pode ser falsificado).
// Chamadas internas (atendente → fila, sem proxy) não entram no bloqueio.
const xff = String(h['x-forwarded-for'] || '').split(',').map(x => x.trim()).filter(Boolean);
const ip = String(h['cf-connecting-ip'] || xff[xff.length - 1] || '');
const f = ip ? G.falhas[ip] : null;
if (f && f.ate > agora) return resp({ erro: 'muitas tentativas erradas; tente mais tarde' }, 429);
const iguais = (a, b) => { a = String(a); b = String(b); let d = a.length ^ b.length; for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i) || 0) ^ (b.charCodeAt(i) || 0); return d === 0; };
const emp = (cfg.empresas || []).find(e => e.chave && e.chave.length >= 16 && e.chave !== 'TROQUE-ESTA-CHAVE' && iguais(e.chave, q.chave || ''));
if (!emp) {
  const r = (f && agora - f.desde < 15 * 60e3) ? f : { n: 0, desde: agora };
  r.n++; if (r.n >= 10) r.ate = agora + 15 * 60e3; if (ip) G.falhas[ip] = r;
  return resp({ erro: 'chave inválida' }, 401);
}
if (ip && G.falhas[ip]) delete G.falhas[ip];
for (const k of Object.keys(G.falhas)) if (agora - G.falhas[k].desde > 3600e3) delete G.falhas[k];   // só apaga se houver antigos
// --- empresa suspensa (mensalidade atrasada): painel mostra o aviso e a fila não aceita ninguém ---
const _norm = (t) => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const _G = $getWorkflowStaticData('global');
const estaSuspenso = async (nome) => {
  if (!cfg.situacao_url || !cfg.situacao_segredo || cfg.situacao_segredo === 'TROQUE-ESTE-SEGREDO') return false;
  // consultas renovam a memória da situação no máximo a cada 5 min; ações (entrar, atendido...) a cada 1 min
  if (!_G.sit || Date.now() - _G.sit.em > (LEITURA ? 300e3 : 60e3)) {
    try {
      const r = await this.helpers.httpRequest({ method: 'POST', url: cfg.situacao_url, json: true, timeout: 4000,
        body: { segredo: cfg.situacao_segredo, acao: 'consultar' } });
      _G.sit = { em: Date.now(), lista: r.suspensos || [] };
    } catch (err) { if (!_G.sit) return false; }
  }
  return (_G.sit.lista || []).includes(_norm(nome));
};
if (await estaSuspenso(emp.nome)) {
  if ((q.acao || 'painel') === 'painel') return resp('<!doctype html><meta charset="utf-8"><title>Serviço suspenso</title>' +
    '<body style="font-family:sans-serif;background:#FFF6E9;color:#12263F;text-align:center;padding:60px 20px">' +
    '<h1>⛔ Fila suspensa</h1><p>O serviço de fila de atendimento está suspenso por pendência na mensalidade.</p>' +
    '<p>Fale com a Cajubyte para reativar.</p></body>', 403, 'text/html; charset=utf-8');
  return resp({ ok: false, suspenso: true, erro: 'Serviço suspenso por pendência na mensalidade. Fale com a Cajubyte.' }, 403);
}
let st = G.filas[emp.id];   // a fila SÓ desta empresa
if (!st) { st = { fila: [], hist: [] }; if (!LEITURA) G.filas[emp.id] = st; }
cfg.empresa = emp.nome;
const acao = q.acao || 'painel';
if (acao === 'painel') return resp(__PAINEL__, 200, 'text/html; charset=utf-8');

// histórico: { id, chat, nome, fone, mensagem, entrou, saiu, resultado: atendido|removido|expirou, por, desfeito }
const registra = (p, resultado) => {
  st.hist.push({ id: p.id, chat: p.chat, nome: p.nome, fone: p.fone, mensagem: p.mensagem, entrou: p.entrou,
                 saiu: agora, resultado, por: resultado === 'expirou' ? 'automático' : (q.por || 'painel') });
  st.hist = st.hist.slice(-(cfg.historico_max || 2000));
};
const expirados = st.fila.filter(p => agora - p.entrou >= (cfg.expira_horas || 8) * 3600e3);
if (expirados.length) {   // raro: só grava quando alguém esquecido na fila passou do tempo
  for (const x of expirados) registra(x, 'expirou');
  st.fila = st.fila.filter(p => !expirados.includes(p));
}
const acha = () => st.fila.find(p => (q.id && p.id === q.id) || (q.chat && p.chat === q.chat));
const tira = (p) => { st.fila = st.fila.filter(x => x !== p); };
let p = null, desfazer = null;
if (acao === 'entrar') {
  p = st.fila.find(x => q.chat && x.chat === q.chat);
  if (!p) { p = { id: agora.toString(36) + Math.random().toString(36).slice(2, 6), chat: q.chat || '', nome: String(q.nome || '').slice(0, 60),
                  fone: String(q.fone || '').replace(/\D/g, ''), mensagem: String(q.mensagem || '').slice(0, 200), entrou: agora };
              st.fila.push(p); }
} else if (acao === 'atendido' || acao === 'remover') {
  p = acha(); if (p) { tira(p); registra(p, acao === 'atendido' ? 'atendido' : 'removido'); desfazer = { id: p.id, nome: p.nome, resultado: acao }; }
} else if (acao === 'desfazer') {
  // volta a pessoa para a fila, na posição original (pela hora em que entrou); o registro sai das contas
  const h = [...st.hist].reverse().find(x => x.id === q.id && !x.desfeito && x.resultado !== 'expirou');
  if (!h) return resp({ ok: false, erro: 'nada para desfazer' }, 404);
  if (agora - h.saiu > (cfg.desfazer_ate_min || 60) * 60e3) return resp({ ok: false, erro: 'passou do prazo para desfazer' }, 409);
  h.desfeito = agora; h.desfeito_por = q.por || 'painel';
  if (!st.fila.some(x => x.id === h.id || (h.chat && x.chat === h.chat))) {
    st.fila.push({ id: h.id, chat: h.chat, nome: h.nome, fone: h.fone, mensagem: h.mensagem, entrou: h.entrou });
    st.fila.sort((a, b) => a.entrou - b.entrou);
  }
}

const n = Math.max(1, Number(cfg.atendentes) || 1);
const validos = st.hist.filter(h => (h.resultado || 'atendido') === 'atendido' && !h.desfeito);
const esperas = validos.slice(-(cfg.media_ultimos || 20)).map(h => (h.saiu - h.entrou) / 60000);
const media = esperas.length ? esperas.reduce((a, b) => a + b, 0) / esperas.length : null;
const dia = (ms) => new Date(ms).toLocaleDateString('pt-BR', { timeZone: 'America/Sao_Paulo' });
const dados = {
  empresa: cfg.empresa, atendentes: n, agora,
  media_min: media == null ? null : Math.round(media * 10) / 10,
  estimativa_proximo_min: media == null ? null : Math.round((st.fila.length + 1) * media / n),
  atendidos_hoje: validos.filter(h => dia(h.saiu) === dia(agora)).length,
  desfazer_ate_min: cfg.desfazer_ate_min || 60,
  alerta_amarelo_min: cfg.alerta_amarelo_min || 5, alerta_vermelho_min: cfg.alerta_vermelho_min || 15,
  fila: st.fila.map(({ id, nome, fone, mensagem, entrou }) => ({ id, nome, fone, mensagem, entrou })),
};
if (acao === 'entrar' && p) {
  const pos = st.fila.indexOf(p) + 1;
  const est = media == null ? null : Math.max(1, Math.round(pos * media / n));
  dados.posicao = pos;
  dados.texto_posicao = `📋 Você é o *${pos}º* da fila.` + (est ? ` Tempo estimado de espera: *cerca de ${est} min*.` : '');
}
if (desfazer) dados.desfazer = desfazer;
if (acao === 'historico') {
  // ?dias=1 (hoje) | 2 (hoje e ontem) | 7 | 30
  const dias = Math.min(90, Math.max(1, Number(q.dias) || 1));
  const ini = new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' })); ini.setHours(0, 0, 0, 0);
  const desde = agora - ((new Date(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' })) - ini) + (dias - 1) * 864e5);
  dados.historico = st.hist.filter(h => h.saiu >= desde).reverse()
    .map(({ id, nome, fone, mensagem, entrou, saiu, resultado, por, desfeito }) =>
      ({ id, nome, fone, mensagem, entrou, saiu, resultado: resultado || 'atendido', por, desfeito: !!desfeito }));
}
return resp({ ok: true, ...dados });"""
LOGICA_FILA = LOGICA_FILA.replace("__PAINEL__", json.dumps(_PAINEL))

n = [
    note("## 🙋 Fila do atendente\nQuando o cliente escolhe **Falar com uma pessoa** no atendente, ele entra nesta fila e recebe a **posição** e o **tempo estimado**.\nQuando alguém da equipe responde pelo celular, ele sai da fila sozinho (ou clique **Atendido** no painel).\n\n**Painel:** `https://SEU-N8N/webhook/fila-atendimento?chave=SUA-CHAVE` (abra no PC da recepção ou use a extensão).\n1. Preencha o **⚙️ CONFIG** (troque a chave!).\n2. No atendente, preencha `fila_url` e `fila_chave`.\n3. Ative os dois fluxos.\n\nVários clientes no mesmo n8n: troque o caminho dos 2 webhooks (ex.: `fila-cafe` e `fila-cafe-acao`).", [-80, -380], 520, 320),
    node("Painel / dados (GET)", "n8n-nodes-base.webhook", 2, [0, 0],
         {"httpMethod": "GET", "path": "fila-atendimento", "responseMode": "responseNode", "options": {"allowedOrigins": "*"}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "fila-atendimento"))),
    node("Ações (POST)", "n8n-nodes-base.webhook", 2, [0, 200],
         {"httpMethod": "POST", "path": "fila-atendimento-acao", "responseMode": "responseNode", "options": {"allowedOrigins": "*"}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "fila-atendimento-acao"))),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [240, 100], {"jsCode": CONFIG_FILA}),
    node("Fila", "n8n-nodes-base.code", 2, [460, 100], {"jsCode": LOGICA_FILA}),
    node("Responder", "n8n-nodes-base.respondToWebhook", 1.1, [680, 100], {
        "respondWith": "text", "responseBody": "={{ $json.corpo }}",
        "options": {"responseCode": "={{ $json.status }}", "responseHeaders": {"entries": [
            {"name": "Content-Type", "value": "={{ $json.ctype }}"},
            {"name": "Access-Control-Allow-Origin", "value": "*"},
            {"name": "Cache-Control", "value": "no-store"}]}}}),
]
save("fila-atendimento.json", wf("Cajubyte – Fila do atendente (painel)", n, [
    ("Painel / dados (GET)", "⚙️ CONFIG"), ("Ações (POST)", "⚙️ CONFIG"), ("⚙️ CONFIG", "Fila"), ("Fila", "Responder")]))
print("ok fila")

# ================================================================ 9) SITUAÇÃO DOS CLIENTES (quem está suspenso)
IDS["situacao-clientes.json"] = "CjbSituacaoClientes"
CONFIG_SITUACAO = r"""// ====== PREENCHA AQUI (uma vez só) ======
return [{ json: {
  segredo: 'TROQUE-ESTE-SEGREDO',   // `openssl rand -hex 16`. O MESMO vai em situacao_segredo (mensalidades, fila e suporte GLPI)
  entrada: $input.first().json,
}}];"""
LOGICA_SITUACAO = r"""// Guarda quem está suspenso (quem manda é o robô de Mensalidades, a partir da planilha Clientes). Não precisa mexer aqui.
const cfg = $input.first().json; const b = (cfg.entrada || {}).body || {};
const G = $getWorkflowStaticData('global'); G.suspensos = G.suspensos || {};
const resp = (o, status = 200) => [{ json: { status, corpo: JSON.stringify(o) } }];
const seg = String(cfg.segredo || '');
if (seg.length < 16 || seg === 'TROQUE-ESTE-SEGREDO' || String(b.segredo || '') !== seg) return resp({ erro: 'segredo inválido' }, 401);
const _norm = (t) => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
if (b.acao === 'definir') {
  const novo = {};
  for (const nome of (b.suspensos || [])) { const k = _norm(nome); if (k) novo[k] = G.suspensos[k] || { nome: String(nome), desde: new Date().toISOString() }; }
  G.suspensos = novo; G.atualizado = new Date().toISOString();
}
return resp({ ok: true, suspensos: Object.keys(G.suspensos), detalhes: Object.values(G.suspensos), atualizado: G.atualizado || null });"""
n = [
    note("## ⛔ Situação dos clientes\nGuarda **quem está suspenso** por mensalidade atrasada. Quem atualiza é o robô **Mensalidades e suspensão** (a partir da planilha *Clientes*).\nA **fila** e o **suporte (GLPI)** consultam aqui antes de atender.\n\n1. Troque o `segredo` no ⚙️ CONFIG (`openssl rand -hex 16`).\n2. Use o mesmo em `situacao_segredo` nos outros 3 robôs.\n3. Deixe **ativo**.", [-80, -340], 480, 280),
    node("Pedido interno (POST)", "n8n-nodes-base.webhook", 2, [0, 0],
         {"httpMethod": "POST", "path": "cajubyte-situacao", "responseMode": "responseNode", "options": {}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "cajubyte-situacao"))),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_SITUACAO}),
    node("Situação", "n8n-nodes-base.code", 2, [440, 0], {"jsCode": LOGICA_SITUACAO}),
    node("Responder", "n8n-nodes-base.respondToWebhook", 1.1, [660, 0], {
        "respondWith": "text", "responseBody": "={{ $json.corpo }}",
        "options": {"responseCode": "={{ $json.status }}", "responseHeaders": {"entries": [
            {"name": "Content-Type", "value": "application/json; charset=utf-8"}, {"name": "Cache-Control", "value": "no-store"}]}}}),
]
save("situacao-clientes.json", wf("Cajubyte – Situação dos clientes (suspensão)", n, [
    ("Pedido interno (POST)", "⚙️ CONFIG"), ("⚙️ CONFIG", "Situação"), ("Situação", "Responder")]))
print("ok situacao")

# ================================================================ 10) MONITORAMENTO DOS PCs (vigia + painel central)
# Os dados ficam em 2 TABELAS do n8n (Data tables), que aguentam vários PCs mandando relatório ao mesmo tempo:
#   monitor_pcs       : pc_id | emp_id | dados (JSON)          — um registro por PC
#   monitor_mudancas  : em | emp_id | pc_id | pc | empresa | texto | quem | grave   — histórico de mudanças
IDS["monitor-pcs.json"] = "CjbMonitorPcs"
IDS["monitor-pcs-preparar.json"] = "CjbMonitorPcsPrep"
_PAINEL_PCS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "monitor-pcs", "painel.html"), encoding="utf-8").read()
T_PCS, T_LOG = "monitor_pcs", "monitor_mudancas"  # nomes que não começam um com o outro (o n8n acha a tabela pelo nome)

CONFIG_PCS = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  // Uma linha por empresa, cada uma com a SUA chave (`openssl rand -hex 16`). A chave vai no instalador do vigia
  // (-Chave) e no link do painel do cliente. Nome IGUAL ao da planilha Clientes (para a suspensão).
  empresas: [
    { id: 'cafe-exemplo', nome: 'Café Exemplo', chave: 'TROQUE-ESTA-CHAVE' },
  ],
  chave_admin: 'TROQUE-ESTA-CHAVE-ADMIN',   // SÓ a Cajubyte: painel com TODOS os clientes. Nunca entregue a cliente
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  whatsapp_odilon: '5579999999999@c.us',    // recebe os avisos
  sem_contato_horas: 72,     // PC sem dar sinal por mais que isso => aviso (72 h cobre o fim de semana)
  avisar_atencao: false,     // true = avisa também os amarelos (⚠️). Falso = só no painel
  avisar_servicos: false,    // true = avisa todo serviço novo instalado (muitos vêm do Windows Update)
  avisos_de: 7, avisos_ate: 21,   // fora desse horário, só o que é GRAVE chega na hora; o resto chega às 7h
  guardar_mudancas_dias: 90, // histórico de mudanças apagado depois disso
  // programas que merecem alerta especial (muito usados em golpes de "acesso remoto")
  programas_suspeitos: ['anydesk', 'teamviewer', 'rustdesk', 'ultraviewer', 'supremo', 'ammyy', 'remote utilities', 'splashtop', 'screenconnect', 'quick assist'],
  // botão "Acesso remoto" no painel: 'id-da-empresa/NOME-DO-PC': 'link do MeshCentral'
  acesso_remoto: {
    // 'cafe-exemplo/PC-RECEPCAO': 'https://mesh.cajubyte.com.br/?gotonode=XXXX',
  },
  // ---- GLPI: cada PC entra SOZINHO em Parque > Computadores, na entidade da empresa (vazio = desligado) ----
  // A entidade é a que tem o MESMO nome da empresa acima (ou ponha glpi_entidade: 'Nome no GLPI' na linha da empresa).
  // Atualiza na 1ª vez, quando muda algo do equipamento e 1 vez por dia.
  glpi_url: '',                       // ex. 'http://glpi/apirest.php' (o mesmo do robô de suporte)
  glpi_app_token: '', glpi_user_token: '',
  situacao_url: 'http://localhost:5678/webhook/cajubyte-situacao',
  situacao_segredo: 'TROQUE-ESTE-SEGREDO',
  entrada: $input.first().json,
}}];"""

# trecho comum aos nós de código
COMUM_PCS = r"""const cfg = $('⚙️ CONFIG').first().json;
const G = $getWorkflowStaticData('global'); G.falhas = G.falhas || {}; G.pendentes = G.pendentes || [];
const agora = Date.now();
const _norm = (t) => String(t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const estaSuspenso = async (nome) => {
  if (!cfg.situacao_url || !cfg.situacao_segredo || cfg.situacao_segredo === 'TROQUE-ESTE-SEGREDO') return false;
  if (!G.sit || agora - G.sit.em > 60e3) {
    try { const r = await this.helpers.httpRequest({ method: 'POST', url: cfg.situacao_url, json: true, timeout: 4000,
            body: { segredo: cfg.situacao_segredo, acao: 'consultar' } }); G.sit = { em: agora, lista: r.suspensos || [] }; }
    catch (err) { if (!G.sit) return false; }
  }
  return (G.sit.lista || []).includes(_norm(nome));
};
// avisos: fora do horário só os graves saem na hora; o resto espera o horário
const _hora = Number(new Date().toLocaleString('en-US', { timeZone: 'America/Sao_Paulo', hour: 'numeric', hour12: false })) % 24;
const noHorario = _hora >= (cfg.avisos_de ?? 7) && _hora < (cfg.avisos_ate ?? 21);
const entrega = (lista) => {
  const ja = [];
  for (const a of lista) (a.grave || noHorario ? ja : G.pendentes).push(a.texto);
  if (noHorario && G.pendentes.length) { ja.unshift(...G.pendentes); G.pendentes = []; }
  G.pendentes = G.pendentes.slice(-100);
  return ja;
};
const logs = [];
const registra = (p, texto, quem, grave, em) => logs.push({ em: em || agora, emp_id: p.emp_id, pc_id: p.pc_id, pc: p.pc, empresa: p.empresa,
  texto: String(texto).slice(0, 300), quem: String(quem || '').slice(0, 80), grave: !!grave });
const ler = (row) => { try { return JSON.parse(row.dados || '{}'); } catch (e) { return {}; } };
"""

CONFERIR_PCS = COMUM_PCS + r"""// Confere a chave e decide o caminho. Não precisa mexer aqui.
const w = cfg.entrada || {};
const url = String(w.webhookUrl || '');
const origem = !w.headers ? 'relogio' : (url.includes('cajubyte-pcs-painel') ? 'web' : 'relatorio');
const responde = (o, status = 200, ctype = 'application/json; charset=utf-8') =>
  [{ json: { etapa: 'responder', status, ctype, corpo: typeof o === 'string' ? o : JSON.stringify(o) } }];
if (origem === 'relogio') return [{ json: { etapa: 'relogio' } }];
const h = w.headers || {};
const xff = String(h['x-forwarded-for'] || '').split(',').map(x => x.trim()).filter(Boolean);
const ip = String(h['cf-connecting-ip'] || xff[xff.length - 1] || '');
for (const k of Object.keys(G.falhas)) if (agora - G.falhas[k].desde > 3600e3) delete G.falhas[k];
const fl = ip ? G.falhas[ip] : null;
if (fl && fl.ate > agora) return responde({ erro: 'muitas tentativas erradas; tente mais tarde' }, 429);
const iguais = (a, b) => { a = String(a); b = String(b); let d = a.length ^ b.length; for (let i = 0; i < Math.max(a.length, b.length); i++) d |= (a.charCodeAt(i) || 0) ^ (b.charCodeAt(i) || 0); return d === 0; };
const boa = (c) => c && String(c).length >= 16 && !String(c).startsWith('TROQUE');
const q = origem === 'web' ? (w.query || {}) : ((w.body && typeof w.body === 'object') ? w.body : {});
let admin = false, emp = null;
if (boa(cfg.chave_admin) && iguais(cfg.chave_admin, q.chave || '')) admin = true;
else emp = (cfg.empresas || []).find(e => boa(e.chave) && iguais(e.chave, q.chave || '')) || null;
if (!admin && !emp) {
  const r = (fl && agora - fl.desde < 15 * 60e3) ? fl : { n: 0, desde: agora };
  r.n++; if (r.n >= 10) r.ate = agora + 15 * 60e3; if (ip) G.falhas[ip] = r;
  return responde({ erro: 'chave inválida' }, 401);
}
if (ip) delete G.falhas[ip];

if (origem === 'web') {
  const acao = q.acao || 'painel';
  if (emp && await estaSuspenso(emp.nome)) {
    if (acao === 'painel') return responde('<!doctype html><meta charset="utf-8"><title>Suspenso</title><body style="font-family:sans-serif;background:#FFF7EC;color:#12263F;text-align:center;padding:60px 20px"><h1>⛔ Monitoramento suspenso</h1><p>Suspenso por pendência na mensalidade. Fale com a Cajubyte para reativar.</p></body>', 403, 'text/html; charset=utf-8');
    return responde({ erro: 'suspenso' }, 403);
  }
  if (acao === 'painel') return responde(__PAINEL__, 200, 'text/html; charset=utf-8');
  // admin: filtro "like %" pega todas as empresas; empresa: só o id dela
  return [{ json: { etapa: 'dados', admin, emp_id: admin ? '%' : emp.id, empresa: emp ? emp.nome : null } }];
}
// relatório do vigia (POST) ou "esquecer PC" (painel do admin)
if (q.acao === 'esquecer') {
  if (!admin) return responde({ erro: 'só a Cajubyte pode esquecer um PC' }, 403);
  if (!q.pc_id) return responde({ erro: 'faltou o PC' }, 400);
  return [{ json: { etapa: 'esquecer', pc_id: String(q.pc_id) } }];
}
if (!emp) return responde({ erro: 'use a chave da empresa no vigia' }, 400);
if (!q.pc_id || !q.pc) return responde({ erro: 'relatório incompleto' }, 400);
return [{ json: { etapa: 'relatorio', pc_id: emp.id + ':' + String(q.pc_id).replace(/[^\w-]/g, '').slice(0, 64), emp_id: emp.id, empresa: emp.nome,
  rel: { pc: q.pc, usuario: q.usuario, itens: q.itens, programas: q.programas, eventos: q.eventos, hw: q.hw } } }];"""
CONFERIR_PCS = CONFERIR_PCS.replace("__PAINEL__", json.dumps(_PAINEL_PCS))

COMPARAR_PCS = COMUM_PCS + r"""// Compara o relatório com a vez anterior e monta avisos e mudanças. Não precisa mexer aqui.
const c = $('Conferir pedido').first().json, b = c.rel || {};
const ant = $input.first().json.dados ? ler($input.first().json) : null;
const STS = ['ok', 'atencao', 'problema', 'info'];
const itens = (Array.isArray(b.itens) ? b.itens : []).slice(0, 80).map(i => ({ area: String(i.area || '').slice(0, 40),
  item: String(i.item || '').slice(0, 80), valor: String(i.valor ?? '').slice(0, 200), status: STS.includes(i.status) ? i.status : 'info' }));
const programas = [...new Set((Array.isArray(b.programas) ? b.programas : []).map(x => String(x).slice(0, 120)))].slice(0, 500);
const eventos = (Array.isArray(b.eventos) ? b.eventos : []).slice(0, 60);
const p = { pc_id: c.pc_id, emp_id: c.emp_id, empresa: c.empresa, pc: String(b.pc).slice(0, 60), usuario: String(b.usuario || '').slice(0, 80),
  ultimo: agora, itens, programas, avisado_off: false,
  resumo: { problema: itens.filter(i => i.status === 'problema').length, atencao: itens.filter(i => i.status === 'atencao').length } };
const limpaQuem = (q) => /(^|\\)(SYSTEM|SISTEMA)$/i.test(String(q || '')) || String(q || '') === 'S-1-5-18' ? 'Windows (sistema)' : String(q || '').replace(/^[^\\]+\\/, '');
const susp = (nome) => (cfg.programas_suspeitos || []).some(s => nome.toLowerCase().includes(s));
const linhas = []; let grave = false;
if (!ant) {
  registra(p, 'Entrou no monitoramento', '', false);
  linhas.push('🆕 Entrou no monitoramento');
  for (const i of itens) if (i.status === 'problema') linhas.push(`⛔ ${i.item}: ${i.valor}`);
  for (const x of programas.filter(susp)) linhas.push(`🚩 Tem programa de acesso remoto: ${x}`);
} else {
  if (ant.avisado_off) { linhas.push('🔌 Voltou a dar sinal'); registra(p, 'Voltou a dar sinal', '', false); }
  const antes = Object.fromEntries((ant.itens || []).map(i => [i.area + '|' + i.item, i.status]));
  for (const i of itens) {
    const s0 = antes[i.area + '|' + i.item];
    if (i.status === 'problema' && s0 !== 'problema') { linhas.push(`⛔ ${i.item}: ${i.valor}`); registra(p, `${i.item}: ${i.valor}`, '', true); }
    else if (i.status === 'atencao' && s0 !== 'atencao' && s0 !== 'problema') { if (cfg.avisar_atencao) linhas.push(`⚠️ ${i.item}: ${i.valor}`); registra(p, `${i.item}: ${i.valor}`, '', false); }
    else if (s0 === 'problema' && i.status === 'ok') { linhas.push(`✅ Resolvido: ${i.item}`); registra(p, `Resolvido: ${i.item}`, '', false); }
  }
  const antP = new Set(ant.programas || []), agoraP = new Set(programas);
  const quemInstalou = (nome) => { const e = eventos.find(e => e.tipo === 'programa' && String(e.texto || '').toLowerCase().includes(nome.toLowerCase().slice(0, 20))); return e ? limpaQuem(e.quem) : ''; };
  for (const x of programas.filter(x => !antP.has(x)).slice(0, 20)) {
    const qm = quemInstalou(x), s = susp(x);
    registra(p, `Programa instalado: ${x}`, qm, s);
    linhas.push(`${s ? '🚩 *ACESSO REMOTO* instalado' : '📦 Programa instalado'}: ${x}${qm ? ' (por ' + qm + ')' : ''}`); if (s) grave = true;
  }
  for (const x of (ant.programas || []).filter(x => !agoraP.has(x)).slice(0, 20)) registra(p, `Programa removido: ${x}`, '', false);
}
for (const e of eventos) {
  if (e.tipo === 'programa') continue;   // já tratado na comparação de programas
  const qm = limpaQuem(e.quem), em = Date.parse(e.quando) || agora;
  registra(p, e.texto, qm, e.grave, em);
  if (e.grave || (e.tipo === 'servico' && cfg.avisar_servicos)) { linhas.push(`${e.grave ? '🚨' : '🔧'} ${e.texto}${qm ? ' (por ' + qm + ')' : ''}`); if (e.grave) grave = true; }
}
let avisos = [];
if (linhas.length && !(await estaSuspenso(c.empresa)))
  avisos = entrega([{ grave, texto: `🖥️ *${c.empresa}* – ${p.pc}${p.usuario ? ' (👤 ' + p.usuario + ')' : ''}\n` + linhas.slice(0, 25).join('\n') }]);
// dados do equipamento para o GLPI
const h = b.hw && typeof b.hw === 'object' ? b.hw : {}, t = (x, n = 120) => String(x ?? '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, n);
p.hw = { fabricante: t(h.fabricante, 80), modelo: t(h.modelo, 80), serie: t(h.serie, 60), so: t(h.so, 80), so_versao: t(h.so_versao, 40),
  cpu: t(h.cpu), ram_gb: Number(h.ram_gb) || 0, ip: t(h.ip, 45) };
p.glpi_em = ant ? ant.glpi_em || 0 : 0;
let glpi = null;
if (cfg.glpi_url && (h.so || h.modelo) && (!p.glpi_em || agora - p.glpi_em > 864e5 || JSON.stringify(p.hw) !== JSON.stringify(ant && ant.hw))) {
  const emp = (cfg.empresas || []).find(e => e.id === c.emp_id) || {};
  glpi = { ...p.hw, pc: p.pc, usuario: p.usuario.replace(/^[^\\]+\\/, ''), entidade: emp.glpi_entidade || c.empresa };
  p.glpi_em = agora;
}
const { pc_id, emp_id, ...dados } = p;
return [{ json: { salvar: [{ pc_id, emp_id, dados: JSON.stringify(dados) }], logs, avisos, glpi,
  status: 200, ctype: 'application/json; charset=utf-8', corpo: JSON.stringify({ ok: true }) } }];"""

GLPI_PCS = r"""// Coloca/atualiza o PC em Parque > Computadores do GLPI, na entidade da empresa. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json, s = $('Comparar').first().json.glpi;
if (!s || !cfg.glpi_url) return [];
""" + GLPI_HELPERS + r"""
const _norm = (t) => String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]/g, '');
const busca = (tipo, campo, valor) => lista(`/${tipo}?range=0-200&searchText[${campo}]=${encodeURIComponent(valor)}`);
const umId = async (tipo, nome) => {            // acha (ou cria) fabricante, modelo, sistema…
  if (!nome) return 0;
  const x = (await busca(tipo, 'name', nome)).find(i => _norm(i.name) === _norm(nome));
  return x ? x.id : ((await api('POST', `/${tipo}`, { input: { name: nome } })).id || 0);
};
try {
  const ent = ((await busca('Entity', 'name', s.entidade)).find(i => _norm(i.name) === _norm(s.entidade)) || { id: 0 }).id;
  const RUIM = ['', '0', 'default string', 'to be filled by o.e.m.', 'system serial number', 'none', 'n/a'];
  const serieOk = s.serie.length >= 4 && !RUIM.includes(s.serie.toLowerCase());
  // só procura DENTRO da entidade da empresa (um PC de um cliente nunca mexe no de outro)
  const achou = (await busca('Computer', serieOk ? 'serial' : 'name', serieOk ? s.serie : s.pc))
    .find(x => x.entities_id === ent && !x.is_deleted && (serieOk ? x.serial === s.serie : _norm(x.name) === _norm(s.pc)));
  const input = { name: s.pc, entities_id: ent, contact: s.usuario, serial: serieOk ? s.serie : '',
    manufacturers_id: await umId('Manufacturer', s.fabricante), computermodels_id: await umId('ComputerModel', s.modelo),
    comment: `🖥️ Monitorado pela Cajubyte (vigia do PC)${ent ? '' : '\n⚠️ Empresa "' + s.entidade + '" não encontrada no GLPI: mova para a entidade certa'}\n` +
      `Processador: ${s.cpu}\nMemória: ${s.ram_gb} GB\nIP: ${s.ip}\nÚltimo usuário: ${s.usuario}\n` +
      `Atualizado: ${new Date().toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo' })}` };
  let id = achou && achou.id;
  if (id) await api('PUT', `/Computer/${id}`, { input });
  else id = (await api('POST', '/Computer', { input })).id;
  if (id && s.so) {   // aba "Sistema operacional"
    const so = { itemtype: 'Computer', items_id: id, operatingsystems_id: await umId('OperatingSystem', s.so),
      operatingsystemversions_id: await umId('OperatingSystemVersion', s.so_versao), entities_id: ent };
    const ja = await lista(`/Computer/${id}/Item_OperatingSystem`);
    if (ja.length) await api('PUT', `/Item_OperatingSystem/${ja[0].id}`, { input: so }); else await api('POST', '/Item_OperatingSystem', { input: so });
  }
  await fechar();
  return [{ json: { glpi_id: id, novo: !achou, entidade: ent } }];
} catch (e) { await fechar(); return [{ json: { erro_glpi: String(e.message || e).slice(0, 300) } }]; }"""

SEM_CONTATO_PCS = COMUM_PCS + r"""// A cada hora: PCs que pararam de dar sinal + avisos que esperavam o horário. Não precisa mexer aqui.
const salvar = [], lista = [];
for (const it of $input.all()) {
  if (!it.json.pc_id) continue;
  const d = ler(it.json), horas = (agora - (d.ultimo || agora)) / 3600e3;
  if (horas >= (cfg.sem_contato_horas || 72) && !d.avisado_off) {
    d.avisado_off = true;
    const p = { pc_id: it.json.pc_id, emp_id: it.json.emp_id, pc: d.pc, empresa: d.empresa };
    registra(p, `Sem contato há ${Math.round(horas)} h`, '', false);
    if (!(await estaSuspenso(d.empresa))) lista.push({ texto: `💤 *${d.empresa}* – ${d.pc} está sem contato há ${Math.round(horas)} h (desligado, sem internet ou o vigia parou).` });
    salvar.push({ pc_id: it.json.pc_id, emp_id: it.json.emp_id, dados: JSON.stringify(d) });
  }
}
return [{ json: { salvar, logs, avisos: entrega(lista), apagar_antes_de: agora - (cfg.guardar_mudancas_dias || 90) * 864e5 } }];"""

MONTAR_PAINEL_PCS = COMUM_PCS + r"""// Junta os PCs e as mudanças para o painel. Não precisa mexer aqui.
const c = $('Conferir pedido').first().json;
const minha = (i) => c.admin || i.json.emp_id === c.emp_id;   // garante: empresa só vê o que é dela
const pcs = $('Ler PCs (painel)').all().filter(i => i.json.pc_id && minha(i)).map(i => {
  const d = ler(i.json);
  return { id: i.json.pc_id, empresa: d.empresa, pc: d.pc, usuario: d.usuario, ultimo: d.ultimo, itens: d.itens || [], resumo: d.resumo || {},
    programas_qtd: (d.programas || []).length, sem_contato: agora - d.ultimo > (cfg.sem_contato_horas || 72) * 3600e3,
    remoto: (cfg.acesso_remoto || {})[`${i.json.emp_id}/${d.pc}`] || null };
});
const log = $input.all().filter(i => i.json.texto && minha(i)).map(i => ({ em: Number(i.json.em), empresa: i.json.empresa, pc_id: i.json.pc_id, pc: i.json.pc,
  texto: i.json.texto, quem: i.json.quem, grave: !!i.json.grave }));
return [{ json: { status: 200, ctype: 'application/json; charset=utf-8',
  corpo: JSON.stringify({ ok: true, admin: !!c.admin, empresa: c.empresa, pcs, log }) } }];"""

def tabela(nome):
    return {"__rl": True, "mode": "name", "value": nome}
def filtro(coluna, cond, valor, tipo="allConditions"):
    return {"matchType": tipo, "filters": {"conditions": [{"keyName": coluna, "condition": cond, "keyValue": valor}]}}
def responder(nome, pos):
    return node(nome, "n8n-nodes-base.respondToWebhook", 1.1, pos, {
        "respondWith": "text", "responseBody": "={{ $json.corpo }}",
        "options": {"responseCode": "={{ $json.status }}", "responseHeaders": {"entries": [
            {"name": "Content-Type", "value": "={{ $json.ctype }}"},
            {"name": "Access-Control-Allow-Origin", "value": "*"},
            {"name": "Cache-Control", "value": "no-store"}]}}})
def se(nome, pos, etapa):
    return node(nome, "n8n-nodes-base.if", 2, pos, {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"}, "combinator": "and",
                       "conditions": [{"leftValue": "={{ $json.etapa }}", "rightValue": etapa,
                                       "operator": {"type": "string", "operation": "equals"}}]}, "options": {}})
def separa(nome, pos, campo, origem):
    return node(nome, "n8n-nodes-base.code", 2, pos, {"jsCode": f"return ($('{origem}').first().json.{campo} || []).map(x => ({{ json: {campo == 'avisos' and '{ texto: x }' or 'x'} }}));"})
def salvar_pc(nome, pos):
    return node(nome, "n8n-nodes-base.dataTable", 1.1, pos, {"resource": "row", "operation": "upsert", "dataTableId": tabela(T_PCS),
        **filtro("pc_id", "eq", "={{ $json.pc_id }}"), "columns": {"mappingMode": "autoMapInputData", "value": {}}, "options": {}})
def gravar_log(nome, pos):
    return node(nome, "n8n-nodes-base.dataTable", 1.1, pos, {"resource": "row", "operation": "insert", "dataTableId": tabela(T_LOG),
        "columns": {"mappingMode": "autoMapInputData", "value": {}}, "options": {"optimizeBulk": True}})

n = [
    note("## 🖥️ Monitoramento dos PCs\nCada PC roda o **vigia** (`scripts-windows/monitor/instalar-monitor.ps1`) a cada 2 h e manda um resumo para cá.\nComparamos com a vez anterior e avisamos o Odilon no WhatsApp **só quando muda** (problema novo, programa de acesso remoto, usuário virou administrador, vírus…).\n\n**Painel:** `https://SEU-N8N/webhook/cajubyte-pcs-painel?chave=CHAVE` (chave_admin = todos os clientes; chave da empresa = só os PCs dela).\n\n1. Rode **uma vez** o fluxo *Monitoramento – preparar tabelas*.\n2. Preencha o ⚙️ CONFIG (chaves novas!).\n3. Credencial **WAHA API** no nó *Avisar o Odilon*.\n4. Ative.", [-140, -460], 580, 360),
    node("Relatório do PC (POST)", "n8n-nodes-base.webhook", 2, [0, 0],
         {"httpMethod": "POST", "path": "cajubyte-pcs", "responseMode": "responseNode", "options": {"allowedOrigins": "*"}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "cajubyte-pcs"))),
    node("Painel (GET)", "n8n-nodes-base.webhook", 2, [0, 180],
         {"httpMethod": "GET", "path": "cajubyte-pcs-painel", "responseMode": "responseNode", "options": {"allowedOrigins": "*"}},
         webhookId=str(uuid.uuid5(uuid.NAMESPACE_URL, "cajubyte-pcs-painel"))),
    node("A cada hora", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 360],
         {"rule": {"interval": [{"field": "cronExpression", "expression": "5 * * * *"}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 180], {"jsCode": CONFIG_PCS}),
    node("Conferir pedido", "n8n-nodes-base.code", 2, [440, 180], {"jsCode": CONFERIR_PCS}),
    se("Responder já?", [660, 180], "responder"),
    responder("Responder", [880, 40]),
    se("É relatório?", [880, 260], "relatorio"),
    # --- relatório
    node("Ler PC anterior", "n8n-nodes-base.dataTable", 1.1, [1100, 120], {"resource": "row", "operation": "get", "dataTableId": tabela(T_PCS),
        **filtro("pc_id", "eq", "={{ $json.pc_id }}"), "returnAll": True}, alwaysOutputData=True),
    node("Comparar", "n8n-nodes-base.code", 2, [1320, 120], {"jsCode": COMPARAR_PCS}),
    responder("Responder ao vigia", [1540, -40]),
    separa("PC a salvar", [1540, 80], "salvar", "Comparar"), salvar_pc("Salvar PC", [1760, 80]),
    separa("Mudanças a gravar", [1540, 200], "logs", "Comparar"), gravar_log("Gravar mudanças", [1760, 200]),
    separa("Avisos do relatório", [1540, 320], "avisos", "Comparar"),
    node("Colocar no GLPI", "n8n-nodes-base.code", 2, [1760, -80], {"jsCode": GLPI_PCS}, onError="continueRegularOutput"),
    se("É painel?", [1100, 420], "dados"),
    # --- painel (dados)
    node("Ler PCs (painel)", "n8n-nodes-base.dataTable", 1.1, [1320, 400], {"resource": "row", "operation": "get", "dataTableId": tabela(T_PCS),
        **filtro("emp_id", "like", "={{ $json.emp_id }}"), "returnAll": True}, alwaysOutputData=True),
    node("Ler mudanças (painel)", "n8n-nodes-base.dataTable", 1.1, [1540, 400], {"resource": "row", "operation": "get", "dataTableId": tabela(T_LOG),
        **filtro("emp_id", "like", "={{ $('Conferir pedido').first().json.emp_id }}"), "returnAll": False, "limit": 300,
        "orderBy": True, "orderByColumn": "em", "orderByDirection": "DESC"}, alwaysOutputData=True, executeOnce=True),
    node("Montar painel", "n8n-nodes-base.code", 2, [1760, 400], {"jsCode": MONTAR_PAINEL_PCS}),
    responder("Responder ao painel", [1980, 400]),
    se("É esquecer?", [1320, 580], "esquecer"),
    node("Esquecer PC", "n8n-nodes-base.dataTable", 1.1, [1540, 560], {"resource": "row", "operation": "deleteRows", "dataTableId": tabela(T_PCS),
        **filtro("pc_id", "eq", "={{ $json.pc_id }}"), "options": {}}, alwaysOutputData=True),
    node("Pronto", "n8n-nodes-base.code", 2, [1760, 560], {"jsCode": "return [{ json: { status: 200, ctype: 'application/json; charset=utf-8', corpo: JSON.stringify({ ok: true }) } }];"}, executeOnce=True),
    responder("Responder esquecer", [1980, 560]),
    # --- relógio
    node("Ler todos os PCs", "n8n-nodes-base.dataTable", 1.1, [1540, 740], {"resource": "row", "operation": "get", "dataTableId": tabela(T_PCS), "returnAll": True}, alwaysOutputData=True),
    node("Sem contato?", "n8n-nodes-base.code", 2, [1760, 740], {"jsCode": SEM_CONTATO_PCS}),
    separa("PCs a marcar", [1980, 680], "salvar", "Sem contato?"), salvar_pc("Marcar sem contato", [2200, 680]),
    separa("Mudanças do relógio", [1980, 800], "logs", "Sem contato?"), gravar_log("Gravar do relógio", [2200, 800]),
    separa("Avisos do relógio", [1980, 920], "avisos", "Sem contato?"),
    node("Apagar mudanças antigas", "n8n-nodes-base.dataTable", 1.1, [2200, 920], {"resource": "row", "operation": "deleteRows", "dataTableId": tabela(T_LOG),
        **filtro("em", "lt", "={{ $('Sem contato?').first().json.apagar_antes_de }}"), "options": {}}, executeOnce=True, onError="continueRegularOutput"),
    waha_send("Avisar o Odilon", [2420, 400], "$('⚙️ CONFIG').first().json.whatsapp_odilon", "$json.texto"),
]
save("monitor-pcs.json", wf("Cajubyte – Monitoramento dos PCs", n, [
    ("Relatório do PC (POST)", "⚙️ CONFIG"), ("Painel (GET)", "⚙️ CONFIG"), ("A cada hora", "⚙️ CONFIG"),
    ("⚙️ CONFIG", "Conferir pedido"), ("Conferir pedido", "Responder já?"),
    ("Responder já?", "Responder"), ("Responder já?", "É relatório?", 1),
    ("É relatório?", "Ler PC anterior"), ("Ler PC anterior", "Comparar"),
    ("Comparar", "Responder ao vigia"), ("Responder ao vigia", "Colocar no GLPI"), ("Comparar", "PC a salvar"), ("PC a salvar", "Salvar PC"),
    ("Comparar", "Mudanças a gravar"), ("Mudanças a gravar", "Gravar mudanças"),
    ("Comparar", "Avisos do relatório"), ("Avisos do relatório", "Avisar o Odilon"),
    ("É relatório?", "É painel?", 1), ("É painel?", "Ler PCs (painel)"), ("Ler PCs (painel)", "Ler mudanças (painel)"),
    ("Ler mudanças (painel)", "Montar painel"), ("Montar painel", "Responder ao painel"),
    ("É painel?", "É esquecer?", 1), ("É esquecer?", "Esquecer PC"), ("Esquecer PC", "Pronto"), ("Pronto", "Responder esquecer"),
    ("É esquecer?", "Ler todos os PCs", 1), ("Ler todos os PCs", "Sem contato?"),
    ("Sem contato?", "PCs a marcar"), ("PCs a marcar", "Marcar sem contato"),
    ("Sem contato?", "Mudanças do relógio"), ("Mudanças do relógio", "Gravar do relógio"),
    ("Sem contato?", "Avisos do relógio"), ("Avisos do relógio", "Avisar o Odilon"),
    ("Sem contato?", "Apagar mudanças antigas")]))

# fluxo de preparo: cria as 2 tabelas (rode 1 vez; se já existirem, não faz nada)
def cria(nome, pos, tab, cols):
    return node(nome, "n8n-nodes-base.dataTable", 1.1, pos, {"resource": "table", "operation": "create", "tableName": tab,
        "columns": {"column": [{"name": c, "type": t} for c, t in cols]}, "options": {"createIfNotExists": True}})
n = [
    note("## 🧰 Preparar as tabelas do monitoramento\nClique em **Executar fluxo** uma vez. Cria as tabelas `monitor_pcs` e `monitor_mudancas` (se já existirem, não mexe).", [-60, -220], 420, 180),
    node("Clique para executar", "n8n-nodes-base.manualTrigger", 1, [0, 0], {}),
    cria("Tabela dos PCs", [220, 0], T_PCS, [("pc_id", "string"), ("emp_id", "string"), ("dados", "string")]),
    cria("Tabela das mudanças", [440, 0], T_LOG, [("em", "number"), ("emp_id", "string"), ("pc_id", "string"), ("pc", "string"),
                                                  ("empresa", "string"), ("texto", "string"), ("quem", "string"), ("grave", "boolean")]),
]
save("monitor-pcs-preparar.json", wf("Cajubyte – Monitoramento: preparar tabelas", n, [
    ("Clique para executar", "Tabela dos PCs"), ("Tabela dos PCs", "Tabela das mudanças")]))
print("ok monitor pcs")

# ================================================================ 11) BAIXA AUTOMÁTICA DE PAGAMENTOS (Asaas)
# Serve para as duas planilhas: "Cobrancas" (clientes da empresa) e "Clientes" (mensalidades da Cajubyte).
# 1) alguns dias antes do vencimento, cria a cobrança no Asaas (Pix, boleto ou cartão) e grava o link na planilha;
# 2) toda hora confere no Asaas quem pagou e marca pago = SIM sozinho (os robôs de cobrança/mensalidade param de cobrar).
IDS["baixa-pagamentos-asaas.json"] = "CjbBaixaAsaas001"
CONFIG_ASAAS = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  empresa: 'Loja Exemplo',
  // Asaas: TESTE = 'https://api-sandbox.asaas.com/v3'   |   DE VERDADE = 'https://api.asaas.com/v3'
  asaas_url: 'https://api-sandbox.asaas.com/v3',
  asaas_chave: 'COLE_AQUI_A_CHAVE_DO_ASAAS',   // Asaas > Integrações > Chaves de API
  planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA',
  aba: 'Cobrancas',   // ou 'Clientes' (mensalidades da Cajubyte)
  // colunas: cliente | whatsapp | cpf_cnpj | descricao (ou plano) | valor | vencimento (dd/mm/aaaa) | pago
  //          + o robô preenche: link_pagamento | asaas_id | pago_em | forma | obs
  gerar_dias_antes: 5,          // cria a cobrança no Asaas X dias antes do vencimento
  forma: 'UNDEFINED',           // UNDEFINED = o cliente escolhe Pix, boleto ou cartão | 'PIX' | 'BOLETO'
  multa_pct: 2, juros_mes_pct: 1,
  avisar_dono: true,
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  whatsapp_dono: '5579999999999@c.us',
}}];"""

LOGICA_ASAAS = r"""// Conversa com o Asaas: cria cobranças que estão chegando e confere quem pagou.
// Só devolve as linhas que mudaram (o próximo passo grava na planilha).
const cfg = $('⚙️ CONFIG').first().json;
const H = { access_token: cfg.asaas_chave, 'User-Agent': 'cajubyte-n8n', 'Content-Type': 'application/json' };
const api = async (method, path, body) => {
  try {
    return await this.helpers.httpRequest({ method, url: cfg.asaas_url + path, headers: H, body, json: true });
  } catch (e) {
    const d = e?.response?.body?.errors?.[0]?.description || e?.cause?.response?.data?.errors?.[0]?.description;
    throw new Error(d || e.message);
  }
};
if (!cfg.asaas_chave || /COLE_AQUI/.test(cfg.asaas_chave)) return [];
const tz = (d) => new Date(d.toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
const hoje = tz(new Date()); hoje.setHours(0, 0, 0, 0);
const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const br = (s) => { const [a, m, d] = String(s || '').slice(0, 10).split('-'); return d ? `${d}/${m}/${a}` : ''; };
const valorNum = (v) => typeof v === 'number' ? v : Number(String(v ?? '').replace(/[^\d,.-]/g, '').replace(/\.(?=\d{3}(\D|$))/g, '').replace(',', '.'));
const FORMAS = { PIX: 'Pix', BOLETO: 'Boleto', CREDIT_CARD: 'Cartão de crédito', DEBIT_CARD: 'Cartão de débito', UNDEFINED: 'Pix/boleto' };
const PAGO = ['RECEIVED', 'CONFIRMED', 'RECEIVED_IN_CASH'];
const clientes = {};   // cpf -> id no Asaas (para não procurar 2 vezes)
const out = [];
for (const it of $input.all()) {
  const r = it.json;
  if (!r.cliente || !r.row_number) continue;
  if (/^s/i.test(String(r.pago || '').trim())) continue;              // já está pago
  const muda = { row_number: r.row_number };
  try {
    if (r.asaas_id) {                                                // 1) já tem cobrança: pagou?
      const p = await api('GET', `/payments/${encodeURIComponent(r.asaas_id)}`);
      if (!p || !p.status) throw new Error('resposta inesperada ao conferir a cobrança');
      if (PAGO.includes(p.status)) {
        Object.assign(muda, { pago: 'SIM', pago_em: br(p.clientPaymentDate || p.paymentDate || p.confirmedDate) || br(iso(hoje)),
                              forma: p.status === 'RECEIVED_IN_CASH' ? 'Dinheiro (baixa manual no Asaas)' : (FORMAS[p.billingType] || p.billingType), obs: '' });
        out.push({ json: muda, pairedItem: it.pairedItem });
      } else if (['DELETED', 'REFUNDED'].includes(p.status) || p.deleted) {
        if (r.obs !== 'cobrança apagada/estornada no Asaas') out.push({ json: { ...muda, obs: 'cobrança apagada/estornada no Asaas' } });
      }
      continue;
    }
    const [dd, mm, aa] = String(r.vencimento || '').split('/').map(Number);  // 2) ainda não tem: está na hora de criar?
    if (!dd || !mm || !aa) continue;
    const venc = new Date(aa, mm - 1, dd);
    const faltam = Math.round((venc - hoje) / 864e5);
    if (faltam > Number(cfg.gerar_dias_antes ?? 5)) continue;
    const cpf = String(r.cpf_cnpj || '').replace(/\D/g, '');
    const valor = valorNum(r.valor);
    if (![11, 14].includes(cpf.length) || !valor) {
      const aviso = !valor ? 'falta o valor' : 'falta o CPF/CNPJ para gerar a cobrança';
      if (r.obs !== aviso) out.push({ json: { ...muda, obs: aviso } });
      continue;
    }
    let cid = clientes[cpf];
    if (!cid) {
      const achou = await api('GET', `/customers?cpfCnpj=${cpf}&limit=1`);
      cid = achou.data?.[0]?.id;
      if (!cid) {
        const fone = String(r.whatsapp || '').replace(/\D/g, '').replace(/^55(?=\d{10,11}$)/, '');
        const novo = await api('POST', '/customers', { name: String(r.cliente), cpfCnpj: cpf,
          ...(fone.length >= 10 ? { mobilePhone: fone } : {}), notificationDisabled: true });  // os avisos saem pelo nosso WhatsApp
        cid = novo.id;
      }
      if (!/^cus_/.test(String(cid || ''))) throw new Error('não consegui achar/criar o cliente');
      clientes[cpf] = cid;
    }
    const p = await api('POST', '/payments', {
      customer: cid, billingType: cfg.forma || 'UNDEFINED', value: valor,
      dueDate: iso(venc < hoje ? hoje : venc),
      description: `${cfg.empresa} – ${r.descricao || r.plano || 'Mensalidade'} (venc. ${r.vencimento})`,
      externalReference: `${cfg.aba}:${r.row_number}:${r.vencimento}`,
      fine: { value: Number(cfg.multa_pct || 0) }, interest: { value: Number(cfg.juros_mes_pct || 0) },
    });
    if (!/^pay_/.test(String(p?.id || '')) || !p.invoiceUrl) throw new Error('resposta inesperada ao criar a cobrança');
    out.push({ json: { ...muda, asaas_id: p.id, link_pagamento: p.invoiceUrl, obs: '' } });
  } catch (e) {
    const aviso = 'Asaas: ' + String(e.message).slice(0, 150);
    if (r.obs !== aviso) out.push({ json: { ...muda, obs: aviso } });
  }
}
return out;"""

AVISO_ASAAS = r"""const cfg = $('⚙️ CONFIG').first().json;
const linhas = Object.fromEntries($('Ler planilha').all().map(i => [i.json.row_number, i.json]));
const novos = $('Falar com o Asaas').all().map(i => i.json);
const pagos = novos.filter(m => m.pago === 'SIM').map(m => `• ${linhas[m.row_number]?.cliente} – R$ ${linhas[m.row_number]?.valor} (${m.forma}, ${m.pago_em})`);
const criadas = novos.filter(m => m.asaas_id).map(m => `• ${linhas[m.row_number]?.cliente} – venc. ${linhas[m.row_number]?.vencimento}`);
const erros = novos.filter(m => m.obs).map(m => `• ${linhas[m.row_number]?.cliente}: ${m.obs}`);
if (!cfg.avisar_dono || !(pagos.length + criadas.length + erros.length)) return [];
const partes = [`*[${cfg.empresa}] Pagamentos (Asaas)*`];
if (pagos.length) partes.push(`💚 *Recebidos:*\n${pagos.join('\n')}`);
if (criadas.length) partes.push(`🧾 *Cobranças criadas (link já está na planilha):*\n${criadas.join('\n')}`);
if (erros.length) partes.push(`⚠️ *Precisa de atenção:*\n${erros.join('\n')}`);
return [{ json: { texto: partes.join('\n\n') } }];"""

n = [
    note("## 💳 Baixa automática de pagamentos (Asaas)\n"
         "**Toda hora (7h–21h):**\n1. Cria no Asaas a cobrança de quem vence nos próximos dias (Pix, boleto ou cartão) e grava o **link** na planilha — os robôs de cobrança já mandam esse link no WhatsApp.\n"
         "2. Confere quem pagou e marca **pago = SIM** sozinho (com data e forma). Você recebe um aviso.\n\n"
         "Funciona com a aba **Cobrancas** (clientes da empresa) ou **Clientes** (mensalidades da Cajubyte).\n"
         "Precisa da coluna **cpf_cnpj** (o Asaas exige). As colunas link_pagamento, asaas_id, pago_em, forma e obs o robô cria sozinho.\n"
         "Credenciais: **Google Sheets** e **WAHA API**. Comece com o Asaas de TESTE (sandbox).", [-60, -400], 560, 360),
    node("Toda hora 7h–21h", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0],
         {"rule": {"interval": [{"field": "cronExpression", "expression": "0 7-21 * * *"}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_ASAAS}),
    planilha_ler("Ler planilha", [440, 0]),
    node("Falar com o Asaas", "n8n-nodes-base.code", 2, [660, 0], {"jsCode": LOGICA_ASAAS}),
    planilha_gravar("Atualizar planilha", [880, 0], "insertInNewColumn"),
    node("Montar aviso", "n8n-nodes-base.code", 2, [1100, 0], {"jsCode": AVISO_ASAAS}, executeOnce=True),
    waha_send("Avisar o dono", [1320, 0], "$('⚙️ CONFIG').first().json.whatsapp_dono", "$json.texto"),
]
save("baixa-pagamentos-asaas.json", wf("Cajubyte – Baixa automática de pagamentos (Asaas) (MODELO)", n, [
    ("Toda hora 7h–21h", "⚙️ CONFIG"), ("⚙️ CONFIG", "Ler planilha"), ("Ler planilha", "Falar com o Asaas"),
    ("Falar com o Asaas", "Atualizar planilha"), ("Atualizar planilha", "Montar aviso"), ("Montar aviso", "Avisar o dono")]))
print("ok baixa asaas")
