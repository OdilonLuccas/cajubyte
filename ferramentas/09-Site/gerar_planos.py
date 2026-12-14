#!/usr/bin/env python3
"""Gera as páginas de detalhe dos planos do site da Cajubyte.

Uso:  python3 gerar_planos.py
Saída: ~/Projetos/cajubyte-site/planos/<plano>/index.html

Para mudar preço, texto ou exemplo de um plano, edite a lista PLANOS abaixo e rode de novo.
"""
import os, json, html
from urllib.parse import quote

SITE = os.environ.get("CAJUBYTE_SITE", os.path.expanduser("~/Projetos/cajubyte-site"))
WA = "5579999999999"
URL = "https://cajubyte.com.br"

def wa(msg):
    return f"https://wa.me/{WA}?text={quote(msg)}"

WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2zm5.82 14.01c-.25.69-1.44 1.32-1.98 1.37-.51.05-1 .24-3.36-.7-2.84-1.12-4.64-4.03-4.78-4.22-.14-.19-1.14-1.52-1.14-2.9s.72-2.06.98-2.34c.25-.28.56-.35.74-.35h.53c.17 0 .4-.06.63.48.24.56.8 1.95.87 2.09.07.14.12.31.02.5-.09.19-.14.31-.28.47-.14.17-.29.37-.42.5-.14.14-.28.29-.12.57.16.28.72 1.19 1.55 1.93 1.07.95 1.97 1.24 2.25 1.38.28.14.44.12.6-.07.17-.19.7-.82.89-1.1.19-.28.37-.23.63-.14.25.09 1.62.76 1.9.9.28.14.46.21.53.33.07.12.07.69-.18 1.38z"/></svg>'

# ---------------------------------------------------------------- exemplos visuais
def chat(nome, emoji, status, msgs):
    linhas = []
    for m in msgs:
        if m[0] == "day":
            linhas.append(f'<div class="day">{m[1]}</div>')
        else:
            lado, texto, hora = m[0], m[1], m[2]
            opt = "".join(f'<span class="opt">{o}</span>' for o in (m[3] if len(m) > 3 else []))
            linhas.append(f'<div class="msg {lado}">{texto}{opt}<i>{hora}</i></div>')
    return (f'<div class="phone"><div class="scr"><div class="bar"><div class="av">{emoji}</div>'
            f'<div><b>{nome}</b><small>{status}</small></div></div>'
            f'<div class="chat">{"".join(linhas)}</div></div></div>')

DEMO_ESSENCIAL = '''<div class="panel"><div class="ph"><b>Relatório mensal · Escritório Exemplo</b><span>Novembro</span></div><div class="pb">
<div class="kpis"><div class="kpi"><b>7</b><span>chamados resolvidos</span></div><div class="kpi"><b>38 min</b><span>tempo médio</span></div><div class="kpi"><b>100%</b><span>backups OK</span></div></div>
<table><thead><tr><th>Chamado</th><th>Como</th><th>Status</th></tr></thead><tbody>
<tr><td>Impressora não imprime (recepção)</td><td>Remoto</td><td><span class="st ok">Resolvido</span></td></tr>
<tr><td>Computador lento (financeiro)</td><td>Remoto</td><td><span class="st ok">Resolvido</span></td></tr>
<tr><td>E-mail sem sincronizar no celular</td><td>Remoto</td><td><span class="st ok">Resolvido</span></td></tr>
<tr><td>Troca de HD por SSD (sala 2)</td><td>Visita</td><td><span class="st ok">Resolvido</span></td></tr>
<tr><td>Atualização do Windows em 5 PCs</td><td>Agendado</td><td><span class="st wait">Sexta, 18h</span></td></tr>
</tbody></table></div></div>'''

DEMO_PLANTAO = '''<div class="panel"><div class="ph"><b>Ocorrência · Clínica Exemplo</b><span>Sábado</span></div><div class="pb">
<ol class="tl">
<li><time>22:47</time><p><b>Alerta:</b> sistema de agendamento fora do ar. O responsável chama no WhatsApp do plantão.</p></li>
<li><time>23:02</time><p><b>Atendimento iniciado</b> por acesso remoto seguro.</p></li>
<li><time>23:20</time><p><b>Causa encontrada:</b> atualização automática travou o serviço do banco de dados.</p></li>
<li class="done"><time>23:41</time><p><b>Resolvido.</b> Sistema no ar, backup conferido e relatório enviado. Segunda-feira abre normal.</p></li>
</ol></div></div>'''

DEMO_ATENDENTE = chat("Clínica Exemplo", "🩺", "online", [
    ("day", "HOJE"),
    ("out", "Oi, boa noite! Vocês têm horário pra limpeza essa semana?", "21:14"),
    ("in", "Boa noite! 😊 Sou a assistente virtual da Clínica Exemplo. Tenho estes horários para <b>limpeza</b>:", "21:14", ["Qui 09:00", "Qui 14:30", "Sex 10:00"]),
    ("out", "Quinta 14:30", "21:15"),
    ("in", "Prontinho! ✅ <b>Limpeza</b> marcada para <b>quinta, 14:30</b>. Vou te lembrar um dia antes. Quer receber o endereço?", "21:15"),
    ("out", "Quero sim", "21:15"),
    ("in", "📍 Av. Exemplo, 123 – Aracaju. Até quinta! Se precisar falar com a recepção, é só digitar <b>atendente</b>.", "21:15"),
    ("day", "QUARTA"),
    ("in", "Oi! Lembrete: sua <b>limpeza</b> é amanhã às <b>14:30</b>. Confirma presença?", "09:00", ["✅ Confirmo", "🔁 Remarcar"]),
])

DEMO_PROTEGIDA = '''<div class="ba">
<div class="b"><h4>❌ Antes</h4><ul><li>Mesma senha em tudo</li><li>Backup “quando lembra”, num pendrive</li><li>Wi-Fi dos clientes = Wi-Fi do caixa</li><li>Equipe nunca ouviu falar de golpe do Pix</li><li>Fichas de clientes no WhatsApp pessoal</li></ul></div>
<div class="a"><h4>✅ Depois</h4><ul><li>Senhas num cofre, com verificação em 2 etapas</li><li>Backup automático: local + nuvem, testado</li><li>Wi-Fi de visitantes separado</li><li>Equipe treinada para reconhecer golpes</li><li>Dados de clientes organizados (LGPD básica)</li></ul></div>
</div>
<div class="gcard" style="margin-top:16px"><b>🚨 Exemplo de golpe que a equipe aprende a reconhecer</b><p style="margin-top:6px;color:#4A5A6E">“Oi, aqui é do financeiro do fornecedor. Mudamos a conta: pague o boleto deste mês por este Pix novo…”<br><b style="color:#137a3b">Regra da casa:</b> mudou dado de pagamento? Confirma por ligação antes de pagar.</p></div>'''

DEMO_COBRANCA = chat("Escola Exemplo", "🎒", "mensagem automática", [
    ("day", "DIA 03"),
    ("in", "Olá, Maria! 👋 A mensalidade do <b>Pedro</b> (R$ 450,00) vence dia <b>05/12</b>.<br>Pague pelo Pix copia e cola abaixo — é rapidinho:", "08:00", ["📋 Copiar código Pix"]),
    ("out", "Pago! 🙏", "10:32"),
    ("in", "Recebemos seu pagamento ✅ Obrigado, Maria! O recibo está no seu e-mail.", "10:32"),
]) + '''<div class="panel" style="margin-top:18px"><div class="ph"><b>Resumo da semana</b><span>enviado toda segunda</span></div><div class="pb">
<table><thead><tr><th>Cliente</th><th>Valor</th><th>Status</th></tr></thead><tbody>
<tr><td>Maria S.</td><td>R$ 450</td><td><span class="st ok">Pago</span></td></tr>
<tr><td>João P.</td><td>R$ 450</td><td><span class="st wait">Vence dia 05</span></td></tr>
<tr><td>Ana C.</td><td>R$ 380</td><td><span class="st late">2º lembrete enviado</span></td></tr>
</tbody></table></div></div>'''

DEMO_PRESENCA = '''<div class="browser"><div class="bh"><i></i><i></i><i></i><span class="url">🔒 cafeexemplo.com.br</span></div>
<div class="mini"><div class="mh"><b>☕ Café Exemplo</b><span>Café da manhã e bolos caseiros · Aracaju</span><br><a href="#" onclick="return false">Pedir pelo WhatsApp</a></div>
<div class="mb"><div>🥐<br>Cardápio</div><div>🕗<br>7h às 19h</div><div>📍<br>Como chegar</div></div></div></div>
<div class="gcard"><b>Café Exemplo</b><br><span class="stars">★★★★★</span> <span style="color:#4A5A6E">4,9 · Cafeteria em Aracaju</span><br><span style="color:#137a3b;font-weight:700">Aberto</span> <span style="color:#4A5A6E">· Fecha às 19:00</span>
<div class="row"><span>Rotas</span><span>Ligar</span><span>Site</span><span>WhatsApp</span></div></div>
<div class="gcard"><b>✉️ contato@cafeexemplo.com.br</b><br><span style="color:#4A5A6E">E-mail com o nome da sua empresa — passa muito mais confiança que um @gmail.</span></div>'''

# ---------------------------------------------------------------- planos
PLANOS = [
 dict(slug="suporte-essencial", nome="Suporte Essencial", emoji="🖥️",
  titulo='Sua TI funcionando,<br><span>sem dor de cabeça.</span>',
  lead="Suporte técnico mensal para pequenas empresas: chamou, resolvo — de preferência remoto, em minutos, e com visita agendada quando precisa ir até aí.",
  preco="R$ 290", unid="/mês", nota="a partir de · valor final conforme o número de computadores",
  destaques=["Suporte remoto de seg. a sex., 8h às 18h","Visita presencial agendada (Aracaju)","Antivírus e atualizações em dia","Backup monitorado","Relatório mensal do que foi feito"],
  para=[("Escritórios","contabilidade, advocacia, imobiliárias"),("Clínicas e consultórios","recepção e sistema sempre funcionando"),("Comércio","caixa, impressora fiscal e Wi-Fi"),("Quem não tem TI","e hoje “chama o sobrinho”")],
  inclui=[("🎧","Suporte remoto","Acesso remoto seguro para resolver na hora, sem esperar visita."),("🚗","Visita agendada","Quando o problema exige ir até a empresa, em Aracaju."),("🛡️","Antivírus e atualizações","Computadores protegidos e atualizados fora do horário de trabalho."),("💾","Backup monitorado","Conferimos se o backup está rodando — e se dá para recuperar."),("📋","Inventário","Lista de equipamentos, licenças e senhas organizada."),("📊","Relatório mensal","Você sabe exatamente o que foi feito e o que precisa de atenção.")],
  demo_titulo="Na prática: o relatório que você recebe todo mês", demo_txt=["Cada chamado fica registrado: o que aconteceu, como foi resolvido e quanto tempo levou.","No fim do mês, você recebe um resumo simples — sem “tecniquês”."],
  demo_lista=["Chamados abertos pelo WhatsApp","Acompanhamento de cada problema","Visão clara de onde está o gargalo"],
  demo=DEMO_ESSENCIAL,
  passos=[("Diagnóstico grátis","Levantamos computadores, rede, backup e pontos de risco."),("Organização inicial","Instalo o acesso remoto, antivírus e confiro o backup."),("Suporte no dia a dia","Chamou no WhatsApp, eu atendo."),("Relatório mensal","Resumo do mês e recomendações.")],
  nao=["Atendimento fora do horário (veja o Plantão 24h)","Compra de peças e equipamentos","Projetos grandes (ex.: trocar toda a rede)"],
  faq=[("Quantos chamados posso abrir?","Os chamados do dia a dia estão inclusos. O valor do plano é definido pelo número de computadores, combinado na proposta."),("E se precisar de peça nova?","Eu indico a peça certa e o melhor custo. A peça é paga à parte, sem margem escondida."),("Vocês atendem fora de Aracaju?","O suporte remoto atende qualquer cidade. Visitas presenciais são em Aracaju.")]),
 dict(slug="plantao-24h", nome="Plantão 24h", emoji="🌙",
  titulo='Deu problema às 23h?<br><span>Tem quem resolva.</span>',
  lead="Para empresas que não podem parar: tudo do Suporte Essencial + atendimento remoto de emergência a qualquer hora, inclusive fins de semana e feriados.",
  preco="R$ 490", unid="/mês", nota="a partir de · valor final conforme o número de computadores",
  destaques=["Tudo do Suporte Essencial","Emergências remotas 24h, 7 dias","Resposta em até 2 horas","Prioridade no atendimento","Relatório de cada ocorrência"],
  para=[("Clínicas e laboratórios","sistema de agenda e prontuário no ar"),("Comércio com horário estendido","caixa e maquininha funcionando"),("Hotéis e pousadas","reservas e Wi-Fi dos hóspedes"),("E-commerce","loja on-line que vende à noite")],
  inclui=[("🖥️","Tudo do Essencial","Suporte em horário comercial, visitas agendadas, antivírus, backup e relatório."),("🌙","Emergência 24/7","Acionamento por WhatsApp a qualquer hora, inclusive domingos e feriados."),("⏱️","Resposta em até 2 h","Compromisso de começar o atendimento rápido, quando cada minuto parado custa."),("🚀","Prioridade","Seus chamados passam na frente da fila."),("🔐","Acesso remoto seguro","Resolvo à distância, com segurança e registro de tudo."),("📝","Relatório da ocorrência","O que aconteceu, a causa e o que foi feito para não repetir.")],
  demo_titulo="Na prática: uma noite de sábado", demo_txt=["Exemplo de como funciona quando algo para fora do horário comercial.","Você chama, eu entro remotamente, resolvo e explico o que houve."],
  demo_lista=["Acionamento direto pelo WhatsApp","Atendimento remoto, sem esperar segunda-feira","Relatório com causa e prevenção"],
  demo=DEMO_PLANTAO,
  passos=[("Diagnóstico grátis","Entendo o que não pode parar no seu negócio."),("Preparação","Acesso remoto, monitoramento e contatos de emergência definidos."),("Plantão ativo","Emergência? Um WhatsApp e eu entro em ação."),("Relatório","Cada ocorrência documentada.")],
  nao=["Visitas presenciais fora do horário comercial","Compra de peças e equipamentos","Problemas da operadora de internet (eu abro o chamado e acompanho)"],
  faq=[("O plantão inclui ir até a empresa de madrugada?","O plantão 24h é remoto. Visitas presenciais são agendadas em horário comercial."),("O que conta como emergência?","Algo que para o seu negócio: sistema fora do ar, rede caída, computador principal sem ligar, suspeita de invasão."),("E se o problema for na internet da operadora?","Eu confirmo que é a operadora, abro o chamado com eles e acompanho até voltar.")]),
 dict(slug="atendente-whatsapp", nome="Atendente no WhatsApp", emoji="💬",
  titulo='Seu WhatsApp atendendo<br><span>até de madrugada.</span>',
  lead="Um assistente automático que responde dúvidas, mostra horários, agenda e confirma na véspera — e chama uma pessoa da equipe quando precisa.",
  preco="R$ 990", unid=" + R$ 149/mês", nota="a partir de · implantação + mensalidade (hospedagem e ajustes)",
  destaques=["Responde dúvidas 24h","Agenda direto na sua agenda Google","Lembrete na véspera (menos faltas)","Passa para um humano quando precisa","Ajustes mensais inclusos"],
  para=[("Clínicas e consultórios","agendamento e confirmação de consultas"),("Salões e estúdios","cliente marca sozinho, a qualquer hora"),("Restaurantes e delivery","cardápio, horários e pedidos"),("Escolas e cursos","matrículas e dúvidas frequentes")],
  inclui=[("🤖","Respostas automáticas","Preços, endereço, horários, convênios — o que seus clientes mais perguntam."),("📅","Agendamento","Mostra horários livres e marca direto na sua agenda."),("🔔","Lembretes","Confirmação na véspera e opção de remarcar: menos faltas."),("🙋","Passa para humano","Digitou “atendente” ou o assunto é delicado? Sua equipe assume."),("📈","Relatório","Quantas conversas, agendamentos e confirmações no mês."),("🛠️","Ajustes inclusos","Mudou preço ou horário? Eu atualizo.")],
  demo_titulo="Na prática: uma conversa às 21h", demo_txt=["Exemplo de um cliente marcando horário fora do expediente — sem ninguém da equipe precisar responder.","Na véspera, o próprio assistente confirma a presença."],
  demo_lista=["Cliente atendido na hora, mesmo à noite","Horário vai direto para a agenda","Lembrete automático reduz faltas"],
  demo=DEMO_ATENDENTE,
  passos=[("Diagnóstico grátis","Mapeamos as perguntas e o fluxo de agendamento."),("Montagem","Configuro respostas, agenda e lembretes."),("Teste com você","Você testa e ajustamos o jeito de falar."),("No ar","Acompanho as primeiras semanas e faço ajustes.")],
  nao=["Custos de mensagens da API oficial do WhatsApp, quando houver (informados na proposta)","Atendimento humano (sua equipe continua no controle)"],
  faq=[("Preciso trocar meu número de WhatsApp?","Na maioria dos casos, não. Avaliamos no diagnóstico a melhor forma para o seu número."),("O cliente percebe que é automático?","Sim, e isso é bom: o assistente se apresenta e oferece falar com uma pessoa a qualquer momento."),("Funciona com minha agenda?","Integra com Google Agenda e planilhas. Outros sistemas são avaliados no diagnóstico.")]),
 dict(slug="empresa-protegida", nome="Empresa Protegida", emoji="🔒",
  titulo='Proteja sua empresa<br><span>antes do prejuízo.</span>',
  lead="Um projeto completo de segurança para pequenas empresas: backup que funciona, senhas protegidas, Wi-Fi seguro, equipe treinada contra golpes e o básico da LGPD.",
  preco="R$ 900", unid="", nota="a partir de · projeto com valor fechado",
  destaques=["Diagnóstico de segurança","Backup automático local + nuvem","Cofre de senhas e verificação em 2 etapas","Wi-Fi de visitantes separado","Treinamento contra golpes + LGPD básica"],
  para=[("Quem guarda dados de clientes","clínicas, escritórios, escolas"),("Quem recebe por Pix e boleto","alvo preferido de golpes"),("Quem já levou susto","vírus, WhatsApp clonado, arquivo perdido"),("Quem quer dormir tranquilo","e não depender da sorte")],
  inclui=[("🔍","Diagnóstico de segurança","Levantamento dos riscos reais da sua empresa, em linguagem simples."),("💾","Backup 3-2-1","Cópias automáticas no local e na nuvem, com teste de recuperação."),("🔑","Senhas protegidas","Cofre de senhas e verificação em 2 etapas nas contas importantes."),("📶","Wi-Fi seguro","Rede de visitantes separada da rede do caixa e dos computadores."),("🎓","Treinamento anti-golpe","30 minutos com a equipe: golpe do Pix, falso boleto, WhatsApp clonado."),("📄","LGPD básica","Quem acessa o quê, aviso de privacidade e cuidados com dados de clientes.")],
  demo_titulo="Na prática: o antes e depois", demo_txt=["Exemplo do que muda numa pequena empresa depois do projeto.","Ao final, você recebe um relatório com tudo o que foi feito e um guia simples para a equipe."],
  demo_lista=["Riscos identificados e corrigidos","Equipe sabendo o que fazer","Documentação para mostrar a clientes e parceiros"],
  demo=DEMO_PROTEGIDA,
  passos=[("Diagnóstico grátis","Conversa rápida para entender o tamanho do projeto."),("Levantamento","Visita técnica e lista de riscos priorizada."),("Implantação","Backup, senhas, Wi-Fi e ajustes de segurança."),("Treinamento e entrega","Equipe treinada e relatório final.")],
  nao=["Equipamentos (roteador, HD, nobreak), se necessários","Assinatura do armazenamento em nuvem","Consultoria jurídica de LGPD (faço a parte técnica e organizacional)"],
  faq=[("Depois do projeto, acaba?","O projeto tem início, meio e fim. Para manter tudo em dia, recomendo seguir com o Suporte Essencial."),("Minha empresa é muito pequena para isso?","Pelo contrário: pequenas empresas são as mais atacadas justamente por terem menos proteção."),("Quanto tempo leva?","Depende do tamanho, mas a maioria fica pronta em 1 a 2 semanas.")]),
 dict(slug="cobranca-automatica", nome="Cobrança no Automático", emoji="💰",
  titulo='Receba em dia<br><span>sem constrangimento.</span>',
  lead="Lembretes automáticos de vencimento com Pix pelo WhatsApp e e-mail, aviso de atraso educado e um resumo semanal de quem pagou.",
  preco="R$ 99", unid="/mês", nota="a partir de · mais implantação, informada na proposta",
  destaques=["Lembrete antes do vencimento","Pix copia e cola na mensagem","Aviso de atraso automático e educado","Confirmação de pagamento","Resumo semanal de quem pagou"],
  para=[("Escolas e cursos","mensalidades"),("Academias e estúdios","planos mensais"),("Prestadores de serviço","contratos recorrentes"),("Condomínios e associações","taxas mensais")],
  inclui=[("🔔","Lembrete de vencimento","Mensagem automática alguns dias antes, no WhatsApp e/ou e-mail."),("⚡","Pix na mensagem","Código copia e cola ou link de pagamento: o cliente paga em segundos."),("⏰","Cobrança de atraso","Lembretes educados após o vencimento, sem você precisar falar."),("✅","Baixa automática","Pagamento confirmado? O cliente recebe o agradecimento."),("📊","Resumo semanal","Quem pagou, quem vai vencer e quem está atrasado."),("🛠️","Ajustes inclusos","Mudou valor ou cliente? Eu atualizo.")],
  demo_titulo="Na prática: o lembrete e o resumo", demo_txt=["Exemplo da mensagem que seu cliente recebe — e do resumo que chega para você.","Você para de cobrar um por um e ganha tempo e tranquilidade."],
  demo_lista=["Menos atraso, sem conversa constrangedora","Pagamento por Pix em poucos cliques","Controle claro de quem pagou"],
  demo=DEMO_COBRANCA,
  passos=[("Diagnóstico grátis","Entendo como você cobra hoje."),("Configuração","Lista de clientes, valores, datas e conta de pagamento."),("Teste","Você aprova o texto das mensagens."),("No automático","Cobranças rodando e resumo toda semana.")],
  nao=["Taxas da plataforma de pagamento (ex.: Mercado Pago, Asaas), quando houver","Negociação de dívidas"],
  faq=[("Preciso de CNPJ para receber por Pix?","Depende da plataforma de pagamento escolhida. Avaliamos juntos a melhor opção no diagnóstico."),("O cliente pode achar chato?","As mensagens são curtas, educadas e com o seu tom. Você aprova o texto antes."),("Funciona com boleto?","Sim, é possível usar boleto além do Pix, conforme a plataforma.")]),
 dict(slug="presenca-digital", nome="Presença Digital", emoji="🌐",
  titulo='Seja encontrado<br><span>por quem procura você.</span>',
  lead="Site profissional, perfil da empresa no Google Maps e e-mail com o seu domínio — para o cliente achar, confiar e chamar no WhatsApp.",
  preco="R$ 790", unid="", nota="a partir de · projeto + hospedagem a partir de R$ 49/mês",
  destaques=["Site profissional de uma página","Botão de WhatsApp em destaque","Perfil da Empresa no Google (Maps)","E-mail @suaempresa.com.br","Funciona perfeito no celular"],
  para=[("Negócios novos","que precisam aparecer"),("Quem só tem Instagram","e quer ser achado no Google"),("Profissionais liberais","médicos, advogados, contadores"),("Comércio local","que quer clientes do bairro")],
  inclui=[("🖥️","Site profissional","Uma página rápida e bonita com serviços, fotos, mapa e contato."),("💬","Botão de WhatsApp","O visitante chama você com um toque."),("📍","Google Maps","Perfil da empresa configurado: horários, fotos, rotas e avaliações."),("✉️","E-mail profissional","contato@suaempresa.com.br no Gmail ou no celular."),("🔒","Domínio e cadeado","Endereço próprio com https (site seguro)."),("🔎","Pronto para o Google","Configurado para aparecer nas buscas da sua cidade.")],
  demo_titulo="Na prática: como seu cliente vai te achar", demo_txt=["Exemplo de um negócio local com site, Google Maps e e-mail profissional.","Quem pesquisa no Google já vê horário, rota, avaliações e o botão do WhatsApp."],
  demo_lista=["Mais confiança para quem não te conhece","Clientes do bairro te encontram no mapa","Tudo levando para o seu WhatsApp"],
  demo=DEMO_PRESENCA,
  passos=[("Diagnóstico grátis","Entendo seu negócio e seu público."),("Conteúdo","Você manda fotos e informações; eu ajudo com os textos."),("Criação","Site, Google e e-mail configurados."),("No ar","Revisamos juntos e publico.")],
  nao=["Registro do domínio (cerca de R$ 40/ano no registro.br)","Fotos profissionais (posso indicar fotógrafos)","Loja virtual completa (avaliada à parte)"],
  faq=[("Quanto tempo leva?","Com as informações em mãos, o site fica pronto em cerca de 7 dias."),("Posso mudar o site depois?","Sim. Pequenos ajustes estão inclusos na hospedagem mensal."),("O domínio fica no meu nome?","Sim, sempre no seu nome. O site é seu.")]),
]

# ---------------------------------------------------------------- página
def page(p):
    e = html.escape
    url = f"{URL}/planos/{p['slug']}/"
    msg = f"Olá! Vi o plano {p['nome']} no site e quero o diagnóstico gratuito."
    ld = {"@context":"https://schema.org","@type":"Service","name":p["nome"],"serviceType":p["nome"],
          "description":p["lead"],"url":url,"areaServed":["Aracaju","Brasil"],
          "provider":{"@type":"ProfessionalService","name":"Cajubyte — TI & Automação","url":URL+"/","telephone":"+55-79-99999-9999"},
          "offers":{"@type":"Offer","priceCurrency":"BRL","price":p["preco"].replace("R$ ","").replace(".",""),"description":f"a partir de {p['preco']}{p['unid']}"}}
    crumbs = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Início","item":URL+"/"},
        {"@type":"ListItem","position":2,"name":"Serviços","item":URL+"/#servicos"},
        {"@type":"ListItem","position":3,"name":p["nome"],"item":url}]}
    destaques = "".join(f"<li>{d}</li>" for d in p["destaques"])
    para = "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a,b in p["para"])
    inclui = "".join(f'<div class="feat"><div class="i" aria-hidden="true">{i}</div><h3>{t}</h3><p>{d}</p></div>' for i,t,d in p["inclui"])
    passos = "".join(f'<div class="step"><b>{a}</b>{b}</div>' for a,b in p["passos"])
    sim = "".join(f"<li>{t}</li>" for _,t,_ in p["inclui"])
    nao = "".join(f"<li>{t}</li>" for t in p["nao"])
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in p["faq"])
    dtxt = "".join(f"<p>{t}</p>" for t in p["demo_txt"]) + "<ul>" + "".join(f"<li>{t}</li>" for t in p["demo_lista"]) + "</ul>"
    outros = "".join(f'<a href="/planos/{o["slug"]}/"><b>{o["emoji"]} {o["nome"]}</b><span>a partir de {o["preco"]}{o["unid"]}</span></a>' for o in PLANOS if o is not p)
    titulo_txt = html.unescape(p["titulo"].replace("<br>"," ").replace("<span>","").replace("</span>",""))
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(p["nome"])} — Cajubyte | TI &amp; Automação em Aracaju</title>
<meta name="description" content="{e(p["lead"])}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#12263F">
<meta property="og:type" content="website"><meta property="og:locale" content="pt_BR"><meta property="og:site_name" content="Cajubyte">
<meta property="og:title" content="{e(p["nome"])} — Cajubyte"><meta property="og:description" content="{e(titulo_txt)} {e(p["lead"])}">
<meta property="og:image" content="{URL}/og.png"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/planos/planos.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>
</head><body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<div class="top"><div class="wrap"><nav aria-label="Principal">
<a class="logo" href="/" aria-label="Cajubyte — início"><img src="/logo.svg" alt="Cajubyte TI &amp; Automação" width="160" height="52"></a>
<ul><li><a href="/#servicos">Serviços</a></li><li><a href="/#como">Como funciona</a></li><li><a href="/#sobre">Sobre</a></li><li><a href="/dicas/">Dicas</a></li><li><a href="/#duvidas">Dúvidas</a></li></ul>
<a class="btn" href="{wa(msg)}">Fale comigo</a></nav></div></div>

<header class="hero"><div class="wrap">
<div class="crumb"><a href="/">Início</a> › <a href="/#servicos">Serviços</a> › {e(p["nome"])}</div>
<div class="hero-grid"><div>
<div class="kicker"><span aria-hidden="true">{p["emoji"]}</span> {e(p["nome"])}</div>
<h1>{p["titulo"]}</h1>
<p class="lead">{e(p["lead"])}</p>
<div class="actions"><a class="btn" href="{wa(msg)}">Quero meu diagnóstico gratuito</a><a class="btn ghost" href="#exemplo">Ver exemplo</a></div>
</div>
<aside class="pricebox" aria-label="Preço">
<div class="lbl">Investimento</div>
<div class="val">{p["preco"]}<small>{e(p["unid"])}</small></div>
<div class="note">{e(p["nota"])}</div>
<ul>{destaques}</ul>
<a class="btn" href="{wa(msg)}">Falar no WhatsApp</a>
</aside></div></div></header>

<main id="conteudo">
<section class="dark"><div class="wrap"><h2>Para quem é</h2><p class="sub">Feito para pequenas empresas que querem resolver, não virar especialistas em tecnologia.</p><div class="who">{para}</div></div></section>

<section><div class="wrap"><h2>O que está incluso</h2><p class="sub">Tudo o que você precisa, explicado sem “tecniquês”.</p><div class="grid">{inclui}</div></div></section>

<section class="alt" id="exemplo"><div class="wrap demo">
<div class="txt"><span class="badge">Exemplo</span><h2>{p["demo_titulo"]}</h2>{dtxt}</div>
<div class="vis">{p["demo"]}<p class="ex">Exemplo ilustrativo, com dados fictícios.</p></div>
</div></section>

<section><div class="wrap"><h2>Como funciona</h2><p class="sub">Do primeiro contato ao funcionamento, com preço fechado antes de começar.</p><div class="steps">{passos}</div></div></section>

<section class="alt"><div class="wrap"><h2>Transparência</h2><p class="sub">O que está no plano e o que é combinado à parte.</p>
<div class="inc"><div class="y" style="background:#fff"><h3>✅ Incluso</h3><ul>{sim}</ul></div><div class="n" style="background:#fff"><h3>➕ À parte, se precisar</h3><ul>{nao}</ul></div></div></div></section>

<section><div class="wrap"><h2>Dúvidas frequentes</h2><p class="sub">Outra pergunta? Chama no WhatsApp.</p>{faq}</div></section>

<section class="cta"><div class="wrap"><h2>Vamos ver se este plano é para você?</h2>
<p>Diagnóstico gratuito de 30 minutos, sem compromisso. Presencial em Aracaju, remoto para qualquer lugar.</p>
<a class="btn" href="{wa(msg)}">Quero meu diagnóstico gratuito</a>
<div class="contacts"><a href="tel:+5579999999999">📞 (79) 99999-9999</a><a href="mailto:contato@cajubyte.com.br">✉️ contato@cajubyte.com.br</a><a href="https://www.instagram.com//" rel="noopener" target="_blank">📷 @seu.instagram</a></div>
</div></section>

<section><div class="wrap"><h2>Conheça os outros planos</h2><p class="sub">Dá para combinar planos e montar o pacote ideal.</p><div class="others">{outros}</div></div></section>
</main>

<footer><div class="wrap">© 2026 Cajubyte — TI &amp; Automação · Aracaju/SE · <a href="/">cajubyte.com.br</a> · <a href="https://www.instagram.com//" rel="noopener" target="_blank">@seu.instagram</a> · <a href="mailto:contato@cajubyte.com.br">contato@cajubyte.com.br</a></div></footer>
<a class="wa" href="{wa(msg)}" aria-label="Conversar no WhatsApp">{WA_SVG}<span>WhatsApp</span></a>
</body></html>
'''

def main():
    for p in PLANOS:
        d = os.path.join(SITE, "planos", p["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w").write(page(p))
        print("ok", p["slug"])
    # sitemap
    urls = [URL + "/"] + [f"{URL}/planos/{p['slug']}/" for p in PLANOS]
    try:
        from gerar_dicas import ARTIGOS
        urls += [URL + "/dicas/"] + [f"{URL}/dicas/{a['slug']}/" for a in ARTIGOS]
    except ImportError:
        pass
    import datetime; HOJE = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc><lastmod>{HOJE}</lastmod></url>" for u in urls) + "</urlset>\n"
    open(os.path.join(SITE, "sitemap.xml"), "w").write(sm)
    print("ok sitemap")

if __name__ == "__main__":
    main()
