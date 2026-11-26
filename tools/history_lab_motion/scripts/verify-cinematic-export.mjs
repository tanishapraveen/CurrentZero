import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { getVideoMetadata, openBrowser } from "@remotion/renderer";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/cinematic-r2");
const report = [];
const browser = await openBrowser("chrome", {
  browserExecutable:
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  logLevel: "error",
});
try {
  const page = await browser.newPage({
    context: () => null,
    logLevel: "error",
    indent: false,
    pageIndex: 0,
    onBrowserLog: () => {},
    onLog: () => {},
  });
  await page.goto({ url: "http://127.0.0.1:7386/", timeout: 30000 });
  for (const name of [
    "iloveyou-cinematic-master.mp4",
    "iloveyou-cinematic-web.mp4",
  ]) {
    const file = path.join(out, name);
    const meta = await getVideoMetadata(file);
    assert.equal(meta.durationInSeconds, 252);
    assert.equal(meta.fps, 30);
    assert.equal(meta.width, 1920);
    assert.equal(meta.height, 1080);
    assert.equal(meta.audioCodec, null);
    const frame = await page.evaluate(async (filename) => {
      const v = document.querySelector("video");
      v.pause();
      const event = (name, action) =>
        new Promise((resolve, reject) => {
          const done = () => {
            clearTimeout(timer);
            v.removeEventListener(name, done);
            resolve();
          };
          const timer = setTimeout(() => {
            v.removeEventListener(name, done);
            reject(new Error(`Video ${name} timed out`));
          }, 20000);
          v.addEventListener(name, done, { once: true });
          action();
        });
      await event("loadeddata", () => {
        v.src = filename;
        v.load();
      });
      await event("seeked", () => {
        v.currentTime = 251.99;
      });
      await new Promise((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(resolve)),
      );
      const c = document.createElement("canvas");
      c.width = v.videoWidth;
      c.height = v.videoHeight;
      const ctx = c.getContext("2d");
      ctx.drawImage(v, 0, 0);
      const pixels = ctx.getImageData(0, 0, c.width, c.height).data;
      let maximum = 0;
      for (let i = 0; i < pixels.length; i += 4)
        maximum = Math.max(maximum, pixels[i], pixels[i + 1], pixels[i + 2]);
      return { maximum, width: c.width, height: c.height, time: v.currentTime };
    }, name);
    assert.equal(frame.width, 1920);
    assert.equal(frame.height, 1080);
    assert.ok(frame.time > 251.96);
    const maximum = frame.maximum;
    assert.ok(
      maximum <= 3,
      `Last decoded frame is not clean black: ${maximum}`,
    );
    const bytes = await readFile(file);
    const atoms = [];
    for (let pos = 0; pos + 8 <= bytes.length;) {
      const size = bytes.readUInt32BE(pos),
        type = bytes.toString("ascii", pos + 4, pos + 8);
      const length =
        size === 1
          ? Number(bytes.readBigUInt64BE(pos + 8))
          : size === 0
            ? bytes.length - pos
            : size;
      assert.ok(
        Number.isSafeInteger(length) &&
          length >= 8 &&
          pos + length <= bytes.length,
      );
      atoms.push(type);
      pos += length;
    }
    const faststart =
      atoms.indexOf("moov") >= 0 &&
      atoms.indexOf("moov") < atoms.indexOf("mdat");
    if (name.includes("web")) assert.equal(faststart, true);
    report.push({
      name,
      duration_seconds: 252,
      width: 1920,
      height: 1080,
      fps: 30,
      expected_frames: 7560,
      last_frame_max_rgb: maximum,
      faststart,
      bytes: bytes.length,
      audio: false,
    });
  }
  await writeFile(
    path.join(out, "export-verification.json"),
    JSON.stringify({ status: "PASS", exports: report }, null, 2),
  );
  console.log(JSON.stringify({ status: "PASS", exports: report }));
} finally {
  await browser.close({ silent: true });
}
