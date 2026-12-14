(async () => {
  const el = document.getElementById('painel'), msg = document.getElementById('msg');
  el.value = (await api.storage.local.get('painel')).painel || '';
  document.getElementById('salvar').onclick = async () => {
    await api.storage.local.set({ painel: el.value.trim() });
    const cfg = await lerConfig();
    if (!cfg) { msg.textContent = '❌ Link inválido.'; return; }
    try { const d = await buscarDados(cfg); msg.textContent = `✅ Funcionando! ${d.empresa || ''}: ${d.fila.length} pessoa(s) esperando agora.`; }
    catch (e) { msg.textContent = '❌ ' + e.message; }
  };
})();
