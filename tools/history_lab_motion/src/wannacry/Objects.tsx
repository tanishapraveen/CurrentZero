import { SCREEN, ease, mix } from "./state";

export function Lock({
  x = 0,
  y = 0,
  size = 1,
  color = "#fff6f2",
}: {
  x?: number;
  y?: number;
  size?: number;
  color?: string;
}) {
  return (
    <g transform={`translate(${x} ${y}) scale(${size})`}>
      <path
        d="M-22 0V-17a22 22 0 0 1 44 0V0"
        fill="none"
        stroke={color}
        strokeWidth="6"
      />
      <rect x="-32" y="-2" width="64" height="49" rx="8" fill={color} />
      <circle cy="17" r="5" fill="#a9504c" />
      <path
        d="M0 20V32"
        stroke="#a9504c"
        strokeWidth="4"
        strokeLinecap="round"
      />
    </g>
  );
}
export function WorkScreen({
  time,
  warning,
}: {
  time: number;
  warning: number;
}) {
  const cursorX = 1120 + ease(time, 6.4, 8.9) * 77;
  const cursorY = 587 - ease(time, 6.4, 8.9) * 37;
  return (
    <g>
      <rect {...SCREEN} fill="#eaf3f7" />
      <rect x="950" y="330" width="570" height="30" fill="#28899a" />
      <text x="963" y="351" fill="white" fontSize="14" fontWeight="700">
        Reception workspace
      </text>
      <text x="1470" y="350" fill="#e3f5f8" fontSize="12">
        09:30
      </text>
      <rect x="950" y="360" width="44" height="264" fill="#cde2eb" />
      {[386, 428, 470, 512].map((y, i) => (
        <g key={y}>
          <rect
            x="960"
            y={y}
            width="23"
            height="24"
            rx="4"
            fill={i === 2 ? "#76b1c0" : "#e7f2f6"}
          />
          <path
            d={`M966 ${y + 8}H978M966 ${y + 13}H978M966 ${y + 18}H975`}
            stroke="#558c9f"
            strokeWidth="1.5"
          />
        </g>
      ))}
      <text x="1005" y="383" fill="#31566a" fontSize="14" fontWeight="700">
        Appointments
      </text>
      <g opacity={1 - warning}>
        <rect
          x="1299"
          y="376"
          width="201"
          height="227"
          rx="5"
          fill="#fafdff"
          stroke="#bcd5e0"
        />
        <text x="1312" y="401" fontSize="13" fontWeight="700" fill="#3c6678">
          Today's schedule
        </text>
        {[0, 1, 2, 3, 4].map((i) => (
          <g key={i}>
            <rect
              x="1310"
              y={416 + i * 33}
              width="178"
              height="27"
              rx="3"
              fill={i === 1 ? "#ddf0ec" : "#eef5f8"}
            />
            <text x="1319" y={434 + i * 33} fontSize="10" fill="#597d8d">
              {["09:00", "09:30", "10:00", "10:30", "11:00"][i]}
            </text>
            <path
              d={`M1360 ${429 + i * 33}H1475M1360 ${435 + i * 33}H1442`}
              stroke="#bad1dc"
              strokeWidth="3"
            />
            {i === 1 ? (
              <circle cx="1480" cy="429" r="3" fill="#51a68f" />
            ) : null}
          </g>
        ))}
      </g>
      {/* One file window occupies the same coordinates throughout the journey. */}
      <rect
        x="1004"
        y="392"
        width="272"
        height="193"
        rx="4"
        fill="#d3e5ee"
        stroke="#8cb2c4"
        strokeWidth="2"
      />
      <rect x="1005" y="393" width="270" height="7" fill="#80adbd" />
      <path
        d="M1240 396H1248M1261 395L1264 398M1264 395L1261 398"
        stroke="#ecf7fa"
        strokeWidth="1"
      />
      <rect x="950" y="625" width="570" height="25" fill="#e0edf3" />
      <circle
        cx="964"
        cy="637"
        r="4"
        fill={warning > 0.5 ? "#c77469" : "#53a18e"}
      />
      <path d="M977 637H1031" stroke="#a8c5d4" strokeWidth="3" />
      <g opacity={1 - warning}>
        <path
          d={`M${cursorX} ${cursorY}l0 17 5-5 5 8 4-2-5-8h8Z`}
          fill="white"
          stroke="#375c70"
          strokeWidth="1.3"
        />
      </g>
      <rect {...SCREEN} fill="#b95853" opacity={warning * 0.075} />
    </g>
  );
}
export function WarningPanel({
  warning,
  takeover,
}: {
  warning: number;
  takeover: number;
}) {
  if (warning <= 0) return null;
  const left = mix(1290, SCREEN.x, takeover);
  const width = SCREEN.x + SCREEN.width - left;
  const center = left + width / 2;
  return (
    <g opacity={warning} data-locked-screen="synthetic">
      <rect
        x={left}
        y={SCREEN.y}
        width={width}
        height={SCREEN.height}
        fill="#af504b"
      />
      <rect
        x={left + 7}
        y={SCREEN.y + 7}
        width={width - 14}
        height={SCREEN.height - 14}
        rx="3"
        fill="none"
        stroke="#d88a7d"
        strokeWidth="1.5"
      />
      <path
        d={`M${left + 1} ${SCREEN.y}V${SCREEN.y + SCREEN.height}`}
        stroke="#e2a497"
        strokeWidth="2"
      />
      <Lock x={center} y={405} size={mix(0.75, 1.15, takeover)} />
      <text
        x={center}
        y={490}
        textAnchor="middle"
        fill="#fff7f4"
        fontWeight="700"
        fontSize={mix(24, 36, takeover)}
      >
        FILES LOCKED
      </text>
      <path
        d={`M${center - width * 0.27} 516H${center + width * 0.27}`}
        stroke="#d78479"
        strokeWidth="2"
      />
      <text
        x={center}
        y={550}
        textAnchor="middle"
        fill="#ffe4dc"
        fontSize={mix(16, 24, takeover)}
        fontWeight="700"
      >
        PAYMENT DEMANDED
      </text>
      <path
        d={`M${center - width * 0.18} 582H${center + width * 0.18}M${center - width * 0.12} 592H${center + width * 0.12}`}
        stroke="#d98a7e"
        strokeWidth="3"
        opacity=".6"
      />
    </g>
  );
}
