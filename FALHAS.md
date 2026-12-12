# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 12/12/2026 | revisão: `ocupado.sh` contava Xvfb, supercronic e servidores como trabalho (nunca dizia `livre`) e dizia parada quando o Docker falhava | ignora os processos fixos; erro do Docker sai com 1 | prompt |
| 12/12/2026 | instalação nova: o container nem iniciava (`read-only file system`): o compose monta `gen-imagem.py` dentro de `~/.claude/skills`, que é somente leitura, e o arquivo não existia no host | `preparar-clone.sh` cria o arquivo-alvo | infra |
| 12/12/2026 | instalação nova: `/explicavideo` não renderizava (fila `gpu-fila` e navegador ARM apontados para arquivos que só existem na máquina de origem) | `compose.nova.yaml` com `inema-vaga` e o navegador da própria imagem | prompt |
| 12/12/2026 | instalação nova: `enviar_bot_v3.mjs` depende de um bot privado; `/rtex` e `/r7ex` caíam na entrega | `enviar-bot.mjs`, pelo bot da caixa | prompt |
| 12/12/2026 | instalação nova: sem `cardshorts` nem `biblioteca-sons`, o som do `/explicavideo` falhava depois do avatar pago | clone do `cardshorts` e `inema-efeitos` na partida | prompt |
| 07/12/2026 | `env.bot.exemplo` passou a `/home/inema` fixo; `preparar-clone.sh nova` com motores de home legado gerava bot e caixa em caminhos diferentes (achado pelo revisor, antes de alguém instalar) | sed do home no `.env` do bot + aviso no `diagnostico.sh` | prompt |
| 07/12/2026 | VPS7: `inemavox/` criada como root pelo Docker (o `sincronizar.sh` não criava os alvos do bind-mount) | `mkdir`+`touch` antes do `chown` no `sincronizar.sh` | infra |
| 07/12/2026 | README marcava ✅ "explicavideos com transcriber ≠ whisper-local", mas o bot (`explicavideos/bot/configs.py`) grava sempre `whisper-local` e o container não tem `whisper`: o render v1 do `/explicavideo` e do refazvideo cairia na transcrição | `EXPLICA_TRANSCRITOR=residente` no compose passa por cima do config e usa a 7871 | infra |
| 07/12/2026 | refazvideo chamava `inemavox/transcrever_v1.py` (Whisper GPU), inexistente na VPS; a 7871 forçava `language=pt` para áudio em inglês | `transcrever-vps.py` no mesmo caminho por bind-mount; `lang: "auto"` no servidor | infra |
