import { Composition } from "remotion";
import { HistorySequence } from "./HistorySequence";
import { DURATION } from "./motion";
import { ConnectedHistorySequence } from "./MechanismSequence";
import { CONNECTED_DURATION } from "./continuation";
import { RecoveryHistorySequence } from "./RecoverySequence";
import { RECOVERY_DURATION } from "./recovery";
import { ClosingHistorySequence } from "./ClosingSequence";
import { CLOSING_DURATION } from "./closing";
import { CinematicFilm } from "./cinematic/CinematicFilm";
import { CINEMATIC_DURATION } from "./cinematic/script";
import { NarratedFilm } from "./cinematic/NarratedFilm";
import { NARRATED_DURATION } from "./cinematic/narration";

export function Root() {
  return (
    <>
      <Composition
        id="HistoryNarrated30"
        component={NarratedFilm}
        defaultProps={{ reducedMotion: false }}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={NARRATED_DURATION * 30}
      />
      <Composition
        id="HistoryNarratedReduced30"
        component={NarratedFilm}
        defaultProps={{ reducedMotion: true }}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={NARRATED_DURATION * 30}
      />
      <Composition
        id="HistoryCinematic30"
        component={CinematicFilm}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={CINEMATIC_DURATION * 30}
      />
      <Composition
        id="HistoryClosing30"
        component={ClosingHistorySequence}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={CLOSING_DURATION * 30}
      />
      <Composition
        id="HistoryRecovery30"
        component={RecoveryHistorySequence}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={RECOVERY_DURATION * 30}
      />
      <Composition
        id="HistoryConnected30"
        component={ConnectedHistorySequence}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={CONNECTED_DURATION * 30}
      />
      <Composition
        id="HistoryLab30"
        component={HistorySequence}
        width={1920}
        height={1080}
        fps={30}
        durationInFrames={DURATION * 30}
      />
      <Composition
        id="HistoryLab60"
        component={HistorySequence}
        width={1920}
        height={1080}
        fps={60}
        durationInFrames={DURATION * 60}
      />
    </>
  );
}
