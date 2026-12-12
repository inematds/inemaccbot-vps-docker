#!/usr/bin/env python3
"""transcrever_v1.py da VPS: a mesma linha de comando do inemavox/transcrever_v1.py, mas a transcrição vai
para o "Whisper residente" da caixa (127.0.0.1:7871, Groq turbo — o mesmo recurso do rtex/r7ex/cardshorts).
Entra por bind-mount sobre ~/projetos/inemavox/transcrever_v1.py. Nei, 07/12/2026: Whisper local na VPS
descartado (memória); "vamos usar o mesmo recurso dos outros motores".

  python3 transcrever_v1.py --in <URL|arquivo> --outdir <dir> [--src en] [--words]
  (--asr, --whisper-model e --parakeet-model são aceitos e ignorados: quem escolhe o modelo é a 7871)
Saída (igual ao original): <outdir>/transcript.srt, transcript.txt, transcript.json, transcript_summary.json
e, com --words, words.json (lista plana de palavras). Última linha: "OK transcrição -> <outdir> (<motor>)".
"""
import argparse, json, os, subprocess, sys, urllib.request
from pathlib import Path

PORTA = int(os.environ.get('CS_WHISPER_PORTA', '7871'))


def srt_t(s):
    h, m, seg, ms = int(s // 3600), int((s % 3600) // 60), int(s % 60), int(round((s % 1) * 1000)) % 1000
    return f'{h:02d}:{m:02d}:{seg:02d},{ms:03d}'


def fonte(entrada, work):
    """URL → baixa só o áudio (yt-dlp); arquivo → usa como está."""
    if not entrada.startswith(('http://', 'https://')):
        return Path(entrada), Path(entrada).stem
    work.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--no-playlist', '-f', 'bestaudio/best', '--write-info-json',
                        '--no-progress', '-o', str(work / 'source.%(ext)s'), entrada])
    arqs = [p for p in work.glob('source.*') if p.suffix not in ('.json', '.part')]
    if r.returncode != 0 or not arqs:
        print('ERRO: yt-dlp não baixou o áudio (mensagem acima)', file=sys.stderr)
        sys.exit(2)
    titulo = ''
    try:
        titulo = json.loads((work / 'source.info.json').read_text()).get('title', '')
    except Exception:
        pass
    return arqs[0], titulo


def main():
    ap = argparse.ArgumentParser(description='transcrever_v1 (VPS, Whisper residente 7871)')
    ap.add_argument('--in', dest='entrada', required=True)
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--src', default=None)
    ap.add_argument('--words', action='store_true')
    a, _resto = ap.parse_known_args()
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    work = out / 'dub_work'   # dentro da saída: na pasta de cima, um pedido pegava o áudio de outro
    src, titulo = fonte(a.entrada, work)
    work.mkdir(parents=True, exist_ok=True)
    audio = work / 'audio-16k.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-vn', '-ac', '1', '-ar', '16000', '-b:a', '48k',
                    str(audio)], check=True)
    pedido = {'audio': str(audio.resolve()), 'lang': a.src or 'auto', 'words': a.words,
              'prompt': os.environ.get('WHISPER_PROMPT', '')}
    try:
        r = urllib.request.urlopen(urllib.request.Request(f'http://127.0.0.1:{PORTA}/transcrever',
                                   data=json.dumps(pedido).encode(), headers={'Content-Type': 'application/json'}),
                                   timeout=1800)
        res = json.loads(r.read())
    except urllib.error.HTTPError as e:
        print(f'ERRO: Whisper residente {PORTA}: {e.read().decode(errors="replace")[:600]}', file=sys.stderr); sys.exit(3)
    except Exception as e:
        print(f'ERRO: Whisper residente fora do ar na {PORTA} ({e}); confira WHISPER_GROQ=1 no .env da caixa',
              file=sys.stderr); sys.exit(3)
    segs = res.get('segments', [])
    if not segs:
        print('ERRO: transcrição vazia', file=sys.stderr); sys.exit(3)
    linhas = []
    for i, s in enumerate(segs, 1):
        linhas += [str(i), f"{srt_t(s['start'])} --> {srt_t(s['end'])}", s['text'], '']
    (out / 'transcript.srt').write_text('\n'.join(linhas), encoding='utf-8')
    (out / 'transcript.txt').write_text('\n'.join(s['text'] for s in segs), encoding='utf-8')
    (out / 'transcript.json').write_text(json.dumps(segs, indent=2, ensure_ascii=False), encoding='utf-8')
    if a.words:
        (out / 'words.json').write_text(json.dumps([w for s in segs for w in s.get('words', [])], indent=2,
                                                   ensure_ascii=False), encoding='utf-8')
    texto = ' '.join(s['text'] for s in segs)
    desc = texto[:500].rsplit(' ', 1)[0] + '...' if len(texto) > 500 else texto
    (out / 'transcript_summary.json').write_text(json.dumps(
        {'title': titulo, 'description': desc, 'total_segments': len(segs), 'duration_s': round(segs[-1]['end'], 1),
         'language': res.get('language', ''), 'transcriber': res.get('motor', 'residente')},
        indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"OK transcrição -> {out} ({res.get('motor', 'residente')}, {len(segs)} segmentos, idioma {res.get('language', '?')})")


if __name__ == '__main__':
    main()
