// Host-side preparation only. Never infer a style, approve a design or call a model.
const fs = require("node:fs");
const path = require("node:path");
const {createHash} = require("node:crypto");
const canvas = require("./canvas_frames");
const sha = buf => createHash("sha256").update(buf).digest("hex");

function inputs(root, previous) {
  const files = ["BRIEF-ASLI.txt", "canvas-frames.json"];
  const photos = path.join(root,"photos");
  if (fs.existsSync(photos)) {
    if (!fs.lstatSync(photos).isDirectory()) throw Error("Expected a local photos directory");
    for (const name of fs.readdirSync(photos).sort()) {
      if (/\.(png|jpe?g|webp|avif)$/i.test(name)) files.push("photos/"+name);
    }
  }
  if (fs.existsSync(path.join(root,"assets/manifest.json"))) {
    if (!fs.lstatSync(path.join(root,"assets")).isDirectory()) throw Error("Invalid assets");
    files.push("assets/manifest.json");
  }
  const entries = files.map(name => [name,path.join(root,name)]);
  if (previous) entries.push(["pertama.jpg",previous]);
  for (const [,src] of entries) {
    const st = fs.lstatSync(src);
    if (!st.isFile() || !st.size) throw Error("Empty or non-local file: "+src);
  }
  const frames = JSON.parse(fs.readFileSync(path.join(root,"canvas-frames.json"),"utf8"));
  canvas.read(root,frames.map((_,i)=>i+1));
  return entries;
}

function prepare(root, dest, previous) {
  const entries = inputs(root,previous);
  fs.mkdirSync(dest,{mode:0o700}); // refuse existing work, even if apparently empty
  for (const name of ["photos","assets","slides"]) fs.mkdirSync(path.join(dest,name));
  const hashes = {};
  for (const [name,src] of entries) {
    const out = path.join(dest,name);
    fs.copyFileSync(src,out,fs.constants.COPYFILE_EXCL);
    hashes[name] = sha(fs.readFileSync(out));
  }
  return hashes;
}

function check(dest, hashes) {
  const actual = inputs(dest,hashes["pertama.jpg"] ? path.join(dest,"pertama.jpg") : undefined);
  for (const [name,src] of actual) {
    if (name==="assets/manifest.json" && !(name in hashes)) continue;
    if (sha(fs.readFileSync(src)) !== hashes[name]) throw Error("Input changed: "+name);
  }
  for (const name of Object.keys(hashes)) {
    if (!actual.some(([f])=>name===f)) throw Error("Input missing: "+name);
  }
  if (!hashes["pertama.jpg"] && fs.existsSync(path.join(dest,"pertama.jpg"))) throw Error("Unexpected reference");
}
module.exports = {prepare, check};
if (require.main===module) {
  const [mode,a,b,c] = process.argv.slice(2);
  if (mode==="prepare" && a && b) console.log(JSON.stringify(prepare(a,b,c),null,2));
  else if (mode==="check" && a && b) check(a,JSON.parse(fs.readFileSync(b,"utf8")));
  else throw Error("prepare SOURCE NEW_DIR [PREVIOUS_JPEG] or check DIR INPUTS_JSON");
}
