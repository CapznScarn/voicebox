// node render.js preview out.jpg t1 t2 ...   |   node render.js video
const {chromium} = require('playwright'), {spawn, spawnSync} = require('child_process'), fs = require('fs'), path = require('path');
const ROOT = path.resolve(__dirname, '../..'), FR = ROOT + '/frames', OUT = ROOT + '/output/3am_delivery_animated.mp4';
async function open(b) { const p = await b.newPage({viewport: {width: 1080, height: 1920}}); p.on('pageerror', e => { console.error(e); process.exit(1); }); await p.goto('file://' + __dirname + '/scene.html'); await p.evaluate(() => document.fonts.load('900 50px Inter')); return p; }
(async () => {
  const [mode, ...a] = process.argv.slice(2), N = 4;
  const total = JSON.parse(fs.readFileSync(__dirname + '/data.js', 'utf8').slice(12, -2)).total, n = Math.round(total * 30);
  if (mode == 'preview') {
    const b = await chromium.launch(), p = await open(b), ts = a.slice(1).map(Number), d = FR + '/pv'; fs.rmSync(d, {recursive: true, force: true}); fs.mkdirSync(d);
    for (let k = 0; k < ts.length; k++) fs.writeFileSync(`${d}/${String(k).padStart(2, '0')}.jpg`, Buffer.from(await p.evaluate(i => jpg(i), Math.round(ts[k] * 30)), 'base64'));
    await b.close(); const cols = Math.min(6, ts.length); spawnSync('ffmpeg', ['-y', '-v', 'error', '-i', d + '/%02d.jpg', '-vf', `scale=330:-1,tile=${cols}x${Math.ceil(ts.length / cols)}`, '-frames:v', '1', a[0]], {stdio: 'inherit'}); return;
  }
  const step = Math.ceil(n / N), segs = await Promise.all([...Array(N).keys()].map(async w => {
    const b = await chromium.launch(), p = await open(b), f = `${FR}/anim${w}.mp4`;
    const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', '30', '-i', '-', '-vf', 'scale=out_range=tv:out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-maxrate', '14M', '-bufsize', '28M', '-threads', '1', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f], {stdio: ['pipe', 'inherit', 'inherit']});
    const done = new Promise((ok, no) => ff.on('close', x => x ? no(Error('ffmpeg')) : ok()));
    for (let i = w * step; i < Math.min(n, (w + 1) * step); i++) if (!ff.stdin.write(Buffer.from(await p.evaluate(i => jpg(i), i), 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
    ff.stdin.end(); await done; await b.close(); return f;
  }));
  fs.writeFileSync(FR + '/anim.txt', segs.map(f => `file '${f}'\n`).join(''));
  const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', FR + '/anim.txt', '-i', ROOT + '/voiceover/3am_anim_mix.flac', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], {stdio: 'inherit'});
  console.log(r.status ? 'FAIL' : OUT, n);
})().catch(e => { console.error(e); process.exit(1); });
