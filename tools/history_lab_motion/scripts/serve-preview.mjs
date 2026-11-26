import { createServer } from "node:http";
import { createReadStream } from "node:fs";
import { realpath, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const project = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
);
const connected = process.argv.includes("--connected");
const recovery = process.argv.includes("--recovery");
const closing = process.argv.includes("--closing");
const polish = process.argv.includes("--polish");
const flutterPolish = process.argv.includes("--flutter-polish");
const narrated = process.argv.includes("--narrated");
const flutterNarrated = process.argv.includes("--flutter-narrated");
const platform = process.argv.includes("--platform");
const home = process.argv.includes("--home");
const wannacry = process.argv.includes("--wannacry");
const cinematic = process.argv.includes("--cinematic") || polish;
if (
  [
    connected,
    recovery,
    closing,
    cinematic,
    narrated,
    flutterPolish,
    flutterNarrated,
    platform,
    home,
    wannacry,
  ].filter(Boolean).length > 1
)
  throw new Error("Choose one review server");
const root = await realpath(
  path.resolve(
    project,
    home
      ? "../../frontend/build/web-home-review"
      : wannacry
        ? "out/wannacry-r4/review"
        : platform
          ? "../../frontend/build/web-history-platform"
          : flutterNarrated
            ? "../../frontend/build/history-narrated-web"
            : narrated
              ? "out/narration-r1/review"
              : flutterPolish
                ? "../../frontend/build/history-cinematic-web"
                : cinematic
                  ? polish
                    ? "out/cinematic-r2/review"
                    : "out/cinematic-r1/review"
                  : closing
                    ? "out/closing-r1/review"
                    : recovery
                      ? "out/recovery-r1/review"
                      : connected
                        ? "out/connected-r1/review"
                        : "../../frontend/build/history-motion-web",
  ),
);
const port = home
  ? 7357
  : wannacry
    ? 7394
    : platform
      ? 7390
      : flutterNarrated
        ? 7389
        : narrated
          ? 7388
          : flutterPolish
            ? 7387
            : polish
              ? 7386
              : cinematic
                ? 7385
                : closing
                  ? 7384
                  : recovery
                    ? 7383
                    : connected
                      ? 7382
                      : 7381;
const types = {
  ".html": "text/html",
  ".js": "text/javascript",
  ".mjs": "text/javascript",
  ".css": "text/css",
  ".vtt": "text/vtt",
  ".json": "application/json",
  ".wasm": "application/wasm",
  ".mp4": "video/mp4",
  ".webm": "video/webm",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".woff2": "font/woff2",
  ".ttf": "font/ttf",
  ".otf": "font/otf",
};
const server = createServer(async (req, res) => {
  try {
    if (!["GET", "HEAD"].includes(req.method)) {
      res.writeHead(405).end();
      return;
    }
    const pathname = decodeURIComponent(
      new URL(req.url, "http://127.0.0.1").pathname,
    );
    const requested = path.resolve(
      root,
      `.${pathname === "/" ? "/index.html" : pathname}`,
    );
    if (!requested.startsWith(root + path.sep)) {
      res.writeHead(403).end();
      return;
    }
    const resolved = await realpath(requested);
    if (!resolved.startsWith(root + path.sep)) {
      res.writeHead(403).end();
      return;
    }
    const info = await stat(resolved);
    if (!info.isFile()) {
      res.writeHead(404).end();
      return;
    }
    const headers = {
      ...(polish && req.headers.origin === "http://127.0.0.1:7387"
        ? {
            "Access-Control-Allow-Origin": "http://127.0.0.1:7387",
            Vary: "Origin",
          }
        : {}),
      "Content-Type":
        types[path.extname(resolved)] ?? "application/octet-stream",
      "Accept-Ranges": "bytes",
      "Cache-Control": "no-cache",
      "X-Content-Type-Options": "nosniff",
      ...(connected || recovery || closing || cinematic || narrated || wannacry
        ? {
            "Content-Security-Policy":
              "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; media-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
            "Referrer-Policy": "no-referrer",
          }
        : {}),
    };
    let start = 0;
    let end = info.size - 1;
    if (req.headers.range) {
      const match = /^bytes=(\d+)-(\d*)$/.exec(req.headers.range);
      if (!match) {
        res.writeHead(416, { "Content-Range": `bytes */${info.size}` }).end();
        return;
      }
      start = Number(match[1]);
      end = match[2] ? Math.min(Number(match[2]), end) : end;
      if (
        !Number.isSafeInteger(start) ||
        !Number.isSafeInteger(end) ||
        start > end ||
        start < 0 ||
        start >= info.size
      ) {
        res.writeHead(416, { "Content-Range": `bytes */${info.size}` }).end();
        return;
      }
      headers["Content-Range"] = `bytes ${start}-${end}/${info.size}`;
    }
    headers["Content-Length"] = end - start + 1;
    res.writeHead(req.headers.range ? 206 : 200, headers);
    if (req.method === "HEAD") res.end();
    else
      createReadStream(resolved, { start, end })
        .on("error", () => res.destroy())
        .pipe(res);
  } catch {
    if (!res.headersSent) res.writeHead(404);
    res.end();
  }
});
server.listen(port, "127.0.0.1", () =>
  console.log(
    `${home ? "Homepage review" : "History Lab playback proof"}: http://127.0.0.1:${port}/ (PID ` +
      process.pid +
      ")",
  ),
);
for (const signal of ["SIGINT", "SIGTERM"])
  process.on(signal, () => {
    server.close();
    server.closeAllConnections();
  });
