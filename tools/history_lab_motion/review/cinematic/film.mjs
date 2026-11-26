const video = document.querySelector("video");
const reduced = document.querySelector("#reduced");
const play = document.querySelector("#play");
const err = document.querySelector("#error");
let index = 0;
const paragraph = (text) => {
  const p = document.createElement("p");
  p.textContent = text;
  return p;
};
try {
  const response = await fetch("manifest.json");
  if (!response.ok) throw new Error("Missing film manifest");
  const manifest = await response.json();
  if (
    manifest.schema_version !== "history-cinematic-review-1.0.0" ||
    manifest.duration_seconds !== 252 ||
    manifest.chapters.length !== 19
  )
    throw new Error("Unexpected film version");
  const scenes = manifest.chapters;
  const showStill = () => {
    const c = scenes[index];
    document.querySelector("#still").src = c.still_file;
    document.querySelector("#still").alt = c.description;
    document.querySelector("#still-title").textContent = c.title;
    document
      .querySelector("#still-script")
      .replaceChildren(...c.beats.map((b) => paragraph(b.text)));
    document.querySelector("#still-description").textContent = c.description;
    document.querySelector("#position").textContent =
      `${index + 1} of ${scenes.length}`;
    document.querySelector("#previous").disabled = index === 0;
    document.querySelector("#next").disabled = index === scenes.length - 1;
  };
  const mode = () => {
    video.pause();
    if (reduced.checked)
      index = Math.max(
        0,
        scenes.findLastIndex((c) => c.start <= video.currentTime),
      );
    else video.currentTime = scenes[index].start;
    video.hidden = reduced.checked;
    document.querySelector("#static-view").hidden = !reduced.checked;
    play.hidden = reduced.checked;
    showStill();
  };
  const query = new URLSearchParams(location.search);
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  reduced.checked = query.get("motion") === "reduce" || preference.matches;
  reduced.addEventListener("change", mode);
  preference.addEventListener("change", (e) => {
    if (e.matches) {
      reduced.checked = true;
      mode();
    }
  });
  const start = async () => {
    try {
      await video.play();
    } catch {
      err.hidden = false;
    }
  };
  play.addEventListener("click", () =>
    video.paused ? start() : video.pause(),
  );
  video.addEventListener("play", () => {
    play.textContent = "Pause";
  });
  video.addEventListener("pause", () => {
    play.textContent = "Play";
  });
  video.addEventListener("error", () => {
    err.hidden = false;
  });
  document.querySelector("#replay").addEventListener("click", () => {
    index = 0;
    video.currentTime = 0;
    reduced.checked ? showStill() : start();
  });
  document.querySelector("#previous").addEventListener("click", () => {
    index = Math.max(0, index - 1);
    showStill();
  });
  document.querySelector("#next").addEventListener("click", () => {
    index = Math.min(scenes.length - 1, index + 1);
    showStill();
  });
  const chapters = document.querySelector("#chapters"),
    toggle = document.querySelector("#chapters-toggle");
  toggle.addEventListener("click", () => {
    chapters.hidden = !chapters.hidden;
    toggle.setAttribute("aria-expanded", String(!chapters.hidden));
  });
  for (const [i, c] of scenes.entries()) {
    const button = document.createElement("button");
    button.textContent = `${Math.floor(c.start / 60)}:${String(c.start % 60).padStart(2, "0")} · ${c.title}`;
    button.addEventListener("click", () => {
      index = i;
      video.currentTime = c.start;
      reduced.checked ? showStill() : start();
    });
    chapters.append(button);
  }
  mode();
  document.body.dataset.ready = "true";
} catch {
  err.hidden = false;
}
