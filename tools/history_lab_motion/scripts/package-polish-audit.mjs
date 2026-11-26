import { readFile, readdir, mkdir, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import { POLISH_KEYFRAMES, CHAPTERS } from "../src/cinematic/script.ts";
const sharp = createRequire(import.meta.url)(process.argv[2]);
const out = "out/cinematic-r2";
await mkdir(`${out}/review`, { recursive: true });
const label = (text, width = 480) =>
  Buffer.from(
    `<svg width="${width}" height="30"><rect width="100%" height="100%" fill="#071820"/><text x="10" y="22" fill="#f0eadc" font-family="Arial" font-size="16">${text.replaceAll("&", "&amp;").replaceAll("<", "&lt;")}</text></svg>`,
  );
async function tile(file, text, w = 480) {
  return sharp(file)
    .resize(w, Math.round((w * 9) / 16))
    .extend({ bottom: 30, background: "#071820" })
    .composite([
      { input: label(text, w), top: Math.round((w * 9) / 16), left: 0 },
    ])
    .png()
    .toBuffer();
}
const tiles = [];
for (const [i, [title, t]] of POLISH_KEYFRAMES.entries())
  tiles.push({
    input: await tile(
      `${out}/keyframes-${String(i + 1).padStart(2, "0")}.png`,
      `${t}s - ${title}`,
    ),
    left: (i % 3) * 480,
    top: Math.floor(i / 3) * 300,
  });
await sharp({
  create: {
    width: 1440,
    height: Math.ceil(tiles.length / 3) * 300,
    channels: 4,
    background: "#071820",
  },
})
  .composite(tiles)
  .png()
  .toFile(`${out}/review/final-contact-sheet.png`);
if (process.argv.includes("--keyframes-only")) process.exit(0);
const audit = JSON.parse(await readFile(`${out}/audit.json`, "utf8"));
const files = (await readdir(`${out}/audit`))
  .filter((f) => f.endsWith(".jpeg") || f.endsWith(".jpg"))
  .sort();
if (files.length !== audit.frames.length)
  throw Error("Audit frame count mismatch");
const byFrame = new Map(audit.frames.map((f, i) => [f, files[i]]));
const index = [];
for (const [i, t] of audit.times.entries()) {
  const frames = Array.from(
    { length: 31 },
    (_, n) => Math.round(t * 30) + n - 15,
  ).filter((f) => byFrame.has(f));
  const strips = [];
  for (const [j, f] of frames.entries())
    strips.push({
      input: await tile(
        `${out}/audit/${byFrame.get(f)}`,
        `${f} / ${(f / 30).toFixed(3)}s`,
        320,
      ),
      left: (j % 5) * 320,
      top: Math.floor(j / 5) * 210,
    });
  const name = `audit-${String(i + 1).padStart(2, "0")}.png`;
  await sharp({
    create: {
      width: 1600,
      height: Math.ceil(frames.length / 5) * 210,
      channels: 4,
      background: "#071820",
    },
  })
    .composite(strips)
    .png()
    .toFile(`${out}/${name}`);
  index.push({
    time: t,
    file: name,
    frame_count: frames.length,
    chapter_boundary: CHAPTERS.some((c) => c.start === t),
  });
}
await writeFile(`${out}/audit-index.json`, JSON.stringify(index, null, 2));
console.log(
  JSON.stringify({
    keyframes: tiles.length,
    audit_windows: index.length,
    unique_frames: files.length,
  }),
);
