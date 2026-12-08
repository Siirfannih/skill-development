// AngkaBerjalan · angka berjalan dari `dari` ke `ke` (kurva land: cepat lalu melambat), angka tabular supaya lebar tetap,
// format desimal/awalan/akhiran/pemisah ribuan. Ketukan kecil (skala 1,04) saat angka mendarat.
import React from "react";
import { move, type CurveName } from "../../toolkit/gerak/curves";
import { useF } from "../dasar";
import { denyut } from "./dasar";

export type AngkaBerjalanProps = {
  dari?: number;
  ke: number;
  mulai?: number;
  durasi?: number;
  kurva?: CurveName;
  desimal?: number;
  awalan?: string;
  akhiran?: string;
  /** pemisah ribuan ("," untuk UI English) */
  pemisah?: string;
  /** puncak ketukan saat mendarat (0 = mati) */
  ketuk?: number;
  f?: number;
  style?: React.CSSProperties;
};

export const formatAngka = (n: number, desimal = 0, pemisah = ",") => {
  const [bulat, pecahan] = Math.abs(n).toFixed(desimal).split(".");
  const ribu = bulat.replace(/\B(?=(\d{3})+(?!\d))/g, pemisah);
  return `${n < 0 ? "−" : ""}${ribu}${pecahan ? "." + pecahan : ""}`;
};

export const AngkaBerjalan: React.FC<AngkaBerjalanProps> = ({
  dari = 0, ke, mulai = 0, durasi = 24, kurva = "land", desimal = 0, awalan = "", akhiran = "", pemisah = ",", ketuk = 0.04,
  f: fProp, style,
}) => {
  const f = useF(fProp);
  const n = dari + (ke - dari) * move(f, mulai, durasi, kurva);
  const s = 1 + ketuk * denyut(f, mulai + durasi - 2, 3, 8);
  return (
    <span style={{ display: "inline-block", fontVariantNumeric: "tabular-nums", transform: `scale(${s.toFixed(4)})`, ...style }}>
      {awalan}{formatAngka(n, desimal, pemisah)}{akhiran}
    </span>
  );
};
