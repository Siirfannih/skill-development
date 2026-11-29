// Kit hidup di ../kit (di luar folder Remotion): modul seperti "remotion" dicari di node_modules proyek ini.
import path from "path";
import { Config } from "@remotion/cli/config";
Config.setDelayRenderTimeoutInMilliseconds(180000);
Config.overrideWebpackConfig((c) => ({
  ...c,
  resolve: { ...c.resolve, modules: [path.join(process.cwd(), "node_modules"), "node_modules"] },
}));
