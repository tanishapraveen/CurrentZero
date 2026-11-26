import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { outputDirectory } from "./output-path.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const output = outputDirectory(root);
// Local Windows spike: encoder comes from the pinned Remotion install.
const binary = path.join(
  root,
  "node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe",
);
const result = spawnSync(
  binary,
  [
    "-hide_banner",
    "-loglevel",
    "error",
    "-n",
    "-i",
    path.join(output, "history-spike.mp4"),
    "-c:v",
    "libx264",
    "-crf",
    "24",
    "-preset",
    "slow",
    "-threads",
    "1",
    "-pix_fmt",
    "yuv420p",
    "-movflags",
    "+faststart",
    "-an",
    path.join(output, "history-spike-playback.mp4"),
  ],
  { stdio: "inherit", windowsHide: true, timeout: 180000 },
);
if (result.error || result.status !== 0)
  throw new Error(
    "Bounded playback encode did not complete; existing outputs are not overwritten.",
  );
