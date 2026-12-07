#!/usr/bin/env python3
"""inema-whisper-groq — o "Whisper residente" da VPS6 (sem GPU), na mesma porta e no mesmo contrato do
inemavox/whisper_daemon.py, transcrevendo pelo Groq whisper-large-v3-turbo (Nei, 02/12/2026: liberou Groq
para a VPS6, pediu o menor custo; US$ 0,04/h). Whisper local em CPU foi avaliado e descartado (Nei, 07/12/2026:
precisa de memória demais na VPS).

  GET  /saude  -> {"ok": true, "modelo": "groq whisper-large-v3-turbo"}
  POST /transcrever {"audio": caminho, "lang": "pt" | "auto", "words": true, "prompt": "nomes próprios"}
       -> {"language": ..., "segments": [{"start","end","text","words":[{"word","start","end"}]}], "motor": ...}

Quem usa: rtex/r7ex/cardshorts (procuram 127.0.0.1:7871 antes do Whisper local), o transcrever_v1.py da VPS
(refazvideo) e o explicavideos com EXPLICA_TRANSCRITOR=residente.
A chave GROQ_API_KEY é lida em runtime dos .env de ~/.config/inema (nunca impressa).
Liga: o entrypoint sobe quando WHISPER_GROQ=1 (padrão do compose da VPS).
"""
import json, os, re, subprocess, sys, tempfile, uuid, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MODELO = os.environ.get('WHISPER_GROQ_MODELO', 'whisper-large-v3-turbo')
ENVS = [os.environ.get('GROQ_ENV_PATH', ''), str(Path.home() / '.config/inema/.env'),
        str(Path.home() / '.config/inema/openpcbotv2.env')]
LIMITE_GROQ = 20 * 1024 * 1024   # o Groq recusa arquivo grande; acima disso vai em mp3 mono 16 kHz 32 kbps


def chave():
    if os.environ.get('GROQ_API_KEY', '').strip():
        return os.environ['GROQ_API_KEY'].strip()
    for f in filter(None, ENVS):
        try:
            for linha in Path(f).read_text().splitlines():
                m = re.match(r'\s*GROQ_API_KEY\s*=\s*(.+?)\s*$', linha)
                if m and m.group(1).strip('"\' '):
                    return m.group(1).strip('"\' ')
        except OSError:
            pass
    raise RuntimeError('GROQ_API_KEY ausente em ~/.config/inema')


def _cabe_no_groq(audio, tmp):
    """Devolve um arquivo que cabe no limite do Groq (áudio longo de referência passa de 25 MB)."""
    if Path(audio).stat().st_size <= LIMITE_GROQ:
        return audio
    menor = Path(tmp) / 'groq.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(audio), '-vn', '-ac', '1', '-ar', '16000',
                    '-b:a', '32k', str(menor)], check=True)
    if menor.stat().st_size > LIMITE_GROQ:
        raise RuntimeError(f'áudio longo demais para o Groq ({menor.stat().st_size // 2**20} MB em 32 kbps)')
    return menor


def _por_segmento(pals, brutos, words):
    segs = []
    for s in brutos:
        item = {'start': round(s['start'], 3), 'end': round(s['end'], 3), 'text': s.get('text', '').strip()}
        if words:
            item['words'] = [w for w in pals if s['start'] - 0.01 <= w['start'] < s['end'] + 0.01]
        segs.append(item)
    if words:   # palavra que caiu entre segmentos vai para o último segmento que começou antes dela
        usadas = {id(w) for s in segs for w in s['words']}
        for w in pals:
            if id(w) not in usadas and segs:
                alvo = max((s for s in segs if s['start'] <= w['start']), key=lambda s: s['start'], default=segs[0])
                alvo['words'].append(w)
        for s in segs:
            s['words'].sort(key=lambda w: w['start'])
    return segs


def groq(audio, lang, words, prompt):
    with tempfile.TemporaryDirectory() as tmp:
        arq = _cabe_no_groq(audio, tmp)
        b = '----gq' + uuid.uuid4().hex
        campos = {'model': MODELO, 'response_format': 'verbose_json', 'temperature': '0'}
        if (lang or 'pt') != 'auto':   # "auto" = o Groq detecta (referência em inglês do refazvideo); sem lang = pt
            campos['language'] = lang or 'pt'
        if prompt:
            campos['prompt'] = prompt[:800]
        corpo = b''
        for k, v in campos.items():
            corpo += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for g in (['word', 'segment'] if words else ['segment']):
            corpo += f'--{b}\r\nContent-Disposition: form-data; name="timestamp_granularities[]"\r\n\r\n{g}\r\n'.encode()
        corpo += (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{Path(arq).name}"\r\n'
                  f'Content-Type: application/octet-stream\r\n\r\n').encode() + Path(arq).read_bytes() + f'\r\n--{b}--\r\n'.encode()
    req = urllib.request.Request('https://api.groq.com/openai/v1/audio/transcriptions', data=corpo, method='POST',
                                 headers={'Authorization': f'Bearer {chave()}', 'Content-Type': f'multipart/form-data; boundary={b}',
                                          'User-Agent': 'inema-whisper-groq'})
    r = json.loads(urllib.request.urlopen(req, timeout=600).read())
    pals = [{'word': w['word'].strip(), 'start': round(w['start'], 3), 'end': round(w['end'], 3)}
            for w in r.get('words', []) if w.get('word', '').strip()]
    return {'language': r.get('language', lang), 'segments': _por_segmento(pals, r.get('segments', []), words),
            'motor': f'groq {MODELO}'}


def transcrever(audio, lang, words, prompt=''):
    return groq(audio, lang, words, prompt)


class H(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        d = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(d)))
        self.end_headers(); self.wfile.write(d)

    def do_GET(self):
        self._json(200, {'ok': True, 'modelo': f'groq {MODELO}'}) if self.path == '/saude' else self._json(404, {'erro': 'rota'})

    def do_POST(self):
        if self.path != '/transcrever':
            return self._json(404, {'erro': 'rota'})
        try:
            req = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            self._json(200, transcrever(req['audio'], req.get('lang'), bool(req.get('words')), req.get('prompt') or ''))
        except Exception as e:
            self._json(500, {'erro': str(e)[:600]})

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    porta = int(sys.argv[sys.argv.index('--porta') + 1]) if '--porta' in sys.argv else 7871
    ThreadingHTTPServer(('127.0.0.1', porta), H).serve_forever()
