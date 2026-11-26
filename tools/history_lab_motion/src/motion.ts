// Pure frame-derived motion. No wall clock, randomness, network or user data.
export const DURATION = 24;
export const KEY_TIMES = [2.5, 6.8, 10.5, 14.7, 17.7, 23.8] as const;
export const clamp = (n: number) => Math.max(0, Math.min(1, n));
export const smooth = (n: number) => {
  const x = clamp(n);
  return x * x * x * (x * (x * 6 - 15) + 10);
};
export const ramp = (t: number, start: number, end: number) =>
  smooth((t - start) / (end - start));
export const mix = (a: number, b: number, progress: number) =>
  a + (b - a) * progress;
// Log-space zoom produces a consistent perceptual scale change, not a jump.
export const zoom = (a: number, b: number, p: number) =>
  Math.exp(mix(Math.log(a), Math.log(b), p));
export function camera(t: number) {
  let scale = zoom(1.25, 1.18, ramp(t, 0, 3.5));
  let y = 0;
  let x = -65;
  if (t >= 3.5) {
    const p = ramp(t, 3.5, 7);
    scale = zoom(1.18, 0.34, p);
    y = mix(0, 40, p);
    x = mix(-65, 0, p);
  }
  if (t >= 7) scale = zoom(0.34, 0.19, ramp(t, 7, 11.5));
  if (t >= 19.5) {
    scale = zoom(0.19, 0.42, ramp(t, 19.5, 21.4));
    y = mix(40, -120, ramp(t, 19.5, 21.4));
  }
  if (t >= 21.4) {
    const p = ramp(t, 21.4, 23.7);
    scale = zoom(0.42, 2.65, p);
    x = mix(0, -68, p);
    y = mix(-120, -116, p);
  }
  return { scale, x, y };
}
const RECIPIENT_LAYOUT = [
  [-1550, -820, 0.8],
  [-570, -850, 0.68],
  [520, -950, 0.82],
  [1680, -650, 0.72],
  [-2350, -60, 0.68],
  [-1270, 250, 0.94],
  [2200, 400, 0.76],
  [0, 0, 1],
  [1050, 450, 0.86],
  [-150, 900, 0.75],
] as const;
export const RECIPIENTS = RECIPIENT_LAYOUT.map(([x, y, depth], i) => ({
  id: i,
  x,
  y,
  depth,
  delay: 3.55 + ((i * 7) % 10) * 0.15,
  primary: i === 7,
}));
// These are abstract page-space clusters, not geographic locations/counts.
export const CLUSTERS = Array.from({ length: 68 }, (_, i) => {
  const angle = i * 2.399963229728653;
  const radius = 1800 + Math.sqrt(i / 67) * 2700;
  return {
    id: i,
    x: Math.cos(angle) * radius,
    y: Math.sin(angle) * radius * 0.56 - 300,
    depth: 0.75 + (i % 4) * 0.13,
    delay: 7 + i * 0.043,
  };
});
// Editorial screen-space scatter, deliberately NOT latitude/longitude or
// historical locations. No country labels, infection counts or origin pin.
export const MAP_EMAILS = Array.from({ length: 48 }, (_, i) => ({
  id: i,
  x: 225 + ((i * 0.61803398875 + 0.2) % 1) * 1460,
  y: 200 + ((i * 0.41421356237 + 0.15) % 1) * 485,
  size: 52 + (i % 4) * 6,
  delay: 12.1 + Math.sqrt(i / 47) * 2.2,
}));

export function mapEmailState(t: number, delay: number) {
  const reveal = ramp(t, delay, delay + 0.24);
  const settle = ramp(t, delay + 0.24, delay + 0.42);
  return {
    opacity: reveal * (1 - ramp(t, 14.85, 15.5)),
    scale: mix(0.6, 1.06, reveal) - 0.06 * settle,
    y: mix(16, 0, reveal),
  };
}
export function sceneState(t: number) {
  const mapIn = ramp(t, 11.2, 14);
  const mapOut = ramp(t, 19.5, 21);
  return {
    mapOpacity: mapIn * (1 - mapOut),
    networkOpacity: (1 - ramp(t, 11.2, 13)) * (1 - mapOut) + mapOut,
    titleOpacity: ramp(t, 15.5, 16.3) * (1 - ramp(t, 18.9, 19.5)),
    mapScale: zoom(0.94, 1.025, ramp(t, 11.2, 19.5)) * zoom(1, 1.65, mapOut),
  };
}
