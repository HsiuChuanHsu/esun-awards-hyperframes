const fs = require("node:fs");
const path = require("node:path");
const { getAssetKeys, getAsset } = require("node:sea");
const serverModule = { exports: {} };
const serverSource = Buffer.from(getAsset("scripts/local-server.cjs")).toString("utf8");
new Function("require", "module", "exports", serverSource)(
  require, serverModule, serverModule.exports,
);
const { startLocalServer, openBrowser } = serverModule.exports;

function runtimeRoot() {
  const localAppData = process.env.LOCALAPPDATA;
  if (!localAppData) throw new Error("找不到 Windows 的 LOCALAPPDATA 資料夾。");
  return path.join(localAppData, "EsunAwardsHyperFrames", "runtime");
}

function extractRuntime(root) {
  fs.mkdirSync(root, { recursive: true });
  for (const key of getAssetKeys()) {
    if (key === "scripts/local-server.cjs") continue;
    const target = path.resolve(root, key);
    const relative = path.relative(root, target);
    if (relative.startsWith("..") || path.isAbsolute(relative)) throw new Error(`無效的內嵌檔案路徑：${key}`);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, Buffer.from(getAsset(key)));
  }
}

(async () => {
  try {
    const root = runtimeRoot();
    extractRuntime(root);
    const { url } = await startLocalServer(root);
    console.log("玉山頒獎典禮播放器已啟動。關閉此視窗即可結束。\n" + url);
    if (process.env.ESUN_NO_OPEN !== "1") openBrowser(url);
  } catch (error) {
    console.error("播放器啟動失敗：" + (error.stack || error.message || error));
    process.exitCode = 1;
  }
})();
