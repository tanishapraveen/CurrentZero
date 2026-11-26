// Owner-locked copy and timing. Scene 4 and the 252-second duration were
// explicitly reconfirmed on 2026-10-10. Do not paraphrase this film script.
export const CINEMATIC_DURATION = 252;
export const CINEMATIC_VERSION = "iloveyou-cinematic-1.1.0";
export type Beat = {
  text: string;
  at: number;
  until: number;
  kind: "FACT" | "EDITORIAL BRIDGE";
  claim: string;
};
export type Chapter = {
  id: number;
  title: string;
  start: number;
  end: number;
  still: number;
  description: string;
  beats: Beat[];
};
const fact = (
  text: string,
  at: number,
  until: number,
  claim: string,
): Beat => ({ text, at, until, kind: "FACT", claim });
const bridge = (
  text: string,
  at: number,
  until: number,
  claim = "Narrative framing, not a measured historical claim.",
): Beat => ({ text, at, until, kind: "EDITORIAL BRIDGE", claim });
export const CHAPTERS: Chapter[] = [
  {
    id: 1,
    title: "The date",
    start: 0,
    end: 8,
    still: 5,
    description:
      "A date emerges from darkness. A cream-colored desktop computer appears behind it.",
    beats: [
      fact("MAY 4, 2000", 0.5, 3.5, "GAO-181 p.2: outbreak date."),
      bridge("One email was about to travel\nfar beyond one inbox.", 3.7, 8),
    ],
  },
  {
    id: 2,
    title: "The email",
    start: 8,
    end: 22,
    still: 18,
    description:
      "The camera approaches the computer. A new highlighted inbox row arrives; ILOVEYOU expands out of that row.",
    beats: [
      bridge("The subject was almost impossible\nnot to notice.", 8.3, 14.5),
      fact("ILOVEYOU", 15, 22, "GAO-181 p.1: email subject."),
    ],
  },
  {
    id: 3,
    title: "The attachment",
    start: 22,
    end: 36,
    still: 32,
    description:
      "The opened message reveals an attached file. The file lifts away from the message while the inbox recedes.",
    beats: [
      fact(
        "But the message itself\nwasn't the dangerous part.",
        22.3,
        28.7,
        "GAO-181 p.1: computers unaffected unless attachment opened and allowed to run.",
      ),
      fact("The attachment was.", 29, 36, "GAO-181 p.1: malicious attachment."),
    ],
  },
  {
    id: 4,
    title: "Opened",
    start: 36,
    end: 49,
    still: 42,
    description:
      "The attachment opens and a conceptual program pulse starts inside the computer. Merely receiving or reading the email does not start it.",
    beats: [
      fact(
        "Once it was opened,\nthe worm began to act.",
        36.4,
        42.4,
        "GAO-181 p.1: attachment opened and allowed to run; owner retains wording, visual explicitly depicts this attachment execution.",
      ),
      fact(
        "And it didn't stay\non one computer.",
        42.8,
        49,
        "GAO-181 pp.1-2: outgoing copies.",
      ),
    ],
  },
  {
    id: 5,
    title: "One becomes many",
    start: 49,
    end: 65,
    still: 59,
    description:
      "An Outlook address book unfolds from the computer. Contact rows become connection points; envelopes travel outward.",
    beats: [
      fact(
        "It used Microsoft Outlook\nto find saved contacts.",
        49.4,
        57,
        "GAO-181 p.1: Outlook address books.",
      ),
      fact(
        "And sent copies of itself\nthrough the address book.",
        57.3,
        65,
        "GAO-181 p.1: entries receive copies.",
      ),
    ],
  },
  {
    id: 6,
    title: "The scale explodes",
    start: 65,
    end: 81,
    still: 76,
    description:
      "The camera pulls back from the first computer to a layered network of inboxes. Incoming copies are envelopes, not automatic infections; further waves illustrate the possible cycle.",
    beats: [
      fact(
        "One infected computer\ncould reach an entire address book.",
        65.3,
        73,
        "GAO-181 p.1: all address-book entries targeted.",
      ),
      fact(
        "And every new copy\ncould start the cycle again.",
        73.3,
        81,
        "GAO-181 pp.1-2: conditional propagation, not automatic execution.",
      ),
    ],
  },
  {
    id: 7,
    title: "Across the world",
    start: 81,
    end: 97,
    still: 92,
    description:
      "Network points settle onto a recognizable world map. Envelopes multiply for a few seconds. Their positions and numbers are illustrative, not exact routes or totals.",
    beats: [
      fact(
        "The message crossed\ncompanies, cities, and borders.",
        81.4,
        88,
        "GAO-181 pp.2-4: international spread and diverse institutions.",
      ),
      fact(
        "Within hours,\norganizations around the world\nwere fighting the same outbreak.",
        88.4,
        97,
        "GAO-181 pp.2-4: May 4 spread and response.",
      ),
    ],
  },
  {
    id: 8,
    title: "The question",
    start: 97,
    end: 107,
    still: 102,
    description:
      "All map activity freezes. The world darkens behind one question.",
    beats: [bridge("How did one email\nget this far?", 98, 106.5)],
  },
  {
    id: 9,
    title: "Back inside",
    start: 107,
    end: 120,
    still: 117,
    description:
      "The camera dives from the world into the network, then an organization, then the original computer and its inbox.",
    beats: [bridge("The answer begins\nback inside the inbox.", 115, 120)],
  },
  {
    id: 10,
    title: "Why people opened it",
    start: 120,
    end: 134,
    still: 129,
    description:
      "The original email returns. A familiar-contact silhouette is visually connected to the sender row; no fictional sender name or dialogue is supplied.",
    beats: [
      fact(
        "The email could arrive\nfrom someone you knew.",
        120.4,
        127,
        "GAO-181 p.1: appeared to come from a known sender.",
      ),
      bridge(
        "That made curiosity\nmuch easier to trust.",
        127.4,
        134,
        "Interpretation of the known-sender mechanism, not a victim quotation or claim about every recipient.",
      ),
    ],
  },
  {
    id: 11,
    title: "The address book",
    start: 134,
    end: 149,
    still: 144,
    description:
      "The saved address book slides out from the same computer. Contact rows become outgoing mail, revealing how the next recipients were selected.",
    beats: [
      fact(
        "Then the worm found\nthe saved address books.",
        134.4,
        141,
        "GAO-181 p.1: searches address books.",
      ),
      fact(
        "The computer already knew\nwho to send the next copies to.",
        141.4,
        149,
        "GAO-181 p.1: preexisting entries supply destinations; no claim of human intent.",
      ),
    ],
  },
  {
    id: 12,
    title: "More than email",
    start: 149,
    end: 163,
    still: 158,
    description:
      "The camera follows an outgoing file back into local storage. Some file tiles become torn or faded; undamaged tiles remain.",
    beats: [
      fact(
        "And the damage wasn't limited\nto email.",
        149.4,
        155,
        "GAO-181 p.2: file damage.",
      ),
      fact(
        "Files on infected computers\ncould be damaged too.",
        155.4,
        163,
        "GAO-181 p.2: selected file types overwritten or replaced.",
      ),
    ],
  },
  {
    id: 13,
    title: "Infrastructure under strain",
    start: 163,
    end: 178,
    still: 173,
    description:
      "The view pulls back from the file computer to an organization mail room. Copies pile up in queues, activity indicators turn amber, and one mail lane goes dark.",
    beats: [
      fact(
        "The flood of copies\nbecame a problem of its own.",
        163.4,
        170,
        "GAO-181 pp.1,4,7: message volume and disruption.",
      ),
      fact(
        "Email systems slowed,\nfilled up, or were taken offline.",
        170.4,
        178,
        "GAO-181 pp.4-8: overloaded and disconnected systems.",
      ),
    ],
  },
  {
    id: 14,
    title: "Health and Human Services",
    start: 178,
    end: 192,
    still: 186,
    description:
      "A generic institutional building emerges from the mail infrastructure. A mass of envelopes recedes as the documented HHS count takes over the screen.",
    beats: [
      fact(
        "At the U.S. Department\nof Health and Human Services alone—",
        178.3,
        183,
        "GAO-181 p.7: the affected institution is HHS.",
      ),
      fact(
        "about 3 million malicious messages.",
        183.2,
        188,
        "GAO-181 p.7: approximate HHS count, not global total.",
      ),
      fact(
        "Some email services there\nwere disrupted for days.",
        188.2,
        192,
        "GAO-181 p.7: some components up to six days.",
      ),
    ],
  },
  {
    id: 15,
    title: "NASA's files",
    start: 192,
    end: 203,
    still: 195,
    description:
      "Mail sheets become a generic file archive, without NASA branding. Some damaged files regain their pages; others remain visibly incomplete. Tile counts are symbolic, not measured recovery proportions.",
    beats: [
      fact(
        "At NASA,\nat least 1,000 files were damaged.",
        192.3,
        197.2,
        "GAO-181 p.7: NASA lower bound.",
      ),
      fact(
        "Some were restored.",
        197.4,
        200,
        "GAO-181 p.7: some recovered from backups.",
      ),
      fact(
        "Others were not.",
        200.2,
        203,
        "GAO-181 p.7: others not recovered as reported, no claim that later recovery was impossible.",
      ),
    ],
  },
  {
    id: 16,
    title: "The cleanup",
    start: 203,
    end: 216,
    still: 212,
    description:
      "The damaged archive becomes quiet. Selected restored files travel back into the original computer, while unavailable files recede into shadow. A connection and ordinary mail flow gradually return. This is conceptual recovery, not a technical procedure.",
    beats: [
      fact(
        "Stopping the spread\nwas only the beginning.",
        203.4,
        209,
        "GAO-181 pp.7-8: repair after containment.",
      ),
      fact(
        "Teams still had to clean systems,\nrestore files, and bring email back.",
        209.3,
        216,
        "GAO-181 pp.7-9: reloads, recovery, mail restoration.",
      ),
    ],
  },
  {
    id: 17,
    title: "Trust",
    start: 216,
    end: 229,
    still: 226,
    description:
      "The restored computer shows the original message. Surrounding hardware falls into shadow as the word trust fills the open space.",
    beats: [
      bridge("The technology mattered.", 216.3, 220),
      bridge("But so did something much simpler:", 220.2, 224),
      bridge(
        "trust.",
        224.2,
        229,
        "Editorial synthesis of known-sender social engineering, not a measured causal share.",
      ),
    ],
  },
  {
    id: 18,
    title: "Then and now",
    start: 229,
    end: 240,
    still: 238,
    description:
      "The old screen becomes a modern, unbranded phone. The same envelope motif connects the two eras without depicting an actual modern incident.",
    beats: [
      bridge("The tools have changed.", 229.3, 233),
      bridge("The trick hasn't disappeared.", 233.2, 236),
      bridge(
        "Make someone trust the message.\nMake them act.",
        236.2,
        240,
        "Defensive recognition of a persuasion pattern, not operational advice.",
      ),
    ],
  },
  {
    id: 19,
    title: "One message",
    start: 240,
    end: 252,
    still: 248.5,
    description:
      "The modern device recedes into the original computer. The closing words appear one at a time. The computer and title fade into black.",
    beats: [
      bridge("One message.", 240.2, 242.3),
      bridge("One moment of trust.", 242.5, 244.6),
      bridge("A worldwide lesson.", 244.8, 247),
      fact(
        "ILOVEYOU\n2000",
        247.2,
        250,
        "GAO-181 pp.1-2: outbreak identity and year.",
      ),
      bridge("Cyber History Lab", 250.1, 251.7),
    ],
  },
];
export const REQUIRED_KEYFRAMES = [2, 3, 6, 7, 8, 11, 14, 15, 17, 19];
// Additional editorial evidence, separate from the nineteen accessible chapters.
export const POLISH_KEYFRAMES: [string, number][] = [
  ["Historical date", 1.5],
  ["Date / opening", 4],
  ["ILOVEYOU inbox", 16],
  ["Attachment", 31],
  ["Ten inboxes", 62],
  ["Large network", 75],
  ["World", 92],
  ["Question", 102],
  ["Dive-back inbox", 117],
  ["Address book", 137],
  ["Contacts become nodes", 143],
  ["Local file damage", 158],
  ["Mail queue builds", 167],
  ["Mail overload", 174],
  ["HHS building", 181.4],
  ["About 3 million", 186],
  ["Windows become files", 191.4],
  ["NASA damaged", 196],
  ["Some restored", 199.4],
  ["Others unavailable", 201.5],
  ["Aftermath pause", 206],
  ["Files return", 211.5],
  ["Trust", 226],
  ["Modern mid-state", 230.9],
  ["Modern final", 238],
  ["One message", 241.3],
  ["ILOVEYOU / 2000", 248.5],
  ["Cyber History Lab", 251],
];
export const POLISH_AUDIT_TIMES = [
  ...CHAPTERS.slice(1).map((c) => c.start),
  140,
  148,
  155,
  160,
  180.8,
  183.2,
  190.4,
  197.4,
  200.2,
  207,
  209.3,
  212,
  214,
  224.2,
  230.9,
  232.8,
  242,
  247.2,
  250.1,
  251.4,
];
export const TRANSITION_TIMES = [
  21, 23, 35, 37, 48, 50, 64, 66, 80, 82, 96, 98, 106, 108, 110, 112, 114, 116,
  119, 121, 133, 135, 148, 150, 162, 164, 177, 179, 191, 193, 202, 204, 215,
  217, 228, 230, 233, 239, 241, 251,
];
export const chapterAt = (t: number) =>
  CHAPTERS.find((s) => t >= s.start && t < s.end) ?? CHAPTERS[18];
