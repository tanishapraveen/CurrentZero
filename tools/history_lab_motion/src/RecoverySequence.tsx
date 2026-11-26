import {
  AbsoluteFill,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ConnectedHistorySequence, Mechanism } from "./MechanismSequence";
import { mix, ramp } from "./motion";
import {
  MAIL_COUNT,
  mailQueue,
  RECOVERY_CUES,
  recoveryCue,
  recoveryState,
} from "./recovery";

const cream = "#f4ead5",
  gold = "#dfbf79",
  teal = "#80bcb0";

function Envelope({
  x,
  y,
  opacity = 1,
}: {
  x: number;
  y: number;
  opacity?: number;
}) {
  return (
    <g transform={`translate(${x} ${y})`} opacity={opacity}>
      <rect
        x="-32"
        y="-21"
        width="64"
        height="43"
        rx="3"
        fill="#edce8c"
        stroke="#9b783c"
        strokeWidth="2"
      />
      <path
        d="M-30-19 0 3 30-19M-30 20-10 0M30 20 10 0"
        fill="none"
        stroke="#ac8846"
        strokeWidth="2"
      />
    </g>
  );
}

function StoredFile({
  x,
  kind,
  damage,
}: {
  x: number;
  kind: "Photo" | "Song" | "Notes";
  damage: number;
}) {
  return (
    <g transform={`translate(${x} 319)`}>
      <path
        d="M0 0H59L75 16V88H0Z"
        fill="#fffae7"
        stroke="#889589"
        strokeWidth="1.5"
      />
      <path d="M59 0V16H75" fill="#d9dfcf" stroke="#889589" />
      <g opacity={1 - damage}>
        {kind === "Photo" ? (
          <>
            <rect x="8" y="27" width="59" height="46" rx="2" fill="#97bdbe" />
            <circle cx="51" cy="39" r="7" fill="#f8e3aa" />
            <path d="M8 66 27 44 45 61 56 50 67 64V73H8Z" fill="#41685c" />
            <path d="M21 51 27 44 33 52" fill="#f4eed8" />
          </>
        ) : kind === "Song" ? (
          <>
            <path
              d="M28 61V30L53 24V55M28 38 53 32"
              fill="none"
              stroke="#4a7273"
              strokeWidth="5"
            />
            <ellipse cx="21" cy="64" rx="10" ry="7" fill="#4a7273" />
            <ellipse cx="46" cy="58" rx="10" ry="7" fill="#4a7273" />
          </>
        ) : (
          <path
            d="M14 32H60M14 42H53M14 52H59M14 62H44"
            stroke="#728c85"
            strokeWidth="3"
          />
        )}
      </g>
      <g opacity={damage}>
        <rect x="3" y="18" width="69" height="67" rx="2" fill="#e2bd77" />
        <path d="M15 32H57M15 40H49" stroke="#98743e" strokeWidth="3" />
        <rect x="12" y="50" width="52" height="25" rx="3" fill="#294b4e" />
        <text x="38" y="68" textAnchor="middle" fontSize="14" fill={cream}>
          .VBS
        </text>
      </g>
      <text x="37" y="110" textAnchor="middle" fontSize="15" fill="#304e4f">
        {kind}
      </text>
      <text
        x="37"
        y="131"
        textAnchor="middle"
        fontSize="12"
        fill={damage > 0 ? "#94472e" : "#4c7065"}
      >
        {damage > 0.95 ? "Replaced" : "Saved file"}
      </text>
    </g>
  );
}

function FileComputer({ t }: { t: number }) {
  const s = recoveryState(t);
  return (
    <g
      opacity={1 - s.office}
      transform={`translate(${s.x} ${s.y}) scale(${s.scale})`}
    >
      <image
        href={staticFile("monitor.svg")}
        x="60"
        y="160"
        width="720"
        height="592"
      />
      <rect
        x="177.6"
        y="237.6"
        width="374.4"
        height="249.6"
        rx="5"
        fill="#173d41"
      />
      <text x="365" y="270" textAnchor="middle" fill="#d3e1d2" fontSize="20">
        THE SAME COMPUTER
      </text>
      <g opacity={s.files}>
        <rect x="183" y="282" width="363" height="199" rx="3" fill="#e9eadb" />
        <path d="M183 282H546V305H183Z" fill="#3e6868" />
        <text x="197" y="298" fontSize="12" fill={cream}>
          Saved files
        </text>
        <text x="516" y="298" fontSize="12" fill={cream}>
          □ ×
        </text>
        <StoredFile x={204} kind="Photo" damage={s.photoDamage} />
        <StoredFile x={326} kind="Song" damage={s.musicDamage} />
        <StoredFile x={448} kind="Notes" damage={s.notesDamage} />
      </g>
      <text x="390" y="770" textAnchor="middle" fill="#bfd1c5" fontSize="19">
        Illustrated files, not a real person's computer
      </text>
    </g>
  );
}

function DeskComputer({
  x,
  y,
  scale = 1,
  paused = false,
  repair = false,
  progress = 0,
}: {
  x: number;
  y: number;
  scale?: number;
  paused?: boolean;
  repair?: boolean;
  progress?: number;
}) {
  return (
    <g transform={`translate(${x} ${y}) scale(${scale})`}>
      <ellipse cx="238" cy="313" rx="290" ry="18" fill="#04111d" opacity=".3" />
      <path
        d="M-40 133H452L510 227H-77Z"
        fill="#967452"
        stroke="#bb9870"
        strokeWidth="3"
      />
      <path d="M-77 227H510V239H-77Z" fill="#614c38" />
      <path d="M-49 239V313M480 239V313" stroke="#43504a" strokeWidth="13" />
      <image
        href={staticFile("monitor.svg")}
        x="60"
        y="-110"
        width="410"
        height="337"
      />
      <rect
        x="127"
        y="-66"
        width="213"
        height="142"
        rx="4"
        fill={paused ? "#263e43" : "#d8e3d7"}
      />
      <path d="M130-62H337V-44H130Z" fill="#416d6a" />
      <text x="140" y="-49" fontSize="10" fill={cream}>
        {repair ? "Software setup" : "Office email"}
      </text>
      {paused ? (
        <>
          <rect x="205" y="-16" width="10" height="27" rx="2" fill={gold} />
          <rect x="224" y="-16" width="10" height="27" rx="2" fill={gold} />
          <text x="233" y="42" textAnchor="middle" fill={cream} fontSize="18">
            Email paused
          </text>
        </>
      ) : repair ? (
        <>
          <text x="142" y="-12" fill="#345454" fontSize="14">
            Installing programs again
          </text>
          <rect
            x="142"
            y="7"
            width="182"
            height="17"
            rx="2"
            fill="#becbbb"
            stroke="#829d90"
          />
          <rect
            x="145"
            y="10"
            width={176 * progress}
            height="11"
            fill="#4b8a7c"
          />
          <text x="142" y="51" fill="#4c675d" fontSize="13">
            Repair in progress...
          </text>
        </>
      ) : (
        <>
          {[0, 1, 2].map((i) => (
            <g key={i}>
              <rect
                x="139"
                y={-32 + i * 30}
                width="188"
                height="22"
                rx="2"
                fill={i ? "#e8eadc" : "#b8cbbb"}
              />
              <path
                d={`M146 ${-25 + i * 30}h15v10h-15z m0 0 7 6 8-6`}
                fill="none"
                stroke="#557b70"
              />
              <path
                d={`M173 ${-20 + i * 30}H305`}
                stroke="#90a598"
                strokeWidth="3"
              />
            </g>
          ))}
        </>
      )}
    </g>
  );
}

function MailOffice({ t }: { t: number }) {
  const s = recoveryState(t);
  return (
    <g opacity={s.office * (1 - s.repair)}>
      <defs>
        <linearGradient id="mail-metal" x2="1">
          <stop stopColor="#4e6969" />
          <stop offset=".48" stopColor="#758b82" />
          <stop offset="1" stopColor="#243e46" />
        </linearGradient>
      </defs>
      <path d="M90 770H1810" stroke="#77918a" strokeWidth="2" opacity=".45" />
      <path d="M90 770 405 653H1635L1810 770" fill="#132e35" opacity=".7" />
      <g transform="translate(650 187)">
        <ellipse
          cx="172"
          cy="594"
          rx="219"
          ry="23"
          fill="#06121b"
          opacity=".5"
        />
        <path
          d="M0 14 35 0H321L351 22V561L318 589H0Z"
          fill="url(#mail-metal)"
          stroke="#98a99a"
          strokeWidth="3"
        />
        <path
          d="M321 1V566L350 551M6 21H319V567H6Z"
          fill="none"
          stroke="#233e42"
          strokeWidth="4"
        />
        <rect
          x="26"
          y="42"
          width="277"
          height="57"
          rx="4"
          fill="#16343d"
          stroke="#8eaaa0"
        />
        <text x="166" y="77" textAnchor="middle" fill={cream} fontSize="22">
          EMAIL COMPUTER
        </text>
        {[0, 1, 2, 3].map((n) => (
          <g key={n} transform={`translate(24 ${122 + n * 104})`}>
            <rect
              width="282"
              height="89"
              rx="4"
              fill="#304f53"
              stroke="#82988e"
              strokeWidth="2"
            />
            {Array.from({ length: 12 }, (_, i) => (
              <path
                key={i}
                d={`M${15 + i * 12} 19V68`}
                stroke="#112c36"
                strokeWidth="5"
              />
            ))}
            <rect x="179" y="15" width="88" height="19" rx="3" fill="#122d35" />
            <circle
              cx="199"
              cy="59"
              r="5"
              fill={s.disconnect === 1 ? "#60776f" : "#dcba6f"}
            />
            <circle
              cx="222"
              cy="59"
              r="5"
              fill={s.disconnect === 1 ? "#60776f" : "#88bba5"}
            />
            <rect x="246" y="48" width="14" height="20" rx="3" fill="#122d35" />
          </g>
        ))}
        <rect x="19" y="588" width="38" height="12" rx="3" fill="#132a31" />
        <rect x="263" y="588" width="38" height="12" rx="3" fill="#132a31" />
      </g>
      <path
        d="M560 532H650M1006 480H1114M1153 480H1217V296H1450M1217 480V657H1450"
        fill="none"
        stroke={s.disconnect > 0.95 ? "#58726e" : teal}
        strokeWidth="5"
      />
      <g transform={`translate(${mix(0, 42, s.disconnect)} 0)`}>
        <rect
          x="1112"
          y="464"
          width="41"
          height="32"
          rx="5"
          fill="#acc4b4"
          stroke="#3b665f"
          strokeWidth="2"
        />
        <path
          d="M1109 472H1095M1109 488H1095"
          stroke="#e5c782"
          strokeWidth="5"
        />
      </g>
      <g opacity={s.disconnect}>
        <text x="1100" y="431" textAnchor="middle" fill={gold} fontSize="23">
          Connection paused
        </text>
        <path d="M1100 444V461" stroke={gold} strokeWidth="2" />
      </g>
      <DeskComputer x={1330} y={271} scale={0.62} paused={s.disconnect > 0.8} />
      <DeskComputer x={1330} y={621} scale={0.62} paused={s.disconnect > 0.8} />
      {Array.from({ length: MAIL_COUNT }, (_, i) => (
        <Envelope key={i} {...mailQueue(t, i)} />
      ))}
      <g opacity={ramp(t, 130, 132)}>
        <text x="304" y="669" textAnchor="middle" fill={cream} fontSize="29">
          Messages pile up
        </text>
        <text x="304" y="705" textAnchor="middle" fill="#b5c8bf" fontSize="22">
          Too much mail to handle
        </text>
      </g>
    </g>
  );
}

export function RepairDesk({ t }: { t: number }) {
  const s = recoveryState(t);
  const turn = ramp(t, 159.5, 161) + ramp(t, 162, 163.5);
  return (
    <g opacity={s.repair}>
      <path d="M95 721H1805" stroke="#496a64" strokeWidth="2" />
      <DeskComputer
        x={330}
        y={292}
        scale={1.37}
        repair
        progress={s.reinstall}
      />
      <g transform="translate(825 580)">
        <path
          d="M-8-4H155L187 19H17Z"
          fill="#d1d3bd"
          stroke="#8e9d8e"
          strokeWidth="2"
        />
        <path d="M17 19H187V28H17Z" fill="#7d948a" />
        <ellipse
          cx="87"
          cy="5"
          rx="50"
          ry="15"
          fill="#98b9b3"
          stroke="#edebcf"
          strokeWidth="3"
        />
        <ellipse cx="87" cy="5" rx="12" ry="4" fill="#435f5c" />
        <path d="M45-1 67 2M115 8 137 12" stroke="#e6dbb3" strokeWidth="5" />
        <text x="91" y="68" textAnchor="middle" fill="#c3d0c3" fontSize="23">
          Software disc
        </text>
      </g>
      <g opacity={s.calendar} transform="translate(1255 148)">
        <path
          d="M-18 0H381V361H-18Z"
          fill="#1d3b41"
          stroke="#79948b"
          strokeWidth="2"
        />
        <rect x="0" y="17" width="362" height="308" rx="7" fill="#e5e4d0" />
        <path d="M0 17H362V72H0Z" fill="#aa7352" />
        {[37, 99, 161, 223, 285, 337].map((x) => (
          <path
            key={x}
            d={`M${x} 2V32`}
            stroke="#aec0b1"
            strokeWidth="8"
            strokeLinecap="round"
          />
        ))}
        <text x="181" y="54" textAnchor="middle" fill="#fff1d5" fontSize="23">
          DAYS OF RESPONSE
        </text>
        {[0, 1, 2].map((row) => (
          <g key={row}>
            {Array.from({ length: 6 }, (_, col) => (
              <rect
                key={col}
                x={25 + col * 52}
                y={101 + row * 64}
                width="39"
                height="46"
                rx="3"
                fill={col + row * 6 < 3 + turn * 3 ? "#b7c8b4" : "#d1d8c5"}
              />
            ))}
          </g>
        ))}
        {[0, 1].map((n) => {
          const p = ramp(t, 159.5 + n * 2.5, 161 + n * 2.5);
          return (
            <g
              key={n}
              opacity={p > 0 && p < 1 ? Math.sin(p * Math.PI) : 0}
              transform={`translate(0 ${p * 90}) rotate(${p * 13} 180 70)`}
            >
              <path
                d="M8 77H356V319Q205 350 8 302Z"
                fill="#f3edda"
                stroke="#9dac9b"
              />
              <path
                d="M35 110H325M35 163H325M35 216H325M35 269H325"
                stroke="#d2dbc7"
                strokeWidth="4"
              />
            </g>
          );
        })}
      </g>
      <g opacity={s.comparison}>
        <rect
          x="1240"
          y="558"
          width="410"
          height="169"
          rx="11"
          fill="#17383c"
          stroke="#6c9584"
          strokeWidth="2"
        />
        <path
          d="M1270 605H1315V641H1270ZM1277 648H1308M1292 641V648"
          fill="none"
          stroke="#a9c9b1"
          strokeWidth="3"
        />
        <text x="1338" y="606" fill={cream} fontSize="24">
          Not every system
        </text>
        <text x="1338" y="640" fill={cream} fontSize="24">
          was disrupted.
        </text>
        <text x="1267" y="692" fill="#b5cbbd" fontSize="20">
          Impact varied from place to place.
        </text>
      </g>
      <text x="656" y="115" textAnchor="middle" fill={cream} fontSize="34">
        Repair work, not an instant reset
      </text>
    </g>
  );
}

function Recovery({ t }: { t: number }) {
  const s = recoveryState(t),
    cue = RECOVERY_CUES[recoveryCue(t)];
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 48% 44%,#254843,#112930 46%,#07141e 82%)",
        color: cream,
        fontFamily: "Arial,sans-serif",
        overflow: "hidden",
      }}
    >
      {s.opening > 0 ? (
        <AbsoluteFill style={{ opacity: s.opening }}>
          <Mechanism t={104.9666666667} hideCaptions />
        </AbsoluteFill>
      ) : null}
      <AbsoluteFill>
        <svg
          viewBox="0 0 1920 1080"
          width="1920"
          height="1080"
          opacity={s.chapter}
        >
          <FileComputer t={t} />
          <MailOffice t={t} />
          <RepairDesk t={t} />
        </svg>
        <div
          style={{
            position: "absolute",
            top: 45,
            left: 96,
            fontSize: 19,
            letterSpacing: 4,
            color: "#c3d1c4",
          }}
        >
          HISTORY LAB <span style={{ color: gold }}> / </span> DAMAGE & RECOVERY
        </div>
        <div
          style={{
            position: "absolute",
            left: 96,
            right: 96,
            bottom: 70,
            padding: "24px 34px 25px",
            borderRadius: 16,
            borderLeft: `5px solid ${gold}`,
            background: "#07141ef2",
            boxShadow: "0 8px 32px #02091166",
          }}
        >
          <div
            style={{
              fontFamily: "Georgia,serif",
              fontSize: 49,
              lineHeight: 1.12,
            }}
          >
            {cue.title}
          </div>
          <div style={{ fontSize: 29, color: "#dae4dc", marginTop: 12 }}>
            {cue.line}
          </div>
        </div>
        <div
          style={{
            position: "absolute",
            left: 100,
            bottom: 34,
            fontSize: 19,
            color: "#b8c7c3",
          }}
        >
          Illustrated examples · Not every file, computer, or organization was
          affected the same way.
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
}

export function RecoveryHistorySequence() {
  const frame = useCurrentFrame(),
    { fps } = useVideoConfig();
  const t = frame / fps;
  return t < 105 ? <ConnectedHistorySequence /> : <Recovery t={t} />;
}
