import assert from "node:assert/strict";
import { writeFile } from "node:fs/promises";
import { openBrowser } from "@remotion/renderer";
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
  const until = async (fn) => {
    for (let i = 0; i < 100; i++) {
      if (await page.evaluate(fn)) return;
      await new Promise((r) => setTimeout(r, 100));
    }
    throw new Error("Control state did not settle");
  };
  await page.goto({
    url: process.argv.includes("--polish")
      ? "http://127.0.0.1:7386/"
      : "http://127.0.0.1:7385/",
    timeout: 30000,
  });
  await until(
    () =>
      document.body.dataset.ready === "true" &&
      document.querySelector("video").readyState >= 2,
  );
  await page.evaluate(() => document.querySelector("#play").focus());
  for (const type of ["keyDown", "keyUp"])
    await page._client().send("Input.dispatchKeyEvent", {
      type,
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
  await page.evaluate(() => {
    document.querySelector("video").currentTime = 160;
    document.querySelector("#replay").click();
  });
  await until(() => {
    const v = document.querySelector("video");
    return !v.paused && v.currentTime > 0.1 && v.currentTime < 5;
  });
  await page.evaluate(() => document.querySelector("#play").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  await page.evaluate(() => document.querySelector("#reduced").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("#previous").disabled),
    true,
  );
  await page.evaluate(() => document.querySelector("#next").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    "2 of 19",
  );
  await page.evaluate(() => document.querySelector("#previous").click());
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    "1 of 19",
  );
  await page.evaluate(() => {
    document.querySelector("#next").click();
    document.querySelector("#replay").click();
  });
  assert.equal(
    await page.evaluate(() => document.querySelector("#position").textContent),
    "1 of 19",
  );
  assert.equal(
    await page.evaluate(() => document.querySelector("video").paused),
    true,
  );
  const result = {
    status: "PASS",
    checks: [
      "Tab traversal reaches Replay with a visible focus outline",
      "Replay restarts motion from an arbitrary position",
      "Play/Pause actually pauses",
      "Previous/Next traverse still scenes and respect the first boundary",
      "Replay in reduced motion returns to scene one without playing video",
    ],
  };
  await writeFile(
    process.argv.includes("--polish")
      ? "out/cinematic-r2/control-results.json"
      : "out/cinematic-r1/control-results.json",
    JSON.stringify(result, null, 2),
  );
  console.log(JSON.stringify(result));
} finally {
  await browser.close({ silent: true });
}
