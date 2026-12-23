// Canvas owns presets. Only import trusted Canvas code at setup, never from a design.
const fs = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const manifest = dir => path.join(dir, "canvas-frames.json");

function validate(frames) {
  if (!Array.isArray(frames) || !frames.length ||
      frames.some(f => f?.type !== "frame" ||
        ![f.width, f.height].every(n => Number.isSafeInteger(n) && n > 0) ||
        f.width !== frames[0].width || f.height !== frames[0].height))
    throw Error("Expected a uniform Canvas carousel");
  return frames;
}

async function create(source, preset, count) {
  if (!Number.isSafeInteger(count) || count < 1 || !preset) throw Error("Invalid preset/count");
  const {createCarouselItems} = await import(pathToFileURL(path.resolve(source)).href);
  const frames = validate(createCarouselItems({x:0, y:0, count, preset}));
  if (frames.length !== count || frames.some(f => f.preset !== preset))
    throw Error("Canvas changed the requested preset/count");
  return frames;
}

function read(dir, nums, single = false) {
  if (!fs.existsSync(manifest(dir))) return null;
  const frames = validate(JSON.parse(fs.readFileSync(manifest(dir), "utf8")));
  if (single ? nums.length !== 1 || !frames[nums[0]-1] :
      nums.length !== frames.length || nums.some((n,i) => n !== i+1))
    throw Error("Slide numbers do not match Canvas frames");
  return frames[0];
}

function css(frame) {
  if (!frame) return "";
  const {width:w,height:h} = frame;
  return '<style data-canvas>body > section.slide{box-sizing:border-box!important;position:relative!important;overflow:hidden!important;flex:none!important;' +
    ['','min-','max-'].map(p => p+'width:'+w+'px!important;'+p+'height:'+h+'px!important;').join('')+'</style>';
}

async function verify(page, frame, count) {
  if (!frame) return;
  const boxes = await page.locator("body > section.slide").evaluateAll(nodes =>
    nodes.map(n => [n.getBoundingClientRect().width,n.getBoundingClientRect().height]));
  if (boxes.length !== count || boxes.some(([w,h]) => w !== frame.width || h !== frame.height))
    throw Error("Rendered slides do not match Canvas frames");
}

module.exports = {create, read, css, verify};
if (require.main === module) {
  const [source, dir, preset, count] = process.argv.slice(2);
  create(source, preset, Number(count)).then(frames =>
    fs.writeFileSync(manifest(dir), JSON.stringify(frames,null,2)+"\n", {flag:"wx"}))
    .catch(err => { console.error(err.message); process.exitCode = 1; });
}
