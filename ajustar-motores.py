#!/usr/bin/env python3
"""Gera em gerado/ as cópias dos motores que trazem caminho fixo de navegador ou de Playwright.
O compose.nova.yaml monta essas cópias por cima; os clones não mudam. Roda pelo preparar-clone.sh."""
import re
import sys
from pathlib import Path

pasta = Path(__file__).resolve().parent
projetos = pasta.parent
destino = pasta / 'gerado'
destino.mkdir(exist_ok=True)

for nome in ('produce_blocks.py', 'check_layouts.py'):
    texto = (projetos / 'explicavideos/engine' / nome).read_text()
    novo, n = re.subn(r"(['\"]HYPERFRAMES_BROWSER_PATH['\"]\s*:\s*)(['\"]).*?\2",
                      r"\1os.environ['HYPERFRAMES_BROWSER_PATH']", texto)
    if not n:
        print(f'aviso: {nome} não fixa mais o navegador; segue como está', file=sys.stderr)
    (destino / nome).write_text(novo)   # grava no mesmo arquivo: a montagem da caixa no ar continua valendo

texto = (projetos / 'refazvideo/ferramentas/telas_pt/render.mjs').read_text()
novo, n = re.subn(r"(['\"])/home/[A-Za-z0-9_.-]+/\.npm-global/lib/node_modules/playwright\1",
                  "`${process.env.HOME}/projetos/inemaccbot/node_modules/playwright`", texto)
if not n:
    print('aviso: telas_pt/render.mjs não fixa mais o Playwright; segue como está', file=sys.stderr)
(destino / 'telas-render.mjs').write_text(novo)
print('gerado: produce_blocks.py, check_layouts.py, telas-render.mjs')
