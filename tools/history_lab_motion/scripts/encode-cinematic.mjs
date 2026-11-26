import { spawn } from "node:child_process";
import { writeFile, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(
  root,
  process.argv.includes("--polish") ? "out/cinematic-r2" : "out/cinematic-r1",
);
const binary = path.join(
  root,
  "node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe",
);
const start = performance.now();
const args = [
  "-hide_banner",
  "-loglevel",
  "error",
  "-n",
  "-i",
  path.join(out, "iloveyou-cinematic-master.mp4"),
  "-c:v",
  "libx264",
  "-crf",
  "22",
  "-preset",
  "fast",
  "-threads",
  "1",
  "-pix_fmt",
  "yuv420p",
  "-movflags",
  "+faststart",
  "-an",
  path.join(out, "iloveyou-cinematic-web.mp4"),
];
const child = spawn(binary, args, { stdio: "inherit", windowsHide: true });
const deadline = setTimeout(() => child.kill(), 900000);
const code = await new Promise((resolve, reject) => {
  child.once("error", reject);
  child.once("exit", resolve);
});
clearTimeout(deadline);
if (code !== 0)
  throw new Error("Runtime encode failed; no previous film was overwritten");
const result = {
  elapsed_seconds: (performance.now() - start) / 1000,
  bytes: (await stat(path.join(out, "iloveyou-cinematic-web.mp4"))).size,
  crf: 22,
  preset: "fast",
  threads: 1,
  faststart: true,
};
await writeFile(
  path.join(out, "web-encode.json"),
  JSON.stringify(result, null, 2),
);
console.log(JSON.stringify(result));
