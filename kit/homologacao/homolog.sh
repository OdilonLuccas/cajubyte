#!/bin/bash
# HOMOLOGAÇÃO da Cajubyte — testar mudanças sem risco antes de levar para os clientes.
#
#   ./homolog.sh subir      liga tudo (na 1ª vez cria senhas, prepara o GLPI e importa os robôs)
#   ./homolog.sh importar   coloca a versão ATUAL dos robôs do kit na homologação (depois de mudar algo)
#   ./homolog.sh testar     roda a bateria de testes automáticos (✅/❌)
#   ./homolog.sh abrir      abre as telas (WhatsApp de mentira, n8n, GLPI, painéis)
#   ./homolog.sh status     mostra o que está ligado
#   ./homolog.sh parar      desliga (guarda os dados)
#   ./homolog.sh zerar      APAGA tudo da homologação e começa do zero
#
# Endereços (só neste PC): n8n http://127.0.0.1:5690 · WhatsApp de mentira http://127.0.0.1:3010 · GLPI http://127.0.0.1:8091 · e-mails http://127.0.0.1:8025
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; KIT="$(dirname "$AQUI")"
ENV="${HOMOLOG_ENV:-$HOME/.local/share/cajubyte-segredos/homolog.env}"
DC=(docker compose -f "$AQUI/compose.yaml" --env-file "$ENV")
N8N=cajubyte-homolog-n8n-1; GLPI=cajubyte-homolog-glpi-1
ok(){ echo -e "\e[32m✔\e[0m $*"; }; info(){ echo -e "\e[36m•\e[0m $*"; }; erro(){ echo -e "\e[31m✘ $*\e[0m"; exit 1; }
novo(){ openssl rand -hex 16; }
le(){ grep -E "^$1=" "$ENV" | tail -1 | cut -d= -f2-; }
grava(){ grep -vE "^$1=" "$ENV" > "$ENV.tmp" || true; echo "$1=$2" >> "$ENV.tmp"; mv "$ENV.tmp" "$ENV"; chmod 600 "$ENV"; }

cria_env(){
  [ -f "$ENV" ] && return; umask 077; mkdir -p "$(dirname "$ENV")"
  local v; v=$(docker exec n8n-local-n8n-1 n8n --version 2>/dev/null || echo latest)
  cat > "$ENV" <<EOF
# Senhas da HOMOLOGAÇÃO (só teste; nada aqui vale para clientes)
N8N_VERSAO=$v
GLPI_VERSAO=latest
N8N_ENCRYPTION_KEY=$(novo)$(novo)
GLPI_DB_PASSWORD=$(novo)
SEGREDO_WEBHOOK=$(novo)
SITUACAO_SEGREDO=$(novo)
GLPI_WEBHOOK_SEGREDO=$(novo)
FILA_CHAVE_A=$(novo)
FILA_CHAVE_B=$(novo)
PCS_ADMIN=$(novo)
PCS_CHAVE_A=$(novo)
PCS_CHAVE_B=$(novo)
GLPI_ODILON_SENHA=$(novo)
EOF
  ok "senhas da homologação criadas em $ENV"
}

espera(){  # espera um endereço responder
  for _ in $(seq 1 100); do curl -s -o /dev/null -m 5 "$1" && return 0; sleep 3; done; erro "não respondeu: $1"
}

prepara_glpi(){
  [ "$(le GLPI_PRONTO)" = 1 ] && return
  info "preparando o GLPI da homologação (1ª vez, ~2 min)…"
  espera http://127.0.0.1:8091/
  for _ in $(seq 1 60); do docker exec "$GLPI" php bin/console db:check >/dev/null 2>&1 && break; sleep 5; done
  local sql=("${DC[@]}" exec -T -e MYSQL_PWD="$(le GLPI_DB_PASSWORD)" glpi-db mariadb -uglpi glpi -N -e)
  docker exec "$GLPI" php bin/console user:create odilon -p "$(le GLPI_ODILON_SENHA)" >/dev/null 2>&1 || true
  docker exec "$GLPI" php bin/console user:grant odilon -p 4 -e 0 -r >/dev/null 2>&1 || true
  docker exec "$GLPI" php bin/console user:create n8n-robo -p "$(novo)" >/dev/null 2>&1 || true
  docker exec "$GLPI" php bin/console user:grant n8n-robo -p 4 -e 0 -r >/dev/null 2>&1 || true
  # odilon e robô entram direto como Super-Admin (sem o perfil simples "Self-Service")
  "${sql[@]}" "UPDATE glpi_users SET profiles_id=4 WHERE name IN ('odilon','n8n-robo');
    DELETE pu FROM glpi_profiles_users pu JOIN glpi_users u ON u.id=pu.users_id WHERE u.name IN ('odilon','n8n-robo') AND pu.profiles_id<>4;
    UPDATE glpi_users SET is_active=0 WHERE name IN ('glpi','tech','normal','post-only');
    UPDATE glpi_configs SET value='1' WHERE name IN ('enable_api','enable_api_login_external_token');
    UPDATE glpi_configs SET value='0' WHERE name='enable_api_login_credentials';"
  # chaves da API (o GLPI guarda criptografado com a chave dele)
  local app usr enc_app enc_usr
  app=$(openssl rand -hex 20); usr=$(openssl rand -hex 20)
  docker exec -u www-data "$GLPI" sh -c 'printf "%s\n" "<?php" "require \"/var/www/glpi/vendor/autoload.php\";" "if(!defined(\"GLPI_CONFIG_DIR\")) define(\"GLPI_CONFIG_DIR\",\"/var/glpi/config\");" "echo (new GLPIKey())->encrypt(trim(fgets(STDIN)));" > /tmp/enc.php'
  enc_app=$(echo "$app" | docker exec -i -u www-data "$GLPI" php /tmp/enc.php); enc_usr=$(echo "$usr" | docker exec -i -u www-data "$GLPI" php /tmp/enc.php)
  docker exec -u root "$GLPI" rm -f /tmp/enc.php
  [ ${#enc_app} -gt 40 ] || erro "não consegui criptografar a chave do GLPI: $enc_app"
  "${sql[@]}" "DELETE FROM glpi_apiclients WHERE name='n8n homologação';
    INSERT INTO glpi_apiclients (entities_id,is_recursive,name,is_active,ipv4_range_start,ipv4_range_end,dolog_method,app_token,app_token_date,date_mod,date_creation)
      VALUES (0,1,'n8n homologação',1,2886729728,2887778303,0,'$enc_app',NOW(),NOW(),NOW());
    UPDATE glpi_users SET api_token='$enc_usr', api_token_date=NOW() WHERE name='n8n-robo';"
  grava GLPI_APP_TOKEN "$app"; grava GLPI_USER_TOKEN "$usr"
  local tmp; tmp=$(mktemp); chmod 600 "$tmp"
  printf 'GLPI_APP_TOKEN=%s\nGLPI_USER_TOKEN=%s\nGLPI_WEBHOOK_SEGREDO=%s\n' "$app" "$usr" "$(le GLPI_WEBHOOK_SEGREDO)" > "$tmp"
  local saida; saida=$(GLPI_URL_EXTERNA=http://127.0.0.1:8091/apirest.php python3 -I "$KIT/servidor/glpi/configurar_glpi.py" "$tmp" 2>&1) || true; rm -f "$tmp"
  echo "$saida" | grep -q "^Pronto" || { echo "$saida" | tail -5; erro "o configurar_glpi.py não terminou"; }
  grava GLPI_PRONTO 1; ok "GLPI da homologação pronto (usuário odilon; senha em $ENV)"
}

importar(){
  info "gerando os robôs a partir do kit…"
  local tmp; tmp=$(mktemp -d); chmod 700 "$tmp"
  python3 -I "$KIT/n8n-fluxos/_gerar_fluxos.py" "$tmp" >/dev/null
  python3 -I "$KIT/n8n-fluxos/_gerar_novos.py" "$tmp" >/dev/null
  python3 -I "$AQUI/preparar_robos.py" "$tmp" "$ENV"
  docker cp "$tmp/." "$N8N:/tmp/homolog/" >/dev/null; rm -rf "$tmp"
  docker exec "$N8N" sh -c 'cd /tmp/homolog && n8n import:credentials --input=credenciais.json >/dev/null 2>&1; for f in robo-*.json; do n8n import:workflow --input=$f >/dev/null 2>&1 || echo "falhou: $f"; done
    for id in $(cat publicar.txt); do n8n publish:workflow --id=$id >/dev/null 2>&1; done; rm -rf /tmp/homolog'
  docker restart "$N8N" >/dev/null; espera http://127.0.0.1:5690/healthz; sleep 6
  # cria as tabelas do monitoramento (o fluxo de preparo da homologação tem um endereço só para isso)
  curl -s -o /dev/null -X POST http://127.0.0.1:5690/webhook/homolog-preparar-tabelas || true
  ok "robôs importados e ligados na homologação"
}

case "${1:-ajuda}" in
  subir)
    cria_env; "${DC[@]}" up -d --quiet-pull 2>&1 | grep -vE "^\s*$" | tail -3 || true
    # a pasta de temas montada dentro de /var/glpi/files faz o Docker criar "files" como root: devolve para o GLPI
    sleep 3; docker exec -u root "$GLPI" chown www-data:www-data /var/glpi/files 2>/dev/null || true
    espera http://127.0.0.1:5690/healthz; prepara_glpi
    [ "$(le ROBOS_PRONTOS)" = 1 ] || { importar; grava ROBOS_PRONTOS 1; }
    ok "homologação no ar:  ./homolog.sh abrir   |   ./homolog.sh testar" ;;
  importar) importar ;;
  testar)   python3 -I "$AQUI/testes.py" "$ENV" "${@:2}" ;;
  abrir)
    xdg-open http://127.0.0.1:3010 >/dev/null 2>&1 &
    xdg-open "http://127.0.0.1:5690/webhook/cajubyte-pcs-painel?chave=$(le PCS_ADMIN)" >/dev/null 2>&1 &
    xdg-open "http://127.0.0.1:5690/webhook/fila-atendimento?chave=$(le FILA_CHAVE_A)" >/dev/null 2>&1 &
    xdg-open http://127.0.0.1:8091 >/dev/null 2>&1 &
    ok "abri: WhatsApp de mentira, painel dos PCs, painel da fila e GLPI (n8n: http://127.0.0.1:5690)" ;;
  status)   "${DC[@]}" ps --format '{{.Service}}\t{{.Status}}' ;;
  parar)    "${DC[@]}" stop >/dev/null; ok "homologação desligada (dados guardados)" ;;
  zerar)
    read -r -p "Apagar TODOS os dados da homologação? (digite SIM) " r; [ "$r" = SIM ] || exit 0
    "${DC[@]}" down -v >/dev/null 2>&1 || true; rm -f "$ENV"; ok "homologação apagada. Rode ./homolog.sh subir" ;;
  *) sed -n 2,12p "$0" | sed 's/^# \{0,1\}//' ;;
esac
