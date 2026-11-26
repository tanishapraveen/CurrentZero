import {
  AbsoluteFill,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Hospital } from "./Hospital";
import { WorkScreen, WarningPanel } from "./Objects";
import { TransformingRecord } from "./TransformingRecord";
import {
  stateAt,
  DOCUMENT,
  reducedLayers,
  CAPTIONS,
  captionOpacity,
} from "./state";

function World({ time, prefix }: { time: number; prefix: string }) {
  const s = stateAt(time);
  return (
    <g
      transform={`translate(${960 - s.x * s.scale} ${540 - s.y * s.scale}) scale(${s.scale})`}
    >
      {/* The room is unmounted only after paper covers every viewport edge. */}
      {s.roomVisible ? (
        <g data-layer="physical-workplace">
          <g style={{ filter: `saturate(${s.environmentSaturation})` }}>
            <Hospital
              time={s.normalTime}
              interrupted={s.interruption}
              drift={s.x - 960}
              prefix={prefix}
            />
          </g>
          <WorkScreen time={s.normalTime} warning={s.interruption} />
        </g>
      ) : null}
      {/* Not a floating overlay: one fixed world-space record inside the screen. */}
      {s.documentVisible ? (
        <g
          transform={`translate(${DOCUMENT.x} ${DOCUMENT.y}) scale(${DOCUMENT.scale})`}
        >
          <TransformingRecord t={s.t} />
        </g>
      ) : null}
      {/* At return, the screen covers the paper completely before unmounting it. */}
      {s.roomVisible ? (
        <WarningPanel warning={s.interruption} takeover={s.takeover} />
      ) : null}
    </g>
  );
}
function Captions({ time }: { time: number }) {
  const positions = {
    date: { x: 960, y: 67, size: 44, fill: "#17394f", anchor: "middle" },
    locked: { x: 960, y: 138, size: 66, fill: "#963f3a", anchor: "middle" },
    readable: { x: 230, y: 83, size: 44, fill: "#287d8e", anchor: "start" },
    encrypted: { x: 960, y: 441, size: 78, fill: "#17394f", anchor: "middle" },
    information: {
      x: 960,
      y: 521,
      size: 38,
      fill: "#35596e",
      anchor: "middle",
    },
    unreadable: { x: 960, y: 581, size: 38, fill: "#35596e", anchor: "middle" },
    ransomware: { x: 960, y: 139, size: 65, fill: "#17394f", anchor: "middle" },
    payment: { x: 960, y: 919, size: 42, fill: "#254a60", anchor: "middle" },
  } as const;
  return (
    <g data-layer="owner-captions">
      {CAPTIONS.map((c) => {
        const opacity = captionOpacity(time, c.start, c.end);
        if (opacity === 0) return null;
        const p = positions[c.kind];
        return (
          <g key={c.kind} opacity={opacity}>
            {c.kind === "payment" ? (
              <rect
                x="538"
                y="868"
                width="844"
                height="126"
                rx="12"
                fill="#f6fafc"
                fillOpacity=".96"
              />
            ) : null}
            {c.lines.map((line, i) => (
              <text
                key={line}
                x={p.x}
                y={p.y + i * (c.kind === "date" ? 42 : 55)}
                textAnchor={p.anchor}
                fontSize={c.kind === "date" && i === 1 ? 28 : p.size}
                fontWeight={
                  c.kind === "information" ||
                  c.kind === "unreadable" ||
                  c.kind === "payment" ||
                  i === 1
                    ? 400
                    : 700
                }
                letterSpacing={c.kind === "date" && i === 0 ? 3 : 0}
                fill={p.fill}
              >
                {line}
              </text>
            ))}
          </g>
        );
      })}
    </g>
  );
}
export function WannaCryProof({
  reducedMotion = false,
}: {
  reducedMotion?: boolean;
}) {
  const { fps } = useVideoConfig();
  const time = useCurrentFrame() / fps;
  return (
    <AbsoluteFill style={{ background: "#eaf2f6", overflow: "hidden" }}>
      <style>{`@font-face{font-family:HistorySans;src:url('${staticFile("wannacry/roboto-regular.ttf")}')}@font-face{font-family:HistorySans;src:url('${staticFile("wannacry/roboto-bold.ttf")}');font-weight:700}`}</style>
      <svg
        viewBox="0 0 1920 1080"
        width="1920"
        height="1080"
        style={{ fontFamily: "HistorySans, sans-serif" }}
      >
        {reducedMotion ? (
          reducedLayers(time).map((layer, i) => (
            <g key={layer.sample} opacity={layer.opacity}>
              <World
                time={layer.sample}
                prefix={`reduced-${i}-${layer.sample}-`}
              />
            </g>
          ))
        ) : (
          <World time={time} prefix="normal-" />
        )}
        <Captions time={time} />
      </svg>
    </AbsoluteFill>
  );
}
