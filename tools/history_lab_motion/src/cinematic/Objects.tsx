import { staticFile } from "remotion";
import { ramp, mix } from "./state";

export const C = {
  cream: "#e9dfc5",
  ink: "#172f34",
  teal: "#87baaf",
  amber: "#d8b674",
  paper: "#f2eedf",
  red: "#c48077",
  dim: "#41646a",
};
export function Envelope({
  x = 0,
  y = 0,
  size = 70,
  opacity = 1,
  angle = 0,
}: {
  x?: number;
  y?: number;
  size?: number;
  opacity?: number;
  angle?: number;
}) {
  return (
    <g
      transform={`translate(${x} ${y}) rotate(${angle}) scale(${size / 100})`}
      opacity={opacity}
    >
      <rect
        x={-50}
        y={-33}
        width={100}
        height={66}
        rx={5}
        fill={C.cream}
        stroke="#0a2029"
        strokeWidth={3}
      />
      <path
        d="M-47 29L-9 -3Q0 -10 9 -3L47 29M-48 -29L-5 7Q0 11 5 7L48 -29"
        fill="none"
        stroke="#809b91"
        strokeWidth={2.5}
      />
      <path d="M-44 -27H44" stroke="white" strokeOpacity={0.5} />
    </g>
  );
}
export function FileSheet({
  x = 0,
  y = 0,
  size = 1,
  damaged = false,
  opacity = 1,
}: {
  x?: number;
  y?: number;
  size?: number;
  damaged?: boolean;
  opacity?: number;
}) {
  return (
    <g transform={`translate(${x} ${y}) scale(${size})`} opacity={opacity}>
      <path
        d={
          damaged
            ? "M-48 -67H20L47 -39V-9L29 4L43 19L27 31L39 51L22 67H-48Z"
            : "M-48 -67H20L47 -39V67H-48Z"
        }
        fill={damaged ? "#a59386" : C.paper}
        stroke={damaged ? C.red : C.teal}
        strokeWidth={2}
      />
      <path d="M20 -67V-39H47" fill="#bfcebe" />
      <path
        d="M-32 -22H25M-32 -5H18M-32 12H25M-32 29H6"
        stroke={damaged ? "#705854" : "#6f9991"}
        strokeWidth={4}
      />
      {damaged && (
        <path
          d="M5 -31L-6 -11L7 5L-8 28L2 46"
          fill="none"
          stroke="#553f3c"
          strokeWidth={3}
        />
      )}
    </g>
  );
}
export function Computer({
  x = 0,
  y = 0,
  size = 1,
  open = 0,
  sender = 0,
  pulse = 0,
  opacity = 1,
}: {
  x?: number;
  y?: number;
  size?: number;
  open?: number;
  sender?: number;
  pulse?: number;
  opacity?: number;
}) {
  if (!opacity) return null;
  return (
    <g transform={`translate(${x} ${y}) scale(${size})`} opacity={opacity}>
      <ellipse
        cx={-10}
        cy={337}
        rx={400}
        ry={38}
        fill="#020d13"
        opacity={0.6}
      />
      <image
        href={staticFile("monitor.svg")}
        x={-450}
        y={-370}
        width={900}
        height={740}
      />
      <image
        href={staticFile("inbox.svg")}
        x={-303}
        y={-273}
        width={468}
        height={312}
      />
      <rect x={-192} y={-162} width={340} height={32} fill="#e6cc8a" />
      <text
        x={-158}
        y={-141}
        fontFamily="Arial"
        fontSize={15}
        fontWeight={700}
        fill={C.ink}
      >
        ILOVEYOU
      </text>
      <g opacity={open}>
        <rect
          x={-289}
          y={-220}
          width={441}
          height={245}
          fill={C.paper}
          stroke="#49716c"
          strokeWidth={2}
        />
        <rect x={-289} y={-220} width={441} height={28} fill="#416c68" />
        <circle cx={-271} cy={-206} r={4} fill={C.cream} />
        <text x={-252} y={-201} fontSize={12} fontFamily="Arial" fill="white">
          ILOVEYOU
        </text>
        <text x={-267} y={-155} fontSize={24} fontFamily="Georgia" fill={C.ink}>
          ILOVEYOU
        </text>
        <path
          d="M-265 -124H106M-265 -104H64M-265 -84H87"
          stroke="#c3ccbd"
          strokeWidth={7}
        />
        <rect
          x={-268}
          y={-48}
          width={398}
          height={50}
          rx={3}
          fill="#d9ded0"
          stroke="#94aaa0"
        />
        <path
          d="M-250 -35H-235L-230 -29V-9H-250Z"
          fill={C.paper}
          stroke="#5b7971"
        />
        <text x={-218} y={-18} fontSize={13} fontFamily="Arial" fill={C.ink}>
          LOVE-LETTER-FOR-YOU.TXT.VBS
        </text>
      </g>
      <g opacity={sender} transform="translate(-243 -118)">
        <circle r={33} fill={C.teal} />
        <circle cy={-7} r={10} fill={C.ink} />
        <path d="M-18 19Q-17 1 0 1Q17 1 18 19" fill={C.ink} />
        <path d="M40 0H174" stroke={C.teal} strokeWidth={5} />
      </g>
      <g opacity={pulse}>
        <rect
          x={-303}
          y={-273}
          width={468}
          height={312}
          fill="#153834"
          opacity={0.8}
        />
        <path
          d="M-68 -115H40V-180H127M-68 -115H-218V-45H-264M-68 -115V8"
          fill="none"
          stroke={C.amber}
          strokeWidth={5}
        />
        <circle cx={-68} cy={-115} r={38} fill={C.amber} />
        <FileSheet x={-68} y={-115} size={0.37} />
        {[
          [-218, -45],
          [127, -180],
          [-68, 8],
        ].map(([cx, cy]) => (
          <circle key={`${cx}`} cx={cx} cy={cy} r={8} fill={C.teal} />
        ))}
      </g>
    </g>
  );
}
export function AddressBook({ t, opacity }: { t: number; opacity: number }) {
  if (!opacity) return null;
  const repeat = t > 120;
  const age = t - (repeat ? 134 : 49);
  return (
    <g
      opacity={opacity}
      transform={`translate(${mix(1340, 1650, ramp(age, 0, 4))} 540)`}
    >
      <path
        d="M-222 -282Q-105 -309 0 -273Q105 -309 222 -282V237Q105 215 0 253Q-105 215 -222 237Z"
        fill="#132d35"
        opacity={0.65}
        transform="translate(12 18)"
      />
      <path
        d="M-222 -282Q-105 -309 0 -273Q105 -309 222 -282V237Q105 215 0 253Q-105 215 -222 237Z"
        fill={C.cream}
        stroke="#b7b59c"
        strokeWidth={4}
      />
      <path d="M0 -273V253" stroke="#8b9d8d" strokeWidth={3} />
      {[0, 1, 2, 3, 4, 5].map((i) => (
        <g
          key={i}
          transform={`translate(${i % 2 ? 35 : -183} ${-220 + Math.floor(i / 2) * 141})`}
        >
          <circle cx={23} cy={24} r={24} fill="#87a69a" />
          <circle cx={23} cy={17} r={8} fill={C.cream} />
          <path d="M8 39Q9 23 23 23Q37 23 38 39" fill={C.cream} />
          <path
            d="M59 13H155M59 29H132M2 70H151M2 84H134"
            stroke="#758c7d"
            strokeWidth={5}
          />
          <circle
            cx={159}
            cy={82}
            r={8}
            fill={C.teal}
            opacity={ramp(age, 2 + i * 0.6, 3 + i * 0.6)}
          />
        </g>
      ))}
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const p = ramp(age, 4 + i * 0.7, 9 + i * 0.7);
        return (
          <Envelope
            key={i}
            x={mix(165, 680 + (i % 2) * 140, p)}
            y={mix(-185 + i * 70, -450 + i * 180, p)}
            size={mix(24, 82, p)}
            opacity={p > 0 ? 1 - ramp(p, 0.85, 1) : 0}
            angle={mix(0, -12 + i * 4, p)}
          />
        );
      })}
    </g>
  );
}
export function MailRacks({ t, opacity }: { t: number; opacity: number }) {
  if (!opacity) return null;
  const age = t - 163;
  const pressure = ramp(age, 1, 9);
  return (
    <g
      opacity={opacity}
      transform={`translate(${mix(1370, 1170, ramp(age, 0, 8))} 580)`}
    >
      <path d="M-475 299H575L665 399H-565Z" fill="#0a2029" />
      <ellipse cx={35} cy={320} rx={480} ry={48} fill="#020c12" opacity={0.7} />
      {[0, 1, 2].map((i) => (
        <g key={i} transform={`translate(${-430 + i * 310} -340)`}>
          <path
            d="M0 0H246L270 22V625H0Z"
            fill="#658077"
            stroke="#acc0a6"
            strokeWidth={3}
          />
          <path d="M246 0V625H270V22Z" fill="#3b5754" />
          <rect x={16} y={22} width={215} height={575} rx={6} fill="#152d32" />
          {Array.from({ length: 7 }, (_, n) => (
            <g key={n} transform={`translate(27 ${38 + n * 79})`}>
              <rect
                width={191}
                height={64}
                rx={4}
                fill="#28474b"
                stroke="#78998e"
              />
              <path
                d="M14 14H131M14 24H131M14 34H131M14 44H131"
                stroke="#142c33"
                strokeWidth={4}
              />
              <circle
                cx={163}
                cy={20}
                r={5}
                fill={
                  i === 2 && pressure > 0.9
                    ? "#29403d"
                    : pressure > 0.4
                      ? C.amber
                      : C.teal
                }
              />
              <circle
                cx={163}
                cy={40}
                r={4}
                fill={pressure > 0.85 ? C.red : "#43685f"}
              />
            </g>
          ))}
          <path d="M39 626V646M222 626V646" stroke="#657d70" strokeWidth={14} />
        </g>
      ))}
      {Array.from({ length: 25 }, (_, i) => {
        const p = ramp(age, i * 0.17, 4 + i * 0.17);
        return (
          <Envelope
            key={i}
            x={mix(-920 - i * 17, -355 + (i % 5) * 57, p)}
            y={-160 + Math.floor(i / 5) * 69}
            size={73}
            opacity={ramp(age, i * 0.18, 1 + i * 0.18) * 0.96}
            angle={((i % 3) - 1) * 6}
          />
        );
      })}
    </g>
  );
}
export function Institution({ opacity }: { opacity: number }) {
  if (!opacity) return null;
  return (
    <g opacity={opacity} transform="translate(1080 585)">
      <ellipse cx={0} cy={315} rx={600} ry={48} fill="#021018" />
      <path
        d="M-525 -250H430L520 -192V279H-525Z"
        fill="#859b8d"
        stroke="#c8c9ae"
        strokeWidth={3}
      />
      <path d="M430 -250V279H520V-192Z" fill="#456361" />
      <rect x={-496} y={-216} width={899} height={49} fill="#b8bba0" />
      {Array.from({ length: 45 }, (_, i) => (
        <g
          key={i}
          transform={`translate(${-478 + (i % 9) * 97} ${-140 + Math.floor(i / 9) * 74})`}
        >
          <rect
            width={70}
            height={48}
            fill={i % 7 === 0 ? "#b4c3a8" : "#213f44"}
          />
          <path d="M35 0V48M0 24H70" stroke="#839d90" strokeWidth={2} />
        </g>
      ))}
      <rect x={-64} y={215} width={142} height={64} fill="#142f38" />
      <path d="M7 215V279" stroke="#91a99c" strokeWidth={3} />
      <path d="M-570 280H568V297H-570M-600 298H600V313H-600" fill="#bac0a8" />
    </g>
  );
}
