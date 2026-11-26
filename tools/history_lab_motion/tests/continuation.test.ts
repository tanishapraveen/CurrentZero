import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import {
  CONNECTED_DURATION,
  CONTINUATION,
  continuationCue,
  delivery,
  MAIL_ROUTES,
  mechanismState,
  vttTime,
} from "../src/continuation.ts";

test("caption timestamps preserve fractional boundaries and reject invalid input", () => {
  assert.equal(vttTime(0), "00:00:00.000");
  assert.equal(vttTime(3.5), "00:00:03.500");
  assert.equal(vttTime(19.5), "00:00:19.500");
  assert.equal(vttTime(105), "00:01:45.000");
  assert.equal(vttTime(3600), "01:00:00.000");
  for (const invalid of [-1, NaN, Infinity])
    assert.throws(() => vttTime(invalid));
});

test("connected chapter follows the unchanged opening with no cue gaps", () => {
  assert.equal(CONTINUATION[0].start, 24);
  assert.equal(CONTINUATION.at(-1)?.end, CONNECTED_DURATION);
  assert.equal(continuationCue(23.99), -1);
  assert.equal(continuationCue(105), -1);
  for (const [i, cue] of CONTINUATION.entries()) {
    assert.equal(continuationCue(cue.start), i);
    assert.equal(continuationCue(cue.end - 0.01), i);
    if (i) assert.equal(cue.start, CONTINUATION[i - 1].end);
    assert.ok(cue.end - cue.start >= 6);
    assert.ok(`${cue.title} ${cue.line}`.split(/\s+/).length <= 26);
  }
});

test("every historical claim is supported; held claims never enter continuation", () => {
  const ledger = JSON.parse(
    readFileSync(
      new URL(
        "../../../shared/content/history_lab/iloveyou_2000/claims.json",
        import.meta.url,
      ),
      "utf8",
    ),
  );
  for (const cue of CONTINUATION) {
    for (const id of cue.claims) {
      const claim = ledger.claims.find(
        (c: { claim_id: string }) => c.claim_id === id,
      );
      assert.equal(claim?.status, "supported", id);
      assert.ok(claim.source_refs.length);
    }
  }
  // New chapter bindings do not falsely relabel these as original spike claims.
  assert.equal(
    ledger.claims.find((c: { claim_id: string }) => c.claim_id === "H04")
      .pilot_use,
    false,
  );
});

test("attachment is defined before program and contacts before outgoing copies", () => {
  assert.match(CONTINUATION[1].line, /file sent with an email/);
  assert.match(CONTINUATION[2].line, /instructions a computer could follow/);
  assert.match(CONTINUATION[4].line, /people whose email addresses are saved/);
  assert.ok(CONTINUATION[4].end < MAIL_ROUTES[0].delay);
  assert.match(CONTINUATION[3].line, /receiving.*did not start/);
  assert.match(CONTINUATION[6].line, /had to be run/);
  assert.match(
    CONTINUATION[5].description,
    /illustrative, not historical counts/,
  );
});

test("one continuous file pose carries the attachment into the computer", () => {
  assert.equal(mechanismState(31).fileX, 502);
  assert.equal(mechanismState(31).fileY, 680);
  assert.equal(mechanismState(46).fileX, 760);
  assert.equal(mechanismState(53).fileX, 380);
  for (let frame = 1441; frame < 6300; frame++) {
    const a = mechanismState((frame - 1) / 60),
      b = mechanismState(frame / 60);
    assert.ok(Math.abs(a.fileX - b.fileX) < 6);
    assert.ok(Math.abs(a.fileY - b.fileY) < 6);
    assert.ok(Math.abs(a.fileScale - b.fileScale) < 0.025);
    for (const value of Object.values(b)) assert.ok(Number.isFinite(value));
  }
});

test("arrival does not activate a program, contacts or outgoing mail", () => {
  for (let t = 24; t <= 53; t += 0.1) {
    assert.equal(mechanismState(t).running, 0);
    assert.equal(mechanismState(t).contacts, 0);
    for (const route of MAIL_ROUTES) {
      assert.equal(delivery(t, route.delay).progress, 0);
      assert.equal(delivery(t, route.delay).arrived, false);
    }
  }
  assert.equal(mechanismState(58).running, 1);
  assert.equal(mechanismState(68).bookOpen, 1);
});

test("mail follows bounded distinct routes and comes to rest in receiving inboxes", () => {
  assert.equal(new Set(MAIL_ROUTES.map((r) => r.delay)).size, 3);
  for (const route of MAIL_ROUTES) {
    let previous = 0;
    for (let t = route.delay - 1; t < route.delay + 4; t += 1 / 60) {
      const state = delivery(t, route.delay);
      assert.ok(state.progress >= previous && state.progress <= 1);
      assert.ok(state.opacity >= 0 && state.opacity <= 1);
      previous = state.progress;
    }
    assert.deepEqual(delivery(87, route.delay), {
      progress: 1,
      arrived: true,
      opacity: 0,
    });
  }
  assert.equal(mechanismState(95).recipientZoom, 1);
  assert.equal(mechanismState(103).recipientZoom, 0);
});
