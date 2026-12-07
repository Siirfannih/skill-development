// FloatingCallout.tsx — callout kecil yang menempel di komposisi talking-head: judul pendek + satu baris isi, di atas footage penuh.
// Tipis di atas `FloatingCard` (W1b): sisi dan lebar mengikuti ruang bebas di samping wajah, tanpa clip, melayang halus.
// Bila ruang samping wajah tidak cukup, `onPeringatan` dipanggil (sama dengan FloatingCard); pakai FullStageCutaway.
import React from "react";
import { FloatingCard, type FloatingCardProps } from "../tata-letak/FloatingCard";

export type FloatingCalloutProps = Omit<FloatingCardProps, "children" | "lebar" | "melayang" | "latar"> & {
  /** footage di belakang; kosong = callout dipasang di atas lapisan lain (mis. TalkingHeadPunchIn) */
  latar?: React.ReactNode;
  judul: string;
  isi?: string;
  /** lebar sebagai rasio lebar frame (bawaan 0,24) */
  lebar?: number;
  melayang?: number;
};

export const FloatingCallout: React.FC<FloatingCalloutProps> = ({ judul, isi, lebar = 0.24, melayang = 3, lebarMin = 0.16, latar = null, ...rest }) => {
  const { tema } = rest;
  return (
    <FloatingCard {...rest} latar={latar} lebar={lebar} lebarMin={lebarMin} melayang={melayang}>
      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ width: 40, height: 5, borderRadius: 3, background: tema.accentPrimary }} />
        <div style={{ fontFamily: tema.tipografi.display, fontSize: 34, lineHeight: 1.12, fontWeight: 700, color: tema.ink, overflowWrap: "anywhere" }}>{judul}</div>
        {isi ? <div style={{ fontSize: 22, lineHeight: 1.3, color: tema.inkMuted, overflowWrap: "anywhere" }}>{isi}</div> : null}
      </div>
    </FloatingCard>
  );
};
