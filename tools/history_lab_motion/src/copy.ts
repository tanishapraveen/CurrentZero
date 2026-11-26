// Shared by the rendered captions and the accessible Flutter manifest.
// Rewording only: historical claim IDs stay bound to the approved source ledger.
export const STORY_COPY = [
  {
    caption: "You've got mail.",
    line: "May 4, 2000. A new message: ILOVEYOU.",
    description:
      "May 4, 2000. An email called ILOVEYOU arrives. This computer is a recreated example, not the first person's real inbox.",
  },
  {
    caption: "The trouble was in the email's file.",
    line: "Opening and running it could start the spread.",
    description:
      "An attachment is a file sent with an email. Opening and running this file could start the spread. Just receiving the email was not enough.",
  },
  {
    caption: "More copies. More inboxes.",
    line: "It sent copies to people in the user's email list.",
    description:
      "It sent copies to the person's email contacts: the people in their saved email list. More messages did not mean every person who received one was infected.",
  },
  {
    caption: "The emails kept coming.",
    line: "Copies reached people in different countries.",
    description:
      "Copies spread across countries. The growing crowd of email pictures shows the idea, not exact places, numbers or the order in which people received them.",
  },
  {
    caption: "How did one email get so far?",
    line: "Let's go back to the message.",
    description:
      "The emails fade and the map grows quiet. How did one email get so far? Let's go back to the message to find out.",
  },
  {
    caption: "Let's look inside.",
    line: "What made this email spread?",
    description:
      "We return to the same example inbox. The next chapter would explain the trick. This preview stops here, without opening or running any file.",
  },
] as const;

export const SHOT_STARTS = [0, 3.5, 7, 11, 15.5, 19.5] as const;
export function copyIndex(t: number) {
  let index = 0;
  for (let i = 1; i < SHOT_STARTS.length; i++) {
    if (t >= SHOT_STARTS[i]) index = i;
  }
  return index;
}
