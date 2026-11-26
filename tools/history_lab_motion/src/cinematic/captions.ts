import { NARRATION } from "./narration.ts";
const countWords = (text: string) =>
  text
    .replaceAll("ILOVEYOU", "I love you")
    .replaceAll("2000", "two thousand")
    .replaceAll("U.S.", "U S")
    .replaceAll("QR", "Q R")
    .replace(/[^a-zA-Z0-9' ]/g, " ")
    .trim()
    .split(/\s+/).length;
function wrap(text: string): string {
  const words = text.split(" ");
  let line = "";
  const lines = [];
  for (const word of words) {
    if ((line + " " + word).trim().length > 42) {
      lines.push(line);
      line = word;
    } else line = (line + " " + word).trim();
  }
  lines.push(line);
  return lines.join("\n");
}
/** Caption wording comes exclusively from the owner-authored script. The
 * constrained local alignment contributes positions, never wording. */
export function narrationCues() {
  return NARRATION.phrases.flatMap((p, pi) => {
    let offset = 0,
      text = "",
      start = 0;
    const groups: { text: string; start: number; end: number }[] = [];
    const flush = () => {
      if (text) {
        groups.push({
          text: wrap(text),
          start: p.words[start].start,
          end: p.words[offset - 1].end,
        });
        text = "";
        start = offset;
      }
    };
    for (const word of p.text.split(" ")) {
      if ((text + " " + word).trim().length > 74) flush();
      text = (text + " " + word).trim();
      offset += countWords(word);
    }
    flush();
    return groups.map((g, i) => ({
      ...g,
      end: Math.min(
        (groups[i + 1]?.start ??
          NARRATION.phrases[pi + 1]?.start ??
          NARRATION.duration) - 0.02,
        Math.max(g.end + 0.15, g.start + 1.1),
      ),
    }));
  });
}
