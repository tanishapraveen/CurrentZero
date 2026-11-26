import { staticFile } from "remotion";
import { C, Computer, Envelope, FileSheet } from "./Objects";
import {
  cameraAt,
  contactNodeAt,
  deviceMorphAt,
  journeyAt,
  mix,
  nasaFileAt,
  ramp,
  windowAt,
} from "./state";

// All coordinates are authored screen positions, not geographic or measured data.
const FILES = Array.from({ length: 15 }, (_, i) => ({
  x: 1175 + (i % 5) * 130,
  y: 382 + Math.floor(i / 5) * 190,
}));
const rackCell = (i: number) => ({
  x: 1070 + Math.floor(i / 7) * 250,
  y: 327 + (i % 7) * 70,
});
const windowCell = (i: number) => ({
  x: 620 + (i % 9) * 88,
  y: 520 + Math.floor(i / 9) * 66,
});

function Contacts({ t }: { t: number }) {
  const show = windowAt(t, 132, 151, 1.5);
  if (!show) return null;
  const release = ramp(t, 140, 145);
  return (
    <g opacity={show}>
      <g
        transform={`translate(1420 545) scale(${mix(0.85, 1, ramp(t, 132, 136))})`}
      >
        <g opacity={1 - release} transform={`scale(${mix(1, 0.5, release)} 1)`}>
          <path
            d="M-276 -274Q-145 -296 0 -262Q145 -296 276 -274V274Q145 247 0 279Q-145 247 -276 274Z"
            fill="#031017"
            transform="translate(14 20)"
            opacity=".5"
          />
          <path
            d="M-276 -274Q-145 -296 0 -262Q145 -296 276 -274V274Q145 247 0 279Q-145 247 -276 274Z"
            fill={C.cream}
            stroke="#a6b9a7"
            strokeWidth="4"
          />
          <path d="M0 -262V279" stroke="#9baf9b" strokeWidth="4" />
        </g>
        {Array.from({ length: 12 }, (_, i) => {
          const s = contactNodeAt(t, i),
            angle = (i / 12) * Math.PI * 2;
          const x = mix(i % 2 ? 55 : -223, Math.cos(angle) * 290, s.release);
          const y = mix(
            -207 + Math.floor(i / 2) * 84,
            Math.sin(angle) * 248,
            s.release,
          );
          return (
            <g key={i} opacity={s.present}>
              <path
                d={`M${x} ${y}Q${x + 140} ${y - 80} ${330 + (i % 3) * 30} ${-210 + i * 40}`}
                fill="none"
                stroke={C.teal}
                strokeWidth="2"
                opacity={s.release * 0.5}
                pathLength="1"
                strokeDasharray="1"
                strokeDashoffset={1 - s.send}
              />
              <g
                transform={`translate(${x} ${y})`}
                opacity={1 - ramp(t, 148 + i * 0.07, 150 + i * 0.07)}
              >
                <circle r={mix(18, 26, s.release)} fill={C.teal} />
                <circle cy="-5" r="6" fill={C.ink} />
                <path d="M-11 12Q-11 0 0 0Q11 0 11 12" fill={C.ink} />
                <path
                  d="M30 -5H156M30 10H125"
                  stroke="#687f71"
                  strokeWidth="5"
                  opacity={1 - s.release}
                />
              </g>
              <Envelope
                x={mix(x, 330 + (i % 3) * 30, s.send)}
                y={mix(y, -210 + i * 40, s.send)}
                size={mix(20, 52, s.send)}
                opacity={s.send * (1 - ramp(s.send, 0.9, 1))}
              />
            </g>
          );
        })}
      </g>
    </g>
  );
}

function LocalDamage({ t }: { t: number }) {
  const show = windowAt(t, 148, 166, 1.5);
  if (!show) return null;
  const toRack = ramp(t, 160, 165);
  return (
    <g opacity={show}>
      {FILES.map((f, i) => {
        const born = ramp(t, 148 + i * 0.06, 150 + i * 0.06),
          cell = rackCell(i);
        const damaged = i % 3 !== 1 && t > 153 + i * 0.17;
        return (
          <g
            key={i}
            transform={`translate(${mix(mix(1690, f.x, born), cell.x, toRack)} ${mix(mix(545, f.y, born), cell.y, toRack)})`}
          >
            <ellipse
              cy="70"
              rx="43"
              ry="8"
              fill="#020b12"
              opacity={0.4 * (1 - toRack)}
            />
            <FileSheet
              size={mix(0.78, 0.12, toRack)}
              damaged={damaged}
              opacity={(damaged ? 0.55 : 1) * (1 - toRack)}
            />
            <rect
              x={-90 * toRack}
              y={-26}
              width={180 * toRack}
              height={52}
              rx="4"
              fill="#28474b"
              stroke="#91b1a2"
              opacity={toRack}
            />
          </g>
        );
      })}
    </g>
  );
}

function Infrastructure({ t }: { t: number }) {
  const show = windowAt(t, 162, 194, 1.5);
  if (!show) return null;
  const architecture = ramp(t, 176.8, 180.8),
    files = ramp(t, 190.4, 193);
  const pressure = ramp(t, 164, 174);
  // One set of rectangular cells changes from rack units into building windows.
  return (
    <g opacity={show}>
      <g opacity={1 - architecture}>
        <ellipse cx="1330" cy="858" rx="475" ry="40" fill="#020d15" />
        {[0, 1, 2].map((i) => (
          <g key={i} transform={`translate(${946 + i * 250} 264)`}>
            <path
              d="M0 0H223L244 24V580H0Z"
              fill="#577a73"
              stroke="#b2c3ac"
              strokeWidth="3"
            />
            <path d="M223 0V580H244V24Z" fill="#233e43" />
            <rect
              x="13"
              y="20"
              width="196"
              height="530"
              rx="4"
              fill="#102932"
            />
            <path
              d="M28 580V604M196 580V604"
              stroke="#8ba495"
              strokeWidth="14"
            />
          </g>
        ))}
      </g>
      <g opacity={architecture * (1 - files)}>
        <ellipse cx="972" cy="913" rx="575" ry="37" fill="#020b13" />
        <path
          d="M527 435H1419L1490 482V890H527Z"
          fill="#77998b"
          stroke="#bec6aa"
          strokeWidth="3"
        />
        <path d="M1419 435V890H1490V482Z" fill="#345851" />
        <path d="M505 419H1436V450H505Z" fill="#c0c6a9" />
        <path
          d="M494 890H1510V905H494M468 907H1535V921H468"
          stroke="#bcc4ac"
          strokeWidth="12"
        />
        <rect x="928" y="824" width="110" height="65" fill="#17343b" />
        <path d="M983 824V889" stroke="#90ab9a" strokeWidth="3" />
      </g>
      {Array.from({ length: 45 }, (_, i) => {
        const a = rackCell(i % 21),
          b = windowCell(i);
        const toFile = i < 15 ? files : 0;
        const f = FILES[i % 15];
        return (
          <g
            key={i}
            opacity={
              (i < 21 ? 1 : architecture) *
              (i < 15 ? 1 - files : 1 - ramp(t, 190, 192))
            }
            transform={`translate(${mix(mix(a.x, b.x, architecture), f.x, toFile)} ${mix(mix(a.y, b.y, architecture), f.y, toFile)})`}
          >
            <rect
              x={-mix(90, 32, architecture)}
              y={-mix(26, 22, architecture)}
              width={mix(180, 64, architecture)}
              height={mix(52, 44, architecture)}
              rx={mix(4, 0, architecture)}
              fill={pressure > 0.8 && i % 7 === 0 ? "#142c31" : "#27474c"}
              stroke="#8fae9f"
              strokeWidth="2"
            />
            <path
              d="M-72 -12H38M-72 -2H38M-72 8H38"
              stroke="#122b32"
              strokeWidth="4"
              opacity={1 - architecture}
            />
            <circle
              cx="66"
              cy="-9"
              r="4"
              fill={
                pressure > 0.8 && i % 7 === 0
                  ? "#334b46"
                  : pressure > 0.4
                    ? C.amber
                    : C.teal
              }
              opacity={1 - architecture}
            />
            <path
              d="M0 -22V22M-32 0H32"
              stroke="#95af9d"
              strokeWidth="2"
              opacity={architecture}
            />
          </g>
        );
      })}
      {/* Curving lanes converge. Later packets join a growing physical queue. */}
      <g opacity={1 - ramp(t, 182, 184)}>
        {[0, 1, 2].map((lane) => (
          <path
            key={lane}
            d={`M720 ${410 + lane * 175}C840 ${340 + lane * 120} 925 ${420 + lane * 140} 1060 ${430 + lane * 90}`}
            fill="none"
            stroke={C.teal}
            strokeWidth="3"
            opacity=".3"
          />
        ))}
        {Array.from({ length: 92 }, (_, i) => {
          const birth = 162.4 + Math.sqrt(i) * 1.75;
          const p = ramp(t, birth, birth + mix(2.8, 5, pressure));
          const lane = i % 3;
          const queued = i > 11;
          const exit = queued ? 1 : 1 - ramp(p, 0.84, 1);
          return (
            <Envelope
              key={i}
              x={mix(
                650 - (i % 4) * 75,
                queued ? 1030 - (i % 9) * 42 : 1330,
                p,
              )}
              y={mix(
                440 + lane * 152,
                queued ? 400 + Math.floor(i / 9) * 32 : 430 + lane * 90,
                p,
              )}
              size={mix(23, 42, p)}
              opacity={ramp(t, birth, birth + 0.35) * exit * 0.88}
              angle={mix(-12, 0, p)}
            />
          );
        })}
      </g>
    </g>
  );
}

function NasaAndRecovery({ t }: { t: number }) {
  const show = windowAt(t, 190.4, 215, 1);
  if (!show) return null;
  const formation = ramp(t, 190.4, 193),
    view = cameraAt(t);
  const target = { x: view.x - 68 * view.scale, y: view.y - 17 * view.scale };
  return (
    <g opacity={show}>
      {FILES.map((f, i) => {
        const s = nasaFileAt(t, i),
          b = windowCell(i);
        const unavailable = s.unavailable && s.damage > 0.5;
        const retreat = unavailable ? ramp(t, 207, 212.4) : 0;
        const x =
          mix(mix(b.x, f.x, formation), target.x, s.return) + retreat * 370;
        const y =
          mix(mix(b.y, f.y, formation), target.y, s.return) -
          Math.sin(s.return * Math.PI) * 80;
        const opacity =
          (1 - s.return) * (1 - retreat) * (unavailable ? 0.42 : 1);
        return (
          <g
            key={i}
            transform={`translate(${x} ${y}) scale(${mix(0.8, 0.1, s.return)})`}
            opacity={opacity}
          >
            <ellipse cy="78" rx="50" ry="9" fill="#020b12" opacity=".5" />
            <g opacity={1 - s.damage}>
              <FileSheet />
            </g>
            <g opacity={s.damage * (1 - s.restore)}>
              <FileSheet damaged />
            </g>
            <g opacity={s.restore}>
              <FileSheet />
            </g>
            <path
              d="M-41 83H40"
              stroke={unavailable ? C.red : C.teal}
              strokeWidth="3"
              opacity={formation * 0.6}
            />
          </g>
        );
      })}
      {/* Recovery is a gradual return to an ordinary, quiet flow, not a checklist. */}
      <g opacity={windowAt(t, 211, 216, 1)}>
        <path
          d={`M1780 750Q1660 610 ${target.x} ${target.y}`}
          fill="none"
          stroke={C.teal}
          strokeWidth="2"
          pathLength="1"
          strokeDasharray="1"
          strokeDashoffset={1 - ramp(t, 211, 213)}
          opacity=".3"
        />
        {[0, 1].map((i) => {
          const p = ramp(t, 212 + i * 1.2, 214 + i * 1.2);
          return (
            <Envelope
              key={i}
              x={mix(1780, target.x, p)}
              y={mix(750, target.y, p)}
              size={mix(44, 16, p)}
              opacity={p * (1 - ramp(p, 0.8, 1))}
            />
          );
        })}
      </g>
    </g>
  );
}

export function MiddleJourney({ t }: { t: number }) {
  if (!journeyAt(t)) return null;
  return (
    <g>
      <Contacts t={t} />
      <LocalDamage t={t} />
      <Infrastructure t={t} />
      <NasaAndRecovery t={t} />
    </g>
  );
}

export function DeviceEvolution({ t }: { t: number }) {
  if (t < 229 || t >= 242) return null;
  const p = deviceMorphAt(t),
    view = cameraAt(t);
  const cx = mix(view.x - 68 * view.scale, 1370, p),
    cy = mix(view.y - 17 * view.scale, 552, p);
  const w = mix(468 * view.scale, 392, p),
    h = mix(312 * view.scale, 706, p);
  return (
    <g>
      {/* The CRT contracts around the SAME communication window, never a cut to a phone. */}
      <g
        transform={`translate(${cx} ${cy}) scale(${mix(1, 0.58, p)} ${mix(1, 0.75, p)}) translate(${-cx} ${-cy})`}
        opacity={1 - ramp(p, 0.1, 0.76)}
      >
        <Computer
          x={view.x}
          y={view.y + 80 * view.scale}
          size={view.scale}
          open={1}
        />
      </g>
      <ellipse
        cx={cx}
        cy={mix(950, 947, p)}
        rx={mix(310, 195, p)}
        ry="28"
        fill="#020b12"
        opacity=".55"
      />
      <rect
        x={cx - w / 2 - 15 * p}
        y={cy - h / 2 - 15 * p}
        width={w + 30 * p}
        height={h + 30 * p}
        rx={mix(4, 49, p)}
        fill="#c9cfbf"
        stroke="#f1e8cf"
        strokeWidth={mix(1, 4, p)}
        opacity={ramp(p, 0, 0.3)}
      />
      <rect
        x={cx - w / 2}
        y={cy - h / 2}
        width={w}
        height={h}
        rx={mix(0, 38, p)}
        fill="#15343a"
      />
      <g opacity={1 - p}>
        <image
          href={staticFile("inbox.svg")}
          x={cx - w / 2}
          y={cy - h / 2}
          width={w}
          height={h}
        />
      </g>
      <g transform={`translate(${cx} ${cy - mix(0, 72, p)})`}>
        <rect
          x={-mix(220.5 * view.scale, 160, p)}
          y={-mix(122.5 * view.scale, 125, p)}
          width={mix(441 * view.scale, 320, p)}
          height={mix(245 * view.scale, 250, p)}
          rx={mix(0, 18, p)}
          fill={C.paper}
        />
        <path
          d={`M${-mix(203, 134, p)} -71H${mix(203, 134, p)}`}
          stroke="#a4b8a7"
          strokeWidth="2"
        />
        <Envelope x={-mix(184, 113, p)} y={-95} size={mix(24, 34, p)} />
        <text
          x={-mix(160, 86, p)}
          y="-86"
          fontFamily="Georgia"
          fontSize={mix(23, 27, p)}
          fill={C.ink}
        >
          ILOVEYOU
        </text>
        <path
          d={`M${-mix(194, 134, p)} -34H${mix(165, 130, p)}M${-mix(194, 134, p)} -9H${mix(125, 95, p)}M${-mix(194, 134, p)} 16H${mix(146, 116, p)}`}
          stroke="#abbcae"
          strokeWidth="7"
        />
        <rect
          x={-mix(194, 134, p)}
          y="54"
          width={mix(383, 268, p)}
          height="43"
          rx={mix(2, 8, p)}
          fill="#d4dfcf"
        />
        <FileSheet x={-mix(171, 108, p)} y={75} size={0.17} />
        <path
          d={`M${-mix(151, 87, p)} 75H${mix(148, 101, p)}`}
          stroke="#93ad9d"
          strokeWidth="5"
        />
      </g>
      <rect
        x={cx - 47}
        y={cy - h / 2 + 24}
        width="94"
        height="16"
        rx="8"
        fill="#061920"
        opacity={p}
      />
      <rect
        x={cx - 53}
        y={cy + h / 2 - 24}
        width="106"
        height="5"
        rx="3"
        fill={C.cream}
        opacity={p}
      />
    </g>
  );
}
