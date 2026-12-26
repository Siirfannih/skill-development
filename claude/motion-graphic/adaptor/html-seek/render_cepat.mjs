#!/usr/bin/env node
// Render halaman HTML/SVG deterministik ke MP4 dan hanya memotret frame yang isinya berubah sejak render terakhir.
//   node render_cepat.mjs film.html keluar.mp4 --sampai 90 [--dari 0] [--fps 30] [--ukuran 1920x1080] [--blur blur.json] [--p 6] [--cache DIR] [--tanpa-cache]
//   node render_cepat.mjs film.html --uji --sampai 90      periksa seek(t) bebas dari sisa adegan lain; jalankan sebelum memakai cache
// Kontrak halaman: window.seek(t) menggambar detik t dari nol dan menyembunyikan semua benda adegan lain; window.ready (Promise, opsional).
// Kejadian blur opsional: window.sebelumBlur(t) dan window.sesudahBlur(), mis. untuk menahan kursor tetap tajam.
// blur.json = [[mulai, selesai], ...] detik yang diberi rana 120 derajat (9 sampel, dirata-rata dalam cahaya linear).
// Batas: cache mengenali isi DOM, shadow DOM, dan berkas di folder halaman. Bila ada <canvas>/<video>/<iframe>, atau CSS ditulis lewat insertRule, cache dimatikan otomatis untuk elemen; insertRule harus dimatikan sendiri dengan --tanpa-cache.
// Playwright dicari dari PLAYWRIGHT_DIR (folder berisi package.json); Chrome dari CHROME_BIN; python (cv2, numpy) dari PYTHON_BIN.
import {createRequire} from 'module'; import {pathToFileURL} from 'url'; import {spawn, spawnSync} from 'child_process';
import fs from 'fs'; import os from 'os'; import path from 'path'; import crypto from 'crypto';
const arg = process.argv.slice(2), opsi = {}, pos = [];
for (let i = 0; i < arg.length; i++) if (arg[i].startsWith('--')) { const k = arg[i].slice(2); opsi[k] = ['uji', 'tanpa-cache'].includes(k) ? true : arg[++i]; } else pos.push(arg[i]);
const [hal, out] = pos, FPS = +(opsi.fps || 30), T0 = +(opsi.dari || 0), T1 = +opsi.sampai, [W, H] = (opsi.ukuran || '1920x1080').split('x').map(Number), P = +(opsi.p || Math.max(1, Math.min(6, os.cpus().length - 2)));
if (!hal || !(T1 > T0) || (!out && !opsi.uji)) { console.error('pakai: render_cepat.mjs film.html keluar.mp4 --sampai DETIK  (lihat kepala berkas)'); process.exit(2); }
const {chromium} = createRequire(path.resolve(process.env.PLAYWRIGHT_DIR || process.cwd(), 'package.json'))('playwright');
const FILM = path.resolve(hal), AKAR = path.dirname(FILM), BLUR = opsi.blur ? JSON.parse(fs.readFileSync(opsi.blur)) : [], mulai = Date.now();
const RAM = fs.existsSync('/dev/shm') ? '/dev/shm' : os.tmpdir(), C = opsi.cache || path.join(RAM, 'render-cepat-' + crypto.createHash('md5').update(FILM).digest('hex').slice(0, 10));

// dijalankan di halaman: isi yang benar-benar tampil; bagian display:none dibuang supaya sisa yang tak terlihat tidak mengubah kunci
const ISI = `window.__isi=()=>{const isi=n=>{let o=n.innerHTML,sr='';const J=[];for(const e of n.querySelectorAll('*')){if(J.length&&J[J.length-1].contains(e))continue;if(e.style&&e.style.display==='none'){J.push(e);o=o.replace(e.outerHTML,()=>'');continue}if(e.shadowRoot)sr+='#sr'+isi(e.shadowRoot)}return o+sr};return isi(document.documentElement)};
window.__kunci=ts=>{let s='';for(const t of ts){seek(t);s+=__isi()}let a=0xdeadbeef,b=0x41c6ce57;for(let i=0;i<s.length;i++){const c=s.charCodeAt(i);a=Math.imul(a^c,2654435761);b=Math.imul(b^c,1597334677)}return (a>>>0).toString(16)+(b>>>0).toString(16)+s.length}`;
const buka = async b => {
  const p = await b.newPage({viewport: {width: W, height: H}}); p.on('pageerror', e => { console.error('GAGAL di halaman:', e.stack); process.exit(1); });
  await p.goto(pathToFileURL(FILM).href); await p.evaluate(() => window.ready); await p.evaluate(ISI);
  await p.evaluate(([a, z]) => { for (let u = a; u < z; u += .5) seek(u); }, [T0, T1]);      // urutan tetap: atribut lahir dalam urutan yang sama di semua proses
  return p;
};
const chrome = () => chromium.launch(process.env.CHROME_BIN ? {executablePath: process.env.CHROME_BIN} : {});

if (opsi.uji) {
  const b = await chrome(), A = await buka(b), B = await buka(b), T = []; for (let t = T0 + .1; t < T1; t += Math.max(.1, (T1 - T0) / 150)) T.push(+t.toFixed(3));
  const lihat = (p, t) => p.evaluate(t => { seek(t); return __isi(); }, t), X = new Map(), salah = [];
  for (const t of T) X.set(t, await lihat(A, t));
  for (const t of [...T].sort((a, b) => Math.sin(a * 99) - Math.sin(b * 99))) { const y = await lihat(B, t), x = X.get(t); if (x !== y) { let i = 0; while (x[i] === y[i]) i++; salah.push([t, x.slice(Math.max(0, i - 80), i + 60).replace(/\s+/g, ' ')]); } }
  await b.close(); salah.sort((a, b) => a[0] - b[0]);
  for (const [t, s] of salah.slice(0, 12)) console.log(`  ${t} dtk berbeda bila didatangi dari waktu lain, sekitar: ${s}`);
  console.log(salah.length ? `UJI GAGAL: ${salah.length} dari ${T.length} waktu menyimpan sisa adegan lain` : `UJI LULUS: ${T.length} waktu sama dari arah mana pun`); process.exit(salah.length ? 1 : 0);
}

fs.mkdirSync(C, {recursive: true, mode: 0o700});
{ const s = fs.lstatSync(C); if (!s.isDirectory() || (process.getuid && s.uid !== process.getuid()) || (!opsi.cache && s.mode & 0o077)) { console.error(`GAGAL: folder cache ${C} bukan milik pengguna ini atau terbuka untuk orang lain`); process.exit(1); } }
const kerja = fs.mkdtempSync(path.join(RAM, 'render-cepat-kerja-')); process.on('exit', () => fs.rmSync(kerja, {recursive: true, force: true}));
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(130));
const h = crypto.createHash('md5').update([W, H].join()), jalan = d => { for (const e of fs.readdirSync(d, {withFileTypes: true}).sort((a, b) => a.name < b.name ? -1 : 1)) { const f = path.join(d, e.name); if (e.isDirectory()) { if (e.name !== 'node_modules' && !e.name.startsWith('.')) jalan(f); } else if (/\.(css|html|png|jpe?g|webp|gif|avif|svg|ttf|otf|woff2?)$/i.test(e.name)) { const s = fs.statSync(f); h.update(path.relative(AKAR, f)); s.size > 5e6 ? h.update(`${s.size}:${s.mtimeMs}`) : h.update(fs.readFileSync(f)); } } };
jalan(AKAR); const dasar = h.digest('hex');       // aset di luar folder halaman tidak terlihat di sini
const GAB = `import sys,os,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);L=((np.arange(256)/255)**2.2).astype(np.float32)
def f(l):
    q=l.rstrip('\\n').split('|');s=0
    for p in q[1:]:s=s+L[cv2.imread(p)];os.remove(p)
    cv2.imwrite(q[1]+'.t.png',((s/(len(q)-1))**(1/2.2)*255+.5).astype(np.uint8),[16,1]);os.replace(q[1]+'.t.png',q[0])
with ThreadPoolExecutor(3) as e:
    for r in [e.submit(f,l) for l in sys.stdin]:r.result()
`;
const gab = spawn(process.env.PYTHON_BIN || 'python3', ['-c', GAB], {stdio: ['pipe', 'inherit', 'inherit']}), tutup = new Promise(r => gab.on('exit', r));
const N = Math.round((T1 - T0) * FPS), nama = Array(N), dibuat = new Set(); let baru = 0, ulang = 0, next = 0, cacheMati = !!opsi['tanpa-cache'];
await Promise.all([...Array(P)].map(async () => {
  const b = await chrome(), p = await buka(b), cdp = await p.context().newCDPSession(p);
  if (!cacheMati && await p.evaluate(() => !!document.querySelector('canvas,video,iframe'))) { cacheMati = true; console.log('ada canvas/video/iframe: isinya tidak terbaca dari DOM, cache dimatikan'); }
  while (next < N) {
    const i0 = next; next = Math.min(N, next + 12);
    for (let i = i0; i < Math.min(N, i0 + 12); i++) {
      const t = T0 + i / FPS, f = BLUR.some(([a, z]) => t >= a - 1e-6 && t <= z + 1e-6), ts = f ? [...Array(9)].map((_, j) => t + (j - 4) / (27 * FPS)) : [t];
      if (f) await p.evaluate(t => { window.sesudahBlur?.(); seek(t); window.sebelumBlur?.(t); }, t);
      const k = cacheMati ? `${process.pid}-${i}` : await p.evaluate(ts => __kunci(ts), ts), g = path.join(C, crypto.createHash('md5').update(dasar + ts.length + k).digest('hex') + '.png'); nama[i] = g;
      if (dibuat.has(g) || fs.existsSync(g)) ulang++; else {
        dibuat.add(g); baru++; const r = [];
        for (const u of ts) { await p.evaluate(u => seek(u), u); const d = await cdp.send('Page.captureScreenshot', {format: 'png', optimizeForSpeed: true}), x = path.join(kerja, `${i}_${r.length}.png`); fs.writeFileSync(x, Buffer.from(d.data, 'base64')); r.push(x); }
        f ? gab.stdin.write([g, ...r].join('|') + '\n') : fs.renameSync(r[0], g);
      }
      if (f) await p.evaluate(() => window.sesudahBlur?.());
    }
  }
  await b.close();
}));
gab.stdin.end(); if (await tutup) { console.error('GAGAL: penggabung blur berhenti'); process.exit(1); }
fs.writeFileSync(kerja + '/urut.txt', nama.map(g => `file '${g}'\nduration ${1 / FPS}`).join('\n') + '\n');
const r = spawnSync('ffmpeg', ['-nostdin', '-v', 'error', '-y', '-r', String(FPS), '-f', 'concat', '-safe', '0', '-i', kerja + '/urut.txt', '-r', String(FPS), '-frames:v', String(N), '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], {stdio: 'inherit'});
const pakai = new Set(nama), sisa = fs.readdirSync(C).filter(f => f.endsWith('.png')).map(f => path.join(C, f)); if (cacheMati) for (const g of pakai) fs.rmSync(g, {force: true});
else { let besar = 0; const lama = sisa.map(f => [f, fs.statSync(f)]); for (const [, s] of lama) besar += s.size; for (const [f, s] of lama.filter(q => !pakai.has(q[0])).sort((a, b) => a[1].mtimeMs - b[1].mtimeMs)) { if (besar < 4e9) break; fs.rmSync(f, {force: true}); besar -= s.size; } }
console.log(`${N} frame: ${baru} dipotret, ${ulang} dari cache; ${((Date.now() - mulai) / 1000).toFixed(0)} dtk`); process.exit(r.status ?? 1);
