import {
  AbsoluteFill,
  Audio,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CinematicFilm } from "./CinematicFilm";
import { NARRATION, narratedChapterAt, visualTimeAt } from "./narration";

export function NarratedFilm({
  reducedMotion = false,
}: {
  reducedMotion?: boolean;
}) {
  const seconds = useCurrentFrame() / useVideoConfig().fps;
  const chapter = narratedChapterAt(seconds);
  return (
    <AbsoluteFill style={{ background: "black" }}>
      {!(reducedMotion && seconds >= NARRATION.duration - 1) && (
        <CinematicFilm
          time={reducedMotion ? chapter.still : visualTimeAt(seconds)}
        />
      )}
      <Audio src={staticFile("narration/max-mastered.wav")} />
    </AbsoluteFill>
  );
}
