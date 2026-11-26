import {
  AbsoluteFill,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { HistorySequence } from "./HistorySequence";
import { Network } from "./Scenes";
import {
  CONTINUATION,
  continuationCue,
  delivery,
  MAIL_ROUTES,
  mechanismState,
} from "./continuation";
import { mix, ramp } from "./motion";

const cream = "#f4ead5";
const gold = "#dfbf79";
const teal = "#80bcb0";

// All objects are inert drawings. One persistent file changes position; no
// executable attachment, real message, real address or interactive run button.
function FileDrawing({ running = 0 }: { running?: number }) {
  return (
    <svg viewBox="0 0 180 220" width="180" height="220">
      <defs>
        <linearGradient id="file-paper" x2="1" y2="1">
          <stop stopColor="#fff3c8" />
          <stop offset="1" stopColor="#cfac68" />
        </linearGradient>
      </defs>
      <path
        d="M18 6H123L164 48V204Q164 214 154 214H18Q8 214 8 204V16Q8 6 18 6Z"
        fill="url(#file-paper)"
        stroke="#98753c"
        strokeWidth="3"
      />
      <path d="M123 6V48H164" fill="#f8d99a" stroke="#98753c" strokeWidth="3" />
      <path
        d="M37 80H131M37 95H113M37 110H132"
        stroke="#9d814e"
        strokeWidth="5"
        strokeLinecap="round"
      />
      <rect x="32" y="137" width="108" height="47" rx="7" fill="#294b4e" />
      <text
        x="86"
        y="168"
        textAnchor="middle"
        fontFamily="Arial"
        fontSize="23"
        fill={cream}
      >
        .VBS
      </text>
      <rect
        x="5"
        y="3"
        width="162"
        height="214"
        rx="14"
        fill="none"
        stroke={teal}
        strokeWidth="6"
        opacity={running}
      />
    </svg>
  );
}

function EmailWindow({ t }: { t: number }) {
  const state = mechanismState(t);
  return (
    <div
      style={{
        position: "absolute",
        left: 337.5,
        top: 109,
        width: 1240,
        height: 740,
        opacity: state.email,
        background: "#f4f3e8",
        color: "#304a4b",
        border: "3px solid #8da299",
        borderRadius: 8,
        boxShadow: "0 20px 60px #00131d66",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          height: 51,
          background: "linear-gradient(90deg,#355d61,#557d74)",
          color: cream,
          padding: "14px 24px",
          boxSizing: "border-box",
          fontSize: 22,
        }}
      >
        ILOVEYOU — Message <span style={{ float: "right" }}>—　□　×</span>
      </div>
      <div
        style={{
          background: "#dce2d5",
          borderBottom: "1px solid #97afa3",
          padding: "15px 28px",
          fontSize: 22,
        }}
      >
        File　 Edit　 View　 Message　 Help
      </div>
      <div
        style={{
          margin: "28px 38px",
          fontSize: 25,
          borderBottom: "1px solid #c1ccbf",
          paddingBottom: 22,
        }}
      >
        Subject{" "}
        <strong style={{ marginLeft: 40, fontSize: 37 }}>ILOVEYOU</strong>
      </div>
      <div
        style={{
          margin: "0 38px",
          display: "flex",
          alignItems: "center",
          gap: 25,
          opacity: ramp(t, 26, 27.2),
        }}
      >
        <svg width="66" height="66" viewBox="0 0 66 66">
          <circle cx="33" cy="33" r="31" fill="#d7ded0" />
          <circle cx="33" cy="24" r="10" fill="#718c84" />
          <path d="M15 53Q16 35 33 36Q51 35 51 53" fill="#718c84" />
        </svg>
        <div>
          <div style={{ fontSize: 27 }}>A familiar email account</div>
          <div style={{ fontSize: 20, marginTop: 7, color: "#526b65" }}>
            No sender identity is recreated here.
          </div>
        </div>
      </div>
      <div style={{ margin: "34px 38px 0", height: 48, opacity: 0.65 }}>
        <div
          style={{
            width: "68%",
            height: 8,
            background: "#c9d1c4",
            marginBottom: 15,
          }}
        />
        <div style={{ width: "48%", height: 8, background: "#c9d1c4" }} />
      </div>
      <div
        style={{
          position: "absolute",
          top: 445,
          left: 40,
          right: 40,
          height: 227,
          background: "#e5e7db",
          border: `2px solid ${t >= 31 ? "#b88b3d" : "#c0cbbd"}`,
          borderRadius: 8,
        }}
      >
        <div style={{ margin: "20px 24px", fontSize: 23, color: "#5c6c60" }}>
          1 attachment{" "}
          <span
            style={{
              marginLeft: 20,
              color: "#947235",
              opacity: ramp(t, 31, 32),
            }}
          >
            ← A file sent with the email
          </span>
        </div>
        <div
          style={{
            marginLeft: 180,
            marginTop: 38,
            fontSize: 30,
            fontWeight: 700,
          }}
        >
          LOVE-LETTER-FOR-YOU.TXT.VBS
        </div>
        <div
          style={{
            marginLeft: 180,
            marginTop: 15,
            fontSize: 22,
            color: "#54665d",
          }}
        >
          Attached file · not run
        </div>
      </div>
    </div>
  );
}

function InsideComputer({ t }: { t: number }) {
  const state = mechanismState(t);
  return (
    <g opacity={state.computer}>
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
      <path
        d="M445 390H510V445H575V382H612"
        fill="none"
        stroke={teal}
        strokeWidth="4"
        pathLength="1"
        strokeDasharray="1"
        strokeDashoffset={1 - state.running}
      />
      <text x="390" y="783" textAnchor="middle" fill="#bfd1c5" fontSize="22">
        {t < 53 ? "File has not run" : "File is run"}
      </text>
      <g opacity={ramp(t, 55, 57) * (1 - ramp(t, 62, 64))}>
        <path
          d="M648 382C785 382 758 302 856 302"
          fill="none"
          stroke={gold}
          strokeWidth="3"
        />
        <text x="882" y="290" fill={cream} fontSize="36">
          The computer follows
        </text>
        <text x="882" y="338" fill={cream} fontSize="36">
          the file's instructions.
        </text>
        <text x="882" y="403" fill="#afc3bc" fontSize="24">
          A visual explanation — not real code
        </text>
      </g>
    </g>
  );
}

function ContactBook({ t }: { t: number }) {
  const state = mechanismState(t);
  return (
    <g opacity={state.contacts * (1 - state.recipientZoom)}>
      <path
        d="M608 382H709"
        stroke={teal}
        strokeWidth="4"
        pathLength="1"
        strokeDasharray="1"
        strokeDashoffset={state.bookOpen ? 0 : 1}
      />
      <ellipse
        cx="901"
        cy="736"
        rx="189"
        ry="17"
        fill="#010a12"
        opacity=".35"
      />
      <rect
        x="706"
        y="252"
        width="345"
        height="452"
        rx="16"
        fill="#30565b"
        stroke="#658c85"
        strokeWidth="3"
      />
      <path d="M743 270H1020V685H743Z" fill="#d5cfb9" />
      {[0, 1, 2, 3].map((n) => (
        <path
          key={n}
          d={`M${752 + n * 3} 279H1016V${676 - n * 3}`}
          fill="none"
          stroke="#ede6cc"
          strokeWidth="2"
        />
      ))}
      <rect x="762" y="275" width="255" height="398" rx="3" fill="#eee7d0" />
      <text x="889" y="317" textAnchor="middle" fontSize="22" fill="#405954">
        SAVED CONTACTS
      </text>
      {[0, 1, 2].map((n) => (
        <g key={n} opacity={ramp(t, 65 + n * 0.5, 66 + n * 0.5)}>
          <rect
            x="787"
            y={348 + n * 96}
            width="202"
            height="74"
            rx="5"
            fill="#dbdfcd"
          />
          <circle cx="816" cy={372 + n * 96} r="9" fill="#7a998e" />
          <path
            d={`M800 ${401 + n * 96}Q801 ${382 + n * 96} 816 ${383 + n * 96}Q831 ${382 + n * 96} 832 ${401 + n * 96}`}
            fill="#7a998e"
          />
          <text x="847" y={379 + n * 96} fill="#38594f" fontSize="18">
            Saved person
          </text>
          <path
            d={`M847 ${395 + n * 96}H972`}
            stroke="#9aafa0"
            strokeWidth="4"
          />
        </g>
      ))}
      <g
        transform={`translate(733 0) scale(${1 - state.bookOpen} 1) translate(-733 0)`}
      >
        <rect
          x="713"
          y="253"
          width="327"
          height="449"
          rx="13"
          fill="#3d6b68"
          stroke="#8da99a"
          strokeWidth="3"
        />
        <rect
          x="760"
          y="374"
          width="234"
          height="110"
          rx="3"
          fill="#264c50"
          stroke={gold}
        />
        <text x="877" y="421" textAnchor="middle" fill={cream} fontSize="24">
          EMAIL
        </text>
        <text x="877" y="457" textAnchor="middle" fill={cream} fontSize="24">
          CONTACTS
        </text>
        <path d="M735 273V681" stroke="#96ada0" strokeWidth="3" />
      </g>
      <text x="894" y="765" textAnchor="middle" fill="#bfd1c5" fontSize="22">
        Saved email addresses
      </text>
    </g>
  );
}

function ReceivingInbox({
  t,
  y,
  delay,
  index,
}: {
  t: number;
  y: number;
  delay: number;
  index: number;
}) {
  const state = mechanismState(t);
  const sent = delivery(t, delay);
  return (
    <g opacity={state.recipients * (index === 1 ? 1 : 1 - state.recipientZoom)}>
      <path
        d={`M1045 ${384 + index * 96}C1165 ${384 + index * 96} 1160 ${y} 1320 ${y}`}
        fill="none"
        stroke="#77a69c"
        strokeWidth="3"
        opacity=".7"
      />
      <rect
        x="1320"
        y={y - 76}
        width="389"
        height="152"
        rx="10"
        fill="#ece9d9"
        stroke="#8faaa0"
        strokeWidth="4"
      />
      <path
        d={`M1330 ${y - 76}H1699Q1709 ${y - 76} 1709 ${y - 66}V${y - 36}H1320V${y - 66}Q1320 ${y - 76} 1330 ${y - 76}`}
        fill="#396464"
      />
      <text x="1342" y={y - 49} fontSize="21" fill={cream}>
        Inbox
      </text>
      <circle cx="1685" cy={y - 57} r="5" fill="#8db9ab" />
      <g opacity={ramp(t, delay + 2.3, delay + 2.8)}>
        <rect
          x="1334"
          y={y - 22}
          width="360"
          height="48"
          rx="4"
          fill="#e1c682"
        />
        <path
          d={`M1348 ${y - 7}H1379V${y + 13}H1348Z`}
          fill="#faf0cb"
          stroke="#8f743f"
          strokeWidth="2"
        />
        <path
          d={`M1348 ${y - 7}L1364 ${y + 4}L1379 ${y - 7}`}
          fill="none"
          stroke="#8f743f"
          strokeWidth="2"
        />
        <text x="1395" y={y + 9} fill="#3d5045" fontSize="23" fontWeight="bold">
          ILOVEYOU
        </text>
        <text x="1342" y={y + 55} fill="#53665d" fontSize="20">
          Attachment: not run
        </text>
      </g>
      <g
        transform={`translate(${mix(1050, 1305, sent.progress)} ${mix(384 + index * 96, y, sent.progress)})`}
        opacity={sent.opacity}
      >
        <rect
          x="-45"
          y="-29"
          width="90"
          height="59"
          rx="4"
          fill="#f2d79b"
          stroke="#bd9a56"
          strokeWidth="2"
        />
        <path
          d="M-43 -27 0 4 43 -27M-43 28-12 1M43 28 12 1"
          fill="none"
          stroke="#ac8948"
          strokeWidth="2"
        />
      </g>
    </g>
  );
}

export function Mechanism({
  t,
  hideCaptions = false,
}: {
  t: number;
  hideCaptions?: boolean;
}) {
  const state = mechanismState(t);
  const cue = CONTINUATION[continuationCue(t)];
  // Move the full scene as one camera, never detach the file from its context.
  const scale = mix(1, 2.2, state.recipientZoom);
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 48% 44%,#254843,#112930 46%,#07141e 82%)",
        color: cream,
        fontFamily: "Arial, sans-serif",
        overflow: "hidden",
      }}
    >
      <Network t={24} opacity={state.monitor} />
      <EmailWindow t={t} />
      <div
        style={{
          position: "absolute",
          left: 1030,
          top: 340,
          width: 610,
          opacity: state.instructions,
        }}
      >
        <div
          style={{
            fontFamily: "Georgia,serif",
            fontSize: 51,
            marginBottom: 30,
          }}
        >
          Instructions, not a love letter.
        </div>
        <svg width="570" height="170" viewBox="0 0 570 170">
          <path
            d="M22 35H340M22 84H457M22 133H387"
            stroke="#83b3a5"
            strokeWidth="11"
            strokeLinecap="round"
          />
          {[35, 84, 133].map((y, i) => (
            <circle
              key={y}
              cx={22 + 280 * ramp(t, 44 + i * 0.5, 46 + i * 0.5)}
              cy={y}
              r="10"
              fill={gold}
            />
          ))}
        </svg>
        <div style={{ fontSize: 27, color: "#bfd1c4" }}>
          A program tells a computer what to do.
        </div>
      </div>
      <svg
        viewBox="0 0 1920 1080"
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          transformOrigin: "0 0",
          transform: `translate(${mix(0, -2370, state.recipientZoom)}px,${mix(0, -565, state.recipientZoom)}px) scale(${scale})`,
        }}
      >
        <InsideComputer t={t} />
        <ContactBook t={t} />
        {MAIL_ROUTES.map((route, index) => (
          <ReceivingInbox key={route.id} t={t} {...route} index={index} />
        ))}
        <g
          opacity={ramp(t, 24.4, 25.4)}
          transform={`translate(${state.fileX} ${state.fileY}) scale(${state.fileScale}) translate(-90 -110)`}
        >
          <FileDrawing running={state.running} />
        </g>
        <g opacity={ramp(t, 90, 92) * (1 - ramp(t, 98, 99))}>
          <path
            d="M1600 510V555H1470"
            stroke={gold}
            strokeWidth="2"
            fill="none"
          />
          <text x="1435" y="591" fill={cream} fontSize="22">
            Received ≠ run
          </text>
        </g>
      </svg>
      {!hideCaptions ? (
        <>
          <div
            style={{
              position: "absolute",
              top: 45,
              left: 96,
              fontSize: 19,
              letterSpacing: 4,
              color: "#c3d1c4",
              opacity: ramp(t, 25, 26),
            }}
          >
            HISTORY LAB <span style={{ color: gold }}> / </span> INSIDE THE
            MESSAGE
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
            Re-created examples. No real code, contacts, or exact transmission
            counts.
          </div>
        </>
      ) : null}
    </AbsoluteFill>
  );
}

export function ConnectedHistorySequence() {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return t < 24 ? <HistorySequence /> : <Mechanism t={t} />;
}
