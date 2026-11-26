const video = document.querySelector("video");
const reduced = document.querySelector("#reduced");
const stillView = document.querySelector("#static-view");
const error = document.querySelector("#error");
let index = 0;
const renderText = (tag, text) => {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
};
try {
  const response = await fetch("manifest.json");
  if (!response.ok) throw new Error("Preview manifest unavailable");
  const manifest = await response.json();
  if (!(
    (manifest.schema_version === "history-connected-review-1.0.0" &&
      manifest.cues.length === 14 &&
      manifest.duration_seconds === 105) ||
    (manifest.schema_version === "history-connected-review-1.1.0" &&
      manifest.cues.length === 20 &&
      manifest.duration_seconds === 168 &&
      manifest.review_start === 105) ||
    (manifest.schema_version === "history-connected-review-1.2.0" &&
      manifest.cues.length === 27 &&
      manifest.duration_seconds === 240 &&
      manifest.review_start === 168)
  ))
    throw new Error("Unexpected preview manifest");
  const cues = manifest.cues;
  const startNew = manifest.review_start ?? 24;
  if (startNew === 168) {
    document.title = "ILOVEYOU — complete story draft";
    document.querySelector("#intro").textContent =
      "The full story now has its ending: the cost, the lessons, and the sources.";
    document.querySelector("#duration").textContent =
      "4 min · Silent · Final wording review still to come";
    document.querySelector("#start-new").textContent =
      "Watch the new ending (2:48)";
    document.querySelector("#remaining").textContent =
      "Complete story draft. Final wording, device checks, and app integration are still to come.";
  }
  if (startNew === 105) {
    document.querySelector("#intro").textContent =
      "The story now continues through damaged files, interrupted email, and the work of recovery.";
    document.querySelector("#duration").textContent =
      "2 min 48 sec · Silent · Wording is still a draft";
    document.querySelector("#start-new").textContent =
      "Watch the new part (1:45)";
    document.querySelector("#remaining").textContent =
      "The cost, bigger-picture lesson, and closing are still to come. This review is not yet integrated into the app.";
  }
  const updateStill = () => {
    const cue = cues[index];
    document.querySelector("#still").src = cue.still;
    document.querySelector("#still").alt = cue.description;
    document.querySelector("#still-caption").textContent =
      `${cue.title} ${cue.line}`;
    document.querySelector("#still-description").textContent = cue.description;
    document.querySelector("#position").textContent =
      `${index + 1} of ${cues.length}`;
    document.querySelector("#previous").disabled = index === 0;
    document.querySelector("#next").disabled = index === cues.length - 1;
  };
  const setMode = () => {
    video.pause();
    if (reduced.checked)
      index =
        video.currentTime >= manifest.duration_seconds
          ? cues.length - 1
          : Math.max(
              0,
              cues.findIndex(
                (c) =>
                  video.currentTime >= c.start && video.currentTime < c.end,
              ),
            );
    else video.currentTime = cues[index].start;
    stillView.hidden = !reduced.checked;
    video.hidden = reduced.checked;
    updateStill();
  };
  reduced.checked = matchMedia("(prefers-reduced-motion: reduce)").matches;
  reduced.addEventListener("change", setMode);
  document.querySelector("#previous").addEventListener("click", () => {
    index = Math.max(0, index - 1);
    updateStill();
  });
  document.querySelector("#next").addEventListener("click", () => {
    index = Math.min(cues.length - 1, index + 1);
    updateStill();
  });
  const playFrom = async (time) => {
    if (reduced.checked) {
      index = Math.max(
        0,
        cues.findIndex((c) => time >= c.start && time < c.end),
      );
      updateStill();
      return;
    }
    video.currentTime = time;
    try {
      await video.play();
    } catch {
      error.hidden = false;
    }
  };
  document
    .querySelector("#start-new")
    .addEventListener("click", () => playFrom(startNew));
  document
    .querySelector("#replay")
    .addEventListener("click", () => playFrom(0));
  video.addEventListener("error", () => {
    error.hidden = false;
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) video.pause();
  });
  for (const cue of cues) {
    const item = document.createElement("li");
    item.append(
      renderText("h2", cue.title),
      renderText("p", cue.line),
      renderText("p", cue.description),
    );
    const img = document.createElement("img");
    img.src = cue.still;
    img.alt = cue.description;
    img.loading = "lazy";
    item.append(img);
    document.querySelector("#transcript-list").append(item);
  }
  setMode();
  document.body.dataset.ready = "true";
} catch {
  error.hidden = false;
  error.textContent =
    "The preview did not finish loading. Please reload the page.";
}
