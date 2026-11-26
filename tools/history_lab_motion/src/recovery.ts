import { ramp, mix } from "./motion.ts";

// Additive chapter: the approved 0-105s sequence is never retimed.
export const RECOVERY_DURATION = 168;
export const RECOVERY_START = 105;
export const RECOVERY_CUES = [
  {
    start: 105,
    end: 114,
    title: "The same computer held more than email.",
    line: "Photos and songs are files: things saved on a computer.",
    description:
      "We move back toward the same computer. Its display becomes a folder of illustrated photo, music, and notes files. These are examples, not a real victim's files.",
    claims: ["H07"],
  },
  {
    start: 114,
    end: 124,
    title: "Some files lost what was inside.",
    line: "The program could replace certain pictures and music files with copies of itself.",
    description:
      "A photo and a music file change into copies of the gold program. The original picture and musical notes fade away. A separate notes file stays unchanged: the illustration does not claim that every file was destroyed. GAO also described effects on video files.",
    claims: ["H07"],
  },
  {
    start: 124,
    end: 136,
    title: "Meanwhile, email systems filled with copies.",
    line: "So many messages could overwhelm the computers that handled email.",
    description:
      "The camera pulls from the computer into an illustrated office mail system. Gold envelopes build up in a queue beside a detailed mail computer. This is a separate problem from damaged files, not proof that everyone receiving a copy ran it. Counts and timing are illustrative.",
    claims: ["H08"],
  },
  {
    start: 136,
    end: 147,
    title: "Some organizations paused their email.",
    line: "They took email networks offline: temporarily disconnected them.",
    description:
      "A connection on the illustrated mail system is disconnected. Moving envelopes come to rest; office screens show Email paused. GAO reported that some organizations took networks offline for hours, and many affected agencies shut down email for a time. Not all organizations responded in the same way.",
    claims: ["H09"],
  },
  {
    start: 147,
    end: 158,
    title: "Repair could mean rebuilding the software.",
    line: "Some U.S. military computers needed their programs installed again.",
    description:
      "The view moves to an illustrative repair desk, not an identified government computer. A software disc sits beside a computer showing a reinstall in progress. GAO reported that some Department of Defense machines required complete software reloads. The illustration does not claim that this recovered lost files.",
    claims: ["R01"],
  },
  {
    start: 158,
    end: 168,
    title: "Getting it under control took time.",
    line: "The military's response took days. Other places were affected differently.",
    description:
      "Unnumbered calendar pages turn while the repair remains in progress. A separate note explains that not every system was disrupted; this is not a measured recovery rate. GAO described a response taking several days in the Department of Defense, varying operational changes, and many agencies reporting unaffected mission-critical operations. The film has not yet reached its cost and closing chapters.",
    claims: ["R02"],
  },
] as const;

export const RECOVERY_STILLS = [110, 120, 132, 143, 154, 165] as const;
export function recoveryCue(t: number) {
  return RECOVERY_CUES.findIndex((cue) => t >= cue.start && t < cue.end);
}
export function recoveryState(t: number) {
  const push = ramp(t, 106.5, 110);
  const office = ramp(t, 123.5, 127);
  const repair = ramp(t, 146.5, 150);
  return {
    opening: 1 - ramp(t, 105, 106.5),
    chapter: ramp(t, 105, 106.5),
    scale: mix(1, 1.7, push),
    x: mix(0, 230, push),
    y: mix(0, -155, push),
    files: ramp(t, 106, 110),
    photoDamage: ramp(t, 114.8, 117),
    musicDamage: ramp(t, 117.5, 120),
    notesDamage: 0,
    office,
    disconnect: ramp(t, 137, 140),
    repair,
    reinstall: ramp(t, 151, 164) * 0.72,
    calendar: ramp(t, 158, 159),
    comparison: ramp(t, 160, 162),
  };
}

export const MAIL_COUNT = 18; // illustrative, never displayed as a measured total
export function mailQueue(t: number, index: number) {
  if (!Number.isInteger(index) || index < 0 || index >= MAIL_COUNT)
    throw new Error("Invalid illustrative mail index");
  const born = 126.5 + index * 0.38;
  // Freeze the queue before disconnection; no endless activity after pause.
  const travel = ramp(Math.min(t, 136), born, born + 2.8);
  const x = 120 + (index % 6) * 74;
  const y = 376 + Math.floor(index / 6) * 81;
  return {
    x: mix(-110 - index * 9, x, travel),
    y: mix(190 + (index % 4) * 92, y, travel),
    opacity: ramp(t, born, born + 0.5),
  };
}
