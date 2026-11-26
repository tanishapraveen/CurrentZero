import { spawnSync } from "node:child_process";
import { writeFile, rename, access } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { NARRATION } from "../src/cinematic/narration.ts";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/narration-r1"),
  ffmpeg = path.join(
    root,
    "node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe",
  );
const run = (args) => {
  const p = spawnSync(
    ffmpeg,
    ["-hide_banner", "-loglevel", "warning", "-n", ...args],
    { stdio: "inherit", windowsHide: true, timeout: 900000 },
  );
  if (p.status !== 0) throw new Error("Media encode failed");
};
const mode = process.argv[2];
if (mode === "runtime") {
  run([
    "-i",
    path.join(out, "iloveyou-narrated-master.mp4"),
    "-map",
    "0:v:0",
    "-map",
    "0:a:0",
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
    "-c:a",
    "copy",
    "-movflags",
    "+faststart",
    path.join(out, "iloveyou-narrated-web.mp4"),
  ]);
} else if (mode === "reduced") {
  const sharp = createRequire(import.meta.url)(process.argv[3]);
  const black = path.join(out, "reduced-black.png");
  await sharp({
    create: { width: 1920, height: 1080, channels: 3, background: "#000" },
  })
    .png()
    .toFile(black);
  const quote = (p) => p.replaceAll("\\", "/").replaceAll("'", "'\\''");
  const sequence = NARRATION.scenes
    .map(
      (c) =>
        `file '${quote(path.join(out, `still-${String(c.id).padStart(2, "0")}.png`))}'\nduration ${c.end - c.start - (c.id === 19 ? 1 : 0)}`,
    )
    .join("\n");
  const list = path.join(out, "reduced-concat.txt");
  await writeFile(
    list,
    sequence + `\nfile '${quote(black)}'\nduration 1\nfile '${quote(black)}'\n`,
  );
  run([
    "-f",
    "concat",
    "-safe",
    "0",
    "-protocol_whitelist",
    "file,pipe",
    "-i",
    list,
    "-i",
    path.join(out, "iloveyou-narrated-master.mp4"),
    "-map",
    "0:v:0",
    "-map",
    "1:a:0",
    "-r",
    "30",
    "-pix_fmt",
    "yuv420p",
    "-t",
    String(NARRATION.duration),
    "-c:v",
    "libx264",
    "-crf",
    "20",
    "-preset",
    "fast",
    "-threads",
    "1",
    "-c:a",
    "copy",
    "-movflags",
    "+faststart",
    path.join(out, "iloveyou-narrated-reduced.mp4"),
  ]);
} else if (mode === "audio-parity") {
  // Preserve the initial mono AAC candidate; copy the already verified master
  // audio packet stream so reduced and animated editions have identical sound.
  const original = path.join(out, "iloveyou-narrated-reduced.mp4");
  const preserved = path.join(
    out,
    "iloveyou-narrated-reduced-initial-mono.mp4",
  );
  const replacement = path.join(out, "iloveyou-narrated-reduced-parity.mp4");
  try {
    await access(preserved);
    throw new Error("Parity repair already applied");
  } catch (e) {
    if (e.code !== "ENOENT") throw e;
  }
  run([
    "-i",
    original,
    "-i",
    path.join(out, "iloveyou-narrated-master.mp4"),
    "-map",
    "0:v:0",
    "-map",
    "1:a:0",
    "-c",
    "copy",
    "-movflags",
    "+faststart",
    replacement,
  ]);
  await rename(original, preserved);
  await rename(replacement, original);
} else throw new Error("Choose runtime, reduced or audio-parity");
console.log(`${mode} encode complete`);
