import { Config } from "@remotion/cli/config";
// Satu sumber flag GL headless skill: toolkit/latar/gl-headless.json (disalin mulai.sh ke src/toolkit/latar/).
import gl from "./src/toolkit/latar/gl-headless.json";

Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(92);
Config.setConcurrency(2);
Config.setDelayRenderTimeoutInMilliseconds(180000);
// Latar shader (LightWaveBg) butuh WebGL. Env GL / profil mesin (scripts/juri/render.sh) tetap menang saat render produksi.
Config.setChromiumOpenGlRenderer(gl.remotion_gl as Parameters<typeof Config.setChromiumOpenGlRenderer>[0]);
