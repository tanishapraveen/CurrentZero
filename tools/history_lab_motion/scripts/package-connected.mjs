import { copyFile, mkdir, readFile, writeFile, stat } from "node:fs/promises";
import { createHash } from "node:crypto";
import { createRequire } from "node:module";
import { getVideoMetadata } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  CONTINUATION,
  CONNECTED_DURATION,
  vttTime,
} from "../src/continuation.ts";
import { SHOT_STARTS, STORY_COPY } from "../src/copy.ts";
import { RECOVERY_CUES, RECOVERY_DURATION } from "../src/recovery.ts";
import { CLOSING_CUES, CLOSING_DURATION } from "../src/closing.ts";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const closing = process.argv.includes("--closing");
const recovery = process.argv.includes("--recovery") || closing;
const duration = closing
  ? CLOSING_DURATION
  : recovery
    ? RECOVERY_DURATION
    : CONNECTED_DURATION;
const output = path.join(
  root,
  closing
    ? "out/closing-r1"
    : recovery
      ? "out/recovery-r1"
      : "out/connected-r1",
);
const destination = path.join(output, "review");
const sharpPath = process.argv[2];
if (!sharpPath) throw new Error("Pass the existing local Sharp installation.");
const sharp = createRequire(import.meta.url)(sharpPath);
const useMaster = process.argv.includes("--master");
const video = path.join(
  output,
  useMaster ? "history-spike.mp4" : "history-spike-playback.mp4",
);
const metadata = await getVideoMetadata(video);
if (
  metadata.width !== 1920 ||
  metadata.height !== 1080 ||
  metadata.fps !== 30 ||
  Math.abs(metadata.durationInSeconds - duration) > 0.05 ||
  metadata.audioCodec !== null
)
  throw new Error(
    "Connected movie metadata does not match its bounded contract.",
  );
if (
  (await stat(video)).size >
  (closing ? 50 : recovery ? 40 : 28) * 1024 * 1024
)
  throw new Error("Connected movie exceeds review transfer budget.");
await mkdir(destination, { recursive: true });
await copyFile(video, path.join(destination, "story.mp4"));
const firstClaims = [["H01"], ["H05"], ["H06"], ["H02"], [], []];
const cues = [
  ...STORY_COPY.map((copy, i) => ({
    start: SHOT_STARTS[i],
    end: SHOT_STARTS[i + 1] ?? 24,
    title: copy.caption,
    line: copy.line,
    description:
      i === 5
        ? "We return through the same computer into its inbox. The next scene examines the message and its attached file."
        : copy.description,
    claims: firstClaims[i],
  })),
  ...CONTINUATION.map((cue, i) => ({
    ...cue,
    description:
      recovery && i === 7
        ? "The view returns to the original computer, linking the spreading mechanism to the following chapter about file damage and disrupted communication."
        : cue.description,
  })),
  ...(recovery
    ? RECOVERY_CUES.map((cue, i) => ({
        ...cue,
        description:
          closing && i === 5
            ? cue.description.replace(
                " The film has not yet reached its cost and closing chapters.",
                " The following chapter considers the wider cost and lessons.",
              )
            : cue.description,
      }))
    : []),
  ...(closing ? CLOSING_CUES.map((cue) => ({ ...cue })) : []),
];
const tiles = [];
for (const [i, cue] of cues.entries()) {
  const name = `still-${String(i + 1).padStart(2, "0")}.jpg`;
  const source = path.join(
    recovery && i < 14
      ? path.join(root, "out/connected-r1")
      : closing && i < 20
        ? path.join(root, "out/recovery-r1")
        : output,
    `stills-${String(closing && i >= 20 ? i - 19 : recovery && i >= 14 ? i - 13 : i + 1).padStart(2, "0")}.png`,
  );
  await sharp(source)
    .resize(1280, 720)
    .jpeg({ quality: 88 })
    .toFile(path.join(destination, name));
  cue.still = name;
  tiles.push({
    input: await sharp(source).resize(480, 270).png().toBuffer(),
    left: (i % 2) * 480,
    top: Math.floor(i / 2) * 270,
  });
}
await sharp({
  create: {
    width: 960,
    height: Math.ceil(cues.length / 2) * 270,
    channels: 4,
    background: "#07141e",
  },
})
  .composite(tiles)
  .png()
  .toFile(path.join(output, "contact-sheet.png"));
const sha256 = {};
for (const name of ["story.mp4", ...cues.map((c) => c.still)])
  sha256[name] = createHash("sha256")
    .update(await readFile(path.join(destination, name)))
    .digest("hex");
const manifest = {
  schema_version: closing
    ? "history-connected-review-1.2.0"
    : recovery
      ? "history-connected-review-1.1.0"
      : "history-connected-review-1.0.0",
  content_revision: closing
    ? "full-story-closing-r1"
    : recovery
      ? "damage-and-recovery-r1"
      : "message-attachment-spread-r1",
  review_start: closing ? 168 : recovery ? 105 : 24,
  status: "owner_review_pending",
  duration_seconds: duration,
  full_incident: closing,
  final_copy_approved: false,
  audio: false,
  product_integrated: false,
  playback_source: useMaster ? "complete-crf19-master" : "optimized-crf24-copy",
  opening_revision: "engaging-copy-map-burst-r2",
  claim_ledger: "shared/content/history_lab/iloveyou_2000/claims.json",
  additional_chapter_claims: ["H03", "H04", "H05", "H06", "H07", "H08"],
  ...(recovery
    ? {
        recovery_claim_ledger:
          "shared/content/history_lab/iloveyou_2000/recovery_claims.json",
        recovery_chapter_claims: ["H07", "H08", "H09", "R01", "R02"],
      }
    : {}),
  source_sha256: JSON.parse(
    await readFile(path.join(root, "public/source-hashes.json"), "utf8"),
  ),
  ...(closing
    ? {
        closing_claim_ledger:
          "shared/content/history_lab/iloveyou_2000/closing_claims.json",
        closing_chapter_claims: [
          "H03",
          "H05",
          "H11",
          "H13",
          "C01",
          "C02",
          "C03",
        ],
      }
    : {}),
  cues,
  sha256,
  media_metadata: metadata,
};
await writeFile(
  path.join(destination, "manifest.json"),
  JSON.stringify(manifest, null, 2) + "\n",
);
await writeFile(
  path.join(destination, "captions.vtt"),
  "WEBVTT\n\n" +
    cues
      .map(
        (c) =>
          `${vttTime(c.start)} --> ${vttTime(c.end)}\n${c.title}\n${c.line}\n`,
      )
      .join("\n"),
);
for (const file of ["index.html", "review.css", "review.mjs"])
  await copyFile(path.join(root, "review", file), path.join(destination, file));
console.log(
  JSON.stringify({
    duration_seconds: metadata.durationInSeconds,
    bytes: (await stat(video)).size,
    cues: cues.length,
    review: destination,
  }),
);
