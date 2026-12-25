# inemaccbot-vps-docker — inemaccbot + motores de video en un Docker en la VPS, con Claude o con Codex

[Português](README.md) · [English](README.en.md)

Este es el **paquete de la VPS** (Nei, 07/12/2026: "un inemaccbot en un proyecto separado para el docker"). El bot
sigue siendo uno solo, en el repo [`inemaccbot`](https://github.com/inematds/inemaccbot): este repo trae la caja
Docker, los catálogos de la VPS y los **sustitutos** de lo que la VPS no tiene (GPU, inemavox, inemaimg), montados
encima de los motores sin cambiar sus repos. Vive al lado del bot: `<projetos>/inemaccbot-vps-docker` y
`<projetos>/inemaccbot`.

Pedido de Nei (02/12/2026): ejecutar el **inemaccbot** con **promoavatar**, **explicavideos**,
**refazvideo**, **rtex**, **radar-viral** y **eventosextremos** en un Docker en una VPS, **usando
Codex para todo**. El 07/12/2026 entró el **r7ex**, y el estándar de la caja pasó a ser **avatar con los
créditos de la suscripción HeyGen** e **imágenes con Codex `image_gen`**. En la 1.1.0 (07/12/2026) la caja
ganó la clave **`CAIXA_MOTOR=claude|codex`**: un solo repo, con el "cerebro" elegido por caja
(ver [Motor de la caja](#motor-de-la-caja-claude-o-codex)).

📖 Guía para principiantes ("Fábrica en una caja", PT/EN/ES): https://inematds.github.io/inemaccbot-vps-docker/guia/

[Prompt de instalación para copiar](PROMPT-INSTALACAO.md)

- **Dónde:** VPS6 (4 vCPU, 15 GB, sin GPU; IP y clave en `~/projetos/wifi/VPS.md`, fuera de este repo público), contenedor `inema-motores`.
- **IA:** `CAIXA_MOTOR=codex` (predeterminado: todo con Codex, suscripción ChatGPT, `~/.codex` montado) o `CAIXA_MOTOR=claude` (todo con Claude Code de la suscripción, imagen con Codex).
  No hay Claude en el contenedor: `claude` es un aviso que sale con 127 e indica qué paso cambiar.
- **Código:** los clones quedan en la carpeta de proyectos que elijas en el host. En la caja, se
  montan en `/home/inema/projetos` (`INEMA_HOME_CAIXA`), la ruta que esperan los motores.

## Crear o actualizar mediante clon Git

Usa Git, Python 3 y Docker Compose en la VPS. Ejecuta los comandos con un usuario normal
que tenga acceso a Docker.

### Caja nueva

```bash
mkdir -p ~/caixas/video-1
cd ~/caixas/video-1
git clone https://github.com/inematds/inemaccbot-vps-docker.git
cd inemaccbot-vps-docker
./diagnostico.sh
./preparar-clone.sh nova video-1 8202 8090
```

La preparación clona el bot (`inemaccbot`, al lado de esta carpeta) y los motores públicos, genera los catálogos y crea los dos archivos `.env`.
El login de Codex, las claves y los perfiles de esta instalación quedan en
`~/caixas/video-1/.inema-home`. El comando de preparación no inicia la caja.

Revisa los límites de CPU y RAM en el `.env` de Docker. Si vas a activar Telegram,
configura un token propio y los chats permitidos en el `.env` del bot. A continuación:

```bash
docker compose config --quiet
docker compose build
docker compose run --rm --no-deps --entrypoint codex motores login --device-auth
docker compose up -d
./diagnostico.sh
```

El ejemplo mantiene los horarios y la publicación desactivados. Los repos privados y scripts
específicos de la Spark quedan fuera de este procedimiento. Para las rutinas que dependen
de ellos, el diagnóstico y la preparación indican lo que está presente. El agregador
`radar-viral` debe proporcionarse por separado para ejecutar su rutina de entrega.

`nova` también activa `compose.nova.yaml` mediante la línea `COMPOSE_FILE` del archivo `.env`. Le da a la caja lo que los motores necesitan y que no viene en los repositorios públicos: una cola que procesa un render a la vez, el navegador incluido en la imagen y la entrega del video mediante el bot de esta caja. Los efectos de sonido se generan en el primer arranque. Una caja configurada con `sincronizar.sh` no usa este archivo.

### Actualizar una caja que ya es un clon

```bash
cd ~/caixas/video-1/inemaccbot-vps-docker
git pull --ff-only
git -C ../inemaccbot pull --ff-only
./preparar-clone.sh atualizar
docker compose config --quiet
./ocupado.sh && docker compose up -d --build
./diagnostico.sh
```

`./ocupado.sh` te avisa si se está procesando un video o si hay una rutina o un envío en curso. Si vuelves a crear la caja mientras está ocupada, perderás el video. Espera el aviso `livre`.

Usa `./preparar-clone.sh atualizar --motores` si también quieres obtener actualizaciones
de los motores que son clones Git. Los archivos `.env`, logins, volúmenes y colas
existentes se conservan. Si la instalación antigua vino de una copia y no tiene
`.git`, prepara un clon y planifica la migración de los datos antes de sustituir la caja.

### Más de una caja en la misma máquina

Crea otro clon **en otra carpeta de proyectos** y elige un nombre y dos puertos
que estén libres en el host. Por ejemplo, `~/caixas/video-2/inemaccbot` con
`./preparar-clone.sh nova video-2 8203 8091`. Cada caja recibe su propio
contenedor, imagen, volumen y carpeta de login. Usa un token de Telegram por caja
y una única cola de publicación activa por canal.

Los puertos elegidos son del host. Dentro de la caja, el panel x3 sigue en el 8090
y los videos en el 8202. Para el acceso por Tailscale, apunta el reenvío al
puerto local de la caja elegida.

### Mover una caja de la carpeta antigua (`inemaccbot/deploy/docker`) a este repo

Hasta el 07/12/2026 el paquete vivía en `inemaccbot/deploy/docker`. El nombre del proyecto Compose es el mismo
(`inema-motores`), así que los volúmenes (login OAuth de HeyGen, estado, colas) siguen siendo los mismos.

```bash
cd ~/projetos && git clone https://github.com/inematds/inemaccbot-vps-docker.git   # ou ./sincronizar.sh da spark
cp inemaccbot/deploy/docker/.env inemaccbot-vps-docker/.env                       # segredos da caixa
# en el .env copiado: INEMA_HOME_HOST=<home del dueño de los repos> e INEMA_HOME_CAIXA=<la misma ruta
# interna que usaba la caja antigua>, para que nada cambie de lugar (./diagnostico.sh avisa si falta)
docker exec inema-motores ls ~/.local/state/inema-motores/ >/dev/null      # caixa no ar?
# antes de recriar: nenhum render em voo (bot: /status; ou docker top inema-motores)
cd inemaccbot/deploy/docker && docker compose down
cd ~/projetos/inemaccbot-vps-docker && python3 catalogos-vps.py && docker compose up -d --build
./diagnostico.sh
```

## Qué hay en la caja, robot por robot

| Robot | Qué hace | Cómo se llama |
|---|---|---|
| **Pedido en Telegram** | | |
| inemaccbot | el bot: recibe el pedido, llama al robot y devuelve el enlace | siempre encendido (token del bot) |
| promoavatar | una frase → 12 textos para 12 públicos → tú apruebas → reel con avatar | `/promoavatar <frase>` |
| explicavideos | tema → video explicativo con avatar (16:9, 9:16 o ambos) | `/explicavideo <assunto>` |
| rtex | tema → reel 9:16 en N piezas con pregunta de opinión | `/rtex <tema>` |
| r7ex | tema → reel viral en 7 etapas de disparador | `/r7ex <tema>` |
| refazvideo | video de referencia → video nuevo en PT con avatar | `/refazvideo <link> <assunto>` |
| **Programados (apagados hasta `MOTORES_TIMERS`)** | | |
| eventosextremospub | clima: pronóstico, día, alerta, semana, mundo, sur, terremotos | grupo `clima` |
| radar-viral + finviral, futviral, contaviral, saudeviral, advviral | un video por día por nicho (finanzas, fútbol, contabilidad, salud, derecho) | grupo `radar` (02h–06h) |
| producción de rtex y r7ex | termina los reels pedidos en el bot | grupo `producao`, cada 5 min |
| **Publicación** | | |
| yt-pub-x3 | cola única de publicación en YouTube + panel 8090 | `X3=1`; simulación hasta `X3_PUBLICAR=1` y un canal |
| **Apoyo** | | |
| inema-design, yt-pubx, biblioteca-sons | marca, envío a YouTube, música y efectos | usados por los robots |

Guías de cada uno: `https://inematds.github.io/<repo>/guia/`.

## Qué se ejecuta dentro

| Pieza | Cómo entra | En la caja Codex (predeterminada) |
|---|---|---|
| inemaccbot | proceso principal (`node dist/index.js`) | `MOTOR_PADRAO=codex` (runner `codex exec`) |
| promoavatar, rtex, r7ex, explicavideo | flujos del bot (`/promoavatar`, `/rtex`, `/r7ex`, `/explicavideo`) | fases de agente con el motor del bot; `rtex/producao/ia.yaml` y `r7ex/producao/ia.yaml` convertidos; críticos de explicavideos con `CRITICO_MOTOR=codex` |
| producción de rtex y r7ex | timers `rtex-producao` y `r7ex-producao` (grupo `producao`, cada 5 min) | sin ese grupo en `MOTORES_TIMERS`, `/rtex` y `/r7ex` se detienen en la fase `producao`. La producción termina en `na_fila`; la cola del canal no se ejecuta en el contenedor |
| imágenes | `gen-imagem.py` de promoavatar y de la skill `reel-edita-inema` reemplazado por `gen-imagem-codex.py` (bind-mount) | Codex `image_gen` (suscripción); explicavideos, rtex y r7ex ya usan Codex. La skill viene en `skills/` y `preparar-clone.sh` la instala cuando falta. |
| refazvideo | skill nueva del bot (`/refazvideo … \| avatar=sim`, regla propuesta: necesita el OK de Nei) | agente Codex siguiendo `refazvideo/AGENTS.md`; sin `avatar=sim` se detiene en la puerta de HeyGen |
| eventosextremos | timers `clima*` (supercronic) | `eventosextremospub/auto/ia.yaml` convertido |
| radar-viral | timer `radar-viral` + los 5 nichos (fin, fut, conta, saúde, adv) | `*/auto/ia.yaml` convertidos |
| traductor central | `inema-traduz` | `INEMA_TRADUCAO_MOTOR=codex` |

La conversión de los `ia.yaml` la hace en el arranque `inema-codex-ia` (copia en
`~/.local/state/inema-motores/ia/`, apuntada por `INEMA_IA_CONFIG_<REPO>_<PASTA>`): los repos
no cambian y la spark sigue con su propia configuración.

## Motor de la caja: Claude o Codex

Un solo repo, una clave en el `.env` de la caja (Nei, 07/12/2026: "hazlo", después de comparar con dos repos).
La diferencia entre las dos cajas es solo el "cerebro"; sustitutos, sincronización, x3 y guía son los mismos.

| | `CAIXA_MOTOR=codex` (predeterminado) | `CAIXA_MOTOR=claude` |
|---|---|---|
| Bot (skills y fases de agente) | Codex | Claude Code |
| Guiones, críticos y revisión visual de los motores (`ia.yaml`) | Codex | Claude (nivel `EXECUTOR` de `modelos.env`), respaldo en Codex |
| Traductor (`inema-traduz`) y crítico de explicavideos | Codex | Claude Sonnet 5.5 / Opus 5.5 |
| Imagen (`image_gen`) y MCP de Metricool | Codex | **Codex** |
| `claude` en el PATH | aviso que falla (`claude-desativado`) | Claude Code real (`claude-real`) |
| Logins | Codex | Claude (token) **y** Codex (solo imagen) |
| Límite de uso | cuenta de Codex, separada | **la misma cuenta Claude de tus sesiones**: lo que gasta la caja sale de tu límite |

Cómo funciona: `claude-caixa.sh` ocupa `/usr/local/bin/claude` y elige según `CAIXA_MOTOR`; el
entrypoint genera el `ambiente.sh` del motor y ejecuta `inema-codex-ia --motor <motor>`, que reescribe los
`ia.yaml` de rtex, r7ex, eventos y de los 5 virales (la etapa de imagen y de MCP queda siempre en Codex).

Activar Claude en una caja (suscripción; nunca clave de API):

```bash
cd ~/projetos/inemaccbot-vps-docker
docker compose build                                                       # imagem com Claude Code + Codex
docker compose run --rm --no-deps --entrypoint claude-real motores setup-token   # abre o link, devolve o token
# no .env da caixa: CAIXA_MOTOR=claude e CLAUDE_CODE_OAUTH_TOKEN=<token>
docker compose up -d && ./diagnostico.sh
```

Dos cajas, una de cada motor: `./preparar-clone.sh nova video-claude 8203 8091` en una carpeta de proyectos
propia, con `CAIXA_MOTOR=claude` en su `.env`, y la caja de siempre con `codex`. Cada una tiene contenedor,
volúmenes, logins y token de bot propios. Antes de activar horarios en la caja Claude, prueba una skill del bot,
un `/explicavideo` (crítico), la revisión visual de rtex y un guion de eventos: el estilo del texto cambia
junto con el motor.

## Una caja, activación por recurso

En la VPS, en `inemaccbot-vps-docker`, ejecuta `./diagnostico.sh` antes de instalar o actualizar. Muestra
lo que existe en el disco, la presencia de las configuraciones privadas y los servicios en ejecución.
El diagnóstico no muestra valores de credenciales, no prueba cuotas ni llama a proveedores de IA.

En una instalación nueva, crea el `.env` de Docker a partir de `env.exemplo` y el `.env` del
bot a partir de `env.bot.exemplo`. Ajusta las rutas y la lista de chats. Conserva los archivos
existentes en las actualizaciones. Para una VPS de 2 GB y 1 CPU, usa, por ejemplo, `MOTORES_MEMORIA=1400m`,
`MOTORES_CPUS=1.0` y `MOTORES_SHM=256m`.

Si copias `env.bot.exemplo` a mano, cambia `/home/inema` por la misma ruta de `INEMA_HOME_CAIXA`: el bot y la caja tienen que ver los repos en el mismo lugar (`./diagnostico.sh` avisa).

El Dockerfile es el mismo en todas las VPS. El ejemplo empieza con el avatar por la ruta de la suscripción
(`HEYGEN_VIA=creditos`, que solo genera después del login OAuth) y con voz, Groq, x3, horarios y
publicación desactivados. Después de editar el `.env` de Docker,
aplica con `docker compose up -d`.

| Recurso | Cómo activar |
|---|---|
| Bot de Telegram | Pon un token propio de la VPS y los chats permitidos en el `.env` del bot. Si solo cambió ese archivo, usa `docker compose restart`. |
| Narración | `VOZ_ATIVA=1` y `VOZ_MOTORES=edge` (o el motor elegido). ElevenLabs y Fish necesitan la clave correspondiente. |
| Kokoro | Si quieres el modelo local predescargado (~340 MB), usa `KOKORO_PREINSTALADO=1` antes de `docker compose up -d --build`. Si prefieres descargarlo después, ejecuta `docker compose exec -T motores inema-kokoro` y los archivos quedan en el volumen de estado. Para usar la voz, activa `VOZ_ATIVA` y selecciona `kokoro`. |
| Imagen y voz | `HEYGEN_VIA=imagem`, `VOZ_ATIVA=1`, `AVATAR_IMAGEM_VOZ=edge` (o `kokoro`) y `AVATAR_IMAGEM` apuntando a una imagen accesible dentro de la caja. |
| Avatar HeyGen | Elige Estudio, API prepago o créditos de la suscripción. Consulta [cómo elegir avatar y voz](#heygen-estudio-api-o-suscripción). |
| Transcripción Groq | `WHISPER_GROQ=1` y clave Groq autorizada en la configuración privada. |
| x3 en simulación y panel | `X3=1`, `X3_PUBLICAR=0`, contraseña y red del panel. El acceso remoto por Tailscale se configura en el host. |
| Horarios y publicación real | Déjalos vacíos/desactivados hasta identificar el destino, autenticar los canales y decidir qué rutinas deben ejecutarse. |

Antes de reconstruir una caja antigua que ya usa Kokoro, puedes aprovechar el modelo de la
imagen actual. Ejecuta, todavía con el contenedor antiguo encendido:

```bash
docker compose exec -T motores sh -c '
  destino="$HOME/.local/state/inema-motores/kokoro"
  mkdir -p "$destino"
  cp -n /opt/kokoro/kokoro-v1.0.onnx /opt/kokoro/voices-v1.0.bin "$destino/"'
```

## Recurso planificado

- **Panel estilo Jarvis:** opción de Docker con login propio y datos de la instalación local.
  La primera versión sería de consulta, con servicios, cola, trabajos y errores. Evaluar
  OpenPCBot v3 como opción separada para quien también quiera un asistente.

## HeyGen: Estudio, API o suscripción

| Opción | `HEYGEN_VIA` | Cómo funciona |
|---|---|---|
| **Estudio** | `estudio` | Abre el Estudio en el Chromium de la VPS con un perfil propio ya autenticado. Usa el avatar y la voz de la plantilla guardada. El estado y la descarga usan la API de lectura. |
| **API prepago** | `api` | Envía el video mediante clave de API y usa la cartera separada de la API. Selecciona avatar y voz por sus IDs. |
| **Suscripción** | `creditos` | La CLI oficial usa OAuth para crear, consultar y descargar. La generación usa los créditos del plan de la cuenta que autenticaste. Selecciona avatar y voz por sus IDs. |

**Predeterminado de la caja: `creditos`** (Nei, 07/12/2026). Vale para todos los motores con avatar, porque
todos pasan por el mismo sustituto (`heygen-api.mjs`, montado encima del estudio):

| Motor | Por dónde pasa el avatar |
|---|---|
| explicavideo, refazvideo, eventosextremos, finviral, saudeviral, advviral, futviral, contaviral | `explicavideos/engine/heygen-studio.mjs` |
| rtex | `rtex/heygen/heygen-studio.mjs` |
| r7ex | `r7ex/heygen/heygen-studio.mjs` |
| promoavatar | tarea `heygen.gerar-creditos` del bot: sin `\| api`, `\| estudio` o `\| navega`, entra la de créditos (`AVATAR_ROTA_PADRAO=creditos`) |

API prepago y Estudio siguen como opción, cambiando `HEYGEN_VIA` en el `.env`.
`HEYGEN_VIA=imagem` sigue siendo la opción de foto con narración sin HeyGen, y `desativado`
desactiva el avatar. No hay ruta por el MCP de HeyGen en Docker: el MCP lo usa un agente en una
conversación, y los motores llaman a la CLI directamente.

### Elegir o crear el avatar y la voz

1. Abre **Avatar → Avatars** en HeyGen. Elige un avatar listo o crea un **Digital Twin**
   con una grabación tuya. Envía también el video de consentimiento que pide HeyGen.
   Para otra persona, usa su material y su consentimiento.
   [Guía de Digital Twin](https://help.heygen.com/en/articles/12089286-create-your-first-digital-twin-video-avatar-with-avatar-iv)
   · [Video de consentimiento](https://help.heygen.com/en/articles/12092609-recording-your-consent-video)
2. En **Avatar → Voices**, elige y escucha una voz de la biblioteca o usa la opción de clonar
   tu voz, según tu plan. Escucha una frase con nombres de tu guion en el idioma y
   acento deseados. Puedes marcar esa voz como principal del avatar.
   [Guía de voces](https://help.heygen.com/en/articles/9834925-how-to-get-started-with-voices)
3. En el **Estudio**, guarda una plantilla con el aspecto y la voz elegidos y usa el nombre
   que espera el motor que va a generar el video, por ejemplo `TEMPLATE-AVATAR16`.
   Para operar el Estudio en la VPS, inicia sesión en Chromium en un entorno gráfico privado
   usando el mismo directorio de perfil que el motor recibe en `--perfil`.
   En las rutas **API** y **Suscripción**, usa el ID del aspecto (*look*) y el ID de la voz en el
   `.env` de Docker:
   ```dotenv
   HEYGEN_AVATAR_ID=
   HEYGEN_VOICE_ID=
   HEYGEN_ENGINE=avatar_iii
   ```
   Comprueba que el aspecto sea compatible con el motor seleccionado. En el flujo `/promoavatar`,
   los aspectos y voces pueden definirse por destino en el `flow.json` del proyecto.

### Dónde obtener la clave y consultar los IDs sin generar video

En HeyGen, abre [**Developers → API keys**](https://app.heygen.com/settings/api) en la cuenta o en el espacio de trabajo que contiene
el avatar. Crea una clave y guárdala en `HEYGEN_API_KEY` en el `.env` privado de Docker.
Para consultar catálogos, estados o descargar un video existente, usa una clave de solo
lectura. La generación por la API prepago requiere permiso de creación de videos.
[Claves y facturación de la API](https://help.heygen.com/en/articles/10060327-heygen-api-pricing-credits-explained)

Estas consultas `GET` recuperan datos existentes y no disparan una generación:

| Consulta | Qué usar |
|---|---|
| `GET /v3/avatars/looks` | El `id` del aspecto elegido va en `HEYGEN_AVATAR_ID`. |
| `GET /v3/voices` | El `voice_id` de la voz elegida va en `HEYGEN_VOICE_ID`. |
| `GET /v3/videos/{id}` | Devuelve el estado del video. Cuando está listo, `video_url` apunta al archivo. |

Ejemplo de lectura, con una clave ya cargada en el entorno. La cabecera va
por la entrada de `curl`, sin poner el valor de la clave en los argumentos del proceso:
```bash
for recurso in avatars/looks voices; do
  printf 'header = "X-Api-Key: %s"\n' "$HEYGEN_API_KEY" |
    curl --fail --silent --show-error --config - "https://api.heygen.com/v3/$recurso"
done
```

[Referencia de la API de HeyGen](https://github.com/heygen-com/heygen-stack/blob/main/references/api-reference.md)

### Entrar con la suscripción (créditos del plan)

En esta ruta, el avatar se genera con los **créditos de tu plan HeyGen**, sin la cartera
prepago de la API. Quien inicia sesión eres tú, una vez por VPS, con tu cuenta. La contraseña queda
en tu navegador y no pasa por la VPS.

**Antes de empezar**
- El README oficial de la CLI habla de **plan Pro o Max**, pero el plan **Creator** también
  funciona: lo probamos y el login OAuth usó los créditos de la suscripción Creator.
- La imagen de Docker ya debe estar construida con la CLI `heygen` (`docker compose build`).

**1. Pide el código en la VPS**
```bash
cd ~/projetos/inemaccbot-vps-docker
docker compose run --rm --no-deps --entrypoint env motores \
  -u HEYGEN_API_KEY heygen auth login --device
```
La terminal muestra un **enlace** y un **código de un solo uso** y queda esperando. No la cierres.

**2. Autoriza en tu navegador**
Abre el enlace en el ordenador o en el móvil, entra en la cuenta HeyGen que tiene el plan y escribe el
código. Cuando confirmes, la terminal de la VPS avisa que el login funcionó.

**3. Comprueba**
```bash
docker compose run --rm --no-deps --entrypoint env motores \
  -u HEYGEN_API_KEY heygen auth status
```
Debe aparecer **OAuth** y tu cuenta. El login queda guardado en el volumen `heygen_oauth` y
sigue siendo válido cuando el contenedor se reinicia.

**4. Comprueba la ruta**
La caja ya viene en `creditos`. En el `.env` de Docker, rellena los IDs:
```dotenv
HEYGEN_VIA=creditos
HEYGEN_AVATAR_ID=<id do seu look>
HEYGEN_VOICE_ID=<id da sua voz>
HEYGEN_ENGINE=avatar_iii
```
Después ejecuta `docker compose up -d`. En `/promoavatar` el `| creditos` es opcional: sin ruta indicada, la caja
usa la de créditos (`AVATAR_ROTA_PADRAO=creditos`).

**Precauciones**
- Si existe `HEYGEN_API_KEY` en el entorno, siempre gana sobre OAuth. Por eso el comando
  usa `env -u HEYGEN_API_KEY`.
- El archivo de login guarda solo una credencial: entrar por OAuth borra la clave de API
  guardada en la CLI.
- El login por código no funciona en modo no interactivo (CI, `HEYGEN_NONINTERACTIVE`).
  Necesita que estés en la terminal.
- Si el login caduca, el flujo avisa y se detiene. No pasa a la clave prepago. Basta con
  repetir el paso 1.
- Cada video gasta créditos del plan: revisa el saldo en HeyGen antes.

Referencia: [Autenticación de la CLI oficial](https://github.com/heygen-com/heygen-cli#authenticate)

## Cuánto cuesta

La guía y el kit son gratis. Tú pagas el servidor alquilado y la suscripción de Codex (y la de Claude, si eliges ese motor). El avatar gasta créditos de tu plan HeyGen. Solo hay cobro por uso si activas APIs de pago. Consulta los precios en los sitios oficiales.

- **🧠 IA:** Instala contigo, escribe guiones, revisa, traduce y crea imágenes. Gasta el límite de tu plan Codex o Claude. Las imágenes salen siempre de Codex.
- **⚙️ Programa, sin IA:** Docker, el bot, los horarios y el montaje de los videos corren en el servidor sin gastar IA. La voz local Kokoro también es gratis.
- **🔌 Servicio externo:** HeyGen usa créditos del plan o saldo de la API. Groq, ElevenLabs y Fish piden clave y pueden cobrar. La voz Edge es gratis.

## Qué incluye el kit

Este kit te ayuda a armar en tu servidor una caja Docker con el bot y los robots de video, usando tu suscripción de Claude o Codex, incluso con tu computadora apagada. Para eso, recibes lo siguiente:

**Las piezas principales**

- **[Prompt de instalación (en portugués)](PROMPT-INSTALACAO.md)**: guía a tu IA para que te muestre el plan, espere tu aprobación, instale o actualice la caja y pruebe una sola etapa de IA de cada robot.
- **[Preparador de la caja](preparar-clone.sh)**: descarga el bot y los motores públicos y genera la configuración a partir de plantillas, sin encender la caja.
- **[Receta de la caja](Dockerfile)**: instala en la caja las herramientas que usan los robots, como el navegador, el editor de video, las voces, Codex y Claude.
- **[Configuración de Docker Compose](compose.yaml)**: reúne los componentes, las carpetas, los accesos y los ajustes, configura los límites de memoria y CPU del servidor y permite encender la caja con compose.yaml, que se complementa con compose.nova.yaml en instalaciones nuevas.
- **[Selector de Claude o Codex](codex-ia.py)**: hace que los robots usen la IA que elegiste para escribir y revisar textos, mientras las imágenes siguen saliendo de Codex.
- **[Avatar con o sin HeyGen](heygen-api.mjs)**: pide el video a HeyGen mediante la suscripción, la API o el navegador, o usa una imagen fija con narración.
- **[Voz y transcripción sin tarjeta gráfica](voz.py)**: convierte texto en voz y transcribe lo que se dice con marcas de tiempo. Groq, ElevenLabs y Fish requieren sus propias claves.
- **[Imágenes con Codex](gen-imagem-codex.py)**: genera la imagen con tu suscripción de Codex y la recorta al tamaño exacto que pidió el robot.
- **[Horarios de los robots](crontab)**: guarda los horarios del clima, del radar viral y de la producción de reels. Los horarios quedan apagados hasta que enciendas un grupo.

**Lo que viene con el kit**

- **[Verificación de la caja](diagnostico.sh)**: muestra qué está instalado, qué está encendido y qué falta, sin mostrar contraseñas. Otro comando te avisa si hay un video en producción.
- **[Entrega por Telegram](enviar-bot.mjs)**: envía el archivo listo por tu bot. Si el video es grande, envía una copia más liviana. Si esa copia tampoco cabe, solo te avisa dónde encontrarlo.
- **[Skill del reel de tres franjas](skills/reel-edita-inema)**: enseña a la IA a montar un reel vertical en tres franjas, con un gancho arriba, el avatar en el centro y la explicación abajo.

## El proceso, de principio a fin

1. 🧠 **Diagnosticar y sincronizar**: en la VPS, ejecuta `./diagnostico.sh` si el código ya está
   allí. En la máquina de origen, `./sincronizar.sh` muestra; `--aplicar` copia el código y
   genera `fluxos.vps.json`/`skills.vps.json`. Si preparaste los repos directamente en la VPS, ejecuta
   `python3 catalogos-vps.py` en esta carpeta antes de levantar el Compose.
2. 🧠 **Token** (una vez): bot nuevo en @BotFather → `BOT_TOKEN=` en
   `~/projetos/inemaccbot/.env` en la VPS (modelo: `env.bot.exemplo`). Nunca el token
   del bot de la spark.
3. ⚙️ **Levantar** (en la VPS, carpeta `inemaccbot-vps-docker`): crea los `.env` a partir de los ejemplos en las
   instalaciones nuevas, elige el motor (`CAIXA_MOTOR=codex` o `claude`; con `claude`, antes el token del
   paso "Motor de la caja") y ejecuta `docker compose up -d --build`. El entrypoint
   levanta el Xvfb `:99`, comprueba los logins del motor, convierte los `ia.yaml` para el motor, hace `npm ci`/build x86 cuando
   el código cambió, enciende supercronic y ejecuta el bot. Sin token, queda en pie solo con los timers.
4. 🧠 **Login de HeyGen con la suscripción** (una vez por VPS): la caja viene en `HEYGEN_VIA=creditos`. Sin este
   paso, todo video con avatar se detiene en "o modo creditos exige login OAuth". En una terminal interactiva, en la carpeta
   `inemaccbot-vps-docker`: `docker compose run --rm --no-deps --entrypoint env motores -u HEYGEN_API_KEY heygen auth login --device`,
   después lo mismo con `heygen auth status`; los IDs de avatar y voz en el `.env` y `docker compose up -d`. La CLI solo
   existe dentro de la imagen.
   Paso a paso en [Entrar con la suscripción](#entrar-con-la-suscripción-créditos-del-plan).
5. 🧠 **Emparejar**: comprueba `ALLOWED_CHAT_IDS` en el `.env` del bot y prueba `/ping` en el chat autorizado.
6. 🧠 **Activar horarios**: cuando vayas a usar una rutina, configura su grupo en `MOTORES_TIMERS`
   en el `.env` de Docker y aplica con `docker compose up -d`. `/rtex` y `/r7ex` necesitan el grupo
   `producao`; antes de activarlo, comprueba que `rtex/producao/estado.json` y `r7ex/producao/estado.json`
   de la VPS no traigan ediciones de otra máquina (`sincronizar.sh` ya no copia esos archivos). Comprueba si la rutina o el canal
   ya los atiende otra caja para evitar entregas duplicadas.
7. ⚙️ **Ejecutar**: el bot atiende los pedidos; supercronic dispara los timers en los horarios de la spark
   (crontab en la zona horaria America/Sao_Paulo); `inema-timer` registra en `inemaccbot/state/timers/<nome>.log`.
8. 🧠 **Seguimiento**: `docker compose logs -f`, `state/timers/*.log`, `docker stats inema-motores`.
9. 🧠 **Habilitar el panel de yt-pub-x3** (una vez): contraseña, redes y nombre de la máquina en el `.env` de esta carpeta,
   carpeta de logins en el host, `docker compose up -d --build` y `tailscale serve --bg --tcp 8090 tcp://localhost:8090`.
   Paso a paso en [yt-pub-x3 en el contenedor](#yt-pub-x3-en-el-contenedor-panel-canales-y-login).
10. 🧠 **Abrir el panel desde fuera**: `http://<nome-curto-da-vps>:8090` en un dispositivo de la misma tailnet, usuario `x3`.
11. 🧠 **Configurar un canal**: `canais/<canal>.yaml` + `.env` del cliente OAuth + autenticar desde el panel
    (el navegador es el tuyo; la VPS no necesita pantalla) + `login testar` + `ativo: true`.
12. 🧠 **Publicar de verdad**: `X3_PUBLICAR=1` en el `.env` de esta carpeta y `docker compose up -d`. Antes de eso
    todo es simulación.
13. ⚙️ **Actualizar el código de x3**: `sincronizar.sh --aplicar` en la máquina de origen + `docker compose restart`
    en la VPS. Lleva solo código; canales, cola y logins de la VPS quedan como están.

## yt-pub-x3 en el contenedor: panel, canales y login

yt-pub-x3 es la cola de publicación de los motores. Aquí se ejecuta dentro de `inema-motores`, con base de datos
propia (`yt-pub-x3/data/x3.db` en el host): el hub (`hub.py`) y el panel (`dashboard/server.py 8090 --rede`)
arrancan desde el entrypoint. Nace **vacío** (ningún canal) y en **simulación** (`X3_PUBLICAR=0`): nada sale
a YouTube y el bot entrega como antes, porque `resolverEntradaX3` solo usa x3 cuando
existe `canais/<canal>.yaml`.

> **Un canal, un x3.** Si ya tienes otro yt-pub-x3 (en casa, en otra máquina) publicando en un canal,
> desactiva el canal allí (`ativo: false`) **antes** de activarlo aquí. Dos hubs en el mismo canal publican por duplicado.
> `sincronizar.sh` nunca lleva `data/`, `entrada/`, `canais/*.yaml`, `.env` ni logins: la cola de la
> máquina de origen no viene a la VPS.

### 1. Habilitar el panel en tu VPS (una vez)

En el host de la VPS, carpeta `inemaccbot-vps-docker`:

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

Por qué cada valor:
- `X3_PAINEL_SENHA`: 16 caracteres o más; si no, el panel no arranca (el log avisa). El usuario es siempre `x3`.
- `X3_PAINEL_REDES=172.16.0.0/12`: la conexión llega al contenedor por el gateway de Docker, no por la IP de la tailnet.
- `X3_PAINEL_HOST`: se convierte en el nombre de la máquina del contenedor. x3 solo acepta el panel abierto con ese nombre.
- Nunca abras el 8090 en la IP pública ni en el firewall: el panel es HTTP, sin cifrado. Quien cifra es Tailscale.

### 2. Acceder desde fuera

1. Instala Tailscale en el ordenador o en el móvil y entra en la **misma** cuenta (tailnet) de la VPS.
2. Abre `http://<nome-curto-da-vps>:8090`. Usuario `x3`, la contraseña es la del `.env`.
3. Usa el **nombre corto**. Por la IP de la tailnet o por el nombre completo `….ts.net` x3 responde
   `{"erro": "host recusado"}`. Si el nombre corto no abre, activa MagicDNS en el panel de Tailscale.

Ver la contraseña (desde tu máquina, con la clave que entra en la VPS):

```bash
ssh -i ~/.ssh/<chave> root@<ip-da-vps> \
  grep X3_PAINEL_SENHA ~/projetos/inemaccbot-vps-docker/.env
```

Cambiar la contraseña: edita la línea en el `.env` y ejecuta `docker compose up -d`.

Comprobar sin navegador: `curl -u x3:<senha> http://<nome-curto-da-vps>:8090/api/estado` → JSON con
`"publicando": false` (simulación). Sin contraseña: 401.

### 3. Actualizar el código de x3

En la máquina de origen: `./sincronizar.sh` (vista previa) y `--aplicar`. En la VPS:
`docker compose restart`. El restart también reinicia el bot, que termina lo que está ejecutando antes de salir
(hasta 110 s). Canales, cola y logins de la VPS no cambian. Pruebas de x3: `docker compose exec motores
bash -c 'cd ~/projetos/yt-pub-x3 && python3 -m unittest tests/test_x3.py'`.

### 4. Configurar un canal

Todo dentro del contenedor: `docker compose exec motores bash`, después `cd ~/projetos/yt-pub-x3`.

1. **Ficha del canal**: `cp canais/_exemplo.yaml canais/<canal>.yaml` (nombre con el patrón `livesN`, el mismo
   que el bot usa como destino) y ajusta:
   - `destino_id`: el id del canal en YouTube (`UC…`, en youtube.com/account_advanced). Sin él el login
     no se acepta: es con él que x3 comprueba si entraste en la cuenta correcta.
   - `destino_nome`, `url`, `youtube.horarios` (un video por horario), `youtube.privacy`.
   - `config_dir: /home/inema/.config/yt-pub-x3/youtube/<canal>`. Tiene que ser exactamente esa carpeta;
     si no, el panel rechaza el Autenticar ("ainda lê o login da pasta antiga").
   - `rs.provedor: ''` si el canal no programa en las redes (Metricool queda para después).
   - `ativo: false` por ahora.
2. **Cliente OAuth de Google** (una vez por proyecto de Google Cloud): activa la YouTube Data API v3 y crea
   una credencial OAuth de tipo "Aplicación web" con el URI de redirección
   `http://localhost:8090/api/auth/callback`. Si la app OAuth está "en pruebas", añade la cuenta del canal
   como usuaria de prueba.
3. **Carpeta del login**:
   ```bash
   install -d -m 700 ~/.config/yt-pub-x3/youtube/<canal>
   cat > ~/.config/yt-pub-x3/youtube/<canal>/.env <<EOF
   CLIENT_ID=<client id>
   CLIENT_SECRET=<client secret>
   GOOGLE_EMAIL=<conta do canal, opcional: o Google já abre nela>
   EOF
   chmod 600 ~/.config/yt-pub-x3/youtube/<canal>/.env
   ```
4. **Autenticar** (sección 5).
5. **Probar**: `./yt-pub-x3 login testar <canal>` → `<canal> próprio ok: …`.
6. **Activar**: `ativo: true` en el YAML. El hub relee los canales solo. En simulación el panel muestra lo que
   saldría y a qué hora, sin publicar.
7. **Publicar de verdad**: `X3_PUBLICAR=1` en el `.env` de esta carpeta y `docker compose up -d`. Vale para
   todos los canales activos del x3 de la VPS.

**Atención:** a partir del paso 1 el bot entrega los videos de ese canal en `entrada/<canal>/`, y quien publica
pasa a ser x3. Con `ativo: false` o en simulación **se quedan esperando** (no se pierden: en la simulación la
entrega queda "aguardando" y sale cuando se active `X3_PUBLICAR=1`). Por eso crea el YAML solo cuando vayas a hacer los
pasos 2 a 7 a continuación.

Ensayo hecho el 04/12/2026 en la VPS6 con un canal falso (`lives99`, borrado después): `login testar` →
"faltam arquivos do login"; por la tailnet, el panel listó el canal, **Autenticar** devolvió la URL de Google con
el retorno `localhost:8090/api/auth/callback`, y una dirección pegada inválida dio "pedido de login vencido ou
desconhecido" (no 403). El login real con una cuenta de Google todavía no se ha hecho.

### 5. Autenticar YouTube sin entorno gráfico en la VPS

La VPS no abre ningún navegador: el navegador es el **tuyo**. Google solo vuelve a
`http://localhost:8090/…`, que en tu dispositivo no es la VPS, así que el último paso es copiar y pegar:

1. En el panel (`http://<nome-curto-da-vps>:8090`), abre el canal → línea **Login do YouTube** → **Autenticar**.
2. Una pestaña nueva abre Google. Entra con la cuenta **dueña del canal** y permite el acceso.
3. Google redirige a `http://localhost:8090/api/auth/callback?state=…&code=…` y la página da error
   ("no se puede conectar"). Es lo esperado.
4. Copia la **dirección completa** de la barra del navegador, vuelve a la pestaña del panel, pégala en el cuadro que apareció
   y haz clic en **Enviar**.
5. x3 intercambia el código, comprueba que la cuenta es la de `destino_id` y guarda `credentials.enc` en la carpeta del canal.
   Respuesta: "Login renovado". Una cuenta equivocada no guarda nada.

Detalles:
- El pedido vale **15 minutos y una sola vez**. Si caducó: haz clic en Autenticar de nuevo.
- Si el dispositivo donde abriste Google tiene otro x3 en el puerto 8090 (tu máquina de casa, por
  ejemplo), la página de retorno abre el panel de allí y dice "pedido desconhecido". No pasa nada: el código no
  se usó. Copia la dirección de la barra y pégala en el panel de la VPS igualmente.
- Después de eso el hub prueba el login cada 6 h. Si caduca, el panel marca **Vencido** y basta con repetir esta sección.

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

## Pruebas hechas el 02/12/2026 (VPS6)

- Contenedor `Up`, `restart: unless-stopped`, `mem_limit 8g`, `cpus 3`; vuelve solo tras `docker restart`.
- `codex exec` dentro del contenedor → `OK` (cuenta inematds). Con herramientas
  (`-s danger-full-access`, el modo de los agentes del bot y de las etapas `agente`): ejecutó `ffmpeg -version`
  y escribió un archivo en `state/`.
- `claude --version` → "claude desativado…", salida 127.
- Arranque del bot con token falso: carga el catálogo de la VPS (flujos promoavatar, rtex, explicavideo; skill
  refazvideo) y la recuperación de la cola; solo se detiene en `getMe` 401, como se esperaba (falta el token real).
- `ia_motor.executar` real con Codex: rtex `critico`, eventosextremospub `ajuste_visual` (agente),
  finviral y saudeviral `roteiro_curto_diario` → `OK`. explicavideos `critico_motor` → `codex gpt-6.2-sol` → `OK`.
- `inema-traduz` → traducción con Codex.
- `supercronic -test` → crontab válido. Portero: con `MOTORES_TIMERS` vacío nada se ejecuta; con el grupo activado, se ejecuta.
- Sustituto de `systemd-run`: `--scope` en primer plano, servicio en segundo plano con `WorkingDirectory`/`--setenv`.
- Enlace del video: `http://<ip-tailscale>:8202/…` abre por la tailnet; el 8202 en la IP pública queda cerrado.
- OpenBot, Nod y open-webui siguen en pie (VPS con 11 GB disponibles).
- Ensayo del clima (eventosextremospub, sin publicar, sin bot, sin avatar, sin git): pasó el aviso de prueba y se detuvo en la
  descarga del boletín — YouTube "Sign in to confirm you're not a bot" (ver abajo).

## Comportamientos del contenedor que conviene conocer

- **`codex exec -s read-only` no tiene sandbox aquí** (el kernel de la VPS no deja que bubblewrap cree
  un namespace de usuario). Las etapas de texto/visión envían el contenido adjunto y no necesitan ejecutar
  comandos, así que funcionan: Codex solo se queda sin herramientas en ellas. Las etapas de agente usan
  `danger-full-access` y se ejecutan normalmente; el aislamiento es el propio contenedor.
- **Chromium con ventana necesita `~/.config` del usuario** (la imagen lo crea; sin eso muere con SIGTRAP).
- **`HEYGEN_CHROME`** fija un solo Chrome (1248) para el perfil de HeyGen, para que el bot (Playwright 1.57)
  y rtex (1.64) no abran el perfil con versiones diferentes.

## Lo que falta para que la VPS genere videos (03/12/2026)

Decisiones de Nei (02/12): la VPS6 es un **sistema independiente** (nada cambia en la spark; no hay "cambio de lado"),
el avatar sale **solo por la API de HeyGen, engine `avatar_iii`**, la transcripción va a **Groq
`whisper-large-v3-turbo`**, y Metricool/Blotato quedan para después.

| Traba | Estado | Qué la destraba |
|---|---|---|
| Bot | ✅ @inemaccvps6bot en línea; entrega en el chat de Nei probada | — |
| Avatar de HeyGen | ❌ cartera de la API de HeyGen con **US$ 0,02**; OAuth de la CLI `heygen` (créditos de la suscripción) caducado, y la CLI no está en la VPS | recargar la cartera **o** `heygen auth login --oauth` (con `HEYGEN_NO_BROWSER=1` la CLI imprime el enlace) en una CLI x86 en la VPS |
| Voz sin GPU | ✅ `inema-voz`: ElevenLabs (clon de Nei), Edge, Kokoro (CPU); Fish sin clave en la VPS | — |
| Video **sin** HeyGen (ensayo) | ✅ `HEYGEN_VIA=imagem`: imagen fija + voz de `inema-voz` en lugar del avatar (`AVATAR_IMAGEM_VOZ` elige el motor); probado el 03/12 en rtex, explicavideo y promoavatar | el predeterminado sigue siendo `api` |
| Transcripción sin GPU | ✅ `inema-whisper-groq` en el 7871 (Groq turbo) para rtex/r7ex/cardshorts; explicavideos y refazvideo por el mismo puerto (`EXPLICA_TRANSCRITOR=residente`, 07/12). Whisper local en CPU descartado (memoria) | — |
| inemavox en refazvideo | ✅ `baixar-vps.py` y `transcrever-vps.py` montados sobre `inemavox/baixar_v1.py` y `transcrever_v1.py` (misma línea de comandos; yt-dlp y 7871), probados el 07/12 | — |
| Descarga de YouTube (refazvideo, boletín del clima) | ❌ "not a bot" en todos los clientes de yt-dlp (default, tv_simply, web_safari, mweb, android_vr — 03/12) | cookies de una cuenta con sesión iniciada en la VPS |
| yt-pub-x3 | ✅ en el contenedor desde el 04/12: hub + panel en el 8090 (Tailscale, usuario `x3`, contraseña en el `.env`), base de datos propia y vacía, **sin canal y en simulación** (`X3_PUBLICAR=0`). El x3 de la spark no cambia | publicar de verdad: elegir los canales de la VPS (salen de la cola de la spark; si no, dos hubs publican en el mismo canal), poner `canais/<canal>.yaml` + login desde el panel y `X3_PUBLICAR=1` |
| Metricool / Blotato | ⏸ después | — |

## Lo que todavía no funciona en la VPS (y por qué)

- **Sin GPU:** Whisper large-v3, voz local (chatterbox), inemaimg/flux e inemavox no se ejecutan
  aquí. Cada uno tiene un sustituto en la caja: transcripción = Groq turbo en el 7871 (Whisper local en CPU fue
  evaluado y descartado el 07/12/2026: demasiada memoria para la VPS), voz = `inema-voz`, imágenes = Codex
  `image_gen`, inemavox = `baixar-vps.py` + `transcrever-vps.py`.
- **YouTube bloquea la VPS6** ("Sign in to confirm you're not a bot", 429 — LIMITES 04/11): afecta
  la descarga de la referencia en refazvideo y la recopilación de algunos motores.
- **yt-pub-x3 de la VPS (04/12/2026)**: `sincronizar.sh` lleva solo el código; `data/`, `entrada/`,
  `canais/*.yaml`, `.env` y logins quedan fuera, para que la cola de la spark nunca vaya a la VPS. Sin
  `canais/<canal>.yaml` el bot entrega como antes (`resolverEntradaX3` solo usa x3 cuando el canal
  existe). Panel: `tailscale serve --bg --tcp 8090 tcp://localhost:8090` en el host, y abrir con el **nombre
  corto** de la máquina en la tailnet (`http://<nome>:8090`, el mismo de `X3_PAINEL_HOST`): x3 rechaza la
  IP y el nombre completo `.ts.net` ("host recusado"). `X3_PAINEL_REDES=172.16.0.0/12` porque la
  conexión llega por el gateway de Docker. Los avisos en Telegram (`avisos.py`) no arrancan aquí.
- **Metricool (MCP)**: las etapas `metricool_*` de eventos necesitan el conector en `~/.codex/config.toml`
  (login de Nei).
- **HeyGen estudio:** el perfil copiado de la spark el 04/11 tumba Chromium (SIGTRAP), dentro y fuera
  de Docker; un perfil nuevo abre normal. Falta que Nei inicie sesión en HeyGen en un perfil nuevo en la VPS (pantalla `:99`).
  Hasta entonces las fases de estudio (promoavatar `estudio`, avatar de explicavideo/rtex/eventos) se detienen ahí.
- **Comando a mano** (`docker compose exec motores …`) no carga el entorno del bot: ejecuta
  `. ~/.local/state/inema-motores/ambiente.sh` antes; si no, el crítico de rtex cae en el `claude` desactivado.
- **Ensayo sin HeyGen:** `docker compose exec -e HEYGEN_VIA=imagem -e AVATAR_IMAGEM_VOZ=edge motores …`
  (elevenlabs | edge | kokoro | fish) — vale para explicavideos `bot/avatar.sh` y `rtex.py fazer`.
- **Telethon**: nunca copiar la sesión de la spark (AUTH_KEY_DUPLICATED tumba las dos).
