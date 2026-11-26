import { bundle } from "@remotion/bundler";
import {
  openBrowser,
  renderStill,
  renderMedia,
  selectComposition,
} from "@remotion/renderer";
import { mkdir, writeFile, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { outputDirectory } from "./output-path.mjs";
import { CLOSING_STILLS, CLOSING_BOUNDARIES } from "../src/closing.ts";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const kind = process.argv[2] ?? "stills";
if (!["stills", "mp4", "webm", "60sample", "boundaries"].includes(kind))
  throw new Error("Unknown bounded render mode");
const destination = outputDirectory(root);
const connected = process.argv.includes("--connected");
const recovery = process.argv.includes("--recovery");
const closing = process.argv.includes("--closing");
if (
  (connected || recovery || closing) &&
  (!process.argv.some((a) => a.startsWith("--revision=")) ||
    !["stills", "boundaries", "mp4"].includes(kind))
)
  throw new Error("Connected review requires its own revision and 30fps mode");
await mkdir(destination, { recursive: true });
const serveUrl = await bundle({
  entryPoint: path.join(root, "src/index.ts"),
  outDir: path.join(root, "bundle"),
  publicDir: path.join(root, "public"),
});
// Reuse the installed browser; no browser download or credential/environment injection.
const browserExecutable =
  "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe";
const browser = await openBrowser("chrome", {
  browserExecutable,
  logLevel: "error",
});
try {
  const common = {
    serveUrl,
    browserExecutable,
    puppeteerInstance: browser,
    logLevel: "error",
    envVariables: {},
  };
  const composition = await selectComposition({
    ...common,
    id: closing
      ? "HistoryClosing30"
      : recovery
        ? "HistoryRecovery30"
        : connected
          ? "HistoryConnected30"
          : kind === "60sample"
            ? "HistoryLab60"
            : "HistoryLab30",
  });
  const start = performance.now();
  if (kind === "stills" || kind === "boundaries") {
    const times = closing
      ? kind === "stills"
        ? CLOSING_STILLS
        : CLOSING_BOUNDARIES
      : recovery
        ? kind === "stills"
          ? [110, 120, 132, 143, 154, 165]
          : [
              104.9667, 105, 105.5, 106, 107, 109.5, 114, 115, 116, 117, 118.5,
              120, 123.5, 124.5, 125.5, 127, 129, 136, 137, 138.5, 140, 146.5,
              147.5, 148.5, 150, 159.5, 160.25, 161, 162.75, 164, 167.9667,
            ]
        : connected
          ? kind === "stills"
            ? [
                2.5, 6.8, 10.5, 14.7, 17.7, 23.8, 29, 36, 46, 58, 69, 85, 95,
                103,
              ]
            : [
                23.97, 24, 24.5, 25.2, 39, 40, 41, 42, 43, 49, 50, 51, 52, 53,
                54, 62, 64, 66, 73, 75, 76, 77, 80, 82, 89, 91, 92, 98, 99, 101,
              ]
          : kind === "stills"
            ? [2.5, 6.8, 10.5, 14.7, 17.7, 23.8]
            : [
                0, 0.8, 3.4, 4.5, 5.7, 7.6, 9, 11.8, 12.5, 13.2, 14, 14.6, 15.2,
                15.8, 19.7, 20.3, 20.9, 21.5, 22.3, 23,
              ];
    for (const [index, seconds] of times.entries()) {
      await renderStill({
        ...common,
        composition,
        frame: Math.round(seconds * composition.fps),
        output: path.join(
          destination,
          `${kind}-${String(index + 1).padStart(2, "0")}.png`,
        ),
        imageFormat: "png",
      });
      console.log(`Rendered ${kind} ${index + 1}/${times.length}`);
    }
  } else {
    const filename = closing
      ? "history-closing-tail.mp4"
      : recovery
        ? "history-recovery-tail.mp4"
        : kind === "webm"
          ? "history-spike.webm"
          : kind === "60sample"
            ? "history-spike-60-sample.mp4"
            : "history-spike.mp4";
    let reported = -1;
    await renderMedia({
      ...common,
      composition,
      codec: kind === "webm" ? "vp9" : "h264",
      crf: kind === "webm" ? 30 : 19,
      pixelFormat: "yuv420p",
      concurrency: 1,
      muted: true,
      outputLocation: path.join(destination, filename),
      overwrite: false,
      ...(kind === "60sample" ? { frameRange: [1170, 1439] } : {}),
      ...(recovery ? { frameRange: [3150, 5039] } : {}),
      ...(closing ? { frameRange: [5040, 7199] } : {}),
      onProgress: ({ progress }) => {
        const milestone = Math.floor(progress * 4);
        if (milestone > reported) {
          reported = milestone;
          console.log(`Render ${milestone * 25}%`);
        }
      },
    });
    const size = (await stat(path.join(destination, filename))).size;
    await writeFile(
      path.join(destination, `${kind}-render.json`),
      JSON.stringify(
        {
          kind,
          filename,
          bytes: size,
          elapsed_seconds: (performance.now() - start) / 1000,
          fps: composition.fps,
          width: composition.width,
          height: composition.height,
          duration_seconds: closing
            ? 72
            : recovery
              ? 63
              : kind === "60sample"
                ? 4.5
                : composition.durationInFrames / composition.fps,
          concurrency: 1,
        },
        null,
        2,
      ),
    );
    console.log(`${filename}: ${size} bytes`);
  }
} finally {
  await browser.close({ silent: true });
}
