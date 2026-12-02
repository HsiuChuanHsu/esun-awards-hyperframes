// 零相依的本機伺服器：node scripts/serve.mjs → 開啟播放器
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { startLocalServer, openBrowser } = require("./local-server.cjs");
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const { url } = await startLocalServer(root, { port: Number(process.env.PORT || 8080) });
console.log(`現場播放器：${url}（Ctrl+C 結束）`);
if (!process.env.NO_OPEN) openBrowser(url);
