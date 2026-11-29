# CATALOG: asset library (easy mode)

Source of truth: `library/catalog.tsx` (props) and `library/cast.tsx` (cast); this file and `catalog.json` are generated
from them by `library/gen-catalog.sh`. Easy mode uses only `status: ok`.

**8 cast members ok · 40 props ok · 1 draft.** Sheets: `library/sheets/cast-front-3q-side.png` · `library/sheets/cast-poses.png` · `library/sheets/props-1.png` · `library/sheets/props-2.png` · `library/sheets/interactions.png`

## Cast (all `status: ok`)

| id | name | age | role | build / skin / hair | clothes (default) | outfits | scale |
|---|---|---|---|---|---|---|---|
| `budi` | Budi | adult | pria dewasa, karyawan / ayah | regular / tan / short black | shirt blue, pants ink | santai, kurir | 1 |
| `rina` | Rina | adult | wanita dewasa berhijab, ibu / pembeli | slim / light / hijab black | sweater sky, longSkirt forest | kerja | 0.97 |
| `sari` | Sari | adult | wanita dewasa, dokter / guru | regular / brown / bun black | sweater orange, pants blue | dokter, guru | 0.98 |
| `joko` | Pak Joko | adult | pedagang / pekerja (pasar, warung) | broad / deep / buzz black | tee green, pants ink | petani, kemeja | 1 |
| `wati` | Mbah Wati | elder | lansia (nenek) | slim / tan / bun grey | sweater cream, longSkirt burnt | – | 0.92 |
| `andi` | Andi | teen | pelajar / mahasiswa | slim / light / wavy brown | hoodie yellow, pants blue | sekolah | 0.97 |
| `dika` | Dika | child | anak laki-laki ±7 tahun | slim / brown / curly black | tee yellow, pants blue | sekolah | 0.72 |
| `ayu` | Ayu | child | anak perempuan ±6 tahun | slim / tan / long black | tee pink, skirt forest | – | 0.7 |

Views: `front` `3q` `side`. Poses (`act(p, key, {prop, target})`): `stand` `hold` `carry` `point` `give` `receive` `pour` `type` `write` `phone` `wave` `think` `sit` `crouch` `walk`.
Children: Character `kid` (head × 1.36, legs × 0.76), 0.72 × the adult slot, exempt from `--check` SCALE.

## Props

| id | status | topic | grip anchors | size | how to use | thumb |
|---|---|---|---|---|---|---|
| `banknote` (Banknote) | **ok** | uang | center, pinchL, pinchR, top | 0.1–0.14 H (lebar lembar uang); sizeFor(BANKNOTE, H) | act(p, "hold", { prop: Banknote }) · vars { count: 3, color: "pink" } | ![](thumbs/banknote.png) |
| `coins` (Coins) | **ok** | uang | holdR={<Coin/>} for one coin; stacks lie on a surface | stack 0.05–0.06 H wide | <Coins x y size count/> on a counter; countCoins pose (SKILL §3.6) | ![](thumbs/coins.png) |
| `wallet` (Wallet) | **ok** | uang | grip, left, right, top, under | 0.1–0.13 H (lebar dompet); sizeFor(WALLET, H) | act(p, "hold", { prop: Wallet }) · give/receive | ![](thumbs/wallet.png) |
| `piggybank` (PiggyBank) | **ok** | uang | slot: piggySlot(pig) + placeInto (coin drop) | ≈ 0.18 H | SKILL §3.6 row 'dropping a coin' | ![](thumbs/piggybank.png) |
| `calculator` (Calculator) | **ok** | uang | grip, hold, screen, key | 0.12–0.16 H (tinggi kalkulator); sizeFor(CALCULATOR, H) | act(p, "hold", { prop: Calculator }) · type: touch(..., "key", { hand: "point" }) | ![](thumbs/calculator.png) |
| `card` (Card) | **ok** | uang | center, pinchL, pinchR, top | 0.08–0.11 H (lebar kartu); sizeFor(CARD, H) | act(p, "hold", { prop: Card }) · exchange(CARD, …, { from: "pinchL", to: "pinchR" }) | ![](thumbs/card.png) |
| `qris` (Qris) | **ok** | uang | top, code | 0.14–0.2 H (tinggi papan QRIS berdiri); sizeFor(QRIS, H) | stands on a counter: <Qris x y={top} size/>; a phone pointed at `code` | ![](thumbs/qris.png) |
| `receipt` (Receipt) | **ok** | uang | pinch, center | 0.1–0.14 H (panjang struk); sizeFor(RECEIPT, H) | act(p, "hold", { prop: Receipt }) (anchor pinch) | ![](thumbs/receipt.png) |
| `basket` (Basket) | **ok** | belanja | grip, rim | 0.24–0.28 H (lebar badan keranjang); sizeFor(BASKET, H) | act(p, "carry", { prop: Basket }) | ![](thumbs/basket.png) |
| `bag` (Bag) | **ok** | belanja | grip | 0.17–0.22 H (lebar badan tas); sizeFor(BAG, H) | act(p, "carry", { prop: Bag }) (default carry prop) | ![](thumbs/bag.png) |
| `plasticbag` (PlasticBag) | **ok** | belanja | ears, earL, earR, under, belly | 0.13–0.17 H (lebar badan kantong); sizeFor(PLASTIC_BAG, H) | exchange(PLASTIC_BAG, seller, buyer, { from: "ears", to: "under", giverHand: { hand: "fist", angle: 10 } }) · carry by "ears" | ![](thumbs/plasticbag.png) |
| `scale` (Scale) | **ok** | belanja | pan, panL, panR, dial | 0.17–0.22 H (lebar badan timbangan); sizeFor(SCALE, H) | stands on a counter/cart top; things lie at `pan` · vars contents chili | none | ![](thumbs/scale.png) |
| `cart` (Cart) | **ok** | belanja | surface (rest hands on `top`) | full frame width | <Cart x0 x1 top bottom sign/> = counter of Exchange counter:true | ![](thumbs/cart.png) |
| `counter` (Counter) | **ok** | belanja | surface; standingBehind() fits it | top ≈ 0.47 H | warung etalase behind a seller (SKILL §3.6) | ![](thumbs/counter.png) |
| `canshelf` (CanShelf) | **ok** | belanja | none (background set piece, plane 1) | w in px | shop wall behind people | ![](thumbs/canshelf.png) |
| `mug` (Mug) | **ok** | dapur | handle, rim, side | 0.08–0.1 H (tinggi badan mug); sizeFor(MUG, H) | touch(p, MUG, place, "handle") | ![](thumbs/mug.png) |
| `cup` (Cup) | **ok** | dapur | rim, handle, saucerL, saucerR, under | 0.1–0.13 H (lebar bibir cangkir); sizeFor(CUP, H) | pour target / exchange by saucerL-saucerR | ![](thumbs/cup.png) |
| `pitcher` (Pitcher) | **ok** | dapur | handle, spout, rim | 0.08–0.1 H (tinggi badan pitcher); sizeFor(PITCHER, H) | act(p, "pour") (default pour prop, drawn 0.15 H) | ![](thumbs/pitcher.png) |
| `plate` (Plate) | **ok** | dapur | rimL, rimR, under, underL, underR | 0.14–0.18 H (lebar piring); sizeFor(PLATE, H) | act(p, "give", { prop: Plate }) · exchange rimL/rimR | ![](thumbs/plate.png) |
| `bowl` (Bowl) | **ok** | dapur | rim, rimL, rimR, under, underL, underR | 0.12–0.16 H (lebar bibir mangkuk); sizeFor(BOWL, H) | exchange(BOWL, …, { from: "rimL", to: "rimR" }) | ![](thumbs/bowl.png) |
| `pot` (Pot) | **ok** | dapur | top, earL, earR | 0.16–0.22 H (lebar badan panci); sizeFor(POT, H) | on a counter + <Steam/>; carry by earL/earR | ![](thumbs/pot.png) |
| `book` (Book) | **ok** | belajar | holdBoth (open) / holdR (closed) | open ≈ 0.22 H, closed 0.12 H | POSES.read + holdBoth={<Book open/>} | ![](thumbs/book.png) |
| `smartphone` (Smartphone) | **ok** | belajar | grip, side, screen, top | 0.14–0.17 H (tinggi ponsel); sizeFor(SMARTPHONE, H) | act(p, "phone") / act(p, "type") (default) | ![](thumbs/smartphone.png) |
| `phone` (Phone) | **ok** | belajar | holdR (thumb on the bezel), hero offset | 0.16 H | Phone screen={…} hero (custom screen) | ![](thumbs/phone.png) |
| `laptop` (Laptop / LaptopSide) | **ok** | belajar | typeOn(keys) | 0.3 H | desk scenes: seatedSide()/seatedFront() (SKILL §3.5) | ![](thumbs/laptop.png) |
| `clipboard` (Clipboard) | **ok** | belajar | grip, gripR, pen, top | 0.16–0.22 H (tinggi papan); sizeFor(CLIPBOARD, H) | act(p, "write") / act(p, "hold") (default hold prop) | ![](thumbs/clipboard.png) |
| `calendar` (Calendar) | **ok** | belajar | hang, top, pinch | 0.16–0.24 H (lebar kalender); sizeFor(CALENDAR, H) | on a wall (bg) or held by pinch; vars circle = day index | ![](thumbs/calendar.png) |
| `whiteboard` (Whiteboard) | **ok** | belajar | whiteboardSlot(board).point(i) for pointAt | ≈ 0.75 H wide | pairAtBoard (SKILL §10.1) | ![](thumbs/whiteboard.png) |
| `barchart` (BarChart) | **ok** | belajar | none (on a board/screen) | free | inside Whiteboard children or as a graphic | ![](thumbs/barchart.png) |
| `bulb` (Bulb) | **ok** | belajar | none (idea symbol above a head) | 0.2 H | beat 'idea': pops above the thinker | ![](thumbs/bulb.png) |
| `wallclock` (WallClock) | **ok** | rumah | none (wall) | ≈ 0.15 H | time of day: time={23.75} | ![](thumbs/wallclock.png) |
| `parcel` (Parcel) | **ok** | rumah | gripL, gripR, under, top | 0.2–0.28 H (lebar muka depan kardus); sizeFor(PARCEL, H) | act(p, "give") (default give prop) · exchange gripL/gripR | ![](thumbs/parcel.png) |
| `desk-chair` (Desk + Chair) | **ok** | rumah | fitted by seatedSide()/seatedFront() | from the fit helper | never placed by eye (SKILL §3.5) | ![](thumbs/desk-chair.png) |
| `desklamp` (DeskLamp) | **ok** | rumah | none | 0.25–0.3 H | night desk: part=light → book → part=lamp | ![](thumbs/desklamp.png) |
| `umbrella` (Umbrella) | **ok** | luar | handle, top, edgeL, edgeR | 0.55–0.65 H (lebar kubah); sizeFor(UMBRELLA, H) | holdIt(p, "R", UMBRELLA, handPt, { anchor: "handle" }) + mood rain | ![](thumbs/umbrella.png) |
| `stethoscope` (Stethoscope) | **ok** | kesehatan | face, grip, tube | 0.05–0.07 H (panjang kepala stetoskop (cakram + tangkai)); sizeFor(STETHOSCOPE, H) | touch(doc, STETHOSCOPE, { …chestOf(patient), at: "face" }, "grip", { hand: "pinch" }) + <StethoscopeTube neck={neckOf(doc)} …/> | ![](thumbs/stethoscope.png) |
| `firstaid` (FirstAid) | **ok** | kesehatan | handle, under, gripL, gripR | 0.2–0.26 H (lebar kotak); sizeFor(FIRST_AID, H) | act(p, "carry", { prop: FirstAid }) (anchor handle) · on a shelf | ![](thumbs/firstaid.png) |
| `wateringcan` (WateringCan) | **ok** | kebun | handle, spout, body, back | 0.22–0.28 H (lebar badan gembor); sizeFor(WATERING_CAN, H) | act(p, "pour", { prop: WateringCan, target }) + touch(..., "back") for the second hand | ![](thumbs/wateringcan.png) |
| `plant` (Plant) | **ok** | kebun | pour target = pot top (size/300 × 130 above y) | 0.3–0.35 H | <Plant x y size/> on the ground or a table | ![](thumbs/plant.png) |
| `bike` (Bike) | **ok** | kendaraan | rearAxle, frontAxle, rimTop, rimBack, rimFront, tireLow, saddle | 0.42–0.48 H (diameter roda); sizeFor(BIKE, H) | HeroFull prop slot; hands on saddle/rim with touch() | ![](thumbs/bike.png) |
| `scooter` (Scooter) | **draft** | kendaraan | none (parked; rider pose not solved) | ≈ 0.9 H long | HeroFull prop slot / background (depth) · riding pose not in the library: request it | ![](thumbs/scooter.png) |

## Brief list → library (replacements)

- buku `book` · ponsel `smartphone`/`phone` · laptop `laptop` · uang kertas `banknote` · koin `coins` · dompet `wallet` · celengan `piggybank` · kalkulator `calculator` · kartu ATM/QRIS `card` + `qris` · struk `receipt` · keranjang `basket` · tas belanja `bag` · kantong plastik `plasticbag` · gelas/mug `mug`/`cup` · piring/mangkuk `plate`/`bowl` · panci `pot` · timbangan `scale` · papan tulis `whiteboard` · grafik `barchart` · bohlam `bulb` · jam `wallclock` · kalender `calendar` · kotak paket `parcel` · gerobak `cart` · etalase/rak `counter`/`canshelf` · meja/kursi `desk-chair` · payung `umbrella` · sepeda/motor `bike` (ok) / `scooter` (draft) · tanaman/gembor `plant` + `wateringcan` · stetoskop/P3K `stethoscope` + `firstaid`.
- Added beyond the brief because the blind tests needed them: `clipboard` (doctor/teacher write pose), `pitcher` (default pour), `desklamp`.
- Flipchart: not separate; `whiteboard` covers it (same pointing slot). Scooter is `draft`: it renders well parked, but no rider pose is solved, so easy mode must not put a person on it (write REQUEST.md).
