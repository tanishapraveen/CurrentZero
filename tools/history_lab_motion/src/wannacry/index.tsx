import { registerRoot, Composition } from "remotion";
import { WannaCryProof } from "./Proof";
import { PROOF_SECONDS, PROOF_FPS } from "./state";
function WannaCryRoot() {
  return (
    <>
      <Composition
        id="WannaCryProof"
        component={WannaCryProof}
        defaultProps={{ reducedMotion: false }}
        width={1920}
        height={1080}
        fps={PROOF_FPS}
        durationInFrames={PROOF_SECONDS * PROOF_FPS}
      />
      <Composition
        id="WannaCryProofReduced"
        component={WannaCryProof}
        defaultProps={{ reducedMotion: true }}
        width={1920}
        height={1080}
        fps={PROOF_FPS}
        durationInFrames={PROOF_SECONDS * PROOF_FPS}
      />
    </>
  );
}
registerRoot(WannaCryRoot);
