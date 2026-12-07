#!/usr/bin/env python3
"""baixar_v1.py da VPS: a mesma linha de comando do inemavox/baixar_v1.py, sem o inemavox (28 GB, GPU).
Entra por bind-mount sobre ~/projetos/inemavox/baixar_v1.py (o refazvideo e os playbooks não mudam).

  python3 baixar_v1.py --url <URL> --outdir <dir> [--quality 1080p|720p|480p|best]
  python3 baixar_v1.py --local-file <arquivo> --outdir <dir>
Saída: <outdir>/video.mp4 (H.264 + AAC quando o site oferece). Última linha: "OK video -> <caminho> <altura>p".
Erro do yt-dlp sai inteiro no stderr (o refazvideo precisa ver "Sign in to confirm you're not a bot"), código 2.
"""
import argparse, shutil, subprocess, sys
from pathlib import Path

FORMATOS = {
    '1080p': 'bestvideo[height<=1080][vcodec*=avc][ext=mp4]+bestaudio[acodec*=mp4a][ext=m4a]/bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]/best',
    '720p': 'bestvideo[height<=720][vcodec*=avc][ext=mp4]+bestaudio[acodec*=mp4a][ext=m4a]/bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best[height<=720]/best',
    '480p': 'bestvideo[height<=480][vcodec*=avc][ext=mp4]+bestaudio[acodec*=mp4a][ext=m4a]/bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=480]+bestaudio/best[height<=480]/best',
    'best': 'bestvideo[vcodec*=avc][ext=mp4]+bestaudio[acodec*=mp4a][ext=m4a]/bestvideo[ext=mp4]+bestaudio[ext=m4a]/bestvideo+bestaudio/best',
}


def altura(arq):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=height',
                        '-of', 'csv=p=0', str(arq)], capture_output=True, text=True)
    return int(r.stdout.strip() or 0)


def main():
    ap = argparse.ArgumentParser(description='baixar_v1 (VPS, sem inemavox)')
    ap.add_argument('--url')
    ap.add_argument('--local-file', dest='local_file')
    ap.add_argument('--outdir', required=True)
    ap.add_argument('--quality', default='1080p', choices=list(FORMATOS))
    a, _resto = ap.parse_known_args()   # opções extras do original são aceitas e ignoradas
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    destino = out / 'video.mp4'
    if a.local_file:
        src = Path(a.local_file)
        if src.suffix.lower() == '.mp4':
            shutil.copyfile(src, destino)
        else:
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-c:v', 'libx264', '-c:a', 'aac', str(destino)], check=True)
    elif a.url:
        cmd = [sys.executable, '-m', 'yt_dlp', '--no-playlist', '-f', FORMATOS[a.quality],
               '--merge-output-format', 'mp4', '-o', str(out / 'video.%(ext)s'),
               '--write-info-json', '--no-progress', a.url]
        r = subprocess.run(cmd)
        if r.returncode != 0 or not destino.exists():
            print('ERRO: yt-dlp não baixou o vídeo (mensagem acima)', file=sys.stderr)
            sys.exit(2)
    else:
        ap.error('informe --url ou --local-file')
    h = altura(destino)
    if a.quality == '1080p' and h and h < 1080:
        print(f'AVISO: veio {h}p (o site não ofereceu 1080p neste formato)', file=sys.stderr)
    print(f'OK video -> {destino} {h}p')


if __name__ == '__main__':
    main()
