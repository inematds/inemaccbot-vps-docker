# FALHAS

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 07/12/2026 | README marcava ✅ "explicavideos com transcriber ≠ whisper-local", mas o bot (`explicavideos/bot/configs.py`) grava sempre `whisper-local` e o container não tem `whisper`: o render v1 do `/explicavideo` e do refazvideo cairia na transcrição | `EXPLICA_TRANSCRITOR=residente` no compose passa por cima do config e usa a 7871 | infra |
| 07/12/2026 | refazvideo chamava `inemavox/transcrever_v1.py` (Whisper GPU), inexistente na VPS; a 7871 forçava `language=pt` para áudio em inglês | `transcrever-vps.py` no mesmo caminho por bind-mount; `lang: "auto"` no servidor | infra |
