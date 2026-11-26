import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import {
  CLOSING_CUES,
  CLOSING_DURATION,
  CLOSING_START,
  CLOSING_STILLS,
  CLOSING_BOUNDARIES,
  closingCue,
  closingState,
} from "../src/closing.ts";

test("closing cues append exactly 72 seconds with readable holds and still correspondence", () => {
  assert.equal(CLOSING_START, 168);
  assert.equal(CLOSING_DURATION, 240);
  assert.equal(CLOSING_CUES[0].start, 168);
  assert.equal(CLOSING_CUES.at(-1)?.end, 240);
  assert.equal(closingCue(167.99), -1);
  assert.equal(closingCue(240), -1);
  for (const [i, c] of CLOSING_CUES.entries()) {
    if (i) assert.equal(c.start, CLOSING_CUES[i - 1].end);
    assert.ok(c.end - c.start >= 8);
    assert.equal(closingCue(c.start), i);
    assert.equal(closingCue(c.end - 0.001), i);
    assert.equal(closingCue(CLOSING_STILLS[i]), i);
    assert.ok((c.title + " " + c.line).split(/\s+/).length <= 32);
  }
  assert.ok(CLOSING_BOUNDARIES.includes(167.9667));
  assert.ok(CLOSING_BOUNDARIES.includes(239.9667));
});
test("source bindings admit only supported claims and preserve held material", () => {
  const base = new URL(
    "../../../shared/content/history_lab/iloveyou_2000/",
    import.meta.url,
  );
  const original = JSON.parse(
    readFileSync(new URL("claims.json", base), "utf8"),
  );
  const extra = JSON.parse(
    readFileSync(new URL("closing_claims.json", base), "utf8"),
  );
  const claims = [...original.claims, ...extra.claims];
  for (const c of CLOSING_CUES)
    for (const id of c.claims) {
      const claim = claims.find((x) => x.claim_id === id);
      assert.equal(claim?.status, "supported", id);
      assert.ok(
        claim.source_refs.every((r: { locator: string }) =>
          r.locator.includes("p."),
        ),
      );
    }
  for (const id of ["H11", "H13"])
    assert.equal(
      original.claims.find((c: { claim_id: string }) => c.claim_id === id)
        .pilot_use,
      false,
    );
  for (const id of ["H12", "H14", "H15"])
    assert.equal(
      original.claims.find((c: { claim_id: string }) => c.claim_id === id)
        .status,
      "held",
    );
});
test("cost uncertainty is dated, explains estimate, and adds no invented total", () => {
  assert.match(CLOSING_CUES[1].line, /estimate is a best guess/);
  assert.match(CLOSING_CUES[2].line, /May 2000/);
  assert.match(CLOSING_CUES[2].description, /no later estimates exist/);
  assert.doesNotMatch(
    CLOSING_CUES.map((c) => c.title + " " + c.line).join(" "),
    /\$|billion|million|everyone was|all files restored/i,
  );
});
test("recap preserves execution condition and recommendations are not outcomes", () => {
  assert.match(CLOSING_CUES[3].line, /opened and allowed to run/);
  assert.match(CLOSING_CUES[3].description, /receiving the email alone is not/);
  assert.match(CLOSING_CUES[5].line, /GAO urged/);
  assert.match(
    CLOSING_CUES[5].description,
    /not a claim that every agency adopted/,
  );
  assert.match(CLOSING_CUES[6].description, /without a quiz or forced choice/);
});
test("frame-derived fades are bounded continuous and end on a settled frame", () => {
  assert.equal(closingState(168).desk, 0);
  let prior = closingState(168);
  for (let frame = 10081; frame <= 14400; frame++) {
    const s = closingState(frame / 60);
    for (const [key, value] of Object.entries(s)) {
      assert.ok(Number.isFinite(value) && value >= 0 && value <= 1, key);
      assert.ok(Math.abs(value - prior[key as keyof typeof prior]) < 0.02, key);
    }
    prior = s;
  }
  assert.deepEqual(closingState(232), closingState(239.9667));
  assert.equal(closingState(205).network, 0);
  assert.equal(closingState(215).plan, 0);
  assert.equal(closingState(223).end, 0);
});
