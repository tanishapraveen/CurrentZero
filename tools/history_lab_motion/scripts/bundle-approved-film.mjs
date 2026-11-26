// Local packaging only: no rendering, synthesis, upload, or network access.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { copyFile, mkdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "../../..",
);
const review = path.join(
  root,
  "tools/history_lab_motion/out/narration-r1/review",
);
const dest = path.join(root, "frontend/assets/history_lab/narrated");
const closure = JSON.parse(
  await readFile(
    path.join(root, "docs/history_lab/ILOVEYOU_NARRATION_CLOSURE.json"),
    "utf8",
  ),
);
const check = process.argv.includes("--check");
const digest = (bytes) => createHash("sha256").update(bytes).digest("hex");
const title = "ILOVEYOU · 2000 | elevenlabs.io";
await mkdir(dest, { recursive: true });
const manifest = JSON.parse(
  await readFile(path.join(review, "manifest.json"), "utf8"),
);
assert.equal(manifest.film_version, closure.film_version);
assert.equal(manifest.duration_seconds, 251);
assert.equal(manifest.chapters.length, 19);
assert.equal(manifest.captions.length, 58);
const runtimeVideos = closure.exports.filter(
  (v) => !v.file.endsWith("master.mp4"),
);
assert.equal(runtimeVideos.length, 2);
// Validate every source before copying anything into the application.
for (const v of runtimeVideos) {
  const bytes = await readFile(path.join(root, v.file));
  assert.equal(bytes.length, v.bytes);
  assert.equal(
    digest(bytes),
    v.sha256,
    `Approved film changed: ${path.basename(v.file)}`,
  );
}
const productManifest = {
  ...manifest,
  status: "OWNER_APPROVED_LOCAL_NONCOMMERCIAL_INTEGRATION",
  publication_title: title,
  generation_plan_owner_reported: "Free",
  commercial_use_cleared: false,
  videos: manifest.videos.filter((v) => !v.filename.endsWith("master.mp4")),
};
const textFiles = [
  [
    "manifest.json",
    Buffer.from(JSON.stringify(productManifest, null, 2) + "\n"),
  ],
  ["captions.vtt", await readFile(path.join(review, "captions.vtt"))],
  ["poster.jpg", await readFile(path.join(review, "still-02.jpg"))],
];
for (const v of runtimeVideos) {
  const target = path.join(dest, path.basename(v.file));
  if (check) assert.equal(digest(await readFile(target)), v.sha256);
  else await copyFile(path.join(root, v.file), target);
}
for (const [name, bytes] of textFiles) {
  if (check)
    assert.deepEqual(await readFile(path.join(dest, name)), bytes, name);
  else await writeFile(path.join(dest, name), bytes);
}
console.log(
  JSON.stringify({
    status: "PASS",
    mode: check ? "check" : "bundle",
    videos: 2,
    seconds: 251,
    title,
    commercial_use_cleared: false,
  }),
);
