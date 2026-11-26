// Real local Flutter decoder; --platform verifies the main app's History Lab.
import assert from "node:assert/strict";
import { readFile, writeFile } from "node:fs/promises";
import { openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const platform = process.argv.includes("--platform");
const out = path.join(root, "out/narration-r1"),
  url = platform ? "http://127.0.0.1:7390/#/learn" : "http://127.0.0.1:7389/";
const manifest = JSON.parse(
  await readFile(path.join(out, "review/manifest.json"), "utf8"),
);
const report = {
  scope: platform
    ? "Main platform Learn to History Lab, offline API, real bundled video"
    : "isolated Flutter Web real bundled video decoder",
  checks: [],
  errors: [],
  external_requests: [],
  starts_ms: [],
  local_api_requests: [],
  failed_requests: [],
};
const browser = await openBrowser("chrome", {
  browserExecutable:
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  logLevel: "error",
});
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let page;
let phase = "opening Learn";
try {
  page = await browser.newPage({
    context: () => null,
    logLevel: "error",
    indent: false,
    pageIndex: 0,
    onBrowserLog: (l) => {
      if (l.type === "error") report.errors.push(l.text);
    },
    onLog: () => {},
  });
  const client = page._client();
  await client.send("Network.enable");
  const requests = new Map();
  client.on("Network.requestWillBeSent", (e) => {
    requests.set(e.requestId, e.request.url);
    if (new URL(e.request.url).origin === "http://127.0.0.1:8000") {
      report.local_api_requests.push(new URL(e.request.url).pathname);
      return;
    }
    if (
      /^https?:/.test(e.request.url) &&
      new URL(e.request.url).origin !== new URL(url).origin
    )
      report.external_requests.push({ url: e.request.url, phase });
  });
  client.on("Network.loadingFailed", (e) => {
    const request = requests.get(e.requestId);
    if (request)
      report.failed_requests.push({ url: request, error: e.errorText });
  });
  const until = async (fn, label, arg) => {
    const end = Date.now() + 25000;
    while (Date.now() < end) {
      if (await page.evaluate(fn, arg)) return;
      await wait(100);
    }
    throw new Error(`Timeout: ${label}`);
  };
  const click = async (label) => {
    phase = `control: ${label}`;
    await until(
      (text) =>
        [
          ...document.querySelectorAll(
            '[role="button"],[role="switch"],button',
          ),
        ].some(
          (e) =>
            e.getAttribute("aria-label") === text ||
            e.textContent.trim() === text ||
            e.textContent.trim().endsWith("\n" + text),
        ),
      `control ${label}`,
      label,
    );
    await page.evaluate((text) => {
      const e = [
        ...document.querySelectorAll('[role="button"],[role="switch"],button'),
      ].find(
        (e) =>
          e.getAttribute("aria-label") === text ||
          e.textContent.trim() === text ||
          e.textContent.trim().endsWith("\n" + text),
      );
      e.scrollIntoView({ block: "center" });
    }, label);
    // Flutter updates semantics and hit-test geometry on a subsequent frame.
    await wait(250);
    const point = await page.evaluate((text) => {
      const el = [
        ...document.querySelectorAll('[role="button"],[role="switch"],button'),
      ].find(
        (e) =>
          e.getAttribute("aria-label") === text ||
          e.textContent.trim() === text ||
          e.textContent.trim().endsWith("\n" + text),
      );
      if (!el) throw new Error(`Missing control: ${text}`);
      const r = el.getBoundingClientRect();
      return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    }, label);
    for (const type of ["mousePressed", "mouseReleased"])
      await client.send("Input.dispatchMouseEvent", {
        type,
        ...point,
        button: "left",
        clickCount: 1,
      });
    await wait(250);
  };
  const shot = async (name) => {
    const r = await client.send("Page.captureScreenshot", { format: "png" });
    await writeFile(
      path.join(out, platform ? `platform-${name}` : name),
      Buffer.from(r.value.data, "base64"),
    );
  };
  await page.setViewport({ width: 1440, height: 1100, deviceScaleFactor: 1 });
  for (let i = 0; i < (platform ? 1 : 3); i++) {
    await client.send("Network.clearBrowserCache");
    await page.goto({ url, timeout: 30000 });
    await until(
      () => !!document.querySelector("flt-semantics-placeholder"),
      "semantics",
    );
    await page.evaluate(() =>
      document.querySelector("flt-semantics-placeholder").click(),
    );
    if (platform) {
      // Learn is a lazy ListView: offscreen cards do not yet have DOM semantics.
      for (let scroll = 0; scroll < 12; scroll++) {
        if (
          await page.evaluate(() =>
            [...document.querySelectorAll('[role="button"]')].some((e) =>
              e.textContent.trim().endsWith("Open History Lab"),
            ),
          )
        )
          break;
        await client.send("Input.dispatchMouseEvent", {
          type: "mouseWheel",
          x: 1000,
          y: 700,
          deltaX: 0,
          deltaY: 600,
        });
        await wait(300);
      }
      await click("Open History Lab");
      phase = "History Lab library";
      await click("Watch story");
      phase = "film controls";
      assert(
        (await page.evaluate(() => document.body.textContent)).includes(
          "elevenlabs.io",
        ),
      );
      report.checks.push(
        "Learn to History Lab to Watch story, attribution visible, no sign-in required",
      );
    }
    await until(
      () =>
        [...document.querySelectorAll('[role="button"]')].some(
          (e) =>
            e.getAttribute("aria-label") === "Play" ||
            e.textContent.trim() === "Play",
        ),
      "Flutter Play",
    );
    assert.equal(
      await page.evaluate(() => !!document.querySelector("video")),
      false,
    );
    const start = performance.now();
    await click("Play");
    await until(
      () => document.querySelector("video")?.currentTime > 0.1,
      "bundled video",
    );
    report.starts_ms.push(performance.now() - start);
    assert.equal(
      await page.evaluate(() => document.querySelector("video").volume),
      1,
    );
    await click("Pause");
    assert.equal(
      await page.evaluate(() => document.querySelector("video").paused),
      true,
    );
  }
  report.checks.push(
    `${platform ? "one" : "three"} cache-cleared starts; no autoplay; explicit Play with narration; Pause`,
  );
  await click("Sound on");
  await until(() => {
    const v = document.querySelector("video");
    return v.muted || v.volume === 0;
  }, "muted audio");
  await click("Sound off");
  await until(() => {
    const v = document.querySelector("video");
    return !v.muted && v.volume === 1;
  }, "restored audio");
  await click("Captions off");
  await click("Chapters");
  await click("Health and Human Services");
  await until(
    () => document.querySelector("video").currentTime > 177.5,
    "HHS chapter playback",
  );
  await click("Pause");
  await click("Chapters");
  await shot("flutter-narrated-desktop.png");
  report.checks.push(
    "sound toggle and caption control; synchronized HHS-frame screenshot",
  );
  await click("Replay");
  await until(
    () =>
      document.querySelector("video").currentTime > 0 &&
      document.querySelector("video").currentTime < 3,
    "Replay",
  );
  await click("Pause");
  const label = await page.evaluate(() => {
    const e = document.querySelector('[role="switch"]');
    return e.getAttribute("aria-label") || e.textContent.trim();
  });
  await click(label);
  await until(() => !document.querySelector("video"), "mode disposal");
  await wait(300);
  await click("Play");
  await until(
    () => document.querySelector("video")?.currentTime > 0.1,
    "reduced narrated play",
  );
  assert.equal(
    await page.evaluate(() =>
      document
        .querySelector("video")
        .currentSrc.includes("narrated-reduced.mp4"),
    ),
    true,
  );
  await page.evaluate(
    () => (document.querySelector("video").currentTime = 249),
  );
  await until(() => !document.querySelector("video").seeking, "reduced ending");
  await until(() => document.querySelector("video").ended, "reduced ended");
  report.checks.push(
    "mode switch stops old player without autoplay; real reduced-motion audio/video decoder and ending",
  );
  await click("Full transcript and visual descriptions");
  phase = "transcript";
  await wait(400);
  const text = await page.evaluate(() => document.body.textContent);
  for (const c of manifest.chapters) {
    for (const line of c.narration) assert(text.includes(line));
    assert(text.includes(c.description));
  }
  await page.setViewport({ width: 390, height: 844, deviceScaleFactor: 1 });
  await wait(400);
  await shot("flutter-narrated-narrow-transcript.png");
  report.checks.push(
    "48 exact narration lines and 19 visual descriptions; responsive transcript",
  );
  if (platform) {
    phase = "route leave and return";
    await page.setViewport({ width: 1440, height: 1100, deviceScaleFactor: 1 });
    await wait(500);
    assert(await page.evaluate(() => !!document.querySelector("video")));
    report.checks.push(
      "resizing across the app navigation breakpoint preserves the player",
    );
    await click("Full transcript and visual descriptions");
    await click("Replay");
    await until(
      () => document.querySelector("video")?.currentTime > 0.1,
      "playing before leaving",
    );
    await click("Back to History Lab");
    await until(
      () => [...document.querySelectorAll("video")].every((v) => v.paused),
      "hidden route audio paused",
    );
    await page.evaluate(() => history.back());
    await until(
      () => location.hash.includes("iloveyou_2000"),
      "browser back to film",
    );
    await wait(500);
    assert(
      await page.evaluate(() =>
        [...document.querySelectorAll("video")].every((v) => v.paused),
      ),
    );
    report.checks.push(
      "navigating away pauses audio; browser Back does not autoplay",
    );
    await page.goto({
      url: "http://127.0.0.1:7390/?verification=direct#/learn/history/iloveyou_2000",
      timeout: 30000,
    });
    phase = "direct route reload";
    await until(
      () =>
        !!document.querySelector("flt-semantics-placeholder") ||
        [...document.querySelectorAll('[role="button"]')].some(
          (e) => e.textContent.trim() === "Play",
        ),
      "direct-route refresh",
    );
    await page.evaluate(() =>
      document.querySelector("flt-semantics-placeholder")?.click(),
    );
    await click("Play");
    await until(
      () => document.querySelector("video")?.currentTime > 0.1,
      "direct route real playback",
    );
    await click("Pause");
    await shot("history-film-main-app.png");
    report.checks.push("fresh direct film route plays without catalog loading");
    // Main app still attempts its existing localhost account/catalog APIs.
    // Their offline failures must not be confused with film or provider traffic.
    assert(
      report.failed_requests.every(
        (r) =>
          r.url.startsWith("http://127.0.0.1:8000/") ||
          r.error === "net::ERR_ABORTED",
      ),
    );
    report.local_api_offline_console_messages = report.errors.filter((e) =>
      e.includes("net::ERR_CONNECTION_REFUSED"),
    );
    assert.deepEqual(
      report.errors.filter((e) => !e.includes("net::ERR_CONNECTION_REFUSED")),
      [],
    );
  } else assert.deepEqual(report.errors, []);
  assert.deepEqual(report.external_requests, []);
  report.status = "PASS";
} catch (e) {
  report.status = "FAIL";
  report.failure = String(e);
  process.exitCode = 1;
  if (page)
    report.controls = await page.evaluate(() =>
      [...document.querySelectorAll("[role]")].slice(0, 50).map((e) => ({
        role: e.getAttribute("role"),
        label: e.getAttribute("aria-label"),
        text: e.textContent.slice(0, 100),
      })),
    );
} finally {
  await writeFile(
    path.join(
      out,
      platform
        ? "platform-browser-results.json"
        : "flutter-browser-results.json",
    ),
    JSON.stringify(report, null, 2),
  );
  console.log(JSON.stringify(report));
  await browser.close({ silent: true });
}
