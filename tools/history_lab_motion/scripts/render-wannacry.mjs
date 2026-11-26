import { bundle } from "@remotion/bundler";
import {
  openBrowser,
  selectComposition,
  renderStill,
  renderFrames,
  renderMedia,
} from "@remotion/renderer";
import { mkdir, copyFile, writeFile, stat } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  PROOF_SECONDS,
  PROOF_FPS,
  CONTACT_FRAMES,
  AUDIT_WINDOWS,
} from "../src/wannacry/state.ts";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/wannacry-r4");
const mode = process.argv[2] ?? "stills";
if (!["stills", "video", "reduced", "audit"].includes(mode))
  throw new Error("Choose a bounded proof render mode");
const pub = path.join(out, "public");
await mkdir(path.join(pub, "wannacry"), { recursive: true });
for (const file of ["roboto-regular.ttf", "roboto-bold.ttf"])
  await copyFile(
    path.join(root, "../../frontend/assets/history_lab/fonts", file),
    path.join(pub, "wannacry", file),
  );
const serveUrl = await bundle({
  entryPoint: path.join(root, "src/wannacry/index.tsx"),
  outDir: path.join(out, "bundle"),
  publicDir: pub,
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
    id: mode === "reduced" ? "WannaCryProofReduced" : "WannaCryProof",
  });
  const started = performance.now();
  if (mode === "stills" || mode === "audit") {
    const frames =
      mode === "stills"
        ? CONTACT_FRAMES
        : Array.from({ length: PROOF_SECONDS * PROOF_FPS }, (_, i) => i).filter(
            (i) => AUDIT_WINDOWS.some(([a, b]) => i >= a && i <= b),
          );
    await mkdir(path.join(out, mode), { recursive: true });
    if (mode === "audit") {
      await renderFrames({
        ...common,
        composition,
        frames: [...frames],
        inputProps: {},
        outputDir: null,
        imageFormat: "png",
        scale: 0.4,
        concurrency: 2,
        muted: true,
        onStart: () =>
          console.log(`audit: ${frames.length} consecutive transition frames`),
        onFrameUpdate: (count) => {
          if (count % 60 === 0) console.log(`audit: ${count}/${frames.length}`);
        },
        onFrameBuffer: (buffer, frame) =>
          writeFile(
            path.join(out, mode, `${String(frame).padStart(4, "0")}.png`),
            buffer,
          ),
      });
    } else {
      for (const [i, frame] of frames.entries()) {
        await renderStill({
          ...common,
          composition,
          frame,
          output: path.join(out, mode, `${String(frame).padStart(4, "0")}.png`),
          imageFormat: "png",
          scale: 1,
        });
        if (i % 30 === 0) console.log(`${mode}: ${i + 1}/${frames.length}`);
      }
    }
    await writeFile(
      path.join(out, `${mode}-result.json`),
      JSON.stringify(
        { frames, seconds: (performance.now() - started) / 1000 },
        null,
        2,
      ),
    );
  } else {
    const output = path.join(
      out,
      mode === "reduced" ? "wannacry-proof-reduced.mp4" : "wannacry-proof.mp4",
    );
    let last = -1;
    await renderMedia({
      ...common,
      composition,
      outputLocation: output,
      codec: "h264",
      crf: 19,
      pixelFormat: "yuv420p",
      concurrency: 2,
      muted: true,
      overwrite: false,
      onProgress: ({ progress }) => {
        const next = Math.floor(progress * 10);
        if (next > last) {
          last = next;
          console.log(`Proof render ${next * 10}%`);
        }
      },
    });
    await writeFile(
      path.join(out, `${mode}-result.json`),
      JSON.stringify(
        {
          duration: PROOF_SECONDS,
          fps: PROOF_FPS,
          width: 1920,
          height: 1080,
          bytes: (await stat(output)).size,
          seconds: (performance.now() - started) / 1000,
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
