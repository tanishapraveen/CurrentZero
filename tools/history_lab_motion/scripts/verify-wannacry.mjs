import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/wannacry-r4");
const url = "http://127.0.0.1:7394/";
const browser = await openBrowser("chrome", {
  browserExecutable:
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  logLevel: "error",
});
const checks = [],
  errors = [],
  external = [],
  statuses = [];
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
let elapsed;
try {
  const manifest = JSON.parse(
    await readFile(path.join(out, "review/manifest.json"), "utf8"),
  );
  for (const file of manifest.files)
    assert.equal(
      createHash("sha256")
        .update(await readFile(path.join(out, "review", file.file)))
        .digest("hex"),
      file.sha256,
    );
  checks.push("Bundled proof/reduced media SHA-256 match manifest");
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
  client.on("Network.responseReceived", (event) =>
    statuses.push({
      url: new URL(event.response.url).pathname,
      status: event.response.status,
    }),
  );
  const until = async (fn, label) => {
    const deadline = Date.now() + 20000;
    while (Date.now() < deadline) {
      if (await page.evaluate(fn)) return;
      await wait(100);
    }
    throw new Error(`Timeout: ${label}`);
  };
  await page.setViewport({ width: 1440, height: 1050, deviceScaleFactor: 1 });
  await page.goto({ url, timeout: 30000 });
  await until(
    () =>
      document.body.dataset.ready === "true" &&
      document.querySelector("video").readyState >= 1,
    "metadata",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").duration),
    35,
  );
  checks.push("Actual Chrome loads 35-second media without autoplay");
  const start = performance.now();
  await page.evaluate(() => document.querySelector("#replay").click());
  await until(
    () => document.querySelector("video").currentTime > 0.2,
    "play advances",
  );
  elapsed = performance.now() - start;
  await page.evaluate(() => document.querySelector("video").pause());
  const paused = await page.evaluate(
    () => document.querySelector("video").currentTime,
  );
  await wait(300);
  assert.equal(
    await page.evaluate(() => document.querySelector("video").currentTime),
    paused,
  );
  checks.push("Explicit Replay starts playback; Pause holds the media clock");
  await page.evaluate(() => {
    document.querySelector("video").currentTime = 21;
  });
  await until(() => !document.querySelector("video").seeking, "seek");
  const shot = await client.send("Page.captureScreenshot", { format: "png" });
  await writeFile(
    path.join(out, "browser-desktop.png"),
    Buffer.from(shot.value.data, "base64"),
  );
  await page.evaluate(() => document.querySelector("#reduced").click());
  await until(
    () =>
      document.querySelector("video").currentSrc.includes("reduced") &&
      !document.querySelector("#reduced").disabled &&
      document.querySelector("video").currentTime > 20.8,
    "mode switch",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  checks.push("Reduced-motion switch preserves position and stays paused");
  await page.evaluate(() => {
    const v = document.querySelector("video");
    v.currentTime = 34.6;
    void v.play();
  });
  await until(() => document.querySelector("video").ended, "ended");
  assert.match(
    await page.evaluate(() => document.querySelector("#status").textContent),
    /Proof complete/,
  );
  await page.evaluate(() => document.querySelector("#replay").click());
  await until(
    () =>
      document.querySelector("video").currentTime < 2 &&
      !document.querySelector("video").paused,
    "replay after end",
  );
  await page.evaluate(() => document.querySelector("video").pause());
  checks.push("Real decoder reaches end; replay after end starts at beginning");
  await page.evaluate(() => document.querySelector("summary").focus());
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
    await page.evaluate(() => document.querySelector("details").open),
    true,
  );
  assert.equal(
    await page.evaluate(
      () => getComputedStyle(document.activeElement).outlineStyle,
    ),
    "solid",
  );
  assert.deepEqual(
    await page.evaluate(() =>
      [...document.querySelectorAll("#transcript strong")].map(
        (x) => x.textContent,
      ),
    ),
    manifest.beats.map((b) => `${b.start}–${b.end}s: ${b.label} `),
  );
  checks.push(
    "Keyboard-visible focus and complete seven-beat visual transcript",
  );
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await client.send("Emulation.setEmulatedMedia", {
    features: [{ name: "prefers-reduced-motion", value: "reduce" }],
  });
  await page.goto({ url, timeout: 30000 });
  await until(
    () =>
      document.body.dataset.ready === "true" &&
      !document.querySelector("#reduced").disabled,
    "narrow reduced preference",
  );
  assert.equal(
    await page.evaluate(
      () =>
        document.querySelector("#reduced").checked &&
        document.querySelector("video").paused,
    ),
    true,
  );
  assert.equal(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1,
    ),
    true,
  );
  await page.evaluate(() => {
    document.querySelector("details").open = true;
    document.querySelector("details").style.fontSize = "200%";
  });
  assert.equal(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth + 1,
    ),
    true,
  );
  const narrow = await client.send("Page.captureScreenshot", { format: "png" });
  await writeFile(
    path.join(out, "browser-narrow.png"),
    Buffer.from(narrow.value.data, "base64"),
  );
  checks.push(
    "390px layout, enlarged transcript, OS reduced-motion preference, no autoplay",
  );
  // Assert clean happy path before deliberately requesting a missing asset.
  assert.deepEqual(errors, []);
  assert.deepEqual(external, []);
  assert.equal(
    statuses.some((s) => s.status >= 400),
    false,
  );
  checks.push("Zero external requests, zero happy-path console/network errors");
  await page.evaluate(() => {
    document.querySelector("video").src = "missing-proof.mp4";
    document.querySelector("video").load();
  });
  await until(
    () =>
      document
        .querySelector("#status")
        .textContent.includes("Video unavailable"),
    "missing-media fallback",
  );
  assert.equal(
    await page.evaluate(
      () => document.querySelectorAll("#transcript li").length,
    ),
    7,
  );
  checks.push(
    "Missing media displays safe error; complete transcript remains available",
  );
  const ranged = await fetch(`${url}wannacry-proof.mp4`, {
    headers: { Range: "bytes=0-63" },
  });
  assert.equal(ranged.status, 206);
  assert.equal((await ranged.arrayBuffer()).byteLength, 64);
  assert.equal(
    (
      await fetch(`${url}wannacry-proof.mp4`, {
        headers: { Range: "bytes=9-1" },
      })
    ).status,
    416,
  );
  assert.equal((await fetch(url, { method: "POST" })).status, 405);
  assert.equal(
    (await fetch(`${url}%2e%2e%2f%2e%2e%2fpackage.json`)).status,
    403,
  );
  checks.push(
    "Local server supports byte ranges; rejects invalid range, traversal, and mutation",
  );
  await writeFile(
    path.join(out, "browser-result.json"),
    JSON.stringify(
      {
        status: "PASS",
        checks,
        play_to_progress_ms: elapsed,
        external_requests: external,
        happy_path_errors: 0,
        intentional_missing_media_errors: errors,
        scope: "isolated silent visual proof; not product/Android acceptance",
      },
      null,
      2,
    ),
  );
  console.log(
    JSON.stringify({ status: "PASS", checks, play_to_progress_ms: elapsed }),
  );
} finally {
  await browser.close({ silent: true });
}
