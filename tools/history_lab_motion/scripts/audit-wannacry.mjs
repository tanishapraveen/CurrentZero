import { readFile, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";

if (!process.argv[2])
  throw new Error("Pass the existing local Sharp package path");
const sharp = createRequire(import.meta.url)(process.argv[2]);
const out = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "../out/wannacry-r4",
);
const audit = JSON.parse(
  await readFile(path.join(out, "audit-result.json"), "utf8"),
);
const sheets = [];
for (let start = 0; start < audit.frames.length; start += 30) {
  const frames = audit.frames.slice(start, start + 30);
  const tiles = [];
  for (const [i, frame] of frames.entries()) {
    const label = Buffer.from(
      `<svg width="320" height="24"><rect width="320" height="24" fill="#092932"/><text x="8" y="18" fill="white" font-family="Arial" font-size="14">Frame ${frame} / ${(frame / 30).toFixed(3)}s</text></svg>`,
    );
    tiles.push({
      input: await sharp(
        path.join(out, "audit", `${String(frame).padStart(4, "0")}.png`),
      )
        .resize(320, 180)
        .extend({ bottom: 24, background: "#092932" })
        .composite([{ input: label, left: 0, top: 180 }])
        .png()
        .toBuffer(),
      left: (i % 5) * 320,
      top: Math.floor(i / 5) * 204,
    });
  }
  const file = `audit-sheet-${String(sheets.length + 1).padStart(2, "0")}.png`;
  await sharp({
    create: {
      width: 1600,
      height: Math.ceil(frames.length / 5) * 204,
      channels: 4,
      background: "#092932",
    },
  })
    .composite(tiles)
    .png()
    .toFile(path.join(out, file));
  sheets.push({ file, frames });
}
await writeFile(
  path.join(out, "audit-sheets.json"),
  JSON.stringify({ sheets, frames: audit.frames.length }, null, 2),
);
console.log(
  JSON.stringify({ sheets: sheets.length, frames: audit.frames.length }),
);
