import React from 'react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { CURVE } from '../lib/curves';
import { huruf, ukuran, warna } from '../tema';
import type { KT } from '../tipe';

// Kinetic typography. Satu peran = satu gerak di seluruh video (Lantai A9a):
// r1/lead  = kata muncul per kata di detiknya, naik 8 px dalam 4 f (CURVE.reveal), ditumpuk per baris (kartu 92 T1)
// r2/r6    = hantam: skala 1,14 -> 1 + blur gerak 6 -> 0 px dalam 7 f (CURVE.land)
// kotak    = kotak sorot merah dan katanya terbuka bersama lewat satu sapuan dari kiri, 4 f (kartu 48 T1)
// giant    = tahun raksasa, digit berputar dari angka asal ke angka tujuan lalu mendarat (kartu 92 T2)
// Keluar: potong di detik `sampai` (tanpa fade), seperti kiblat.
const warnaDari = (w?: KT['warna']) => (w ? (warna as Record<string, string>)[w] : warna.putih);

export const TeksKT: React.FC<{ k: KT }> = ({ k }) => {
  const frame = useCurrentFrame(); // lokal: 0 = k.dari
  const { fps } = useVideoConfig();
  const t = frame / fps + k.dari;
  const size = k.ukuran ?? (ukuran as Record<string, number>)[k.peran === 'kotak' ? 'r1' : k.peran];
  const anchorX = k.jangkar === 'tengah' ? '-50%' : k.jangkar === 'kanan' ? '-100%' : '0%';
  const base: React.CSSProperties = {
    position: 'absolute', left: k.x, top: k.y, transform: `translateX(${anchorX})`, fontFamily: huruf, color: warnaDari(k.warna),
    whiteSpace: 'nowrap', lineHeight: 1.02, textShadow: k.layar ? '0 0 18px rgba(150,210,255,0.85), 0 0 60px rgba(90,170,255,0.55)' : k.bayang ? '0 2px 22px rgba(0,0,0,0.42)' : undefined,
    mixBlendMode: k.layar ? 'screen' : undefined,
    textAlign: k.jangkar === 'tengah' ? 'center' : k.jangkar === 'kanan' ? 'right' : 'left',
  };

  if (k.peran === 'r1' || k.peran === 'lead') {
    const baris: { w: string; t: number; redup?: boolean }[][] = [];
    (k.kata ?? []).forEach((x) => { const b = x.baris ?? 0; (baris[b] ||= []).push(x); });
    return (
      <div style={{ ...base, fontSize: size, fontWeight: k.peran === 'lead' ? 500 : 700, letterSpacing: k.peran === 'lead' ? '-0.015em' : '-0.022em' }}>
        {baris.map((b, i) => (
          <div key={i}>
            {b.map((x, j) => {
              const lf = (t - x.t) * fps;
              const p = CURVE.reveal(Math.min(1, Math.max(0, (lf + 1) / 4))); // frame pertama sudah terlihat (Lantai D22)
              return (
                <span key={j} style={{ display: 'inline-block', opacity: lf < 0 ? 0 : k.penuh ? 1 : p, transform: `translateY(${interpolate(p, [0, 1], [8, 0])}px)`, color: x.redup ? warna.redup : undefined, marginRight: '0.24em' }}>
                  {x.w}
                </span>
              );
            })}
          </div>
        ))}
      </div>
    );
  }

  if (k.peran === 'napas') {
    // kanvas napas (D-25): 1-3 kata tajam di kanvas solid. Gerak dipilih per fungsi kata (audit 24 Nov):
    // bawaan = potong keras 2 f · slab = potong keras tanpa gerak, kata selebar frame (kartu 85 T1)
    // huruf = huruf mendarat satu per satu dengan blur gerak (kartu 87 T2) · kata = tiap kata menghantam di detik ucapnya
    const txt = k.teks ?? '';
    const ai = k.aksen ? txt.indexOf(k.aksen) : -1;
    const redup = k.redupDari != null && t >= k.redupDari;
    const warnaRedup = k.warna === 'tinta' ? warna.redupTinta : warna.redup;
    const nHuruf = txt.replace(/\s/g, '').length;
    const langkah = Math.min(1.2, 9 / Math.max(1, nHuruf)); // seluruh kata mendarat <= ±15 f
    let pos = 0; let nKata = 0; let nH = 0;
    const baris = txt.split('\n').map((ln, bi) => {
      const out: React.ReactNode[] = [];
      ln.split(/(\s+)/).forEach((tok, ti) => {
        const awal = pos; pos += tok.length;
        if (!tok) return;
        if (/^\s+$/.test(tok)) { out.push(tok); return; }
        const aks = ai >= 0 && awal >= ai && awal < ai + (k.aksen as string).length;
        const st: React.CSSProperties = { display: 'inline-block' };
        if (aks && !redup) {
          if (k.aksenKotak) { st.background = `linear-gradient(transparent 9%, ${warna.aksen} 9%, ${warna.aksen} 88%, transparent 88%)`; st.color = warna.putih; st.padding = '0 0.08em'; st.margin = '0 -0.08em'; } else st.color = warna.aksen;
        }
        let isi: React.ReactNode = tok;
        if (k.gerak === 'kata') {
          const lf = (t - (k.tKata?.[nKata] ?? k.dari)) * fps;
          const p = CURVE.land(Math.min(1, Math.max(0, lf / 6)));
          st.opacity = lf < 0 ? 0 : Math.min(1, (lf + 1) / 2);
          st.transform = `scale(${interpolate(p, [0, 1], [1.12, 1])})`;
        } else if (k.gerak === 'huruf') {
          isi = tok.split('').map((c, ci) => {
            const lf = frame - nH * langkah; nH++;
            const p = CURVE.land(Math.min(1, Math.max(0, lf / 6)));
            return <span key={ci} style={{ display: 'inline-block', opacity: lf < 0 ? 0 : Math.min(1, 0.5 + lf / 2), transform: `translateY(${interpolate(p, [0, 1], [0.3, 0])}em)`, filter: `blur(${interpolate(p, [0, 1], [9, 0])}px)` }}>{c}</span>; // motion-ok: blur gerak selama huruf menempuh 0,3 em dalam 6 f (kartu 87 T2), bukan blur fade
          });
        }
        nKata++;
        out.push(<span key={`${bi}-${ti}`} style={st}>{isi}</span>);
      });
      pos += 1; // '\n'
      return <div key={bi}>{out}</div>;
    });
    return (
      <div style={{ ...base, color: redup ? warnaRedup : base.color, fontSize: k.ukuran ?? ukuran.napas, fontWeight: k.tipis ? 500 : 700, letterSpacing: k.tipis ? '-0.02em' : '-0.045em', lineHeight: 0.94, whiteSpace: 'pre', opacity: k.gerak ? 1 : Math.min(1, (frame + 1) / 2) }}>
        {baris}
      </div>
    );
  }

  if (k.peran === 'kotak') {
    // kotak dan katanya terbuka bersama lewat satu sapuan dari kiri: tidak ada frame berisi kotak merah tanpa kata
    const pb = CURVE.reveal(Math.min(1, (frame + 2) / 6));
    return (
      <div style={{ ...base, fontSize: size, fontWeight: 700, letterSpacing: '-0.022em', clipPath: `inset(0 ${(1 - pb) * 100}% 0 0)` }}>
        <div style={{ position: 'absolute', inset: 0, background: warna.aksen }} />
        <div style={{ position: 'relative', padding: '0.12em 0.3em 0.16em', color: warna.putih }}>{k.teks}</div>
      </div>
    );
  }

  if (k.peran === 'giant' && k.angka) {
    const a = k.angka;
    const p = Math.min(1, frame / Math.max(1, a.durasi * fps));
    const v = Math.round(interpolate(CURVE.heavy(p), [0, 1], [a.dari, a.ke]));
    const land = frame >= a.durasi * fps ? CURVE.land(Math.min(1, (frame - a.durasi * fps) / 8)) : 0;
    const sc = p < 1 ? 1 : interpolate(land, [0, 1], [1.0, 1.1]);
    const blur = p < 1 ? 2.5 : 0;
    return (
      <div style={{ ...base, fontSize: size, fontWeight: 700, letterSpacing: '-0.06em', lineHeight: 0.8, transform: `translateX(${anchorX}) scale(${sc})`, transformOrigin: k.jangkar === 'tengah' ? '50% 50%' : '0% 50%', filter: `blur(${blur}px)`, fontVariantNumeric: 'tabular-nums' }}>
        {a.format === 'jam' ? `${String(((v % 24) + 24) % 24).padStart(2, '0')}:00` : a.format === 'detik' ? `0:${String(v).padStart(2, '0')}` : a.format === 'usd' ? '$' + v.toLocaleString('en-US') : v}
      </div>
    );
  }

  // r2 / r6 / giant statis: hantam
  const p = CURVE.land(Math.min(1, frame / 7));
  const sc = interpolate(p, [0, 1], [1.14, 1]);
  const bl = interpolate(p, [0, 1], [6, 0]);
  const txt = k.teks ?? '';
  const parts = k.aksen && txt.includes(k.aksen) ? txt.split(k.aksen) : null;
  return (
    <div style={{ ...base, fontSize: size, fontWeight: 700, letterSpacing: k.peran === 'r6' || k.peran === 'giant' ? '-0.04em' : '-0.03em', lineHeight: 0.92, opacity: k.penuh ? 1 : Math.min(1, (frame + 1) / 2), transform: `translateX(${anchorX}) scale(${sc})`, transformOrigin: k.jangkar === 'tengah' ? '50% 50%' : k.jangkar === 'kanan' ? '100% 50%' : '0% 50%', filter: `blur(${bl}px)` }}>
      {parts ? (<>{parts[0]}<span style={{ color: warna.aksen }}>{k.aksen}</span>{parts[1]}</>) : txt}
    </div>
  );
};

export const Subtitle: React.FC<{ teks: string }> = ({ teks }) => (
  // Subtitle Indonesia statis (D-15, D-21): perannya beda dengan KT, jadi gayanya tenang dan selalu di tempat yang sama.
  <div style={{ position: 'absolute', left: 0, right: 0, bottom: 44, display: 'flex', justifyContent: 'center' }}>
    <div style={{ background: warna.pitaSub, color: warna.putih, fontFamily: huruf, fontWeight: 500, fontSize: ukuran.sub, lineHeight: 1.28, padding: '10px 22px 12px', borderRadius: 6, textAlign: 'center', maxWidth: 1400 }}
      dangerouslySetInnerHTML={{ __html: teks }} />
  </div>
);
