// enviar-bot.mjs — entrega o arquivo na conversa do dono, pelo bot DESTA instalação (token e chat do inemaccbot/.env).
// Entra pelo compose.nova.yaml por cima dos enviar_bot_v3.mjs do rtex, r7ex e refazvideo, que dependem de um bot privado.
// Mesma linha de comando e mesmo recibo: node enviar_bot_v3.mjs <arquivo> "<legenda>" [--dry-run] → <arquivo>.envio-v3.json
// Acima de 49 MB (limite do Telegram), manda cópia 720p; se ainda passar, só a mensagem com o caminho.
import { execFileSync } from 'node:child_process';
import { existsSync, openAsBlob, readFileSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { basename } from 'node:path';

const [arquivo, legenda = ''] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
if (!arquivo || !existsSync(arquivo)) throw new Error(`Arquivo não encontrado: ${arquivo}`);
const recibo = `${arquivo}.envio-v3.json`;
if (existsSync(recibo)) { console.log('já enviado:', readFileSync(recibo, 'utf8')); process.exit(0); }

const qaArq = [arquivo, arquivo.replace(/-(720p|bot)(?=\.mp4$)/, '')].map((f) => `${f}.qa.json`).find((f) => existsSync(f));
const qa = qaArq ? JSON.parse(readFileSync(qaArq, 'utf8')) : null;
// aceito_pela_regra: nota suficiente depois de várias tentativas; o vídeo segue para publicação, então não é reprovado
const selo = !qa ? '' : qa.ok === false && qa.aceito_pela_regra ? `🟡 Nota ${qa.aceito_pela_regra.nota} na conferência: aceito pela regra de nota, não refaça.\n\n`
  : qa.ok === false ? `🔴 REPROVADO NA CONFERÊNCIA: ${qa.motivo || 'ver relatório'}\n\n` : qa.aviso ? `🟡 Aviso: ${qa.aviso}\n\n` : '';
const texto = (selo + legenda).slice(0, 1024);
if (process.argv.includes('--dry-run')) { console.log(`[dry-run] ${arquivo}\n${texto}`); process.exit(0); }

const env = readFileSync(`${homedir()}/projetos/inemaccbot/.env`, 'utf8');
const valor = (n) => (env.match(new RegExp(`^${n}=(.*)$`, 'm'))?.[1] ?? '').trim().replace(/^['"]|['"]$/g, '');
const token = valor('BOT_TOKEN');
const chat = valor('ALLOWED_CHAT_IDS').split(',').map((s) => s.trim()).find((s) => s && s !== '0');
if (!token || !chat) throw new Error('bot sem token ou sem dono: ponha BOT_TOKEN no inemaccbot/.env e mande /ping ao bot');

const chamar = async (metodo, corpo) => {
  const r = await fetch(`https://api.telegram.org/bot${token}/${metodo}`, { method: 'POST', signal: AbortSignal.timeout(540_000), ...corpo })
    .catch((e) => { throw new Error(`Telegram sem resposta: ${e.name}`); });   // nunca a URL: ela leva o token
  const j = await r.json();
  if (!j.ok) throw new Error(`Telegram ${j.error_code} ${j.description}`);
  return j.result.message_id;
};
const mb = (f) => statSync(f).size / 1048576;
const ext = arquivo.toLowerCase().split('.').pop();
let envio = arquivo;
if (ext === 'mp4' && mb(arquivo) > 49) {
  envio = arquivo.replace(/\.mp4$/i, '-720p.mp4');
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', arquivo, '-vf', "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'", '-c:v', 'libx264',
    '-b:v', '850k', '-maxrate', '1100k', '-bufsize', '2200k', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', envio], { timeout: 1_800_000 });
}
let id;
if (mb(envio) > 49) {
  id = await chamar('sendMessage', { headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text: `${texto}\n\nArquivo grande demais para o Telegram. Está no servidor: ${arquivo}` }) });
} else {
  const [metodo, campo] = ext === 'mp4' ? ['sendVideo', 'video'] : ['jpg', 'jpeg', 'png'].includes(ext) ? ['sendPhoto', 'photo'] : ['sendDocument', 'document'];
  const fd = new FormData();
  fd.set('chat_id', chat); fd.set('caption', texto);
  if (campo === 'video') {
    const [w, h, d] = execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:format=duration',
      '-of', 'default=nw=1:nk=1', envio], { encoding: 'utf8' }).trim().split('\n');
    fd.set('supports_streaming', 'true'); fd.set('width', w); fd.set('height', h); fd.set('duration', String(Math.round(Number(d))));
  }
  fd.set(campo, await openAsBlob(envio), basename(envio));
  id = await chamar(metodo, { body: fd });
}
writeFileSync(recibo, JSON.stringify({ message_id: id, at: new Date().toISOString(), bytes: statSync(envio).size }, null, 2));
console.log('enviado message_id', id);
