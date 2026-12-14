// Ilustrasi: primitif SVG untuk detailing karakter dan adegan (dipakai di Node dan browser).
// Prinsip yang dikodekan di sini (lihat guide/ilustrasi/GUIDE.md):
//  ILS-01  satu adegan = satu arah cahaya; semua bayangan dihitung dari arah itu, tidak ditaruh dengan mata.
//  ILS-02  bentuk yang menumpuk dipisah oleh bayangan (bentuk sama, digeser, multiply), bukan garis kontur warna latar.
//  ILS-04  sambungan bentuk (lipatan kertas, ujung lengan) dibangun dari geometri, jadi tidak ada patahan.
// Semua fungsi mengembalikan string SVG atau string path `d`. Tidak ada warna merek di sini: warna datang dari pemanggil.

const f = (n) => Math.round(n * 10) / 10;

// ---------- bentuk dasar ----------

// Telur (mata, pupil, highlight). Mengembalikan d.
function telur(cx, cy, rx, ry) {
  return `M${f(cx)} ${f(cy - ry)} C${f(cx + rx * 1.12)} ${f(cy - ry)} ${f(cx + rx)} ${f(cy + ry)} ${f(cx)} ${f(cy + ry)} ` +
    `C${f(cx - rx)} ${f(cy + ry)} ${f(cx - rx * 1.12)} ${f(cy - ry)} ${f(cx)} ${f(cy - ry)} Z`;
}

function kubik(p0, c1, c2, p3, t) {
  const u = 1 - t;
  return [
    u * u * u * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t * t * t * p3[0],
    u * u * u * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t * t * t * p3[1],
  ];
}

// Tabung (lengan, kaki) sebagai BIDANG terisi, bukan stroke: bisa dipakai sebagai clipPath,
// diberi bayangan, dan ditumpuk tanpa garis kontur. kurva = [p0, c1, c2, p3]; tebal = diameter.
// ujung: "bulat" di kedua ujung (default) atau "pangkal-rata" bila pangkalnya tertanam di badan.
function tabung(kurva, tebal, { ujung = "bulat", n = 40 } = {}) {
  const [p0, c1, c2, p3] = kurva;
  const r = tebal / 2;
  const kiri = [], kanan = [];
  let akhirT = [0, 0], awalT = [0, 0];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const p = kubik(p0, c1, c2, p3, t);
    const q = kubik(p0, c1, c2, p3, Math.min(1, t + 1e-3));
    const o = kubik(p0, c1, c2, p3, Math.max(0, t - 1e-3));
    let tx = q[0] - o[0], ty = q[1] - o[1];
    const L = Math.hypot(tx, ty) || 1; tx /= L; ty /= L;
    if (i === 0) awalT = [tx, ty];
    if (i === n) akhirT = [tx, ty];
    kiri.push([p[0] - ty * r, p[1] + tx * r]);
    kanan.push([p[0] + ty * r, p[1] - tx * r]);
  }
  const busur = (pusat, tan, dariSisi) => {
    // setengah lingkaran dari sisi kiri ke sisi kanan, menonjol ke arah `tan`
    const pts = [];
    const a0 = Math.atan2(dariSisi[1] - pusat[1], dariSisi[0] - pusat[0]);
    const arah = Math.sign(Math.cos(a0 - Math.PI / 2) * tan[0] + Math.sin(a0 - Math.PI / 2) * tan[1]) || 1;
    for (let k = 1; k < 12; k++) {
      const a = a0 - arah * (Math.PI * k) / 12;
      pts.push([pusat[0] + r * Math.cos(a), pusat[1] + r * Math.sin(a)]);
    }
    return pts;
  };
  let pts = [...kiri];
  pts = pts.concat(busur(p3, akhirT, kiri[n]));
  pts = pts.concat([...kanan].reverse());
  if (ujung === "bulat") pts = pts.concat(busur(p0, [-awalT[0], -awalT[1]], kanan[0]));
  return "M" + pts.map((p) => `${f(p[0])} ${f(p[1])}`).join(" L") + " Z";
}

// Sudut kertas yang terlipat ke depan. sudut = titik sudut asli, a dan b = ujung garis lipat
// di dua tepi yang bertemu di sudut itu. Badan harus digambar memotong sudut lurus dari a ke b
// (titik sudut tidak ikut). Lidah lipatan = pantulan sudut terhadap garis a–b, jadi ujungnya
// selalu jatuh di dalam badan dan sisi-sisinya menyambung tanpa patahan ke tepi badan.
function lipatSudut({ sudut, a, b, bulat = 10, lengkung = 0.08 }) {
  const [ax, ay] = a, [bx, by] = b;
  const dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
  const t = ((sudut[0] - ax) * dx + (sudut[1] - ay) * dy) / L2;
  const kaki = [ax + t * dx, ay + t * dy];
  const ujungLipat = [2 * kaki[0] - sudut[0], 2 * kaki[1] - sudut[1]];
  const ke = (p, q, s) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [p[0] + (q[0] - p[0]) * s / l, p[1] + (q[1] - p[1]) * s / l]; };
  const p1 = ke(ujungLipat, a, bulat), p2 = ke(ujungLipat, b, bulat);
  // sisi lidah sedikit cembung keluar (kertas melengkung), titik kontrol digeser tegak lurus sisi
  const cembung = (p, q) => {
    const m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    const nx = -(q[1] - p[1]), ny = q[0] - p[0], l = Math.hypot(nx, ny);
    const s = Math.sign((m[0] - kaki[0]) * nx + (m[1] - kaki[1]) * ny) || 1;
    return [m[0] + s * nx / l * l * lengkung, m[1] + s * ny / l * l * lengkung];
  };
  const k1 = cembung(a, p1), k2 = cembung(p2, b);
  return {
    lidah: `M${f(ax)} ${f(ay)} Q${f(k1[0])} ${f(k1[1])} ${f(p1[0])} ${f(p1[1])} Q${f(ujungLipat[0])} ${f(ujungLipat[1])} ${f(p2[0])} ${f(p2[1])} Q${f(k2[0])} ${f(k2[1])} ${f(bx)} ${f(by)} Z`,
    ujung: ujungLipat,
  };
}

// ---------- cahaya dan bayangan ----------

// Satu adegan = satu arah cahaya. `dari` = arah DATANGNYA cahaya (vektor layar, y ke bawah):
// kiri-atas = [-0.6, -1]. Bayangan jatuh ke arah sebaliknya, sejauh jarak benda ke bidang penerima.
function adegan({ dari = [-0.6, -1], id = "a", warna = "#17161C" } = {}) {
  const L = Math.hypot(dari[0], dari[1]);
  const arah = [-dari[0] / L, -dari[1] / L];
  const blurs = new Set();
  const tambahan = [];
  const api = {
    arah,
    // jarak (px) = seberapa jauh benda dari bidang yang menerima bayangan.
    // Makin jauh: makin bergeser, makin lembut, makin pucat. Itu yang membuat bayangan "menempel" pada ruang.
    geser(jarak) { return [f(arah[0] * jarak), f(arah[1] * jarak)]; },
    opasitas(jarak) { return Math.max(0.08, Math.min(0.32, 0.32 - jarak * 0.0035)); },
    blur(jarak) { return Math.max(0.6, Math.round(jarak * 0.22 * 2) / 2); },
    // Bayangan jatuh: bentuk yang SAMA dengan benda, digeser searah cahaya, di-multiply ke bidang penerima.
    // penerima = id clipPath bidang yang memang dikenai bayangan (badan, meja, dinding); tanpa penerima = seluruh latar.
    bayangan(d, { jarak, penerima, opasitas, blur } = {}) {
      const [gx, gy] = api.geser(jarak);
      const b = blur ?? api.blur(jarak);
      blurs.add(b);
      const o = opasitas ?? api.opasitas(jarak);
      const clip = penerima ? ` clip-path="url(#${penerima})"` : "";
      return `<g${clip}><path d="${d}" transform="translate(${gx} ${gy})" fill="${warna}" opacity="${o.toFixed(2)}" ` +
        `filter="url(#${id}-blur-${String(b).replace(".", "_")})" style="mix-blend-mode:multiply"/></g>`;
    },
    // Oklusi: bayangan tanpa geser di sekeliling bentuk yang menempel rapat pada bidang sewarna
    // (lengan di dada, tangan di pipi). Tanpa ini, bentuk sewarna hilang ke dalam badan;
    // dengan garis kontur warna latar, ia terlihat seperti stiker. Pasang bersama bayangan jatuh.
    oklusi(d, { penerima, opasitas = 0.22, blur = 4 } = {}) {
      blurs.add(blur);
      const clip = penerima ? ` clip-path="url(#${penerima})"` : "";
      return `<g${clip}><path d="${d}" fill="${warna}" opacity="${opasitas}" ` +
        `filter="url(#${id}-blur-${String(blur).replace(".", "_")})" style="mix-blend-mode:multiply"/></g>`;
    },
    // Bayangan kontak: elips sempit dan gelap tepat di titik sentuh benda dengan bidang (alas monitor, telapak di meja).
    kontak(cx, cy, rx, ry, { opasitas = 0.3, penerima } = {}) {
      const b = Math.max(1, Math.round(ry * 0.5));
      blurs.add(b);
      const [gx, gy] = api.geser(ry * 0.6);
      const clip = penerima ? ` clip-path="url(#${penerima})"` : "";
      return `<g${clip}><ellipse cx="${f(cx + gx)}" cy="${f(cy + gy * 0.4)}" rx="${f(rx)}" ry="${f(ry)}" fill="${warna}" opacity="${opasitas}" ` +
        `filter="url(#${id}-blur-${String(b).replace(".", "_")})" style="mix-blend-mode:multiply"/></g>`;
    },
    // Volume (ILS-05): sisi bentuk yang menghadap sumber cahaya diterangkan (screen), sisi jauh digelapkan (multiply).
    // dari/ke = titik terang → titik gelap (koordinat layar). Hasil di-clip ke bentuk itu sendiri.
    volume(nama, d, { dari, ke, terang = "#FFFFFF", kuatTerang = 0.35, kuatGelap = 0.35 }) {
      const g = `${id}-vol-${nama}`;
      const grad = (gid, c1, o1, c2, o2) => `<linearGradient id="${gid}" gradientUnits="userSpaceOnUse" x1="${f(dari[0])}" y1="${f(dari[1])}" x2="${f(ke[0])}" y2="${f(ke[1])}">` +
        `<stop offset="0" stop-color="${c1}" stop-opacity="${o1}"/><stop offset="1" stop-color="${c2}" stop-opacity="${o2}"/></linearGradient>`;
      tambahan.push(grad(g + "-t", terang, kuatTerang, terang, 0), grad(g + "-g", warna, 0, warna, kuatGelap));
      return `<g clip-path="url(#${g}-klip)"><path d="${d}" fill="url(#${g}-t)" style="mix-blend-mode:screen"/>` +
        `<path d="${d}" fill="url(#${g}-g)" style="mix-blend-mode:multiply"/></g>` + `<clipPath id="${g}-klip"><path d="${d}"/></clipPath>`;
    },
    // Pendar (bloom) di sekitar sumber cahaya: salinan bentuk sumber, diblur besar, di-screen ke latar.
    pendar(d, { blur = 24, opasitas = 0.5, terang = "#FFFFFF" } = {}) {
      blurs.add(blur);
      return `<path d="${d}" fill="${terang}" opacity="${opasitas}" filter="url(#${id}-blur-${String(blur).replace(".", "_")})" style="mix-blend-mode:screen"/>`;
    },
    // clipPath dari beberapa d (gabungan). Dipakai untuk menyatakan bidang penerima bayangan.
    klip(nama, ds) { return `<clipPath id="${nama}">${ds.map((d) => `<path d="${d}"/>`).join("")}</clipPath>`; },
    // Taruh di <defs> SETELAH semua bayangan dibuat (filter blur yang terpakai saja).
    defs() {
      return tambahan.join("") + [...blurs].map((b) => `<filter id="${id}-blur-${String(b).replace(".", "_")}" x="-30%" y="-30%" width="160%" height="160%">` +
        `<feGaussianBlur stdDeviation="${b}"/></filter>`).join("");
    },
  };
  return api;
}

const ilustrasi = { telur, tabung, lipatSudut, adegan, kubik };
if (typeof module !== "undefined") module.exports = ilustrasi;
if (typeof window !== "undefined") window.ilustrasi = ilustrasi;
