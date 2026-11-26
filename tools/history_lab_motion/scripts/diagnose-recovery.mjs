// Read-only, bounded playback diagnostic in a fresh browser profile.
import { openBrowser } from "@remotion/renderer";
import { writeFile } from "node:fs/promises";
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
    onBrowserLog: () => {},
    onLog: () => {},
  });
  await page.goto({ url: "http://127.0.0.1:7383/", timeout: 30000 });
  await wait(1500);
  const snapshots = [];
  for (const start of [120, 0]) {
    await page.evaluate((time) => {
      const video = document.querySelector("video");
      video.currentTime = time;
      return video.play();
    }, start);
    await wait(8000);
    snapshots.push(
      await page.evaluate(() => {
        const v = document.querySelector("video"),
          q = v.getVideoPlaybackQuality();
        v.pause();
        return {
          currentTime: v.currentTime,
          duration: v.duration,
          ended: v.ended,
          error: v.error?.code ?? null,
          readyState: v.readyState,
          networkState: v.networkState,
          visibility: document.visibilityState,
          total: q.totalVideoFrames,
          dropped: q.droppedVideoFrames,
          playbackRate: v.playbackRate,
          buffered: Array.from({ length: v.buffered.length }, (_, i) => [
            v.buffered.start(i),
            v.buffered.end(i),
          ]),
        };
      }),
    );
  }
  await writeFile(
    "out/recovery-r1/playback-diagnostic.json",
    JSON.stringify(snapshots, null, 2),
  );
  console.log(JSON.stringify(snapshots, null, 2));
} finally {
  await browser.close({ silent: true });
}
