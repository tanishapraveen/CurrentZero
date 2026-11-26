import { bundle } from "@remotion/bundler";
import {
  openBrowser,
  renderMedia,
  renderStill,
  renderFrames,
  selectComposition,
} from "@remotion/renderer";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { NARRATION, narrationTimeAt } from "../src/cinematic/narration.ts";
import {
  POLISH_KEYFRAMES,
  POLISH_AUDIT_TIMES,
} from "../src/cinematic/script.ts";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/narration-r1");
const mode = process.argv[2] ?? "stills";
if (!["stills", "audit", "master"].includes(mode))
  throw new Error("Unknown render mode");
await mkdir(out, { recursive: true });
const serveUrl = await bundle({
  entryPoint: path.join(root, "src/index.ts"),
  outDir: path.join(root, "bundle-narrated"),
  publicDir: path.join(root, "public"),
});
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
    id: "HistoryNarrated30",
  });
  if (mode === "master") {
    let reported = -1;
    const start = performance.now();
    await renderMedia({
      ...common,
      composition,
      codec: "h264",
      crf: 19,
      pixelFormat: "yuv420p",
      audioCodec: "aac",
      audioBitrate: "192k",
      concurrency: 1,
      muted: false,
      overwrite: false,
      outputLocation: path.join(out, "iloveyou-narrated-master.mp4"),
      onProgress: ({ progress }) => {
        const n = Math.floor(progress * 20);
        if (n > reported) {
          reported = n;
          console.log(`Narrated master ${n * 5}%`);
        }
      },
    });
    await writeFile(
      path.join(out, "render-result.json"),
      JSON.stringify(
        {
          duration: NARRATION.duration,
          fps: 30,
          width: 1920,
          height: 1080,
          audio: "AAC 192k",
          seconds: (performance.now() - start) / 1000,
          version: NARRATION.version,
        },
        null,
        2,
      ),
    );
  } else if (mode === "audit") {
    const windows = POLISH_AUDIT_TIMES.map((old) => ({
      old,
      time: narrationTimeAt(old),
    }));
    const frames = [
      ...new Set(
        windows.flatMap((w) =>
          Array.from(
            { length: 31 },
            (_, i) => Math.round(w.time * 30) + i - 15,
          ),
        ),
      ),
    ]
      .filter((f) => f >= 0 && f < composition.durationInFrames)
      .sort((a, b) => a - b);
    await renderFrames({
      ...common,
      composition,
      frames,
      outputDir: path.join(out, "audit"),
      inputProps: { reducedMotion: false },
      scale: 0.5,
      imageFormat: "jpeg",
      jpegQuality: 85,
      concurrency: 1,
      muted: true,
      onStart: () => {},
      onFrameUpdate: (n) => {
        if (n % 100 === 0) console.log(`Narration audit ${n}/${frames.length}`);
      },
    });
    await writeFile(
      path.join(out, "audit.json"),
      JSON.stringify({ windows, frames, fps: 30 }, null, 2),
    );
  } else {
    const times = [
      ...NARRATION.scenes.map((s) => narrationTimeAt(s.still)),
      ...POLISH_KEYFRAMES.map(([, t]) => narrationTimeAt(t)),
    ];
    for (const [i, t] of times.entries()) {
      await renderStill({
        ...common,
        composition,
        frame: Math.round(t * 30),
        output: path.join(
          out,
          `${i < 19 ? "still" : "keyframe"}-${String(i < 19 ? i + 1 : i - 18).padStart(2, "0")}.png`,
        ),
        imageFormat: "png",
      });
      console.log(`Narrated still ${i + 1}/${times.length}`);
    }
  }
} finally {
  await browser.close({ silent: true });
}
