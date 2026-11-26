import assert from "node:assert/strict";
import test from "node:test";
// @ts-expect-error Small Node-only helper tested without a declaration shim.
import { outputDirectory } from "../scripts/output-path.mjs";
import path from "node:path";

test("closing requires a separate path and rejects mixed chapter modes", () => {
  const root = path.resolve("motion-test-root");
  for (const args of [
    ["--closing"],
    ["--closing", "--revision=recovery-r1"],
    ["--closing", "--recovery", "--revision=closing-r1"],
    ["--closing", "--connected", "--revision=closing-r1"],
  ])
    assert.throws(() => outputDirectory(root, args));
  assert.equal(
    outputDirectory(root, ["--closing", "--revision=closing-r1"]),
    path.join(root, "out/closing-r1"),
  );
});

test("connected renders cannot reuse or overwrite the earlier spike directories", () => {
  const root = path.resolve("motion-test-root");
  for (const args of [["--connected"], ["--connected", "--revision=r2"]])
    assert.throws(
      () => outputDirectory(root, args),
      /separate connected revision/,
    );
  assert.equal(
    outputDirectory(root, ["--connected", "--revision=connected-r1"]),
    path.join(root, "out", "connected-r1"),
  );
});

test("revision folders preserve earlier output and reject path escapes", () => {
  const root = path.resolve("motion-test-root");
  assert.equal(outputDirectory(root, []), path.join(root, "out"));
  assert.equal(
    outputDirectory(root, ["--revision=r2"]),
    path.join(root, "out", "r2"),
  );
  for (const value of ["../old", "C:/other", "", "a/b", "x".repeat(41)])
    assert.throws(
      () => outputDirectory(root, [`--revision=${value}`]),
      /Invalid/,
    );
});

test("recovery renders cannot overwrite either approved earlier chapter", () => {
  const root = path.resolve("motion-test-root");
  for (const args of [
    ["--recovery"],
    ["--recovery", "--revision=connected-r1"],
    ["--recovery", "--connected", "--revision=recovery-r1"],
  ])
    assert.throws(() => outputDirectory(root, args));
  assert.equal(
    outputDirectory(root, ["--recovery", "--revision=recovery-r1"]),
    path.join(root, "out/recovery-r1"),
  );
});
