import assert from "node:assert/strict";
import test from "node:test";
import {
  camera,
  CLUSTERS,
  MAP_EMAILS,
  mapEmailState,
  DURATION,
  KEY_TIMES,
  ramp,
  RECIPIENTS,
  sceneState,
  smooth,
  zoom,
} from "../src/motion.ts";
import { copyIndex, SHOT_STARTS, STORY_COPY } from "../src/copy.ts";

test("spike is 24 seconds with six ordered within-bounds review frames", () => {
  assert.equal(DURATION, 24);
  assert.equal(KEY_TIMES.length, 6);
  assert.deepEqual(
    [...KEY_TIMES].sort((a, b) => a - b),
    KEY_TIMES,
  );
  assert.ok(KEY_TIMES.every((t) => t >= 0 && t < DURATION));
});
test("reveal is bounded and smooth at both ends, with perceptual zoom", () => {
  assert.equal(smooth(-1), 0);
  assert.equal(smooth(2), 1);
  assert.equal(ramp(0, 1, 2), 0);
  assert.equal(ramp(3, 1, 2), 1);
  assert.ok(Math.abs(zoom(1, 9, 0.5) - 3) < 1e-10);
  assert.ok(smooth(0.001) < 0.00001);
});
test("one persistent original among ten staggered recipients; clusters deterministic", () => {
  const original = RECIPIENTS.filter((r) => r.primary);
  assert.equal(original.length, 1);
  assert.equal(original[0].x, 0);
  assert.equal(original[0].y, 0);
  assert.equal(new Set(RECIPIENTS.map((r) => r.delay)).size, 10);
  assert.equal(CLUSTERS.length, 68);
  assert.ok(
    CLUSTERS.every((c) => Number.isFinite(c.x) && Number.isFinite(c.y)),
  );
});
test("camera and fades stay finite/continuous through every boundary at 60fps", () => {
  for (let frame = 1; frame < 1440; frame++) {
    const current = camera(frame / 60);
    const previous = camera((frame - 1) / 60);
    assert.ok(current.scale > 0 && current.scale < 3);
    assert.ok(Math.abs(Math.log(current.scale / previous.scale)) < 0.04);
    assert.ok(Math.abs(current.y - previous.y) < 10);
    for (const value of Object.values(sceneState(frame / 60)))
      assert.ok(Number.isFinite(value));
  }
});
test("global pause contains no recipient-location overlay and returns to same inbox", () => {
  assert.equal(sceneState(17).networkOpacity, 0);
  assert.equal(sceneState(17).mapOpacity, 1);
  assert.equal(sceneState(17).titleOpacity, 1);
  assert.equal(sceneState(23.8).mapOpacity, 0);
  assert.equal(sceneState(23.8).networkOpacity, 1);
  assert.equal(camera(23.8).x, -68);
  assert.equal(camera(23.8).y, -116);
  assert.ok(
    MAP_EMAILS.every((email) => mapEmailState(17, email.delay).opacity === 0),
  );
});

test("map emails build from a few to many, then clear before the quiet question", () => {
  const visible = (t: number) =>
    MAP_EMAILS.filter((email) => mapEmailState(t, email.delay).opacity > 0.5)
      .length;
  assert.equal(visible(12), 0);
  assert.ok(visible(12.8) > 0 && visible(12.8) < 8);
  assert.ok(visible(13.6) > visible(12.8));
  assert.equal(visible(14.7), 48);
  assert.equal(visible(15.5), 0);
  assert.equal(visible(23), 0);
  for (const email of MAP_EMAILS) {
    assert.ok(email.x > 200 && email.x < 1700);
    assert.ok(email.y >= 200 && email.y < 700);
    assert.ok(!("country" in email) && !("latitude" in email));
    for (let frame = 720; frame <= 960; frame++) {
      const state = mapEmailState(frame / 60, email.delay);
      assert.ok(state.opacity >= 0 && state.opacity <= 1);
      assert.ok(state.scale >= 0.6 && state.scale <= 1.06);
      assert.ok(state.y >= 0 && state.y <= 16);
    }
  }
});

test("short readable copy has exact shared timing and preserves the execution caveat", () => {
  assert.equal(STORY_COPY.length, 6);
  for (const [index, start] of SHOT_STARTS.entries()) {
    assert.equal(copyIndex(start), index);
    if (index) assert.equal(copyIndex(start - 0.01), index - 1);
    const words =
      `${STORY_COPY[index].caption} ${STORY_COPY[index].line}`.split(/\s+/);
    assert.ok(words.length <= 20, `Caption ${index} is too dense`);
  }
  assert.match(STORY_COPY[1].description, /Opening and running/);
  assert.match(STORY_COPY[1].description, /receiving the email was not enough/);
  assert.match(
    STORY_COPY[3].description,
    /not exact places, numbers or the order/,
  );
});
