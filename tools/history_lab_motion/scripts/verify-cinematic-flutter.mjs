// Isolated authored Flutter player, synthetic/local historical media only.
import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/cinematic-r2");
const manifest = JSON.parse(
  await readFile(path.join(out, "review/manifest.json"), "utf8"),
);
const report = {
  scope: "isolated Flutter Web, real video_player decoder",
  checks: [],
  startup_ms: [],
  errors: [],
  external_requests: [],
};
const browser = await openBrowser("chrome", {
  browserExecutable:
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  logLevel: "error",
});
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
let page;
try {
  page = await browser.newPage({
    context: () => null,
    logLevel: "error",
    indent: false,
    pageIndex: 0,
    onBrowserLog: (log) => {
      if (log.type === "error") report.errors.push(log.text);
    },
    onLog: () => {},
  });
  const client = page._client();
  await client.send("Network.enable");
  client.on("Network.requestWillBeSent", (e) => {
    if (
      /^https?:/.test(e.request.url) &&
      !["http://127.0.0.1:7386", "http://127.0.0.1:7387"].includes(
        new URL(e.request.url).origin,
      )
    )
      report.external_requests.push(e.request.url);
  });
  const until = async (fn, label, argument) => {
    const end = Date.now() + 25000;
    while (Date.now() < end) {
      if (await page.evaluate(fn, argument)) return;
      await wait(100);
    }
    throw new Error(`Timeout: ${label}`);
  };
  const click = async (label) => {
    const point = await page.evaluate((text) => {
      const e = [
        ...document.querySelectorAll(
          '[role="button"], [role="switch"], button',
        ),
      ].find(
        (el) =>
          el.getAttribute("aria-label") === text ||
          el.textContent.trim() === text,
      );
      if (!e) throw new Error(`Missing control: ${text}`);
      e.scrollIntoView({ block: "center" });
      const r = e.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    }, label);
    for (const type of ["mousePressed", "mouseReleased"])
      await client.send("Input.dispatchMouseEvent", {
        type,
        ...point,
        button: "left",
        clickCount: 1,
      });
  };
  const ready = async () => {
    await page.goto({ url: "http://127.0.0.1:7387/", timeout: 30000 });
    await until(
      () => !!document.querySelector("flt-semantics-placeholder"),
      "semantics entry",
    );
    await page.evaluate(() =>
      document.querySelector("flt-semantics-placeholder").click(),
    );
    await until(
      () =>
        [...document.querySelectorAll('[role="button"]')].some(
          (e) =>
            e.getAttribute("aria-label") === "Play" ||
            e.textContent.trim() === "Play",
        ),
      "Flutter Play",
    );
  };
  const shot = async (name) => {
    const r = await client.send("Page.captureScreenshot", { format: "png" });
    await writeFile(path.join(out, name), Buffer.from(r.value.data, "base64"));
  };
  await page.setViewport({ width: 1440, height: 1100, deviceScaleFactor: 1 });
  for (let i = 0; i < 3; i++) {
    await client.send("Network.clearBrowserCache");
    await ready();
    assert.equal(
      await page.evaluate(() => document.querySelector("video") === null),
      true,
    );
    const start = performance.now();
    await click("Play");
    await until(
      () => document.querySelector("video")?.currentTime > 0,
      "decoded Flutter video",
    );
    report.startup_ms.push(performance.now() - start);
    await click("Pause");
    assert.equal(
      await page.evaluate(() => document.querySelector("video").paused),
      true,
    );
  }
  report.checks.push("three fresh Flutter Play/Pause starts; no autoplay");
  const paused = await page.evaluate(
    () => document.querySelector("video").currentTime,
  );
  await wait(400);
  assert.ok(
    Math.abs(
      (await page.evaluate(() => document.querySelector("video").currentTime)) -
        paused,
    ) < 0.1,
  );
  report.checks.push("Pause freezes media clock");
  await shot("flutter-cinematic-desktop.png");
  await page.evaluate(() => {
    const v = document.querySelector("video");
    window.__filmDone = new Promise((resolve) => {
      const q0 = v.getVideoPlaybackQuality(),
        start = performance.now();
      let stalls = 0;
      const waiting = () => {
        if (v.currentTime > 0.5) stalls++;
      };
      v.addEventListener("waiting", waiting);
      const finish = () => {
        clearTimeout(timeout);
        v.removeEventListener("waiting", waiting);
        v.removeEventListener("ended", finish);
        const q = v.getVideoPlaybackQuality();
        resolve({
          ended: v.ended,
          seconds: (performance.now() - start) / 1000,
          duration: v.duration,
          rate: v.playbackRate,
          total_frames: q.totalVideoFrames - q0.totalVideoFrames,
          dropped_frames: q.droppedVideoFrames - q0.droppedVideoFrames,
          stalls,
          error: v.error?.code ?? null,
        });
      };
      const timeout = setTimeout(finish, 267000);
      v.addEventListener("ended", finish, { once: true });
    });
  });
  await click("Replay");
  report.playback = await page.evaluate(() => window.__filmDone);
  assert.equal(report.playback.ended, true);
  assert.equal(report.playback.duration, 252);
  assert.equal(report.playback.rate, 1);
  assert.equal(report.playback.error, null);
  assert.ok(report.playback.total_frames > 247 * 30);
  report.checks.push(
    "complete 252-second 1x playback through Flutter Replay; real ended event",
  );
  const switchLabel = await page.evaluate(() => {
    const e = document.querySelector('[role="switch"]');
    return e.getAttribute("aria-label") || e.textContent.trim();
  });
  await click(switchLabel);
  await until(
    () => document.body.textContent.includes("19 of 19"),
    "ended to stills",
  );
  for (let i = 18; i >= 0; i--) {
    if (i < 18) await click("Previous scene");
    await until(
      (expected) => document.body.textContent.includes(`${expected} of 19`),
      "still navigation",
      i + 1,
    );
    const text = await page.evaluate(() => document.body.textContent);
    assert.ok(text.includes(`${i + 1} of 19`));
    for (const beat of manifest.chapters[i].beats)
      assert.ok(
        text.includes(beat.text),
        `Missing still copy in chapter ${i + 1}`,
      );
  }
  report.checks.push(
    "all 19 Flutter still scenes retain all 43 exact script beats",
  );
  await click("Full transcript and visual descriptions");
  await wait(400);
  const transcript = await page.evaluate(() => document.body.textContent);
  for (const c of manifest.chapters)
    for (const b of c.beats) assert.ok(transcript.includes(b.text));
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await wait(400);
  await shot("flutter-cinematic-narrow-transcript.png");
  report.checks.push(
    "complete Flutter transcript; 390px responsive screenshot",
  );
  assert.deepEqual(report.errors, []);
  assert.deepEqual(report.external_requests, []);
  report.status = "PASS";
} catch (error) {
  report.status = "FAIL";
  report.failure = String(error.message);
  process.exitCode = 1;
  if (page)
    report.controls = await page.evaluate(() =>
      [...document.querySelectorAll("[role]")].slice(0, 70).map((e) => ({
        role: e.getAttribute("role"),
        label: e.getAttribute("aria-label"),
        text: e.textContent.slice(0, 150),
      })),
    );
} finally {
  await writeFile(
    path.join(out, "flutter-browser-results.json"),
    JSON.stringify(report, null, 2),
  );
  console.log(JSON.stringify(report, null, 2));
  await browser.close({ silent: true });
}
