import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import {
  CHAPTERS,
  CINEMATIC_DURATION,
  REQUIRED_KEYFRAMES,
  chapterAt,
} from "../src/cinematic/script.ts";
import {
  cameraAt,
  contactAt,
  executionAt,
  fileAt,
  frozenWorldTime,
  mapAt,
  modernAt,
  windowAt,
  computerAt,
  journeyAt,
  contactNodeAt,
  nasaFileAt,
  deviceMorphAt,
  finalBlackAt,
} from "../src/cinematic/state.ts";

test("all 43 owner-script beats remain frozen after direct attachment comparison", () => {
  // Each beat was checked against the owner attachment on 2026-10-10.
  // This fingerprint is public film copy only; never credential material.
  const copy = CHAPTERS.map((c) => c.beats.map((b) => b.text));
  assert.equal(copy.flat().length, 43);
  assert.equal(
    createHash("sha256").update(JSON.stringify(copy)).digest("hex"),
    "c34e41702e85d689e0cd81630c28406cc354b1c779aa7e94c74d1667fcbd3e12",
  );
});

test("contact reveal becomes nodes then outgoing paths in causal order", () => {
  assert.equal(contactNodeAt(133, 0).present, 0);
  assert.equal(contactNodeAt(136, 0).present, 1);
  assert.equal(contactNodeAt(136, 11).present, 0);
  assert.equal(contactNodeAt(139, 0).release, 0);
  assert.equal(contactNodeAt(144, 0).release, 1);
  assert.equal(contactNodeAt(144, 0).send, 0);
  assert.ok(contactNodeAt(148, 0).send > 0.8);
});
test("NASA shows initial healthy state, damage, limited restoration, then an actual return", () => {
  for (let i = 0; i < 15; i++) assert.equal(nasaFileAt(192, i).damage, 0);
  assert.equal(nasaFileAt(196, 0).damage, 1);
  assert.equal(nasaFileAt(196, 1).damage, 0);
  assert.equal(nasaFileAt(196, 0).restore, 0);
  assert.equal(nasaFileAt(200, 0).restore, 1);
  assert.equal(nasaFileAt(202, 3).restore, 0);
  assert.equal(nasaFileAt(202, 3).unavailable, true);
  assert.equal(nasaFileAt(208, 0).return, 0);
  assert.equal(nasaFileAt(214, 0).return, 1);
  assert.equal(nasaFileAt(214, 3).return, 0);
});
test("file foreground cannot persist across computer recovery or trust", () => {
  for (let f = 148 * 30; f < 156 * 30; f++) assert.equal(computerAt(f / 30), 0);
  assert.equal(computerAt(213), 1);
  for (let f = 215 * 30; f < 229 * 30; f++) {
    assert.equal(journeyAt(f / 30), 0);
    assert.equal(fileAt(f / 30), 0);
    assert.equal(computerAt(f / 30), 1);
  }
  const source = readFileSync(
    new URL("../src/cinematic/CinematicFilm.tsx", import.meta.url),
    "utf8",
  );
  assert.doesNotMatch(source, /function Archive|<Archive/);
});
test("device evolution keeps a single message layer and ends on deliberate black", () => {
  assert.equal(deviceMorphAt(229), 0);
  assert.ok(deviceMorphAt(231) > 0.4 && deviceMorphAt(231) < 0.7);
  assert.equal(deviceMorphAt(233), 1);
  assert.equal(deviceMorphAt(242), 0);
  assert.equal(finalBlackAt(251.5), 0);
  assert.equal(finalBlackAt(251.99), 1);
  assert.equal(computerAt(248), 0);
  const source = readFileSync(
    new URL("../src/cinematic/Journey.tsx", import.meta.url),
    "utf8",
  );
  assert.doesNotMatch(source, /Math\.random|Date\.now|setInterval|fetch\(/);
  assert.match(source, /SAME communication window/);
});

test("owner timing stays contiguous at 252 seconds and every beat has a readable hold", () => {
  assert.equal(CINEMATIC_DURATION, 252);
  assert.deepEqual(
    CHAPTERS.map((c) => c.start),
    [
      0, 8, 22, 36, 49, 65, 81, 97, 107, 120, 134, 149, 163, 178, 192, 203, 216,
      229, 240,
    ],
  );
  assert.equal(CHAPTERS.at(-1)?.end, 252);
  for (const [i, c] of CHAPTERS.entries()) {
    if (i) assert.equal(c.start, CHAPTERS[i - 1].end);
    assert.equal(chapterAt(c.still).id, c.id);
    assert.ok(
      c.beats.some((b) => c.still >= b.at && c.still < b.until),
      `still ${c.id} must include script`,
    );
    for (const [n, b] of c.beats.entries()) {
      assert.ok(b.at >= c.start && b.until <= c.end);
      assert.ok(b.until - b.at >= 1.5);
      assert.ok(
        b.text.trim().split(/\s+/).length / (b.until - b.at - 0.6) < 4,
        `${c.id}: reading pace`,
      );
      if (n) assert.ok(b.at >= c.beats[n - 1].until);
    }
  }
});
test("sensitive owner copy and numbers are not paraphrased or globally generalized", () => {
  assert.equal(
    CHAPTERS[3].beats[0].text,
    "Once it was opened,\nthe worm began to act.",
  );
  assert.equal(
    CHAPTERS[13].beats[1].text,
    "about 3 million malicious messages.",
  );
  assert.equal(
    CHAPTERS[14].beats[0].text,
    "At NASA,\nat least 1,000 files were damaged.",
  );
  assert.equal(CHAPTERS[14].beats[2].text, "Others were not.");
  assert.equal(CHAPTERS[16].beats[2].text, "trust.");
  assert.equal(CHAPTERS[18].beats.at(-1)?.text, "Cyber History Lab");
  assert.doesNotMatch(
    CHAPTERS.flatMap((c) => c.beats.map((b) => b.text)).join(" "),
    /\$|billion|million computers|every file|all files|everyone/i,
  );
});
test("every line has an explicit fact locator or editorial boundary and new facts have a source ledger", () => {
  for (const c of CHAPTERS)
    for (const b of c.beats) {
      assert.ok(["FACT", "EDITORIAL BRIDGE"].includes(b.kind));
      assert.ok(b.claim.length > 20);
      if (b.kind === "FACT") assert.match(b.claim, /GAO-181 pp?\./);
    }
  const ledger = JSON.parse(
    readFileSync(
      new URL(
        "../../../shared/content/history_lab/iloveyou_2000/cinematic_claims.json",
        import.meta.url,
      ),
      "utf8",
    ),
  );
  assert.equal(
    ledger.source.url,
    "https://www.gao.gov/assets/t-aimd-00-181.pdf",
  );
  assert.equal(
    ledger.claims.find((c: { id: string }) => c.id === "C-HHS").scope,
    "HHS only",
  );
  assert.match(
    ledger.claims.find((c: { id: string }) => c.id === "C-NASA").claim,
    /No permanent-loss/,
  );
  assert.match(CHAPTERS[6].description, /not exact routes or totals/);
  assert.match(CHAPTERS[14].description, /not measured recovery proportions/);
});
test("receiving mail does not execute it; attachment pulse starts only in the opened scene", () => {
  for (let t = 0; t <= 36; t += 0.1) assert.equal(executionAt(t), 0);
  assert.ok(executionAt(40) > 0.99);
  assert.equal(executionAt(49), 0);
  assert.equal(executionAt(121), 0);
  assert.match(
    CHAPTERS[3].description,
    /Merely receiving or reading the email does not/,
  );
  assert.match(CHAPTERS[5].description, /not automatic infections/);
});
test("camera and layer transitions remain finite and bounded at both 30 and 60 fps", () => {
  for (const fps of [30, 60]) {
    let prior = cameraAt(0);
    for (let f = 0; f <= 252 * fps; f++) {
      const t = f / fps,
        c = cameraAt(t);
      for (const n of Object.values(c)) assert.ok(Number.isFinite(n));
      assert.ok(c.scale >= 0.27 && c.scale <= 1.32);
      assert.ok(Math.abs(c.x - prior.x) < 8 && Math.abs(c.y - prior.y) < 8);
      assert.ok(Math.abs(c.scale - prior.scale) < 0.02);
      for (const fn of [contactAt, executionAt, fileAt, mapAt, modernAt])
        assert.ok(fn(t) >= 0 && fn(t) <= 1);
      prior = c;
    }
  }
});
test("world pause freezes activity, dive has no early explanatory copy, and modern bridge returns to original", () => {
  assert.equal(frozenWorldTime(97), frozenWorldTime(106.9));
  assert.deepEqual(cameraAt(98), cameraAt(106));
  assert.equal(CHAPTERS[8].beats[0].at, 115);
  assert.equal(mapAt(106), 1);
  assert.equal(mapAt(114), 0);
  assert.equal(modernAt(228), 0);
  assert.equal(modernAt(235), 1);
  assert.equal(modernAt(242), 0);
  assert.equal(windowAt(0, 1, 5), 0);
  assert.equal(windowAt(5, 1, 5), 0);
});
test("review exports cover required scenes and preserve descriptions for reduced motion", () => {
  assert.deepEqual(REQUIRED_KEYFRAMES, [2, 3, 6, 7, 8, 11, 14, 15, 17, 19]);
  for (const id of REQUIRED_KEYFRAMES)
    assert.ok(CHAPTERS[id - 1].description.length > 50);
  const film = readFileSync(
    new URL("../src/cinematic/CinematicFilm.tsx", import.meta.url),
    "utf8",
  );
  assert.doesNotMatch(
    film,
    /CaptionPanel|setInterval|setTimeout|Math\.random|Date\.now|fetch\(/,
  );
  assert.match(film, /useCurrentFrame/);
  assert.match(film, /MapHandoff/);
});
