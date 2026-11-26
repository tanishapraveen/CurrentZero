const film = document.querySelector("#film");
const reduced = document.querySelector("#reduced");
const status = document.querySelector("#status");
let switching = false;
async function loadMode(value) {
  if (switching) return;
  switching = true;
  reduced.disabled = true;
  const position = film.currentTime || 0;
  film.pause();
  try {
    const ready = new Promise((resolve, reject) => {
      const cleanup = () => {
        clearTimeout(timer);
        film.removeEventListener("loadedmetadata", success);
        film.removeEventListener("error", failure);
      };
      const success = () => {
        cleanup();
        resolve();
      };
      const failure = () => {
        cleanup();
        reject(new Error("Video unavailable"));
      };
      const timer = setTimeout(failure, 12000);
      film.addEventListener("loadedmetadata", success);
      film.addEventListener("error", failure);
    });
    film.src = value ? "wannacry-proof-reduced.mp4" : "wannacry-proof.mp4";
    film.load();
    await ready;
    film.currentTime = Math.min(position, film.duration);
    status.textContent = value
      ? "Reduced motion · Press Play to continue"
      : "Motion version · Press Play to continue";
  } catch {
    status.textContent =
      "Video unavailable. Use the complete visual explanation below.";
  } finally {
    switching = false;
    reduced.disabled = false;
  }
}
document.querySelector("#replay").addEventListener("click", () => {
  film.currentTime = 0;
  film.play().catch(() => {
    status.textContent = "Press the video Play button to begin.";
  });
});
reduced.addEventListener("change", () => void loadMode(reduced.checked));
film.addEventListener("error", () => {
  status.textContent =
    "Video unavailable. Use the complete visual explanation below.";
  switching = false;
  reduced.disabled = false;
});
film.addEventListener("ended", () => {
  status.textContent = "Proof complete · Ready for your review";
});
document.addEventListener("visibilitychange", () => {
  if (document.hidden) film.pause();
});
window.addEventListener("pagehide", () => film.pause());
const preference = window.matchMedia("(prefers-reduced-motion: reduce)");
if (preference.matches) {
  reduced.checked = true;
  void loadMode(true);
}
fetch("manifest.json")
  .then((r) => {
    if (!r.ok) throw new Error("Manifest unavailable");
    return r.json();
  })
  .then((manifest) => {
    const list = document.querySelector("#transcript");
    for (const beat of manifest.beats) {
      const item = document.createElement("li");
      const label = document.createElement("strong");
      label.textContent = `${beat.start}–${beat.end}s: ${beat.label} `;
      item.append(label, document.createTextNode(beat.description));
      list.append(item);
    }
    document.body.dataset.ready = "true";
  })
  .catch(() => {
    status.textContent =
      "Description manifest unavailable. Refresh this local review.";
  });
