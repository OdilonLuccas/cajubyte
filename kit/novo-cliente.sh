#!/bin/bash
# Cria a pasta de um cliente novo com tudo o que precisa.
# Uso:  ./novo-cliente.sh "Nome da Empresa"
set -e
cd "$(dirname "$0")"
[ -z "$1" ] && { echo 'Uso: ./novo-cliente.sh "Nome da Empresa"'; exit 1; }
SLUG=$(echo "$1" | iconv -f utf8 -t ascii//TRANSLIT | tr 'A-Z' 'a-z' | tr -cs 'a-z0-9' '-' | sed 's/^-//;s/-$//')
D="clientes/$SLUG"
[ -e "$D" ] && { echo "Já existe: $D"; exit 1; }
cp -r clientes/_MODELO "$D"
sed -i "s/NOME DA EMPRESA/$1/" "$D/ficha.md"
echo "Quais planos ele contratou? (números separados por espaço)"
ls planos | sed 's/\.md$//'
read -r ESCOLHA
mkdir -p "$D/fluxos"
for n in $ESCOLHA; do
  P=$(ls planos | grep "^0$n" | head -1); [ -z "$P" ] && continue
  cp "planos/$P" "$D/"
  case $n in
    1) cp n8n-fluxos/chamados-suporte.json "$D/fluxos/"; cp modelos/chamados-modelo.csv "$D/";;
    2) cp n8n-fluxos/monitoramento-plantao.json "$D/fluxos/";;
    3) cp n8n-fluxos/atendente-whatsapp.json n8n-fluxos/lembrete-agenda.json "$D/fluxos/"; cp modelos/agenda-modelo.csv "$D/";;
    5) cp n8n-fluxos/cobranca-automatica.json "$D/fluxos/"; cp modelos/cobrancas-modelo.csv "$D/";;
  esac
done
# troca o nome dos fluxos de "(MODELO)" para o nome do cliente
# e tira o "id" para a cópia do cliente não substituir o modelo ao importar
for f in "$D"/fluxos/*.json; do
  [ -e "$f" ] || continue
  sed -i "s/(MODELO)/– $1/" "$f"
  python3 -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d.pop("id",None); json.dump(d,open(p,"w"),ensure_ascii=False,indent=2)' "$f"
done
echo "Pronto: $D"; ls "$D"
