#!/usr/bin/env bash
# Há vídeo, rotina ou envio em andamento nesta caixa? Rode antes de recriar ou reiniciar o container.
# Sai 0 (livre ou parada), 75 (ocupada, com a lista do que está rodando) ou 1 (não deu para conferir).
set -euo pipefail
cd "$(dirname "$0")"
no_ar="$(docker compose ps --status running -q motores)" || { echo 'ERRO: não consegui consultar o Docker; não dá para saber se a caixa está livre.' >&2; exit 1; }
[[ -n "$no_ar" ]] || { echo 'caixa parada: nada em andamento'; exit 0; }
saida="$(docker compose exec -T motores bash -s <<'DENTRO'
bot="$(pgrep -fx 'node dist/index.js' | head -1 || true)"
# o entrypoint vira o bot (exec), então os serviços fixos da caixa também são filhos dele: não contam como trabalho
fixos='^[0-9]+ ((Xvfb|supercronic)( |$)|python3 -m http\.server |([^ ]*python3 )?[^ ]*inema-whisper-groq |python3 hub\.py|python3 dashboard/server\.py )'
[ -z "$bot" ] || pgrep -P "$bot" -a | grep -vE "$fixos" | sed 's/^[0-9]* /bot: /' | cut -c1-120
cron="$(pgrep -x supercronic | head -1 || true)"
[ -z "$cron" ] || pgrep -P "$cron" -a | sed 's/^[0-9]* /rotina: /' | cut -c1-120
# trabalho solto do bot (o systemd-run da caixa destaca o processo)
ps -eo comm= | grep -xE 'ffmpeg|codex|claude-real' | sort | uniq -c | sed 's/^ */processo: /' || true
x3="$HOME/projetos/yt-pub-x3/data/x3.db"
if [ -s "$x3" ]; then
  n="$(sqlite3 -readonly "$x3" "SELECT count(*) FROM entregas WHERE status='enviando'" 2>/dev/null || echo '?')"
  case "$n" in 0) ;; '?') echo 'fila do YouTube: não consegui ler; confira no painel' ;; *) echo "fila do YouTube: $n envio(s) em curso" ;; esac
fi
DENTRO
)"
[[ -n "$saida" ]] || { echo 'livre'; exit 0; }
printf 'Há trabalho em andamento; recriar a caixa agora perde o vídeo:\n%s\n' "$saida" >&2
exit 75
