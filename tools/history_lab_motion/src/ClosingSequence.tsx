import {
  AbsoluteFill,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { RepairDesk, RecoveryHistorySequence } from "./RecoverySequence";
import { CLOSING_CUES, closingCue, closingState } from "./closing";
import { mix, ramp } from "./motion";

const cream = "#f4ead5",
  gold = "#dfbf79";

function Paper({
  x,
  y,
  angle,
  label,
  bar,
}: {
  x: number;
  y: number;
  angle: number;
  label: string;
  bar: number;
}) {
  return (
    <g transform={`translate(${x} ${y}) rotate(${angle})`}>
      <rect x="8" y="10" width="290" height="315" rx="5" fill="#020b1480" />
      <rect
        width="290"
        height="315"
        rx="5"
        fill="#eee3ca"
        stroke="#b5a78b"
        strokeWidth="2"
      />
      <path d="M24 28H69V35H24M24 43H106" stroke="#667b78" strokeWidth="5" />
      <text x="24" y="100" fontSize="26" fill="#293f45">
        {label}
      </text>
      {[132, 151, 170].map((y, i) => (
        <path
          key={y}
          d={`M24 ${y}H${i === 2 ? 187 : 257}`}
          stroke="#b8b5a5"
          strokeWidth="5"
        />
      ))}
      {bar > 0 ? (
        <rect x="24" y="209" width={bar} height="24" rx="2" fill="#b99656" />
      ) : null}
      <text x="24" y="270" fontSize="18" fill="#52625d">
        {bar > 0 ? "Unconfirmed estimate" : "Waiting"}
      </text>
    </g>
  );
}

function CostDesk({ t }: { t: number }) {
  const s = closingState(t);
  return (
    <g opacity={s.desk * (1 - s.recall)}>
      <path
        d="M102 191H1808L1870 741H50Z"
        fill="#745c46"
        stroke="#a28b69"
        strokeWidth="4"
      />
      {[240, 350, 480, 620].map((y) => (
        <path
          key={y}
          d={`M100 ${y}H1810`}
          stroke="#c3a078"
          opacity=".13"
          strokeWidth="2"
        />
      ))}
      <g opacity={1 - s.estimates}>
        <Paper x={224} y={271} angle={-5} label="Everyday work" bar={0} />
        <path
          d="M680 410H1020M983 380L1020 410 983 440"
          fill="none"
          stroke={gold}
          strokeWidth="6"
        />
        <g transform="translate(1125 273) rotate(4)">
          <rect x="8" y="9" width="350" height="320" rx="6" fill="#05101e60" />
          <rect width="350" height="320" rx="6" fill="#f0e7d1" />
          <text x="32" y="58" fontSize="30" fill="#294a47">
            Repair work
          </text>
          {["Check computers", "Reinstall programs", "Restore email"].map(
            (label, i) => (
              <g key={label} transform={`translate(32 ${111 + i * 67})`}>
                <rect
                  width="20"
                  height="20"
                  fill="none"
                  stroke="#8f937e"
                  strokeWidth="2"
                />
                <text x="38" y="18" fontSize="23" fill="#4d625d">
                  {label}
                </text>
              </g>
            ),
          )}
        </g>
        <g transform="translate(841 606)">
          <circle r="68" fill="#253a3d" stroke="#b89b69" strokeWidth="6" />
          <circle r="56" fill="#f0e6cd" />
          {Array.from({ length: 12 }, (_, i) => (
            <path
              key={i}
              d="M0-45V-51"
              stroke="#65706a"
              strokeWidth="3"
              transform={`rotate(${i * 30})`}
            />
          ))}
          <path
            d="M0 0V-30M0 0H25"
            stroke="#345654"
            strokeWidth="5"
            strokeLinecap="round"
            transform={`rotate(${mix(0, 65, ramp(t, 171, 177))})`}
          />
          <circle r="5" fill="#345654" />
        </g>
      </g>
      <g opacity={s.estimates}>
        <g transform={`translate(${mix(-60, 0, s.estimates)} 0)`}>
          <Paper x={282} y={258} angle={-6} label="One report" bar={70} />
        </g>
        <g transform={`translate(${mix(60, 0, s.estimates)} 0)`}>
          <Paper x={690} y={239} angle={5} label="Another report" bar={222} />
        </g>
        <g opacity={s.total} transform="translate(1110 329)">
          <rect x="8" y="9" width="560" height="238" rx="7" fill="#07141e60" />
          <rect
            width="560"
            height="238"
            rx="7"
            fill="#183b3b"
            stroke="#a2b4a0"
            strokeWidth="2"
          />
          <text x="32" y="60" fill={cream} fontSize="32">
            Worldwide total
          </text>
          <path d="M32 88H525" stroke="#50726b" />
          <text
            x="32"
            y="153"
            fill={gold}
            fontSize="42"
            fontFamily="Georgia,serif"
          >
            Not verified
          </text>
          <text x="32" y="202" fill="#b6c9bd" fontSize="22">
            GAO · May 18, 2000
          </text>
        </g>
        <text x="305" y="665" fill="#f0e6cd" fontSize="24">
          Estimates are not confirmed totals
        </text>
      </g>
    </g>
  );
}

function Recall({ t }: { t: number }) {
  const s = closingState(t);
  return (
    <g opacity={s.recall * (1 - s.network)}>
      <image
        href={staticFile("monitor.svg")}
        x="100"
        y="110"
        width="850"
        height="699"
      />
      <g transform="translate(246 216)">
        <rect width="430" height="262" fill="#ebe9d9" />
        <rect width="430" height="32" fill="#415e68" />
        <text x="15" y="22" fill="white" fontSize="16">
          Inbox
        </text>
        <text x="20" y="79" fill="#2e474d" fontSize="25">
          ILOVEYOU
        </text>
        <path
          d="M20 104H406M20 165H320M20 182H376"
          stroke="#c0c5b6"
          strokeWidth="3"
        />
        <text x="20" y="140" fill="#596b6a" fontSize="19">
          A familiar-looking sender
        </text>
      </g>
      <g
        opacity={s.attachment}
        transform={`translate(${mix(735, 1050, s.attachment)} ${mix(348, 278, s.attachment)})`}
      >
        <path
          d="M0 0H157L207 50V270H0Z"
          fill="#dfbf79"
          stroke="#a58243"
          strokeWidth="3"
        />
        <path
          d="M157 0V50H207"
          fill="#f5dfa8"
          stroke="#a58243"
          strokeWidth="3"
        />
        <path
          d="M75 104 45 137 75 170M133 104 164 137 133 170M116 93 93 181"
          fill="none"
          stroke="#574732"
          strokeWidth="7"
          strokeLinecap="round"
        />
        <text x="104" y="230" textAnchor="middle" fill="#574732" fontSize="26">
          .VBS
        </text>
      </g>
      <g opacity={s.attachment}>
        <text x="1350" y="341" fill={cream} fontSize="34">
          Not just a letter
        </text>
        <text x="1350" y="394" fill="#c5d6ca" fontSize="28">
          A file that could
        </text>
        <text x="1350" y="435" fill="#c5d6ca" fontSize="28">
          run instructions
        </text>
        <text x="1050" y="641" fill={gold} fontSize="25">
          Opened + allowed to run
        </text>
      </g>
    </g>
  );
}

function Office({ x, y, label }: { x: number; y: number; label: string }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <rect
        x="-30"
        y="-36"
        width="320"
        height="354"
        rx="8"
        fill="#243d42"
        stroke="#6d8c85"
        strokeWidth="2"
      />
      <path
        d="M-11 204H274M9 204V258M254 204V258"
        stroke="#ad9070"
        strokeWidth="12"
      />
      <image
        href={staticFile("monitor.svg")}
        x="0"
        y="-25"
        width="270"
        height="222"
      />
      <text x="132" y="274" textAnchor="middle" fill={cream} fontSize="24">
        {label}
      </text>
    </g>
  );
}

function SharedResponse({ t }: { t: number }) {
  const s = closingState(t);
  return (
    <g opacity={s.network * (1 - s.end)}>
      <g opacity={1 - s.plan}>
        <Office x={203} y={277} label="One team" />
        <Office x={1360} y={277} label="Another team" />
        <path
          d="M507 397H856M1073 397H1330"
          stroke="#547876"
          strokeWidth="7"
          fill="none"
        />
        <path
          d="M922 378 958 416M958 378 922 416"
          stroke="#d7a47c"
          strokeWidth="6"
        />
        <g transform={`translate(${mix(560, 790, s.warning)} 397)`}>
          <rect x="-42" y="-27" width="84" height="54" rx="3" fill={gold} />
          <path
            d="M-40-24 0 5 40-24"
            fill="none"
            stroke="#806236"
            strokeWidth="3"
          />
        </g>
        <text x="930" y="490" textAnchor="middle" fill={gold} fontSize="28">
          Email unavailable
        </text>
        <text x="930" y="563" textAnchor="middle" fill="#c5d6ca" fontSize="25">
          How do you warn the next team?
        </text>
      </g>
      <g opacity={s.plan}>
        <rect
          x="221"
          y="183"
          width="1468"
          height="565"
          rx="10"
          fill="#e6decb"
          stroke="#bdad8b"
          strokeWidth="4"
        />
        <rect x="239" y="198" width="1431" height="546" rx="4" fill="#f1e9d7" />
        <text
          x="295"
          y="263"
          fill="#375652"
          fontSize="34"
          fontFamily="Georgia,serif"
        >
          Recommended next steps
        </text>
        <path d="M296 291H1610" stroke="#b9c1ac" strokeWidth="2" />
        {[
          "Share warnings clearly",
          "Practise the response",
          "Have another way to talk",
        ].map((label, i) => (
          <g key={label} transform={`translate(308 ${352 + i * 95})`}>
            <rect
              width="35"
              height="35"
              rx="3"
              fill="none"
              stroke="#4f7770"
              strokeWidth="3"
            />
            <path
              d="M7 17 15 25 30 7"
              fill="none"
              stroke="#4f7770"
              strokeWidth="4"
              opacity={ramp(t, 217 + i * 0.22, 218.4 + i * 0.22)}
            />
            <text x="61" y="29" fontSize="31" fill="#294c4b">
              {label}
            </text>
          </g>
        ))}
        <g transform="translate(1120 425)">
          <ellipse cx="152" cy="195" rx="224" ry="22" fill="#24404725" />
          <path
            d="M0 35H286L330 175Q330 193 310 193H-22Q-40 193-35 177Z"
            fill="#536765"
            stroke="#2d484a"
            strokeWidth="4"
          />
          <path
            d="M12 36Q-15-6 25-28Q148-62 273-28Q313-6 285 36L247 45 225 5Q147-10 73 5L51 45Z"
            fill="#324c4e"
            stroke="#6e8981"
            strokeWidth="5"
          />
          <rect x="97" y="52" width="133" height="25" rx="3" fill="#afc4b1" />
          {Array.from({ length: 12 }, (_, i) => (
            <rect
              key={i}
              x={99 + (i % 3) * 43}
              y={91 + Math.floor(i / 3) * 22}
              width="33"
              height="14"
              rx="3"
              fill="#d5d6c3"
            />
          ))}
          <path
            d="M-15 8C-65 30-30 60-70 82S-26 120-60 140"
            fill="none"
            stroke="#324c4e"
            strokeWidth="7"
          />
        </g>
        <text x="297" y="693" fill="#627467" fontSize="23">
          GAO recommendations · May 2000
        </text>
      </g>
    </g>
  );
}

function QuietEnd({ t }: { t: number }) {
  const s = closingState(t);
  return (
    <g opacity={s.end}>
      <g transform={`translate(0 ${mix(18, 0, s.settle)})`}>
        <text
          x="125"
          y="181"
          fontFamily="Georgia,serif"
          fontSize="70"
          fill={cream}
        >
          ILOVEYOU
        </text>
        <text x="128" y="230" fontSize="25" fill={gold} letterSpacing="5">
          MAY 2000
        </text>
        <image
          href={staticFile("monitor.svg")}
          x="1080"
          y="133"
          width="650"
          height="535"
        />
        <g transform="translate(1240 265)">
          <text fill="#b2c7ba" fontSize="23">
            ILOVEYOU
          </text>
        </g>
        <path d="M145 328H886" stroke="#638b80" strokeWidth="3" />
        {["The email", "The disruption", "The response"].map((label, i) => (
          <g key={label} transform={`translate(${145 + i * 337} 328)`}>
            <circle r="7" fill={gold} />
            <text y="44" fill="#d4dfd1" fontSize="24">
              {label}
            </text>
          </g>
        ))}
        {[
          { date: "May 10, 2000", code: "GAO/T-AIMD-00-171" },
          { date: "May 18, 2000", code: "GAO/T-AIMD-00-181" },
        ].map((source, i) => (
          <g key={source.code} transform={`translate(${125 + i * 482} 458)`}>
            <rect
              width="450"
              height="229"
              rx="8"
              fill="#173335"
              stroke="#5a7b71"
              strokeWidth="2"
            />
            <path
              d="M28 28H67L79 41V98H28ZM67 28V41H79M38 55H68M38 66H68M38 77H61"
              fill="none"
              stroke={gold}
              strokeWidth="2"
            />
            <text x="101" y="54" fill={cream} fontSize="25">
              GAO testimony
            </text>
            <text x="101" y="90" fill="#b5cbbd" fontSize="23">
              {source.date}
            </text>
            <text x="28" y="149" fill="#cbd9c9" fontSize="22">
              {source.code}
            </text>
            <text x="28" y="191" fill="#a8c0b3" fontSize="19">
              Historical source · linked below
            </text>
          </g>
        ))}
        <text x="124" y="751" fill="#bccdbf" fontSize="24">
          Read the sources or explore the illustrated transcript below.
        </text>
      </g>
    </g>
  );
}

export function Closing({ t }: { t: number }) {
  const s = closingState(t),
    cue = CLOSING_CUES[closingCue(t)];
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
      <svg viewBox="0 0 1920 1080" width="1920" height="1080">
        <g opacity={1 - s.desk}>
          <RepairDesk t={167.9666666667} />
        </g>
        <CostDesk t={t} />
        <Recall t={t} />
        <SharedResponse t={t} />
        <QuietEnd t={t} />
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
        HISTORY LAB <span style={{ color: gold }}> / </span> THE BIGGER PICTURE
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
        Illustrated history · Based on GAO testimony from May 2000 · No real
        attachment is opened.
      </div>
    </AbsoluteFill>
  );
}

export function ClosingHistorySequence() {
  const frame = useCurrentFrame(),
    { fps } = useVideoConfig(),
    t = frame / fps;
  return t < 168 ? <RecoveryHistorySequence /> : <Closing t={t} />;
}
