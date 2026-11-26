import { ramp } from "./motion.ts";

export const CLOSING_START = 168;
export const CLOSING_DURATION = 240;
export const CLOSING_CUES = [
  {
    start: 168,
    end: 178,
    title: "The cost was more than damaged computers.",
    line: "Time spent fixing systems was time taken away from everyday work.",
    description:
      "The repair desk gives way to an illustrated work ledger. Unfinished ordinary work sits beside repair notes and a clock. GAO reported that agencies diverted staff from their normal responsibilities. This is an illustration, not an actual employee's schedule or a measured number of hours.",
    claims: ["C01"],
  },
  {
    start: 178,
    end: 188,
    title: "But how much money did it all cost?",
    line: "Reports gave very different estimates. An estimate is a best guess, not a confirmed amount.",
    description:
      "Two paper reports with differently sized, unnumbered estimate bars slide onto the same desk. Their lengths illustrate disagreement, not a numerical range. Neither report is a facsimile of an actual source.",
    claims: ["H11"],
  },
  {
    start: 188,
    end: 196,
    title: "There was no confirmed total in GAO's report.",
    line: "In May 2000, U.S. government investigators could not verify the worldwide loss.",
    description:
      "A large ledger line reads Worldwide total: not verified. The uncertain estimate papers remain visible. GAO's May 18 testimony discussed why overall losses were difficult to establish; this is not a claim that the damage was small or that no later estimates exist.",
    claims: ["H11"],
  },
  {
    start: 196,
    end: 206,
    title: "A familiar sender. An unfamiliar danger.",
    line: "The email could look familiar. Its attached file could run a harmful program when opened and allowed to run.",
    description:
      "We return to the same period computer and its inbox. The gold attached-file illustration moves into view beside it, marked with a program symbol and .VBS. The visual repeats the already explained mechanism; receiving the email alone is not shown as running it. No executable file exists.",
    claims: ["H03", "H05"],
  },
  {
    start: 206,
    end: 216,
    title: "Warnings did not reach everyone in time.",
    line: "Some teams struggled to warn others when email stopped working.",
    description:
      "The computer recedes into a small illustrated office network. A warning envelope stops at a gap marked Email unavailable. Other offices remain separate. This summarizes reported communication difficulties, not an exact route, agency layout, or universal failure.",
    claims: ["H13", "C02"],
  },
  {
    start: 216,
    end: 224,
    title: "Teams needed a plan they could use together.",
    line: "GAO urged better warnings, practice, and ways to communicate without email.",
    description:
      "The scene changes to a clearly labeled Recommended next steps planning sheet with a desk telephone and shared checklist. These were recommendations, not a claim that every agency adopted them or that they would prevent every attack.",
    claims: ["C03"],
  },
  {
    start: 224,
    end: 240,
    title: "One message. A much bigger story.",
    line: "ILOVEYOU, May 2000. A familiar-looking email, a harmful file, and a response that needed people working together.",
    description:
      "The computer and a quiet three-part timeline settle beside two source cards: GAO testimony dated May 10 and May 18, 2000. The film ends without a quiz or forced choice. The linked sources and illustrated transcript remain available below the player.",
    claims: ["H03", "H05", "H13"],
  },
] as const;
export const CLOSING_STILLS = [175, 184, 193, 203, 212, 221, 235] as const;
export const CLOSING_BOUNDARIES = [
  167.9667, 168, 169, 170.5, 172, 177.9667, 178, 179, 181, 187.9667, 188, 190,
  195.9667, 196, 197, 199, 202, 205.9667, 206, 207, 209, 212, 215.9667, 216,
  218, 223.9667, 224, 225, 227, 232, 239.9667,
] as const;
export function closingCue(t: number) {
  return CLOSING_CUES.findIndex((c) => t >= c.start && t < c.end);
}
export function closingState(t: number) {
  return {
    desk: ramp(t, 168, 171),
    estimates: ramp(t, 178, 181),
    total: ramp(t, 188, 190),
    recall: ramp(t, 196, 198.5),
    attachment: ramp(t, 199, 202),
    network: ramp(t, 206, 208.5),
    warning: ramp(t, 209, 211),
    plan: ramp(t, 216, 218),
    end: ramp(t, 224, 227),
    settle: ramp(t, 227, 230),
  };
}
