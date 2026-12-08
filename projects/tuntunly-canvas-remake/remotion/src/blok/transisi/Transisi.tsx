// Transisi · satu pintu: pilih jenis lewat prop `jenis`, sisanya props komponen jenis itu.
// RantaiTransisi · rangkaian adegan dengan transisi pustaka ini di tiap sambungan (pola SceneChain toolkit: adegan lama
// diperpanjang selama transisi berikutnya, panjang total = jumlah durasi adegan; tiap adegan menerima frame lokalnya
// sendiri, termasuk saat tampil sebagai `a` atau `b` di dalam transisi).
import React from "react";
import { Sequence, useVideoConfig } from "remotion";
import { PotongKilat, type PotongKilatProps } from "./PotongKilat";
import { WhipArah, type WhipArahProps } from "./WhipArah";
import { DURASI_ZOOM, DorongMasuk, ZoomThrough, type DorongMasukProps } from "./DorongMasuk";
import { Iris, MaskWipe, type MaskWipeProps } from "./MaskWipe";
import { BawaObjek, type BawaObjekProps } from "./BawaObjek";
import { GridTransisi, type GridTransisiProps } from "./GridTransisi";
import { KilatPutih, type KilatPutihProps } from "./KilatPutih";
import { RuangNegatif, type RuangNegatifProps } from "./RuangNegatif";
import { MorphKotak, type MorphKotakProps } from "./MorphKotak";
import { TumpukKartu, type TumpukKartuProps } from "./TumpukKartu";
import { PutarRingan, type PutarRinganProps } from "./PutarRingan";
import { fr } from "./waktu";

type Tanpa<T> = Omit<T, "a" | "b">;
export type SpekTransisi =
  | ({ jenis: "potong" } & Tanpa<PotongKilatProps>)
  | ({ jenis: "whip" } & Tanpa<WhipArahProps>)
  | ({ jenis: "dorong" } & Tanpa<DorongMasukProps>)
  | ({ jenis: "mask" } & Tanpa<MaskWipeProps>)
  | ({ jenis: "grid" } & Tanpa<GridTransisiProps>)
  | ({ jenis: "kilat" } & Tanpa<KilatPutihProps>)
  | ({ jenis: "ruang-negatif" } & Tanpa<RuangNegatifProps>)
  | ({ jenis: "morph" } & Tanpa<MorphKotakProps>)
  | ({ jenis: "tumpuk" } & Tanpa<TumpukKartuProps>)
  | ({ jenis: "putar" } & Tanpa<PutarRinganProps>)
  | ({ jenis: "zoom" } & Tanpa<DorongMasukProps>)
  | ({ jenis: "iris" } & Tanpa<Omit<MaskWipeProps, "bentuk">>)
  | ({ jenis: "bawa" } & Tanpa<BawaObjekProps>);
export type JenisTransisi = SpekTransisi["jenis"];

/** Durasi bawaan tiap jenis (frame @30 fps), sama dengan bawaan komponennya. */
export const DURASI_TRANSISI: Record<JenisTransisi, number> = {
  potong: 8, whip: 8, dorong: 16, mask: 12, grid: 14, kilat: 12, "ruang-negatif": 26, morph: 22, tumpuk: 16, putar: 14,
  zoom: DURASI_ZOOM, iris: 12, bawa: 20,
};

export const Transisi: React.FC<SpekTransisi & { a: React.ReactNode; b: React.ReactNode }> = (props) => {
  switch (props.jenis) {
    case "potong": { const { jenis: _j, ...p } = props; return <PotongKilat {...p} />; }
    case "whip": { const { jenis: _j, ...p } = props; return <WhipArah {...p} />; }
    case "dorong": { const { jenis: _j, ...p } = props; return <DorongMasuk {...p} />; }
    case "mask": { const { jenis: _j, ...p } = props; return <MaskWipe {...p} />; }
    case "grid": { const { jenis: _j, ...p } = props; return <GridTransisi {...p} />; }
    case "kilat": { const { jenis: _j, ...p } = props; return <KilatPutih {...p} />; }
    case "ruang-negatif": { const { jenis: _j, ...p } = props; return <RuangNegatif {...p} />; }
    case "morph": { const { jenis: _j, ...p } = props; return <MorphKotak {...p} />; }
    case "tumpuk": { const { jenis: _j, ...p } = props; return <TumpukKartu {...p} />; }
    case "putar": { const { jenis: _j, ...p } = props; return <PutarRingan {...p} />; }
    case "zoom": { const { jenis: _j, ...p } = props; return <ZoomThrough {...p} />; }
    case "iris": { const { jenis: _j, ...p } = props; return <Iris {...p} />; }
    case "bawa": { const { jenis: _j, ...p } = props; return <BawaObjek {...p} />; }
  }
};

export type AdeganRantai = {
  id: string;
  /** panjang adegan (f); transisi masuk adegan berikutnya memperpanjang adegan ini tanpa menambah total */
  durasi: number;
  isi: React.ReactNode;
  /** transisi masuk ke adegan ini (adegan pertama diabaikan); `mulai`/`p`/`f` diatur rantai */
  masuk?: SpekTransisi;
};

/** Panjang transisi sebuah spek (f) di fps komposisi. */
export const panjangTransisi = (s: SpekTransisi | undefined, fps: number) =>
  !s ? 0 : s.durasi ?? fr(DURASI_TRANSISI[s.jenis], fps);

export const RantaiTransisi: React.FC<{ adegan: AdeganRantai[]; latar?: string }> = ({ adegan, latar }) => {
  const { fps } = useVideoConfig();
  const awal: number[] = [];
  adegan.reduce((s, x) => { awal.push(s); return s + x.durasi; }, 0);
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: latar }}>
      {adegan.map((x, i) => {
        const tr = i === 0 ? 0 : panjangTransisi(x.masuk, fps);
        const solo = Math.max(0, x.durasi - tr);
        return (
          <React.Fragment key={x.id}>
            {i > 0 && x.masuk ? (
              <Sequence from={awal[i]} durationInFrames={Math.max(1, tr)} name={`${x.id}·masuk`}>
                <Transisi
                  {...x.masuk}
                  mulai={0}
                  durasi={tr}
                  p={undefined}
                  f={undefined}
                  a={<Sequence from={-(awal[i] - awal[i - 1])} name={adegan[i - 1].id}>{adegan[i - 1].isi}</Sequence>}
                  b={<Sequence name={x.id}>{x.isi}</Sequence>}
                />
              </Sequence>
            ) : null}
            {solo > 0 ? (
              <Sequence from={awal[i] + tr} durationInFrames={solo} name={x.id}>
                <Sequence from={-tr}>{x.isi}</Sequence>
              </Sequence>
            ) : null}
          </React.Fragment>
        );
      })}
    </div>
  );
};
