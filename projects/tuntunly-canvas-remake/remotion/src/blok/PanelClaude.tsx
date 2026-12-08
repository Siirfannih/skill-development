// PanelClaude · Claude POV (ui/ClaudePromptPanel di dunia 1920×1080, shell v16 di belakang): ketik prompt (T11) →
// kursor You klik Connect → tombol menyusut jadi ring berputar (REF-SPEC §5: 8 f + ±1,2 dtk) → pil "Canvas Connected" →
// checklist tercentang satu per satu, tiga aturan playbook asli (NEGATIF 5 / ritme potong / NEGATIF 4) masuk di bawah langkah 1.
// Kamera = satu transform pada dunia (pola Papan / style c03); kunci kamera dari props.
import React from "react";
import { useVideoConfig } from "remotion";
import { move, react } from "../toolkit/gerak/curves";
import { ClaudePromptPanel, type ConnectButtonState } from "../ui/ClaudePromptPanel";
import { TuntunlyUnifiedShell } from "../ui/TuntunlyUnifiedShell";
import { TOKENS } from "../ui/tokens";
import { BlokAkar, Kamera2D, type KunciKamera, kedip, ketik, pop, useF } from "./dasar";
import { KursorKolab } from "./KursorKolab";

/** Letak panel di dunia (px) — sama dengan style frame c03, supaya kunci kamera storyboard berlaku. */
export const PANEL_DUNIA = { x: 712, y: 86, w: 500 };
/** Titik tengah tombol Connect di dunia (untuk kamera makro dan kursor). */
export const TOMBOL_CONNECT = { x: PANEL_DUNIA.x + PANEL_DUNIA.w - 20 - 75, y: PANEL_DUNIA.y + 20 + 15 };

export const ATURAN_PLAYBOOK = ["One focus per beat", "Cut on the beat", "No empty boxes"];
export const PROMPT_C04 = "Make a fun 60s launch video for Canvas from my script.";

export type PanelClaudeProps = {
  prompt?: string;
  /** frame mulai ketik prompt (T11, 1,5 karakter/f); undefined = prompt sudah penuh bila `promptPenuh`, selain itu kosong */
  ketikMulai?: number;
  promptPenuh?: boolean;
  /** frame kursor You klik Connect; undefined = panel sudah tersambung sejak awal */
  klikConnect?: number;
  /** lama ring berputar (f) */
  ringF?: number;
  /** frame tiap langkah checklist tercentang (maks 4) */
  langkah?: number[];
  /** frame aturan playbook mulai masuk (di bawah langkah 1) */
  aturanMulai?: number;
  aturan?: string[];
  kamera?: KunciKamera[];
  kursor?: boolean;
  /** shell v16 di belakang panel */
  shell?: boolean;
  f?: number;
};

const KartuAturan: React.FC<{ f: number; mulai: number; aturan: string[] }> = ({ f, mulai, aturan }) => {
  const { fps } = useVideoConfig();
  const buka = move(f, mulai, 8, "land");
  if (f < mulai) return null;
  return (
    <div
      style={{
        margin: "2px 0 4px 38px",
        border: `1px solid ${TOKENS.colors.border}`,
        borderRadius: TOKENS.radii.control,
        background: TOKENS.colors.paper,
        padding: "8px 12px 10px",
        transform: `translateY(${(1 - buka) * -6}px)`,
        opacity: buka,
      }}
    >
      <div style={{ fontFamily: TOKENS.fonts.mono, fontSize: 12, fontWeight: 600, color: TOKENS.colors.ink2, marginBottom: 6 }}>
        skill-development · editor playbook
      </div>
      {aturan.map((a, i) => {
        const at = mulai + react([0, 2, 3, 4][i] ?? i + 1, fps);
        const p = move(f, at, 6, "reveal");
        return (
          <div
            key={a}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              height: 24,
              fontSize: 14,
              fontWeight: 600,
              color: TOKENS.colors.ink,
              opacity: f >= at ? 1 : 0,
              transform: `translateY(${(1 - p) * 10}px)`,
            }}
          >
            <span
              style={{
                width: 16,
                height: 16,
                borderRadius: 4,
                background: TOKENS.colors.accent,
                color: "#FFFFFF",
                fontSize: 11,
                fontWeight: 700,
                display: "inline-flex",
                alignItems: "center",
                justifyContent: "center",
                transform: `scale(${Math.max(0, pop(f, at + 3, 8, 1.2))})`,
              }}
            >
              ✓
            </span>
            {a}
          </div>
        );
      })}
    </div>
  );
};

export const PanelClaude: React.FC<PanelClaudeProps> = ({
  prompt = PROMPT_C04,
  ketikMulai,
  promptPenuh = false,
  klikConnect,
  ringF = 27,
  langkah = [],
  aturanMulai,
  aturan = ATURAN_PLAYBOOK,
  kamera = [],
  kursor = true,
  shell = true,
  f: fProp,
}) => {
  const f = useF(fProp);
  const teks = ketikMulai !== undefined ? ketik(f, ketikMulai, prompt, 1.5) : promptPenuh ? prompt : "";
  const sedangKetik = ketikMulai !== undefined && f >= ketikMulai && teks.length < prompt.length;

  // keadaan tombol Connect
  let state: ConnectButtonState = "connected";
  let morph = 1, settle = 1, angle = 0;
  if (klikConnect !== undefined) {
    const t1 = klikConnect + 8 + ringF;
    if (f < klikConnect - 6) state = "idle";
    else if (f < klikConnect) state = "hover";
    else if (f < t1) state = "loading";
    morph = move(f, klikConnect, 8, "whip");
    settle = move(f, t1, 8, "land");
    angle = (f - klikConnect) * 16;
  }
  const tersambung = state === "connected";
  const selesai = langkah.filter((l) => f >= l).length;
  const stepPop = langkah.map((l) => (f >= l ? Math.max(0, pop(f, l, 8, 1.25)) : 1));

  // kursor You: masuk dari kanan atas (±10 f, arc), tiba sebelum klik
  const jalur =
    klikConnect !== undefined
      ? [
          { x: TOMBOL_CONNECT.x + 190, y: TOMBOL_CONNECT.y - 120, at: 0 },
          { x: TOMBOL_CONNECT.x + 18, y: TOMBOL_CONNECT.y + 4, at: klikConnect - 14, dur: 10 },
          // You menyingkir setelah ring berputar: Claude yang memimpin langkah berikutnya (GAP audit 4)
          { x: TOMBOL_CONNECT.x + 320, y: TOMBOL_CONNECT.y + 420, at: klikConnect + 8 + ringF, dur: 12 },
        ]
      : [];

  return (
    <BlokAkar latar={TOKENS.colors.canvasBg}>
      <Kamera2D f={f} keys={kamera}>
        {shell && (
          <div style={{ position: "absolute", inset: 0 }}>
            <TuntunlyUnifiedShell activeTab="Canvas" mcpConnected={tersambung && settle > 0.5} style={{ borderRadius: 0, border: "none" }}>
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  backgroundColor: TOKENS.colors.canvasBg,
                  backgroundImage: `radial-gradient(${TOKENS.colors.borderStrong} 1px, transparent 1px)`,
                  backgroundSize: "24px 24px",
                }}
              />
            </TuntunlyUnifiedShell>
          </div>
        )}
        <ClaudePromptPanel
          variant="light"
          promptText={teks}
          showCaret={sedangKetik || (teks.length === 0 ? kedip(f) : teks.length < prompt.length)}
          connectState={state}
          morph={morph}
          settle={settle}
          spinnerAngle={angle}
          completedSteps={tersambung ? selesai : -1}
          stepPop={stepPop}
          stepExtra={aturanMulai !== undefined ? { 0: <KartuAturan f={f} mulai={aturanMulai} aturan={aturan} /> } : undefined}
          style={{ position: "absolute", left: PANEL_DUNIA.x, top: PANEL_DUNIA.y, width: PANEL_DUNIA.w }}
        />
        {kursor && jalur.length > 0 && (
          <KursorKolab akar={false} f={f} nama="You" jalur={jalur} klik={[klikConnect!]} skala={1} muncul={klikConnect! - 16} />
        )}
      </Kamera2D>
    </BlokAkar>
  );
};
