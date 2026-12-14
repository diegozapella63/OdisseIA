#!/usr/bin/env bash
# Os visuais do OdisseIA (0.59.0): cada script abre a tela num Chromium (Playwright) com o servidor de verdade numa porta
# livre e o TMDB e o IGDB de mentira (tests/apoio.py), clica, confere ("ok ..." ou "FALHOU ...") e grava capturas.
#
#   tests/e2e/run.sh               todos (os tests/e2e/*_e2e.py)
#   tests/e2e/run.sh central_e2e   só esse
#
# Precisa de python3 e playwright (pip install playwright; playwright install chromium).
# Capturas em $E2E_TMP/shots, saídas em $E2E_TMP/logs. Sem o E2E_TMP, a pasta é nova (mktemp) e sai no fim quando tudo
# passa; com alguma falha, fica (o caminho aparece no fim). O que cada script cria na pasta temporária (o perfil do
# Chromium, as pastas do tempfile) fica em $E2E_TMP/tmp/<script> e sai quando ele termina.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
criada=0
if [ -z "${E2E_TMP:-}" ]; then E2E_TMP="$(mktemp -d)"; criada=1; fi
command -v cygpath > /dev/null && E2E_TMP="$(cygpath -m "$E2E_TMP")"  # no Git Bash do Windows, o caminho do Windows
export E2E_TMP TZ="${TZ:-America/Sao_Paulo}" PYTHONIOENCODING=utf-8 PYTHONUTF8=1
mkdir -p "$E2E_TMP/shots" "$E2E_TMP/logs"
PY="${PYTHON:-python3}"
if [ $# -gt 0 ]; then names=("$@"); else names=($(cd "$HERE" && ls *_e2e.py | sed 's/\.py$//' | sort)); fi
pass=0; fail=0; bad=()
for t in "${names[@]}"; do
  f="$HERE/$t.py" log="$E2E_TMP/logs/$t.txt" tmp="$E2E_TMP/tmp/$t"
  [ -f "$f" ] || { echo "?? $t (não existe)"; bad+=("$t"); fail=$((fail+1)); continue; }
  mkdir -p "$tmp"
  (cd "$ROOT" && TMPDIR="$tmp" TEMP="$tmp" TMP="$tmp" timeout 600 "$PY" -u "$f") > "$log" 2>&1
  code=$?
  rm -rf "$tmp"
  if [ $code -ne 0 ] || grep -q "^FALHOU\|Traceback" "$log"; then
    echo "XX $t"; grep -h "^FALHOU\|Error" "$log" | head -5 | sed 's/^/     /'
    bad+=("$t"); fail=$((fail+1))
  else
    echo "ok $t ($(grep -c '^ok ' "$log") verificações)"; pass=$((pass+1))
  fi
done
rmdir "$E2E_TMP/tmp" 2> /dev/null
echo
if [ $fail -eq 0 ]; then
  echo "$pass ok, $fail com falha"
  [ $criada = 1 ] && rm -rf "$E2E_TMP"
  exit 0
fi
echo "$pass ok, $fail com falha · capturas e saídas em $E2E_TMP"
echo "Falharam: ${bad[*]}"
exit 1
