#!/usr/bin/env python3
"""inema-codex-ia — versão "da caixa" dos ia.yaml dos motores, sem mexer nos repos.

Cada motor (rtex/producao, eventosextremospub/auto, finviral/auto…) escolhe o
provedor por etapa no seu ia.yaml, e o ia_motor.py aceita trocar o arquivo pela
variável INEMA_IA_CONFIG_<REPO>_<PASTA>. Este script lê o ia.yaml de cada repo,
grava uma cópia no motor da caixa e imprime as variáveis (formato `export K=V`)
para o entrypoint carregar antes de subir bot e timers.

Motor da caixa (CAIXA_MOTOR, Nei 07/12/2026: "um repo, Claude ou Codex"):
  codex   TODA etapa em assinatura/codex (como desde 02/12/2026). Modelo/esforço viram
          o nível EXECUTOR quando a etapa era Claude ou API; sai `claude_dir` e sai
          `alternativa` (a reserva era o Claude).
  claude  etapa de texto/visão/agente em assinatura/claude (nível EXECUTOR quando não era
          Claude; a etapa já Claude fica como está). Etapa de IMAGEM e de MCP fica no Codex
          (image_gen e o conector Metricool só existem lá). Sai `claude_dir` (a caixa tem uma conta
          só). Reserva: o Codex no nível EXECUTOR, se o modelos.env tiver o modelo.
API continua proibida: nada aqui liga `api.autorizada`.

Uso: inema-codex-ia [--motor codex|claude] <raiz-dos-projetos> <pasta-de-saida> <repo/pasta> [...]
"""
import os
import re
import sys
from pathlib import Path

import yaml


def modelos_env():
    env = {}
    arq = Path(os.environ.get('INEMA_MODELOS_ENV', Path.home() / '.config/inema/modelos.env'))
    try:
        for linha in arq.read_text().splitlines():
            m = re.match(r'\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$', linha)
            if m:
                env[m.group(1)] = m.group(2).strip('"\'')
    except OSError:
        pass
    return env


def codexizar(d):
    for etapa in (d.get('etapas') or {}).values():
        if not isinstance(etapa, dict):
            continue
        era_codex = etapa.get('tipo') == 'assinatura' and etapa.get('motor') == 'codex'
        etapa['tipo'] = 'assinatura'
        etapa['motor'] = 'codex'
        if not era_codex:
            etapa['modelo'] = 'EXECUTOR'
            etapa['esforco'] = 'EXECUTOR'
        etapa.pop('claude_dir', None)
        etapa.pop('alternativa', None)
        if etapa.get('max_tokens') is None:
            etapa['max_tokens'] = 12000
    return d


def claudizar(d, env=None):
    env = modelos_env() if env is None else env
    reserva = env.get('INEMA_CODEX_EXECUTOR', '')
    for etapa in (d.get('etapas') or {}).values():
        if not isinstance(etapa, dict):
            continue
        # image_gen só existe no Codex; o conector MCP (Metricool) da caixa está no ~/.codex/config.toml.
        if etapa.get('capacidade') in ('imagem', 'mcp'):
            era_codex = etapa.get('tipo') == 'assinatura' and etapa.get('motor') == 'codex'
            etapa['tipo'], etapa['motor'] = 'assinatura', 'codex'
            if not era_codex:
                etapa['modelo'] = etapa['esforco'] = 'EXECUTOR'
            etapa.pop('claude_dir', None)
            etapa.pop('alternativa', None)
            continue
        era_claude = etapa.get('tipo') == 'assinatura' and etapa.get('motor') == 'claude'
        etapa['tipo'], etapa['motor'] = 'assinatura', 'claude'
        if not era_claude:
            etapa['modelo'] = etapa['esforco'] = 'EXECUTOR'
        etapa.pop('claude_dir', None)
        etapa.pop('alternativa', None)
        if reserva and etapa.get('capacidade') in ('texto', 'visao'):
            etapa['alternativa'] = {'motor': 'codex', 'modelo': reserva,
                                    'esforco': env.get('INEMA_CODEX_EXECUTOR_EFFORT') or 'medium'}
        if etapa.get('max_tokens') is None:
            etapa['max_tokens'] = 12000
    return d


def ajustar_caminhos(no):
    """Caminho que não existe nesta caixa: as chaves vêm de ~/.config/inema/.env e a conta do Codex é a única da caixa."""
    if isinstance(no, dict):
        if no.get('arquivo_chaves') and not Path(no['arquivo_chaves']).expanduser().exists():
            no['arquivo_chaves'] = str(Path.home() / '.config/inema/.env')
        if no.get('codex_home') and not Path(no['codex_home']).expanduser().is_dir():
            no.pop('codex_home')
        for v in no.values():
            ajustar_caminhos(v)
    elif isinstance(no, list):
        for v in no:
            ajustar_caminhos(v)
    return no


def main(argv):
    motor = 'codex'
    if len(argv) > 2 and argv[1] == '--motor':
        motor = argv[2]
        argv = [argv[0]] + argv[3:]
    if motor not in ('codex', 'claude') or len(argv) < 4:
        print(__doc__, file=sys.stderr)
        return 2
    converter = codexizar if motor == 'codex' else claudizar
    raiz, saida = Path(argv[1]), Path(argv[2])
    saida.mkdir(parents=True, exist_ok=True)
    for alvo in argv[3:]:
        origem = raiz / alvo / 'ia.yaml'
        if not origem.exists():
            print(f'# {alvo}: sem ia.yaml, pulado', file=sys.stderr)
            continue
        d = ajustar_caminhos(converter(yaml.safe_load(origem.read_text())))
        repo, pasta = Path(alvo).parts[0], Path(alvo).parts[-1]
        destino = saida / f'{repo}-{pasta}.yaml'
        destino.write_text(f'# GERADO por inema-codex-ia --motor {motor} a partir de {origem} — não editar\n'
                           + yaml.safe_dump(d, allow_unicode=True, sort_keys=False))
        chave = 'INEMA_IA_CONFIG_' + re.sub(r'[^A-Z0-9]', '_', (repo + '_' + pasta).upper())
        print(f'export {chave}={destino}')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
