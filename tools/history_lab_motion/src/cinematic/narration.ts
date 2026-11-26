import timing from "./narration-timing.json" with { type: "json" };
export const NARRATION = timing;
export const NARRATED_DURATION = timing.duration;
export const NARRATED_VERSION = timing.version;
/** One monotone clock drives every existing scene/layer: no independently
 * retimed foreground can outlive its background after a narration pause. */
export function visualTimeAt(seconds: number): number {
  if (!Number.isFinite(seconds)) throw new Error("Finite film time required");
  const points = timing.anchors;
  if (seconds <= 0) return 0;
  if (seconds >= timing.duration) return 252;
  const i = points.findIndex((p) => p.time > seconds);
  const a = points[i - 1],
    b = points[i];
  return a.old + ((seconds - a.time) / (b.time - a.time)) * (b.old - a.old);
}
export function narrationTimeAt(visual: number): number {
  if (!Number.isFinite(visual)) throw new Error("Finite visual time required");
  const points = timing.anchors;
  if (visual <= 0) return 0;
  if (visual >= 252) return timing.duration;
  const i = points.findIndex((p) => p.old > visual);
  const a = points[i - 1],
    b = points[i];
  return a.time + ((visual - a.old) / (b.old - a.old)) * (b.time - a.time);
}
export function narratedChapterAt(seconds: number) {
  return timing.scenes.find((s) => seconds < s.end) ?? timing.scenes[18];
}
