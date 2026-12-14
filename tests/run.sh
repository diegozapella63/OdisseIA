#!/usr/bin/env bash
# Todos os testes (servidor e tela; a tela precisa do playwright): tests/run.sh
# Com a cobertura de linhas do servidor (odisseia/app/*.py, só biblioteca padrão): tests/run.sh --cobertura
# Os visuais de ponta a ponta: tests/e2e/run.sh
set -u
cd "$(dirname "$0")/.."
# o que os testes criam na pasta temporária (as pastas do tempfile, os perfis do Chromium, o que os processos filhos criam)
# fica numa pasta desta rodada, que sai no fim, também com falha ou Ctrl+C; o tests/apoio.py ainda apaga a dele (RAIZ_TEMP)
RODADA="$(mktemp -d)"
trap 'rm -rf "$RODADA"' EXIT
trap 'exit 130' INT TERM
command -v cygpath > /dev/null && RODADA="$(cygpath -m "$RODADA")"  # no Git Bash do Windows, o caminho do Windows
export TMPDIR="$RODADA" TEMP="$RODADA" TMP="$RODADA"
if [ "${1:-}" = "--cobertura" ]; then python3 tools/cobertura.py --linhas; exit $?; fi
python3 -m unittest discover -s tests -t .
