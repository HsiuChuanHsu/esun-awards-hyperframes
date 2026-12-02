// npm install 後自動執行：把 GSAP、HyperFrames runtime／player 複製到 assets/vendor，
// 並在沒有字體檔時下載思源黑體（Noto Sans TC，SIL OFL 授權）。之後現場播放不需要網路。
import fs from "node:fs";
import path from "node:path";
import https from "node:https";
import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const vendor = path.join(root, "assets/vendor");
fs.mkdirSync(vendor, { recursive: true });
const copies = [
  ["node_modules/gsap/dist/gsap.min.js", "gsap.min.js"],
  ["node_modules/@hyperframes/core/dist/hyperframe.runtime.iife.js", "hyperframe.runtime.iife.js"],
  ["node_modules/@hyperframes/player/dist/hyperframes-player.global.js", "hyperframes-player.global.js"],
];
for (const [from, to] of copies) {
  fs.copyFileSync(path.join(root, from), path.join(vendor, to));
  console.log("✓ assets/vendor/" + to);
}
const fonts = path.join(root, "assets/fonts");
fs.mkdirSync(fonts, { recursive: true });
const hasFont = ["NotoSansTC-VF-subset.woff2", "NotoSansTC-VF.ttf"].some((f) => fs.existsSync(path.join(fonts, f)));
if (hasFont) { console.log("✓ 字體已存在"); process.exit(0); }
const url = "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf";
const dest = path.join(fonts, "NotoSansTC-VF.ttf");
function get(u, n = 0) {
  https.get(u, (res) => {
    if (res.statusCode >= 300 && res.statusCode < 400 && res.headers.location && n < 5) return get(res.headers.location, n + 1);
    if (res.statusCode !== 200) { console.warn("⚠️ 字體下載失敗（" + res.statusCode + "），畫面會改用系統的蘋方字體"); return; }
    const out = fs.createWriteStream(dest + ".part");
    res.pipe(out);
    out.on("finish", () => { fs.renameSync(dest + ".part", dest); console.log("✓ assets/fonts/NotoSansTC-VF.ttf"); });
  }).on("error", (e) => console.warn("⚠️ 字體下載失敗：" + e.message + "，畫面會改用系統的蘋方字體"));
}
get(url);
