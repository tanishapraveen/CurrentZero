import { copyFile, mkdir, readFile, writeFile, stat } from "node:fs/promises";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { getVideoMetadata } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { outputDirectory } from "./output-path.mjs";
import { STORY_COPY } from "../src/copy.ts";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const repository = path.resolve(root, "../..");
const sharpPath = process.argv[2];
if (!sharpPath) throw new Error("Pass the installed local Sharp package path.");
const sharp = createRequire(import.meta.url)(sharpPath);
const output = outputDirectory(root);
const destination = path.join(repository, "frontend/assets/history_lab/spike");
await mkdir(destination, { recursive: true });
const pilot = JSON.parse(
  await readFile(
    path.join(
      repository,
      "shared/content/history_lab/iloveyou_2000/pilot.json",
    ),
    "utf8",
  ),
);
const videoPath = path.join(output, "history-spike-playback.mp4");
const metadata = await getVideoMetadata(videoPath);
if (
  metadata.width !== 1920 ||
  metadata.height !== 1080 ||
  Math.abs(metadata.durationInSeconds - 24) > 0.05 ||
  metadata.fps !== 30 ||
  metadata.audioCodec !== null
)
  throw new Error("Unexpected exported media contract");
if ((await stat(videoPath)).size > 8 * 1024 * 1024)
  throw new Error(
    "Preview MP4 exceeds proposed size target; review before packaging",
  );
await copyFile(videoPath, path.join(destination, "history-spike.mp4"));
const tiles = [];
const cues = [];
for (let i = 0; i < 6; i++) {
  const number = String(i + 1).padStart(2, "0");
  const file = path.join(output, `stills-${number}.png`);
  await sharp(file)
    .resize(1280, 720)
    .jpeg({ quality: 88 })
    .toFile(path.join(destination, `still-${number}.jpg`));
  tiles.push({
    input: await sharp(file).resize(640, 360).png().toBuffer(),
    left: (i % 2) * 640,
    top: Math.floor(i / 2) * 360,
  });
  const shot = pilot.scenes[i];
  cues.push({
    start_ms: shot.start_ms,
    end_ms: shot.end_ms,
    caption: STORY_COPY[i].caption,
    description: STORY_COPY[i].description,
    on_screen_line: STORY_COPY[i].line,
    claim_ids: shot.claim_ids,
    still: `still-${number}.jpg`,
  });
}
await sharp({
  create: { width: 1280, height: 1080, channels: 4, background: "#07141e" },
})
  .composite(tiles)
  .png()
  .toFile(path.join(output, "contact-sheet.png"));
const hashes = {};
for (const name of ["history-spike.mp4", ...cues.map((c) => c.still)])
  hashes[name] = createHash("sha256")
    .update(await readFile(path.join(destination, name)))
    .digest("hex");
const manifest = {
  schema_version: "history-motion-spike-1.0.0",
  status: "owner_review_pending",
  content_revision: "engaging-copy-map-burst-r2",
  duration_ms: 24000,
  fps: 30,
  width: 1920,
  height: 1080,
  audio: false,
  authoring: "remotion-4.0.534",
  source_artwork_revision: "anchor-refinement-2",
  source_sha256: JSON.parse(
    await readFile(path.join(root, "public/source-hashes.json"), "utf8"),
  ),
  export_settings: {
    master: "h264 CRF19",
    playback: "h264 CRF24 slow faststart, no audio",
    fonts: "Windows Arial and Georgia, not redistributed",
    browser: "Chrome 154.0.8037.98",
    deterministic_motion: true,
    cross_host_binary_reproducibility_claimed: false,
  },
  cues,
  sha256: hashes,
  media_metadata: metadata,
  full_incident: false,
  geography_is_infection_data: false,
};
await writeFile(
  path.join(destination, "manifest.json"),
  JSON.stringify(manifest, null, 2) + "\n",
);
console.log(
  JSON.stringify({ metadata, packaged_files: Object.keys(hashes) }, null, 2),
);
