// Tests the new local review only; never touches the user's browser profile.
import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const recovery = process.argv.includes("--recovery");
const closing = process.argv.includes("--closing");
const output = path.join(
  root,
  closing
    ? "out/closing-r1"
    : recovery
      ? "out/recovery-r1"
      : "out/connected-r1",
);
const url = closing
  ? "http://127.0.0.1:7384/"
  : recovery
    ? "http://127.0.0.1:7383/"
    : "http://127.0.0.1:7382/";
const duration = closing ? 240 : recovery ? 168 : 105;
const cueCount = closing ? 27 : recovery ? 20 : 14;
const startNew = closing ? 168 : recovery ? 105 : 24;
const errors = [],
  remoteRequests = [];
const checks = [];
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
  client.on("Network.requestWillBeSent", (event) => {
    if (
      /^https?:/.test(event.request.url) &&
      new URL(event.request.url).origin !== new URL(url).origin
    )
      remoteRequests.push(event.request.url);
  });
  const until = async (fn, label, timeout = 20000) => {
    const stop = Date.now() + timeout;
    while (Date.now() < stop) {
      if (await page.evaluate(fn)) return;
      await wait(100);
    }
    const state = await page.evaluate(() => {
      const v = document.querySelector("video");
      return {
        currentTime: v.currentTime,
        duration: v.duration,
        paused: v.paused,
        ended: v.ended,
        readyState: v.readyState,
        networkState: v.networkState,
        error: v.error?.code ?? null,
        visibility: document.visibilityState,
        buffered: Array.from({ length: v.buffered.length }, (_, i) => [
          v.buffered.start(i),
          v.buffered.end(i),
        ]),
      };
    });
    await writeFile(
      path.join(output, "browser-failure.json"),
      JSON.stringify({ label, state, errors, remoteRequests }, null, 2),
    );
    throw new Error(`Timed out: ${label}; safe playback state recorded`);
  };
  await page.setViewport({ width: 1440, height: 1100, deviceScaleFactor: 1 });
  await page.goto({ url, timeout: 30000 });
  await until(() => document.body.dataset.ready === "true", "review ready");
  await until(
    () => document.querySelector("video").readyState >= 2,
    "decoded media",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  assert.equal(
    await page.evaluate(
      () => document.querySelectorAll("#transcript-list li").length,
    ),
    cueCount,
  );
  checks.push(`loaded locally; no autoplay; ${cueCount} transcript sections`);
  await page.evaluate(() => {
    document.querySelector("video").textTracks[0].mode = "hidden";
  });
  await until(
    () => document.querySelector("video").textTracks[0].cues?.length >= 14,
    "native subtitle cues",
  );
  const captionTimes = await page.evaluate(() =>
    [...document.querySelector("video").textTracks[0].cues].map((c) => [
      c.startTime,
      c.endTime,
    ]),
  );
  assert.deepEqual(captionTimes[0], [0, 3.5]);
  assert.equal(captionTimes.length, cueCount);
  assert.deepEqual(
    captionTimes.at(-1),
    closing ? [224, 240] : recovery ? [158, 168] : [99, 105],
  );
  checks.push("native WebVTT parses all fractional and final cue boundaries");
  await page.evaluate(() => document.querySelector("#start-new").click());
  await until(
    () =>
      document.querySelector("video").currentTime >
      (document.querySelector("video").duration > 200
        ? 168.5
        : document.querySelector("video").duration > 150
          ? 105.5
          : 24.5),
    "new section playback",
  );
  await page.evaluate(() => document.querySelector("video").pause());
  const paused = await page.evaluate(
    () => document.querySelector("video").currentTime,
  );
  await wait(350);
  assert.ok(
    Math.abs(
      (await page.evaluate(() => document.querySelector("video").currentTime)) -
        paused,
    ) < 0.1,
  );
  assert.ok(paused >= startNew && paused < startNew + 3);
  checks.push(
    `new-section button plays from ${startNew}s; pause holds decoder time`,
  );
  await page.evaluate(() => {
    const v = document.querySelector("video");
    v.currentTime = 85;
  });
  await until(() => !document.querySelector("video").seeking, "seek settled");
  const desktop = await client.send("Page.captureScreenshot", {
    format: "png",
  });
  await writeFile(
    path.join(output, "browser-connected-desktop.png"),
    Buffer.from(desktop.value.data, "base64"),
  );
  const decoded = await page.evaluate(() => {
    const v = document.querySelector("video"),
      c = document.createElement("canvas");
    c.width = 192;
    c.height = 108;
    const ctx = c.getContext("2d");
    ctx.drawImage(v, 0, 0, 192, 108);
    return [...ctx.getImageData(0, 0, 192, 108).data].filter(
      (value, i) => i % 4 !== 3 && value > 60,
    ).length;
  });
  assert.ok(decoded > 8000, "actual decoded scene must not be blank");
  await page.evaluate(() => document.querySelector("#reduced").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    `12 of ${cueCount}`,
  );
  await page.evaluate(() => document.querySelector("#next").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    `13 of ${cueCount}`,
  );
  await page.evaluate(() => document.querySelector("#reduced").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("video").currentTime),
    88,
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  checks.push(
    "decoded scene; reduced-motion stills preserve chapter and remain paused on return",
  );
  if (recovery || closing) {
    await page.evaluate(() => {
      document.querySelector("video").currentTime = 154;
    });
    await until(
      () => !document.querySelector("video").seeking,
      "recovery seek",
    );
    const screenshot = await client.send("Page.captureScreenshot", {
      format: "png",
    });
    await writeFile(
      path.join(output, "browser-recovery-desktop.png"),
      Buffer.from(screenshot.value.data, "base64"),
    );
    await page.evaluate(() => document.querySelector("#reduced").click());
    assert.equal(
      await page.evaluate(
        () => document.querySelector("#position").textContent,
      ),
      `19 of ${cueCount}`,
    );
    await page.evaluate(() => document.querySelector("#next").click());
    assert.equal(
      await page.evaluate(
        () => document.querySelector("#position").textContent,
      ),
      `20 of ${cueCount}`,
    );
    assert.equal(
      await page.evaluate(() => document.querySelector("#next").disabled),
      !closing,
    );
    await page.evaluate(() => document.querySelector("#reduced").click());
    assert.equal(
      await page.evaluate(() => document.querySelector("video").currentTime),
      158,
    );
    checks.push(
      "new recovery stills and final cue are reachable and match playback position",
    );
  }
  if (closing) {
    await page.evaluate(() => {
      document.querySelector("video").currentTime = 221;
    });
    await until(() => !document.querySelector("video").seeking, "closing seek");
    await page.evaluate(() => document.querySelector("#reduced").click());
    assert.equal(
      await page.evaluate(
        () => document.querySelector("#position").textContent,
      ),
      "26 of 27",
    );
    await page.evaluate(() => document.querySelector("#next").click());
    assert.equal(
      await page.evaluate(
        () => document.querySelector("#position").textContent,
      ),
      "27 of 27",
    );
    assert.equal(
      await page.evaluate(() => document.querySelector("#next").disabled),
      true,
    );
    await page.evaluate(() => document.querySelector("#reduced").click());
    assert.equal(
      await page.evaluate(() => document.querySelector("video").currentTime),
      224,
    );
    const screenshot = await client.send("Page.captureScreenshot", {
      format: "png",
    });
    await writeFile(
      path.join(output, "browser-closing-desktop.png"),
      Buffer.from(screenshot.value.data, "base64"),
    );
    checks.push(
      "closing recommendations and source scene are reachable, with correct still/video positions",
    );
  }
  await page.evaluate(() => document.querySelector("#replay").click());
  await until(
    () => document.querySelector("video").currentTime > 0.5,
    "full playback started",
  );
  const qualityStart = await page.evaluate(() => {
    const q = document.querySelector("video").getVideoPlaybackQuality();
    return { total: q.totalVideoFrames, dropped: q.droppedVideoFrames };
  });
  // Wait on the actual browser event instead of repeatedly crossing the Chrome
  // automation boundary throughout a long film. Keep the same hard deadline.
  const continuous = await page.evaluate(
    (limitMs) =>
      new Promise((resolve) => {
        const v = document.querySelector("video"),
          samples = [],
          started = performance.now();
        const sample = () => ({
          elapsed: (performance.now() - started) / 1000,
          time: v.currentTime,
          paused: v.paused,
          ready: v.readyState,
          dropped: v.getVideoPlaybackQuality().droppedVideoFrames,
          rate: v.playbackRate,
        });
        const interval = setInterval(() => samples.push(sample()), 5000);
        const finish = () => {
          clearInterval(interval);
          clearTimeout(deadline);
          v.removeEventListener("ended", finish);
          resolve({
            ended: v.ended,
            samples,
            final: sample(),
            error: v.error?.code ?? null,
          });
        };
        const deadline = setTimeout(finish, limitMs);
        v.addEventListener("ended", finish, { once: true });
      }),
    (duration + 15) * 1000,
  );
  await writeFile(
    path.join(output, "continuous-playback.json"),
    JSON.stringify(continuous, null, 2),
  );
  assert.equal(
    continuous.ended,
    true,
    "continuous playback must reach its real end within the unchanged deadline",
  );
  const qualityEnd = await page.evaluate(() => {
    const q = document.querySelector("video").getVideoPlaybackQuality();
    return { total: q.totalVideoFrames, dropped: q.droppedVideoFrames };
  });
  const quality = {
    total: qualityEnd.total - qualityStart.total,
    dropped: qualityEnd.dropped - qualityStart.dropped,
  };
  assert.ok(quality.total > (duration - 5) * 30);
  checks.push(
    `complete real-time movie reaches its ${duration}s endpoint without a stalled decoder`,
  );
  await page.evaluate(() => document.querySelector("#reduced").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    `${cueCount} of ${cueCount}`,
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("#next").disabled),
    true,
  );
  checks.push(
    "switching to stills after playback ends preserves the final scene",
  );
  await client.send("Emulation.setEmulatedMedia", {
    features: [{ name: "prefers-reduced-motion", value: "reduce" }],
  });
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await page.goto({ url, timeout: 30000 });
  await until(
    () => document.body.dataset.ready === "true",
    "narrow reduced-motion view",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("#reduced").checked),
    true,
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  assert.equal(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
    true,
  );
  await page.evaluate(() => {
    document.querySelector("#transcript").open = true;
    document.documentElement.style.fontSize = "200%";
  });
  assert.equal(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
    true,
  );
  const narrow = await client.send("Page.captureScreenshot", { format: "png" });
  await writeFile(
    path.join(output, "browser-connected-narrow.png"),
    Buffer.from(narrow.value.data, "base64"),
  );
  checks.push(
    "390px, reduced-motion preference and 200% text retain transcript without horizontal overflow",
  );
  await page.evaluate(() => document.querySelector("#start-new").focus());
  await client.send("Input.dispatchKeyEvent", {
    type: "keyDown",
    key: "Tab",
    code: "Tab",
    windowsVirtualKeyCode: 9,
  });
  await client.send("Input.dispatchKeyEvent", {
    type: "keyUp",
    key: "Tab",
    code: "Tab",
    windowsVirtualKeyCode: 9,
  });
  assert.equal(await page.evaluate(() => document.activeElement.id), "replay");
  assert.equal(
    await page.evaluate(
      () => getComputedStyle(document.activeElement).outlineStyle,
    ),
    "solid",
  );
  checks.push("keyboard traversal has visible focus");
  const ranged = await fetch(url + "story.mp4", {
    headers: { Range: "bytes=0-63" },
  });
  assert.equal(ranged.status, 206);
  assert.equal((await ranged.arrayBuffer()).byteLength, 64);
  assert.equal(
    (await fetch(url + "manifest.json", { method: "POST" })).status,
    405,
  );
  assert.equal((await fetch(url + "%2e%2e%2fpackage.json")).status, 403);
  assert.equal(
    (
      await fetch(url + "story.mp4", {
        headers: { Range: "bytes=9999999999-" },
      })
    ).status,
    416,
  );
  checks.push(
    "loopback server range playback, mutation rejection and path containment",
  );
  const manifest = JSON.parse(
    await readFile(path.join(output, "review/manifest.json"), "utf8"),
  );
  for (const [name, digest] of Object.entries(manifest.sha256))
    assert.equal(
      createHash("sha256")
        .update(await readFile(path.join(output, "review", name)))
        .digest("hex"),
      digest,
    );
  assert.equal(manifest.full_incident, closing);
  if (closing) assert.equal(manifest.final_copy_approved, false);
  assert.equal(manifest.product_integrated, false);
  assert.equal(manifest.duration_seconds, duration);
  checks.push("export hashes and draft-review classification");
  assert.deepEqual(errors, []);
  assert.deepEqual(remoteRequests, []);
  const report = {
    status: "PASS",
    scope: `${closing ? "full story draft" : recovery ? "damage/recovery" : "connected"} review, native HTML video, not product Flutter`,
    checks,
    full_playback: quality,
    playback_elapsed_seconds: continuous.final.elapsed,
    console_errors: errors,
    external_requests: remoteRequests,
  };
  await writeFile(
    path.join(output, "browser-verification.json"),
    JSON.stringify(report, null, 2) + "\n",
  );
  console.log(JSON.stringify(report, null, 2));
} finally {
  await browser.close({ silent: true });
}
