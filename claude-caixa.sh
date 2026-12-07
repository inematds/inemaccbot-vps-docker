#!/bin/sh
# `claude` da caixa (Nei, 07/12/2026: "um repo, Claude ou Codex"). Fica em /usr/local/bin/claude,
# e é para ele que apontam ~/.local/bin/claude (ia_motor) e CLAUDE_BIN (bot).
#   CAIXA_MOTOR=claude → o Claude Code de verdade (/usr/local/bin/claude-real), login pela
#                        assinatura (CLAUDE_CODE_OAUTH_TOKEN no .env da caixa; nunca chave de API).
#   CAIXA_MOTOR=codex  → o aviso que falha alto (claude-desativado), como desde 02/12/2026.
if [ "${CAIXA_MOTOR:-codex}" = claude ]; then
  exec /usr/local/bin/claude-real "$@"
fi
exec /usr/local/bin/claude-desativado "$@"
