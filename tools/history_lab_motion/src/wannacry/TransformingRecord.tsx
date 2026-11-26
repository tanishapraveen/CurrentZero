import { glide } from "./state";
import { LETTERS, fragmentAt } from "./documentMotion";

export function TransformingRecord({ t }: { t: number }) {
  const transformed = glide(t, 23, 26.3);
  return (
    <g data-document="appointment-record">
      <rect
        width="1000"
        height="640"
        rx="8"
        fill="#fbfdff"
        stroke="#b7ceda"
        strokeWidth="2"
      />
      <g opacity={1 - transformed}>
        <path d="M120 198H880" stroke="#53a4b0" strokeWidth="4" />
        {[238, 318, 398, 478].map((y) => (
          <rect
            key={y}
            x="108"
            y={y}
            width="780"
            height="62"
            rx="4"
            fill="#eef5f8"
          />
        ))}
        <rect x="120" y="113" width="56" height="8" rx="4" fill="#3293a0" />
        <path d="M192 117H272" stroke="#c6dbe3" strokeWidth="6" />
      </g>
      {LETTERS.map((letter, i) => {
        const s = fragmentAt(t, i);
        return (
          <g
            key={i}
            transform={`translate(${s.x} ${s.y}) rotate(${s.rotation}) scale(${s.scale})`}
          >
            <text
              fontFamily="HistorySans, sans-serif"
              fontSize={letter.size}
              fontWeight={letter.weight}
              fill={letter.row === 0 ? "#14374e" : "#31586a"}
              opacity={s.textOpacity}
            >
              {letter.char}
            </text>
            <g
              opacity={s.shapeOpacity}
              fill={
                i % 9 === 0 ? "#cb7669" : i % 3 === 0 ? "#6194a5" : "#254d67"
              }
            >
              {i % 3 === 0 ? (
                <path d="M0-23H18V-15H10V-5H0Z" />
              ) : i % 3 === 1 ? (
                <path d="M0-22L19-19L14 0L-3-4Z" />
              ) : (
                <>
                  <rect y="-22" width="9" height="18" rx="2" />
                  <rect x="13" y="-12" width="7" height="9" rx="1" />
                </>
              )}
            </g>
          </g>
        );
      })}
    </g>
  );
}
