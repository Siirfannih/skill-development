---
# BRAND.md · exact brand values. Status: DRAFT (colours wait for the owner's final palette). Unknown = "?".
merek: Tuntunly
slug: tuntunly
bahasa: [id]
warna:
  latar: "#E8E3DA"            # paper ground for two-ink content
  teks: "#17161C"             # charcoal ink
  aksen: "#2747FF"            # cobalt: headlines, the 'third ink' when it overprints orange
  aksen_2: "#FF5A1F"          # orange: the mascot printed in ink
  negatif: "?"
huruf:
  judul:   {keluarga: "Bricolage Grotesque", bobot: 600, file: "?"}
  isi:     {keluarga: "Plus Jakarta Sans", bobot: 500, file: "?"}
  huruf_kedua: {keluarga: "?", peran: "?", frekuensi: "?"}
logo:
  terang: aset/logo/ikon.svg
  gelap:  aset/logo/ikon.svg
  ruang_kosong_min: "half the icon width on every side"
format_utama: ["4:5 1080x1350", "9:16 1080x1920"]
---

# Tuntunly (DRAFT)

## Who it is for
Tuntunly Canvas is a creative workspace for creators, designers, students and educators. Content should feel like a friend who has been stuck at the same blank page: playful and a bit cheeky, but always pointing to the next step. Copy is spoken Indonesian, written with the repo writing skill before any design.

## Colour
Two inks on paper. Cobalt carries the words, orange carries the mascot; where they overlap (multiply) a dark third colour appears by itself. Neutral grey only for "many things" or "discarded things". No red for offers or prices. Pending: the owner may replace this palette; when he does, update the YAML above and keep the two-ink logic.

## Type
Bricolage Grotesque SemiBold for headlines (tight, -0.045em), Plus Jakarta Sans for small text and meta. The logo wordmark uses Bricolage Grotesque ExtraBold lowercase, -0.04em (not yet outlined to vector).

## Logo
The icon is the mascot itself: a tilted paper sheet with a curled top-right corner and a drawn face, on a cobalt squircle (`aset/logo/ikon.svg`). Below 24 px use `ikon-kecil.svg` (no face). Product lockup: icon + "Canvas" large + "by Tuntunly" small. Approved by the owner: `contoh/bagus/logo-ikon.png`.

## Voice
Spoken Indonesian ("ga", not "tidak"), humour from real creator situations, no commands when the goal is not action, no invented numbers or time details.

## Do and don't
- Do: let the mascot act out the message; keep one reading path per slide; use real photos of quoted people.
- Don't: put the mascot on every slide; let the mascot compete with a photo; draw it front-facing while it works on something.

## Other assets
Mascot rules, poses and the two-ink content system: `DESIGN.md`. Pose SVGs: `aset/maskot/`. Generator code (poses, faces, ink system): `aset/kode/`.
