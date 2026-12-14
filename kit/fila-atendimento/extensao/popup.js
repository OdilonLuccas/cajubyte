(async () => {
  const cfg = await lerConfig();
  document.getElementById('opcoes').onclick = () => api.runtime.openOptionsPage();
  if (!cfg) {
    document.getElementById('janela').disabled = true;
    document.getElementById('conteudo').innerHTML = '<div class="aviso">Falta configurar o link do painel da fila.<br><button id="cfg">Configurar agora</button></div>';
    document.getElementById('cfg').onclick = () => api.runtime.openOptionsPage();
    return;
  }
  const f = document.createElement('iframe'); f.src = cfg.painel; document.getElementById('conteudo').appendChild(f);
  document.getElementById('janela').onclick = async () => {
    const w = await api.windows.create({ url: cfg.painel, type: 'popup', width: 440, height: 720 });
    await api.storage.local.set({ janela: w.id }); window.close();
  };
  api.runtime.sendMessage('conferir').catch(() => {});
})();
