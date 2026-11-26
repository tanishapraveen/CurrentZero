import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import {
  NARRATION,
  visualTimeAt,
  narrationTimeAt,
  narratedChapterAt,
} from "../src/cinematic/narration.ts";
import { CHAPTERS } from "../src/cinematic/script.ts";
import { narrationCues } from "../src/cinematic/captions.ts";
const script = JSON.parse(
  readFileSync(
    new URL("../src/cinematic/narration-script.json", import.meta.url),
    "utf8",
  ),
);
test("caption segmentation preserves every authored word and bounded readable cues", () => {
  const cues = narrationCues();
  assert.equal(
    cues.map((c) => c.text.replaceAll("\n", " ")).join(" "),
    script.scenes.flat().join(" "),
  );
  let end = 0;
  for (const c of cues) {
    assert(c.start >= end);
    assert(c.end > c.start);
    assert(c.text.split("\n").length <= 2);
    assert(c.text.split("\n").every((s) => s.length <= 42));
    end = c.end;
  }
  assert(end <= NARRATION.duration);
});
test("all 48 captions use the owner's exact script, never recognized substitute text", () => {
  assert.deepEqual(
    NARRATION.phrases.map((p) => p.text),
    script.scenes.flat(),
  );
  assert.equal(NARRATION.phrases.length, 48);
  assert.equal(NARRATION.scenes.length, 19);
  assert.equal(
    NARRATION.source_sha256,
    "9b856111595090882fb54611789248e198ccb68cb91370e802a47ee9015dbf18",
  );
});
test("retiming cannot reorder, skip, or strand an approved visual layer", () => {
  let previous = -1;
  for (let f = 0; f <= NARRATION.duration * 30; f++) {
    const t = visualTimeAt(f / 30);
    assert(t >= previous);
    previous = t;
    assert(Math.abs(narrationTimeAt(t) - f / 30) < 1e-6);
  }
  assert.equal(visualTimeAt(-1), 0);
  assert.equal(visualTimeAt(1e5), 252);
  assert.throws(() => visualTimeAt(NaN));
  assert.throws(() => narrationTimeAt(Infinity));
});
test("chapters are contiguous and all measured phrases and words fit them", () => {
  let end = 0;
  for (const s of NARRATION.scenes) {
    assert.equal(s.start, end);
    assert(s.end > s.start);
    end = s.end;
    for (const p of NARRATION.phrases.filter((p) => p.scene === s.id)) {
      assert(p.start >= s.start && p.end < s.end);
      assert(p.confidence >= 0.75);
      assert(
        p.words.every(
          (w) =>
            w.end > w.start &&
            w.start >= p.start - 0.06 &&
            w.end <= p.end + 0.06,
        ),
      );
    }
  }
  assert.equal(end, NARRATION.duration);
  assert.equal(narratedChapterAt(end).id, 19);
});
test("major reveals align to measured speech within 120ms, not proportional guesses", () => {
  for (const [old, scene, phrase] of [
    [29, 3, 1],
    [197.4, 15, 1],
    [200.2, 15, 2],
    [224.2, 17, 2],
    [240.2, 19, 0],
    [242.5, 19, 1],
    [244.8, 19, 2],
    [247.2, 19, 3],
  ]) {
    const p = NARRATION.phrases.filter((p) => p.scene === scene)[phrase];
    assert(Math.abs(narrationTimeAt(old) - (p.start - 0.12)) < 1e-5);
  }
  const hhs = NARRATION.phrases.find((p) => p.scene === 14)!;
  assert(
    Math.abs(
      narrationTimeAt(183.2) -
        (hhs.words.find((w) => w.word === "about")!.start - 0.12),
    ) < 1e-5,
  );
});
test("approved silent script and 252-second authoring baseline stay immutable", () => {
  assert.equal(
    createHash("sha256")
      .update(JSON.stringify(CHAPTERS.map((c) => c.beats.map((b) => b.text))))
      .digest("hex"),
    "c34e41702e85d689e0cd81630c28406cc354b1c779aa7e94c74d1667fcbd3e12",
  );
  assert.equal(CHAPTERS.at(-1)!.end, 252);
  assert.equal(NARRATION.human_listening_audit, false);
});
