import assert from "node:assert/strict";
import { readFile, writeFile, mkdir, copyFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { CHAPTERS } from "../src/cinematic/script.ts";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = path.join(root, "out/narration-r1");
const ffmpeg = path.join(
  root,
  "node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe",
);
const run = (args) => {
  const r = spawnSync(ffmpeg, ["-hide_banner", ...args], {
    encoding: "utf8",
    maxBuffer: 4e6,
  });
  if (r.status !== 0) throw new Error(r.stderr);
  return r.stderr;
};
const script = JSON.parse(
  await readFile(
    path.join(root, "src/cinematic/narration-script.json"),
    "utf8",
  ),
);
const alignment = JSON.parse(
  (await readFile(path.join(out, "alignment-candidates.json"), "utf8")).replace(
    /^\uFEFF/,
    "",
  ),
);
const normalize = (text) =>
  text
    .replaceAll("ILOVEYOU", "I love you")
    .replaceAll("2000", "two thousand")
    .replaceAll("U.S.", "U S")
    .replaceAll("QR", "Q R")
    .replace(/[^a-zA-Z0-9' ]/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .toLowerCase();
const lines = script.scenes.flat();
assert.equal(lines.length, 48);
assert.equal(alignment.phrases.length, lines.length);
for (let i = 0; i < lines.length; i++) {
  const p = alignment.phrases[i];
  assert.equal(normalize(p.text), normalize(lines[i]), `Unmatched phrase ${i}`);
  assert(p.confidence >= 0.75, `Low-confidence phrase ${i}`);
  assert(
    p.end > p.start && (i === 0 || p.start >= alignment.phrases[i - 1].end),
  );
}
const decoded = path.join(out, "audio/source/decoded.wav");
run([
  "-loglevel",
  "warning",
  "-y",
  "-i",
  path.join(out, "audio/source/max-owner-selected.mp3"),
  "-ar",
  "44100",
  "-ac",
  "1",
  "-c:a",
  "pcm_s16le",
  decoded,
]);
const wav = await readFile(decoded);
let chunk = 12,
  pcm;
while (chunk + 8 <= wav.length) {
  const n = wav.readUInt32LE(chunk + 4);
  if (wav.toString("ascii", chunk, chunk + 4) === "data") {
    pcm = wav.subarray(chunk + 8, chunk + 8 + n);
    break;
  }
  chunk += 8 + n + (n % 2);
}
assert(pcm);
const rate = 44100,
  duration = pcm.length / 2 / rate;
const round = (v) => Math.round(v * 1e6) / 1e6;
// Cut only in the existing inter-phrase gaps, at a nearby low-amplitude sample.
const cuts = [0];
for (let i = 1; i < lines.length; i++) {
  const lo = Math.ceil(alignment.phrases[i - 1].end * rate),
    hi = Math.floor(alignment.phrases[i].start * rate);
  const mid = Math.floor((lo + hi) / 2);
  let best = mid,
    amp = Infinity;
  for (let k = Math.max(lo, mid - 220); k <= Math.min(hi, mid + 220); k++) {
    const value = Math.abs(pcm.readInt16LE(k * 2));
    if (value < amp) {
      amp = value;
      best = k;
    }
  }
  assert(amp < 1000, `No quiet edit boundary at phrase ${i}`);
  cuts.push(best);
}
cuts.push(pcm.length / 2);
let cursor = 0,
  lineIndex = 0;
const chunks = [],
  scenes = [],
  phrases = [],
  anchors = [];
const silence = (seconds) => {
  const count = Math.round(seconds * rate);
  if (count > 0) {
    chunks.push(Buffer.alloc(count * 2));
    cursor += count / rate;
  }
};
const anchor = (old, time) => anchors.push({ old, time: round(time) });
const extraAfter = {
  6: 0.5,
  35: 0.65,
  36: 0.8,
  41: 0.45,
  43: 0.45,
  44: 0.45,
  45: 0.55,
  46: 0.35,
};
for (let s = 0; s < 19; s++) {
  const base = CHAPTERS[s],
    start = cursor,
    first = lineIndex,
    local = [];
  anchor(base.start, start);
  silence(s === 0 ? 0.5 : 0.35);
  for (const text of script.scenes[s]) {
    const p = alignment.phrases[lineIndex],
      begin = cursor;
    const cutStart = cuts[lineIndex] / rate,
      cutEnd = cuts[lineIndex + 1] / rate;
    chunks.push(pcm.subarray(cuts[lineIndex] * 2, cuts[lineIndex + 1] * 2));
    cursor += cutEnd - cutStart;
    const row = {
      scene: s + 1,
      text,
      start: round(begin + p.start - cutStart),
      end: round(begin + p.end - cutStart),
      confidence: p.confidence,
      words: p.words.map((w) => ({
        word: w.word,
        start: round(begin + w.start - cutStart),
        end: round(begin + w.end - cutStart),
      })),
    };
    phrases.push(row);
    local.push(row);
    silence(extraAfter[lineIndex] ?? 0);
    lineIndex++;
  }
  const minimum = [7, 8, 16, 18].includes(s)
    ? base.end - base.start
    : (base.end - base.start) * 0.88;
  const needed = Math.max(minimum, cursor - start + 1.0);
  silence(needed - (cursor - start));
  // Whole-second chapter boundaries simplify accessible chapter navigation.
  silence(Math.ceil(cursor) - cursor);
  const end = cursor;
  const at = (i) => local[i].start;
  const word = (i, needle) => {
    const list = local[i].words,
      parts = needle.split(" ");
    const index = list.findIndex((_, k) =>
      parts.every((p, j) => list[k + j]?.word.toLowerCase() === p),
    );
    assert(index >= 0, `Missing word anchor ${needle}`);
    return list[index].start;
  };
  let times;
  switch (s + 1) {
    case 1:
      times = [at(0), word(0, "one email")];
      break;
    case 2:
      times = [at(0), at(1)];
      break;
    case 3:
      times = [at(0), at(1)];
      break;
    case 4:
      times = [at(0), at(1)];
      break;
    case 5:
      times = [at(0), word(0, "send copies")];
      break;
    case 6:
    case 7:
    case 11:
    case 12:
    case 16:
      times = [at(0), at(1)];
      break;
    case 8:
      times = [at(0)];
      break;
    case 9:
      times = [word(0, "back to the inbox")];
      break;
    case 10:
      times = [at(0), at(1)];
      break;
    case 13:
      times = [at(0), at(1)];
      break;
    case 14:
      times = [at(0), word(0, "about three million"), at(1)];
      break;
    case 15:
    case 17:
      times = [at(0), at(1), at(2)];
      break;
    case 18:
      times = [at(0), at(2), at(3)];
      break;
    case 19:
      times = [at(0), at(1), at(2), at(3), local[4].end + 0.5];
      break;
  }
  // Show the existing approved words as their narration begins. The 0.12-second
  // lead permits a gentle text fade rather than a hard cut on the consonant.
  base.beats.forEach((beat, i) =>
    anchor(beat.at, Math.max(start + 0.02, times[i] - 0.12)),
  );
  scenes.push({
    ...base,
    start: round(start),
    end: round(end),
    firstPhrase: first,
    phraseCount: local.length,
  });
}
anchor(252, cursor);
for (let i = 1; i < anchors.length; i++) {
  assert(
    anchors[i].time > anchors[i - 1].time &&
      anchors[i].old > anchors[i - 1].old,
    `Non-monotone retiming at ${i}`,
  );
}
const data = Buffer.concat(chunks),
  header = Buffer.alloc(44);
header.write("RIFF");
header.writeUInt32LE(36 + data.length, 4);
header.write("WAVEfmt ", 8);
header.writeUInt32LE(16, 16);
header.writeUInt16LE(1, 20);
header.writeUInt16LE(1, 22);
header.writeUInt32LE(rate, 24);
header.writeUInt32LE(rate * 2, 28);
header.writeUInt16LE(2, 32);
header.writeUInt16LE(16, 34);
header.write("data", 36);
header.writeUInt32LE(data.length, 40);
const assembled = path.join(out, "audio/assembled.wav");
await writeFile(assembled, Buffer.concat([header, data]));
const measured = run([
  "-i",
  assembled,
  "-af",
  "loudnorm=I=-16:TP=-1:LRA=11:print_format=json",
  "-f",
  "null",
  "-",
]);
const loudness = JSON.parse(measured.match(/\{\s*"input_i"[\s\S]*?\}/)[0]);
const mastered = path.join(out, "audio/mastered.wav");
const filter = `loudnorm=I=-16:TP=-1:LRA=11:measured_I=${loudness.input_i}:measured_TP=${loudness.input_tp}:measured_LRA=${loudness.input_lra}:measured_thresh=${loudness.input_thresh}:offset=${loudness.target_offset}:linear=true:print_format=json`;
const masterLog = run([
  "-y",
  "-i",
  assembled,
  "-af",
  filter,
  "-ar",
  "44100",
  "-c:a",
  "pcm_s16le",
  mastered,
]);
const masterResult = JSON.parse(masterLog.match(/\{\s*"input_i"[\s\S]*?\}/)[0]);
await mkdir(path.join(root, "public/narration"), { recursive: true });
await copyFile(mastered, path.join(root, "public/narration/max-mastered.wav"));
const sourceHash = createHash("sha256")
  .update(await readFile(path.join(out, "audio/source/max-owner-selected.mp3")))
  .digest("hex");
const result = {
  version: "iloveyou-narrated-1.0.0",
  script_version: script.version,
  source_sha256: sourceHash,
  source_duration: duration,
  duration: round(cursor),
  fps: 30,
  alignment_method: alignment.method,
  alignment_engine: alignment.engine,
  human_listening_audit: false,
  scenes,
  phrases,
  anchors,
  mastering: {
    target_lufs: -16,
    target_dbtp: -1,
    measured: loudness,
    result: masterResult,
  },
};
await writeFile(
  path.join(root, "src/cinematic/narration-timing.json"),
  JSON.stringify(result, null, 2) + "\n",
);
console.log(
  JSON.stringify({
    phrases: phrases.length,
    scenes: scenes.length,
    duration: cursor,
    sourceHash,
    mastering: masterResult,
  }),
);
