import { glide, mix } from "./state.ts";

// Reusable visual metaphor only. These trajectories are not an encryption algorithm.
export const RECORD_LINES = [
  { text: "APPOINTMENT RECORD", x: 120, y: 170, size: 44, weight: 700 },
  { text: "DATE", x: 120, y: 278, size: 25, weight: 700 },
  { text: "12 MAY 2017", x: 460, y: 278, size: 35, weight: 400 },
  { text: "TIME", x: 120, y: 358, size: 25, weight: 700 },
  { text: "09:30", x: 460, y: 358, size: 35, weight: 400 },
  { text: "DEPARTMENT", x: 120, y: 438, size: 25, weight: 700 },
  { text: "RECEPTION", x: 460, y: 438, size: 35, weight: 400 },
  { text: "STATUS", x: 120, y: 518, size: 25, weight: 700 },
  { text: "SCHEDULED", x: 460, y: 518, size: 35, weight: 400 },
] as const;
// Conservative proportional advances for the bundled uppercase Roboto text.
// Extra tracking keeps adjacent glyphs separate when they begin to travel.
const ADVANCE: Record<string, number> = {
  A: 0.69,
  B: 0.67,
  C: 0.69,
  D: 0.7,
  E: 0.62,
  F: 0.6,
  G: 0.72,
  H: 0.74,
  I: 0.32,
  J: 0.59,
  K: 0.7,
  L: 0.59,
  M: 0.92,
  N: 0.75,
  O: 0.73,
  P: 0.67,
  Q: 0.74,
  R: 0.69,
  S: 0.67,
  T: 0.65,
  U: 0.72,
  V: 0.69,
  W: 0.94,
  X: 0.68,
  Y: 0.67,
  Z: 0.65,
  " ": 0.33,
  ":": 0.32,
};
export const LETTERS = RECORD_LINES.flatMap((line, row) =>
  [...line.text].map((char, column) => ({
    char,
    row,
    column,
    x:
      line.x +
      [...line.text.slice(0, column)].reduce(
        (sum, c) => sum + (ADVANCE[c] ?? 0.61) * line.size,
        0,
      ),
    y: line.y,
    size: line.size,
    weight: line.weight,
  })),
).filter((l) => l.char !== " ");
export function fragmentAt(t: number, index: number) {
  const letter = LETTERS[index];
  if (!letter) throw new Error("Unknown document fragment");
  const delay = letter.row * 0.08 + (index % 7) * 0.025;
  const p = glide(t, 23 + delay, 25.55 + delay);
  // A ring of scattered pieces preserves space for the short final title.
  const angle = index * 2.3999632297;
  const radiusX = 300 + (index % 5) * 24;
  const radiusY = 170 + (index % 4) * 14;
  const tx = 500 + Math.cos(angle) * radiusX;
  const ty = 330 + Math.sin(angle) * radiusY;
  const arc = Math.sin(p * Math.PI);
  return {
    x: mix(letter.x, tx, p) + arc * ((index % 3) - 1) * 44,
    y: mix(letter.y, ty, p) - arc * (20 + (index % 6) * 7),
    rotation: mix(0, ((index * 47) % 150) - 75, p),
    textOpacity: 1 - glide(p, 0.14, 0.77),
    shapeOpacity: glide(p, 0.26, 0.85),
    scale: mix(1, 0.82 + (index % 4) * 0.1, p),
    p,
  };
}
