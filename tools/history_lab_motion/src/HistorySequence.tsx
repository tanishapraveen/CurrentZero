import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { Network, World } from "./Scenes";
import { mix, ramp, sceneState } from "./motion";
import { copyIndex, SHOT_STARTS, STORY_COPY } from "./copy";

export function HistorySequence() {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const state = sceneState(t);
  const opening = 1 - ramp(t, 2.8, 3.5);
  const shot = copyIndex(t);
  const copy = STORY_COPY[shot];
  const panelOpacity = ramp(t, SHOT_STARTS[shot], SHOT_STARTS[shot] + 0.2);
  return (
    <AbsoluteFill
      style={{
        background: "#07141e",
        color: "#f4ead5",
        fontFamily: "Arial, sans-serif",
        overflow: "hidden",
      }}
    >
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(ellipse at 50% 46%, #254843 0%, #112930 40%, #07141e 76%)",
        }}
      />
      <World
        t={t}
        opacity={state.mapOpacity}
        scale={state.mapScale}
        dim={state.titleOpacity}
      />
      <Network t={t} opacity={state.networkOpacity} />
      <AbsoluteFill
        style={{
          boxShadow: "inset 0 0 180px 30px #02091180",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 100,
          top: 72,
          fontSize: 17,
          letterSpacing: 6,
          color: "#c3d1c4",
          opacity: 1 - ramp(t, 21.5, 22.5),
        }}
      >
        HISTORY LAB <span style={{ opacity: 0.45, padding: "0 22px" }}>/</span>{" "}
        ILOVEYOU
      </div>
      <div
        style={{
          position: "absolute",
          right: 100,
          top: 72,
          fontSize: 16,
          letterSpacing: 3,
          color: "#c3d1c4",
          opacity: opening,
        }}
      >
        04 MAY 2000
      </div>
      {shot !== 4 && (
        <div
          style={{
            position: "absolute",
            left: 96,
            right: 96,
            bottom: 70,
            padding: "24px 34px 25px",
            borderRadius: 16,
            borderLeft: "5px solid #dfbf79",
            background: "#07141ef2",
            boxShadow: "0 8px 32px #02091166",
            opacity: panelOpacity,
            transform: `translateY(${mix(8, 0, panelOpacity)}px)`,
          }}
        >
          <div
            style={{
              fontFamily: "Georgia, serif",
              fontSize: 52,
              lineHeight: 1.12,
            }}
          >
            {copy.caption}
          </div>
          <div style={{ fontSize: 31, color: "#dae4dc", marginTop: 12 }}>
            {copy.line}
          </div>
        </div>
      )}
      <div
        style={{
          position: "absolute",
          left: 290,
          right: 290,
          top: 397,
          textAlign: "center",
          opacity: state.titleOpacity,
          transform: `translateY(${mix(18, 0, ramp(t, 15.5, 16.3))}px)`,
        }}
      >
        <div
          style={{
            fontSize: 17,
            letterSpacing: 7,
            color: "#d9bc80",
            marginBottom: 30,
          }}
        >
          WAIT A SECOND...
        </div>
        <div
          style={{
            fontFamily: "Georgia, serif",
            fontSize: 76,
            lineHeight: 1.12,
            maxWidth: 1000,
            margin: "0 auto",
          }}
        >
          {STORY_COPY[4].caption}
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 36,
          left: 100,
          right: 100,
          display: "flex",
          justifyContent: "space-between",
          fontSize: 20,
          letterSpacing: 0.5,
          color: "#b8c7c3",
          opacity: 0.8 * (1 - ramp(t, 21.5, 22.5)),
        }}
      >
        <span>
          {shot === 3
            ? "Email pictures show the idea, not exact places or numbers."
            : "A re-created scene, not a real recording."}
        </span>
        <span>01 / THE MESSAGE</span>
      </div>
    </AbsoluteFill>
  );
}
