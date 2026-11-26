// Review-only continuation. The 24-second opening and its historic manifest
// remain unchanged. Times below are absolute positions in the connected movie.
import { mix, ramp } from "./motion.ts";

export const CONNECTED_DURATION = 105;
export function vttTime(seconds: number) {
  if (!Number.isFinite(seconds) || seconds < 0)
    throw new Error("Invalid caption time");
  const ms = Math.round(seconds * 1000);
  return `${String(Math.floor(ms / 3600000)).padStart(2, "0")}:${String(Math.floor(ms / 60000) % 60).padStart(2, "0")}:${String(Math.floor(ms / 1000) % 60).padStart(2, "0")}.${String(ms % 1000).padStart(3, "0")}`;
}
export const CONTINUATION = [
  {
    start: 24,
    end: 31,
    title: "It looked like a personal message.",
    line: "It could arrive from someone the reader knew.",
    description:
      "The camera stays inside the same computer. A recreated email opens with the subject ILOVEYOU. Messages could arrive from a known person's email account. No real sender or private message is shown.",
    claims: ["H03"],
  },
  {
    start: 31,
    end: 40,
    title: "A file came with the email.",
    line: "A file sent with an email is called an attachment.",
    description:
      "A paperclip points to the attached file. Its documented name was LOVE-LETTER-FOR-YOU.TXT.VBS. This is only a drawing of the file, not a working attachment.",
    claims: ["H04"],
  },
  {
    start: 40,
    end: 49,
    title: "This was not just a letter.",
    line: "The file held a program: instructions a computer could follow.",
    description:
      "The same gold file lifts out of the email. Its folded corner opens into a visual explanation of computer instructions. The diagram contains no working code.",
    claims: ["H04"],
  },
  {
    start: 49,
    end: 61,
    title: "Running the file set it in motion.",
    line: "Just receiving the email did not start these instructions.",
    description:
      "The gold file moves into a cutaway of the same computer. Only after the label File is run appears do the instruction paths light up. This illustrates what happened when the attachment was opened and allowed to run, not a real execution or instructions for doing so.",
    claims: ["H05"],
  },
  {
    start: 61,
    end: 73,
    title: "It found the saved email list.",
    line: "Contacts are people whose email addresses are saved on a computer.",
    description:
      "A closed address book beside the computer opens. Three unnamed entries illustrate saved email addresses, not a real person's contacts or a measured number of recipients. The program used Outlook, an email application, to attempt sending copies to address-book contacts.",
    claims: ["H06"],
  },
  {
    start: 73,
    end: 88,
    title: "The computer sent out copies.",
    line: "The program used Outlook, an email app, to send itself to those contacts.",
    description:
      "Gold copies of the same attached file join envelopes at the original computer. Envelopes travel along lines from its saved contact list into three recreated inboxes. The quantity and timing are illustrative, not historical counts.",
    claims: ["H06"],
  },
  {
    start: 88,
    end: 99,
    title: "More emails did not mean everyone was infected.",
    line: "The harmful file still had to be run on another computer.",
    description:
      "The camera moves toward one receiving inbox. Its copy of the attachment is marked Not run. The computer does not light up or send copies just because the message arrived. No recipient's actual decision or outcome is invented.",
    claims: ["H05", "H06"],
  },
  {
    start: 99,
    end: 105,
    title: "And the damage went beyond email.",
    line: "Next: what happened to files and everyday work.",
    description:
      "The view returns to the original computer, linking the spreading mechanism to the next planned chapter about file damage and disrupted communication. This work-in-progress stops before that chapter.",
    claims: ["H07", "H08"],
  },
] as const;

export function continuationCue(t: number) {
  return CONTINUATION.findIndex((cue) => t >= cue.start && t < cue.end);
}

export function mechanismState(t: number) {
  const lift = ramp(t, 39, 43);
  const intoComputer = ramp(t, 49, 52);
  const contacts = ramp(t, 61, 65);
  const recipientZoom = ramp(t, 88, 92);
  const returnHome = ramp(t, 98, 101);
  return {
    email: ramp(t, 24, 25.2) * (1 - ramp(t, 39, 42)),
    monitor: 1 - ramp(t, 40, 44),
    lift,
    fileX: mix(mix(502, 760, lift), 380, intoComputer),
    fileY: mix(mix(680, 390, lift), 390, intoComputer),
    fileScale: mix(mix(0.62, 1.5, lift), 0.76, intoComputer),
    instructions: ramp(t, 43, 45) * (1 - intoComputer),
    computer: ramp(t, 49, 51),
    running: ramp(t, 53, 55),
    contacts,
    bookOpen: ramp(t, 64, 67),
    recipients: ramp(t, 72, 74),
    recipientZoom: recipientZoom * (1 - returnHome),
    returnHome,
  };
}

export const MAIL_ROUTES = [
  { id: "upper", y: 230, delay: 75 },
  { id: "middle", y: 455, delay: 77 },
  { id: "lower", y: 680, delay: 79 },
] as const;

export function delivery(t: number, delay: number) {
  const p = ramp(t, delay, delay + 2.5);
  return {
    progress: p,
    arrived: p === 1,
    opacity:
      ramp(t, delay, delay + 0.25) * (1 - ramp(t, delay + 2.3, delay + 2.7)),
  };
}
