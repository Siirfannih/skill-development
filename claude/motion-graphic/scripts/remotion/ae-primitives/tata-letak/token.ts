// token.ts — bentuk minimal token yang dibaca komponen tata-letak. `Tema` dari pabrik/tema.ts memenuhi bentuk ini
// (struktural; tanpa impor lintas folder supaya ae-primitives tetap bisa disalin sendiri ke proyek).
// Tidak ada warna bawaan: komponen tidak bisa dirender tanpa tema.
export type TokenTata = {
  accentPrimary: string;
  surface: string;
  surfaceAlt: string;
  ink: string;
  inkMuted: string;
  line: string;
  tipografi: { display: string; body: string };
  /** rasio terhadap lebar (x) dan tinggi (y) frame */
  ruangAman: { x: number; y: number };
  radius: { kartu: number; tombol: number };
  bayangan: { kartu: string };
};
