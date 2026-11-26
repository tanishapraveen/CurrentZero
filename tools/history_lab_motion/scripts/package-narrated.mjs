import { mkdir, copyFile, readFile, writeFile, stat } from "node:fs/promises";
import { createRequire } from "node:module";
import { createHash } from "node:crypto";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { getVideoMetadata } from "@remotion/renderer";
import { NARRATION, narrationTimeAt } from "../src/cinematic/narration.ts";
import { narrationCues } from "../src/cinematic/captions.ts";
import { vttTime } from "../src/continuation.ts";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/narration-r1"),
  dest = path.join(out, "review");
const sharp = createRequire(import.meta.url)(process.argv[2]);
const escape = (s) =>
  s
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
await mkdir(dest, { recursive: true });
const tiles = [];
for (const c of NARRATION.scenes) {
  const id = String(c.id).padStart(2, "0"),
    source = path.join(out, `still-${id}.png`);
  await sharp(source)
    .resize(1280, 720)
    .jpeg({ quality: 92 })
    .toFile(path.join(dest, `still-${id}.jpg`));
  tiles.push({
    input: await sharp(source)
      .resize(480, 270)
      .extend({ bottom: 34, background: "#071820" })
      .composite([
        {
          input: Buffer.from(
            `<svg width="480" height="34"><rect width="480" height="34" fill="#071820"/><text x="10" y="23" font-family="Arial" font-size="16" fill="#eee">${c.id}. ${escape(c.title)} · ${c.start}s</text></svg>`,
          ),
          left: 0,
          top: 270,
        },
      ])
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
for (const name of ["index.html", "film.mjs"])
  await copyFile(
    path.join(root, "review/narrated", name),
    path.join(dest, name),
  );
await copyFile(
  path.join(root, "review/cinematic/film.css"),
  path.join(dest, "film.css"),
);
const cues = narrationCues();
await writeFile(
  path.join(dest, "captions.vtt"),
  "WEBVTT\n\n" +
    cues
      .map(
        (c, i) =>
          `${i + 1}\n${vttTime(c.start)} --> ${vttTime(c.end)}\n${c.text}\n`,
      )
      .join("\n"),
);
const scenes = NARRATION.scenes.map((c) => ({
  ...c,
  still_file: `still-${String(c.id).padStart(2, "0")}.jpg`,
  beats: c.beats.map((b) => ({
    ...b,
    at: narrationTimeAt(b.at),
    until: narrationTimeAt(b.until),
  })),
  narration: NARRATION.phrases
    .filter((p) => p.scene === c.id)
    .map((p) => p.text),
}));
const videos = [];
if (!process.argv.includes("--design-only")) {
  for (const filename of [
    "iloveyou-narrated-master.mp4",
    "iloveyou-narrated-web.mp4",
    "iloveyou-narrated-reduced.mp4",
  ]) {
    const file = path.join(out, filename),
      m = await getVideoMetadata(file),
      bytes = (await stat(file)).size;
    if (
      m.width !== 1920 ||
      m.height !== 1080 ||
      m.fps !== 30 ||
      Math.abs(m.durationInSeconds - NARRATION.duration) > 0.08 ||
      !m.audioCodec
    )
      throw new Error(`Invalid media ${filename}`);
    const hash = createHash("sha256")
      .update(await readFile(file))
      .digest("hex");
    await copyFile(file, path.join(dest, filename));
    videos.push({ filename, bytes, sha256: hash, metadata: m });
  }
}
const manifest = {
  schema_version: "history-narrated-review-1.0.0",
  film_version: NARRATION.version,
  duration_seconds: NARRATION.duration,
  status: "NARRATED_REVIEW_ONLY_NOT_RELEASED",
  chapters: scenes,
  captions: cues,
  videos,
};
await writeFile(
  path.join(dest, "manifest.json"),
  JSON.stringify(manifest, null, 2),
);
const page = (title, body) =>
  `<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${title}</title><link rel="stylesheet" href="film.css"><link rel="icon" href="still-01.jpg"><body class="transcript"><header><a href="./">Back to film</a><h1>${title}</h1></header><main>${body}</main></body></html>`;
await writeFile(
  path.join(dest, "transcript.html"),
  page(
    "ILOVEYOU · narrated transcript",
    scenes
      .map(
        (c) =>
          `<section><h2>${c.id}. ${escape(c.title)}</h2><h3>Narration</h3>${c.narration.map((t) => `<p class="script">${escape(t)}</p>`).join("")}<h3>Important visual context</h3><p>${escape(c.description)}</p><details><summary>On-screen text and sources</summary>${c.beats.map((b) => `<p>${escape(b.text)}</p><p>${escape(b.claim)}</p>`).join("")}</details></section>`,
      )
      .join("") +
      `<h2>Historical scope</h2><p>The attachment had to be opened and allowed to run; receiving the email alone was not enough. Map locations, message quantities and file tiles are illustrative. The HHS count refers only to that institution. NASA recovery describes the May 2000 report, not proof of permanent loss.</p><p><a href="https://www.gao.gov/assets/t-aimd-00-181.pdf">GAO testimony, May 18, 2000</a></p>`,
  ),
);
await writeFile(
  path.join(dest, "production.html"),
  page(
    "Narration production record",
    `<p>Owner-selected voice: Max — Elearning and Documentary. Eleven v4, generated by the owner through ElevenLabs on October 10, 2026. Exact library voice ID and plan rights have not yet been independently verified. Filename hints sp100/s50/sb75 are retained as provenance, not proof of active v4 speed settings.</p><p>Owner-supplied source: MP3, 44.1 kHz, mono, approximately 128 kbps. Working WAVs do not restore information lost in the source MP3. No new synthesis, cloning, external upload, music or sound effects.</p><p>48 owner-authored lines. Offline constrained grammar supplies phrase and word timing; it does not author caption text or constitute a human pronunciation/delivery audit. Visual reveal anchors have a 120 ms fade lead. Full narration listening approval remains with the owner.</p><p>Mastered narration: ${escape(NARRATION.mastering.result.output_i)} LUFS integrated, ${escape(NARRATION.mastering.result.output_tp)} dBTP measured by the loudness filter. The original speaking rate is unchanged; deliberate quiet intervals were added. Runtime: ${NARRATION.duration} seconds.</p><p>Local review only. Usage rights, physical Android playback and final narrated owner acceptance remain pending. No second incident was started. Competition scope: two incidents total.</p>${videos.map((v) => `<section><h2>${v.filename}</h2><p>${v.bytes.toLocaleString("en-US")} bytes. H.264 + AAC.</p><p>SHA-256: ${v.sha256.match(/.{1,16}/g).join("<wbr>")}</p></section>`).join("")}`,
  ),
);
await writeFile(
  path.join(out, "package-results.json"),
  JSON.stringify(
    { chapters: 19, narration_lines: 48, caption_cues: cues.length, videos },
    null,
    2,
  ),
);
console.log(
  JSON.stringify({
    chapters: 19,
    narration_lines: 48,
    captions: cues.length,
    videos: videos.length,
  }),
);
if (process.argv.includes("--bundle-flutter")) {
  if (videos.length !== 3)
    throw new Error("Complete reviewed media required for bundling");
  const assets = path.join(root, "../../frontend/assets/history_lab/narrated");
  await mkdir(assets, { recursive: true });
  for (const name of [
    "iloveyou-narrated-web.mp4",
    "iloveyou-narrated-reduced.mp4",
    "manifest.json",
    "captions.vtt",
  ])
    await copyFile(path.join(dest, name), path.join(assets, name));
  console.log(
    "Bundled review media copied; not a distribution-rights approval.",
  );
}
