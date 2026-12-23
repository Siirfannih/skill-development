const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const canvas = require("./canvas_frames");

test("legacy, complete, preview, missing, duplicate and mixed frames", t => {
  const dir = fs.mkdtempSync(path.join(require("node:os").tmpdir(), "vd-test-"));
  t.after(() => fs.rmSync(dir, {recursive:true}));
  assert.equal(canvas.read(dir,[3]), null);
  const frame = {type:"frame", width:900, height:1200};
  const save = second => fs.writeFileSync(path.join(dir,"canvas-frames.json"), JSON.stringify([frame,second]));
  save(frame);
  assert.deepEqual(canvas.read(dir,[1,2]),frame);
  assert.deepEqual(canvas.read(dir,[2],true),frame);
  for (const nums of [[1],[1,1],[2,1],[]]) assert.throws(()=>canvas.read(dir,nums));
  assert.throws(()=>canvas.read(dir,[3],true));
  save({...frame,width:800});
  assert.throws(()=>canvas.read(dir,[1,2]));
});

test("rendered boxes, including scale drift", async () => {
  const page = {locator:()=>({evaluateAll:async()=>[[900,1200]]})};
  await canvas.verify(page,{width:900,height:1200},1);
  await assert.rejects(canvas.verify(page,{width:900,height:1200},2));
  await assert.rejects(canvas.verify(page,{width:450,height:600},1));
});
