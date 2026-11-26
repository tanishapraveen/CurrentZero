// Join already-rendered chapters without re-encoding the approved opening.
import { spawn, spawnSync } from "node:child_process";
import { readFile, writeFile, stat } from "node:fs/promises";
import { createHash } from "node:crypto";
import { getVideoMetadata } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const closing = process.argv.includes("--closing");
const prefixSeconds = closing ? 168 : 105;
const tailSeconds = closing ? 72 : 63;
const prefixFrames = prefixSeconds * 30;
const output = path.join(root, closing ? "out/closing-r1" : "out/recovery-r1");
const opening = path.join(
  root,
  closing
    ? "out/recovery-r1/history-spike.mp4"
    : "out/connected-r1/history-spike.mp4",
);
const tailName = closing
  ? "history-closing-tail.mp4"
  : "history-recovery-tail.mp4";
const tail = path.join(output, tailName);
const destination = path.join(output, "history-spike.mp4");
const binary = path.join(
  root,
  "node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe",
);
for (const [file, seconds] of [
  [opening, prefixSeconds],
  [tail, tailSeconds],
]) {
  const m = await getVideoMetadata(file);
  if (
    m.width !== 1920 ||
    m.height !== 1080 ||
    m.fps !== 30 ||
    m.audioCodec !== null ||
    Math.abs(m.durationInSeconds - seconds) > 0.02
  )
    throw new Error("Chapter does not match the frozen media contract.");
}
// Fixed repository-local inputs only. This is an output build manifest, not user data.
const list = path.join(output, "chapters.txt");
await writeFile(
  list,
  `file '../${closing ? "recovery-r1" : "connected-r1"}/history-spike.mp4'\nfile '${tailName}'\n`,
);
const run = (args, timeout = 120000) => {
  const r = spawnSync(binary, ["-hide_banner", "-loglevel", "error", ...args], {
    encoding: "utf8",
    windowsHide: true,
    timeout,
    maxBuffer: 1024 * 1024,
  });
  if (r.error || r.status !== 0)
    throw new Error("Bounded local media assembly/check failed.");
  return r.stdout.trim();
};
run([
  "-n",
  "-f",
  "concat",
  "-safe",
  "0",
  "-i",
  list,
  "-map",
  "0:v:0",
  "-c",
  "copy",
  "-movflags",
  "+faststart",
  destination,
]);
const m = await getVideoMetadata(destination);
if (
  Math.abs(m.durationInSeconds - (prefixSeconds + tailSeconds)) > 0.02 ||
  m.fps !== 30 ||
  m.audioCodec !== null
)
  throw new Error("Assembled movie duration/format mismatch.");
// The pinned minimal FFmpeg has image2pipe but no hash/rawvideo muxer.
// Hash raw pixel packets incrementally in Node; never buffer or save the movie's
// multi-gigabyte decoded opening. A byte count also rejects truncated decodes.
const pixels = (file) =>
  new Promise((resolve, reject) => {
    const hash = createHash("sha256");
    let bytes = 0;
    const child = spawn(
      binary,
      [
        "-hide_banner",
        "-loglevel",
        "error",
        "-threads",
        "1",
        "-i",
        file,
        "-map",
        "0:v:0",
        "-frames:v",
        String(prefixFrames),
        "-c:v",
        "rawvideo",
        "-threads",
        "1",
        "-pix_fmt",
        "yuv420p",
        "-f",
        "image2pipe",
        "-",
      ],
      {
        windowsHide: true,
        stdio: ["ignore", "pipe", "ignore"],
        timeout: 180000,
      },
    );
    child.stdout.on("data", (chunk) => {
      bytes += chunk.length;
      hash.update(chunk);
    });
    child.once("error", () =>
      reject(new Error("Opening decode could not start.")),
    );
    child.once("close", (code) => {
      if (code !== 0 || bytes !== prefixFrames * 1920 * 1080 * 1.5)
        reject(new Error("Opening decode failed or was truncated."));
      else resolve(hash.digest("hex"));
    });
  });
const a = await pixels(opening),
  b = await pixels(destination);
if (a !== b) throw new Error("Approved opening decoded pixels changed.");
const report = {
  status: "PASS",
  strategy: "lossless packet concatenation; no opening re-render or re-encode",
  duration_seconds: m.durationInSeconds,
  prefix_frames: prefixFrames,
  prefix_decoded_sha256: a,
  approved_opening_sha256: createHash("sha256")
    .update(await readFile(opening))
    .digest("hex"),
  bytes: (await stat(destination)).size,
};
await writeFile(
  path.join(output, "assembly-verification.json"),
  JSON.stringify(report, null, 2) + "\n",
);
console.log(JSON.stringify(report, null, 2));
