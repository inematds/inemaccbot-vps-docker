# CHANGELOG

Versionamento `X.XX.YY` (patch incrementa o `YY`; minor incrementa o `XX` e carrega o `YY`; só major zera).
A versão fica em `VERSION`.

## 1.2.6 — 13/12/2026
- A skill `reel-edita-inema` (motor do reel que o promoavatar usa) vem no pacote, em `skills/`. O `preparar-clone.sh` a instala
  em `~/.claude/skills` quando ela falta; cópia existente não é alterada. O comando `reel:` continua fora do catálogo da VPS.

## 1.2.5 — 12/12/2026
Correções de **instalação nova** (`preparar-clone.sh nova`), vindas da revisão do `inemaccbot-vps`:
- O container de uma instalação nova não iniciava: faltava no host o arquivo-alvo de uma montagem dentro de `~/.claude/skills`.
- `compose.nova.yaml`, ligado pela linha `COMPOSE_FILE` do `.env`: fila de render (`inema-vaga`), navegador da imagem em
  x86 e ARM, chaves em `~/.config/inema/.env`, entrega pelo bot da própria caixa (`enviar-bot.mjs`) e cópias de três
  arquivos dos motores sem caminho fixo (`ajustar-motores.py`). `atualizar` liga a linha em caixa nova feita antes desta versão.
- `cardshorts` (trilha) entra nos clones; os efeitos sonoros são gerados na partida quando falta a `biblioteca-sons`.
- `transcrever-vps.py` guarda o áudio dentro da pasta de saída, e não na de cima (dois pedidos podiam se misturar).
- `ocupado.sh`: diz se há trabalho em andamento antes de recriar a caixa.

**Testado** (arm64, pasta de rascunho, uma peça por vez dentro da imagem): preparo do zero, build, partida do container, fila, navegadores,
efeitos, build do bot, render HyperFrames e ensaio da entrega. **Não testado:** a caixa inteira no ar (`docker compose up`), x86 e logins reais.

**Caixas que já rodam pelo `sincronizar.sh`:** não usam o `compose.nova.yaml`. No próximo build mudam só a imagem (scipy e
quatro comandos a mais) e o `inema-codex-ia`, que troca `arquivo_chaves` e `codex_home` apenas quando o caminho não existe.

## 1.2.4 — 07/12/2026
- **Instalação nova:** o `.env` do bot gerado pelo `preparar-clone.sh nova` segue o mesmo home de dentro da caixa
  (`INEMA_HOME_CAIXA`); antes ficava em `/home/inema` mesmo quando a caixa usava outro home. Testado numa pasta de
  rascunho: caixa e bot com o mesmo caminho, `docker compose config` resolve os valores. `diagnostico.sh` avisa se o
  `PROJETOS_DIR` do bot não bate com a caixa; README explica para quem copia à mão.
- `sincronizar.sh` cria os arquivos-alvo do inemavox antes do `chown` (sem eles o Docker cria como root).

## 1.2.3 — 07/12/2026
- `sincronizar.sh` leva para outra VPS com `VPS_LOCAL=<arquivo>` (ex.: `vps7.local`); `*.local` fora do git e da cópia.

## 1.2.2 — 07/12/2026
- Guia PT/EN/ES: tirados os textos que diziam "tudo pelo Codex" (título, resumo, passos, diagramas, tabela,
  o que precisa, prompt, números, custo); agora "Claude ou Codex", imagem sempre pelo Codex. Os 6 banners
  refeitos pelo Codex: 7 sistemas, "Claude ou Codex" e o endereço novo. Prompt de instalação idem.

## 1.2.1 — 07/12/2026
- **Repo renomeado para `inemaccbot-vps-docker`** (Nei). Guia novo: https://inematds.github.io/inemaccbot-vps-docker/guia/
  (o endereço antigo do GitHub Pages não redireciona).
- **Sem nome de pessoa no repo:** o usuário da caixa é `inema` e o home de dentro é `INEMA_HOME_CAIXA`
  (padrão `/home/inema`). Motores com home fixo no código: `INEMA_HOME_CAIXA=<esse home>` no `.env`;
  o `preparar-clone.sh` detecta e grava, o `diagnostico.sh` avisa. `INEMA_HOME_HOST` virou obrigatório.
  `sincronizar.sh` lê `VPS_HOME`/`VPS_USUARIO` do `vps.local`. Crontab usa `$HOME/projetos`.
- Imagem testada nos dois homes (`/home/inema` e o legado): usuário, home, Chromium e Claude Code.

## 1.1.1 — 07/12/2026
- Guia (PT/EN/ES) e README: seção "O que tem na caixa", robô por robô (o que faz e como chama), com link no menu.

## 1.1.0 — 07/12/2026
- **Motor da caixa: `CAIXA_MOTOR=claude|codex`** (Nei: um repo só em vez de dois). `codex` segue o padrão.
  `claude` põe bot, roteiros, críticos, revisão visual e tradução no Claude Code da assinatura
  (`CLAUDE_CODE_OAUTH_TOKEN` do `claude setup-token`); imagem e MCP do Metricool ficam no Codex.
- Imagem Docker com Claude Code 2.1.337 (`claude-real`) e o `claude-caixa.sh` em `/usr/local/bin/claude`.
- `inema-codex-ia --motor claude|codex`: as 16 conversões (8 motores × 2) validadas pelo `carregar()` de cada motor.
- Entrypoint confere os logins do motor; `diagnostico.sh` mostra o motor; `modelos.env.exemplo` com os níveis `INEMA_CLAUDE_*`.

## 1.0.0 — 07/12/2026
- Repo próprio do pacote Docker da VPS, que morava em `inemaccbot/deploy/docker` (inemaccbot 0.38.15).
  Mora em `<projetos>/inemaccbot-vps-docker`, ao lado do bot; o `preparar-clone.sh` clona o `inemaccbot` se faltar.
  Mesmo nome de projeto Compose (`inema-motores`): volumes e logins continuam ao migrar.
- refazvideo com os recursos dos outros motores: `baixar-vps.py` e `transcrever-vps.py` entram por bind-mount
  sobre `inemavox/baixar_v1.py` e `transcrever_v1.py` (mesma linha de comando; yt-dlp e Whisper residente 7871).
- explicavideos (e o render do refazvideo) pela 7871: `EXPLICA_TRANSCRITOR=residente` (explicavideos 2.41.18).
- 7871: `lang: "auto"` detecta o idioma (referência em inglês), `prompt` com nomes próprios, áudio acima de 20 MB
  recodificado em mono 16 kHz 32 kbps antes do Groq.
- `sincronizar.sh` leva a `biblioteca-sons` (trilhas e efeitos do som viral) e o próprio pacote.
- Whisper local em CPU avaliado e descartado (Nei, 07/12/2026: memória demais para a VPS).
