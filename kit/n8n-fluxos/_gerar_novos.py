#!/usr/bin/env python3
"""Gera os robôs NOVOS do kit Cajubyte (10/12/2026):
  carteiro-email.json           Carteiro: envia todos os e-mails (modelos com a marca de cada empresa, convite de agenda .ics)
  emails-agenda.json            E-mails da agenda: confirmação, lembrete, remarcação e cancelamento (com convite para o calendário)
  emails-cobranca.json          E-mails de cobrança (antes/no dia/depois) e RECIBO automático quando pago = SIM
  relatorio-mensal-cliente.json Relatório mensal do cliente (chamados do GLPI) por e-mail
  consulta-whatsapp.json        (Cajubyte) Pergunte no grupo do WhatsApp: "status", "servidor", "clientes", nome do cliente...
  incidentes-monitor.json       (Cajubyte) Monitor caiu → abre chamado no GLPI; voltou → resolve com o tempo fora do ar
Uso: python3 _gerar_novos.py [pasta de saída]
"""
import json, os, sys, uuid

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

def node(name, typ, ver, pos, params, **extra):
    n = {"parameters": params, "id": str(uuid.uuid4()), "name": name, "type": typ, "typeVersion": ver, "position": pos}
    n.update(extra)
    return n

def note(text, pos, w=460, h=320, color=5):
    return node("Nota " + str(uuid.uuid4())[:4], "n8n-nodes-base.stickyNote", 1, pos, {"content": text, "width": w, "height": h, "color": color})

def wf(name, nodes, links):
    conns = {}
    for a, b, *idx in links:
        out = idx[0] if idx else 0
        c = conns.setdefault(a, {"main": []})["main"]
        while len(c) <= out:
            c.append([])
        c[out].append({"node": b, "type": "main", "index": 0})
    return {"name": name, "nodes": nodes, "connections": conns, "active": False,
            "settings": {"executionOrder": "v1", "timezone": "America/Sao_Paulo"}, "pinData": {}}

def save(fn, wid, data):
    with open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
        json.dump({"id": wid, **data}, f, ensure_ascii=False, indent=2)
    print("ok", fn)

def se(nome, pos, expr):
    return node(nome, "n8n-nodes-base.if", 2, pos, {
        "conditions": {"options": {"caseSensitive": True, "typeValidation": "loose"},
                       "conditions": [{"leftValue": expr, "rightValue": True,
                                       "operator": {"type": "boolean", "operation": "true", "singleValue": True}}],
                       "combinator": "and"}, "options": {}})

def responder(nome, pos, corpo, codigo=200):
    return node(nome, "n8n-nodes-base.respondToWebhook", 1.1, pos, {
        "respondWith": "json", "responseBody": corpo, "options": {"responseCode": codigo}})

def planilha_ler(nome, pos):
    return node(nome, "n8n-nodes-base.googleSheets", 4.5, pos, {
        "authentication": "serviceAccount",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $('⚙️ CONFIG').first().json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $('⚙️ CONFIG').first().json.aba }}"}, "options": {}})

def planilha_gravar(nome, pos):
    return node(nome, "n8n-nodes-base.googleSheets", 4.5, pos, {
        "operation": "update", "authentication": "serviceAccount",
        "documentId": {"__rl": True, "mode": "id", "value": "={{ $('⚙️ CONFIG').first().json.planilha_id }}"},
        "sheetName": {"__rl": True, "mode": "name", "value": "={{ $('⚙️ CONFIG').first().json.aba }}"},
        "columns": {"mappingMode": "autoMapInputData", "value": {}, "matchingColumns": ["row_number"], "schema": []},
        "options": {"cellFormat": "RAW", "handlingExtraData": "insertInNewColumn"}}, onError="continueRegularOutput", alwaysOutputData=True)

def carteiro_http(nome, pos):
    """Manda cada item ({modelo, para, dados}) para o robô Carteiro."""
    c = "$('⚙️ CONFIG').first().json"
    return node(nome, "n8n-nodes-base.httpRequest", 4.2, pos, {
        "method": "POST", "url": f"={{{{ {c}.carteiro_url }}}}",
        "sendBody": True, "specifyBody": "json",
        "jsonBody": f"={{{{ JSON.stringify({{ empresa: {c}.empresa_id, chave: {c}.chave, modelo: $json.modelo, para: $json.para, copia: $json.copia || '', dados: $json.dados }}) }}}}",
        "options": {"timeout": 60000}}, onError="continueRegularOutput", alwaysOutputData=True)

UTIL = r"""// ---- ajudantes (não precisa mexer) ----
const _sem = s => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
const _email = s => String(s ?? '').trim().toLowerCase().split(/[;,\s]+/).filter(e => /^[^@\s]+@[^@\s]+\.[a-z]{2,}$/.test(e)).slice(0, 3).join(',');
const _dataNum = s => { s = String(s ?? '').trim();
  let m = s.match(/^(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{2,4})/); if (m) { let a = +m[3]; if (a < 100) a += 2000; return a * 10000 + +m[2] * 100 + +m[1]; }
  m = s.match(/^(\d{4})-(\d{1,2})-(\d{1,2})/); return m ? +m[1] * 10000 + +m[2] * 100 + +m[3] : 0; };
const _numData = n => `${String(n % 100).padStart(2, '0')}/${String(Math.floor(n / 100) % 100).padStart(2, '0')}/${Math.floor(n / 10000)}`;
const _hora = s => { const m = String(s ?? '').match(/(\d{1,2})\s*[:hH]\s*(\d{2})?/); return m ? `${m[1].padStart(2, '0')}:${m[2] || '00'}` : ''; };
const _iso = (dn, h) => `${Math.floor(dn / 1e4)}-${String(Math.floor(dn / 100) % 100).padStart(2, '0')}-${String(dn % 100).padStart(2, '0')}T${h || '00:00'}:00-03:00`;
const _sp = ms => new Date(new Date(ms).toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
const _hojeNum = ms => { const d = _sp(ms); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };
const _carimbo = ms => { const d = _sp(ms); return `${_numData(_hojeNum(ms))} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; };
const _dias = (a, b) => Math.round((Date.UTC(Math.floor(a / 1e4), Math.floor(a / 100) % 100 - 1, a % 100) - Date.UTC(Math.floor(b / 1e4), Math.floor(b / 100) % 100 - 1, b % 100)) / 864e5);
const _sim = s => ['sim', 's', 'pago', 'yes', 'x', 'ok'].includes(_sem(s));
"""

# ============================================================== 1) CARTEIRO
CONFIG_CARTEIRO = r"""// ====== PREENCHA AQUI (uma vez só: serve para TODAS as empresas) ======
// O e-mail sai pela conta da credencial "SMTP Cajubyte" com o NOME da empresa; a resposta do cliente vai para o e-mail da empresa.
return [{ json: {
  remetente_email: 'contato@cajubyte.com.br',  // o mesmo e-mail da credencial SMTP (Gmail: use senha de app)
  copia_oculta: '',                           // ex. 'seu@email.com' = recebe cópia de TUDO (bom no começo, para conferir)
  limite_por_dia: 300,                        // por empresa (o Gmail aceita ~500/dia no total)
  senha_formulario: 'TROQUE-ESTA-SENHA',      // senha da página de envio manual (formulário)
  somente_emails: [],                         // MODO TESTE: ex. ['seu@email.com'] => só manda para esses. Vazio = todos
  empresas: [   // uma linha por empresa. chave = senha que os robôs dessa empresa usam (mín. 16 letras/números)
    { id: 'cajubyte', nome: 'Cajubyte TI & Automação', chave: 'TROQUE-ESTA-CHAVE', responder_para: 'contato@cajubyte.com.br',
      cor: '#E8542F', cor_escura: '#12263F', logo: 'https://cajubyte.com.br/assinatura-logo.png',
      telefone: '(79) 99999-9999', whatsapp: '5579999999999', site: 'cajubyte.com.br', endereco: 'Aracaju/SE', assinatura: 'Odilon Luccas',
      pix: 'contato@cajubyte.com.br' },
    { id: 'cafe-exemplo', nome: 'Café Exemplo', chave: 'TROQUE-ESTA-CHAVE', responder_para: 'contato@cafeexemplo.com.br',
      cor: '#7A4A2A', cor_escura: '#2B1A10', logo: '', telefone: '(79) 99999-9999', whatsapp: '5579999999999', site: '',
      endereco: 'Rua Exemplo, 123 – Centro – Aracaju/SE', assinatura: 'Equipe Café Exemplo', pix: '' },
  ],
  // ---- MODELOS. Pode usar {nome} {empresa} {telefone} {site} {endereco} {pix} e os dados que o robô mandar ({valor}, {data}...).
  //      **texto** = negrito. Linha vazia = novo parágrafo. 'detalhes' = quadro com as informações (linha some se ficar vazia).
  modelos: {
    recibo: { assunto: 'Recibo de pagamento – {descricao}', titulo: 'Pagamento recebido ✅',
      corpo: 'Olá, {nome}!\n\nConfirmamos o recebimento do seu pagamento. **Muito obrigado!**\n\nGuarde este e-mail: ele é o seu comprovante.',
      detalhes: [['Recibo nº', '{numero_recibo}'], ['Referente a', '{descricao}'], ['Valor', '{valor}'], ['Pago em', '{data_pagamento}'],
                 ['Forma de pagamento', '{forma_pagamento}'], ['Pagador', '{nome_completo}'], ['CPF/CNPJ', '{cpf_cnpj}'], ['Recebedor', '{empresa}']] },
    cobranca_antes: { assunto: 'Lembrete: {descricao} vence em {vencimento}', titulo: 'Lembrete de vencimento 📅',
      corpo: 'Olá, {nome}! Tudo bem?\n\nPassando para lembrar que **{descricao}** vence em **{vencimento}**.\n\nSe já pagou, pode desconsiderar este e-mail. 😊',
      detalhes: [['Descrição', '{descricao}'], ['Valor', '{valor}'], ['Vencimento', '{vencimento}'], ['Pix', '{pix}']],
      botao: ['Pagar agora', '{link_pagamento}'] },
    cobranca_hoje: { assunto: 'Hoje vence: {descricao}', titulo: 'Vence hoje',
      corpo: 'Olá, {nome}!\n\nHoje (**{vencimento}**) é o vencimento de **{descricao}**.\n\nSe já pagou, desconsidere. Obrigado! 🙏',
      detalhes: [['Descrição', '{descricao}'], ['Valor', '{valor}'], ['Vencimento', '{vencimento}'], ['Pix', '{pix}']],
      botao: ['Pagar agora', '{link_pagamento}'] },
    cobranca_atraso: { assunto: 'Pagamento em aberto: {descricao}', titulo: 'Podemos ajudar?',
      corpo: 'Olá, {nome}.\n\nNão identificamos o pagamento de **{descricao}**, que venceu em {vencimento}. Aconteceu alguma coisa? Se precisar, é só responder este e-mail que a gente resolve junto. 🤝',
      detalhes: [['Descrição', '{descricao}'], ['Valor', '{valor}'], ['Vencimento', '{vencimento}'], ['Pix', '{pix}']],
      botao: ['Pagar agora', '{link_pagamento}'] },
    agendamento_confirmado: { assunto: 'Agendamento confirmado – {data} às {hora}', titulo: 'Seu horário está marcado 📅', ics: 'marcar',
      corpo: 'Olá, {nome}!\n\nSeu horário na **{empresa}** está agendado. Toque no convite anexo para colocar na agenda do celular.\n\n{orientacoes}',
      detalhes: [['Data', '{data}'], ['Horário', '{hora}'], ['Serviço', '{servico}'], ['Com', '{profissional}'], ['Local', '{endereco}'], ['Telefone', '{telefone}']] },
    agendamento_lembrete: { assunto: 'Lembrete: {quando} às {hora}', titulo: 'Te esperamos {quando} ⏰', ics: 'marcar',
      corpo: 'Olá, {nome}! Passando para lembrar do seu horário.\n\n{orientacoes}\n\nSe não puder vir, avise respondendo este e-mail ou pelo WhatsApp.',
      detalhes: [['Data', '{data}'], ['Horário', '{hora}'], ['Serviço', '{servico}'], ['Com', '{profissional}'], ['Local', '{endereco}']] },
    agendamento_remarcar: { assunto: 'Vamos remarcar seu horário', titulo: 'Pedido de remarcação recebido 🔁',
      corpo: 'Olá, {nome}!\n\nRecebemos seu pedido para remarcar o horário de **{data} às {hora}**. Nossa equipe vai falar com você para combinar um novo. 😉' },
    agendamento_cancelado: { assunto: 'Horário cancelado – {data} às {hora}', titulo: 'Horário cancelado', ics: 'cancelar',
      corpo: 'Olá, {nome}.\n\nSeu horário de **{data} às {hora}** foi cancelado. Quando quiser marcar de novo, é só responder este e-mail ou chamar no WhatsApp.' },
    boas_vindas: { assunto: 'Boas-vindas à {empresa}! 🎉', titulo: 'Que bom ter você com a gente!',
      corpo: 'Olá, {nome}!\n\nSeja muito bem-vindo(a). A partir de agora, é só chamar quando precisar.\n\n{mensagem}',
      detalhes: [['WhatsApp', '{telefone}'], ['E-mail', '{responder_para}'], ['Site', '{site}']] },
    chamado_aberto: { assunto: 'Chamado nº {numero} aberto – {assunto_chamado}', titulo: 'Recebemos seu pedido 🔧',
      corpo: 'Olá, {nome}!\n\nSeu chamado foi registrado e já está na fila de atendimento.',
      detalhes: [['Chamado nº', '{numero}'], ['Assunto', '{assunto_chamado}'], ['Prazo de 1ª resposta', '{prazo}']] },
    chamado_resolvido: { assunto: 'Chamado nº {numero} resolvido ✅', titulo: 'Chamado resolvido ✅',
      corpo: 'Olá, {nome}!\n\nSeu chamado foi resolvido. Se o problema voltar, é só responder este e-mail.\n\n**O que foi feito:** {solucao}',
      detalhes: [['Chamado nº', '{numero}'], ['Assunto', '{assunto_chamado}']] },
    relatorio_mensal: { assunto: 'Relatório de {mes} – {empresa_cliente}', titulo: 'Relatório de {mes} 📊',
      corpo: 'Olá, {nome}!\n\nSegue o resumo do que foi feito pela tecnologia da **{empresa_cliente}** em {mes}.\n\n{mensagem}' },
    chamado_atualizado: { assunto: 'Chamado nº {numero}: {titulo_aviso} – {assunto_chamado}', titulo: '{titulo_aviso}',
      corpo: 'Olá, {nome}!\n\n{mensagem}\n\nPara responder, é só responder este e-mail.',
      detalhes: [['Chamado nº', '{numero}'], ['Assunto', '{assunto_chamado}']] },
    livre: { assunto: '{assunto}', titulo: '{titulo}', corpo: '{mensagem}' },
  },
  entrada: $input.first().json,
}}];"""

MONTAR_EMAIL = UTIL + r"""
// Confere o pedido e monta o e-mail com a marca da empresa. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const e = cfg.entrada || {};
const erro = (msg, codigo = 400) => [{ json: { ok: false, erro: msg, codigo, origem } }];
let origem, p;
if (e.body !== undefined && e.headers) { origem = 'robo'; p = e.body || {}; }
else { origem = 'formulario';
  const f = k => String(e[k] ?? '').trim();
  p = { empresa: f('Empresa (id)'), senha: f('Senha'), modelo: f('Modelo'), para: f('Para (e-mail)'),
        dados: { nome_completo: f('Nome'), assunto: f('Assunto'), titulo: f('Assunto'), mensagem: f('Mensagem'), valor: f('Valor'), descricao: f('Descrição') } };
}
const emp = (cfg.empresas || []).find(x => x.id === p.empresa);
if (!emp) return erro('empresa desconhecida');
if (origem === 'robo') { if (!p.chave || String(p.chave).length < 16 || p.chave !== emp.chave || String(emp.chave).startsWith('TROQUE')) return erro('chave errada', 401); }
else if (!p.senha || p.senha !== cfg.senha_formulario || String(cfg.senha_formulario).startsWith('TROQUE')) return erro('senha errada', 401);
if (!p.modelo) return erro('sem modelo', 200);
const mod = (cfg.modelos || {})[p.modelo]; if (!mod) return erro('modelo desconhecido: ' + p.modelo);
let para = _email(p.para); if (!para) return erro('e-mail do destinatário inválido');
if ((cfg.somente_emails || []).length) { para = para.split(',').filter(x => cfg.somente_emails.map(_sem).includes(x)).join(','); if (!para) return erro('modo teste: destinatário fora da lista', 200); }
const st = $getWorkflowStaticData('global'); const dia = _hojeNum(Date.now()); st.cont = st.cont && st.cont.dia === dia ? st.cont : { dia, n: {} };
st.cont.n[emp.id] = (st.cont.n[emp.id] || 0) + 1; if (st.cont.n[emp.id] > (cfg.limite_por_dia || 300)) return erro('limite diário de e-mails atingido', 429);

const d = { ...(p.dados || {}) };
const nc = String(d.nome_completo || d.nome || '').trim();
const brl = v => { const t = String(v ?? '').trim(); if (!t) return ''; if (/R\$/.test(t)) return t;
  const n = Number(t.replace(/\./g, '').replace(',', '.')); return isNaN(n) ? t : 'R$ ' + n.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
const v = { empresa: emp.nome, telefone: emp.telefone || '', site: emp.site || '', endereco: emp.endereco || '', pix: emp.pix || '',
  responder_para: emp.responder_para || '', profissional: '', orientacoes: '', mensagem: '', ...d,
  nome: d.nome || nc.split(/\s+/)[0] || 'tudo bem', nome_completo: nc,
  quando: d.quando || (d.data ? 'no dia ' + String(d.data).slice(0, 5) : ''), assunto_chamado: d.assunto_chamado || d.assunto || d.titulo || '' };
if (v.valor) v.valor = brl(v.valor);
const enc = (t, esc) => String(t || '').replace(/\{(\w+)\}/g, (x, k) => { const s = v[k] == null ? '' : String(v[k]); return esc ? s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;') : s; });
const prefixo = String(p.assunto_prefixo || '').replace(/[\r\n<>]/g, '').trim().slice(0, 40);
const assunto = ((prefixo ? prefixo + ' ' : '') + (enc(mod.assunto).replace(/\s+/g, ' ').trim() || emp.nome)).slice(0, 200);
const titulo = enc(mod.titulo, true);
const corpoTxt = enc(mod.corpo).replace(/\n{3,}/g, '\n\n').trim();
const corpoHtml = enc(mod.corpo, true).replace(/\n{3,}/g, '\n\n').trim().split(/\n\n/).map(par =>
  `<p style="margin:0 0 14px">${par.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>')}</p>`).join('');
const det = (mod.detalhes || []).map(([r, t]) => [r, enc(t, true)]).filter(([, t]) => t.trim());
const detHtml = det.length ? `<table role="presentation" width="100%" style="border-collapse:collapse;background:#F7F8FA;border-radius:10px;margin:6px 0 18px">${det.map(([r, t]) =>
  `<tr><td style="padding:9px 14px;color:#6B7785;font-size:13px;width:40%">${r}</td><td style="padding:9px 14px;font-weight:600">${t}</td></tr>`).join('')}</table>` : '';
const tab = d.tabela && Array.isArray(d.tabela.linhas) && d.tabela.linhas.length ? d.tabela : null;
const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const resumo = Array.isArray(d.resumo) && d.resumo.length ? `<table role="presentation" width="100%" style="margin:4px 0 16px"><tr>${d.resumo.slice(0, 4).map(([r, n]) =>
  `<td style="text-align:center;padding:10px;background:#F7F8FA;border-radius:10px"><div style="font-size:24px;font-weight:800;color:${emp.cor}">${esc(n)}</div><div style="font-size:12px;color:#6B7785">${esc(r)}</div></td>`).join('<td width="8"></td>')}</tr></table>` : '';
const tabHtml = tab ? `<table width="100%" style="border-collapse:collapse;font-size:13px;margin:0 0 18px"><tr>${(tab.colunas || []).map(c => `<th style="text-align:left;padding:8px;background:${emp.cor_escura};color:#fff">${esc(c)}</th>`).join('')}</tr>${tab.linhas.slice(0, 200).map(l =>
  `<tr>${l.map(c => `<td style="padding:8px;border-bottom:1px solid #EEF1F4">${esc(c)}</td>`).join('')}</tr>`).join('')}</table>` : '';
const [btT, btL] = (mod.botao || []).map(x => enc(x)); const linkOk = /^https?:\/\//.test(btL || '');
const botao = linkOk ? `<p style="text-align:center;margin:8px 0 22px"><a href="${btL}" style="background:${emp.cor};color:#fff;text-decoration:none;font-weight:700;padding:13px 28px;border-radius:30px;display:inline-block">${esc(btT)}</a></p>` : '';
const contato = [emp.telefone && `📱 ${esc(emp.telefone)}`, emp.responder_para && `✉️ ${esc(emp.responder_para)}`, emp.site && `🌐 ${esc(emp.site)}`].filter(Boolean).join(' &nbsp;·&nbsp; ');
const html = `<!doctype html><html lang="pt-BR"><body style="margin:0;background:#EEF1F4;font-family:Arial,Helvetica,sans-serif;color:#1F2A37">
<table role="presentation" width="100%" style="background:#EEF1F4;padding:24px 10px"><tr><td align="center">
<table role="presentation" width="600" style="max-width:600px;width:100%;background:#fff;border-radius:14px;overflow:hidden">
<tr><td style="background:${emp.logo ? '#ffffff' : emp.cor_escura};padding:18px 26px;color:#fff;font-size:18px;font-weight:700">${emp.logo ? `<img src="${emp.logo}" alt="${esc(emp.nome)}" height="40" style="display:block;max-height:40px">` : esc(emp.nome)}</td></tr>
<tr><td style="height:4px;background:${emp.cor}"></td></tr>
<tr><td style="padding:26px 26px 8px;font-size:15px;line-height:1.55">
${titulo ? `<h1 style="font-size:21px;margin:0 0 16px;color:${emp.cor_escura}">${titulo}</h1>` : ''}${corpoHtml}${resumo}${detHtml}${tabHtml}${botao}
<p style="margin:0 0 6px">Abraço,<br><b>${esc(emp.assinatura || emp.nome)}</b></p></td></tr>
<tr><td style="padding:16px 26px 22px;font-size:12px;color:#6B7785;border-top:1px solid #EEF1F4">${esc(emp.nome)}${emp.endereco ? ' · ' + esc(emp.endereco) : ''}<br>${contato}<br>
<span style="color:#9AA5B1">Para falar com a gente, é só responder este e-mail.</span></td></tr></table></td></tr></table></body></html>`;
const texto = [titulo.replace(/&amp;/g, '&'), corpoTxt.replace(/\*\*/g, ''), det.map(([r, t]) => `${r}: ${t}`).join('\n'),
  linkOk ? `${btT}: ${btL}` : '', `${emp.assinatura || emp.nome}\n${emp.telefone || ''} ${emp.responder_para || ''}`].filter(Boolean).join('\n\n');

const out = { json: { ok: true, origem, empresa: emp.id, para, copia: _email(p.copia), copia_oculta: _email(cfg.copia_oculta),
  de: `${emp.nome.replace(/[<>"]/g, '')} <${cfg.remetente_email}>`, responder_para: (_email(p.responder_para).split(',')[0]) || emp.responder_para || cfg.remetente_email, assunto, html, texto, modelo: p.modelo } };
if (mod.ics && d.inicio) {   // convite para a agenda do celular (.ics)
  const ini = new Date(d.inicio); if (!isNaN(ini)) {
    const fim = new Date(ini.getTime() + (Number(d.duracao_min) || 60) * 60e3);
    const f = x => x.toISOString().replace(/[-:]/g, '').replace(/\.\d{3}/, '');
    const l = s => String(s || '').replace(/[\\;,]/g, m => '\\' + m).replace(/\n/g, '\\n');
    const cancela = mod.ics === 'cancelar';
    const ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Cajubyte//Carteiro//PT', 'CALSCALE:GREGORIAN', `METHOD:${cancela ? 'CANCEL' : 'PUBLISH'}`,
      'BEGIN:VEVENT', `UID:${l(d.uid || (emp.id + '-' + f(ini) + '-' + para))}@cajubyte`, `DTSTAMP:${f(new Date())}`, `DTSTART:${f(ini)}`, `DTEND:${f(fim)}`,
      `SUMMARY:${l((v.servico ? v.servico + ' – ' : '') + emp.nome)}`, `LOCATION:${l(emp.endereco)}`, `DESCRIPTION:${l('Contato: ' + (emp.telefone || emp.responder_para || ''))}`,
      `STATUS:${cancela ? 'CANCELLED' : 'CONFIRMED'}`, `SEQUENCE:${cancela ? 1 : 0}`,
      ...(cancela ? [] : ['BEGIN:VALARM', 'TRIGGER:-PT2H', 'ACTION:DISPLAY', 'DESCRIPTION:Lembrete', 'END:VALARM']), 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    out.binary = { convite: { data: Buffer.from(ics).toString('base64'), mimeType: 'text/calendar', fileName: cancela ? 'cancelamento.ics' : 'convite.ics' } };
  } }
return [out];"""

ems = node("Enviar e-mail", "n8n-nodes-base.emailSend", 2.1, [1100, 0], {
    "fromEmail": "={{ $json.de }}", "toEmail": "={{ $json.para }}", "subject": "={{ $json.assunto }}",
    "emailFormat": "both", "text": "={{ $json.texto }}", "html": "={{ $json.html }}",
    "options": {"appendAttribution": False, "replyTo": "={{ $json.responder_para }}", "ccEmail": "={{ $json.copia }}",
                "bccEmail": "={{ $json.copia_oculta }}", "fileAttachments": "convite"}},
    credentials={"smtp": {"id": "SmtpCajubyte0001", "name": "SMTP Cajubyte"}}, onError="continueErrorOutput")
n = [
    note("## ✉️ Carteiro de e-mails (um só para todas as empresas)\n"
         "Os outros robôs (agenda, cobrança, relatório…) pedem o e-mail **aqui** com: empresa, chave, modelo, para e dados.\n"
         "O e-mail sai com a **cor, logo e contatos da empresa**; a resposta do cliente vai para o e-mail da empresa.\n\n"
         "**Envio manual:** abra o endereço do formulário (nó *Formulário*) e escolha o modelo (ex.: boas_vindas, livre).\n\n"
         "**Credencial:** *SMTP Cajubyte* (Gmail: smtp.gmail.com, porta 465, SSL, usuário = e-mail, senha = **senha de app**).\n"
         "Modelos e empresas: só no ⚙️ CONFIG. Comece com `copia_oculta` = seu e-mail para conferir tudo.", [-60, -420], 560, 360),
    node("Pedido (robôs)", "n8n-nodes-base.webhook", 2, [0, 0],
         {"httpMethod": "POST", "path": "cajubyte-carteiro", "responseMode": "responseNode", "options": {}}, webhookId=str(uuid.uuid4())),
    node("Formulário (envio manual)", "n8n-nodes-base.formTrigger", 2.2, [0, 220], {
        "formTitle": "Enviar e-mail (Cajubyte)", "formDescription": "Envio manual pelo Carteiro. Modelos: boas_vindas, livre, recibo…",
        "formFields": {"values": [
            {"fieldLabel": "Senha", "fieldType": "password", "requiredField": True},
            {"fieldLabel": "Empresa (id)", "requiredField": True, "placeholder": "cajubyte"},
            {"fieldLabel": "Modelo", "fieldType": "dropdown", "requiredField": True,
             "fieldOptions": {"values": [{"option": "boas_vindas"}, {"option": "livre"}, {"option": "recibo"}]}},
            {"fieldLabel": "Para (e-mail)", "fieldType": "email", "requiredField": True},
            {"fieldLabel": "Nome"}, {"fieldLabel": "Assunto"}, {"fieldLabel": "Mensagem", "fieldType": "textarea"},
            {"fieldLabel": "Valor"}, {"fieldLabel": "Descrição"}]},
        "options": {"path": "cajubyte-carteiro-manual"}}, webhookId=str(uuid.uuid4())),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 100], {"jsCode": CONFIG_CARTEIRO}),
    node("Montar e-mail", "n8n-nodes-base.code", 2, [440, 100], {"jsCode": MONTAR_EMAIL}),
    se("Pedido certo?", [660, 100], "={{ $json.ok }}"),
    ems,
    se("Veio de robô? (ok)", [1320, -60], "={{ $('Montar e-mail').first().json.origem === 'robo' }}"),
    responder("Responder: enviado", [1540, -60], "={{ JSON.stringify({ ok: true }) }}"),
    se("Veio de robô? (falha)", [1320, 140], "={{ $('Montar e-mail').first().json.origem === 'robo' }}"),
    responder("Responder: falhou", [1540, 140], "={{ JSON.stringify({ ok: false, erro: 'falha no envio (SMTP)' }) }}", 502),
    se("Veio de robô? (recusado)", [880, 300], "={{ $json.origem === 'robo' }}"),
    responder("Responder: recusado", [1100, 300], "={{ JSON.stringify({ ok: false, erro: $json.erro }) }}", "={{ $json.codigo }}"),
]
save("carteiro-email.json", "CjbCarteiroEmail1", wf("Cajubyte – Carteiro de e-mails (MODELO)", n, [
    ("Pedido (robôs)", "⚙️ CONFIG"), ("Formulário (envio manual)", "⚙️ CONFIG"), ("⚙️ CONFIG", "Montar e-mail"),
    ("Montar e-mail", "Pedido certo?"), ("Pedido certo?", "Enviar e-mail", 0), ("Pedido certo?", "Veio de robô? (recusado)", 1),
    ("Enviar e-mail", "Veio de robô? (ok)", 0), ("Enviar e-mail", "Veio de robô? (falha)", 1),
    ("Veio de robô? (ok)", "Responder: enviado", 0), ("Veio de robô? (falha)", "Responder: falhou", 0),
    ("Veio de robô? (recusado)", "Responder: recusado", 0)]))

# ============================================================== 2) E-MAILS DA AGENDA
CONFIG_EM_AGENDA = r"""// ====== PREENCHA AQUI (uma cópia por empresa) ======
return [{ json: {
  empresa_id: 'cafe-exemplo',           // o mesmo id da empresa no ⚙️ CONFIG do Carteiro
  chave: 'TROQUE-ESTA-CHAVE',           // a mesma chave dessa empresa no Carteiro
  carteiro_url: 'http://localhost:5678/webhook/cajubyte-carteiro',
  planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA',
  aba: 'Agenda',   // colunas: data | hora | nome | email | servico | status (a mesma planilha do robô da agenda no WhatsApp)
                   // opcionais: profissional, duracao_min. O robô cria: email_confirmacao_em | email_lembrete_em | email_status
  enviar: { confirmacao: true, lembrete: true, remarcar: true, cancelado: true },
  horas_lembrete: 24,     // lembrete X horas antes do horário
  duracao_min: 60,        // duração padrão (para o convite da agenda)
  orientacoes: 'Chegue com 10 minutos de antecedência.',   // '' = não mostra
  somente_emails: [],     // MODO TESTE: ex. ['seu@email.com']. Vazio = todos
}}];"""

DECIDIR_AGENDA = UTIL + r"""
// Decide quem recebe qual e-mail agora. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const gat = $('A cada 15 min').first().json || {};
const agora = (gat.body && gat.body.agora) ? Date.parse(gat.body.agora) : Date.now();   // 'agora' só existe na homologação
const hojeN = _hojeNum(agora); const carimbo = _carimbo(agora);
const status = s => { const t = _sem(s); if (t.startsWith('cancel') || t.startsWith('desmarc')) return 'cancelado'; if (t.includes('sem resposta')) return 'sem_resposta';
  if (t.startsWith('remarc') || t.startsWith('reagend')) return 'remarcar'; if (t.startsWith('confirm')) return 'confirmado'; return t ? 'outro:' + t : 'novo'; };
const saida = [];
for (const r of $input.all().map(i => i.json)) {
  let para = _email(r.email || r['e-mail']); if (!para) continue;
  if ((cfg.somente_emails || []).length && !cfg.somente_emails.map(_sem).includes(para.split(',')[0])) continue;
  const dn = _dataNum(r.data), h = _hora(r.hora); if (!dn || !h) continue;
  const inicio = Date.parse(_iso(dn, h)); if (inicio < agora) continue;      // horário já passou
  const s = status(r.status); const nc = String(r.nome || '').trim();
  const dd = _dias(dn, hojeN);
  const dados = { nome_completo: nc, data: _numData(dn), hora: h, servico: String(r.servico || '').trim(), profissional: String(r.profissional || '').trim(),
    quando: dd === 0 ? 'hoje' : dd === 1 ? 'amanhã' : `no dia ${_numData(dn).slice(0, 5)}`, orientacoes: cfg.orientacoes || '',
    inicio: _iso(dn, h), duracao_min: Number(r.duracao_min) || cfg.duracao_min || 60, uid: `agenda-${cfg.empresa_id}-${r.row_number}-${dn}-${h.replace(':', '')}` };
  const marcar = {}; let modelo = '';
  if (['cancelado', 'sem_resposta', 'remarcar'].includes(s)) {
    if (String(r.email_status || '') !== s) { marcar.email_status = s;
      if (r.email_confirmacao_em) modelo = s === 'remarcar' ? (cfg.enviar.remarcar ? 'agendamento_remarcar' : '') : (cfg.enviar.cancelado ? 'agendamento_cancelado' : ''); }
  } else if (s === 'novo' || s === 'confirmado' || s.startsWith('outro')) {
    const pertoLembrete = inicio - agora <= (cfg.horas_lembrete || 24) * 3600e3;
    if (!r.email_confirmacao_em && cfg.enviar.confirmacao) { modelo = 'agendamento_confirmado'; marcar.email_confirmacao_em = carimbo; if (pertoLembrete) marcar.email_lembrete_em = carimbo; }
    else if (!r.email_lembrete_em && pertoLembrete && cfg.enviar.lembrete) { modelo = 'agendamento_lembrete'; marcar.email_lembrete_em = carimbo; }
  }
  if (!Object.keys(marcar).length) continue;
  saida.push({ json: { row_number: r.row_number, modelo, para, dados, marcar } });
}
return saida;"""

ANOTAR = r"""// Anota na planilha só o que foi enviado com sucesso (o que falhou tenta de novo na próxima vez). Sem modelo = só anota. Não precisa mexer aqui.
const pedidos = $('Decidir e-mails').all(); const resp = $input.all();
return pedidos.map((p, i) => (!p.json.modelo || ((resp[i] || {}).json || {}).ok === true) ? { json: { row_number: p.json.row_number, ...p.json.marcar } } : null).filter(Boolean);"""

n = [
    note("## ✉️📅 E-mails da agenda (com convite para o calendário)\n"
         "A cada 15 min olha a planilha da agenda e manda por e-mail (pelo **Carteiro**):\n"
         "• **confirmação** assim que o horário entra na planilha (com convite .ics);\n• **lembrete** X horas antes;\n"
         "• aviso de **remarcação** ou **cancelamento** quando o status muda.\n\n"
         "Funciona junto com o robô da agenda no WhatsApp (mesma planilha) ou sozinho.\n"
         "Precisa da coluna **email**. Credencial: **Google Sheets**.", [-60, -400], 560, 330),
    node("A cada 15 min", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0], {"rule": {"interval": [{"field": "cronExpression", "expression": "*/15 7-22 * * *"}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_EM_AGENDA}),
    planilha_ler("Ler planilha", [440, 0]),
    node("Decidir e-mails", "n8n-nodes-base.code", 2, [660, 0], {"jsCode": DECIDIR_AGENDA}),
    carteiro_http("Mandar pelo Carteiro", [880, 0]),
    node("Anotar enviados", "n8n-nodes-base.code", 2, [1100, 0], {"jsCode": ANOTAR}),
    planilha_gravar("Atualizar planilha", [1320, 0]),
]
save("emails-agenda.json", "CjbEmailsAgenda01", wf("Cajubyte – E-mails da agenda (MODELO)", n, [
    ("A cada 15 min", "⚙️ CONFIG"), ("⚙️ CONFIG", "Ler planilha"), ("Ler planilha", "Decidir e-mails"),
    ("Decidir e-mails", "Mandar pelo Carteiro"), ("Mandar pelo Carteiro", "Anotar enviados"), ("Anotar enviados", "Atualizar planilha")]))

# ============================================================== 3) E-MAILS DE COBRANÇA + RECIBO
CONFIG_EM_COBRANCA = r"""// ====== PREENCHA AQUI (uma cópia por empresa) ======
return [{ json: {
  empresa_id: 'cafe-exemplo', chave: 'TROQUE-ESTA-CHAVE',     // iguais aos do Carteiro
  carteiro_url: 'http://localhost:5678/webhook/cajubyte-carteiro',
  planilha_id: 'COLE_AQUI_O_ID_DA_PLANILHA',
  aba: 'Cobrancas',  // colunas: cliente | email | descricao | valor | vencimento | pago (SIM/NÃO) | link_pagamento | cpf_cnpj | pago_em | forma
                     // o robô cria: email_cobranca_ultimo | recibo_enviado_em | recibo_numero
  hora_envio: 9,               // cobranças saem nesta hora (recibos saem a qualquer hora, logo depois do pagamento)
  dias: [-3, 0, 3, 7],         // -3 = 3 dias antes · 0 = no dia · 3 e 7 = dias de atraso
  recibo: true, prefixo_recibo: 'REC', forma_padrao: 'Pix',
  somente_emails: [],          // MODO TESTE: ex. ['seu@email.com']. Vazio = todos
}}];"""

DECIDIR_COBRANCA = UTIL + r"""
// Decide recibos e cobranças. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const gat = $('Toda hora').first().json || {};
const agora = (gat.body && gat.body.agora) ? Date.parse(gat.body.agora) : Date.now();
const hojeN = _hojeNum(agora); const hora = _sp(agora).getHours(); const carimbo = _carimbo(agora);
const saida = [];
for (const r of $input.all().map(i => i.json)) {
  const para = _email(r.email || r['e-mail']); if (!para) continue;
  if ((cfg.somente_emails || []).length && !cfg.somente_emails.map(_sem).includes(para.split(',')[0])) continue;
  const nc = String(r.cliente || r.nome || '').trim(); const venc = _dataNum(r.vencimento);
  const base = { nome_completo: nc, descricao: String(r.descricao || 'sua mensalidade').trim(), valor: r.valor, vencimento: venc ? _numData(venc) : String(r.vencimento || ''),
                 link_pagamento: String(r.link_pagamento || '').trim(), cpf_cnpj: String(r.cpf_cnpj || '').trim() };
  if (_sim(r.pago)) {
    if (cfg.recibo && !r.recibo_enviado_em) {
      const num = r.recibo_numero || `${cfg.prefixo_recibo}-${Math.floor(hojeN / 100)}-${String(r.row_number).padStart(4, '0')}`;
      saida.push({ json: { row_number: r.row_number, modelo: 'recibo', para, dados: { ...base, numero_recibo: num,
        data_pagamento: String(r.pago_em || '').trim() || _numData(hojeN), forma_pagamento: String(r.forma || '').trim() || cfg.forma_padrao },
        marcar: { recibo_enviado_em: carimbo, recibo_numero: num } } });
    }
    continue;
  }
  if (!venc || hora !== Number(cfg.hora_envio)) continue;
  const d = _dias(hojeN, venc); if (!(cfg.dias || []).map(Number).includes(d)) continue;
  const marca = `${base.vencimento}:${d}`; if (String(r.email_cobranca_ultimo || '') === marca) continue;
  saida.push({ json: { row_number: r.row_number, modelo: d < 0 ? 'cobranca_antes' : d === 0 ? 'cobranca_hoje' : 'cobranca_atraso', para,
    dados: { ...base, dias_atraso: Math.max(d, 0) }, marcar: { email_cobranca_ultimo: marca } } });
}
return saida;"""

n = [
    note("## ✉️💰 E-mails de cobrança + recibo automático\n"
         "**Recibo:** quando a linha fica **pago = SIM** (você, ou o robô do Asaas), o cliente recebe o recibo por e-mail.\n"
         "**Cobrança:** lembrete educado antes, no dia e depois do vencimento, com botão **Pagar agora** (link_pagamento).\n\n"
         "Usa a mesma planilha da cobrança no WhatsApp e do Asaas. Precisa da coluna **email**.\n"
         "Credencial: **Google Sheets**. Os e-mails saem pelo **Carteiro**.", [-60, -400], 560, 320),
    node("Toda hora", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0], {"rule": {"interval": [{"field": "cronExpression", "expression": "5 7-21 * * *"}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_EM_COBRANCA}),
    planilha_ler("Ler planilha", [440, 0]),
    node("Decidir e-mails", "n8n-nodes-base.code", 2, [660, 0], {"jsCode": DECIDIR_COBRANCA}),
    carteiro_http("Mandar pelo Carteiro", [880, 0]),
    node("Anotar enviados", "n8n-nodes-base.code", 2, [1100, 0], {"jsCode": ANOTAR}),
    planilha_gravar("Atualizar planilha", [1320, 0]),
]
save("emails-cobranca.json", "CjbEmailsCobranca1", wf("Cajubyte – E-mails de cobrança e recibo (MODELO)", n, [
    ("Toda hora", "⚙️ CONFIG"), ("⚙️ CONFIG", "Ler planilha"), ("Ler planilha", "Decidir e-mails"),
    ("Decidir e-mails", "Mandar pelo Carteiro"), ("Mandar pelo Carteiro", "Anotar enviados"), ("Anotar enviados", "Atualizar planilha")]))

# ============================================================== 4) RELATÓRIO MENSAL DO CLIENTE
CONFIG_RELATORIO = r"""// ====== PREENCHA AQUI (uma cópia por cliente do pacote TI Tranquila / Completo) ======
return [{ json: {
  empresa_id: 'cajubyte', chave: 'TROQUE-ESTA-CHAVE',      // o relatório sai com a marca da CAJUBYTE
  carteiro_url: 'http://localhost:5678/webhook/cajubyte-carteiro',
  cliente: 'Café Exemplo',                 // nome que aparece no relatório
  contato: 'Ana',                          // primeiro nome de quem recebe
  para: 'dono@cafeexemplo.com.br',         // quem recebe (pode separar 2 e-mails com vírgula)
  copia: '',                               // ex. o seu e-mail
  glpi_url: 'http://glpi/apirest.php', glpi_app_token: 'COLE_AQUI_O_APP_TOKEN', glpi_user_token: 'COLE_AQUI_O_USER_TOKEN',
  glpi_entidade_id: 0,                     // GLPI > Administração > Entidades: o número (ID) da entidade deste cliente
  mensagem: 'Qualquer dúvida sobre o relatório, é só responder este e-mail.',
}}];"""

LOGICA_RELATORIO = r"""// Junta os chamados do mês passado no GLPI e monta o relatório. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const gat = $('Dia 1 às 8h').first().json || {};
const agora = (gat.body && gat.body.agora) ? Date.parse(gat.body.agora) : Date.now();
if (String(cfg.glpi_app_token).startsWith('COLE_AQUI')) throw new Error('Preencha os tokens do GLPI no ⚙️ CONFIG');
const _req = (method, path, body, extra = {}) => this.helpers.httpRequest({ method, url: cfg.glpi_url + path, json: true, body,
  headers: { 'App-Token': cfg.glpi_app_token, 'Content-Type': 'application/json', ...extra } });
const s = await _req('GET', '/initSession', undefined, { Authorization: 'user_token ' + cfg.glpi_user_token });
const api = (m, p, b) => _req(m, p, b, { 'Session-Token': s.session_token });
let tickets = [];
try { await api('POST', '/changeActiveEntities', { entities_id: Number(cfg.glpi_entidade_id) || 0, is_recursive: true });
  const r = await api('GET', '/Ticket?range=0-999&sort=date&order=DESC&expand_dropdowns=true'); tickets = Array.isArray(r) ? r : [];
} finally { await api('GET', '/killSession').catch(() => {}); }
const d = new Date(new Date(agora).toLocaleString('en-US', { timeZone: 'America/Sao_Paulo' }));
const ano = d.getMonth() === 0 ? d.getFullYear() - 1 : d.getFullYear(); const mes = d.getMonth() === 0 ? 12 : d.getMonth();
const pref = `${ano}-${String(mes).padStart(2, '0')}`;
const nomeMes = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'][mes - 1] + '/' + ano;
const doMes = tickets.filter(t => String(t.date || '').startsWith(pref) || String(t.solvedate || '').startsWith(pref));
const abertos = doMes.filter(t => String(t.date || '').startsWith(pref));
const resolvidos = doMes.filter(t => String(t.solvedate || '').startsWith(pref));
const pendentes = tickets.filter(t => Number(t.status) < 5);
const horas = resolvidos.map(t => (Date.parse(t.solvedate.replace(' ', 'T') + '-03:00') - Date.parse(t.date.replace(' ', 'T') + '-03:00')) / 3600e3).filter(h => h >= 0);
const media = horas.length ? horas.reduce((a, b) => a + b, 0) / horas.length : 0;
const mediaTxt = !horas.length ? '—' : media < 1 ? `${Math.round(media * 60)} min` : media < 48 ? `${media.toFixed(1).replace('.', ',')} h` : `${Math.round(media / 24)} dias`;
const situ = { 1: 'Novo', 2: 'Em atendimento', 3: 'Planejado', 4: 'Aguardando', 5: 'Resolvido', 6: 'Fechado' };
const br = s => s ? `${s.slice(8, 10)}/${s.slice(5, 7)}` : '';
const linhas = doMes.sort((a, b) => String(a.date).localeCompare(String(b.date))).map(t => [`#${t.id}`, br(t.date), String(t.name || '').slice(0, 70), situ[t.status] || String(t.status)]);
const msg = doMes.length ? cfg.mensagem : `Neste mês não houve nenhum chamado: tudo funcionou sem precisar de ajuda. 🎉\n\n${cfg.mensagem}`;
return [{ json: { modelo: 'relatorio_mensal', para: cfg.para, copia: cfg.copia, dados: { nome: cfg.contato, empresa_cliente: cfg.cliente, mes: nomeMes, mensagem: msg,
  resumo: [['chamados abertos', abertos.length], ['resolvidos', resolvidos.length], ['tempo médio p/ resolver', mediaTxt], ['em andamento', pendentes.length]],
  tabela: linhas.length ? { colunas: ['Chamado', 'Data', 'Assunto', 'Situação'], linhas } : null } } }];"""

n = [
    note("## 📊 Relatório mensal do cliente (por e-mail)\n"
         "Todo **dia 1 às 8h**: junta os chamados do mês anterior no **GLPI** (entidade do cliente) e manda um relatório\n"
         "bonito para o dono: quantos chamados, resolvidos, tempo médio e a lista. Sai pelo **Carteiro** com a marca da Cajubyte.\n\n"
         "Uma cópia por cliente dos pacotes **TI Tranquila** e **Completo**.", [-60, -380], 560, 280),
    node("Dia 1 às 8h", "n8n-nodes-base.scheduleTrigger", 1.2, [0, 0], {"rule": {"interval": [{"field": "cronExpression", "expression": "0 8 1 * *"}]}}),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_RELATORIO}),
    node("Montar relatório (GLPI)", "n8n-nodes-base.code", 2, [440, 0], {"jsCode": LOGICA_RELATORIO}),
    carteiro_http("Mandar pelo Carteiro", [660, 0]),
]
save("relatorio-mensal-cliente.json", "CjbRelatorioMensal", wf("Cajubyte – Relatório mensal do cliente (MODELO)", n, [
    ("Dia 1 às 8h", "⚙️ CONFIG"), ("⚙️ CONFIG", "Montar relatório (GLPI)"), ("Montar relatório (GLPI)", "Mandar pelo Carteiro")]))

# ============================================================== 5) CONSULTA PELO WHATSAPP (Cajubyte)
CONFIG_CONSULTA = r"""// ====== PREENCHA AQUI (uma vez só: é o robô da CAJUBYTE) ======
return [{ json: {
  grupo: 'COLE_AQUI_O_ID_DO_GRUPO@g.us',   // só responde neste grupo do WhatsApp
  meu_numero: '',   // (opcional) seu número, ex.: '5579999999999' → também responde na conversa "Mensagens para mim"
  waha_url: 'http://waha:3000', waha_sessao: 'default',
  segredo_webhook: '',      // a mesma senha no fim do endereço do webhook no WAHA (...?segredo=ESTA). Vazio = sem trava (só teste)
  segredo_estado: 'TROQUE-ESTE-SEGREDO',   // senha que o servidor usa para mandar o "estado" (discos, backup) a cada 5 min
  kuma_url: 'http://monitor:3001', kuma_pagina: 'cajubyte',   // Monitor (Uptime Kuma) e a página pública de situação
  pcs_url: 'http://localhost:5678/webhook/cajubyte-pcs-painel',  // painel dos PCs (robô Monitoramento dos PCs)
  glpi_url: 'http://glpi/apirest.php', glpi_app_token: '', glpi_user_token: '',   // vazio = não mostra chamados
  glpi_meu_usuario: 'odilon',   // seu usuário no GLPI: as respostas/soluções mandadas daqui ficam no seu nome
  glpi_link: 'https://chamados.cajubyte.com.br',
  // ---- A LISTA: o que vem quando você manda "status" ----
  blocos_status: ['servidor', 'clientes'],
  // ---- CLIENTES: uma linha por cliente. Só preencha o que ele tem (o resto pode ficar vazio). ----
  //  apelidos  = palavras que você pode mandar no grupo para ver só esse cliente
  //  sessao    = sessão do WhatsApp dele no WAHA · monitor = começo do nome dos itens dele no Monitor (ex. '[Café]')
  //  glpi_entidade_id = ID da entidade no GLPI · pcs_chave = chave da empresa no robô dos PCs
  clientes: [
    // { nome: 'Café Exemplo', apelidos: ['cafe', 'café'], sessao: 'cafe-exemplo', monitor: '[Café]', glpi_entidade_id: 2, pcs_chave: '' },
  ],
  entrada: $input.first().json,
}}];"""

ENTENDER = r"""// Entende o pedido (estado do servidor ou comando no grupo). Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const e = cfg.entrada || {}; const b = e.body || {}; const q = e.query || {};
const sem = s => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().trim();
if ($('Estado do servidor').isExecuted) {
  const ok = cfg.segredo_estado && !String(cfg.segredo_estado).startsWith('TROQUE') && (e.headers || {})['x-segredo'] === cfg.segredo_estado;
  if (ok) { const st = $getWorkflowStaticData('global'); st.estado = { ...b, recebido: Date.now() }; }
  return [{ json: { tipo: 'estado', ok } }];
}
if (cfg.segredo_webhook && q.segredo !== cfg.segredo_webhook) return [];
const p = b.payload || {}; if (!String(b.event || '').startsWith('message')) return [];
const chats = [p.from, p.to, p.chatId, (p._data || {}).chatId].filter(Boolean).map(String);
const dig = x => String(x || '').split('@')[0].replace(/\D/g, '');
const meu = dig(cfg.meu_numero);
let chat = null;
if (chats.includes(cfg.grupo)) chat = cfg.grupo;
else if (meu && p.fromMe) {   // conversa "Mensagens para mim" (consigo mesmo)
  const inf = (p._data || {}).Info || {}; const eu = dig(String(inf.Sender || '').split(':')[0]);
  const alvo = inf.Chat ? [dig(inf.Chat), dig(String(inf.RecipientAlt || '').split(':')[0])] : [dig(p.to || p.from)];
  if (!inf.IsGroup && alvo.some(x => x && (x === meu || x === eu)) && (!inf.RecipientAlt || dig(String(inf.RecipientAlt).split(':')[0]) === meu)) chat = meu + '@c.us';
}
if (!chat) return [];
const orig = String(p.body || '').trim().replace(/^[\/!]/, '');
if (p.fromMe) {   // chamados do GLPI: só você (mensagens enviadas pelo seu número)
  let m;
  if ((m = orig.match(/^(?:ver|chamado)\s+#?(\d{1,7})$/i))) return [{ json: { tipo: 'comando', cmd: 'ver', id: +m[1], chat } }];
  if ((m = orig.match(/^responder\s+#?(\d{1,7})\s+([\s\S]{2,})$/i))) return [{ json: { tipo: 'comando', cmd: 'responder', id: +m[1], texto: m[2].trim(), chat } }];
  if ((m = orig.match(/^resolver\s+#?(\d{1,7})\s+([\s\S]{2,})$/i))) return [{ json: { tipo: 'comando', cmd: 'resolver', id: +m[1], texto: m[2].trim(), chat } }];
  if ((m = orig.match(/^(?:chamado|abrir)\s+([\s\S]{4,})$/i))) return [{ json: { tipo: 'comando', cmd: 'abrir', texto: m[1].trim(), chat } }];
  if (/^chamados( abertos)?$/i.test(orig)) return [{ json: { tipo: 'comando', cmd: 'chamados', chat } }];
}
const t = sem(p.body).replace(/^[\/!#]/, '').replace(/\s+/g, ' ');
if (!t || t.length > 40) return [];
const nomes = (cfg.clientes || []).map(c => [sem(c.nome), ...(c.apelidos || []).map(sem)]);
const acha = x => (cfg.clientes || []).find((c, i) => nomes[i].includes(x));
let cmd = null, alvo = null;
if (['status', 'tudo', 'geral', 'como esta', 'como estao'].includes(t)) cmd = 'status';
else if (['servidor', 'server', 'status servidor'].includes(t)) cmd = 'servidor';
else if (['clientes', 'status clientes'].includes(t)) cmd = 'clientes';
else if (['backup', 'backups'].includes(t)) cmd = 'backup';
else if (['ajuda', 'menu', 'comandos', '?', 'oi', 'help'].includes(t)) cmd = 'ajuda';
else { const x = t.replace(/^status /, ''); const c = acha(x); if (c) { cmd = 'cliente'; alvo = c.nome; } }
if (!cmd) return [];
return [{ json: { tipo: 'comando', cmd, alvo, chat } }];"""

RESPONDER = r"""// Busca a situação de tudo e monta a resposta em blocos. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const { cmd, alvo } = $('Entender pedido').first().json;
const ped = $('Entender pedido').first().json;
if (['chamados', 'ver', 'abrir', 'responder', 'resolver'].includes(cmd)) {
  const ST = { 1: '🆕 novo', 2: '👨‍💻 em atendimento', 3: '📅 planejado', 4: '⏸️ pendente', 5: '✅ resolvido', 6: '🔒 fechado' };
  const h2t = h => String(h || '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#0?39;/g, "'").replace(/<br\s*\/?>/gi, '\n')
    .replace(/<\/p>/gi, '\n').replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/\n{3,}/g, '\n\n').trim();
  const t2h = t => '<p>' + String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\n/g, '<br>') + '</p>';
  const dt = d => d ? `${d.slice(8, 10)}/${d.slice(5, 7)} ${d.slice(11, 16)}` : '';
  let texto;
  if (!cfg.glpi_app_token) texto = '⚠️ Preencha os tokens do GLPI no ⚙️ CONFIG do robô de consulta.';
  else {
    const r = (m, p, b, h = {}) => this.helpers.httpRequest({ method: m, url: cfg.glpi_url + p, json: true, body: b, timeout: 20000,
      headers: { 'App-Token': cfg.glpi_app_token, 'Content-Type': 'application/json', ...h } });
    let H;
    try {
      const s = await r('GET', '/initSession', undefined, { Authorization: 'user_token ' + cfg.glpi_user_token }); H = { 'Session-Token': s.session_token };
      const api = (m, p, b) => r(m, p, b, H);
      await api('POST', '/changeActiveEntities', { entities_id: 0, is_recursive: true });
      const nome = cfg.glpi_meu_usuario || 'odilon';
      const eu = ((await api('GET', `/User?searchText[name]=${encodeURIComponent(nome)}`)) || []).find(x => x.name === nome) || {};
      const link = id => `${cfg.glpi_link}/front/ticket.form.php?id=${id}`;
      if (cmd === 'chamados') {
        const ts = ((await api('GET', '/Ticket?range=0-300&expand_dropdowns=true&sort=id&order=DESC')) || []).filter(x => Number(x.status) < 5);
        texto = ts.length ? `🎫 *Chamados abertos (${ts.length})*\n` + ts.slice(0, 25).map(x => `• *#${x.id}* ${String(x.name).slice(0, 50)}\n   ${x.entities_id || ''} · ${ST[x.status] || x.status}${x.time_to_resolve ? ' · prazo ' + dt(x.time_to_resolve) : ''}`).join('\n')
          + '\n\n_ver N · responder N texto · resolver N texto · chamado texto_' : '✅ Nenhum chamado aberto.';
      } else if (cmd === 'ver') {
        const x = await api('GET', `/Ticket/${ped.id}?expand_dropdowns=true`);
        const fs = ((await api('GET', `/Ticket/${ped.id}/ITILFollowup`).catch(() => [])) || []).slice(-3);
        texto = `🎫 *Chamado #${x.id}* – ${x.name}\n🏢 ${x.entities_id || '-'} · ${ST[x.status] || x.status}` + (x.time_to_resolve ? `\n⏱️ Prazo: ${dt(x.time_to_resolve)}` : '')
          + `\n\n${h2t(x.content).slice(0, 600)}` + (fs.length ? '\n\n*Últimas mensagens:*\n' + fs.map(f => `– ${dt(f.date)}: ${h2t(f.content).slice(0, 200)}`).join('\n') : '') + `\n\n${link(x.id)}`;
      } else if (cmd === 'abrir') {
        const tipos = (await api('GET', '/RequestType?range=0-100')) || []; const wp = (tipos.find(x => x.name === 'WhatsApp') || {}).id;
        const nt = await api('POST', '/Ticket', { input: { name: ped.texto.split('\n')[0].slice(0, 80), content: t2h(ped.texto), entities_id: 0, type: 1,
          requesttypes_id: wp || 1, ...(eu.id ? { _users_id_assign: eu.id } : {}) } });
        texto = `✅ Chamado *#${nt.id}* aberto e atribuído a você.\n${link(nt.id)}`;
      } else if (cmd === 'responder') {
        await api('POST', '/ITILFollowup', { input: { itemtype: 'Ticket', items_id: ped.id, content: t2h(ped.texto), is_private: 0, ...(eu.id ? { users_id: eu.id } : {}) } });
        texto = `💬 Resposta registrada no chamado *#${ped.id}*. O cliente recebe pelo WhatsApp/e-mail cadastrado.`;
      } else if (cmd === 'resolver') {
        await api('POST', '/ITILSolution', { input: { itemtype: 'Ticket', items_id: ped.id, content: t2h(ped.texto), ...(eu.id ? { users_id: eu.id } : {}) } });
        texto = `✅ Chamado *#${ped.id}* resolvido. O cliente recebe a solução e o pedido de nota.`;
      }
    } catch (e) { const b = (e.response && e.response.body) || e.message; texto = '⚠️ GLPI: ' + String(typeof b === 'string' ? b : JSON.stringify(b)).slice(0, 250); }
    finally { if (H) await r('GET', '/killSession', undefined, H).catch(() => {}); }
  }
  return [{ json: { texto } }];
}
const sessoes = $input.all().map(i => i.json).flatMap(x => Array.isArray(x) ? x : [x]).filter(s => s && s.name);
const st = $getWorkflowStaticData('global'); const est = st.estado || null;
const get = async (url, h = {}) => { try { return await this.helpers.httpRequest({ url, json: true, timeout: 15000, headers: h }); } catch (e) { return null; } };
const ic = ok => ok ? '✅' : '⚠️';
// Monitor (Uptime Kuma)
const pag = await get(`${cfg.kuma_url}/api/status-page/${cfg.kuma_pagina}`); const hb = await get(`${cfg.kuma_url}/api/status-page/heartbeat/${cfg.kuma_pagina}`);
const mons = ((pag || {}).publicGroupList || []).flatMap(g => g.monitorList || []).map(m => {
  const l = ((hb || {}).heartbeatList || {})[m.id] || []; const u = l[l.length - 1] || {};
  return { nome: m.name, ok: u.status === 1, msg: u.msg || '', up: ((hb || {}).uptimeList || {})[m.id + '_24'] }; });
const prefixos = (cfg.clientes || []).map(c => c.monitor).filter(Boolean);
const monsServidor = mons.filter(m => !prefixos.some(p => m.nome.startsWith(p)));
const sess = nome => sessoes.find(s => s.name === nome);
const sessTxt = s => !s ? 'não encontrada' : s.status === 'WORKING' ? 'conectado' : s.status === 'SCAN_QR_CODE' ? 'DESCONECTADO (precisa ler o QR)' : s.status;
const quando = ms => { if (!ms) return '?'; const m = Math.round((Date.now() - ms) / 60e3); return m < 60 ? `há ${m} min` : `há ${Math.round(m / 60)} h`; };
const blocoServidor = (detalhe) => {
  const ruins = monsServidor.filter(m => !m.ok); const l = [`🖥️ *SERVIDOR CAJUBYTE* ${ic(!ruins.length && pag)}`];
  if (!pag) l.push('⚠️ Não consegui falar com o Monitor.');
  else l.push(ruins.length ? ruins.map(m => `⚠️ ${m.nome}${m.msg ? ' – ' + m.msg : ''}`).join('\n') : `Programas e endereços: ${monsServidor.length} de ${monsServidor.length} OK`);
  const w = sess(cfg.waha_sessao); l.push(`💬 WhatsApp: ${sessTxt(w)}`);
  if (est) { l.push(`💾 Backup: ${est.backup || '?'}`);
    if (detalhe) l.push(`🩺 Checagem: ${est.saude || '?'}`, `🖴 Sistema: ${est.disco_sistema || '?'} · Dados: ${est.disco_dados || '?'}`,
                        `🧠 Memória: ${est.memoria || '?'} · 🌡️ CPU: ${est.temperatura || '?'}`, `🔄 Atualizações: ${est.atualizacoes || '?'}`, `⏱️ Ligado ${est.ligado || '?'}`);
    else l.push(`🖴 Discos: ${est.disco_sistema || '?'} / ${est.disco_dados || '?'} · 🌡️ ${est.temperatura || '?'}`);
    if (Date.now() - est.recebido > 15 * 60e3) l.push(`⚠️ Dados do servidor de ${quando(est.recebido)}`);
  } else l.push('⚠️ Ainda não recebi os dados de discos e backup.');
  if (detalhe) { const q = monsServidor.filter(m => typeof m.up === 'number' && m.up < 0.99); if (q.length) l.push('📉 Quedas 24 h: ' + q.map(m => `${m.nome} ${(m.up * 100).toFixed(1)}%`).join(', ')); }
  return l.join('\n'); };
const glpiAbertos = async (ent) => { if (!cfg.glpi_app_token || ent == null || ent === '') return null;
  const r = (m, p, b, h = {}) => this.helpers.httpRequest({ method: m, url: cfg.glpi_url + p, json: true, body: b, timeout: 15000, headers: { 'App-Token': cfg.glpi_app_token, 'Content-Type': 'application/json', ...h } });
  try { const s = await r('GET', '/initSession', undefined, { Authorization: 'user_token ' + cfg.glpi_user_token }); const H = { 'Session-Token': s.session_token };
    try { await r('POST', '/changeActiveEntities', { entities_id: Number(ent), is_recursive: true }, H);
      const t = await r('GET', '/Ticket?range=0-500', undefined, H); return (Array.isArray(t) ? t : []).filter(x => Number(x.status) < 5).length; }
    finally { await r('GET', '/killSession', undefined, H).catch(() => {}); } } catch (e) { return null; } };
const blocoCliente = async (c, detalhe) => {
  const l = []; let ok = true;
  if (c.sessao) { const s = sess(c.sessao); const b = s && s.status === 'WORKING'; ok = ok && b; l.push(`${ic(b)} WhatsApp/robô: ${sessTxt(s)}`); }
  const ms = c.monitor ? mons.filter(m => m.nome.startsWith(c.monitor)) : [];
  if (ms.length) { const r = ms.filter(m => !m.ok); ok = ok && !r.length; l.push(r.length ? r.map(m => `⚠️ ${m.nome.replace(c.monitor, '').trim()} fora do ar`).join('\n') : `✅ Sites/sistemas: ${ms.length} OK`); }
  if (c.pcs_chave) { const p = await get(`${cfg.pcs_url}?acao=dados&chave=${encodeURIComponent(c.pcs_chave)}`);
    const pcs = (p && p.ok && p.pcs) || null;
    if (!pcs) l.push('⚠️ PCs: sem resposta do monitoramento');
    else { const prob = pcs.filter(x => (x.resumo || {}).problema || x.sem_contato); const aten = pcs.filter(x => !prob.includes(x) && (x.resumo || {}).atencao);
      ok = ok && !prob.length;
      l.push(prob.length ? `⚠️ PCs com problema: ${prob.map(x => x.pc + (x.sem_contato ? ' (sem sinal)' : '')).join(', ')}` : `✅ PCs: ${pcs.length} sem problema`);
      if (aten.length && detalhe) l.push(`🟡 Atenção: ${aten.map(x => x.pc).join(', ')}`); } }
  const ch = await glpiAbertos(c.glpi_entidade_id); if (ch != null) l.push(`${ch ? '🔧' : '✅'} Chamados abertos: ${ch}`);
  if (!l.length) l.push('(nada configurado para este cliente na lista)');
  return `🏢 *${c.nome.toUpperCase()}* ${ic(ok)}\n` + (detalhe ? l.join('\n') : l.join('\n')); };
let partes = [];
const hora = new Date().toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
if (cmd === 'ajuda') partes.push('🤖 *Comandos* (mande no grupo):\n• *status* – tudo (servidor + clientes)\n• *chamados* – chamados abertos no GLPI\n• *ver 12* · *responder 12 texto* · *resolver 12 texto* · *chamado texto* (abre)\n• *servidor* – servidor em detalhe\n• *clientes* – um bloco por cliente\n• *backup* – último backup\n'
  + ((cfg.clientes || []).length ? '• nome do cliente: ' + cfg.clientes.map(c => `*${(c.apelidos || [])[0] || c.nome}*`).join(', ') : '• (nenhum cliente na lista ainda)'));
if (cmd === 'backup') partes.push(`💾 *Backup*\n${est ? est.backup : 'sem dados ainda'}`);
if (cmd === 'servidor' || (cmd === 'status' && (cfg.blocos_status || []).includes('servidor'))) partes.push(blocoServidor(cmd === 'servidor'));
if (cmd === 'clientes' || (cmd === 'status' && (cfg.blocos_status || []).includes('clientes'))) {
  if (!(cfg.clientes || []).length) partes.push('🏢 *CLIENTES*\nNenhum cliente na lista ainda (⚙️ CONFIG do robô "Consulta pelo WhatsApp").');
  for (const c of cfg.clientes || []) partes.push(await blocoCliente(c, false)); }
if (cmd === 'cliente') partes.push(await blocoCliente((cfg.clientes || []).find(c => c.nome === alvo), true));
return [{ json: { texto: `🤖 *Consulta Cajubyte* · ${hora}\n\n` + partes.join('\n\n') } }];"""

c = "$('⚙️ CONFIG').first().json"
n = [
    note("## 🤖 Consulta pelo WhatsApp (Cajubyte)\n"
         "No grupo do servidor, mande: **status**, **servidor**, **clientes**, **backup**, **ajuda** ou o **nome de um cliente**.\n"
         "A resposta vem em blocos (servidor + um por cliente). A **lista de clientes** e o que aparece no *status* ficam no ⚙️ CONFIG.\n\n"
         "O servidor manda discos/backup/temperatura a cada 5 min para o endereço *cajubyte-estado*.\n"
         "WAHA: webhook da sessão com o evento **message.any** apontando para *cajubyte-consulta*. Credencial: **WAHA API**.", [-60, -420], 560, 320),
    node("Mensagem no grupo", "n8n-nodes-base.webhook", 2, [0, 0], {"httpMethod": "POST", "path": "cajubyte-consulta", "options": {}}, webhookId=str(uuid.uuid4())),
    node("Estado do servidor", "n8n-nodes-base.webhook", 2, [0, 220], {"httpMethod": "POST", "path": "cajubyte-estado", "options": {}}, webhookId=str(uuid.uuid4())),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 100], {"jsCode": CONFIG_CONSULTA}),
    node("Entender pedido", "n8n-nodes-base.code", 2, [440, 100], {"jsCode": ENTENDER}),
    se("É comando?", [660, 100], "={{ $json.tipo === 'comando' }}"),
    node("Situação do WhatsApp", "n8n-nodes-base.httpRequest", 4.2, [880, 0], {
        "url": f"={{{{ {c}.waha_url }}}}/api/sessions?all=true", "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth", "options": {}}, onError="continueRegularOutput", alwaysOutputData=True),
    node("Montar resposta", "n8n-nodes-base.code", 2, [1100, 0], {"jsCode": RESPONDER}),
    node("Responder no grupo", "n8n-nodes-base.httpRequest", 4.2, [1320, 0], {
        "method": "POST", "url": f"={{{{ {c}.waha_url }}}}/api/sendText", "authentication": "genericCredentialType",
        "genericAuthType": "httpHeaderAuth", "sendBody": True, "specifyBody": "json",
        "jsonBody": f"={{{{ JSON.stringify({{ session: {c}.waha_sessao, chatId: $('Entender pedido').first().json.chat || {c}.grupo, text: $json.texto }}) }}}}",
        "options": {}}, onError="continueRegularOutput"),
]
save("consulta-whatsapp.json", "CjbConsultaWpp001", wf("Cajubyte – Consulta pelo WhatsApp (status do servidor e clientes)", n, [
    ("Mensagem no grupo", "⚙️ CONFIG"), ("Estado do servidor", "⚙️ CONFIG"), ("⚙️ CONFIG", "Entender pedido"),
    ("Entender pedido", "É comando?"), ("É comando?", "Situação do WhatsApp", 0), ("Situação do WhatsApp", "Montar resposta"),
    ("Montar resposta", "Responder no grupo")]))

# ================================================================ 6) MONITOR → GLPI (incidentes)
CONFIG_INC = r"""// ====== PREENCHA AQUI ======
return [{ json: {
  segredo: 'TROQUE-ESTE-SEGREDO',   // a mesma senha no fim do endereço do webhook no Monitor (...?segredo=ESTA)
  glpi_url: 'http://glpi/apirest.php', glpi_app_token: 'COLE_AQUI_O_APP_TOKEN', glpi_user_token: 'COLE_AQUI_O_USER_TOKEN',
  glpi_meu_usuario: 'odilon',       // o chamado fica atribuído a você
  // nome do monitor começa com → empresa (entidade) no GLPI. O resto vai para a Cajubyte (0)
  entidades: [
    // { prefixo: '[Café]', entidade_id: 2 },
  ],
  ignorar: [],                      // monitores que NÃO devem abrir chamado (nome exato)
  entrada: $input.first().json,
}}];"""

INCIDENTE = r"""// Monitor caiu → abre chamado; voltou → resolve com o tempo fora do ar. Não precisa mexer aqui.
const cfg = $('⚙️ CONFIG').first().json; const e = cfg.entrada || {}; const q = e.query || {}; const b = e.body || {};
if (!cfg.segredo || String(cfg.segredo).startsWith('TROQUE') || q.segredo !== cfg.segredo) return [{ json: { ok: false, erro: 'segredo' } }];
const hb = b.heartbeat || {}; const mon = b.monitor || {}; const nome = String(mon.name || '').trim();
if (!nome || ![0, 1].includes(Number(hb.status))) return [{ json: { ok: true, ignorado: 'sem monitor/estado (teste?)' } }];
if ((cfg.ignorar || []).includes(nome)) return [{ json: { ok: true, ignorado: nome } }];
const caiu = Number(hb.status) === 0;
const st = $getWorkflowStaticData('global'); st.abertos = st.abertos || {};
const r = (m, p, bd, h = {}) => this.helpers.httpRequest({ method: m, url: cfg.glpi_url + p, json: true, body: bd, timeout: 20000,
  headers: { 'App-Token': cfg.glpi_app_token, 'Content-Type': 'application/json', ...h } });
const hora = d => new Date(d).toLocaleString('pt-BR', { timeZone: 'America/Sao_Paulo', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
const esc = t => String(t || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
let H;
try {
  const s = await r('GET', '/initSession', undefined, { Authorization: 'user_token ' + cfg.glpi_user_token }); H = { 'Session-Token': s.session_token };
  const api = (m, p, bd) => r(m, p, bd, H);
  await api('POST', '/changeActiveEntities', { entities_id: 0, is_recursive: true });
  const aberto = st.abertos[nome];
  if (caiu) {
    if (aberto) {   // já tem chamado: só anota (o chamado ainda está aberto?)
      const tk = await api('GET', `/Ticket/${aberto.id}`).catch(() => null);
      if (tk && Number(tk.status) < 5) return [{ json: { ok: true, ja_aberto: aberto.id } }];
    }
    const titulo = `[Monitor] Fora do ar: ${nome}`.slice(0, 120);
    const ja = ((await api('GET', `/Ticket?range=0-50&sort=id&order=DESC&searchText[name]=${encodeURIComponent(titulo)}`).catch(() => [])) || [])
      .find(t => t.name === titulo && Number(t.status) < 5);
    if (ja) { st.abertos[nome] = { id: ja.id, desde: aberto ? aberto.desde : Date.now() }; return [{ json: { ok: true, ja_aberto: ja.id } }]; }
    const ent = ((cfg.entidades || []).find(x => nome.startsWith(x.prefixo)) || {}).entidade_id || 0;
    const tipos = (await api('GET', '/RequestType?range=0-100')) || []; const rt = (tipos.find(x => x.name === 'Monitor (automático)') || {}).id;
    const cats = (await api('GET', '/ITILCategory?range=0-300')) || []; const cat = (cats.find(x => x.name === 'Internet e rede (Wi-Fi)') || {}).id;
    const nm = cfg.glpi_meu_usuario || 'odilon';
    const eu = ((await api('GET', `/User?searchText[name]=${encodeURIComponent(nm)}`)) || []).find(x => x.name === nm) || {};
    const nt = await api('POST', '/Ticket', { input: { name: titulo, entities_id: ent, type: 1, urgency: 4,
      content: `<p>O Monitor (Uptime Kuma) acusou <b>${esc(nome)}</b> fora do ar em ${hora(Date.now())}.</p><p>Detalhe: ${esc(hb.msg || b.msg || '-')}</p><p><i>Chamado aberto automaticamente. Ele é resolvido sozinho quando o monitor voltar.</i></p>`,
      requesttypes_id: rt || 1, itilcategories_id: cat || 0, ...(eu.id ? { _users_id_assign: eu.id } : {}) } });
    st.abertos[nome] = { id: nt.id, desde: Date.now() };
    return [{ json: { ok: true, aberto: nt.id } }];
  }
  if (!aberto) return [{ json: { ok: true, nada: 'voltou sem chamado aberto' } }];
  const min = Math.max(1, Math.round((Date.now() - aberto.desde) / 60000));
  const dur = min >= 60 ? `${Math.floor(min / 60)} h ${min % 60} min` : `${min} min`;
  await api('POST', '/ITILSolution', { input: { itemtype: 'Ticket', items_id: aberto.id,
    content: `<p>Voltou ao normal em ${hora(Date.now())}. Ficou fora do ar por cerca de <b>${dur}</b>.</p><p>Detalhe: ${esc(hb.msg || '-')}</p>` } }).catch(() => {});
  delete st.abertos[nome];
  return [{ json: { ok: true, resolvido: aberto.id, fora_do_ar: dur } }];
} catch (err) { const x = (err.response && err.response.body) || err.message; return [{ json: { ok: false, erro: String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 300) } }]; }
finally { if (H) await r('GET', '/killSession', undefined, H).catch(() => {}); }"""

n = [
    note("## 🚨 Monitor → GLPI (incidentes)\nO **Monitor (Uptime Kuma)** chama este robô quando algo cai ou volta.\n"
         "- **Caiu** → abre o chamado `[Monitor] Fora do ar: NOME` (urgência alta, atribuído a você, origem *Monitor (automático)*).\n"
         "- **Voltou** → coloca a **solução** com o tempo fora do ar (o chamado se resolve sozinho).\n"
         "Assim fica o **histórico** de quedas de cada cliente (entra no relatório mensal).\n\n"
         "**No Monitor:** Configurações → Notificações → *Webhook* → `http://n8n:5678/webhook/cajubyte-incidente?segredo=SENHA` (JSON) e ligue nos monitores.", [-140, -380], 560, 300),
    node("Monitor avisou", "n8n-nodes-base.webhook", 2, [0, 0], {"httpMethod": "POST", "path": "cajubyte-incidente", "options": {}}, webhookId=str(uuid.uuid4())),
    node("⚙️ CONFIG", "n8n-nodes-base.code", 2, [220, 0], {"jsCode": CONFIG_INC}),
    node("Abrir ou resolver chamado", "n8n-nodes-base.code", 2, [440, 0], {"jsCode": INCIDENTE}),
]
save("incidentes-monitor.json", "CjbIncidentesMon1", wf("Cajubyte – Monitor → chamados no GLPI (incidentes)", n, [
    ("Monitor avisou", "⚙️ CONFIG"), ("⚙️ CONFIG", "Abrir ou resolver chamado")]))
