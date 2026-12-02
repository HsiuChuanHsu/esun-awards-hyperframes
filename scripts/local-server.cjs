const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const { spawn } = require("node:child_process");

const types = {
  ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
  ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg", ".wav": "audio/wav", ".mp3": "audio/mpeg",
  ".mp4": "video/mp4", ".woff2": "font/woff2", ".ttf": "font/ttf",
  ".json": "application/json; charset=utf-8",
};

function isInside(root, file) {
  const relative = path.relative(root, file);
  return relative === "" || (!relative.startsWith(`..${path.sep}`) && relative !== ".." && !path.isAbsolute(relative));
}

function startLocalServer(root, { port = 0 } = {}) {
  const base = path.resolve(root);
  const server = http.createServer((req, res) => {
    let pathname;
    try { pathname = decodeURIComponent(new URL(req.url, "http://127.0.0.1").pathname); }
    catch { res.writeHead(400); return res.end("bad request"); }

    const relative = pathname === "/" ? "live.html" : pathname.replace(/^[/\\]+/, "");
    const file = path.resolve(base, relative);
    if (!isInside(base, file)) { res.writeHead(403); return res.end("forbidden"); }

    fs.stat(file, (err, stat) => {
      if (err || !stat.isFile()) { res.writeHead(404); return res.end("not found"); }
      const type = types[path.extname(file).toLowerCase()] || "application/octet-stream";
      const rangeHeader = req.headers.range;
      const match = rangeHeader && /^bytes=(\d*)-(\d*)$/.exec(rangeHeader);
      if (rangeHeader && !match) {
        res.writeHead(416, { "Content-Range": `bytes */${stat.size}` });
        return res.end();
      }
      if (match) {
        const start = match[1] ? Number(match[1]) : Math.max(0, stat.size - Number(match[2] || 0));
        const end = match[2] && match[1] ? Number(match[2]) : stat.size - 1;
        if (start > end || start >= stat.size || end >= stat.size) {
          res.writeHead(416, { "Content-Range": `bytes */${stat.size}` });
          return res.end();
        }
        res.writeHead(206, {
          "Content-Type": type, "Content-Range": `bytes ${start}-${end}/${stat.size}`,
          "Accept-Ranges": "bytes", "Content-Length": end - start + 1,
          "Cache-Control": "no-cache",
        });
        return fs.createReadStream(file, { start, end }).pipe(res);
      }
      res.writeHead(200, {
        "Content-Type": type, "Content-Length": stat.size,
        "Accept-Ranges": "bytes", "Cache-Control": "no-cache",
      });
      if (req.method === "HEAD") return res.end();
      fs.createReadStream(file).pipe(res);
    });
  });

  return new Promise((resolve, reject) => {
    server.once("error", reject);
    server.listen(port, "127.0.0.1", () => {
      server.removeListener("error", reject);
      const address = server.address();
      resolve({ server, port: address.port, url: `http://127.0.0.1:${address.port}/live.html` });
    });
  });
}

function openBrowser(url) {
  let child;
  if (process.platform === "win32") child = spawn("cmd", ["/d", "/s", "/c", "start", "", url], { detached: true, stdio: "ignore", windowsHide: true });
  else if (process.platform === "darwin") child = spawn("open", [url], { detached: true, stdio: "ignore" });
  else child = spawn("xdg-open", [url], { detached: true, stdio: "ignore" });
  child.on("error", (error) => console.error(`無法自動開啟瀏覽器：${error.message}\n請手動開啟 ${url}`));
  child.unref();
}

module.exports = { startLocalServer, openBrowser };
