// ChatGelap · chat AI mode gelap c02 (token claudeDark): sidebar Recents asli, bubble prompt, balasan + KartuRataRata.
// Satu jendela: kursor You klik "New chat" → percakapan hilang → sapaan kosong → prompt yang sama diketik ulang (T11).
// Tiga jendela: tiga chat baru berdampingan, prompt sama, kartu identik; garis oranye menyorot ketiganya (react 0/2/5 f).
import React from "react";
import { useVideoConfig } from "remotion";
import { move, react } from "../toolkit/gerak/curves";
import { TOKENS } from "../ui/tokens";
import { BlokAkar, Kamera2D, type KunciKamera, kedip, ketik, useF } from "./dasar";
import { KartuRataRata } from "./KartuRataRata";
import { KursorKolab } from "./KursorKolab";

export const PROMPT_C02 = "Edit my launch video. Make it fun and upbeat.";
const RECENTS = ["Launch video edit", "Podcast clip cut", "Product demo v2"];

const Spark: React.FC<{ s: number }> = ({ s }) => (
  <svg width={s} height={s} viewBox="0 0 24 24">
    <path
      d="M12 2L14.2 8.2L20.5 6.5L15.8 11.4L22 14L15.5 15.2L18.2 21.2L12.5 17L9.5 22.5L9.8 15.8L3.2 17.5L8.2 12.6L2 10L8.5 8.8L5.8 2.8L11.5 7L12 2Z"
      fill={TOKENS.colors.claudeOrange}
    />
  </svg>
);

/** Titik tombol "New chat" di jendela 1920×1080 (untuk kursor). */
export const TOMBOL_NEW_CHAT = { x: 168, y: 122 };

/** Satu jendela chat 1920×1080. mode "balasan" = percakapan berisi kartu; "kosong" = chat baru (sapaan + composer). */
export const JendelaChat: React.FC<{
  f: number;
  mode: "balasan" | "kosong";
  /** frame mulai ketik ulang di composer (mode kosong) */
  ketikDi?: number;
  sorot?: number;
  /** item "New chat" baru di atas Recents (setelah klik) */
  recentBaru?: number;
  /** progres kartu muncul di balasan (0..1) */
  kartuMasuk?: number;
}> = ({ f, mode, ketikDi, sorot = 0, recentBaru = 0, kartuMasuk = 1 }) => {
  const fg = "#ECECEE", muted = "#9B9BA3";
  const ketikan = ketikDi !== undefined ? ketik(f, ketikDi, PROMPT_C02, 3.5) : "";
  return (
    <div style={{ position: "relative", width: 1920, height: 1080, background: TOKENS.colors.claudeDark, fontFamily: TOKENS.fonts.sans, color: fg, overflow: "hidden" }}>
      {/* sidebar */}
      <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: 354, background: "#151517", borderRight: "1px solid #2A2A2F", padding: "0 0 0 10px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, height: 64, paddingLeft: 10, fontSize: 32, fontWeight: 600, letterSpacing: "-0.01em" }}>
          <Spark s={30} />
          Claude
        </div>
        <div style={{ margin: "18px 22px 0 4px", height: 76, borderRadius: 16, background: "#26262B", display: "flex", alignItems: "center", gap: 14, paddingLeft: 22, fontSize: 32, fontWeight: 500 }}>
          <span style={{ width: 34, height: 34, borderRadius: 17, background: TOKENS.colors.claudeOrange, color: "#FFFFFF", display: "inline-flex", alignItems: "center", justifyContent: "center", fontSize: 28, lineHeight: 1 }}>+</span>
          New chat
        </div>
        <div style={{ margin: "48px 0 14px 14px", fontSize: 24, color: muted }}>Recents</div>
        {recentBaru > 0 && (
          <div style={{ height: 68 * recentBaru, overflow: "hidden", margin: "0 22px 0 4px", borderRadius: 12, background: "#232327", display: "flex", alignItems: "center", paddingLeft: 12, fontSize: 30, opacity: recentBaru }}>
            New chat
          </div>
        )}
        {RECENTS.map((r) => (
          <div key={r} style={{ height: 68, display: "flex", alignItems: "center", paddingLeft: 16, fontSize: 30, color: "#C9C9CF" }}>
            {r}
          </div>
        ))}
      </div>
      {/* area percakapan */}
      <div style={{ position: "absolute", left: 354, right: 0, top: 0, bottom: 0 }}>
        {mode === "balasan" ? (
          <>
            <div style={{ position: "absolute", right: 82, top: 62, padding: "28px 36px", borderRadius: 26, background: "#2B2B30", fontSize: 36, fontWeight: 500 }}>
              {PROMPT_C02}
            </div>
            <div style={{ position: "absolute", left: 382, top: 292, display: "flex", alignItems: "center", gap: 16, fontSize: 36 }}>
              <Spark s={46} />
              Here's your edit, ready to post.
            </div>
            <div style={{ position: "absolute", left: 382, top: 382, transform: `translateY(${(1 - kartuMasuk) * 30}px)`, opacity: kartuMasuk }}>
              <KartuRataRata w={904} sorot={sorot} />
              <div style={{ marginTop: 26, fontFamily: TOKENS.fonts.mono, fontSize: 26, color: muted }}>launch_video_final.mp4 · 0:45 · 1080p</div>
            </div>
          </>
        ) : (
          <>
            <div style={{ position: "absolute", left: 0, right: 0, top: 330, display: "flex", justifyContent: "center", alignItems: "center", gap: 22, fontSize: 64, fontWeight: 500, letterSpacing: "-0.02em" }}>
              <Spark s={64} />
              How can I help you today?
            </div>
            <div style={{ position: "absolute", left: 230, right: 230, top: 480, height: 170, borderRadius: 30, background: "#26262B", border: "1px solid #34343A", padding: "34px 40px", fontSize: 36 }}>
              {ketikan ? <span>{ketikan}</span> : <span style={{ color: muted }}>Reply to Claude…</span>}
              {kedip(f) && <span style={{ display: "inline-block", width: 3, height: 40, marginLeft: 4, verticalAlign: "text-bottom", background: fg }} />}
            </div>
          </>
        )}
      </div>
    </div>
  );
};

export type ChatGelapProps = {
  /** 1 = satu jendela (c02a/b) · 3 = tiga jendela berdampingan (c02c) */
  jendela?: 1 | 3;
  /** satu jendela: frame kursor You klik "New chat"; sebelum itu mode balasan */
  newChatDi?: number;
  /** frame ketik ulang prompt di chat baru */
  ketikDi?: number;
  /** frame kartu muncul di balasan (morph dari kartu c01e) */
  kartuDi?: number;
  /** tiga jendela: frame garis oranye menyorot kartu */
  sorotDi?: number;
  kamera?: KunciKamera[];
  kursor?: boolean;
  f?: number;
};

export const ChatGelap: React.FC<ChatGelapProps> = ({ jendela = 1, newChatDi, ketikDi, kartuDi, sorotDi, kamera = [], kursor = true, f: fProp }) => {
  const f = useF(fProp);
  const { fps } = useVideoConfig();
  const km = kartuDi === undefined ? 1 : move(f, kartuDi, 10, "land");

  if (jendela === 3) {
    const w = 600, gap = 30;
    return (
      <BlokAkar latar="#0F0F11">
        <Kamera2D f={f} keys={kamera}>
          <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", gap }}>
            {[0, 1, 2].map((i) => {
              const sor = sorotDi === undefined ? 0 : move(f, sorotDi + react([0, 1, 2][i], fps), 5, "land");
              return (
                <div key={i} style={{ width: w, height: (w * 9) / 16, borderRadius: 14, overflow: "hidden", boxShadow: "0 20px 50px rgba(0,0,0,0.5)", border: "1px solid #2E2E34" }}>
                  <div style={{ width: 1920, height: 1080, transform: `scale(${w / 1920})`, transformOrigin: "0 0" }}>
                    <JendelaChat f={f} mode="balasan" sorot={sor} kartuMasuk={km} />
                  </div>
                </div>
              );
            })}
          </div>
        </Kamera2D>
      </BlokAkar>
    );
  }

  const baru = newChatDi !== undefined && f >= newChatDi + 2;
  const jalur =
    newChatDi !== undefined
      ? [
          { x: 760, y: 420, at: 0 },
          { x: TOMBOL_NEW_CHAT.x + 10, y: TOMBOL_NEW_CHAT.y + 8, at: newChatDi - 16, dur: 13 },
        ]
      : [];
  return (
    <BlokAkar latar={TOKENS.colors.claudeDark}>
      <Kamera2D f={f} keys={kamera}>
        <JendelaChat
          f={f}
          mode={baru ? "kosong" : "balasan"}
          ketikDi={ketikDi}
          kartuMasuk={km}
          recentBaru={baru ? move(f, newChatDi! + 2, 8, "land") : 0}
        />
        {kursor && jalur.length > 0 && <KursorKolab akar={false} f={f} nama="You" jalur={jalur} klik={[newChatDi!]} skala={2.2} />}
      </Kamera2D>
    </BlokAkar>
  );
};
