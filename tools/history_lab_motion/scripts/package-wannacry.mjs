import { mkdir, copyFile, writeFile, readFile, stat } from "node:fs/promises";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  PROOF_BEATS,
  PROOF_SECONDS,
  CONTACT_FRAMES,
  CONTACT_LABELS,
} from "../src/wannacry/state.ts";
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
if (!process.argv[2])
  throw new Error("Pass the existing local Sharp package path");
const sharp = createRequire(import.meta.url)(process.argv[2]);
const out = path.join(root, "out/wannacry-r4");
const review = path.join(out, "review");
await mkdir(review, { recursive: true });
for (const [src, dst] of [
  ["wannacry.html", "index.html"],
  ["wannacry.css", "review.css"],
  ["wannacry.mjs", "review.js"],
])
  await copyFile(path.join(root, "review", src), path.join(review, dst));
for (const name of ["wannacry-proof.mp4", "wannacry-proof-reduced.mp4"])
  await copyFile(path.join(out, name), path.join(review, name));
for (const name of ["roboto-regular.ttf", "roboto-bold.ttf"])
  await copyFile(
    path.join(out, "public/wannacry", name),
    path.join(review, name),
  );
await copyFile(
  path.join(out, "stills/0060.png"),
  path.join(review, "poster.png"),
);
const files = [];
for (const file of ["wannacry-proof.mp4", "wannacry-proof-reduced.mp4"]) {
  const data = await readFile(path.join(review, file));
  files.push({
    file,
    bytes: data.length,
    sha256: createHash("sha256").update(data).digest("hex"),
  });
}
await writeFile(
  path.join(review, "manifest.json"),
  JSON.stringify(
    {
      version: "wannacry-proof-4.0.0",
      stage: "PENDING_OWNER_VISUAL_REVIEW",
      duration: PROOF_SECONDS,
      fps: 30,
      width: 1920,
      height: 1080,
      audio: false,
      beats: PROOF_BEATS,
      files,
    },
    null,
    2,
  ),
);
const tiles = [];
for (const [i, frame] of CONTACT_FRAMES.entries())
  tiles.push({
    input: await sharp(
      path.join(out, "stills", `${String(frame).padStart(4, "0")}.png`),
    )
      .resize(640, 360)
      .extend({ bottom: 36, background: "#edf4f8" })
      .composite([
        {
          input: Buffer.from(
            `<svg width="640" height="36"><text x="14" y="25" font-family="Arial" font-size="19" fill="#16394f">${i + 1}. ${CONTACT_LABELS[i]} — ${(frame / 30).toFixed(1)}s</text></svg>`,
          ),
          left: 0,
          top: 360,
        },
      ])
      .png()
      .toBuffer(),
    left: (i % 2) * 640,
    top: Math.floor(i / 2) * 396,
  });
await sharp({
  create: { width: 1280, height: 1584, channels: 4, background: "#edf4f8" },
})
  .composite(tiles)
  .png()
  .toFile(path.join(out, "contact-sheet.png"));
console.log(
  JSON.stringify({
    files,
    review,
    manifest_bytes: (await stat(path.join(review, "manifest.json"))).size,
  }),
);
