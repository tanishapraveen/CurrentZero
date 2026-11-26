import {
  AbsoluteFill,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CHAPTERS, chapterAt } from "./script";
import {
  C,
  Computer,
  Envelope,
  FileSheet,
  AddressBook,
  Institution,
} from "./Objects";
import {
  cameraAt,
  contactAt,
  executionAt,
  frozenWorldTime,
  mapAt,
  mix,
  computerAt,
  finalBlackAt,
  POSITIONS,
  ramp,
  windowAt,
} from "./state";
import { MAP_EMAILS } from "../motion";
import { MiddleJourney, DeviceEvolution } from "./Journey";

function Network({ t }: { t: number }) {
  const show = windowAt(t, 52, 116, 6);
  if (!show) return null;
  const spreadTime = t > 100 ? 80 : t;
  return (
    <g opacity={show}>
      {POSITIONS.map((p, i) => {
        const arrived = ramp(spreadTime, p.delay, p.delay + 3);
        return (
          <g key={i} opacity={arrived}>
            <path
              d={`M1330 435Q${p.x} 435 ${p.x} ${p.y - 70}`}
              fill="none"
              stroke={C.teal}
              strokeWidth={3}
              opacity={0.24}
              pathLength={1}
              strokeDasharray={1}
              strokeDashoffset={1 - arrived}
            />
            {i < 12 ? (
              <Computer x={p.x} y={p.y} size={p.depth} />
            ) : (
              <Envelope x={p.x} y={p.y} size={145} />
            )}
            <Envelope
              x={mix(1330, p.x, arrived)}
              y={mix(435, p.y - 80, arrived)}
              size={mix(22, 64, arrived)}
              opacity={1 - ramp(arrived, 0.85, 1)}
            />
            {i < 6 &&
              [0, 1, 2].map((n) => {
                const wave = ramp(
                  spreadTime,
                  70 + i * 0.6 + n,
                  76 + i * 0.6 + n,
                );
                return (
                  <Envelope
                    key={n}
                    x={mix(p.x, p.x + (n - 1) * 490, wave)}
                    y={mix(p.y, p.y + 580, wave)}
                    size={66}
                    opacity={wave * 0.8}
                  />
                );
              })}
          </g>
        );
      })}
    </g>
  );
}
function World({ t }: { t: number }) {
  const time = frozenWorldTime(t);
  const opacity = mapAt(t);
  if (!opacity) return null;
  const dive = ramp(t, 107, 113);
  const grow = ramp(t, 79, 85);
  return (
    <g
      opacity={opacity}
      transform={`translate(${mix(0, -1420, dive)} ${mix(0, -540, dive)}) translate(960 540) scale(${mix(0.82, 1, grow) * mix(1, 3.5, dive)}) translate(-960 -540)`}
    >
      <image
        href={staticFile("world.svg")}
        x={80}
        y={12}
        width={1760}
        height={1056}
        opacity={0.8}
      />
      {MAP_EMAILS.map((e, i) => {
        const birth = 83 + i * 0.19;
        const p = ramp(time, birth, birth + 0.95);
        // Illustrative screen positions only: no routes, arrows, counts or city pins.
        return (
          <Envelope
            key={e.id}
            x={e.x}
            y={mix(e.y + 16, e.y, p)}
            size={mix(12, 43 + (i % 4) * 7, p)}
            opacity={p * 0.88}
          />
        );
      })}
      <rect
        width={1920}
        height={1080}
        fill="#071820"
        opacity={ramp(t, 97, 99) * (1 - ramp(t, 107, 108)) * 0.7}
      />
    </g>
  );
}
function MapHandoff({ t }: { t: number }) {
  if (t <= 78.8 || t >= 86) return null;
  const p = ramp(t, 79, 85);
  const view = cameraAt(80);
  return (
    <g opacity={windowAt(t, 78.8, 86, 1)}>
      {MAP_EMAILS.slice(0, 30).map((e, i) => {
        const from = POSITIONS[i];
        return (
          <Envelope
            key={i}
            x={mix(view.x + (from.x - 1330) * view.scale, e.x, p)}
            y={mix(view.y + (from.y - 550) * view.scale, e.y, p)}
            size={mix(32, 47, p)}
            opacity={0.85}
          />
        );
      })}
    </g>
  );
}
function Attachment({ t }: { t: number }) {
  if (t <= 25 || t >= 40) return null;
  const lift = ramp(t, 26, 34);
  const open = ramp(t, 36.2, 38.7);
  return (
    <g
      opacity={windowAt(t, 25, 40, 2)}
      transform={`translate(${mix(1280, 1460, lift)} ${mix(550, 520, lift)}) scale(${mix(0.5, 2.2, lift)})`}
    >
      <ellipse cy={96} rx={68} ry={13} fill="#020c14" opacity={0.3} />
      <FileSheet opacity={1 - open} />
      <g opacity={open} transform={`scale(${mix(0.8, 1.5, open)})`}>
        <rect
          x={-72}
          y={-52}
          width={144}
          height={105}
          rx={8}
          fill="#183c3c"
          stroke={C.amber}
          strokeWidth={3}
        />
        <circle r={24} fill={C.amber} />
        <FileSheet size={0.25} />
        <path
          d="M-48 -24H-29M29 24H48M0 -38V-27M0 27V39"
          stroke={C.teal}
          strokeWidth={4}
        />
      </g>
    </g>
  );
}
function FilmText({ t }: { t: number }) {
  const chapter = chapterAt(t);
  const beat = chapter.beats.find((b) => t >= b.at && t < b.until);
  if (!beat) return null;
  const opacity = Math.min(
    ramp(t, beat.at, beat.at + 0.4),
    1 - ramp(t, beat.until - 0.3, beat.until),
  );
  const endTitle = chapter.id === 19 && beat.at >= 247.2;
  const centered = [1, 6, 7, 8, 13, 14].includes(chapter.id) || endTitle;
  const huge =
    beat.text === "trust." ||
    beat.text === "ILOVEYOU" ||
    beat.text === "The attachment was.";
  const statistic = beat.text === "about 3 million malicious messages.";
  const x = centered ? 960 : 115;
  const y =
    chapter.id === 7
      ? 770
      : chapter.id === 14
        ? statistic
          ? 385
          : 185
        : endTitle
          ? beat.text === "Cyber History Lab"
            ? 540
            : 485
          : [6, 13].includes(chapter.id)
            ? 135
            : [5, 10, 11].includes(chapter.id)
              ? 810
              : centered
                ? 466
                : huge
                  ? 400
                  : 325;
  const fontSize = statistic
    ? 140
    : huge
      ? beat.text === "trust."
        ? 176
        : 85
      : chapter.id === 8
        ? 94
        : chapter.id === 19
          ? beat.text === "Cyber History Lab"
            ? 58
            : 76
          : 58;
  const displayed =
    beat.text ===
    "Teams still had to clean systems,\nrestore files, and bring email back."
      ? "Teams still had to\nclean systems, restore files,\nand bring email back."
      : beat.text === "But so did something much simpler:"
        ? "But so did something\nmuch simpler:"
        : statistic
          ? "about\n3 million\nmalicious messages."
          : chapter.id === 15 && beat.text.startsWith("At NASA,")
            ? "At NASA, at least\n1,000 files were damaged."
            : beat.text;
  return (
    <g opacity={opacity}>
      {chapter.id === 6 && (
        <rect width={1920} height={340} fill="#06171f" opacity={0.58} />
      )}
      {/* Scene-specific negative space, never a persistent caption box. */}
      {chapter.id === 7 && (
        <rect
          x={0}
          y={700}
          width={1920}
          height={380}
          fill="url(#bottomShade)"
        />
      )}
      {(chapter.id === 8 || chapter.id === 14 || chapter.id === 19) && (
        <rect
          width={1920}
          height={1080}
          fill="#06171f"
          opacity={chapter.id === 14 && statistic ? 0.66 : 0.18}
        />
      )}
      <text
        x={x}
        y={y}
        textAnchor={centered ? "middle" : "start"}
        fontFamily="Georgia, 'Times New Roman', serif"
        fontSize={fontSize}
        letterSpacing={huge ? -2 : -0.8}
        fill={statistic || huge ? "#f3dfb0" : "#f0eadc"}
      >
        {displayed.split("\n").map((line, i) => (
          <tspan
            key={i}
            x={x}
            dy={i ? (statistic ? (i === 1 ? 170 : 95) : fontSize * 1.2) : 0}
            fontSize={statistic ? (i === 1 ? 192 : 65) : undefined}
          >
            {line}
          </tspan>
        ))}
      </text>
    </g>
  );
}
export function CinematicFilm({ time }: { time?: number } = {}) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = time ?? frame / fps;
  const view = cameraAt(t);
  const map = mapAt(t);
  const ending = ramp(t, 246, 247.2);
  const computerVisibility = computerAt(t) * (t >= 229 && t < 242 ? 0 : 1);
  return (
    <AbsoluteFill style={{ background: "#071820" }}>
      <svg viewBox="0 0 1920 1080" width="100%" height="100%">
        <defs>
          <radialGradient id="roomLight" cx="68%" cy="44%" r="75%">
            <stop stopColor="#22474a" />
            <stop offset="0.57" stopColor="#102b34" />
            <stop offset="1" stopColor="#040e17" />
          </radialGradient>
          <linearGradient id="bottomShade" x2="0" y2="1">
            <stop stopColor="#06131c" stopOpacity={0} />
            <stop offset="0.55" stopColor="#06131c" stopOpacity={0.96} />
          </linearGradient>
          <linearGradient id="leftShade">
            <stop stopColor="#06151d" />
            <stop offset="0.58" stopColor="#06151d" stopOpacity={0.96} />
            <stop offset="1" stopColor="#06151d" stopOpacity={0} />
          </linearGradient>
          <radialGradient id="vignette">
            <stop offset="0.53" stopColor="#020911" stopOpacity={0} />
            <stop offset="1" stopColor="#020911" stopOpacity={0.7} />
          </radialGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#roomLight)" />
        <g
          opacity={0.1}
          transform={`translate(${Math.sin(frozenWorldTime(t) / 50) * 12} 0)`}
        >
          {Array.from({ length: 18 }, (_, i) => (
            <path
              key={i}
              d={`M${i * 125} 0V1080`}
              stroke="#9daf9d"
              strokeWidth={0.6}
            />
          ))}
          {Array.from({ length: 11 }, (_, i) => (
            <path
              key={i}
              d={`M0 ${i * 110}H1920`}
              stroke="#9daf9d"
              strokeWidth={0.4}
            />
          ))}
        </g>
        <g
          opacity={(1 - map) * ramp(t, 3.4, 8) * mix(0.12, 1, ramp(t, 8, 9.5))}
          transform={`translate(${view.x} ${view.y}) scale(${view.scale}) translate(-1330 -550)`}
        >
          <Network t={t} />
          <Computer
            x={1330}
            y={630}
            open={Math.max(
              windowAt(t, 21, 49, 3),
              windowAt(t, 118, 164, 2),
              ramp(t, 211, 215),
            )}
            sender={windowAt(t, 121, 134, 2)}
            pulse={executionAt(t)}
            opacity={computerVisibility}
          />
          <Attachment t={t} />
          <AddressBook t={t} opacity={t < 120 ? contactAt(t) : 0} />
        </g>
        <World t={t} />
        <MapHandoff t={t} />
        <g
          transform={`translate(${mix(0, -500, ramp(t, 110, 115))} ${mix(0, -160, ramp(t, 110, 115))}) scale(${mix(0.3, 1.4, ramp(t, 109, 115))})`}
        >
          <Institution opacity={windowAt(t, 109, 115.5, 2)} />
        </g>
        <MiddleJourney t={t} />
        <DeviceEvolution t={t} />
        <rect width={1920} height={1080} fill="url(#vignette)" />
        {/* Left composition space is blended into the room, not a card or panel. */}
        {![1, 6, 7, 8, 13, 14, 19].includes(chapterAt(t).id) && (
          <rect
            width={1080}
            height={1080}
            fill="url(#leftShade)"
            opacity={0.94}
          />
        )}
        <rect
          width={1920}
          height={1080}
          fill="#02080e"
          opacity={ending * 0.9}
        />
        <FilmText t={t} />
        <rect
          width={1920}
          height={1080}
          fill="#000"
          opacity={finalBlackAt(t)}
        />
      </svg>
    </AbsoluteFill>
  );
}

// Static keyframes plus every scene's script are provided in the reduced-motion
// review player. Do not play this camera-driven composition for that mode.
export const CINEMATIC_SCRIPT_LINE_COUNT = CHAPTERS.reduce(
  (n, c) => n + c.beats.length,
  0,
);
