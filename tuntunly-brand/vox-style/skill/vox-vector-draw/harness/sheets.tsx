// sheets.tsx: the review sheets. Each entry renders one PNG via harness/render.mjs.
import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import {
  Character, POSES, walk, idle, blendPose, spring, Grain, useTheme, seatedHipY, seatHeightFor, handPositions, RIG,
  Book, Phone, Bulb, Coins, BarChart, LineChart, Laptop, LaptopSide, Desk, Chair, DeskLamp, Plant, Shop, chairSizeFor,
  Backdrop, LightPool, Sun, Moon, Window, WallClock, Door, DeskFront, Counter, Coin, Pencil, PaperSheet, seatedFront, standingBehind,
} from "../lib";
import { DeskScene } from "../examples/DeskScene";
import { Hand } from "../lib/parts";
import { NewPartsR8 } from "./sheet-r8";

type Sheet = { name: string; w: number; h: number; render: () => React.ReactElement };

const Label: React.FC<{ x: number; y: number; children: string }> = ({ x, y, children }) => {
  const t = useTheme();
  return <text x={x} y={y} textAnchor="middle" fontFamily="JetBrains Mono, DejaVu Sans Mono, monospace" fontSize={22} fill={t.ink} opacity={0.6}>{children}</text>;
};
const Paper: React.FC<{ w: number; h: number; children: React.ReactNode }> = ({ w, h, children }) => {
  const t = useTheme();
  return (
    <svg xmlns="http://www.w3.org/2000/svg" width={w} height={h} viewBox={`0 0 ${w} ${h}`}>
      <rect width={w} height={h} fill={t.paper} />
      {children}
      <Grain width={w} height={h} />
    </svg>
  );
};

const H = 470; // figure height in the pose row

const SeatedAt: React.FC<{ x: number; floor: number; h: number; pose: keyof typeof POSES; desk?: boolean; lamp?: boolean; props?: Partial<React.ComponentProps<typeof Character>> }> = ({ x, floor, h, pose, desk, lamp, props }) => {
  const seat = seatHeightFor(h);
  const hip = seatedHipY(floor - seat, h);
  const c = { x, y: hip, height: h, anchor: "hip" as const, pose: POSES[pose] };
  const hands = handPositions(c);
  const k = h / RIG.total;
  const surface = Math.max(hands.L.y, hands.R.y) + 22 * k;       // desk top just under the hands
  const dSize = (floor - surface) * 700 / 370;                    // Desk whose top lands on `surface`
  const lapS = h * 0.3;
  const deskX = Math.min(hands.L.x, hands.R.x) - 30 * k + (350 * dSize) / 700;       // desk top starts under the hands
  const kneeFront = x + (RIG.hipXSide + RIG.thigh + RIG.thighW[1] / 2 + 24) * k;
  const overhang = Math.max(0, ((kneeFront - deskX) * 700) / dSize + 330);          // left leg clears the knees
  return (
    <g>
      <Chair x={x + 20 * k} y={floor} size={chairSizeFor(seat)} />
      <Character {...c} {...props} />
      {desk ? <Desk x={deskX} y={floor} size={dSize} overhang={overhang} /> : null}
      {desk && lamp ? <DeskLamp x={deskX + dSize * 0.32} y={surface} size={h * 0.36} /> : null}
      {desk ? <LaptopSide x={Math.max(hands.R.x + 50 * k, deskX - (350 * dSize) / 700 + lapS * 0.55)} y={surface} size={lapS} /> : null}
    </g>
  );
};

const CharacterSheet = () => {
  const floor = 640, cw = 270;
  const cells: [string, React.ReactNode][] = [
    ["stand", <Character x={0} y={floor} height={H} pose={POSES.stand} shadow />],
    ["point", <Character x={0} y={floor} height={H} pose={POSES.point} topColor="burnt" hairStyle="wavy" hair="ginger" skin="light" shadow />],
    ["wave", <Character x={0} y={floor} height={H} pose={POSES.wave} build="slim" top="sweater" topColor="green" hairStyle="bun" skin="brown" bottom="skirt" bottomColor="blue" shoeColor="burnt" shadow />],
    ["think", <Character x={0} y={floor} height={H} pose={POSES.think} top="shirt" topColor="sky" hairStyle="buzz" hair="grey" glasses shadow />],
    ["read", <Character x={0} y={floor} height={H} pose={POSES.read} top="hoodie" topColor="forest" hairStyle="curly" skin="deep" holdBoth={<Book x={0} y={30} size={115} open color="blue" />} shadow />],
    ["meditate", <Character x={0} y={floor - 30} height={H} pose={POSES.meditate} build="broad" top="hoodie" topColor="blue" hairStyle="curly" smile shoeColor="burnt" shadow />],
    ["sitType", <SeatedAt x={-80} floor={floor} h={H} pose="sitType" desk props={{ top: "tee", topColor: "green", hairStyle: "short", skin: "light" }} />],
    ["walk", <Character x={0} y={floor} height={H} pose={walk(0.15)} build="slim" top="shirt" topColor="yellow" hairStyle="long" hair="brown" skin="brown" bottomColor="blue" shadow />],
  ];
  const people: [string, React.ReactNode][] = [
    ["hijab + book", <Character x={0} y={1400} height={500} pose={POSES.read} build="slim" hairStyle="hijab" headwearColor="pink" top="sweater" topColor="sky" bottom="longSkirt" bottomColor="forest" skin="tan" holdBoth={<Book x={0} y={30} size={115} color="burnt" open />} shadow />],
    ["phone", <Character x={0} y={1400} height={500} pose={{ ...POSES.stand, head: 10, look: 0.3, shoulderR: 12, elbowR: -150, foreR: 0.9, wristR: 0, handR: "hold" }} holdR={<Phone x={0} y={70} size={150} />} top="tee" topColor="orange" hairStyle="curly" skin="deep" bottomColor="sky" shadow />],
    ["older + glasses", <Character x={0} y={1400} height={500} pose={POSES.point} build="broad" top="shirt" topColor="blue" collarColor="ink" hairStyle="buzz" hair="grey" skin="light" glasses bottomColor="sand" shadow />],
    ["long hair", <Character x={0} y={1400} height={500} pose={POSES.stand} build="slim" top="sweater" topColor="pink" hairStyle="long" hair="black" skin="brown" bottomColor="ink" shadow smile />],
  ];
  return (
    <Paper w={2160} h={1500}>
      {cells.map(([name, node], i) => (
        <g key={name} transform={`translate(${cw / 2 + i * cw} 0)`}>
          {node}
          <Label x={0} y={floor + 50}>{name}</Label>
        </g>
      ))}
      {people.map(([name, node], i) => (
        <g key={name} transform={`translate(${170 + i * 300} 0)`}>
          {node}
          <Label x={0} y={1450}>{name}</Label>
        </g>
      ))}
      <g transform="translate(1500 0)">
        <SeatedAt x={0} floor={1400} h={560} pose="sitType" desk lamp props={{ top: "hoodie", topColor: "burnt", hairStyle: "short", skin: "tan", shoeColor: "cream" }} />
        <Plant x={560} y={1400} size={260} />
        <Label x={260} y={1450}>scene: desk + chair + laptop</Label>
      </g>
    </Paper>
  );
};

const ObjectSheet = () => {
  const items: [string, React.ReactNode][] = [
    ["Book", <><Book x={-70} y={0} size={150} color="burnt" /><Book x={90} y={0} size={110} open color="blue" /></>],
    ["Phone", <Phone x={0} y={0} size={300} />],
    ["Bulb", <Bulb x={0} y={0} size={280} />],
    ["Coins", <Coins x={-40} y={0} size={170} count={6} />],
    ["BarChart", <BarChart x={0} y={0} size={340} />],
    ["LineChart", <LineChart x={0} y={0} size={340} />],
    ["Laptop (+ side)", <><Laptop x={-60} y={0} size={340} /><LaptopSide x={180} y={0} size={160} /></>],
    ["Desk + Chair", <><Desk x={40} y={0} size={360} /><Chair x={-150} y={0} size={120} /></>],
    ["DeskLamp", <DeskLamp x={-40} y={0} size={300} on />],
    ["Plant", <Plant x={0} y={0} size={320} />],
    ["Shop", <Shop x={0} y={0} size={380} />],
  ];
  const cols = 4, cw = 2160 / cols, rh = 480;
  return (
    <Paper w={2160} h={rh * 3 + 60}>
      {items.map(([name, node], i) => (
        <g key={name} transform={`translate(${cw / 2 + (i % cols) * cw} ${rh * (Math.floor(i / cols) + 1) - 40})`}>
          {node}
          <Label x={0} y={44}>{name}</Label>
        </g>
      ))}
    </Paper>
  );
};

// Motion strip: the same character sampled every few frames through stand → point → wave (spring blend + idle),
// and one walk stride. Checks that joints stay closed while angles change.
const MotionStrip = () => {
  const n = 10, cw = 216;
  const keys = [{ at: 0, pose: POSES.stand }, { at: 8, pose: POSES.point }, { at: 30, pose: POSES.wave }];
  const poseAt = (f: number) => {
    let p = keys[0].pose;
    for (let i = 1; i < keys.length; i++) if (f >= keys[i].at) p = blendPose(p, keys[i].pose, Math.min(1.06, spring(f - keys[i].at, 30)));
    return idle(p, f, 30, 1);
  };
  return (
    <Paper w={2160} h={1100}>
      {Array.from({ length: n }, (_, i) => {
        const f = i * 5;
        return (
          <g key={i} transform={`translate(${cw / 2 + i * cw} 0)`}>
            <Character x={0} y={480} height={400} pose={poseAt(f)} top="sweater" topColor="orange" hairStyle="curly" skin="brown" build="regular" shadow />
            <Label x={0} y={520}>{`f${f}`}</Label>
          </g>
        );
      })}
      {Array.from({ length: n }, (_, i) => (
        <g key={"w" + i} transform={`translate(${cw / 2 + i * cw} 0)`}>
          <Character x={0} y={1010} height={400} pose={walk(i / n)} top="tee" topColor="blue" hairStyle="short" skin="tan" bottomColor="sand" shadow />
          <Label x={0} y={1050}>{`walk ${(i / n).toFixed(1)}`}</Label>
        </g>
      ))}
    </Paper>
  );
};

// New parts (r7): architecture + light (day and night rows), front-view furniture fitted to the action poses, hands.
const NewParts = () => {
  const row1 = 760, row2 = 1640, row3 = 2140;
  const fh = 560; // figure height for the action poses
  const read = seatedFront({ x: 270, floor: row2, height: fh, pose: POSES.deskRead });
  const write = seatedFront({ x: 810, floor: row2, height: fh, pose: POSES.deskWrite, build: "slim" });
  const count = standingBehind({ x: 1350, floor: row2, height: fh, pose: POSES.countCoins, build: "broad" });
  const handsRow = (["relaxed", "hold", "pinch", "cup", "fist", "point", "open"] as const);
  return (
    <Paper w={2160} h={2400}>
      {/* row 1: day backdrop half / night backdrop half */}
      <svg x={0} y={0} width={1080} height={900} viewBox="0 0 1080 900"><Backdrop width={1080} height={900} ground={800} mode="day" />
        <Window x={260} y={560} size={300} mode="day"><Sun x={60} y={-260} size={110} halo={false} /></Window>
        <WallClock x={600} y={360} size={150} time={13.1} />
        <Door x={880} y={800} size={600} color="forest" />
        <Sun x={600} y={600} size={120} rays />
      </svg>
      <svg x={1080} y={0} width={1080} height={900} viewBox="0 0 1080 900"><Backdrop width={1080} height={900} ground={800} mode="night" />
        <LightPool x={760} y={540} rx={260} ry={220} />
        <Window x={280} y={560} size={300} mode="night" stars><Moon x={50} y={-250} size={90} /></Window>
        <WallClock x={620} y={300} size={150} time={23.3} color="sky" />
        <DeskFront x={760} y={800} size={420} tall={230} />
        <DeskLamp x={900} y={570} size={200} on mode="night" facing={-1} />
      </svg>
      <Label x={540} y={row1 + 120}>day: Backdrop · Window+Sun · WallClock · Door · Sun rays</Label>
      <Label x={1620} y={row1 + 120}>night: Backdrop · LightPool · Window+Moon · DeskFront · lamp</Label>
      {/* row 2: action poses fitted with the helpers. Layering: body → furniture → props on it → hands */}
      {(() => { const C = { ...read.character, top: "sweater" as const, topColor: "orange" as const, hairStyle: "short" as const, skin: "tan" as const, glasses: true };
        return <><Character {...C} layer="body" /><DeskFront x={270} y={row2} size={520} tall={read.tall} />
          <Book x={270} y={read.surface + 4} size={(read.hands.R.x - read.hands.L.x) * 0.98} open lying color="sky" /><Character {...C} layer="hands" /></>; })()}
      {(() => { const C = { ...write.character, top: "tee" as const, topColor: "green" as const, hairStyle: "hijab" as const, headwearColor: "pink" as const, skin: "brown" as const, holdR: <Pencil size={80} rotate={20} /> };
        return <><Character {...C} layer="body" /><DeskFront x={810} y={row2} size={520} tall={write.tall} color="burnt" />
          <PaperSheet x={(write.hands.L.x + write.hands.R.grip.x) / 2} y={write.surface + 6} size={230} /><Character {...C} layer="hands" /></>; })()}
      {(() => { const C = { ...count.character, top: "shirt" as const, topColor: "green" as const, hairStyle: "buzz" as const, hair: "grey" as const, skin: "deep" as const, glasses: true, holdR: <Coin size={50} /> };
        return <><Character {...C} layer="body" /><Counter x={1350} y={row2} size={560} tall={count.tall} />
          <Coins x={count.hands.R.grip.x + 70} y={count.surface} size={46} count={5} /><Coins x={count.hands.R.grip.x - 10} y={count.surface} size={46} count={2} />
          <Character {...C} layer="hands" /></>; })()}
      <Character x={1870} y={row2} height={fh} pose={POSES.countPalm} top="sweater" topColor="pink" hairStyle="bun" skin="light" bottom="longSkirt" bottomColor="blue" holdL={<g><Coin edge size={60} y={-6} /><Coin edge size={60} x={4} y={-16} /></g>} holdR={<Coin size={54} />} shadow />
      {(["deskRead + DeskFront", "deskWrite + PaperSheet", "countCoins + Counter", "countPalm (cup)"] as const).map((n, i) => <Label key={n} x={270 + i * 540} y={row2 + 50}>{n}</Label>)}
      {/* row 3: hands, big */}
      {handsRow.map((h, i) => (
        <g key={h} transform={`translate(${200 + i * 290} ${row3 - 150})`}>
          <g transform="scale(2.6)"><HandOnly shape={h} /></g>
          <Label x={0} y={170}>{h}</Label>
        </g>
      ))}
      <g transform={`translate(${2160 - 90} ${row3 + 120})`}><Coin size={110} /></g>
    </Paper>
  );
};
const HandOnly: React.FC<{ shape: "relaxed" | "hold" | "pinch" | "cup" | "fist" | "point" | "open" }> = ({ shape }) => {
  const t = useTheme();
  return <Hand shape={shape} skin={t.skin.tan} />;
};

export const SHEETS: Sheet[] = [
  { name: "new-parts", w: 2160, h: 2400, render: () => <NewParts /> },
  { name: "new-parts-r8", w: 2160, h: 2700, render: () => <NewPartsR8 /> },
  { name: "character-sheet", w: 2160, h: 1500, render: () => <CharacterSheet /> },
  { name: "object-sheet", w: 2160, h: 1500, render: () => <ObjectSheet /> },
  { name: "motion-strip", w: 2160, h: 1100, render: () => <MotionStrip /> },
  { name: "example-desk-f30", w: 1080, h: 1920, render: () => <DeskScene frame={30} /> },
  { name: "example-desk-f90", w: 1080, h: 1920, render: () => <DeskScene frame={90} /> },
];

export const toSvg = (s: Sheet) => renderToStaticMarkup(s.render());
