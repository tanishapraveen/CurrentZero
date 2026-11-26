import assert from "node:assert/strict";
import test from "node:test";
import { readFileSync } from "node:fs";
import {
  RECOVERY_CUES,
  RECOVERY_DURATION,
  RECOVERY_START,
  RECOVERY_STILLS,
  recoveryCue,
  recoveryState,
  MAIL_COUNT,
  mailQueue,
} from "../src/recovery.ts";

test("new chapter is contiguous after the frozen opening, with readable cue lengths", () => {
  assert.equal(RECOVERY_START, 105);
  assert.equal(RECOVERY_CUES[0].start, 105);
  assert.equal(RECOVERY_CUES.at(-1)?.end, RECOVERY_DURATION);
  assert.equal(recoveryCue(104.99), -1);
  assert.equal(recoveryCue(168), -1);
  for (const [i, cue] of RECOVERY_CUES.entries()) {
    assert.equal(recoveryCue(cue.start), i);
    assert.equal(recoveryCue(cue.end - 0.01), i);
    assert.equal(recoveryCue(RECOVERY_STILLS[i]), i);
    if (i) assert.equal(cue.start, RECOVERY_CUES[i - 1].end);
    assert.ok(cue.end - cue.start >= 9);
    assert.ok(`${cue.title} ${cue.line}`.split(/\s+/).length <= 25);
  }
});

test("claims are explicitly bound to primary-source passages, not the original pilot flag", () => {
  const base = new URL(
    "../../../shared/content/history_lab/iloveyou_2000/",
    import.meta.url,
  );
  const original = JSON.parse(
    readFileSync(new URL("claims.json", base), "utf8"),
  );
  const extra = JSON.parse(
    readFileSync(new URL("recovery_claims.json", base), "utf8"),
  );
  const claims = [...original.claims, ...extra.claims];
  for (const cue of RECOVERY_CUES)
    for (const id of cue.claims) {
      const claim = claims.find((c) => c.claim_id === id);
      assert.equal(claim?.status, "supported", id);
      assert.ok(
        claim.source_refs.every((r: { locator: string }) =>
          r.locator.includes("p."),
        ),
      );
    }
  for (const id of ["H07", "H08", "H09"])
    assert.equal(
      original.claims.find((c: { claim_id: string }) => c.claim_id === id)
        .pilot_use,
      false,
    );
  assert.match(extra.claims[0].uncertainty, /does not establish restoration/);
  assert.match(extra.claims[1].uncertainty, /No universal recovery date/);
});

test("files are defined before damage, and replacement is never generalized to all files", () => {
  assert.match(RECOVERY_CUES[0].line, /files: things saved/);
  assert.match(RECOVERY_CUES[1].line, /certain/);
  for (let t = 105; t <= 114.8; t += 0.1) {
    assert.equal(recoveryState(t).photoDamage, 0);
    assert.equal(recoveryState(t).musicDamage, 0);
  }
  assert.equal(recoveryState(120).photoDamage, 1);
  assert.equal(recoveryState(120).musicDamage, 1);
  for (let t = 105; t < 168; t += 0.1)
    assert.equal(recoveryState(t).notesDamage, 0);
});

test("camera and state transitions are continuous, finite, bounded, and stop cleanly", () => {
  assert.equal(recoveryState(105).opening, 1);
  assert.equal(recoveryState(105).chapter, 0);
  assert.equal(recoveryState(106.5).opening, 0);
  assert.equal(recoveryState(106.5).chapter, 1);
  let previous = recoveryState(105);
  for (let frame = 6301; frame <= 10080; frame++) {
    const s = recoveryState(frame / 60);
    for (const [key, value] of Object.entries(s)) {
      assert.ok(Number.isFinite(value), key);
      if (!["x", "y", "scale"].includes(key))
        assert.ok(value >= 0 && value <= 1, key);
    }
    assert.ok(Math.abs(s.x - previous.x) < 2.5);
    assert.ok(Math.abs(s.y - previous.y) < 2);
    assert.ok(Math.abs(s.scale - previous.scale) < 0.01);
    previous = s;
  }
  assert.equal(recoveryState(140).disconnect, 1);
  assert.ok(
    recoveryState(168).reinstall < 1,
    "must not imply complete recovery",
  );
});

test("illustrative mail is absent before overload and motion freezes before the disconnected scene", () => {
  for (let i = 0; i < MAIL_COUNT; i++) {
    assert.equal(mailQueue(124, i).opacity, 0);
    assert.deepEqual(mailQueue(136, i), mailQueue(146, i));
    assert.equal(mailQueue(136, i).opacity, 1);
    let previous = mailQueue(126, i);
    for (let frame = 7561; frame < 8160; frame++) {
      const s = mailQueue(frame / 60, i);
      assert.ok(Math.abs(s.x - previous.x) < 12);
      assert.ok(Math.abs(s.y - previous.y) < 8);
      assert.ok(s.opacity >= 0 && s.opacity <= 1);
      previous = s;
    }
  }
  for (const i of [-1, 18, 0.5, NaN]) assert.throws(() => mailQueue(130, i));
  assert.match(
    RECOVERY_CUES[2].description,
    /separate problem from damaged files/,
  );
  assert.match(RECOVERY_CUES[3].line, /temporarily disconnected/);
});

test("recovery wording keeps limited scope and does not invent a universal restoration", () => {
  assert.match(RECOVERY_CUES[4].line, /^Some U.S. military computers/);
  assert.match(RECOVERY_CUES[5].line, /military's response took days/);
  assert.match(RECOVERY_CUES[5].line, /affected differently/);
  assert.doesNotMatch(
    RECOVERY_CUES.map((c) => `${c.title} ${c.line}`).join(" "),
    /all files|all computers|everyone|fully recovered|million|billion|\$/i,
  );
});
