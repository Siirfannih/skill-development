// index.ts — satu pintu impor AE-Primitives. Butuh `curves.ts` di folder induk (../curves).
export * from "./presets";

// inti: interpolasi, kecepatan, filter
export * from "./inti/aeKeyframe";
export * from "./inti/gerak";
export * from "./inti/acak";
export * from "./inti/DirectionalBlur";
export * from "./inti/DirectionalBlurPulse";
export * from "./inti/SpeedGraphEase";

// kamera
export * from "./kamera/SpatialAnchorCamera";
export * from "./kamera/MotionBlurWrapper";
export * from "./kamera/ContinuousCameraDrift";

// kedalaman
export * from "./kedalaman/SpatialDepthStage";

// transisi antar adegan
export * from "./transisi/WhipPanTransition";
export * from "./transisi/GridFlashReveal";
export * from "./transisi/SceneChain";
export * from "./transisi/MosaicBlockReveal";

// aksen ketukan
export * from "./aksen/FlashCut";
export * from "./aksen/InvertFlash";

// teks
export * from "./teks/HighlighterSweep";

// tekstur & grade
export * from "./tekstur/SelectiveColorSpotlight";
export * from "./tekstur/Scrim";

// tata-letak (Kasus B bug 1–2): split berbasis wajah, kartu mengambang, panggung penuh, ganti tanpa tabrakan
export * from "./tata-letak/token";
export * from "./tata-letak/rentangFrame";
export * from "./tata-letak/faceAware";
export * from "./tata-letak/FaceAwareSplit";
export * from "./tata-letak/FloatingCard";
export * from "./tata-letak/FullStageCutaway";
export * from "./tata-letak/SequenceSwap";

// AE-Primitives v2 (audit 8 Des, Protokol 4): kursor manusiawi, kamera tak pernah diam, mosaik, kit talking-head.
// Semua angka di komponen ini DEFAULT yang bisa diubah, bukan aturan.
export * from "./kursor/lintasanKursor";
export * from "./kursor/ArcCursor";
export * from "./talking-head/TalkingHeadProgressTrack";
export * from "./talking-head/TalkingHeadPunchIn";
export * from "./talking-head/FloatingCallout";

// W5 (uji style frame 8 Des): aset lewat ID manifes, penerap permukaan taktil preset, judul editorial dari token preset.
export * from "./aset/MediaSlot";
export * from "./tekstur/PermukaanTaktil";
export * from "./teks/JudulEditorial";

// Perbaikan kualitas visual (8 Des, setelah review still): grade footage sebelum grafis, kolase kartu bukti berlapis.
export * from "./tekstur/GradeFootage";
export * from "./tata-letak/KolaseKartu";
