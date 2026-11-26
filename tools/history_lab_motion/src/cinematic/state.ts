import { mix, ramp, zoom } from "../motion.ts";
export { mix, ramp };
export const windowAt = (t: number, start: number, end: number, fade = 1.2) =>
  ramp(t, start, start + fade) * (1 - ramp(t, end - fade, end));
type View = { x: number; y: number; scale: number };
const KEYS: [number, number, number, number][] = [
  [0, 1170, 620, 0.8],
  [8, 1220, 600, 0.94],
  [19, 1340, 500, 1.32],
  [28, 1280, 510, 1.1],
  [36, 1290, 530, 1],
  [49, 1180, 555, 0.79],
  [61, 1030, 550, 0.57],
  [70, 985, 530, 0.37],
  [80, 960, 540, 0.27],
  [81, 960, 540, 0.27],
  [107, 960, 540, 0.27],
  [112, 960, 540, 0.37],
  [115, 1110, 530, 0.8],
  [120, 1320, 550, 1.18],
  [132, 1300, 550, 1.1],
  [139, 1180, 550, 0.8],
  [148, 1150, 550, 0.74],
  [154, 1240, 550, 0.92],
  [163, 1140, 550, 0.78],
  [168, 1100, 550, 0.68],
  [177, 1100, 550, 0.68],
  [203, 1100, 550, 0.68],
  [210, 1270, 550, 0.95],
  [216, 1320, 550, 1.05],
  [229, 1330, 555, 0.94],
  [240, 1330, 555, 0.94],
  [252, 1330, 555, 0.36],
];
export function cameraAt(t: number): View {
  const index = KEYS.findIndex((key) => key[0] > t);
  if (index <= 0) {
    const [, x, y, scale] = KEYS[index === 0 ? 0 : KEYS.length - 1];
    return { x, y, scale };
  }
  const a = KEYS[index - 1];
  const b = KEYS[index];
  const p = ramp(t, a[0], b[0]);
  return {
    x: mix(a[1], b[1], p),
    y: mix(a[2], b[2], p),
    scale: zoom(a[3], b[3], p),
  };
}
// Receiving mail never activates this pulse. It belongs to the attachment
// opening/running sequence, after the attachment has been established visually.
export const executionAt = (t: number) => windowAt(t, 36.2, 49, 2);
export const mapAt = (t: number) => ramp(t, 79, 84) * (1 - ramp(t, 108, 113));
export const frozenWorldTime = (t: number) => Math.min(t, 96);
export const modernAt = (t: number) =>
  ramp(t, 229, 232) * (1 - ramp(t, 239, 242));
export const contactAt = (t: number) =>
  Math.max(windowAt(t, 47, 67, 3), windowAt(t, 132, 151, 3));
export const fileAt = (t: number) =>
  Math.max(windowAt(t, 148, 163, 2), windowAt(t, 191, 215, 2));
// Exclusive focal ownership: storage is the subject, never a stale foreground
// cabinet over a returning computer. Returning sheets shrink into its screen.
export const computerAt = (t: number) =>
  (1 - windowAt(t, 133, 213, 3)) * (1 - ramp(t, 245.8, 247.2));
export const journeyAt = (t: number) => windowAt(t, 132, 215, 1.2);
export const contactNodeAt = (t: number, i: number) => ({
  present: ramp(t, 134 + i * 0.22, 134.8 + i * 0.22),
  release: ramp(t, 140 + i * 0.12, 143 + i * 0.12),
  send: ramp(t, 144 + i * 0.16, 149 + i * 0.16),
});
export const nasaFileAt = (t: number, i: number) => {
  const affected = i % 3 !== 1;
  const restored = affected && i % 2 === 0;
  return {
    damage: affected ? ramp(t, 193 + i * 0.09, 194.5 + i * 0.09) : 0,
    restore: restored ? ramp(t, 197.4 + i * 0.06, 198.9 + i * 0.06) : 0,
    return:
      !affected || restored ? ramp(t, 209.3 + i * 0.12, 211.4 + i * 0.12) : 0,
    unavailable: affected && !restored,
  };
};
export const deviceMorphAt = (t: number) =>
  ramp(t, 229, 232.8) * (1 - ramp(t, 240, 242));
export const finalBlackAt = (t: number) => ramp(t, 251.5, 251.97);
export const POSITIONS = Array.from({ length: 30 }, (_, i) => {
  const angle = i * 2.3999632297;
  const radius = 520 + Math.sqrt(i + 1) * 320;
  return {
    x: 1330 + Math.cos(angle) * radius,
    y: 550 + Math.sin(angle) * radius * 0.68,
    depth: 0.33 + (i % 4) * 0.07,
    delay: 54 + i * 0.64,
  };
});
