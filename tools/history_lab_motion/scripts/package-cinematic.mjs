import { mkdir, copyFile, writeFile, readFile, stat } from "node:fs/promises";
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import { getVideoMetadata } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { CHAPTERS, CINEMATIC_VERSION } from "../src/cinematic/script.ts";
import { vttTime } from "../src/continuation.ts";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(
  root,
  process.argv.includes("--polish") ? "out/cinematic-r2" : "out/cinematic-r1",
);
const dest = path.join(out, "review");
const sharp = createRequire(import.meta.url)(process.argv[2]);
await mkdir(dest, { recursive: true });
const escape = (s) =>
  s
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const tiles = [];
for (const c of CHAPTERS) {
  const id = String(c.id).padStart(2, "0");
  const source = path.join(out, `stills-${id}.png`);
  await sharp(source)
    .resize(1280, 720)
    .jpeg({ quality: 92 })
    .toFile(path.join(dest, `still-${id}.jpg`));
  const label = Buffer.from(
    `<svg width="480" height="34"><rect width="480" height="34" fill="#071820"/><text x="12" y="23" font-family="Arial" font-size="16" fill="#eee5d0">${c.id}. ${escape(c.title)} · ${c.start}s</text></svg>`,
  );
  tiles.push({
    input: await sharp(source)
      .resize(480, 270)
      .extend({ bottom: 34, background: "#071820" })
      .composite([{ input: label, left: 0, top: 270 }])
      .png()
      .toBuffer(),
    left: ((c.id - 1) % 3) * 480,
    top: Math.floor((c.id - 1) / 3) * 304,
  });
}
await sharp({
  create: { width: 1440, height: 2128, channels: 4, background: "#071820" },
})
  .composite(tiles)
  .png()
  .toFile(path.join(dest, "contact-sheet.png"));
if (process.argv.includes("--design-only")) {
  console.log("Keyframe review sheet ready.");
  process.exit(0);
}
const names = ["iloveyou-cinematic-master.mp4", "iloveyou-cinematic-web.mp4"];
const videos = [];
const hashes = {};
for (const filename of names) {
  const file = path.join(out, filename);
  const m = await getVideoMetadata(file);
  if (
    m.width !== 1920 ||
    m.height !== 1080 ||
    m.fps !== 30 ||
    Math.abs(m.durationInSeconds - 252) > 0.05 ||
    m.audioCodec !== null
  )
    throw new Error("Film metadata changed");
  const bytes = (await stat(file)).size;
  videos.push({
    filename,
    bytes,
    width: m.width,
    height: m.height,
    fps: m.fps,
    duration_seconds: m.durationInSeconds,
    bitrate_bps: (bytes * 8) / m.durationInSeconds,
    video_codec: m.codec,
    audio: false,
  });
  await copyFile(file, path.join(dest, filename));
  hashes[filename] = createHash("sha256")
    .update(await readFile(file))
    .digest("hex");
}
for (const filename of ["index.html", "film.css", "film.mjs"])
  await copyFile(
    path.join(root, "review/cinematic", filename),
    path.join(dest, filename),
  );
if (process.argv.includes("--polish")) {
  const index = path.join(dest, "index.html");
  await writeFile(
    index,
    (await readFile(index, "utf8"))
      .replaceAll("contact-sheet.png", "final-contact-sheet.png")
      .replace(
        "</footer>",
        '<a href="iloveyou-cinematic-web.mp4" download>Download playback copy</a><a href="export-details.html">Export details</a></footer>',
      ),
  );
  await writeFile(
    path.join(dest, "export-details.html"),
    `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ILOVEYOU — export details</title><link rel="stylesheet" href="film.css"><link rel="icon" href="still-01.jpg"><body class="transcript"><header><a href="./">Back to film</a><h1>ILOVEYOU — final review export</h1></header><main><p>252 seconds (4:12). 1920 × 1080. 30 frames per second. H.264 MP4, silent. Film ${CINEMATIC_VERSION}.</p>${videos.map((v) => `<section><h2>${escape(v.filename)}</h2><p>${v.bytes.toLocaleString("en-US")} bytes. Average bitrate ${(v.bitrate_bps / 1000000).toFixed(3)} Mbps.</p><p>SHA-256: <code>${hashes[v.filename].match(/.{1,16}/g).join("<wbr>")}</code></p></section>`).join("")}<p>Status: PENDING_FINAL_HUMAN_APPROVAL. The Web playback results are documented separately. Physical Android playback has not been verified because no device is connected.</p><p>The master uses CRF 19. The practical playback copy uses CRF 22, yuv420p and fast-start metadata. Earlier exports remain preserved.</p></main></body></html>`,
  );
}
const manifest = {
  schema_version: "history-cinematic-review-1.0.0",
  film_version: CINEMATIC_VERSION,
  duration_seconds: 252,
  status: process.argv.includes("--polish")
    ? "PENDING_FINAL_HUMAN_APPROVAL"
    : "OWNER_REVIEW_REQUIRED",
  videos,
  sha256: hashes,
  chapters: CHAPTERS.map((c) => ({
    ...c,
    still_file: `still-${String(c.id).padStart(2, "0")}.jpg`,
  })),
};
await writeFile(
  path.join(dest, "manifest.json"),
  JSON.stringify(manifest, null, 2),
);
const beats = CHAPTERS.flatMap((c) => c.beats);
await writeFile(
  path.join(dest, "captions.vtt"),
  "WEBVTT\n\n" +
    beats
      .map(
        (b, i) =>
          `${i + 1}\n${vttTime(b.at)} --> ${vttTime(b.until)}\n${b.text}\n`,
      )
      .join("\n"),
);
const body = CHAPTERS.map(
  (c) =>
    `<section><h2>${c.id}. ${escape(c.title)} (${vttTime(c.start).slice(3, 8)}–${vttTime(c.end).slice(3, 8)})</h2><p class="description">Visual description: ${escape(c.description)}</p>${c.beats.map((b) => `<p class="script">${escape(b.text).replaceAll("\n", "<br>")}</p><details><summary>${b.kind === "FACT" ? "Historical source" : "Editorial bridge"}</summary><p>${escape(b.claim)}</p></details>`).join("")}</section>`,
).join("");
await writeFile(
  path.join(dest, "transcript.html"),
  `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ILOVEYOU — full transcript</title><link rel="icon" href="still-01.jpg"><link rel="stylesheet" href="film.css"><body class="transcript"><header><a href="./">Back to film</a><h1>ILOVEYOU · 2000</h1><p>Full silent-film transcript and visual descriptions · 4:12</p></header><main>${body}<h2 id="sources">Sources and interpretation</h2><p><a href="https://www.gao.gov/assets/t-aimd-00-181.pdf" rel="noreferrer">GAO testimony, May 18, 2000</a>. Printed page references appear beside each factual line. The attachment had to be opened and allowed to run; receiving the email alone was not enough. The short owner-approved movie line refers to that attachment.</p><p>Map positions, envelope counts, file tiles and buildings are illustrative. NASA recovery reflects the May 2000 report, not proof of permanent loss. This reconstruction contains no runnable malware, real victim data, exact geographic infection routes, or NASA logo.</p><p>Natural Earth map geometry is public domain. This movie reuses the repository's approved local computing artwork.</p></main></body></html>`,
);
await writeFile(
  path.join(out, "package-results.json"),
  JSON.stringify(
    {
      videos,
      hashes,
      scenes: CHAPTERS.length,
      beats: beats.length,
      caption_cues: beats.length,
      contact_sheet: "1440x2128",
    },
    null,
    2,
  ),
);
console.log(
  JSON.stringify({ videos, scenes: CHAPTERS.length, beats: beats.length }),
);
