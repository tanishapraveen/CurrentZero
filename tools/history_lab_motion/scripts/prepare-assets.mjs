import { copyFile, mkdir, readFile, writeFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const source = path.resolve(
  root,
  "../../shared/content/history_lab/iloveyou_2000/source/svg",
);
await mkdir(path.join(root, "public"), { recursive: true });
const hashes = {};
for (const name of ["monitor.svg", "inbox.svg", "world.svg", "envelope.svg"]) {
  const bytes = await readFile(path.join(source, name));
  hashes[name] = createHash("sha256").update(bytes).digest("hex");
  await copyFile(path.join(source, name), path.join(root, "public", name));
}
await writeFile(
  path.join(root, "public/source-hashes.json"),
  JSON.stringify(hashes, null, 2),
);
console.log(
  "Prepared four approved local SVG assets. No remote or private data.",
);
