const video = document.querySelector("video"),
  play = document.querySelector("#play"),
  reduced = document.querySelector("#reduced"),
  sound = document.querySelector("#sound"),
  captions = document.querySelector("#captions"),
  error = document.querySelector("#error");
const query = new URLSearchParams(location.search),
  preference = matchMedia("(prefers-reduced-motion: reduce)");
let captionOn = query.get("captions") === "on",
  changing = false;
video.muted = query.get("sound") === "off";
const reflect = () => {
  play.textContent = video.paused ? "Play" : "Pause";
  sound.textContent = video.muted ? "Sound off" : "Sound on";
  sound.setAttribute("aria-pressed", String(!video.muted));
  captions.textContent = captionOn ? "Captions on" : "Captions off";
  captions.setAttribute("aria-pressed", String(captionOn));
  if (video.textTracks[0])
    video.textTracks[0].mode = captionOn ? "showing" : "hidden";
};
const start = async () => {
  try {
    await video.play();
    error.hidden = true;
  } catch {
    error.hidden = false;
  }
};
const mode = async () => {
  if (changing) return;
  changing = true;
  play.disabled = true;
  const position = video.currentTime;
  video.pause();
  video.src = reduced.checked
    ? "iloveyou-narrated-reduced.mp4"
    : "iloveyou-narrated-web.mp4";
  try {
    await new Promise((resolve, reject) => {
      const ok = () => {
          cleanup();
          resolve();
        },
        bad = () => {
          cleanup();
          reject(new Error("Media unavailable"));
        };
      const timer = setTimeout(bad, 15000);
      const cleanup = () => {
        clearTimeout(timer);
        video.removeEventListener("loadedmetadata", ok);
        video.removeEventListener("error", bad);
      };
      video.addEventListener("loadedmetadata", ok);
      video.addEventListener("error", bad);
      video.load();
    });
    video.currentTime = Math.min(position, video.duration);
    reflect();
  } catch {
    error.hidden = false;
  } finally {
    changing = false;
    play.disabled = false;
  }
};
play.addEventListener("click", () => (video.paused ? start() : video.pause()));
document.querySelector("#replay").addEventListener("click", () => {
  video.currentTime = 0;
  start();
});
sound.addEventListener("click", () => {
  video.muted = !video.muted;
  reflect();
});
captions.addEventListener("click", () => {
  captionOn = !captionOn;
  reflect();
});
for (const event of ["play", "pause", "volumechange", "loadedmetadata"])
  video.addEventListener(event, reflect);
video.addEventListener("error", () => (error.hidden = false));
video.textTracks.addEventListener("addtrack", reflect);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) video.pause();
});
reduced.addEventListener("change", mode);
preference.addEventListener("change", (e) => {
  if (e.matches) {
    reduced.checked = true;
    mode();
  }
});
try {
  const response = await fetch("manifest.json");
  if (!response.ok) throw new Error("Manifest unavailable");
  const m = await response.json();
  if (
    m.schema_version !== "history-narrated-review-1.0.0" ||
    m.chapters.length !== 19
  )
    throw new Error("Invalid film manifest");
  const list = document.querySelector("#chapters"),
    toggle = document.querySelector("#chapters-toggle");
  toggle.addEventListener("click", () => {
    list.hidden = !list.hidden;
    toggle.setAttribute("aria-expanded", String(!list.hidden));
  });
  for (const c of m.chapters) {
    const b = document.createElement("button");
    b.textContent = `${Math.floor(c.start / 60)}:${String(c.start % 60).padStart(2, "0")} · ${c.title}`;
    b.addEventListener("click", () => {
      video.currentTime = c.start;
      start();
    });
    list.append(b);
  }
  reduced.checked = query.get("motion") === "reduce" || preference.matches;
  if (reduced.checked) await mode();
  reflect();
  document.body.dataset.ready = "true";
} catch {
  error.hidden = false;
}
