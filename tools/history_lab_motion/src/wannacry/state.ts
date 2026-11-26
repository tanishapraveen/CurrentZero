export const PROOF_SECONDS = 35;
export const PROOF_FPS = 30;
export const SCREEN = { x: 950, y: 330, width: 570, height: 320 } as const;
export const DOCUMENT = {
  x: 1010,
  y: 400,
  scale: 0.26,
  width: 1000,
  height: 640,
} as const;
export const PAPER_CENTER = { x: 1140, y: 483.2 } as const;
export const clamp = (x: number) => Math.max(0, Math.min(1, x));
export const mix = (a: number, b: number, p: number) => a + (b - a) * p;
export function ease(t: number, a: number, b: number) {
  const p = clamp((t - a) / (b - a));
  return p * p * (3 - 2 * p);
}
export function glide(t: number, a: number, b: number) {
  const p = clamp((t - a) / (b - a));
  return p * p * p * (p * (p * 6 - 15) + 10);
}
export const safeTime = (t: number) =>
  Math.max(0, Math.min(35, Number.isFinite(t) ? t : 0));
export function stateAt(seconds: number) {
  const t = safeTime(seconds);
  const track = glide(t, 0, 6),
    approach = glide(t, 6, 10);
  const enter = glide(t, 15, 20),
    retreat = glide(t, 29, 32.1);
  const drift = Math.sin(glide(t, 20, 29) * Math.PI) * 4;
  let scale = mix(mix(1, 1.1, track), 1.88, approach);
  let x = mix(mix(960, 1025, track), 1210, approach);
  let y = mix(mix(540, 528, track), 485, approach);
  scale = mix(scale, 7.75, enter);
  x = mix(x, PAPER_CENTER.x + drift, enter);
  y = mix(y, PAPER_CENTER.y + drift * 0.3, enter);
  scale = mix(scale, 1.9, retreat);
  x = mix(x, 1210, retreat);
  y = mix(y, 485, retreat);
  const left = 960 + (DOCUMENT.x - x) * scale;
  const top = 540 + (DOCUMENT.y - y) * scale;
  const roomVisible = !(
    left <= 0 &&
    top <= 0 &&
    left + DOCUMENT.width * DOCUMENT.scale * scale >= 1920 &&
    top + DOCUMENT.height * DOCUMENT.scale * scale >= 1080
  );
  return {
    t,
    scale,
    x,
    y,
    enter,
    retreat,
    roomVisible,
    documentVisible: t < 32.6,
    interruption: ease(t, 10, 10.24),
    takeover: glide(t, 31.9, 32.6),
    normalTime: Math.min(t, 10),
    encrypted: glide(t, 23, 26.3),
    environmentSaturation: mix(1, 0.63, ease(t, 10, 10.6)),
  };
}
export function projectPoint(x: number, y: number, t: number) {
  const s = stateAt(t);
  return { x: 960 + (x - s.x) * s.scale, y: 540 + (y - s.y) * s.scale };
}
export function documentBounds(t: number) {
  const topLeft = projectPoint(DOCUMENT.x, DOCUMENT.y, t);
  const s = stateAt(t);
  return {
    ...topLeft,
    width: DOCUMENT.width * DOCUMENT.scale * s.scale,
    height: DOCUMENT.height * DOCUMENT.scale * s.scale,
  };
}
export function reducedLayers(t: number) {
  const time = safeTime(t);
  const stages = [
    { at: 0, sample: 2 },
    { at: 6, sample: 8 },
    { at: 10, sample: 13 },
    { at: 15, sample: 21 },
    { at: 23, sample: 28 },
    { at: 29, sample: 34 },
  ];
  let index = 0;
  for (let i = 0; i < stages.length; i++) {
    if (time >= stages[i].at) index = i;
  }
  index = Math.max(index, 0);
  const current = stages[index],
    p = index === 0 ? 1 : ease(time, current.at, current.at + 0.65);
  return index > 0 && p < 1
    ? [
        { sample: stages[index - 1].sample, opacity: 1 },
        { sample: current.sample, opacity: p },
      ]
    : [{ sample: current.sample, opacity: 1 }];
}
export const CAPTIONS = [
  {
    start: 0.6,
    end: 5.6,
    lines: ["MAY 12, 2017", "An ordinary morning."],
    kind: "date",
  },
  { start: 10.35, end: 14.3, lines: ["FILES LOCKED."], kind: "locked" },
  { start: 20.15, end: 22.8, lines: ["READABLE."], kind: "readable" },
  { start: 26.4, end: 29.05, lines: ["ENCRYPTED."], kind: "encrypted" },
  {
    start: 26.95,
    end: 29.05,
    lines: ["The information is still there."],
    kind: "information",
  },
  {
    start: 27.45,
    end: 29.05,
    lines: ["But you can't read it normally."],
    kind: "unreadable",
  },
  { start: 32.1, end: 35, lines: ["This is ransomware."], kind: "ransomware" },
  {
    start: 32.95,
    end: 35,
    lines: ["It locks access", "and demands payment."],
    kind: "payment",
  },
] as const;
export function captionOpacity(t: number, start: number, end: number) {
  if (t < start || t >= end) return 0;
  return Math.min(
    ease(t, start, start + 0.22),
    end === 35 ? 1 : 1 - ease(t, end - 0.18, end),
  );
}
export const PROOF_BEATS = [
  {
    start: 0,
    end: 6,
    label: "Hospital reception",
    description:
      "Cool daylight reveals a reception counter, waiting chairs, desk phone, printer and workstation. A page feeds from the printer and a status light briefly glows. The date and ordinary-morning caption appear.",
  },
  {
    start: 6,
    end: 10,
    label: "Normal work",
    description:
      "The camera approaches a synthetic scheduling interface and an open appointment record. Its harmless fields are date, time, department and status. A cursor moves without clicking an attachment. No educational caption appears.",
  },
  {
    start: 10,
    end: 15,
    label: "Interruption",
    description:
      "The screen changes to a safe synthetic locked-files warning. Printer and cursor activity stop. Coral enters only through the display and a small reflected accent. FILES LOCKED appears near the monitor.",
  },
  {
    start: 15,
    end: 20,
    label: "Through the monitor",
    description:
      "The camera follows the same open record through the screen. Its paper boundary grows beyond the frame. Once it fills the frame, the room and computer stop rendering entirely. This is a conceptual camera move, not the cause of infection.",
  },
  {
    start: 20,
    end: 23,
    label: "Readable record",
    description:
      "The appointment record fills the picture. Harmless structured fields remain readable as the camera drifts slightly. READABLE is the only educational caption.",
  },
  {
    start: 23,
    end: 29,
    label: "Information transformed",
    description:
      "Letters separate, rotate and travel along distinct curved paths. Labels and row structure dissolve into abstract pieces. No encryption algorithm is shown. ENCRYPTED appears, then: The information is still there. But you can't read it normally.",
  },
  {
    start: 29,
    end: 35,
    label: "Back to the locked screen",
    description:
      "The camera reverses through the same scrambled document. The window, monitor and reception reappear at their original positions. A locked-screen panel covers the file; the document is unmounted. This is ransomware. It locks access and demands payment.",
  },
] as const;
export const CONTACT_FRAMES = [60, 255, 375, 531, 645, 747, 846, 1032] as const;
export const CONTACT_LABELS = [
  "Wide hospital",
  "Normal workstation",
  "Locked screen",
  "Entering the document",
  "Readable record",
  "Mid-transformation",
  "Encrypted record",
  "Ransomware ending",
] as const;
export const AUDIT_WINDOWS = [
  [0, 318],
  [449, 605],
  [689, 869],
  [870, 986],
] as const;
