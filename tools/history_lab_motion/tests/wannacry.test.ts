import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import {
  stateAt,
  documentBounds,
  projectPoint,
  PROOF_SECONDS,
  PROOF_FPS,
  PROOF_BEATS,
  CAPTIONS,
  captionOpacity,
  reducedLayers,
  CONTACT_FRAMES,
  AUDIT_WINDOWS,
  DOCUMENT,
  SCREEN,
} from "../src/wannacry/state.ts";
import {
  LETTERS,
  RECORD_LINES,
  fragmentAt,
} from "../src/wannacry/documentMotion.ts";
const visualSource = () =>
  [
    "Proof.tsx",
    "Hospital.tsx",
    "Objects.tsx",
    "TransformingRecord.tsx",
    "state.ts",
    "documentMotion.ts",
  ]
    .map((f) =>
      readFileSync(new URL(`../src/wannacry/${f}`, import.meta.url), "utf8"),
    )
    .join("\n");

test("35-second proof only, with gapless seven visual beats", () => {
  assert.equal(PROOF_SECONDS * PROOF_FPS, 1050);
  let end = 0;
  for (const beat of PROOF_BEATS) {
    assert.equal(beat.start, end);
    assert.ok(beat.end > beat.start);
    end = beat.end;
  }
  assert.equal(end, 35);
  assert.equal(PROOF_BEATS.length, 7);
  assert.equal(CONTACT_FRAMES.length, 8);
  assert.ok(CONTACT_FRAMES.every((f) => f >= 0 && f < 1050));
  assert.equal(AUDIT_WINDOWS.length, 4);
  assert.equal(
    AUDIT_WINDOWS.reduce((count, [a, b]) => count + b - a + 1, 0),
    774,
  );
});
test("owner caption whitelist is exact, independent of room and readable UI", () => {
  assert.deepEqual(
    CAPTIONS.flatMap((c) => [...c.lines]),
    [
      "MAY 12, 2017",
      "An ordinary morning.",
      "FILES LOCKED.",
      "READABLE.",
      "ENCRYPTED.",
      "The information is still there.",
      "But you can't read it normally.",
      "This is ransomware.",
      "It locks access",
      "and demands payment.",
    ],
  );
  for (const t of [6, 7, 8, 9, 15, 16, 17, 18, 19]) {
    assert.ok(CAPTIONS.every((c) => captionOpacity(t, c.start, c.end) === 0));
  }
  for (let f = 0; f < 1050; f++)
    for (const c of CAPTIONS) {
      const opacity = captionOpacity(f / 30, c.start, c.end);
      assert.ok(opacity >= 0 && opacity <= 1);
    }
  assert.equal(captionOpacity(34.99, 32.95, 35), 1);
});
test("one document is fixed within the monitor, not animated as a foreground overlay", () => {
  assert.ok(DOCUMENT.x >= SCREEN.x && DOCUMENT.y >= SCREEN.y);
  assert.ok(
    DOCUMENT.x + DOCUMENT.width * DOCUMENT.scale < SCREEN.x + SCREEN.width,
  );
  assert.ok(
    DOCUMENT.y + DOCUMENT.height * DOCUMENT.scale < SCREEN.y + SCREEN.height,
  );
  const proof = readFileSync(
    new URL("../src/wannacry/Proof.tsx", import.meta.url),
    "utf8",
  );
  assert.match(proof, /DOCUMENT.x.*DOCUMENT.y.*DOCUMENT.scale/);
  assert.doesNotMatch(
    proof,
    /documentAlpha|documentPosition|position:\s*["']absolute|matrix3d/,
  );
});
test("room is absent only when paper covers the entire viewport, including transition boundaries", () => {
  for (let f = 0; f < 1050; f++) {
    const t = f / 30,
      s = stateAt(t),
      b = documentBounds(t);
    if (!s.roomVisible) {
      assert.ok(
        b.x <= 0 && b.y <= 0 && b.x + b.width >= 1920 && b.y + b.height >= 1080,
        `room hidden before paper filled viewport at ${t}`,
      );
      assert.equal(s.documentVisible, true);
    }
  }
  for (const t of [20, 21, 22, 23, 24, 25, 26, 27, 28, 29])
    assert.equal(stateAt(t).roomVisible, false);
  assert.equal(stateAt(34).roomVisible, true);
  const proof = readFileSync(
    new URL("../src/wannacry/Proof.tsx", import.meta.url),
    "utf8",
  );
  assert.match(proof, /s.roomVisible\s*\?/);
  assert.match(proof, /s.documentVisible\s*\?/);
});
test("locked screen covers the file before unmount; no recovery or stale document", () => {
  assert.equal(stateAt(10).interruption, 0);
  assert.equal(stateAt(10.24).interruption, 1);
  assert.equal(stateAt(32.59).documentVisible, true);
  assert.equal(stateAt(32.6).documentVisible, false);
  assert.equal(stateAt(32.6).takeover, 1);
  assert.equal(stateAt(34).takeover, 1);
  assert.equal(stateAt(34).encrypted, 1);
  assert.ok(stateAt(32.3).takeover > 0 && stateAt(32.3).takeover < 1);
});
test("finite deterministic camera with smooth bounded frame-to-frame travel", () => {
  let before = stateAt(0);
  for (let f = 1; f < 1050; f++) {
    const s = stateAt(f / 30);
    assert.deepEqual(s, stateAt(f / 30));
    for (const value of Object.values(s))
      if (typeof value === "number") assert.ok(Number.isFinite(value));
    assert.ok(Math.abs(s.scale - before.scale) < 0.125);
    // 185 world units over 120 frames with quintic easing: peak < 3 units/frame.
    assert.ok(Math.abs(s.x - before.x) < 3);
    assert.ok(Math.abs(s.y - before.y) < 1.2);
    before = s;
  }
  assert.deepEqual(stateAt(NaN), stateAt(0));
  assert.equal(stateAt(-4).t, 0);
  assert.equal(stateAt(100).t, 35);
  assert.deepEqual(projectPoint(960, 540, 0), { x: 960, y: 540 });
});
test("ordinary activity freezes at interruption, local warning does not black out room", () => {
  assert.ok(stateAt(9).normalTime < stateAt(10).normalTime);
  for (const t of [10, 11, 15, 21, 34]) assert.equal(stateAt(t).normalTime, 10);
  assert.equal(stateAt(0).environmentSaturation, 1);
  assert.equal(stateAt(11).environmentSaturation, 0.63);
  const proof = readFileSync(
    new URL("../src/wannacry/Proof.tsx", import.meta.url),
    "utf8",
  );
  assert.doesNotMatch(proof, /roomDim|linear-gradient|Georgia|TEXT_BAND/);
  assert.match(proof, /#eaf2f6/);
});
test("record has only harmless administrative data and remains legible until transformation", () => {
  assert.deepEqual(
    RECORD_LINES.map((l) => l.text),
    [
      "APPOINTMENT RECORD",
      "DATE",
      "12 MAY 2017",
      "TIME",
      "09:30",
      "DEPARTMENT",
      "RECEPTION",
      "STATUS",
      "SCHEDULED",
    ],
  );
  for (let i = 0; i < LETTERS.length; i++) {
    const s = fragmentAt(23, i),
      letter = LETTERS[i];
    assert.equal(s.x, letter.x);
    assert.equal(s.y, letter.y);
    assert.equal(s.rotation, 0);
    assert.equal(s.textOpacity, 1);
    assert.equal(s.shapeOpacity, 0);
  }
});
test("each original letter becomes a bounded abstract piece, with no readable remnants", () => {
  let changed = 0;
  for (let i = 0; i < LETTERS.length; i++) {
    const mid = fragmentAt(24.6, i),
      end = fragmentAt(28, i);
    assert.deepEqual(end, fragmentAt(28, i));
    assert.equal(end.textOpacity, 0);
    assert.equal(end.shapeOpacity, 1);
    assert.ok(end.x > 70 && end.x < 925);
    assert.ok(end.y > 70 && end.y < 590);
    if (mid.x !== LETTERS[i].x && mid.y !== LETTERS[i].y) changed++;
    for (let f = 690; f <= 800; f++) {
      const s = fragmentAt(f / 30, i);
      for (const n of Object.values(s)) assert.ok(Number.isFinite(n));
      assert.ok(s.textOpacity >= 0 && s.textOpacity <= 1);
      assert.ok(s.shapeOpacity >= 0 && s.shapeOpacity <= 1);
    }
  }
  assert.equal(changed, LETTERS.length);
  assert.throws(() => fragmentAt(25, -1), /Unknown document fragment/);
});
test("reduced motion uses fixed states and gentle fades, never camera interpolation", () => {
  for (const [a, b] of [
    [0.7, 5.9],
    [6.7, 9.9],
    [10.7, 14.9],
    [15.7, 22.9],
    [23.7, 28.9],
    [29.7, 34.9],
  ]) {
    assert.deepEqual(reducedLayers(a), reducedLayers(b));
  }
  assert.deepEqual(reducedLayers(21), [{ sample: 21, opacity: 1 }]);
  assert.deepEqual(reducedLayers(28), [{ sample: 28, opacity: 1 }]);
  assert.deepEqual(reducedLayers(34), [{ sample: 34, opacity: 1 }]);
  for (const t of [6.3, 10.3, 15.3, 23.3, 29.3]) {
    const layers = reducedLayers(t);
    assert.equal(layers.length, 2);
    assert.equal(layers[0].opacity, 1);
    assert.ok(layers[1].opacity > 0 && layers[1].opacity < 1);
  }
  assert.deepEqual(reducedLayers(NaN), reducedLayers(0));
});
test("editable vector-only proof has no people, bitmap plate, provider or wall-clock side effects", () => {
  const source = visualSource();
  assert.doesNotMatch(
    source,
    /fetch\(|https?:\/\/|Math\.random|Date\.now|setInterval|safety_identifier|api[_-]?key/i,
  );
  assert.doesNotMatch(
    source,
    /<Img\b|<image\b|<img\b|hospital-r1|\.png|\.jpe?g|\.webp/,
  );
  assert.doesNotMatch(
    source,
    /actorAt|ACTOR_COLORS|handLift|headTilt|eyeOpen|<Person\b|<Character\b|<Face\b/,
  );
  assert.match(source, /RECEPTION/);
  assert.match(source, /PAYMENT DEMANDED/);
  assert.match(source, /not an encryption algorithm/);
  assert.doesNotMatch(source, /ILLUSTRATIVE RECONSTRUCTION|INSIDE THE FILE/);
});
test("revision has its own output and read-only local review, old proofs not overwritten", () => {
  for (const f of [
    "render-wannacry.mjs",
    "package-wannacry.mjs",
    "audit-wannacry.mjs",
    "verify-wannacry.mjs",
  ]) {
    const src = readFileSync(
      new URL(`../scripts/${f}`, import.meta.url),
      "utf8",
    );
    assert.match(src, /wannacry-r4/);
    assert.doesNotMatch(src, /wannacry-r3/);
  }
  const render = readFileSync(
    new URL("../scripts/render-wannacry.mjs", import.meta.url),
    "utf8",
  );
  assert.match(render, /overwrite: false/);
  assert.match(render, /muted: true/);
});
const content = new URL(
  "../../../shared/content/history_lab/wannacry_2017/",
  import.meta.url,
);
test("all 21 owner narration scenes stay frozen with the approved reachability correction", () => {
  const script = JSON.parse(
    readFileSync(new URL("script.json", content), "utf8"),
  );
  assert.deepEqual(
    script.scenes.map((s: { id: number }) => s.id),
    Array.from({ length: 21 }, (_, i) => i + 1),
  );
  assert.equal(
    createHash("sha256").update(JSON.stringify(script.scenes)).digest("hex"),
    "257e81013ae2fea2866589eb812edf2628e59e8652f58509dd25a7267232c60d",
  );
  assert.match(
    script.scenes[14].narration.join(" "),
    /checking whether it could reach a particular internet address/,
  );
  assert.equal(script.stage, "VISUAL_PROOF_ONLY");
  assert.equal(
    script.approved_corrections[1].screen_text,
    "ONE WEAKNESS. ONE OUTBREAK. A WORLDWIDE WARNING.",
  );
});
test("every claim has a bounded primary-source link and valid storyboard scenes", () => {
  const ledger = JSON.parse(
    readFileSync(new URL("claims.json", content), "utf8"),
  );
  const sources = new Set(ledger.sources.map((s: { id: string }) => s.id));
  assert.equal(ledger.claims.length, 17);
  assert.equal(
    new Set(ledger.claims.map((c: { claim_id: string }) => c.claim_id)).size,
    17,
  );
  for (const c of ledger.claims) {
    assert.ok(c.uncertainty.length > 10);
    assert.ok(c.source_refs.length > 0);
    for (const r of c.source_refs) {
      assert.ok(sources.has(r.source_id));
      assert.ok(r.locator.length > 3);
    }
    assert.ok(c.scenes.length > 0);
    assert.ok(
      c.scenes.every((s: number) => Number.isInteger(s) && s >= 1 && s <= 21),
    );
  }
});
test("rejected raster remains archived and composition remains isolated", () => {
  const plate = readFileSync(new URL("source/hospital-r1.png", content));
  assert.equal(
    createHash("sha256").update(plate).digest("hex"),
    "e07cebbba75f98883ed06750b5940b84ef83da624b18e11b5462923038ad6a0f",
  );
  const entry = readFileSync(
    new URL("../src/wannacry/index.tsx", import.meta.url),
    "utf8",
  );
  assert.doesNotMatch(entry, /ILove|ILOVE|cinematic|narration/);
  assert.equal((entry.match(/<Composition/g) ?? []).length, 2);
  const review = readFileSync(
    new URL("../review/wannacry.html", import.meta.url),
    "utf8",
  );
  assert.doesNotMatch(review, /\bautoplay\b|<iframe|<audio|<form/i);
  assert.match(review, /controls/);
});
