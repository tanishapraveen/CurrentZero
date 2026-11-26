import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(
  root,
  process.argv.includes("--polish") ? "out/cinematic-r2" : "out/cinematic-r1",
);
const url = process.argv.includes("--polish")
  ? "http://127.0.0.1:7386/"
  : "http://127.0.0.1:7385/";
const manifest = JSON.parse(
  await readFile(path.join(out, "review/manifest.json"), "utf8"),
);
const checks = [],
  errors = [],
  external = [],
  startup = [];
const browser = await openBrowser("chrome", {
  browserExecutable:
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  logLevel: "error",
});
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
try {
  const page = await browser.newPage({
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
  await client.send("Network.enable");
  await client.send("Network.setCacheDisabled", { cacheDisabled: true });
  client.on("Network.requestWillBeSent", (event) => {
    if (
      /^https?:/.test(event.request.url) &&
      new URL(event.request.url).origin !== new URL(url).origin
    )
      external.push(event.request.url);
  });
  const until = async (fn, label) => {
    const deadline = Date.now() + 20000;
    while (Date.now() < deadline) {
      if (await page.evaluate(fn)) return;
      await wait(100);
    }
    throw new Error(`Timeout: ${label}`);
  };
  await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 1 });
  for (let i = 0; i < 3; i++) {
    const begin = performance.now();
    await page.goto({ url, timeout: 30000 });
    await until(
      () =>
        document.body.dataset.ready === "true" &&
        document.querySelector("video").readyState >= 2,
      "decoded startup",
    );
    startup.push((performance.now() - begin) / 1000);
    assert.equal(
      await page.evaluate(() => document.querySelector("video").paused),
      true,
    );
  }
  checks.push(
    "three cache-disabled local starts; decoded frame ready; no autoplay",
  );
  await page.evaluate(() => {
    document.querySelector("video").textTracks[0].mode = "hidden";
  });
  await until(
    () => document.querySelector("video").textTracks[0].cues?.length > 0,
    "VTT parsing",
  );
  assert.deepEqual(
    await page.evaluate(() =>
      [...document.querySelector("video").textTracks[0].cues].map((c) => [
        c.startTime,
        c.endTime,
        c.text,
      ]),
    ),
    manifest.chapters.flatMap((c) =>
      c.beats.map((b) => [b.at, b.until, b.text]),
    ),
  );
  checks.push(
    "every optional subtitle cue matches exact owner copy and timing",
  );
  await page.evaluate(() => {
    document.querySelector("#chapters-toggle").focus();
  });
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
  assert.equal(
    await page.evaluate(() =>
      document.querySelector("#chapters-toggle").getAttribute("aria-expanded"),
    ),
    "true",
  );
  assert.equal(
    await page.evaluate(
      () => getComputedStyle(document.activeElement).outlineStyle,
    ),
    "solid",
  );
  await page.evaluate(() =>
    document.querySelectorAll("#chapters button")[13].click(),
  );
  await until(
    () => document.querySelector("video").currentTime > 178.1,
    "chapter seek",
  );
  await page.evaluate(() => {
    document.querySelector("video").pause();
    document.querySelector("video").currentTime = 186;
  });
  await until(() => !document.querySelector("video").seeking, "HHS frame");
  const shot = await client.send("Page.captureScreenshot", { format: "png" });
  await writeFile(
    path.join(out, "browser-desktop.png"),
    Buffer.from(shot.value.data, "base64"),
  );
  checks.push(
    "keyboard activation and visible focus; chapter seek and pause; HHS frame",
  );
  await page.evaluate(() => document.querySelector("#reduced").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    "14 of 19",
  );
  assert.equal(
    await page.evaluate(
      () =>
        document.querySelector("video").paused &&
        document.querySelector("video").hidden,
    ),
    true,
  );
  for (let i = 0; i < manifest.chapters.length; i++) {
    await page.evaluate(
      (n) => document.querySelectorAll("#chapters button")[n].click(),
      i,
    );
    assert.deepEqual(
      await page.evaluate(() =>
        [...document.querySelectorAll("#still-script p")].map(
          (p) => p.textContent,
        ),
      ),
      manifest.chapters[i].beats.map((b) => b.text),
    );
    assert.equal(
      await page.evaluate(() => document.querySelector("#still").alt),
      manifest.chapters[i].description,
    );
  }
  assert.equal(
    await page.evaluate(() => document.querySelector("#next").disabled),
    true,
  );
  checks.push(
    "all 19 reduced-motion scenes contain every beat and visual description; no motion",
  );
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await client.send("Emulation.setEmulatedMedia", {
    features: [{ name: "prefers-reduced-motion", value: "reduce" }],
  });
  await page.goto({ url, timeout: 30000 });
  await until(
    () => document.body.dataset.ready === "true",
    "reduced preference",
  );
  assert.equal(
    await page.evaluate(
      () =>
        document.querySelector("#reduced").checked &&
        document.querySelector("video").paused,
    ),
    true,
  );
  await page.evaluate(() => {
    document.documentElement.style.fontSize = "200%";
  });
  assert.equal(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1,
    ),
    true,
  );
  const narrow = await client.send("Page.captureScreenshot", { format: "png" });
  await writeFile(
    path.join(out, "browser-narrow-reduced.png"),
    Buffer.from(narrow.value.data, "base64"),
  );
  checks.push(
    "390px layout at 200% text; OS reduced motion is honored without autoplay",
  );
  await page.goto({ url: `${url}transcript.html`, timeout: 30000 });
  assert.equal(
    await page.evaluate(() => document.querySelectorAll("main section").length),
    19,
  );
  assert.deepEqual(
    await page.evaluate(() =>
      [...document.querySelectorAll(".script")].map((p) => p.innerText),
    ),
    manifest.chapters.flatMap((c) => c.beats.map((b) => b.text)),
  );
  checks.push(
    "full separate transcript contains every script line and source/interpretation notes",
  );
  if (process.argv.includes("--polish")) {
    await page.goto({ url: `${url}export-details.html`, timeout: 30000 });
    assert.equal(
      await page.evaluate(() =>
        document.body.textContent.includes("PENDING_FINAL_HUMAN_APPROVAL"),
      ),
      true,
    );
    assert.equal(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
      true,
    );
    assert.equal((await fetch(`${url}final-contact-sheet.png`)).status, 200);
    assert.equal(
      (
        await fetch(`${url}manifest.json`, {
          headers: { Origin: "http://127.0.0.1:7387" },
        })
      ).headers.get("access-control-allow-origin"),
      "http://127.0.0.1:7387",
    );
    assert.equal(
      (
        await fetch(`${url}manifest.json`, {
          headers: { Origin: "https://example.com" },
        })
      ).headers.get("access-control-allow-origin"),
      null,
    );
    checks.push(
      "export details and 28-frame sheet available; exact local Flutter origin only",
    );
  }
  await client.send("Emulation.setEmulatedMedia", {
    features: [{ name: "prefers-reduced-motion", value: "no-preference" }],
  });
  await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 1 });
  await page.goto({ url, timeout: 30000 });
  await until(
    () =>
      document.body.dataset.ready === "true" &&
      document.querySelector("video").readyState >= 2,
    "full movie ready",
  );
  assert.deepEqual(
    errors,
    [],
    "Review pages must be clean before the full playback test",
  );
  const continuous = await page.evaluate(
    () =>
      new Promise((resolve) => {
        const v = document.querySelector("video"),
          samples = [],
          started = performance.now();
        const initial = v.getVideoPlaybackQuality();
        let firstFrameMs = null,
          stalls = 0;
        const waiting = () => {
          if (v.currentTime > 0.5) stalls++;
        };
        v.addEventListener("waiting", waiting);
        v.requestVideoFrameCallback(() => {
          firstFrameMs = performance.now() - started;
        });
        const timer = setInterval(
          () =>
            samples.push({
              time: v.currentTime,
              ready: v.readyState,
              rate: v.playbackRate,
            }),
          5000,
        );
        const finish = () => {
          clearInterval(timer);
          clearTimeout(deadline);
          v.removeEventListener("ended", finish);
          v.removeEventListener("waiting", waiting);
          const q = v.getVideoPlaybackQuality();
          resolve({
            ended: v.ended,
            seconds: (performance.now() - started) / 1000,
            firstFrameMs,
            totalFrames: q.totalVideoFrames - initial.totalVideoFrames,
            droppedFrames: q.droppedVideoFrames - initial.droppedVideoFrames,
            stalls,
            error: v.error?.code ?? null,
            samples,
          });
        };
        const deadline = setTimeout(finish, 267000);
        v.addEventListener("ended", finish, { once: true });
        document.querySelector("#play").click();
      }),
  );
  await writeFile(
    path.join(out, "continuous-playback.json"),
    JSON.stringify(continuous, null, 2),
  );
  assert.equal(continuous.ended, true);
  assert.equal(continuous.error, null);
  assert.ok(continuous.totalFrames > 247 * 30);
  assert.ok(continuous.samples.every((s) => s.rate === 1));
  checks.push(
    "full 252-second real-time playback reaches native ended event; no decoder error",
  );
  await page.evaluate(() => document.querySelector("#reduced").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    "19 of 19",
  );
  await page.goto({ url: `${url}?motion=reduce`, timeout: 30000 });
  await until(
    () => document.body.dataset.ready === "true",
    "reduced direct route",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("#reduced").checked),
    true,
  );
  checks.push(
    "ended-to-stills preserves final scene; direct reduced-motion route works",
  );
  const media = `${url}iloveyou-cinematic-web.mp4`;
  assert.equal(
    (await fetch(media, { headers: { Range: "bytes=0-1023" } })).status,
    206,
  );
  assert.equal(
    (await fetch(media, { headers: { Range: "bytes=999999999-" } })).status,
    416,
  );
  assert.equal((await fetch(url, { method: "POST" })).status, 405);
  assert.equal((await fetch(`${url}%2e%2e%2foutside`)).status, 403);
  for (const [name, hash] of Object.entries(manifest.sha256))
    assert.equal(
      createHash("sha256")
        .update(await readFile(path.join(out, "review", name)))
        .digest("hex"),
      hash,
    );
  checks.push(
    "range/invalid-range/method/traversal controls and both movie integrity hashes",
  );
  assert.deepEqual(external, []);
  assert.deepEqual(errors, []);
  checks.push("no external requests and no browser-console errors");
  const result = {
    status: "PASS",
    checks,
    startup_seconds: startup,
    playback: continuous,
    errors,
    external_requests: external,
    android: "NOT_VERIFIED_NO_CONNECTED_DEVICE",
  };
  await writeFile(
    path.join(out, "browser-results.json"),
    JSON.stringify(result, null, 2),
  );
  console.log(
    JSON.stringify({
      status: result.status,
      checks: checks.length,
      startup,
      totalFrames: continuous.totalFrames,
      droppedFrames: continuous.droppedFrames,
      stalls: continuous.stalls,
      firstFrameMs: continuous.firstFrameMs,
    }),
  );
} finally {
  await browser.close({ silent: true });
}
