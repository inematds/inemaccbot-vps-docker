#!/bin/bash
# Fila de passo pesado da VPS, um por vez. Atende as duas formas que os motores usam:
#   <nome> -- comando...   (GPU_FILA, R7X_GPU_FILA)     <classe> <nome> -- comando...   (VAGA_CMD)
while [ $# -gt 0 ] && [ "$1" != -- ]; do shift; done
[ "${1:-}" = -- ] && shift
[ $# -gt 0 ] || { echo "uso: inema-vaga <nome> -- comando..." >&2; exit 2; }
[ -n "${INEMA_VAGA_DONO:-}" ] && exec "$@"          # já está dentro da vaga
export INEMA_VAGA_DONO=$$
mkdir -p "$HOME/.local/state/inema-motores/travas"
exec 8>"$HOME/.local/state/inema-motores/travas/vaga.lock"
flock -w $(( ${FILA_ESPERA_MIN:-${GPU_ESPERA_MIN:-120}} * 60 )) 8 || { echo "inema-vaga: máquina ocupada" >&2; exit 75; }
"$@" 8>&-                                           # filho solto não herda a trava
