// Fundo: confere a fila a cada 20 s, mostra o número no ícone e avisa quando alguém novo entra.
if (typeof importScripts === 'function') importScripts('comum.js');
const INTERVALO_MIN = 1 / 3; // 20 segundos

async function conferir() {
  const cfg = await lerConfig();
  if (!cfg) { api.action.setBadgeText({ text: '?' }); api.action.setBadgeBackgroundColor({ color: '#6b7280' }); return; }
  try {
    const d = await buscarDados(cfg);
    const fila = d.fila || [];
    const maior = fila.length ? (Date.now() - Math.min(...fila.map(p => p.entrou))) / 60000 : 0;
    api.action.setBadgeText({ text: fila.length ? String(fila.length) : '' });
    api.action.setBadgeBackgroundColor({ color: maior >= d.alerta_vermelho_min ? '#E8542F' : (maior >= d.alerta_amarelo_min ? '#F6B21A' : '#2BB673') });
    api.action.setTitle({ title: fila.length ? `${fila.length} esperando · maior espera ${Math.round(maior)} min` : 'Ninguém esperando' });
    const { vistos = [] } = await api.storage.local.get('vistos');
    const novos = fila.filter(p => !vistos.includes(p.id));
    for (const p of novos) {
      api.notifications.create('fila-' + p.id, { type: 'basic', iconUrl: 'icones/96.png',
        title: '🙋 ' + (p.nome || 'Cliente') + ' quer falar com um atendente', message: p.mensagem || 'Pediu atendimento pelo WhatsApp.' });
    }
    await api.storage.local.set({ vistos: fila.map(p => p.id) });
  } catch (e) {
    api.action.setBadgeText({ text: '!' }); api.action.setBadgeBackgroundColor({ color: '#8a1c0e' });
    api.action.setTitle({ title: 'Fila: ' + e.message });
  }
}
api.alarms.create('fila', { periodInMinutes: INTERVALO_MIN });
api.alarms.onAlarm.addListener((a) => { if (a.name === 'fila') conferir(); });
api.runtime.onStartup?.addListener(conferir);
api.runtime.onInstalled.addListener(conferir);
api.storage.onChanged.addListener((m) => { if (m.painel) conferir(); });
api.notifications.onClicked.addListener(async () => { const cfg = await lerConfig(); if (cfg) abrirJanela(cfg.painel); });
api.runtime.onMessage.addListener((msg) => { if (msg === 'conferir') conferir(); });

async function abrirJanela(url) {
  const { janela } = await api.storage.local.get('janela');
  if (janela) { try { await api.windows.update(janela, { focused: true }); return; } catch (e) {} }
  const w = await api.windows.create({ url, type: 'popup', width: 440, height: 720 });
  await api.storage.local.set({ janela: w.id });
}
