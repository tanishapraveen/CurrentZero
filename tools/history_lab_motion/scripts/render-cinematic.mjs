import { bundle } from "@remotion/bundler";
import {
  openBrowser,
  renderMedia,
  renderFrames,
  renderStill,
  selectComposition,
} from "@remotion/renderer";
import { mkdir, writeFile, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  CHAPTERS,
  TRANSITION_TIMES,
  CINEMATIC_VERSION,
  POLISH_KEYFRAMES,
  POLISH_AUDIT_TIMES,
} from "../src/cinematic/script.ts";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const mode = process.argv[2] ?? "stills";
if (!["stills", "transitions", "keyframes", "audit", "master"].includes(mode))
  throw new Error("Unsupported cinematic render mode");
const destination = path.join(
  root,
  process.argv.includes("--polish") ? "out/cinematic-r2" : "out/cinematic-r1",
);
await mkdir(destination, { recursive: true });
const serveUrl = await bundle({
  entryPoint: path.join(root, "src/index.ts"),
  outDir: path.join(root, "bundle"),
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
    id: "HistoryCinematic30",
  });
  const start = performance.now();
  if (mode === "audit") {
    const frames = [
      ...new Set(
        POLISH_AUDIT_TIMES.flatMap((t) =>
          Array.from({ length: 31 }, (_, i) => Math.round(t * 30) + i - 15),
        ),
      ),
    ]
      .filter((f) => f >= 0 && f < 7560)
      .sort((a, b) => a - b);
    const selection = process.argv
      .find((a) => a.startsWith("--audit-times="))
      ?.split("=")[1]
      .split(",")
      .map(Number);
    if (selection?.some((t) => !POLISH_AUDIT_TIMES.includes(t)))
      throw new Error("Only registered audit windows may be selected");
    const selectedFrames = selection
      ? frames.filter((f) =>
          selection.some((t) => Math.abs(f - Math.round(t * 30)) <= 15),
        )
      : frames;
    await renderFrames({
      ...common,
      composition,
      frames: selectedFrames,
      outputDir: path.join(destination, "audit"),
      inputProps: {},
      scale: 0.5,
      imageFormat: "jpeg",
      jpegQuality: 85,
      concurrency: 1,
      muted: true,
      onStart: () => {},
      onFrameUpdate: (n) => {
        if (n % 50 === 0) console.log(`Audit ${n}/${frames.length}`);
      },
    });
    await writeFile(
      path.join(destination, "audit.json"),
      JSON.stringify({
        times: POLISH_AUDIT_TIMES,
        frames,
        fps: 30,
        scale: 0.5,
      }),
    );
  } else if (mode !== "master") {
    const times =
      mode === "stills"
        ? CHAPTERS.map((c) => c.still)
        : mode === "keyframes"
          ? POLISH_KEYFRAMES.map((k) => k[1])
          : TRANSITION_TIMES;
    for (const [i, seconds] of times.entries()) {
      const filename = `${mode}-${String(i + 1).padStart(2, "0")}.png`;
      await renderStill({
        ...common,
        composition,
        frame: Math.round(seconds * 30),
        output: path.join(destination, filename),
        imageFormat: "png",
      });
      console.log(`${mode} ${i + 1}/${times.length}`);
    }
    await writeFile(
      path.join(destination, `${mode}.json`),
      JSON.stringify(times, null, 2),
    );
  } else {
    const filename = "iloveyou-cinematic-master.mp4";
    let reported = -1;
    await renderMedia({
      ...common,
      composition,
      codec: "h264",
      crf: 19,
      pixelFormat: "yuv420p",
      concurrency: 1,
      muted: true,
      overwrite: false,
      outputLocation: path.join(destination, filename),
      onProgress: ({ progress }) => {
        const current = Math.floor(progress * 20);
        if (current > reported) {
          reported = current;
          console.log(`Master ${current * 5}%`);
        }
      },
    });
    await writeFile(
      path.join(destination, "master-render.json"),
      JSON.stringify(
        {
          version: CINEMATIC_VERSION,
          filename,
          bytes: (await stat(path.join(destination, filename))).size,
          elapsed_seconds: (performance.now() - start) / 1000,
          width: 1920,
          height: 1080,
          fps: 30,
          duration_seconds: 252,
          concurrency: 1,
          crf: 19,
          audio: false,
        },
        null,
        2,
      ),
    );
  }
} finally {
  await browser.close({ silent: true });
}
