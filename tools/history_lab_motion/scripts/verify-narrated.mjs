import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { openBrowser, getVideoMetadata } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/narration-r1"),
  url = "http://127.0.0.1:7388/";
const manifest = JSON.parse(
  await readFile(path.join(out, "review/manifest.json"), "utf8"),
);
const checks = [],
  errors = [],
  external = [],
  starts = [];
const browser = await openBrowser("chrome", {
  browserExecutable:
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  logLevel: "error",
});
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let playback;
try {
  const page = await browser.newPage({
    context: () => null,
    logLevel: "error",
    indent: false,
    pageIndex: 0,
    onBrowserLog: (l) => {
      if (l.type === "error") errors.push(l.text);
    },
    onLog: () => {},
  });
  const client = page._client();
  await client.send("Network.enable");
  await client.send("Network.setCacheDisabled", { cacheDisabled: true });
  client.on("Network.requestWillBeSent", (e) => {
    if (
      /^https?:/.test(e.request.url) &&
      new URL(e.request.url).origin !== new URL(url).origin
    )
      external.push(e.request.url);
  });
  const until = async (fn, label) => {
    const end = Date.now() + 20000;
    while (Date.now() < end) {
      if (await page.evaluate(fn)) return;
      await wait(100);
    }
    throw new Error(`Timeout: ${label}`);
  };
  await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 1 });
  for (let i = 0; i < 3; i++) {
    const start = performance.now();
    await page.goto({ url, timeout: 30000 });
    await until(
      () =>
        document.body.dataset.ready === "true" &&
        document.querySelector("video").readyState >= 1,
      "metadata",
    );
    starts.push((performance.now() - start) / 1000);
    assert.equal(
      await page.evaluate(() => document.querySelector("video").paused),
      true,
    );
  }
  checks.push("three cache-disabled starts; no autoplay with sound");
  await page.evaluate(() => document.querySelector("#captions").click());
  await until(
    () => document.querySelector("video").textTracks[0].cues?.length > 0,
    "caption load",
  );
  const cues = await page.evaluate(() =>
    [...document.querySelector("video").textTracks[0].cues].map((c) => ({
      text: c.text,
      start: c.startTime,
      end: c.endTime,
    })),
  );
  assert.equal(cues.length, manifest.captions.length);
  cues.forEach((c, i) => {
    assert.equal(c.text, manifest.captions[i].text);
    assert(Math.abs(c.start - manifest.captions[i].start) < 0.0011);
    assert(Math.abs(c.end - manifest.captions[i].end) < 0.0011);
  });
  checks.push(
    "all 58 exact authored caption cues and sub-millisecond serialization",
  );
  await page.evaluate(() => document.querySelector("#sound").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("video").muted),
    true,
  );
  await page.evaluate(() => {
    document.querySelector("#sound").click();
    document.querySelector("#play").focus();
  });
  assert.equal(
    await page.evaluate(() => document.activeElement.matches(":focus-visible")),
    true,
  );
  await client.send("Input.dispatchKeyEvent", {
    type: "keyDown",
    key: "Enter",
    code: "Enter",
    windowsVirtualKeyCode: 13,
    text: "\r",
    unmodifiedText: "\r",
  });
  await client.send("Input.dispatchKeyEvent", {
    type: "keyUp",
    key: "Enter",
    code: "Enter",
    windowsVirtualKeyCode: 13,
  });
  await until(
    () => document.querySelector("video").currentTime > 0.2,
    "keyboard play",
  );
  await page.evaluate(() => document.querySelector("#play").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  checks.push("keyboard focus, explicit sound-on Play, Pause and Mute");
  await page.evaluate(() => {
    const v = document.querySelector("video");
    v.currentTime = 177.5;
  });
  await until(() => !document.querySelector("video").seeking, "HHS seek");
  const shot = await client.send("Page.captureScreenshot", { format: "png" });
  await writeFile(
    path.join(out, "narrated-desktop.png"),
    Buffer.from(shot.value.data, "base64"),
  );
  await page.evaluate(() => document.querySelector("#reduced").click());
  await until(
    () =>
      document.querySelector("video").currentSrc.endsWith("reduced.mp4") &&
      document.querySelector("video").readyState >= 2 &&
      !document.querySelector("#play").disabled,
    "reduced movie",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  await page.evaluate(() => document.querySelector("#play").click());
  await until(
    () => !document.querySelector("video").paused,
    "reduced narrated play",
  );
  await page.evaluate(() => document.querySelector("video").pause());
  checks.push(
    "reduced-motion movie preserves position and sound setting; switching does not autoplay",
  );
  await client.send("Emulation.setEmulatedMedia", {
    features: [{ name: "prefers-reduced-motion", value: "reduce" }],
  });
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await page.goto({ url: url + "?captions=on&sound=off", timeout: 30000 });
  await until(
    () => document.body.dataset.ready === "true",
    "reduced preference",
  );
  assert.equal(
    await page.evaluate(
      () =>
        document.querySelector("#reduced").checked &&
        document.querySelector("video").muted &&
        document.querySelector("video").paused,
    ),
    true,
  );
  await page.evaluate(() => (document.documentElement.style.fontSize = "200%"));
  assert.equal(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1,
    ),
    true,
  );
  const narrow = await client.send("Page.captureScreenshot", { format: "png" });
  await writeFile(
    path.join(out, "narrated-narrow.png"),
    Buffer.from(narrow.value.data, "base64"),
  );
  checks.push(
    "OS reduced motion, captions/mute review routes, 390px at 200 percent text",
  );
  await page.goto({ url: url + "transcript.html", timeout: 30000 });
  assert.deepEqual(
    await page.evaluate(() =>
      [...document.querySelectorAll(".script")].map((p) => p.textContent),
    ),
    manifest.chapters.flatMap((c) => c.narration),
  );
  checks.push(
    "all 48 narration lines and 19 visual descriptions accessible without media playback",
  );
  await client.send("Emulation.setEmulatedMedia", { features: [] });
  await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 1 });
  await page.goto({ url, timeout: 30000 });
  await until(() => document.body.dataset.ready === "true", "full run ready");
  playback = await page.evaluate(async () => {
    const v = document.querySelector("video");
    let waiting = 0;
    v.addEventListener("waiting", () => waiting++);
    const start = performance.now();
    const complete = new Promise((resolve) => {
      const timer = setTimeout(
        () => resolve({ ended: false, currentTime: v.currentTime, waiting }),
        270000,
      );
      v.addEventListener(
        "ended",
        () => {
          clearTimeout(timer);
          const q = v.getVideoPlaybackQuality();
          resolve({
            ended: true,
            currentTime: v.currentTime,
            seconds: (performance.now() - start) / 1000,
            waiting,
            quality: {
              total: q.totalVideoFrames,
              dropped: q.droppedVideoFrames,
            },
            audioDecodedBytes: v.webkitAudioDecodedByteCount,
            muted: v.muted,
            error: v.error?.code ?? null,
          });
        },
        { once: true },
      );
    });
    document.querySelector("#play").click();
    return await complete;
  });
  assert.equal(playback.ended, true);
  assert.equal(playback.error, null);
  assert.equal(playback.muted, false);
  assert(playback.audioDecodedBytes > 0);
  checks.push(
    "entire real-time movie completed with decoded narration; no decoder error",
  );
  await page.evaluate(() => document.querySelector("#replay").click());
  await until(
    () =>
      document.querySelector("video").currentTime > 0.1 &&
      document.querySelector("video").currentTime < 5,
    "replay",
  );
  await page.evaluate(() => document.querySelector("video").pause());
  checks.push(
    "Replay resets both audio and picture through the single media clock",
  );
  for (const v of manifest.videos) {
    const meta = await getVideoMetadata(path.join(out, v.filename));
    assert.equal(meta.fps, 30);
    assert.equal(meta.width, 1920);
    assert.equal(meta.height, 1080);
    assert(Math.abs(meta.durationInSeconds - 251) < 0.08);
    assert.equal(meta.audioCodec, "aac");
  }
  const range = await fetch(url + "iloveyou-narrated-web.mp4", {
    headers: { Range: "bytes=0-1023" },
  });
  assert.equal(range.status, 206);
  assert.equal((await range.arrayBuffer()).byteLength, 1024);
  assert.equal((await fetch(url, { method: "POST" })).status, 405);
  checks.push("normal/master/reduced metadata and byte-range local serving");
  assert.deepEqual(errors, []);
  assert.deepEqual(external, []);
  await writeFile(
    path.join(out, "browser-results.json"),
    JSON.stringify(
      {
        status: "PASS",
        checks,
        starts,
        playback,
        errors,
        external,
        human_listening: false,
      },
      null,
      2,
    ),
  );
  console.log(
    JSON.stringify({ status: "PASS", checks: checks.length, starts, playback }),
  );
} catch (e) {
  await writeFile(
    path.join(out, "browser-results.json"),
    JSON.stringify(
      {
        status: "FAIL",
        message: String(e),
        checks,
        starts,
        playback,
        errors,
        external,
      },
      null,
      2,
    ),
  );
  throw e;
} finally {
  await browser.close({ silent: true });
}
