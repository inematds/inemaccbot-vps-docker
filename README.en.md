# inemaccbot-vps-docker — inemaccbot + video engines in a Docker container on the VPS, via Claude or Codex

[Português](README.md) · [Español](README.es.md)

This is the **VPS package** (Nei, 12/07/2026: "an inemaccbot in a separate project for docker"). There
is still only one bot, in the [`inemaccbot`](https://github.com/inematds/inemaccbot) repo: this repo provides the Docker
box, the VPS catalogs and the **replacements** for what the VPS lacks (GPU, inemavox, inemaimg), mounted
on top of the engines without changing their repos. It lives next to the bot: `<projetos>/inemaccbot-vps-docker` and
`<projetos>/inemaccbot`.

Nei's request (12/02/2026): run **inemaccbot** with **promoavatar**, **explicavideos**,
**refazvideo**, **rtex**, **radar-viral** and **eventosextremos** in a Docker container on a VPS, **using
Codex for everything**. On 12/07/2026 **r7ex** was added, and the box default became **avatar via
HeyGen subscription credits** and **images via Codex `image_gen`**. In 1.1.0 (12/07/2026) the box
gained the **`CAIXA_MOTOR=claude|codex`** switch: a single repo, with the "brain" chosen per box
(see [Box engine](#box-engine-claude-or-codex)).

📖 Beginner's guide ("Factory in a box", PT/EN/ES): https://inematds.github.io/inemaccbot-vps-docker/guia/

[Installation prompt to copy](PROMPT-INSTALACAO.md)

- **Where:** VPS6 (4 vCPU, 15 GB, no GPU; IP and key in `~/projetos/wifi/VPS.md`, outside this public repo), container `inema-motores`.
- **AI:** `CAIXA_MOTOR=codex` (default: everything via Codex, ChatGPT subscription, `~/.codex` mounted) or `CAIXA_MOTOR=claude` (everything via the subscription's Claude Code, images via Codex).
  There is no Claude in the container: `claude` is a warning that exits with 127 and says which step to change.
- **Code:** the clones live in the projects folder you choose on the host. In the box, they
  are mounted at `/home/inema/projetos` (`INEMA_HOME_CAIXA`), the path the engines expect.

## Create or update via Git clone

Use Git, Python 3 and Docker Compose on the VPS. Run the commands as a regular user
with access to Docker.

### New box

```bash
mkdir -p ~/caixas/video-1
cd ~/caixas/video-1
git clone https://github.com/inematds/inemaccbot-vps-docker.git
cd inemaccbot-vps-docker
./diagnostico.sh
./preparar-clone.sh nova video-1 8202 8090
```

The setup clones the bot (`inemaccbot`, next to this folder) and the public engines, generates the catalogs and creates both `.env` files.
The Codex login, keys and profiles for this installation live in
`~/caixas/video-1/.inema-home`. The setup command does not start the box.

Review the CPU and RAM limits in the Docker `.env`. If you are going to enable Telegram,
set your own token and the allowed chats in the bot's `.env`. Then:

```bash
docker compose config --quiet
docker compose build
docker compose run --rm --no-deps --entrypoint codex motores login --device-auth
docker compose up -d
./diagnostico.sh
```

The example keeps schedules and publishing turned off. Private repos and Spark-specific
scripts are outside this procedure. For the routines that depend on
them, the diagnostic and the setup show what is present. The `radar-viral`
aggregator must be provided separately to run its delivery routine.

`nova` also enables `compose.nova.yaml` through the `COMPOSE_FILE` line in `.env`. It gives the box what the engines expect from it and what the public repos don't include: a queue that runs one render at a time, the browser built into the image, and video delivery through this box's bot. Sound effects are generated on first startup. A box set up with `sincronizar.sh` doesn't use this file.

### Update a box that is already a clone

```bash
cd ~/caixas/video-1/inemaccbot-vps-docker
git pull --ff-only
git -C ../inemaccbot pull --ff-only
./preparar-clone.sh atualizar
docker compose config --quiet
./ocupado.sh && docker compose up -d --build
./diagnostico.sh
```

`./ocupado.sh` tells you if a video is being processed or if a routine or delivery is in progress. If you recreate the box while it's busy, you'll lose the video. Wait for the `livre` notice.

Use `./preparar-clone.sh atualizar --motores` if you also want to fetch updates
for the engines that are Git clones. Existing `.env` files, logins, volumes and queues
are preserved. If the old installation came from a copy and has no
`.git`, prepare a clone and plan the data migration before replacing the box.

### More than one box on the same machine

Create another clone **in a different projects folder** and choose a name and two ports
that are free on the host. For example, `~/caixas/video-2/inemaccbot` with
`./preparar-clone.sh nova video-2 8203 8091`. Each box gets its own
container, image, volume and login folder. Use one Telegram token per box
and a single active publishing queue per channel.

The ports you choose are host ports. Inside the box, the x3 dashboard stays on 8090
and the videos on 8202. For access via Tailscale, point the forwarding to
the local port of the chosen box.

### Move a box from the old folder (`inemaccbot/deploy/docker`) to this repo

Until 12/07/2026 the package lived in `inemaccbot/deploy/docker`. The Compose project name is the same
(`inema-motores`), so volumes (HeyGen OAuth login, state, queues) stay the same.

```bash
cd ~/projetos && git clone https://github.com/inematds/inemaccbot-vps-docker.git   # ou ./sincronizar.sh da spark
cp inemaccbot/deploy/docker/.env inemaccbot-vps-docker/.env                       # segredos da caixa
# in the copied .env: INEMA_HOME_HOST=<repo owner home> and INEMA_HOME_CAIXA=<the same in-box path
# the old box used>, so nothing moves (./diagnostico.sh warns if missing)
docker exec inema-motores ls ~/.local/state/inema-motores/ >/dev/null      # caixa no ar?
# antes de recriar: nenhum render em voo (bot: /status; ou docker top inema-motores)
cd inemaccbot/deploy/docker && docker compose down
cd ~/projetos/inemaccbot-vps-docker && python3 catalogos-vps.py && docker compose up -d --build
./diagnostico.sh
```

## What's in the box, robot by robot

| Robot | What it does | How to call it |
|---|---|---|
| **Request via Telegram** | | |
| inemaccbot | the bot: receives the request, calls the robot and returns the link | always on (bot token) |
| promoavatar | one sentence → 12 texts for 12 audiences → you approve → reel with avatar | `/promoavatar <frase>` |
| explicavideos | topic → explainer video with avatar (16:9, 9:16 or both) | `/explicavideo <assunto>` |
| rtex | theme → 9:16 reel in N pieces with an opinion question | `/rtex <tema>` |
| r7ex | theme → viral reel in 7 trigger stages | `/r7ex <tema>` |
| refazvideo | reference video → new video in PT with avatar | `/refazvideo <link> <assunto>` |
| **Scheduled (off until `MOTORES_TIMERS`)** | | |
| eventosextremospub | weather: forecast, day, alert, week, world, south, earthquakes | group `clima` |
| radar-viral + finviral, futviral, contaviral, saudeviral, advviral | one video per day per niche (finance, soccer, accounting, health, law) | group `radar` (02h–06h) |
| rtex and r7ex production | finishes the reels requested in the bot | group `producao`, every 5 min |
| **Publishing** | | |
| yt-pub-x3 | single YouTube publishing queue + 8090 dashboard | `X3=1`; simulation until `X3_PUBLICAR=1` and one channel |
| **Support** | | |
| inema-design, yt-pubx, biblioteca-sons | branding, YouTube upload, music and sound effects | used by the robots |

Guides for each one: `https://inematds.github.io/<repo>/guia/`.

## What runs inside

| Component | How it comes in | In the Codex box (default) |
|---|---|---|
| inemaccbot | main process (`node dist/index.js`) | `MOTOR_PADRAO=codex` (runner `codex exec`) |
| promoavatar, rtex, r7ex, explicavideo | bot flows (`/promoavatar`, `/rtex`, `/r7ex`, `/explicavideo`) | agent phases via the bot's engine; `rtex/producao/ia.yaml` and `r7ex/producao/ia.yaml` converted; explicavideos critics with `CRITICO_MOTOR=codex` |
| rtex and r7ex production | timers `rtex-producao` and `r7ex-producao` (group `producao`, every 5 min) | without this group in `MOTORES_TIMERS`, `/rtex` and `/r7ex` stop at the `producao` phase. Production ends at `na_fila`; the channel queue does not run in the container |
| images | `gen-imagem.py` from promoavatar and from the `reel-edita-inema` skill replaced by `gen-imagem-codex.py` (bind-mount) | Codex `image_gen` (subscription); explicavideos, rtex and r7ex already use Codex. The skill ships in `skills/`, and `preparar-clone.sh` installs it when missing. |
| refazvideo | new bot skill (`/refazvideo … \| avatar=sim`, proposed rule: needs Nei's OK) | Codex agent following `refazvideo/AGENTS.md`; without `avatar=sim` it stops at the HeyGen gate |
| eventosextremos | `clima*` timers (supercronic) | `eventosextremospub/auto/ia.yaml` converted |
| radar-viral | `radar-viral` timer + the 5 niches (fin, fut, conta, saúde, adv) | `*/auto/ia.yaml` converted |
| central translator | `inema-traduz` | `INEMA_TRADUCAO_MOTOR=codex` |

The `ia.yaml` conversion is done at boot by `inema-codex-ia` (copy in
`~/.local/state/inema-motores/ia/`, referenced by `INEMA_IA_CONFIG_<REPO>_<PASTA>`): the repos
don't change and spark keeps its own configuration.

## Box engine: Claude or Codex

A single repo, one switch in the box's `.env` (Nei, 12/07/2026: "do it", after comparing with two repos).
The only difference between the two boxes is the "brain"; replacements, sync, x3 and guide are the same.

| | `CAIXA_MOTOR=codex` (default) | `CAIXA_MOTOR=claude` |
|---|---|---|
| Bot (skills and agent phases) | Codex | Claude Code |
| Engine scripts, critics and visual review (`ia.yaml`) | Codex | Claude (`EXECUTOR` level from `modelos.env`), fallback to Codex |
| Translator (`inema-traduz`) and explicavideos critic | Codex | Claude Sonnet 5.5 / Opus 5.5 |
| Image (`image_gen`) and Metricool MCP | Codex | **Codex** |
| `claude` on PATH | warning that fails (`claude-desativado`) | real Claude Code (`claude-real`) |
| Logins | Codex | Claude (token) **and** Codex (images only) |
| Usage limit | Codex account, separate | **the same Claude account as your sessions**: what the box spends comes out of your limit |

How it works: `claude-caixa.sh` takes `/usr/local/bin/claude` and chooses based on `CAIXA_MOTOR`; the
entrypoint generates the engine's `ambiente.sh` and runs `inema-codex-ia --motor <motor>`, which rewrites the
`ia.yaml` files of rtex, r7ex, eventos and the 5 virals (the image and MCP steps always stay on Codex).

Enabling Claude in a box (subscription; never an API key):

```bash
cd ~/projetos/inemaccbot-vps-docker
docker compose build                                                       # imagem com Claude Code + Codex
docker compose run --rm --no-deps --entrypoint claude-real motores setup-token   # abre o link, devolve o token
# no .env da caixa: CAIXA_MOTOR=claude e CLAUDE_CODE_OAUTH_TOKEN=<token>
docker compose up -d && ./diagnostico.sh
```

Two boxes, one of each engine: `./preparar-clone.sh nova video-claude 8203 8091` in its own projects
folder, with `CAIXA_MOTOR=claude` in its `.env`, and the usual box with `codex`. Each one has its own container,
volumes, logins and bot token. Before enabling schedules on the Claude box, test a bot skill,
an `/explicavideo` (critic), the rtex visual review and an eventos script: the writing style changes
along with the engine.

## One box, activation per feature

On the VPS, in `inemaccbot-vps-docker`, run `./diagnostico.sh` before installing or updating. It
shows what exists on disk, whether the private configurations are present and the running services.
The diagnostic does not show credential values, test quotas or call AI providers.

On a new installation, create the Docker `.env` from `env.exemplo` and the bot's
`.env` from `env.bot.exemplo`. Adjust the paths and the chat list. Preserve existing
files on updates. For a VPS with 2 GB and 1 CPU, use, for example, `MOTORES_MEMORIA=1400m`,
`MOTORES_CPUS=1.0` and `MOTORES_SHM=256m`.

If you copy `env.bot.exemplo` by hand, replace `/home/inema` with the same path as `INEMA_HOME_CAIXA`: the bot and the box must see the repos in the same place (`./diagnostico.sh` warns).

The Dockerfile is the same on every VPS. The example starts with the avatar on the subscription route
(`HEYGEN_VIA=creditos`, which only generates after the OAuth login) and with voice, Groq, x3, schedules and
publishing turned off. After editing the Docker `.env`,
apply it with `docker compose up -d`.

| Feature | How to enable |
|---|---|
| Telegram bot | Put a VPS-specific token and the allowed chats in the bot's `.env`. If only that file changed, use `docker compose restart`. |
| Narration | `VOZ_ATIVA=1` and `VOZ_MOTORES=edge` (or the chosen engine). ElevenLabs and Fish need the corresponding key. |
| Kokoro | If you want the pre-downloaded local model (~340 MB), use `KOKORO_PREINSTALADO=1` before `docker compose up -d --build`. If you'd rather download it later, run `docker compose exec -T motores inema-kokoro` and the files go into the state volume. To use the voice, turn on `VOZ_ATIVA` and select `kokoro`. |
| Image and voice | `HEYGEN_VIA=imagem`, `VOZ_ATIVA=1`, `AVATAR_IMAGEM_VOZ=edge` (or `kokoro`) and `AVATAR_IMAGEM` pointing to an image accessible inside the box. |
| HeyGen avatar | Choose Studio, prepaid API or subscription credits. See [how to choose avatar and voice](#heygen-studio-api-or-subscription). |
| Groq transcription | `WHISPER_GROQ=1` and an authorized Groq key in the private configuration. |
| x3 in simulation and dashboard | `X3=1`, `X3_PUBLICAR=0`, dashboard password and network. Remote access via Tailscale is configured on the host. |
| Schedules and real publishing | Leave them empty/off until you identify the destination, authenticate the channels and decide which routines should run. |

Before rebuilding an old box that already uses Kokoro, you can reuse the model from the
current image. Run this while the old container is still up:

```bash
docker compose exec -T motores sh -c '
  destino="$HOME/.local/state/inema-motores/kokoro"
  mkdir -p "$destino"
  cp -n /opt/kokoro/kokoro-v1.0.onnx /opt/kokoro/voices-v1.0.bin "$destino/"'
```

## Planned feature

- **Jarvis-style dashboard:** Docker option with its own login and data from the local installation.
  The first version would be read-only, showing services, queue, jobs and errors. Evaluate
  OpenPCBot v3 as a separate option for those who also want an assistant.

## HeyGen: Studio, API or subscription

| Option | `HEYGEN_VIA` | How it works |
|---|---|---|
| **Studio** | `estudio` | Opens the Studio in the VPS Chromium with its own already-authenticated profile. Uses the avatar and voice from the saved template. Status and download use the read API. |
| **Prepaid API** | `api` | Submits the video with an API key and uses the separate API wallet. Selects avatar and voice by ID. |
| **Subscription** | `creditos` | The official CLI uses OAuth to create, query and download. Generation uses the plan credits of the account you authenticated. Selects avatar and voice by ID. |

**Box default: `creditos`** (Nei, 12/07/2026). It applies to every engine with an avatar, because
they all go through the same replacement (`heygen-api.mjs`, mounted over the studio one):

| Engine | Where the avatar goes through |
|---|---|
| explicavideo, refazvideo, eventosextremos, finviral, saudeviral, advviral, futviral, contaviral | `explicavideos/engine/heygen-studio.mjs` |
| rtex | `rtex/heygen/heygen-studio.mjs` |
| r7ex | `r7ex/heygen/heygen-studio.mjs` |
| promoavatar | bot task `heygen.gerar-creditos`: without `\| api`, `\| estudio` or `\| navega`, the credits route is used (`AVATAR_ROTA_PADRAO=creditos`) |

Prepaid API and Studio remain available as options by changing `HEYGEN_VIA` in `.env`.
`HEYGEN_VIA=imagem` remains the photo-with-narration option without HeyGen, and `desativado`
turns the avatar off. There is no HeyGen MCP route in Docker: the MCP is used by an agent in a
conversation, and the engines call the CLI directly.

### Choose or create the avatar and voice

1. Open **Avatar → Avatars** in HeyGen. Choose a ready-made avatar or create a **Digital Twin**
   from a recording of yourself. Also submit the consent video HeyGen asks for.
   For someone else, use their footage and consent.
   [Digital Twin guide](https://help.heygen.com/en/articles/12089286-create-your-first-digital-twin-video-avatar-with-avatar-iv)
   · [Consent video](https://help.heygen.com/en/articles/12092609-recording-your-consent-video)
2. In **Avatar → Voices**, choose and listen to a voice from the library or use the option to clone
   your voice, depending on your plan. Listen to a sentence with names from your script in the desired language and
   accent. You can mark this voice as the avatar's main voice.
   [Voices guide](https://help.heygen.com/en/articles/9834925-how-to-get-started-with-voices)
3. In the **Studio**, save a template with the chosen look and voice and use the name
   expected by the engine that will generate the video, for example `TEMPLATE-AVATAR16`.
   To operate the Studio on the VPS, log in to Chromium in a private graphical environment
   using the same profile directory the engine receives in `--perfil`.
   On the **API** and **Subscription** routes, put the look ID and the voice ID in the
   Docker `.env`:
   ```dotenv
   HEYGEN_AVATAR_ID=
   HEYGEN_VOICE_ID=
   HEYGEN_ENGINE=avatar_iii
   ```
   Check that the look is compatible with the selected engine. In the `/promoavatar` flow,
   looks and voices can be set per target in the project's `flow.json`.

### Where to get the key and look up IDs without generating a video

In HeyGen, open [**Developers → API keys**](https://app.heygen.com/settings/api) in the account or workspace that contains
the avatar. Create a key and store it in `HEYGEN_API_KEY` in Docker's private `.env`.
To query catalogs, status or download an existing video, use a read-only
key. Generation via the prepaid API requires video-creation permission.
[API keys and billing](https://help.heygen.com/en/articles/10060327-heygen-api-pricing-credits-explained)

These `GET` queries retrieve existing data and do not trigger a generation:

| Query | What to use |
|---|---|
| `GET /v3/avatars/looks` | The `id` of the chosen look goes into `HEYGEN_AVATAR_ID`. |
| `GET /v3/voices` | The `voice_id` of the chosen voice goes into `HEYGEN_VOICE_ID`. |
| `GET /v3/videos/{id}` | Returns the video status. When ready, `video_url` points to the file. |

Read example, with a key already loaded in the environment. The header goes
through `curl`'s input, without putting the key value in the process arguments:
```bash
for recurso in avatars/looks voices; do
  printf 'header = "X-Api-Key: %s"\n' "$HEYGEN_API_KEY" |
    curl --fail --silent --show-error --config - "https://api.heygen.com/v3/$recurso"
done
```

[HeyGen API reference](https://github.com/heygen-com/heygen-stack/blob/main/references/api-reference.md)

### Sign in with the subscription (plan credits)

On this route, the avatar is generated with **your HeyGen plan credits**, without the prepaid
API wallet. You do the login yourself, once per VPS, with your account. The password stays
in your browser and never passes through the VPS.

**Before you start**
- The official CLI README mentions a **Pro or Max plan**, but the **Creator** plan also
  works: we tested it and the OAuth login used the Creator subscription credits.
- The Docker image must already be built with the `heygen` CLI (`docker compose build`).

**1. Request the code on the VPS**
```bash
cd ~/projetos/inemaccbot-vps-docker
docker compose run --rm --no-deps --entrypoint env motores \
  -u HEYGEN_API_KEY heygen auth login --device
```
The terminal shows a **link** and a **one-time code** and waits. Don't close it.

**2. Authorize in your browser**
Open the link on your computer or phone, sign in to the HeyGen account that has the plan and enter the
code. Once you confirm, the VPS terminal reports that the login succeeded.

**3. Check**
```bash
docker compose run --rm --no-deps --entrypoint env motores \
  -u HEYGEN_API_KEY heygen auth status
```
It must show **OAuth** and your account. The login is saved in the `heygen_oauth` volume and
remains valid when the container restarts.

**4. Check the route**
The box already ships with `creditos`. In the Docker `.env`, fill in the IDs:
```dotenv
HEYGEN_VIA=creditos
HEYGEN_AVATAR_ID=<id do seu look>
HEYGEN_VOICE_ID=<id da sua voz>
HEYGEN_ENGINE=avatar_iii
```
Then run `docker compose up -d`. In `/promoavatar` the `| creditos` is optional: with no route requested, the box
uses the credits route (`AVATAR_ROTA_PADRAO=creditos`).

**Caveats**
- If `HEYGEN_API_KEY` exists in the environment, it always wins over OAuth. That's why the command
  uses `env -u HEYGEN_API_KEY`.
- The login file stores only one credential: signing in via OAuth erases the API key
  saved in the CLI.
- Code login does not work in non-interactive mode (CI, `HEYGEN_NONINTERACTIVE`).
  You need to be at the terminal.
- If the login expires, the flow warns and stops. It does not fall back to the prepaid key. Just
  repeat step 1.
- Each video spends plan credits: check your balance in HeyGen first.

Reference: [Official CLI authentication](https://github.com/heygen-com/heygen-cli#authenticate)

## How much it costs

The guide and the kit are free. You pay for the rented server and the Codex subscription (and Claude's, if you choose that engine). The avatar uses credits from your HeyGen plan. You're only charged per use if you turn on paid APIs. Check the prices on the official sites.

- **🧠 AI:** Installs with you, writes scripts, reviews, translates and creates images. It uses the limit of your Codex or Claude plan. The images always come from Codex.
- **⚙️ Software, no AI:** Docker, the bot, the schedules and the video assembly run on the server without using AI. The local Kokoro voice is also free.
- **🔌 External service:** HeyGen uses plan credits or API balance. Groq, ElevenLabs and Fish ask for a key and may charge. The Edge voice is free.

## What’s in the kit

This kit helps you set up a Docker box on your server with inemaccbot and the video robots. It uses your Claude or Codex subscription and runs even when your computer is off. Here’s what you get:

**The main components**

- **[Setup prompt (in Portuguese)](PROMPT-INSTALACAO.md)**: guides your AI to show you the plan, wait for your go-ahead, install or update the box, and test one AI step in each robot.
- **[Box setup script](preparar-clone.sh)**: downloads the bot and the publicly available engines and creates configuration files from templates without starting the box.
- **[Box build recipe](Dockerfile)**: installs the tools the robots use inside the box, including the browser, video editor, voice tools, Codex, and Claude Code.
- **[Docker Compose configuration](compose.yaml)**: brings the components together, configures folders and credentials, sets server memory and CPU limits, and lets you start the box using compose.yaml, with compose.nova.yaml providing additional settings for a fresh install.
- **[Claude or Codex switch](codex-ia.py)**: routes the robots' writing and review steps through the AI you choose and keeps image generation on Codex.
- **[Avatar with or without HeyGen](heygen-api.mjs)**: requests the video from HeyGen through a subscription, the API, or the browser, or uses a still image with narration.
- **[Voice and transcription without a GPU](voz.py)**: converts text to speech and transcribes speech with timestamps. Groq, ElevenLabs, and Fish each require their own API key.
- **[Images from Codex](gen-imagem-codex.py)**: generates images through your Codex subscription and crops them to the exact dimensions each robot requests.
- **[Robot schedules](crontab)**: stores the schedules for weather videos, viral radar, and reel production. The schedules stay off until you turn on a group.

**What else is included**

- **[Box status check](diagnostico.sh)**: shows what's installed, running, or missing without revealing passwords. A separate command tells you if a video is in progress.
- **[Telegram delivery](enviar-bot.mjs)**: sends the finished file through your bot. For a large video, it sends a smaller copy or tells you where to find the file if the copy still exceeds the upload limit.
- **[Stacked reel skill](skills/reel-edita-inema)**: teaches the AI to build a vertical reel in three sections, with the hook at the top, the avatar in the middle, and the explanation at the bottom.

## The process, start to finish

1. 🧠 **Diagnose and sync**: on the VPS, run `./diagnostico.sh` if the code is already
   there. On the source machine, `./sincronizar.sh` shows; `--aplicar` copies the code and
   generates `fluxos.vps.json`/`skills.vps.json`. If you prepared the repos directly on the VPS, run
   `python3 catalogos-vps.py` in this folder before bringing Compose up.
2. 🧠 **Token** (once): new bot in @BotFather → `BOT_TOKEN=` in
   `~/projetos/inemaccbot/.env` on the VPS (template: `env.bot.exemplo`). Never the spark
   bot's token.
3. ⚙️ **Bring up** (on the VPS, folder `inemaccbot-vps-docker`): create the `.env` files from the examples on
   new installations, choose the engine (`CAIXA_MOTOR=codex` or `claude`; with `claude`, first get the token from the
   "Box engine" step) and run `docker compose up -d --build`. The entrypoint
   starts Xvfb `:99`, checks the engine logins, converts the `ia.yaml` files for the engine, runs `npm ci`/x86 build when
   the code changed, starts supercronic and runs the bot. Without a token, it stays up with only the timers.
4. 🧠 **HeyGen login via subscription** (once per VPS): the box ships with `HEYGEN_VIA=creditos`. Without this
   step, every avatar video stops at "o modo creditos exige login OAuth". In an interactive terminal, in the
   `inemaccbot-vps-docker` folder: `docker compose run --rm --no-deps --entrypoint env motores -u HEYGEN_API_KEY heygen auth login --device`,
   then the same with `heygen auth status`; the avatar and voice IDs in `.env` and `docker compose up -d`. The CLI only
   exists inside the image.
   Step by step in [Sign in with the subscription](#sign-in-with-the-subscription-plan-credits).
5. 🧠 **Pair**: check `ALLOWED_CHAT_IDS` in the bot's `.env` and test `/ping` in the authorized chat.
6. 🧠 **Enable schedules**: when you're going to use a routine, set its group in `MOTORES_TIMERS`
   in the Docker `.env` and apply with `docker compose up -d`. `/rtex` and `/r7ex` need the
   `producao` group; before enabling it, check that the VPS's `rtex/producao/estado.json` and `r7ex/producao/estado.json`
   don't carry edits from another machine (`sincronizar.sh` no longer copies these files). Check whether the routine or channel
   is already served by another box to avoid duplicate deliveries.
7. ⚙️ **Run**: the bot handles requests; supercronic fires the timers on spark's schedule
   (crontab in the America/Sao_Paulo time zone); `inema-timer` logs to `inemaccbot/state/timers/<nome>.log`.
8. 🧠 **Monitor**: `docker compose logs -f`, `state/timers/*.log`, `docker stats inema-motores`.
9. 🧠 **Enable the yt-pub-x3 dashboard** (once): password, networks and machine name in this folder's `.env`,
   logins folder on the host, `docker compose up -d --build` and `tailscale serve --bg --tcp 8090 tcp://localhost:8090`.
   Step by step in [yt-pub-x3 in the container](#yt-pub-x3-in-the-container-dashboard-channels-and-login).
10. 🧠 **Open the dashboard from outside**: `http://<nome-curto-da-vps>:8090` on a device on the same tailnet, user `x3`.
11. 🧠 **Set up a channel**: `canais/<canal>.yaml` + OAuth client `.env` + authenticate via the dashboard
    (the browser is yours; the VPS doesn't need a screen) + `login testar` + `ativo: true`.
12. 🧠 **Publish for real**: `X3_PUBLICAR=1` in this folder's `.env` and `docker compose up -d`. Before that
    everything is a simulation.
13. ⚙️ **Update the x3 code**: `sincronizar.sh --aplicar` on the source machine + `docker compose restart`
    on the VPS. It only carries code; the VPS's channels, queue and logins stay as they are.

## yt-pub-x3 in the container: dashboard, channels and login

yt-pub-x3 is the engines' publishing queue. Here it runs inside `inema-motores`, with its own
database (`yt-pub-x3/data/x3.db` on the host): the hub (`hub.py`) and dashboard (`dashboard/server.py 8090 --rede`)
are started by the entrypoint. It starts **empty** (no channels) and in **simulation** (`X3_PUBLICAR=0`): nothing goes
to YouTube and the bot delivers as before, because `resolverEntradaX3` only uses x3 when
`canais/<canal>.yaml` exists.

> **One channel, one x3.** If you already have another yt-pub-x3 (at home, on another machine) publishing to a channel,
> turn the channel off there (`ativo: false`) **before** turning it on here. Two hubs on the same channel publish twice.
> `sincronizar.sh` never carries `data/`, `entrada/`, `canais/*.yaml`, `.env` or logins: the source
> machine's queue does not come to the VPS.

### 1. Enable the dashboard on your VPS (once)

On the VPS host, folder `inemaccbot-vps-docker`:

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

Why each value:
- `X3_PAINEL_SENHA`: 16 characters or more, otherwise the dashboard doesn't start (the log warns). The user is always `x3`.
- `X3_PAINEL_REDES=172.16.0.0/12`: the connection reaches the container through the Docker gateway, not the tailnet IP.
- `X3_PAINEL_HOST`: becomes the container's machine name. x3 only accepts the dashboard opened via this name.
- Never open 8090 on the public IP or in the firewall: the dashboard is plain HTTP, unencrypted. Tailscale does the encryption.

### 2. Access from outside

1. Install Tailscale on your computer or phone and sign in to the **same** account (tailnet) as the VPS.
2. Open `http://<nome-curto-da-vps>:8090`. User `x3`, password from `.env`.
3. Use the **short name**. Via the tailnet IP or the full `….ts.net` name, x3 responds
   `{"erro": "host recusado"}`. If the short name doesn't open, enable MagicDNS in the Tailscale admin panel.

View the password (from your machine, with the key that logs into the VPS):

```bash
ssh -i ~/.ssh/<chave> root@<ip-da-vps> \
  grep X3_PAINEL_SENHA ~/projetos/inemaccbot-vps-docker/.env
```

Change the password: edit the line in `.env` and run `docker compose up -d`.

Check without a browser: `curl -u x3:<senha> http://<nome-curto-da-vps>:8090/api/estado` → JSON with
`"publicando": false` (simulation). Without a password: 401.

### 3. Update the x3 code

On the source machine: `./sincronizar.sh` (preview) and `--aplicar`. On the VPS:
`docker compose restart`. The restart also restarts the bot, which finishes what is running before exiting
(up to 110 s). The VPS's channels, queue and logins don't change. x3 tests: `docker compose exec motores
bash -c 'cd ~/projetos/yt-pub-x3 && python3 -m unittest tests/test_x3.py'`.

### 4. Set up a channel

Everything inside the container: `docker compose exec motores bash`, then `cd ~/projetos/yt-pub-x3`.

1. **Channel file**: `cp canais/_exemplo.yaml canais/<canal>.yaml` (name in the `livesN` pattern, the same
   one the bot uses as destination) and adjust:
   - `destino_id`: the YouTube channel id (`UC…`, at youtube.com/account_advanced). Without it the login
     isn't accepted: it's how x3 checks that you signed in to the right account.
   - `destino_nome`, `url`, `youtube.horarios` (one video per time slot), `youtube.privacy`.
   - `config_dir: /home/inema/.config/yt-pub-x3/youtube/<canal>`. It must be exactly this folder,
     otherwise the dashboard refuses Authenticate ("ainda lê o login da pasta antiga").
   - `rs.provedor: ''` if the channel doesn't schedule on social networks (Metricool comes later).
   - `ativo: false` for now.
2. **Google OAuth client** (once per Google Cloud project): enable the YouTube Data API v3 and create
   an OAuth credential of type "Web application" with the redirect URI
   `http://localhost:8090/api/auth/callback`. If the OAuth app is "in testing", add the channel account
   as a test user.
3. **Login folder**:
   ```bash
   install -d -m 700 ~/.config/yt-pub-x3/youtube/<canal>
   cat > ~/.config/yt-pub-x3/youtube/<canal>/.env <<EOF
   CLIENT_ID=<client id>
   CLIENT_SECRET=<client secret>
   GOOGLE_EMAIL=<conta do canal, opcional: o Google já abre nela>
   EOF
   chmod 600 ~/.config/yt-pub-x3/youtube/<canal>/.env
   ```
4. **Authenticate** (section 5).
5. **Test**: `./yt-pub-x3 login testar <canal>` → `<canal> próprio ok: …`.
6. **Turn on**: `ativo: true` in the YAML. The hub rereads channels on its own. In simulation the dashboard shows what
   would go out and at what time, without publishing.
7. **Publish for real**: `X3_PUBLICAR=1` in this folder's `.env` and `docker compose up -d`. This applies to
   all active channels on the VPS's x3.

**Warning:** from step 1 on, the bot delivers this channel's videos into `entrada/<canal>/`, and x3
becomes the publisher. With `ativo: false` or in simulation they **wait** (they aren't lost: in simulation the
delivery stays "waiting" and goes out when `X3_PUBLICAR=1` is turned on). So only create the YAML when you're going to do
steps 2 to 7 right after.

Dry run done on 12/04/2026 on VPS6 with a fake channel (`lives99`, deleted afterwards): `login testar` →
"faltam arquivos do login"; via the tailnet, the dashboard listed the channel, **Authenticate** returned the Google URL with
the `localhost:8090/api/auth/callback` return, and an invalid pasted address gave "pedido de login vencido ou
desconhecido" (not 403). The real login with a Google account has not been done yet.

### 5. Authenticate YouTube without a graphical environment on the VPS

The VPS doesn't open any browser: the browser is **yours**. Google only returns to
`http://localhost:8090/…`, which on your device is not the VPS, so the last step is copy and paste:

1. In the dashboard (`http://<nome-curto-da-vps>:8090`), open the channel → **YouTube login** row → **Authenticate**.
2. A new tab opens Google. Sign in with the account that **owns the channel** and allow access.
3. Google redirects to `http://localhost:8090/api/auth/callback?state=…&code=…` and the page errors out
   ("unable to connect"). This is expected.
4. Copy the **entire address** from the browser bar, go back to the dashboard tab, paste it into the box that appeared
   and click **Send**.
5. x3 exchanges the code, checks that the account matches `destino_id` and writes `credentials.enc` to the channel folder.
   Response: "Login renovado". A wrong account writes nothing.

Details:
- The request is valid for **15 minutes and once**. If it expired: click Authenticate again.
- If the device where you opened Google has another x3 on port 8090 (your home machine, for
  example), the return page opens that dashboard and says "pedido desconhecido". No harm done: the code was not
  used. Copy the address from the bar and paste it into the VPS dashboard all the same.
- After that the hub tests the login every 6 h. If it expires, the dashboard marks it **Expired** and you just repeat this section.

## Commands

```bash
ssh -i ~/.ssh/<chave> root@<ip-da-vps6>        # ver wifi/VPS.md
cd ~/projetos/inemaccbot-vps-docker
docker compose ps                     # Up?
docker compose logs -f                # boot + bot
docker compose restart                # depois de mudar .env/token
docker compose exec motores bash      # entrar (usuário inema)
docker compose exec motores codex login status
```

## Tests done on 12/02/2026 (VPS6)

- Container `Up`, `restart: unless-stopped`, `mem_limit 8g`, `cpus 3`; comes back on its own after `docker restart`.
- `codex exec` inside the container → `OK` (inematds account). With tools
  (`-s danger-full-access`, the mode of the bot's agents and of the `agente` steps): ran `ffmpeg -version`
  and wrote a file in `state/`.
- `claude --version` → "claude desativado…", exit 127.
- Bot boot with a fake token: loads the VPS catalog (promoavatar, rtex, explicavideo flows; refazvideo
  skill) and the queue recovery; only stops at `getMe` 401, as expected (the real token is missing).
- Real `ia_motor.executar` via Codex: rtex `critico`, eventosextremospub `ajuste_visual` (agent),
  finviral and saudeviral `roteiro_curto_diario` → `OK`. explicavideos `critico_motor` → `codex gpt-6.2-sol` → `OK`.
- `inema-traduz` → translation via Codex.
- `supercronic -test` → valid crontab. Gatekeeper: with `MOTORES_TIMERS` empty nothing runs; with the group enabled, it runs.
- `systemd-run` replacement: foreground `--scope`, detached service with `WorkingDirectory`/`--setenv`.
- Video link: `http://<ip-tailscale>:8202/…` opens via the tailnet; 8202 on the public IP stays closed.
- OpenBot, Nod and open-webui remain up (VPS with 11 GB available).
- Weather dry run (eventosextremospub, no publishing, no bot, no avatar, no git): passed the test warning and stopped at
  the bulletin download — YouTube "Sign in to confirm you're not a bot" (see below).

## Container behaviors worth knowing

- **`codex exec -s read-only` has no sandbox here** (the VPS kernel doesn't let bubblewrap create
  a user namespace). The text/vision steps send the content attached and don't need to run
  commands, so they work: Codex just has no tools in them. The agent steps use
  `danger-full-access` and run normally; the isolation is the container itself.
- **Windowed Chromium needs the user's `~/.config`** (the image creates it; without it, it dies with SIGTRAP).
- **`HEYGEN_CHROME`** pins a single Chrome (1248) for the HeyGen profile, so that the bot (Playwright 1.57)
  and rtex (1.64) don't open the profile with different versions.

## What's missing for the VPS to run videos (12/03/2026)

Nei's decisions (12/02): VPS6 is an **independent system** (nothing changes on spark; there is no "switchover"),
the avatar goes out **only via the HeyGen API, engine `avatar_iii`**, transcription goes to **Groq
`whisper-large-v3-turbo`**, and Metricool/Blotato come later.

| Blocker | Status | What unblocks it |
|---|---|---|
| Bot | ✅ @inemaccvps6bot live; delivery to Nei's chat tested | — |
| HeyGen avatar | ❌ HeyGen API wallet with **US$ 0.02**; OAuth for the `heygen` CLI (subscription credits) expired, and the CLI isn't on the VPS | top up the wallet **or** `heygen auth login --oauth` (with `HEYGEN_NO_BROWSER=1` the CLI prints the link) with an x86 CLI on the VPS |
| Voice without GPU | ✅ `inema-voz`: ElevenLabs (Nei's clone), Edge, Kokoro (CPU); Fish has no key on the VPS | — |
| Video **without** HeyGen (dry run) | ✅ `HEYGEN_VIA=imagem`: still image + `inema-voz` voice instead of the avatar (`AVATAR_IMAGEM_VOZ` picks the engine); tested on 12/03 in rtex, explicavideo and promoavatar | the default stays `api` |
| Transcription without GPU | ✅ `inema-whisper-groq` on 7871 (Groq turbo) for rtex/r7ex/cardshorts; explicavideos and refazvideo through the same port (`EXPLICA_TRANSCRITOR=residente`, 12/07). Local CPU Whisper discarded (memory) | — |
| inemavox in refazvideo | ✅ `baixar-vps.py` and `transcrever-vps.py` mounted over `inemavox/baixar_v1.py` and `transcrever_v1.py` (same command line; yt-dlp and 7871), tested on 12/07 | — |
| YouTube download (refazvideo, weather bulletin) | ❌ "not a bot" on every yt-dlp client (default, tv_simply, web_safari, mweb, android_vr — 12/03) | cookies from a logged-in account on the VPS |
| yt-pub-x3 | ✅ in the container since 12/04: hub + dashboard on 8090 (Tailscale, user `x3`, password in `.env`), its own empty database, **no channel and in simulation** (`X3_PUBLICAR=0`). spark's x3 is unchanged | to publish for real: choose the VPS channels (they leave spark's queue, otherwise two hubs publish to the same channel), add `canais/<canal>.yaml` + login via the dashboard and `X3_PUBLICAR=1` |
| Metricool / Blotato | ⏸ later | — |

## What still doesn't work on the VPS (and why)

- **No GPU:** Whisper large-v3, local voice (chatterbox), inemaimg/flux and inemavox don't run
  here. Each one has a replacement in the box: transcription = Groq turbo on 7871 (local CPU Whisper was
  evaluated and discarded on 12/07/2026: too much memory for the VPS), voice = `inema-voz`, images = Codex
  `image_gen`, inemavox = `baixar-vps.py` + `transcrever-vps.py`.
- **YouTube blocks VPS6** ("Sign in to confirm you're not a bot", 429 — LIMITES 11/04): affects
  the reference download in refazvideo and data collection for some engines.
- **The VPS's yt-pub-x3 (12/04/2026)**: `sincronizar.sh` only carries code; `data/`, `entrada/`,
  `canais/*.yaml`, `.env` and logins stay out, so spark's queue never goes to the VPS. Without
  `canais/<canal>.yaml` the bot delivers as before (`resolverEntradaX3` only uses x3 when the channel
  exists). Dashboard: `tailscale serve --bg --tcp 8090 tcp://localhost:8090` on the host, and open it via the machine's **short
  name** on the tailnet (`http://<nome>:8090`, the same as `X3_PAINEL_HOST`): x3 rejects the
  IP and the full `.ts.net` name ("host recusado"). `X3_PAINEL_REDES=172.16.0.0/12` because the
  connection arrives via the Docker gateway. The Telegram notices (`avisos.py`) don't run here.
- **Metricool (MCP)**: the eventos `metricool_*` steps need the connector in `~/.codex/config.toml`
  (Nei's login).
- **HeyGen studio:** the profile copied from spark on 11/04 crashes Chromium (SIGTRAP), inside and outside
  Docker; a new profile opens normally. Nei still needs to log in to HeyGen in a new profile on the VPS (display `:99`).
  Until then the studio phases (promoavatar `estudio`, explicavideo/rtex/eventos avatar) stop there.
- **Manual commands** (`docker compose exec motores …`) don't load the bot's environment: run
  `. ~/.local/state/inema-motores/ambiente.sh` first, otherwise the rtex critic falls back to the disabled `claude`.
- **Dry run without HeyGen:** `docker compose exec -e HEYGEN_VIA=imagem -e AVATAR_IMAGEM_VOZ=edge motores …`
  (elevenlabs | edge | kokoro | fish) — works for explicavideos `bot/avatar.sh` and `rtex.py fazer`.
- **Telethon**: never copy the spark session (AUTH_KEY_DUPLICATED takes both down).
