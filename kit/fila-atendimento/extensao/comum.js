// Funções usadas pelo popup, pelas opções e pelo fundo.
const api = globalThis.browser ?? globalThis.chrome;
async function lerConfig() {
  const c = await api.storage.local.get(['painel']);
  let url = (c.painel || '').trim();
  if (!url) {  // instalação pronta: arquivo config-local.json ao lado do manifest (não vai para o GitHub)
    try { const r = await fetch(api.runtime.getURL('config-local.json')); if (r.ok) url = ((await r.json()).painel || '').trim(); } catch (e) {}
  }
  if (!url) return null;
  try { const u = new URL(url); return { painel: u.href, chave: u.searchParams.get('chave') || '', base: u.origin + u.pathname }; }
  catch (e) { return null; }
}
async function buscarDados(cfg) {
  const r = await fetch(`${cfg.base}?acao=dados&chave=${encodeURIComponent(cfg.chave)}`, { cache: 'no-store' });
  if (r.status === 401) throw new Error('Chave inválida: confira o link do painel nas opções.');
  if (r.status === 403) throw new Error('Fila suspensa por pendência na mensalidade. Fale com a Cajubyte.');
  if (!r.ok) throw new Error('O painel não respondeu (erro ' + r.status + ').');
  return r.json();
}
