import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const buildDir = path.join(root, "out", "windows-x64");
const output = path.join(buildDir, "EsunAwardsHyperFrames.exe");
const main = path.join(root, "scripts", "standalone.cjs");
const sharedServer = path.join(root, "scripts", "local-server.cjs");
const assets = {};

function add(relative) {
  const absolute = path.join(root, relative);
  if (!fs.existsSync(absolute) || !fs.statSync(absolute).isFile()) throw new Error(`缺少執行所需檔案：${relative}`);
  assets[relative.replaceAll("\\", "/")] = absolute;
}

function addDirectory(relative) {
  const directory = path.join(root, relative);
  if (!fs.existsSync(directory)) throw new Error(`缺少執行所需資料夾：${relative}`);
  for (const entry of fs.readdirSync(directory, { withFileTypes: true })) {
    const child = path.join(relative, entry.name);
    if (entry.isDirectory()) addDirectory(child);
    else if (entry.isFile()) add(child);
  }
}

for (const file of ["live.html", "index.html", "settings.html", "data.js"]) add(file);
addDirectory("compositions");
addDirectory("assets");
fs.mkdirSync(buildDir, { recursive: true });
const configPath = path.join(buildDir, "sea-config.json");
fs.writeFileSync(configPath, JSON.stringify({
  main,
  mainFormat: "commonjs",
  output,
  disableExperimentalSEAWarning: true,
  useCodeCache: true,
  execArgvExtension: "none",
  assets: { "scripts/local-server.cjs": sharedServer, ...assets },
}, null, 2));

if (process.platform !== "win32" || process.arch !== "x64") {
  throw new Error("Windows SEA 必須在 Windows x64 runner 上建置。");
}
const [nodeMajor, nodeMinor] = process.versions.node.split(".").map(Number);
if (nodeMajor < 25 || (nodeMajor === 25 && nodeMinor < 5)) {
  throw new Error(`Node.js 25.5 以上才內建 --build-sea；目前版本 ${process.version}`);
}

execFileSync(process.execPath, ["--build-sea", configPath], { cwd: root, stdio: "inherit" });
console.log(`已建立 ${path.relative(root, output)}（${(fs.statSync(output).size / 1024 / 1024).toFixed(1)} MB）`);
