// Local authored-application test only. No production/user browser profile.
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import { openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { outputDirectory } from "./output-path.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const output = outputDirectory(root);
const smoke = process.argv.includes("--smoke");
await mkdir(output, { recursive: true });
const url = "http://127.0.0.1:7381/";
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const browser = await openBrowser("chrome", {
  browserExecutable:
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  logLevel: "error",
});
const errors = [];
const remoteRequests = new Set();
const report = {
  scope: "isolated Flutter Web preview, local packaged video, headless Chrome",
  checks: [],
  cold_start_ms: [],
  warm_replay_ms: [],
  full_playbacks: [],
};
let page;
try {
  page = await browser.newPage({
    context: () => null,
    logLevel: "error",
    indent: false,
    pageIndex: 0,
    onBrowserLog: (log) => {
      if (log.type === "error") errors.push(log.text);
    },
    onLog: () => {},
  });
  const client = page._client();
  page.on("error", (error) => errors.push(error.message));
  await client.send("Network.enable");
  client.on("Network.requestWillBeSent", (event) => {
    const requestUrl = event.request.url;
    if (
      /^https?:/.test(requestUrl) &&
      new URL(requestUrl).hostname !== "127.0.0.1"
    )
      remoteRequests.add(requestUrl);
  });
  await page.setViewport({ width: 1440, height: 1200, deviceScaleFactor: 1 });
  const until = async (predicate, label, timeout = 20000) => {
    const deadline = Date.now() + timeout;
    while (Date.now() < deadline) {
      if (await page.evaluate(predicate)) return;
      await wait(80);
    }
    throw new Error(`Timed out: ${label}`);
  };
  const enableSemantics = async () => {
    await until(
      () => !!document.querySelector("flt-semantics-placeholder"),
      "Flutter semantics entry",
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
      "Play control",
    );
  };
  const click = async (label) => {
    const point = await page.evaluate((text) => {
      const element = [
        ...document.querySelectorAll(
          '[role="button"], [role="switch"], button',
        ),
      ].find(
        (e) =>
          e.getAttribute("aria-label") === text ||
          e.textContent.trim() === text,
      );
      if (!element) throw new Error(`Missing control ${text}`);
      element.scrollIntoView({ block: "center" });
      const rect = element.getBoundingClientRect();
      return { x: rect.x + rect.width / 2, y: rect.y + rect.height / 2 };
    }, label);
    await client.send("Input.dispatchMouseEvent", {
      type: "mousePressed",
      ...point,
      button: "left",
      clickCount: 1,
    });
    await client.send("Input.dispatchMouseEvent", {
      type: "mouseReleased",
      ...point,
      button: "left",
      clickCount: 1,
    });
  };
  const ready = async () => {
    await page.goto({ url, timeout: 30000 });
    await enableSemantics();
  };
  const startMeasure = async () => {
    await page.evaluate(() => {
      window.__playStarted = performance.now();
      window.__firstFrame = null;
      const arm = () => {
        const video = document.querySelector("video");
        if (!video) return false;
        video.requestVideoFrameCallback(() => {
          window.__firstFrame = performance.now() - window.__playStarted;
        });
        return true;
      };
      if (!arm()) {
        const observer = new MutationObserver(() => {
          if (arm()) observer.disconnect();
        });
        observer.observe(document.documentElement, {
          subtree: true,
          childList: true,
        });
      }
    });
  };
  await ready();
  assert.equal(
    await page.evaluate(() =>
      document.body.textContent.includes("You've got mail."),
    ),
    true,
  );
  report.checks.push("revised accessible opening caption is loaded");
  assert.equal(
    await page.evaluate(() => document.querySelector("video") === null),
    true,
  );
  report.checks.push("no autoplay/no decoder before Play");
  for (let index = 0; index < (smoke ? 1 : 10); index++) {
    if (index > 0) {
      await client.send("Network.clearBrowserCache");
      await ready();
    }
    await startMeasure();
    await click("Play");
    await until(() => window.__firstFrame !== null, "first decoded frame");
    report.cold_start_ms.push(await page.evaluate(() => window.__firstFrame));
    await until(
      () => document.querySelector("video")?.currentTime > 0.15,
      "video advancing",
    );
    await click("Pause");
  }
  report.checks.push(
    `${smoke ? 1 : 10} uncached video starts; real Flutter Play/Pause`,
  );
  const paused = await page.evaluate(
    () => document.querySelector("video").currentTime,
  );
  await wait(300);
  assert.ok(
    Math.abs(
      (await page.evaluate(() => document.querySelector("video").currentTime)) -
        paused,
    ) < 0.1,
  );
  report.checks.push("Pause freezes media clock");
  report.heap_before = await page.evaluate(
    () => performance.memory?.usedJSHeapSize ?? null,
  );
  for (let index = 0; index < (smoke ? 0 : 20); index++) {
    await startMeasure();
    await click("Replay");
    await until(() => window.__firstFrame !== null, "replay frame");
    report.warm_replay_ms.push(await page.evaluate(() => window.__firstFrame));
    await until(
      () => document.querySelector("video")?.currentTime > 0.1,
      "replay advancing",
    );
    await click("Pause");
  }
  report.heap_after = await page.evaluate(
    () => performance.memory?.usedJSHeapSize ?? null,
  );
  if (!smoke) report.checks.push("20 replays through Flutter controls");
  for (let index = 0; index < (smoke ? 0 : 5); index++) {
    const before = await page.evaluate(() => {
      const q = document.querySelector("video").getVideoPlaybackQuality();
      return { total: q.totalVideoFrames, dropped: q.droppedVideoFrames };
    });
    await click("Replay");
    if (index === 0) {
      await until(
        () => document.querySelector("video")?.currentTime >= 14.4,
        "revised map burst frame",
      );
      assert.equal(
        await page.evaluate(() =>
          document.body.textContent.includes("The emails kept coming."),
        ),
        true,
      );
      const mapFrame = await client.send("Page.captureScreenshot", {
        format: "png",
      });
      await writeFile(
        path.join(output, "flutter-map-r2.png"),
        Buffer.from(mapFrame.value.data, "base64"),
      );
      report.checks.push(
        "actual map playback has the revised accessible caption",
      );
    }
    await until(
      () => document.querySelector("video")?.ended,
      "complete 24 second playback",
      35000,
    );
    const after = await page.evaluate(() => {
      const q = document.querySelector("video").getVideoPlaybackQuality();
      return {
        total: q.totalVideoFrames,
        dropped: q.droppedVideoFrames,
        duration: document.querySelector("video").duration,
      };
    });
    report.full_playbacks.push({
      total_frames: after.total - before.total,
      dropped_frames: after.dropped - before.dropped,
      duration: after.duration,
    });
    console.log(`Verified complete playback ${index + 1}/5`);
  }
  const screenshot = async (name) => {
    const result = await client.send("Page.captureScreenshot", {
      format: "png",
    });
    await writeFile(
      path.join(output, name),
      Buffer.from(result.value.data, "base64"),
    );
  };
  await screenshot("flutter-player.png");
  // Observe switch label instead of guessing its accessibility encoding.
  const switches = await page.evaluate(() =>
    [...document.querySelectorAll('[role="switch"]')].map((e) => ({
      label: e.getAttribute("aria-label"),
      text: e.textContent,
    })),
  );
  report.switches = switches;
  if (switches.length !== 1)
    throw new Error("Expected one reduced-motion switch");
  await click(switches[0].label || switches[0].text.trim());
  await until(
    () =>
      [...document.querySelectorAll('[role="button"]')].some(
        (e) =>
          e.getAttribute("aria-label") === "Previous frame" ||
          e.textContent.trim() === "Previous frame",
      ),
    "reduced-motion controls",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video")?.paused ?? true),
    true,
  );
  report.checks.push(
    "Reduced motion pauses video and exposes still navigation",
  );
  await click(smoke ? "Next frame" : "Previous frame");
  await click("Read the transcript");
  await screenshot("flutter-transcript.png");
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await wait(300);
  await screenshot("flutter-mobile.png");
  report.checks.push("responsive 390px capture, transcript opened");
  report.errors = errors;
  report.remote_requests = [...remoteRequests];
  assert.equal(
    remoteRequests.size,
    0,
    "No external runtime requests authorized",
  );
  assert.equal(errors.length, 0, "Browser console must be clean");
  report.status = "PASS";
} catch (error) {
  report.status = "FAIL";
  report.failure = String(error.message);
  if (page)
    report.dom_controls = await page.evaluate(() =>
      [...document.querySelectorAll("[role]")].slice(0, 50).map((e) => ({
        role: e.getAttribute("role"),
        label: e.getAttribute("aria-label"),
        text: e.textContent.slice(0, 180),
      })),
    );
  process.exitCode = 1;
} finally {
  await writeFile(
    path.join(output, smoke ? "web-smoke.json" : "web-verification.json"),
    JSON.stringify(report, null, 2),
  );
  console.log(JSON.stringify(report, null, 2));
  await browser.close({ silent: true });
}
