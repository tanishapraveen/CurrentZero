import path from "node:path";

// Explicit revision folders preserve older renders during owner-led iterations.
export function outputDirectory(root, args = process.argv) {
  const option = args.find((arg) => arg.startsWith("--revision="));
  if (
    ["--closing", "--recovery", "--connected"].filter((a) => args.includes(a))
      .length > 1
  )
    throw new Error("Choose one review chapter");
  if (args.includes("--closing") && !option?.startsWith("--revision=closing-"))
    throw new Error("Closing renders must use a separate closing revision");
  if (
    args.includes("--recovery") &&
    !option?.startsWith("--revision=recovery-")
  )
    throw new Error("Recovery renders must use a separate recovery revision");
  if (
    args.includes("--connected") &&
    !option?.startsWith("--revision=connected-")
  )
    throw new Error("Connected renders must use a separate connected revision");
  if (!option) return path.join(root, "out");
  const revision = option.slice("--revision=".length);
  if (!/^[a-z0-9][a-z0-9-]{0,39}$/.test(revision))
    throw new Error("Invalid local render revision");
  return path.join(root, "out", revision);
}
