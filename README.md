# inemaccbot-vps-docker — inemaccbot + motores de vídeo num Docker na VPS, pelo Claude ou pelo Codex

[English](README.en.md) · [Español](README.es.md)

Este é o **pacote da VPS** (Nei, 07/12/2026: "um inemaccbot em projeto separado para o docker"). O bot
continua um só, no repo [`inemaccbot`](https://github.com/inematds/inemaccbot): este repo traz a caixa
Docker, os catálogos da VPS e os **substitutos** do que a VPS não tem (GPU, inemavox, inemaimg), montados
por cima dos motores sem mudar os repos deles. Mora ao lado do bot: `<projetos>/inemaccbot-vps-docker` e
`<projetos>/inemaccbot`.

Pedido do Nei (02/12/2026): rodar o **inemaccbot** com **promoavatar**, **explicavideos**,
**refazvideo**, **rtex**, **radar-viral** e **eventosextremos** num Docker numa VPS, **usando o
Codex para tudo**. Em 07/12/2026 entrou o **r7ex**, e o padrão da caixa passou a ser **avatar pelos
créditos da assinatura HeyGen** e **imagens pelo Codex `image_gen`**. Na 1.1.0 (07/12/2026) a caixa
ganhou a chave **`CAIXA_MOTOR=claude|codex`**: um repo só, o "cérebro" escolhido por caixa
(ver [Motor da caixa](#motor-da-caixa-claude-ou-codex)).

📖 Guia para leigos ("Fábrica numa caixa", PT/EN/ES): https://inematds.github.io/inemaccbot-vps-docker/guia/

[Prompt de instalação para copiar](PROMPT-INSTALACAO.md)

- **Onde:** VPS6 (4 vCPU, 15 GB, sem GPU; IP e chave em `~/projetos/wifi/VPS.md`, fora deste repo público), container `inema-motores`.
- **IA:** `CAIXA_MOTOR=codex` (padrão: tudo pelo Codex, assinatura ChatGPT, `~/.codex` montado) ou `CAIXA_MOTOR=claude` (tudo pelo Claude Code da assinatura, imagem pelo Codex).
  Não há Claude no container: `claude` é um aviso que sai com 127 e diz qual passo trocar.
- **Código:** os clones ficam na pasta de projetos que você escolher no host. Na caixa, eles
  são montados em `/home/inema/projetos` (`INEMA_HOME_CAIXA`), o caminho esperado pelos motores.

## Criar ou atualizar por clone Git

Use Git, Python 3 e Docker Compose na VPS. Rode os comandos com um usuário normal
que tenha acesso ao Docker.

### Caixa nova

```bash
mkdir -p ~/caixas/video-1
cd ~/caixas/video-1
git clone https://github.com/inematds/inemaccbot-vps-docker.git
cd inemaccbot-vps-docker
./diagnostico.sh
./preparar-clone.sh nova video-1 8202 8090
```

O preparo clona o bot (`inemaccbot`, ao lado desta pasta), os motores públicos, gera os catálogos e cria os dois arquivos `.env`.
O login Codex, as chaves e os perfis desta instalação ficam em
`~/caixas/video-1/.inema-home`. O comando de preparo não inicia a caixa.

Revise os limites de CPU e RAM no `.env` do Docker. Se for ligar o Telegram,
configure um token próprio e os chats permitidos no `.env` do bot. Em seguida:

```bash
docker compose config --quiet
docker compose build
docker compose run --rm --no-deps --entrypoint codex motores login --device-auth
docker compose up -d
./diagnostico.sh
```

O exemplo mantém horários e publicação desligados. Os repos privados e scripts
específicos da Spark ficam fora desse procedimento. Para as rotinas que dependem
deles, o diagnóstico e o preparo indicam o que está presente. O agregador
`radar-viral` precisa ser fornecido separadamente para executar sua rotina de entrega.

O `nova` também liga o `compose.nova.yaml` (linha `COMPOSE_FILE` do `.env`). Ele dá à caixa o que os motores esperam e não vem nos repos públicos: a fila de um render por vez, o navegador da própria imagem e a entrega do vídeo pelo bot desta caixa. Os efeitos sonoros são gerados na primeira partida. Caixa abastecida pelo `sincronizar.sh` não usa esse arquivo.

### Atualizar uma caixa que já é um clone

```bash
cd ~/caixas/video-1/inemaccbot-vps-docker
git pull --ff-only
git -C ../inemaccbot pull --ff-only
./preparar-clone.sh atualizar
docker compose config --quiet
./ocupado.sh && docker compose up -d --build
./diagnostico.sh
```

O `./ocupado.sh` avisa se há vídeo, rotina ou envio em andamento. Recriar a caixa nessa hora perde o vídeo: espere o aviso `livre`.

Use `./preparar-clone.sh atualizar --motores` se também quiser buscar atualizações
dos motores que são clones Git. Os arquivos `.env`, logins, volumes e filas
existentes são preservados. Se a instalação antiga veio de uma cópia e não tem
`.git`, prepare um clone e planeje a migração dos dados antes de substituir a caixa.

### Mais de uma caixa na mesma máquina

Crie outro clone **em outra pasta de projetos** e escolha um nome e duas portas
que estejam livres no host. Por exemplo, `~/caixas/video-2/inemaccbot` com
`./preparar-clone.sh nova video-2 8203 8091`. Cada caixa recebe seu próprio
container, imagem, volume e pasta de login. Use um token do Telegram por caixa
e uma única fila de publicação ativa por canal.

As portas escolhidas são do host. Dentro da caixa, o painel x3 continua na 8090
e os vídeos na 8202. Para acesso pela Tailscale, aponte o encaminhamento para
a porta local da caixa escolhida.

### Mudar uma caixa da pasta antiga (`inemaccbot/deploy/docker`) para este repo

Até 07/12/2026 o pacote morava em `inemaccbot/deploy/docker`. O nome do projeto Compose é o mesmo
(`inema-motores`), então volumes (login OAuth do HeyGen, estado, filas) continuam os mesmos.

```bash
cd ~/projetos && git clone https://github.com/inematds/inemaccbot-vps-docker.git   # ou ./sincronizar.sh da spark
cp inemaccbot/deploy/docker/.env inemaccbot-vps-docker/.env                       # segredos da caixa
# no .env copiado: INEMA_HOME_HOST=<home do dono dos repos> e INEMA_HOME_CAIXA=<o mesmo caminho que
# a caixa antiga usava por dentro>, para nada mudar de lugar (o ./diagnostico.sh avisa se faltar)
docker exec inema-motores ls ~/.local/state/inema-motores/ >/dev/null      # caixa no ar?
# antes de recriar: nenhum render em voo (bot: /status; ou docker top inema-motores)
cd inemaccbot/deploy/docker && docker compose down
cd ~/projetos/inemaccbot-vps-docker && python3 catalogos-vps.py && docker compose up -d --build
./diagnostico.sh
```

## O que tem na caixa, robô por robô

| Robô | O que faz | Como chama |
|---|---|---|
| **Pedido no Telegram** | | |
| inemaccbot | o bot: recebe o pedido, chama o robô e devolve o link | sempre ligado (token do bot) |
| promoavatar | uma frase → 12 textos para 12 públicos → você aprova → reel com avatar | `/promoavatar <frase>` |
| explicavideos | assunto → vídeo explicativo com avatar (16:9, 9:16 ou os dois) | `/explicavideo <assunto>` |
| rtex | tema → reel 9:16 em N peças com pergunta de opinião | `/rtex <tema>` |
| r7ex | tema → reel viral em 7 etapas de gatilho | `/r7ex <tema>` |
| refazvideo | vídeo de referência → vídeo novo em PT com avatar | `/refazvideo <link> <assunto>` |
| **No horário (desligados até `MOTORES_TIMERS`)** | | |
| eventosextremospub | clima: previsão, dia, alerta, semana, mundo, sul, terremotos | grupo `clima` |
| radar-viral + finviral, futviral, contaviral, saudeviral, advviral | um vídeo por dia por nicho (finanças, futebol, contabilidade, saúde, direito) | grupo `radar` (02h–06h) |
| produção do rtex e do r7ex | termina os reels pedidos no bot | grupo `producao`, a cada 5 min |
| **Publicação** | | |
| yt-pub-x3 | fila única de publicação no YouTube + painel 8090 | `X3=1`; simulação até `X3_PUBLICAR=1` e um canal |
| **Apoio** | | |
| inema-design, yt-pubx, biblioteca-sons | marca, envio ao YouTube, música e efeitos | usados pelos robôs |

Guias de cada um: `https://inematds.github.io/<repo>/guia/`.

## O que roda dentro

| Peça | Como entra | Na caixa Codex (padrão) |
|---|---|---|
| inemaccbot | processo principal (`node dist/index.js`) | `MOTOR_PADRAO=codex` (runner `codex exec`) |
| promoavatar, rtex, r7ex, explicavideo | fluxos do bot (`/promoavatar`, `/rtex`, `/r7ex`, `/explicavideo`) | fases de agente pelo motor do bot; `rtex/producao/ia.yaml` e `r7ex/producao/ia.yaml` convertidos; críticos do explicavideos com `CRITICO_MOTOR=codex` |
| produção do rtex e do r7ex | timers `rtex-producao` e `r7ex-producao` (grupo `producao`, a cada 5 min) | sem esse grupo em `MOTORES_TIMERS`, o `/rtex` e o `/r7ex` param na fase `producao`. A produção termina em `na_fila`; a fila do canal não roda no container |
| imagens | `gen-imagem.py` do promoavatar e da skill `reel-edita-inema` trocado por `gen-imagem-codex.py` (bind-mount) | Codex `image_gen` (assinatura); explicavideos, rtex e r7ex já usam o Codex. A skill vem em `skills/` e o `preparar-clone.sh` a instala quando falta. |
| refazvideo | skill nova do bot (`/refazvideo … \| avatar=sim`, regra proposta: precisa do OK do Nei) | agente Codex seguindo `refazvideo/AGENTS.md`; sem `avatar=sim` para no portão do HeyGen |
| eventosextremos | timers `clima*` (supercronic) | `eventosextremospub/auto/ia.yaml` convertido |
| radar-viral | timer `radar-viral` + os 5 nichos (fin, fut, conta, saúde, adv) | `*/auto/ia.yaml` convertidos |
| tradutor central | `inema-traduz` | `INEMA_TRADUCAO_MOTOR=codex` |

A conversão dos `ia.yaml` é feita no boot por `inema-codex-ia` (cópia em
`~/.local/state/inema-motores/ia/`, apontada por `INEMA_IA_CONFIG_<REPO>_<PASTA>`): os repos
não mudam e a spark segue com a configuração dela.

## Motor da caixa: Claude ou Codex

Um repo só, uma chave no `.env` da caixa (Nei, 07/12/2026: "faça isso", depois de comparar com dois repos).
A diferença entre as duas caixas é só o "cérebro"; substitutos, sincronização, x3 e guia são os mesmos.

| | `CAIXA_MOTOR=codex` (padrão) | `CAIXA_MOTOR=claude` |
|---|---|---|
| Bot (skills e fases de agente) | Codex | Claude Code |
| Roteiros, críticos e revisão visual dos motores (`ia.yaml`) | Codex | Claude (nível `EXECUTOR` do `modelos.env`), reserva no Codex |
| Tradutor (`inema-traduz`) e crítico do explicavideos | Codex | Claude Sonnet 5.5 / Opus 5.5 |
| Imagem (`image_gen`) e MCP do Metricool | Codex | **Codex** |
| `claude` no PATH | aviso que falha (`claude-desativado`) | Claude Code de verdade (`claude-real`) |
| Logins | Codex | Claude (token) **e** Codex (só imagem) |
| Limite de uso | conta do Codex, separada | **a mesma conta Claude das suas sessões**: o que a caixa gasta sai do seu limite |

Como funciona: o `claude-caixa.sh` ocupa `/usr/local/bin/claude` e escolhe pelo `CAIXA_MOTOR`; o
entrypoint gera o `ambiente.sh` do motor e roda `inema-codex-ia --motor <motor>`, que reescreve os
`ia.yaml` de rtex, r7ex, eventos e dos 5 virais (etapa de imagem e de MCP fica sempre no Codex).

Ligar o Claude numa caixa (assinatura; nunca chave de API):

```bash
cd ~/projetos/inemaccbot-vps-docker
docker compose build                                                       # imagem com Claude Code + Codex
docker compose run --rm --no-deps --entrypoint claude-real motores setup-token   # abre o link, devolve o token
# no .env da caixa: CAIXA_MOTOR=claude e CLAUDE_CODE_OAUTH_TOKEN=<token>
docker compose up -d && ./diagnostico.sh
```

Duas caixas, uma de cada motor: `./preparar-clone.sh nova video-claude 8203 8091` numa pasta de projetos
própria, com `CAIXA_MOTOR=claude` no `.env` dela, e a caixa de sempre com `codex`. Cada uma tem container,
volumes, logins e token de bot próprios. Antes de ligar horários na caixa Claude, teste uma skill do bot,
um `/explicavideo` (crítico), a revisão visual do rtex e um roteiro do eventos: o estilo do texto muda
junto com o motor.

## Uma caixa, ativação por recurso

Na VPS, em `inemaccbot-vps-docker`, rode `./diagnostico.sh` antes de instalar ou atualizar. Ele
mostra o que existe no disco, a presença das configurações privadas e os serviços em execução.
O diagnóstico não mostra valores de credenciais, testa cotas ou chama provedores de IA.

Em uma instalação nova, crie o `.env` do Docker a partir de `env.exemplo` e o `.env` do
bot a partir de `env.bot.exemplo`. Ajuste os caminhos e a lista de chats. Preserve os arquivos
existentes em atualizações. Para uma VPS de 2 GB e 1 CPU, use, por exemplo, `MOTORES_MEMORIA=1400m`,
`MOTORES_CPUS=1.0` e `MOTORES_SHM=256m`.

Se copiar o `env.bot.exemplo` à mão, troque `/home/inema` pelo mesmo caminho de `INEMA_HOME_CAIXA`: o bot e a caixa precisam enxergar os repos no mesmo lugar (o `./diagnostico.sh` avisa).

O Dockerfile é o mesmo em todas as VPS. O exemplo começa com o avatar na rota da assinatura
(`HEYGEN_VIA=creditos`, que só gera depois do login OAuth) e com voz, Groq, x3, horários e
publicação desligados. Depois de editar o `.env` do Docker,
aplique com `docker compose up -d`.

| Recurso | Como ativar |
|---|---|
| Bot Telegram | Ponha um token próprio da VPS e os chats permitidos no `.env` do bot. Se só esse arquivo mudou, use `docker compose restart`. |
| Narração | `VOZ_ATIVA=1` e `VOZ_MOTORES=edge` (ou o motor escolhido). ElevenLabs e Fish precisam da chave correspondente. |
| Kokoro | Se quiser o modelo local pré-baixado (~340 MB), use `KOKORO_PREINSTALADO=1` antes de `docker compose up -d --build`. Se preferir baixar depois, execute `docker compose exec -T motores inema-kokoro` e os arquivos ficam no volume de estado. Para usar a voz, ligue `VOZ_ATIVA` e selecione `kokoro`. |
| Imagem e voz | `HEYGEN_VIA=imagem`, `VOZ_ATIVA=1`, `AVATAR_IMAGEM_VOZ=edge` (ou `kokoro`) e `AVATAR_IMAGEM` apontando para uma imagem acessível dentro da caixa. |
| Avatar HeyGen | Escolha Estúdio, API pré-paga ou créditos da assinatura. Veja [como escolher avatar e voz](#heygen-estúdio-api-ou-assinatura). |
| Transcrição Groq | `WHISPER_GROQ=1` e chave Groq autorizada na configuração privada. |
| x3 em simulação e painel | `X3=1`, `X3_PUBLICAR=0`, senha e rede do painel. O acesso remoto pela Tailscale é configurado no host. |
| Horários e publicação real | Deixe vazios/desligados até identificar o destino, autenticar os canais e decidir quais rotinas devem rodar. |

Antes de reconstruir uma caixa antiga que já usa Kokoro, você pode aproveitar o modelo da
imagem atual. Rode, ainda com o container antigo ligado:

```bash
docker compose exec -T motores sh -c '
  destino="$HOME/.local/state/inema-motores/kokoro"
  mkdir -p "$destino"
  cp -n /opt/kokoro/kokoro-v1.0.onnx /opt/kokoro/voices-v1.0.bin "$destino/"'
```

## Recurso planejado

- **Painel no estilo Jarvis:** opção do Docker com login próprio e dados da instalação local.
  A primeira versão seria de consulta, com serviços, fila, trabalhos e erros. Avaliar o
  OpenPCBot v3 como opção separada para quem também quiser um assistente.

## HeyGen: Estúdio, API ou assinatura

| Opção | `HEYGEN_VIA` | Como funciona |
|---|---|---|
| **Estúdio** | `estudio` | Abre o Estúdio no Chromium da VPS com um perfil próprio já autenticado. Usa o avatar e a voz do template salvo. O status e o download usam a API de leitura. |
| **API pré-paga** | `api` | Envia o vídeo por chave de API e usa a carteira separada da API. Seleciona avatar e voz pelos IDs. |
| **Assinatura** | `creditos` | A CLI oficial usa OAuth para criar, consultar e baixar. A geração usa os créditos do plano da conta que você autenticou. Seleciona avatar e voz pelos IDs. |

**Padrão da caixa: `creditos`** (Nei, 07/12/2026). Vale para todos os motores com avatar, porque
todos passam pelo mesmo substituto (`heygen-api.mjs`, montado por cima do estúdio):

| Motor | Por onde o avatar passa |
|---|---|
| explicavideo, refazvideo, eventosextremos, finviral, saudeviral, advviral, futviral, contaviral | `explicavideos/engine/heygen-studio.mjs` |
| rtex | `rtex/heygen/heygen-studio.mjs` |
| r7ex | `r7ex/heygen/heygen-studio.mjs` |
| promoavatar | tarefa `heygen.gerar-creditos` do bot: sem `\| api`, `\| estudio` ou `\| navega`, entra a de créditos (`AVATAR_ROTA_PADRAO=creditos`) |

API pré-paga e Estúdio continuam como opção, trocando `HEYGEN_VIA` no `.env`.
`HEYGEN_VIA=imagem` continua sendo a opção de foto com narração sem HeyGen, e `desativado`
desliga o avatar. Não há rota pelo MCP do HeyGen no Docker: o MCP é usado por um agente numa
conversa, e os motores chamam a CLI direto.

### Escolher ou criar o avatar e a voz

1. Abra **Avatar → Avatars** no HeyGen. Escolha um avatar pronto ou crie um **Digital Twin**
   com uma gravação sua. Envie também o vídeo de consentimento pedido pelo HeyGen.
   Para outra pessoa, use o material e o consentimento dela.
   [Guia de Digital Twin](https://help.heygen.com/en/articles/12089286-create-your-first-digital-twin-video-avatar-with-avatar-iv)
   · [Vídeo de consentimento](https://help.heygen.com/en/articles/12092609-recording-your-consent-video)
2. Em **Avatar → Voices**, escolha e ouça uma voz da biblioteca ou use a opção de clonar
   sua voz, conforme o seu plano. Ouça uma frase com nomes do seu roteiro no idioma e
   sotaque desejados. Você pode marcar essa voz como principal do avatar.
   [Guia de vozes](https://help.heygen.com/en/articles/9834925-how-to-get-started-with-voices)
3. No **Estúdio**, salve um template com o visual e a voz escolhidos e use o nome
   esperado pelo motor que vai gerar o vídeo, por exemplo `TEMPLATE-AVATAR16`.
   Para operar o Estúdio na VPS, faça o login no Chromium em um ambiente gráfico privado
   usando o mesmo diretório de perfil que o motor recebe em `--perfil`.
   Nas rotas **API** e **Assinatura**, use o ID do visual (*look*) e o ID da voz no
   `.env` do Docker:
   ```dotenv
   HEYGEN_AVATAR_ID=
   HEYGEN_VOICE_ID=
   HEYGEN_ENGINE=avatar_iii
   ```
   Confira se o visual é compatível com o motor selecionado. No fluxo `/promoavatar`,
   os visuais e vozes podem ser definidos por alvo no `flow.json` do projeto.

### Onde pegar a chave e consultar os IDs sem gerar vídeo

No HeyGen, abra [**Developers → API keys**](https://app.heygen.com/settings/api) na conta ou no espaço de trabalho que contém
o avatar. Crie uma chave e guarde em `HEYGEN_API_KEY` no `.env` privado do Docker.
Para consultar catálogos, status ou baixar um vídeo existente, use uma chave só de
leitura. A geração pela API pré-paga pede permissão de criação de vídeos.
[Chaves e cobrança da API](https://help.heygen.com/en/articles/10060327-heygen-api-pricing-credits-explained)

Estas consultas `GET` recuperam dados existentes e não disparam uma geração:

| Consulta | O que usar |
|---|---|
| `GET /v3/avatars/looks` | O `id` do visual escolhido vai em `HEYGEN_AVATAR_ID`. |
| `GET /v3/voices` | O `voice_id` da voz escolhida vai em `HEYGEN_VOICE_ID`. |
| `GET /v3/videos/{id}` | Retorna o estado do vídeo. Quando pronto, `video_url` aponta para o arquivo. |

Exemplo de leitura, com uma chave já carregada no ambiente. O cabeçalho vai
pela entrada do `curl`, sem pôr o valor da chave nos argumentos do processo:
```bash
for recurso in avatars/looks voices; do
  printf 'header = "X-Api-Key: %s"\n' "$HEYGEN_API_KEY" |
    curl --fail --silent --show-error --config - "https://api.heygen.com/v3/$recurso"
done
```

[Referência da API HeyGen](https://github.com/heygen-com/heygen-stack/blob/main/references/api-reference.md)

### Entrar pela assinatura (créditos do plano)

Nesta rota, o avatar é gerado com os **créditos do seu plano HeyGen**, sem a carteira
pré-paga da API. Quem faz o login é você, uma vez por VPS, com a sua conta. A senha fica
no seu navegador e não passa pela VPS.

**Antes de começar**
- O README oficial da CLI fala em **plano Pro ou Max**, mas o plano **Creator** também
  funciona: testamos e o login OAuth usou os créditos da assinatura Creator.
- A imagem do Docker já precisa estar construída com a CLI `heygen` (`docker compose build`).

**1. Peça o código na VPS**
```bash
cd ~/projetos/inemaccbot-vps-docker
docker compose run --rm --no-deps --entrypoint env motores \
  -u HEYGEN_API_KEY heygen auth login --device
```
O terminal mostra um **link** e um **código de uso único** e fica esperando. Não feche.

**2. Autorize no seu navegador**
Abra o link no computador ou no celular, entre na conta HeyGen que tem o plano e digite o
código. Quando você confirmar, o terminal da VPS avisa que o login deu certo.

**3. Confira**
```bash
docker compose run --rm --no-deps --entrypoint env motores \
  -u HEYGEN_API_KEY heygen auth status
```
Tem que aparecer **OAuth** e a sua conta. O login fica salvo no volume `heygen_oauth` e
continua valendo quando o container reinicia.

**4. Confira a rota**
A caixa já vem em `creditos`. No `.env` do Docker, preencha os IDs:
```dotenv
HEYGEN_VIA=creditos
HEYGEN_AVATAR_ID=<id do seu look>
HEYGEN_VOICE_ID=<id da sua voz>
HEYGEN_ENGINE=avatar_iii
```
Depois rode `docker compose up -d`. No `/promoavatar` o `| creditos` é opcional: sem rota pedida, a caixa
usa a de créditos (`AVATAR_ROTA_PADRAO=creditos`).

**Cuidados**
- Se existir `HEYGEN_API_KEY` no ambiente, ela sempre vence o OAuth. Por isso o comando
  usa `env -u HEYGEN_API_KEY`.
- O arquivo de login guarda só uma credencial: entrar por OAuth apaga a chave de API
  salva na CLI.
- O login pelo código não funciona em modo não interativo (CI, `HEYGEN_NONINTERACTIVE`).
  Precisa de você no terminal.
- Se o login vencer, o fluxo avisa e para. Ele não passa para a chave pré-paga. É só
  repetir o passo 1.
- Cada vídeo gasta créditos do plano: confira o saldo no HeyGen antes.

Referência: [Autenticação da CLI oficial](https://github.com/heygen-com/heygen-cli#authenticate)

## Quanto custa

O guia e o kit são grátis. Você paga o servidor alugado e a assinatura do Codex (e a do Claude, se escolher esse motor). Avatar gasta créditos do seu plano HeyGen. Só há cobrança por uso se você ligar APIs pagas. Confira os preços nos sites oficiais.

- **🧠 IA:** Instala com você, escreve roteiros, revisa, traduz e cria imagens. Gasta o limite do seu plano Codex ou Claude. As imagens saem sempre do Codex.
- **⚙️ Programa, sem IA:** Docker, bot, horários e montagem dos vídeos rodam no servidor sem gastar IA. A voz local Kokoro também é grátis.
- **🔌 Serviço externo:** HeyGen usa créditos do plano ou saldo da API. Groq, ElevenLabs e Fish pedem chave e podem cobrar. A voz Edge é grátis.

## O que vem no kit

Este kit serve para montar no seu servidor uma caixa Docker com o bot e os robôs de vídeo, usando a sua assinatura do Claude ou do Codex, sem depender do seu computador ligado. Para isso, você recebe:

**As peças principais**

- **[Prompt de instalação](PROMPT-INSTALACAO.md)**: orienta a sua IA a mostrar o plano, esperar seu OK, instalar ou atualizar a caixa e testar uma etapa de IA de cada robô.
- **[Preparador da caixa](preparar-clone.sh)**: baixa o bot e os motores públicos e cria as configurações a partir de modelos prontos, sem ligar a caixa.
- **[Receita da caixa](Dockerfile)**: instala na caixa as ferramentas que os robôs usam: navegador, editor de vídeo, vozes, Codex e Claude.
- **[Configuração Docker Compose](compose.yaml)**: reúne pastas, logins e ajustes, limita memória e processador e liga a caixa; tem complemento para instalação nova.
- **[Chave Claude ou Codex](codex-ia.py)**: passa as etapas de texto e revisão dos robôs para a IA que você escolheu; a imagem fica no Codex.
- **[Avatar, com ou sem HeyGen](heygen-api.mjs)**: pede o vídeo ao HeyGen por assinatura, API ou navegador, ou usa uma imagem parada com narração.
- **[Voz e transcrição sem placa de vídeo](voz.py)**: transforma texto em voz e fala em texto com tempos; Groq, ElevenLabs e Fish pedem chave própria.
- **[Imagens pelo Codex](gen-imagem-codex.py)**: gera a imagem pela assinatura do Codex e corta no tamanho exato que o robô pediu.
- **[Agenda dos robôs](crontab)**: guarda os horários de clima, radar viral e produção de reels; nada roda até você ligar um grupo.

**O que vem junto**

- **[Conferência da caixa](diagnostico.sh)**: mostra o que está instalado, ligado ou faltando, sem exibir senhas; outro comando avisa se há vídeo em andamento.
- **[Entrega no Telegram](enviar-bot.mjs)**: envia o arquivo pronto pelo seu bot; vídeo grande vai em cópia menor ou, se não couber, só o aviso de onde está.
- **[Skill do reel empilhado](skills/reel-edita-inema)**: ensina a IA a montar um reel vertical em três faixas: chamada no topo, avatar no meio e explicação na base.

## O processo, do início ao fim

1. 🧠 **Diagnosticar e sincronizar**: na VPS, rode `./diagnostico.sh` se o código já está
   lá. Na máquina de origem, `./sincronizar.sh` mostra; `--aplicar` copia o código e
   gera `fluxos.vps.json`/`skills.vps.json`. Se você preparou os repos diretamente na VPS, rode
   `python3 catalogos-vps.py` nesta pasta antes de subir o Compose.
2. 🧠 **Token** (uma vez): bot novo no @BotFather → `BOT_TOKEN=` em
   `~/projetos/inemaccbot/.env` na VPS (modelo: `env.bot.exemplo`). Nunca o token
   do bot da spark.
3. ⚙️ **Subir** (na VPS, pasta `inemaccbot-vps-docker`): crie os `.env` a partir dos exemplos nas
   instalações novas, escolha o motor (`CAIXA_MOTOR=codex` ou `claude`; com `claude`, antes o token do
   passo "Motor da caixa") e rode `docker compose up -d --build`. O entrypoint
   sobe o Xvfb `:99`, confere os logins do motor, converte os `ia.yaml` para o motor, faz `npm ci`/build x86 quando
   o código mudou, liga o supercronic e roda o bot. Sem token, fica de pé só com os timers.
4. 🧠 **Login do HeyGen pela assinatura** (uma vez por VPS): a caixa vem em `HEYGEN_VIA=creditos`. Sem este
   passo, todo vídeo com avatar para em "o modo creditos exige login OAuth". Num terminal interativo, na pasta
   `inemaccbot-vps-docker`: `docker compose run --rm --no-deps --entrypoint env motores -u HEYGEN_API_KEY heygen auth login --device`,
   depois o mesmo com `heygen auth status`; os IDs de avatar e voz no `.env` e `docker compose up -d`. A CLI só
   existe dentro da imagem.
   Passo a passo em [Entrar pela assinatura](#entrar-pela-assinatura-créditos-do-plano).
5. 🧠 **Parear**: confira `ALLOWED_CHAT_IDS` no `.env` do bot e teste `/ping` no chat autorizado.
6. 🧠 **Ativar horários**: quando for usar uma rotina, configure seu grupo em `MOTORES_TIMERS`
   no `.env` do Docker e aplique com `docker compose up -d`. O `/rtex` e o `/r7ex` precisam do grupo
   `producao`; antes de ligá-lo, confira que `rtex/producao/estado.json` e `r7ex/producao/estado.json`
   da VPS não trazem edições de outra máquina (o `sincronizar.sh` não copia mais esses arquivos). Confira se a rotina ou o canal
   já são atendidos por outra caixa para evitar entregas duplicadas.
7. ⚙️ **Rodar**: o bot atende os pedidos; o supercronic dispara os timers nos horários da spark
   (crontab no fuso America/Sao_Paulo); `inema-timer` registra em `inemaccbot/state/timers/<nome>.log`.
8. 🧠 **Acompanhar**: `docker compose logs -f`, `state/timers/*.log`, `docker stats inema-motores`.
9. 🧠 **Liberar o painel do yt-pub-x3** (uma vez): senha, redes e nome da máquina no `.env` desta pasta,
   pasta de logins no host, `docker compose up -d --build` e `tailscale serve --bg --tcp 8090 tcp://localhost:8090`.
   Passo a passo em [yt-pub-x3 no container](#yt-pub-x3-no-container-painel-canais-e-login).
10. 🧠 **Abrir o painel de fora**: `http://<nome-curto-da-vps>:8090` num aparelho da mesma tailnet, usuário `x3`.
11. 🧠 **Configurar um canal**: `canais/<canal>.yaml` + `.env` do cliente OAuth + autenticar pelo painel
    (o navegador é o seu; a VPS não precisa de tela) + `login testar` + `ativo: true`.
12. 🧠 **Publicar de verdade**: `X3_PUBLICAR=1` no `.env` desta pasta e `docker compose up -d`. Antes disso
    tudo é simulação.
13. ⚙️ **Atualizar o código do x3**: `sincronizar.sh --aplicar` na máquina de origem + `docker compose restart`
    na VPS. Leva só código; canais, fila e logins da VPS ficam como estão.

## yt-pub-x3 no container: painel, canais e login

O yt-pub-x3 é a fila de publicação dos motores. Aqui ele roda dentro do `inema-motores`, com banco
próprio (`yt-pub-x3/data/x3.db` no host): hub (`hub.py`) e painel (`dashboard/server.py 8090 --rede`)
sobem pelo entrypoint. Ele nasce **vazio** (nenhum canal) e em **simulação** (`X3_PUBLICAR=0`): nada sai
para o YouTube e o bot entrega como antes, porque `resolverEntradaX3` só usa o x3 quando
`canais/<canal>.yaml` existe.

> **Um canal, um x3.** Se você já tem outro yt-pub-x3 (em casa, em outra máquina) publicando num canal,
> desligue o canal lá (`ativo: false`) **antes** de ligar aqui. Dois hubs no mesmo canal publicam em dobro.
> O `sincronizar.sh` nunca leva `data/`, `entrada/`, `canais/*.yaml`, `.env` nem logins: a fila da
> máquina de origem não vem para a VPS.

### 1. Liberar o painel na sua VPS (uma vez)

No host da VPS, pasta `inemaccbot-vps-docker`:

```bash
# pasta dos logins do YouTube por canal (do usuário do container, senão o Docker cria como root)
install -d -o "$USER" -g "$USER" -m 700 "$HOME/.config/yt-pub-x3"

# nome curto da VPS na tailnet (primeira coluna da linha, ex.: minha-vps)
tailscale status --self --peers=false

# acrescente ao .env do compose (este arquivo nunca vai para o git)
cat >> .env <<EOF
X3=1
X3_PUBLICAR=0
X3_PAINEL_SENHA=$(openssl rand -base64 24 | tr -d '/+=' | cut -c1-24)
X3_PAINEL_REDES=172.16.0.0/12
X3_PAINEL_HOST=<nome-curto-da-vps>
EOF

docker compose up -d --build
docker compose logs | grep yt-pub-x3      # "yt-pub-x3: hub (X3_PUBLICAR=0) e painel na 8090"

# expõe a 8090 só para a sua tailnet (o compose publica a porta só em 127.0.0.1)
tailscale serve --bg --tcp 8090 tcp://localhost:8090
tailscale serve status                    # deve listar ":8090 (tailnet only)"
```

Por que cada valor:
- `X3_PAINEL_SENHA`: 16 caracteres ou mais, senão o painel não sobe (o log avisa). O usuário é sempre `x3`.
- `X3_PAINEL_REDES=172.16.0.0/12`: a conexão chega ao container pelo gateway do Docker, não pelo IP da tailnet.
- `X3_PAINEL_HOST`: vira o nome da máquina do container. O x3 só aceita o painel aberto por esse nome.
- Nunca abra a 8090 no IP público nem no firewall: o painel é HTTP, sem criptografia. A Tailscale é quem cifra.

### 2. Acessar de fora

1. Instale a Tailscale no computador ou no celular e entre na **mesma** conta (tailnet) da VPS.
2. Abra `http://<nome-curto-da-vps>:8090`. Usuário `x3`, senha a do `.env`.
3. Use o **nome curto**. Pelo IP da tailnet ou pelo nome completo `….ts.net` o x3 responde
   `{"erro": "host recusado"}`. Se o nome curto não abrir, ligue o MagicDNS no painel da Tailscale.

Ver a senha (da sua máquina, com a chave que entra na VPS):

```bash
ssh -i ~/.ssh/<chave> root@<ip-da-vps> \
  grep X3_PAINEL_SENHA ~/projetos/inemaccbot-vps-docker/.env
```

Trocar a senha: edite a linha no `.env` e rode `docker compose up -d`.

Conferir sem navegador: `curl -u x3:<senha> http://<nome-curto-da-vps>:8090/api/estado` → JSON com
`"publicando": false` (simulação). Sem senha: 401.

### 3. Atualizar o código do x3

Na máquina de origem: `./sincronizar.sh` (prévia) e `--aplicar`. Na VPS:
`docker compose restart`. O restart também reinicia o bot, que termina o que está rodando antes de sair
(até 110 s). Canais, fila e logins da VPS não mudam. Testes do x3: `docker compose exec motores
bash -c 'cd ~/projetos/yt-pub-x3 && python3 -m unittest tests/test_x3.py'`.

### 4. Configurar um canal

Tudo dentro do container: `docker compose exec motores bash`, depois `cd ~/projetos/yt-pub-x3`.

1. **Ficha do canal**: `cp canais/_exemplo.yaml canais/<canal>.yaml` (nome no padrão `livesN`, o mesmo
   que o bot usa como destino) e ajuste:
   - `destino_id`: o id do canal no YouTube (`UC…`, em youtube.com/account_advanced). Sem ele o login
     não é aceito: é por ele que o x3 confere se você entrou na conta certa.
   - `destino_nome`, `url`, `youtube.horarios` (um vídeo por horário), `youtube.privacy`.
   - `config_dir: /home/inema/.config/yt-pub-x3/youtube/<canal>`. Tem de ser exatamente essa pasta,
     senão o painel recusa o Autenticar ("ainda lê o login da pasta antiga").
   - `rs.provedor: ''` se o canal não agenda nas redes (Metricool fica para depois).
   - `ativo: false` por enquanto.
2. **Cliente OAuth do Google** (uma vez por projeto do Google Cloud): ative a YouTube Data API v3 e crie
   uma credencial OAuth do tipo "Aplicativo da Web" com o URI de redirecionamento
   `http://localhost:8090/api/auth/callback`. Se o app OAuth estiver "em teste", ponha a conta do canal
   como usuária de teste.
3. **Pasta do login**:
   ```bash
   install -d -m 700 ~/.config/yt-pub-x3/youtube/<canal>
   cat > ~/.config/yt-pub-x3/youtube/<canal>/.env <<EOF
   CLIENT_ID=<client id>
   CLIENT_SECRET=<client secret>
   GOOGLE_EMAIL=<conta do canal, opcional: o Google já abre nela>
   EOF
   chmod 600 ~/.config/yt-pub-x3/youtube/<canal>/.env
   ```
4. **Autenticar** (seção 5).
5. **Testar**: `./yt-pub-x3 login testar <canal>` → `<canal> próprio ok: …`.
6. **Ligar**: `ativo: true` no YAML. O hub relê os canais sozinho. Em simulação o painel mostra o que
   sairia e em que horário, sem publicar.
7. **Publicar de verdade**: `X3_PUBLICAR=1` no `.env` desta pasta e `docker compose up -d`. Vale para
   todos os canais ativos do x3 da VPS.

**Atenção:** a partir do passo 1 o bot entrega os vídeos desse canal em `entrada/<canal>/`, e quem publica
passa a ser o x3. Com `ativo: false` ou em simulação eles **ficam esperando** (não se perdem: na simulação a
entrega fica "aguardando" e sai quando `X3_PUBLICAR=1` ligar). Por isso crie o YAML só quando for fazer os
passos 2 a 7 em seguida.

Ensaio feito em 04/12/2026 na VPS6 com um canal falso (`lives99`, apagado depois): `login testar` →
"faltam arquivos do login"; pela tailnet, o painel listou o canal, **Autenticar** devolveu a URL do Google com
o retorno `localhost:8090/api/auth/callback`, e um endereço colado inválido deu "pedido de login vencido ou
desconhecido" (não 403). O login real com uma conta do Google ainda não foi feito.

### 5. Autenticar o YouTube sem ambiente gráfico na VPS

A VPS não abre navegador nenhum: o navegador é o **seu**. O Google só volta para
`http://localhost:8090/…`, que no seu aparelho não é a VPS, então o último passo é copiar e colar:

1. No painel (`http://<nome-curto-da-vps>:8090`), abra o canal → linha **Login do YouTube** → **Autenticar**.
2. Uma aba nova abre o Google. Entre com a conta **dona do canal** e permita o acesso.
3. O Google redireciona para `http://localhost:8090/api/auth/callback?state=…&code=…` e a página dá erro
   ("não foi possível conectar"). É o esperado.
4. Copie o **endereço inteiro** da barra do navegador, volte à aba do painel, cole na caixa que apareceu
   e clique em **Enviar**.
5. O x3 troca o código, confere se a conta é a do `destino_id` e grava `credentials.enc` na pasta do canal.
   Resposta: "Login renovado". Conta errada não grava nada.

Detalhes:
- O pedido vale **15 minutos e uma vez**. Venceu: clique em Autenticar de novo.
- Se o aparelho onde você abriu o Google tem outro x3 na porta 8090 (a sua máquina de casa, por
  exemplo), a página de retorno abre o painel de lá e diz "pedido desconhecido". Não faz mal: o código não
  foi usado. Copie o endereço da barra e cole no painel da VPS do mesmo jeito.
- Depois disso o hub testa o login de 6 em 6 h. Se vencer, o painel marca **Vencido** e é só repetir esta seção.

## Comandos

```bash
ssh -i ~/.ssh/<chave> root@<ip-da-vps6>        # ver wifi/VPS.md
cd ~/projetos/inemaccbot-vps-docker
docker compose ps                     # Up?
docker compose logs -f                # boot + bot
docker compose restart                # depois de mudar .env/token
docker compose exec motores bash      # entrar (usuário inema)
docker compose exec motores codex login status
```

## Testes feitos em 02/12/2026 (VPS6)

- Container `Up`, `restart: unless-stopped`, `mem_limit 8g`, `cpus 3`; volta sozinho após `docker restart`.
- `codex exec` dentro do container → `OK` (conta inematds). Com ferramentas
  (`-s danger-full-access`, o modo dos agentes do bot e das etapas `agente`): rodou `ffmpeg -version`
  e gravou arquivo em `state/`.
- `claude --version` → "claude desativado…", saída 127.
- Boot do bot com token falso: carrega o catálogo da VPS (fluxos promoavatar, rtex, explicavideo; skill
  refazvideo) e a recuperação da fila; só para no `getMe` 401, como esperado (falta o token real).
- `ia_motor.executar` real pelo Codex: rtex `critico`, eventosextremospub `ajuste_visual` (agente),
  finviral e saudeviral `roteiro_curto_diario` → `OK`. explicavideos `critico_motor` → `codex gpt-6.2-sol` → `OK`.
- `inema-traduz` → tradução pelo Codex.
- `supercronic -test` → crontab válido. Porteiro: com `MOTORES_TIMERS` vazio nada roda; com o grupo ligado, roda.
- `systemd-run` substituto: `--scope` em primeiro plano, serviço destacado com `WorkingDirectory`/`--setenv`.
- Link do vídeo: `http://<ip-tailscale>:8202/…` abre pela tailnet; a 8202 no IP público fica fechada.
- OpenBot, Nod e open-webui seguem de pé (VPS com 11 GB disponíveis).
- Ensaio do clima (eventosextremospub, sem publicar, sem bot, sem avatar, sem git): passou o aviso de teste e parou no
  download do boletim — YouTube "Sign in to confirm you're not a bot" (ver abaixo).

## Comportamentos do container que é bom saber

- **`codex exec -s read-only` não tem sandbox aqui** (o kernel da VPS não deixa o bubblewrap criar
  namespace de usuário). As etapas de texto/visão mandam o conteúdo anexado e não precisam rodar
  comando, então funcionam: o Codex só fica sem ferramentas nelas. As etapas de agente usam
  `danger-full-access` e rodam normalmente; o isolamento é o próprio container.
- **Chromium com janela precisa de `~/.config` do usuário** (a imagem cria; sem isso morre com SIGTRAP).
- **`HEYGEN_CHROME`** fixa um Chrome só (1248) para o perfil do HeyGen, para bot (Playwright 1.57)
  e rtex (1.64) não abrirem o perfil com versões diferentes.

## O que falta para a VPS rodar vídeos (03/12/2026)

Decisões do Nei (02/12): a VPS6 é um **sistema independente** (nada muda na spark; não há "virada"),
o avatar sai **só pela API do HeyGen, engine `avatar_iii`**, a transcrição vai para o **Groq
`whisper-large-v3-turbo`**, e Metricool/Blotato ficam para depois.

| Trava | Estado | O que destrava |
|---|---|---|
| Bot | ✅ @inemaccvps6bot no ar; entrega no chat do Nei testada | — |
| Avatar do HeyGen | ❌ carteira da API do HeyGen com **US$ 0,02**; OAuth da CLI `heygen` (créditos da assinatura) vencido, e a CLI não está na VPS | recarregar a carteira **ou** `heygen auth login --oauth` (com `HEYGEN_NO_BROWSER=1` a CLI imprime o link) numa CLI x86 na VPS |
| Voz sem GPU | ✅ `inema-voz`: ElevenLabs (clone do Nei), Edge, Kokoro (CPU); Fish sem chave na VPS | — |
| Vídeo **sem** HeyGen (ensaio) | ✅ `HEYGEN_VIA=imagem`: imagem parada + voz do `inema-voz` no lugar do avatar (`AVATAR_IMAGEM_VOZ` escolhe o motor); testado em 03/12 no rtex, explicavideo e promoavatar | o padrão segue `api` |
| Transcrição sem GPU | ✅ `inema-whisper-groq` na 7871 (Groq turbo) para rtex/r7ex/cardshorts; explicavideos e refazvideo pela mesma porta (`EXPLICA_TRANSCRITOR=residente`, 07/12). Whisper local em CPU descartado (memória) | — |
| inemavox no refazvideo | ✅ `baixar-vps.py` e `transcrever-vps.py` montados sobre `inemavox/baixar_v1.py` e `transcrever_v1.py` (mesma linha de comando; yt-dlp e 7871), testados em 07/12 | — |
| Download do YouTube (refazvideo, boletim do clima) | ❌ "not a bot" em todos os clientes do yt-dlp (default, tv_simply, web_safari, mweb, android_vr — 03/12) | cookies de uma conta logada na VPS |
| yt-pub-x3 | ✅ no container desde 04/12: hub + painel na 8090 (Tailscale, usuário `x3`, senha no `.env`), banco próprio e vazio, **sem canal e em simulação** (`X3_PUBLICAR=0`). O x3 da spark não muda | publicar de verdade: escolher os canais da VPS (saem da fila da spark, senão dois hubs publicam no mesmo canal), pôr `canais/<canal>.yaml` + login pelo painel e `X3_PUBLICAR=1` |
| Metricool / Blotato | ⏸ depois | — |

## O que ainda não funciona na VPS (e por quê)

- **Sem GPU:** Whisper large-v3, voz local (chatterbox), o inemaimg/flux e o inemavox não rodam
  aqui. Cada um tem substituto na caixa: transcrição = Groq turbo na 7871 (Whisper local em CPU foi
  avaliado e descartado em 07/12/2026: memória demais para a VPS), voz = `inema-voz`, imagens = Codex
  `image_gen`, inemavox = `baixar-vps.py` + `transcrever-vps.py`.
- **YouTube bloqueia a VPS6** ("Sign in to confirm you're not a bot", 429 — LIMITES 04/11): afeta
  o download da referência no refazvideo e a coleta de alguns motores.
- **yt-pub-x3 da VPS (04/12/2026)**: o `sincronizar.sh` leva só o código; `data/`, `entrada/`,
  `canais/*.yaml`, `.env` e logins ficam fora, para a fila da spark nunca ir para a VPS. Sem
  `canais/<canal>.yaml` o bot entrega como antes (`resolverEntradaX3` só usa o x3 quando o canal
  existe). Painel: `tailscale serve --bg --tcp 8090 tcp://localhost:8090` no host, e abrir pelo **nome
  curto** da máquina na tailnet (`http://<nome>:8090`, o mesmo de `X3_PAINEL_HOST`): o x3 recusa o
  IP e o nome completo `.ts.net` ("host recusado"). `X3_PAINEL_REDES=172.16.0.0/12` porque a
  conexão chega pelo gateway do Docker. Os avisos no Telegram (`avisos.py`) não sobem aqui.
- **Metricool (MCP)**: as etapas `metricool_*` do eventos precisam do conector no `~/.codex/config.toml`
  (login do Nei).
- **HeyGen estúdio:** o perfil copiado da spark em 04/11 derruba o Chromium (SIGTRAP), dentro e fora
  do Docker; perfil novo abre normal. Falta o Nei logar o HeyGen num perfil novo na VPS (tela `:99`).
  Até lá as fases de estúdio (promoavatar `estudio`, avatar do explicavideo/rtex/eventos) param ali.
- **Comando à mão** (`docker compose exec motores …`) não carrega o ambiente do bot: rode
  `. ~/.local/state/inema-motores/ambiente.sh` antes, senão o crítico do rtex cai no `claude` desativado.
- **Ensaio sem HeyGen:** `docker compose exec -e HEYGEN_VIA=imagem -e AVATAR_IMAGEM_VOZ=edge motores …`
  (elevenlabs | edge | kokoro | fish) — vale para explicavideos `bot/avatar.sh` e `rtex.py fazer`.
- **Telethon**: nunca copiar a sessão da spark (AUTH_KEY_DUPLICATED derruba as duas).
