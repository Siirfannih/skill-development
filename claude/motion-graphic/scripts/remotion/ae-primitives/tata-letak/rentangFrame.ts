// rentangFrame.ts — jadwal frame bersih dari tabrakan keluar/masuk dan dari melampaui batas klip dasar. Fungsi murni.
// Asal: Kasus B bug 2 (badge "Benar" masuk di atas blok lama yang belum selesai keluar; wipe keluar 270,157 dtk
// melewati batas klip dasar 270,17 dtk sehingga memotong wajah).

export type Rentang = { mulai: number; selesai: number };

export type JadwalLapisan = {
  id: string;
  /** area layar yang dipakai; lapisan beda area boleh bersamaan */
  area: string;
  /** seluruh jendela tampil, termasuk animasi masuk dan keluar (frame, selesai eksklusif) */
  tampil: Rentang;
  /** true = lapisan ini membungkus/menimpa klip dasar dan tidak boleh melewati batasnya */
  terikatDasar?: boolean;
};

export type Pelanggaran =
  | { kode: "RENTANG_TERBALIK"; id: string; rentang: Rentang }
  | { kode: "TUMPANG_AREA_SAMA"; a: string; b: string; area: string; tumpang: number }
  | { kode: "MELAMPAUI_BATAS_KLIP_DASAR"; id: string; selesai: number; batas: number; lebih: number };

/** Jadwal satu pergantian: A keluar, jeda, B masuk. Tanpa tumpang tindih. */
export const jadwalSwap = (dari: number, keluar: number, jeda: number, masuk: number) => {
  const k: Rentang = { mulai: dari, selesai: dari + Math.max(0, keluar) };
  const m: Rentang = { mulai: k.selesai + Math.max(0, jeda), selesai: k.selesai + Math.max(0, jeda) + Math.max(0, masuk) };
  return { keluar: k, masuk: m };
};

/**
 * Taruh jendela keluar di ujung lapisan, tetapi tidak melewati `batas` (frame batas klip dasar).
 * `durasi` = panjang lapisan; hasil `mulai` bisa lebih awal dari durasi-keluar bila batas lebih ketat.
 */
export const rapatkanKeluar = (durasi: number, keluar: number, batas?: number): Rentang => {
  const akhir = batas === undefined ? durasi : Math.min(durasi, batas);
  const k = Math.max(0, Math.min(keluar, akhir));
  return { mulai: akhir - k, selesai: akhir };
};

/** Periksa jadwal. Hasil kosong = bersih. */
export const validasiJadwal = (lapisan: JadwalLapisan[], opsi: { batasKlipDasar?: number } = {}): Pelanggaran[] => {
  const out: Pelanggaran[] = [];
  for (const l of lapisan) {
    if (l.tampil.selesai < l.tampil.mulai) out.push({ kode: "RENTANG_TERBALIK", id: l.id, rentang: l.tampil });
    if (opsi.batasKlipDasar !== undefined && l.terikatDasar && l.tampil.selesai > opsi.batasKlipDasar) {
      out.push({ kode: "MELAMPAUI_BATAS_KLIP_DASAR", id: l.id, selesai: l.tampil.selesai, batas: opsi.batasKlipDasar, lebih: l.tampil.selesai - opsi.batasKlipDasar });
    }
  }
  const perArea = new Map<string, JadwalLapisan[]>();
  for (const l of lapisan) perArea.set(l.area, [...(perArea.get(l.area) ?? []), l]);
  for (const [area, arr] of perArea) {
    const u = [...arr].sort((x, y) => x.tampil.mulai - y.tampil.mulai);
    for (let i = 0; i < u.length; i++) {
      for (let j = i + 1; j < u.length; j++) {
        const tumpang = Math.min(u[i].tampil.selesai, u[j].tampil.selesai) - u[j].tampil.mulai;
        if (tumpang > 0) out.push({ kode: "TUMPANG_AREA_SAMA", a: u[i].id, b: u[j].id, area, tumpang });
      }
    }
  }
  return out;
};
