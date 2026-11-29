#!/usr/bin/env bash
# Проверка обоих сервисов curl-ом. Сервисы должны быть запущены: ToDo на :8000, ShortURL на :8001.
# ./smoke_test.sh          — создать данные и проверить
# ./smoke_test.sh check    — только проверить, что данные на месте (после перезапуска контейнеров)
set -euo pipefail
T=http://localhost:8000 S=http://localhost:8001

if [ "${1:-}" != check ]; then
  echo "== ToDo: POST /items";  curl -sf -X POST $T/items -H 'Content-Type: application/json' -d '{"title":"Сдать итоговую","description":"РИС"}'; echo
  echo "== ToDo: PUT /items/1"; curl -sf -X PUT $T/items/1 -H 'Content-Type: application/json' -d '{"title":"Сдать итоговую","description":"РИС","completed":true}'; echo
  echo "== ShortURL: POST /shorten"
  SID=$(curl -sf -X POST $S/shorten -H 'Content-Type: application/json' -d '{"url":"https://github.com/fastapi/fastapi"}' | tee /dev/stderr | python3 -c 'import json,sys;print(json.load(sys.stdin)["short_id"])'); echo
  echo "$SID" > .last_short_id
fi
SID=$(cat .last_short_id)

echo "== ToDo: GET /items"; curl -sf $T/items; echo
echo "== ShortURL: GET /$SID (редирект)"; curl -s -o /dev/null -w '%{http_code} -> %{redirect_url}\n' $S/$SID
echo "== ShortURL: GET /stats/$SID"; curl -sf $S/stats/$SID; echo
echo "== 404 на несуществующее"; curl -s -o /dev/null -w 'todo %{http_code}\n' $T/items/999999; curl -s -o /dev/null -w 'short %{http_code}\n' $S/stats/nope
