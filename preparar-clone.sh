#!/usr/bin/env bash
# Prepara os clones e os arquivos locais. A partida do Docker é um passo separado.
set -euo pipefail

uso() {
    cat <<'USO'
Uso:
  ./preparar-clone.sh nova [NOME [PORTA_VIDEOS PORTA_X3]]
  ./preparar-clone.sh atualizar [--motores]

Cada caixa nova deve ficar em uma pasta de projetos própria.
Padrão: inema-motores, portas locais 8202 e 8090.
USO
}

erro() { printf '%s\n' "$*" >&2; exit 1; }

modo="${1:-}"
case "$modo" in nova|atualizar) shift ;; -h|--help) uso; exit 0 ;; *) uso; exit 2 ;; esac
pasta="$(cd "$(dirname "$0")" && pwd -P)"
projetos="$(dirname "$pasta")"
bot="$projetos/inemaccbot"

# O pacote (inemaccbot-vps-docker) mora ao lado do bot: <projetos>/inemaccbot-vps-docker e <projetos>/inemaccbot.
[[ "$(basename "$pasta")" == inemaccbot-vps-docker ]] || erro 'Clone este pacote como <projetos>/inemaccbot-vps-docker.'
if [[ ! -e "$bot" ]]; then
    git clone --depth 1 --filter=blob:none https://github.com/inematds/inemaccbot.git "$bot"
fi
[[ "$(git -C "$bot" rev-parse --show-toplevel 2>/dev/null)" == "$bot" ]] ||
    erro "Este procedimento exige um clone Git do inemaccbot em $bot."
[[ "$(id -u)" != 0 && "$(id -g)" != 0 ]] || erro 'Use o usuário normal que possui os clones e acessa o Docker.'
command -v python3 >/dev/null || erro 'Instale python3 no host para gerar os catálogos.'
exec 9>"$projetos/.inema-preparacao.lock"
flock -n 9 || erro 'Já existe uma preparação em andamento nesta pasta.'

if [[ "$modo" == nova ]]; then
    [[ $# == 0 || $# == 1 || $# == 3 ]] || { uso; exit 2; }
    nome="${1:-inema-motores}"
    videos="${2:-8202}"
    painel="${3:-8090}"
    [[ "$nome" =~ ^[a-z0-9][a-z0-9-]{0,62}$ ]] || erro 'Use até 63 caracteres no nome: letras minúsculas, números e hífen.'
    for porta in "$videos" "$painel"; do
        [[ "$porta" =~ ^[1-9][0-9]{0,4}$ ]] && (( porta >= 1024 && porta <= 65535 )) ||
            erro 'Use portas entre 1024 e 65535.'
    done
    [[ "$videos" != "$painel" ]] || erro 'Escolha duas portas diferentes.'
    [[ ! -e "$pasta/.env" && ! -L "$pasta/.env" && ! -e "$bot/.env" && ! -L "$bot/.env" ]] ||
        erro 'Já existe configuração neste clone. Use atualizar ou escolha outra pasta para uma caixa nova.'
    [[ "$projetos" != *"'"* && "$projetos" != *:* && "$projetos" != *$'\n'* ]] ||
        erro 'Escolha uma pasta sem aspas simples, dois-pontos ou quebras de linha.'
    if command -v docker >/dev/null && docker inspect --type container "$nome" >/dev/null 2>&1; then
        erro "Já existe um container chamado $nome. Escolha outro nome para a caixa nova."
    fi
else
    [[ $# == 0 || ( $# == 1 && "$1" == --motores ) ]] || { uso; exit 2; }
    [[ -f "$pasta/.env" && -f "$bot/.env" ]] || erro 'Falta configuração desta instalação. Para um clone vazio, use nova.'
fi

repos=(promoavatar explicavideos refazvideo rtex r7ex eventosextremospub finviral saudeviral
       advviral futviral contaviral inema-design yt-pubx yt-pub-x3)
for repo in "${repos[@]}"; do
    destino="$projetos/$repo"
    if [[ -d "$destino" ]]; then
        printf 'Preservando %s\n' "$repo"
        if [[ "$modo" == atualizar && "${1:-}" == --motores ]]; then
            if [[ "$(git -C "$destino" rev-parse --show-toplevel 2>/dev/null || true)" == "$destino" ]]; then
                git -C "$destino" pull --ff-only
            else
                printf '%s é uma cópia local, sem atualização por Git.\n' "$repo"
            fi
        fi
        continue
    fi
    git clone --depth 1 --filter=blob:none "https://github.com/inematds/$repo.git" "$destino"
done

for arquivo in explicavideos/engine/heygen-studio.mjs explicavideos/engine/heygen-estudio-baixar.mjs \
               rtex/heygen/heygen-studio.mjs rtex/heygen/heygen-estudio-baixar.mjs \
               r7ex/heygen/heygen-studio.mjs r7ex/heygen/heygen-estudio-baixar.mjs; do
    [[ -f "$projetos/$arquivo" ]] || erro "Falta o arquivo de motor $arquivo. Confira o clone correspondente."
done
# O inemavox não vem (28 GB, GPU): o compose monta baixar-vps.py e transcrever-vps.py nos caminhos dele.
# Os alvos precisam existir como arquivo do usuário, senão o Docker cria pasta de root no lugar.
mkdir -p "$projetos/inemavox"
for arquivo in baixar_v1.py transcrever_v1.py; do
    [[ -e "$projetos/inemavox/$arquivo" ]] || : > "$projetos/inemavox/$arquivo"
done
python3 "$pasta/catalogos-vps.py"

# Home fixo no código dos motores (ex.: /home/<alguém>/projetos escrito num script): a caixa
# precisa usar esse mesmo home por dentro (INEMA_HOME_CAIXA), senão o motor procura arquivo que não existe.
home_fixo() {
    local r
    for r in inemaccbot promoavatar explicavideos refazvideo rtex r7ex eventosextremospub finviral \
             futviral contaviral saudeviral advviral yt-pub-x3 inemavox; do
        [[ -d "$1/$r/.git" ]] && git -C "$1/$r" grep -ohE '/home/[A-Za-z0-9_.-]+/projetos' -- \
            ':!*.md' ':!*.html' ':!*.json' ':!*.jsonl' ':!*.txt' 2>/dev/null || true
    done | sed 's|/projetos$||' | sort | uniq -c | sort -rn | awk 'NR==1{print $2}'
}

if [[ "$modo" == nova ]]; then
    home_caixa="$projetos/.inema-home"
    umask 077
    mkdir -p "$home_caixa"/{.codex,.config/inema,.config/yt-pubx,.config/yt-pub-x3,.claude/skills,.cache/inemaccbot}
    modelos="$home_caixa/.config/inema/modelos.env"
    if [[ ! -e "$modelos" && ! -L "$modelos" ]]; then
        cp "$pasta/modelos.env.exemplo" "$modelos"
    fi
    {
        cat "$pasta/env.exemplo"
        fixo="$(home_fixo "$projetos")"
        printf "\nINEMA_INSTANCIA=%s\nINEMA_HOME_HOST='%s'\nINEMA_HOME_CAIXA=%s\nINEMA_UID=%s\nINEMA_GID=%s\n" \
            "$nome" "$home_caixa" "${fixo:-/home/inema}" "$(id -u)" "$(id -g)"
        printf 'INEMA_PORTA_VIDEOS=%s\nINEMA_PORTA_X3=%s\n' "$videos" "$painel"
    } > "$pasta/.env"
    # Os caminhos do bot seguem o home de dentro da caixa (o mesmo INEMA_HOME_CAIXA gravado acima).
    sed -e 's|^PUBLICO_URLS=.*|PUBLICO_URLS=|' -e "s|/home/inema/|${fixo:-/home/inema}/|g" \
        "$pasta/env.bot.exemplo" > "$bot/.env"
fi

if [[ ! -f "$projetos/radar-viral/radar.py" ]]; then
    echo 'Opcional pendente: o projeto radar-viral precisa ser fornecido à parte para a rotina de entrega.'
fi
printf 'Preparação concluída. Na pasta %s, confira com ./diagnostico.sh antes de subir o Docker.\n' "$pasta"
