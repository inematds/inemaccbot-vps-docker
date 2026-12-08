#!/bin/bash
# sincronizar.sh — leva da spark para uma VPS (padrão: a do vps.local) o código dos repos que o inema-motores usa
# e este pacote Docker. Só código: sem mídia, sem estado, sem node_modules (o
# container compila para x86), sem o .env/banco do bot e sem .git/config (a VPS
# tem remotos/chaves próprios — ver wifi/VPS6-MIGRACAO.md).
#
# Uso:  ./sincronizar.sh            (mostra o que mudaria: --dry-run)
#       ./sincronizar.sh --aplicar  (copia de verdade)
set -euo pipefail
# Destino e chave ficam FORA do git (o repo é público): vps.local, com
#   VPS=root@<ip-da-vps>
#   CHAVE=$HOME/.ssh/<chave-que-entra-na-vps>
# (os valores da VPS6 estão em ~/projetos/wifi/VPS.md).
# Outra VPS: VPS_LOCAL=<arquivo> ./sincronizar.sh (ex.: VPS_LOCAL=vps7.local). Padrão: vps.local.
LOCAL="${VPS_LOCAL:-$(dirname "$0")/vps.local}"
[ -f "$LOCAL" ] && . "$LOCAL"
VPS="${VPS:?defina VPS=root@<ip> em vps.local}"
CHAVE="${CHAVE:?defina CHAVE=<arquivo da chave ssh> em vps.local}"
# Na VPS: VPS_HOME (home do dono dos repos) e VPS_USUARIO também podem vir do vps.local.
VPS_HOME="${VPS_HOME:-/home/inema}"
VPS_USUARIO="${VPS_USUARIO:-inema}"
DEST="$VPS_HOME/projetos"
SRC="$HOME/projetos"
SSH="ssh -i $CHAVE -o ConnectTimeout=15"

SECO="--dry-run"; [ "${1:-}" = "--aplicar" ] && SECO=""

REPOS=(inemaccbot inemaccbot-vps-docker promoavatar explicavideos refazvideo rtex r7ex radar-viral eventosextremospub
       finviral saudeviral advviral futviral contaviral inema-design yt-pubx yt-pub-x3)

COMUM=(--exclude=node_modules/ --exclude=.git/config --exclude=__pycache__/ --exclude='*.pyc'
       --exclude=edicoes/ --exclude=output/ --exclude=longrun/ --exclude='*.log'
       --exclude='*.bak*' --exclude='*.lock' --exclude=.env
       --exclude='/vps.local' --exclude='/*.local' --max-size=40M)

# Gera os catálogos apenas ao aplicar. O ensaio do rsync continua só leitura.
if [ -z "$SECO" ]; then
  python3 "$(dirname "$0")/catalogos-vps.py" "${REPOS[@]}"
fi

for r in "${REPOS[@]}"; do
  extra=()
  case "$r" in
    inemaccbot) extra=(--exclude=/state/ --exclude=/.env --exclude='/.env.*' --exclude='/inemaccbot.db*'
                       --exclude=/dist/ --exclude=/backups/) ;;
    # O .env do pacote tem os segredos da caixa da VPS: nunca sai daqui.
    inemaccbot-vps-docker) extra=(--exclude=/.env) ;;
    explicavideos) extra=(--exclude=/videos/ --exclude=/textos/) ;;
    rtex|r7ex) extra=(--exclude=/producao/saida/ --exclude=/producao/estado.json --exclude=/fila/fila.json) ;;
    # x3 da VPS = só o código (Nei, 04/12/2026). Fila, banco, canais e logins são da spark: copiar
    # faria dois hubs publicarem nos mesmos canais. A VPS nasce sem canal e em simulação.
    yt-pub-x3) extra=(--exclude=/data/ --exclude=/entrada/ --include=/canais/_exemplo.yaml
                      --exclude='/canais/*' --exclude=/.env --exclude=/handoffs/ --exclude='*.jsonl') ;;
  esac
  echo "== $r"
  rsync -az $SECO --info=stats0,name0 -e "$SSH" "${COMUM[@]}" "${extra[@]}" "$SRC/$r/" "$VPS:$DEST/$r/"
done

# Do wifi só os scripts (inema-traduz, fila-vaga, avisos) — o resto já está lá desde 04/11.
echo "== wifi/scripts"
rsync -az $SECO -e "$SSH" "${COMUM[@]}" "$SRC/wifi/scripts/" "$VPS:$DEST/wifi/scripts/"
# Trilhas e efeitos do som viral (explicavideos/engine/v2/som_viral.py lê ~/projetos/biblioteca-sons;
# sem ela cai na reserva cardshorts/musicas/tensa.mp3). Só arquivos: o inemavox (dlp) que gerou não vai.
echo "== biblioteca-sons"
rsync -az $SECO -e "$SSH" "${COMUM[@]}" "$SRC/biblioteca-sons/" "$VPS:$DEST/biblioteca-sons/"
# modelos.env: os níveis INEMA_CODEX_* que o ia_motor resolve (a cópia da VPS era de 04/11).
echo "== modelos.env"
rsync -az $SECO -e "$SSH" "$HOME/.config/inema/modelos.env" "$VPS:$VPS_HOME/.config/inema/modelos.env"

if [ -z "$SECO" ]; then
  # Alvos do bind-mount do inemavox (baixar-vps.py/transcrever-vps.py): sem o arquivo, o Docker cria como root.
  $SSH "$VPS" "mkdir -p $DEST/inemavox && touch $DEST/inemavox/baixar_v1.py $DEST/inemavox/transcrever_v1.py"
  $SSH "$VPS" "chown -R $VPS_USUARIO:$VPS_USUARIO $DEST $VPS_HOME/.config/inema"
  echo "pronto. Na VPS: cd $DEST/inemaccbot-vps-docker && docker compose up -d --build"
else
  echo "(dry-run — repita com --aplicar)"
fi
