import { ease } from "./state";

// Original vector environment: physical supports, depth, daylight; no characters.
export function Hospital({
  time,
  interrupted,
  drift,
  prefix,
}: {
  time: number;
  interrupted: number;
  drift: number;
  prefix: string;
}) {
  const paper = ease(time, 1.5, 12) * 38;
  const light =
    (ease(time, 3.1, 3.3) - ease(time, 4.8, 5.2)) * (1 - interrupted);
  return (
    <g>
      <defs>
        <linearGradient id={prefix + "wall"} x2="0" y2="1">
          <stop stopColor="#f9fcfe" />
          <stop offset="1" stopColor="#e4eef3" />
        </linearGradient>
        <linearGradient id={prefix + "glass"} x2="0" y2="1">
          <stop stopColor="#c8e5f2" />
          <stop offset="1" stopColor="#f5fbfd" />
        </linearGradient>
        <linearGradient id={prefix + "floor"} x2="0" y2="1">
          <stop stopColor="#d5e1e6" />
          <stop offset="1" stopColor="#edf3f6" />
        </linearGradient>
        <linearGradient id={prefix + "counter"} x2="0" y2="1">
          <stop stopColor="#fafdff" />
          <stop offset=".13" stopColor="#e4edf1" />
          <stop offset="1" stopColor="#cbdde6" />
        </linearGradient>
        <linearGradient id={prefix + "bezel"} x2="1" y2="1">
          <stop stopColor="#364e5d" />
          <stop offset=".6" stopColor="#172e3d" />
          <stop offset="1" stopColor="#0c2130" />
        </linearGradient>
      </defs>
      <rect x="-600" y="-300" width="3200" height="1700" fill="#eaf2f6" />
      <g transform={`translate(${drift * 0.035} 0)`}>
        <rect width="1920" height="780" fill={`url(#${prefix}wall)`} />
        {/* Glazed entrance and corridor establish an institutional workplace. */}
        <rect
          x="78"
          y="116"
          width="436"
          height="520"
          rx="4"
          fill="#bed4df"
          stroke="#c1d3dc"
          strokeWidth="12"
        />
        <rect
          x="94"
          y="130"
          width="194"
          height="490"
          fill={`url(#${prefix}glass)`}
        />
        <rect
          x="300"
          y="130"
          width="196"
          height="490"
          fill={`url(#${prefix}glass)`}
        />
        <path d="M95 394H496M294 122V633" stroke="#a4bdca" strokeWidth="8" />
        <path
          d="M108 383H482"
          stroke="white"
          strokeOpacity=".8"
          strokeWidth="18"
        />
        <path
          d="M274 416V470M313 416V470"
          stroke="#738f9f"
          strokeWidth="5"
          strokeLinecap="round"
        />
        <path
          d="M106 132L238 132L106 322M325 132L467 132L325 352"
          fill="white"
          opacity=".25"
        />
        <path d="M0 82H1920" stroke="#d1e1e8" strokeWidth="4" />
        <rect
          x="0"
          y="760"
          width="1920"
          height="320"
          fill={`url(#${prefix}floor)`}
        />
        <path
          d="M0 760H1920M0 902H1920M270 760L120 1080M625 760L570 1080M1530 760L1670 1080"
          stroke="#bdcfd8"
          strokeWidth="2"
          opacity=".65"
        />
        <path d="M0 755H1920" stroke="#b5c9d4" strokeWidth="13" />
        <path d="M97 636L515 636L730 917L149 917Z" fill="white" opacity=".19" />
        {/* Directional signs use arrows and words, never people pictograms. */}
        <rect
          x="567"
          y="260"
          width="254"
          height="114"
          rx="7"
          fill="#e3f0f3"
          stroke="#bad4de"
          strokeWidth="2"
        />
        <path
          d="M589 292H615M606 284L615 292L606 300M615 343H589M598 335L589 343L598 351"
          stroke="#257d8b"
          strokeWidth="3"
          fill="none"
        />
        <text x="634" y="299" fontSize="21" fill="#315b6b">
          Appointments
        </text>
        <text x="634" y="350" fontSize="21" fill="#315b6b">
          Waiting area
        </text>
        <rect
          x="895"
          y="132"
          width="447"
          height="91"
          rx="7"
          fill="#fafdff"
          stroke="#c4d9e2"
          strokeWidth="2"
        />
        <path d="M934 154V199M912 176H956" stroke="#3297a4" strokeWidth="10" />
        <text
          x="979"
          y="186"
          fontSize="34"
          letterSpacing="3"
          fontWeight="700"
          fill="#24465b"
        >
          RECEPTION
        </text>
        {/* Simple wall clock, exactly frame-derived. */}
        <g transform="translate(1489 173)">
          <circle r="54" fill="#b7cbd5" />
          <circle r="49" fill="#fbfdff" />
          {Array.from({ length: 12 }, (_, i) => (
            <path
              key={i}
              d="M0-41V-36"
              transform={`rotate(${i * 30})`}
              stroke="#456476"
              strokeWidth="2"
            />
          ))}
          <path
            d="M0 0L-24-9M0 0V-31"
            stroke="#18394e"
            strokeWidth="4"
            strokeLinecap="round"
            fill="none"
          />
          <path
            d="M0 8V-38"
            transform={`rotate(${time * 6})`}
            stroke="#559ba8"
            strokeWidth="2"
          />
          <circle r="4" fill="#18394e" />
        </g>
        {/* Daylight window above a built-in storage unit. */}
        <rect
          x="1634"
          y="99"
          width="286"
          height="407"
          fill="#fafdff"
          stroke="#cfdee5"
          strokeWidth="14"
        />
        <rect
          x="1645"
          y="111"
          width="275"
          height="381"
          fill={`url(#${prefix}glass)`}
        />
        <path
          d="M1780 112V493M1645 305H1920"
          stroke="#d9e6ec"
          strokeWidth="10"
        />
        <path
          d="M1647 486V418H1693V392H1740V430H1810V404H1876V444H1920V486"
          fill="#abc8d6"
          opacity=".45"
        />
        <path d="M1625 507H1920" stroke="#b9cdd9" strokeWidth="12" />
        <rect
          x="1640"
          y="560"
          width="278"
          height="199"
          rx="3"
          fill="#d4e2e9"
          stroke="#b2c8d4"
          strokeWidth="2"
        />
        <path d="M1779 563V750" stroke="#b3c9d4" strokeWidth="3" />
        <path
          d="M1759 611V637M1798 611V637"
          stroke="#7897a8"
          strokeWidth="5"
          strokeLinecap="round"
        />
        {/* Three waiting chairs are attached to a visible floor-standing frame. */}
        <ellipse
          cx="431"
          cy="807"
          rx="282"
          ry="17"
          fill="#aebfca"
          opacity=".2"
        />
        <path
          d="M191 730H669M233 733V801M632 733V801"
          stroke="#90a7b4"
          strokeWidth="10"
          strokeLinecap="round"
        />
        {[211, 367, 523].map((x) => (
          <g key={x}>
            <path
              d={`M${x} 666V757M${x + 110} 666V757`}
              stroke="#879eae"
              strokeWidth="7"
            />
            <rect
              x={x - 4}
              y="583"
              width="120"
              height="108"
              rx="21"
              fill="#5e9eae"
              stroke="#477d92"
              strokeWidth="3"
            />
            <path
              d={`M${x + 8} 599Q${x + 55} 586 ${x + 106} 599`}
              stroke="#8cbdc9"
              strokeWidth="3"
              fill="none"
            />
            <path
              d={`M${x - 12} 696H${x + 124}L${x + 132} 728H${x - 20}Z`}
              fill="#72aebc"
              stroke="#4f8598"
              strokeWidth="3"
            />
          </g>
        ))}
      </g>
      {/* Reception counter is visibly grounded. Monitor is fixed to its stand. */}
      <ellipse
        cx="1250"
        cy="1001"
        rx="650"
        ry="27"
        fill="#799aa9"
        opacity=".15"
      />
      <path
        d="M713 731H1853L1900 785H673Z"
        fill="#f8fbfd"
        stroke="#bdcfda"
        strokeWidth="3"
      />
      <rect x="678" y="785" width="1214" height="19" rx="3" fill="#a4becb" />
      <path
        d="M705 804H1858V988H705Z"
        fill={`url(#${prefix}counter)`}
        stroke="#bed0da"
        strokeWidth="2"
      />
      <path
        d="M726 833H1835V944H726Z"
        fill="#eef5f7"
        stroke="#cbdee5"
        strokeWidth="2"
      />
      <path d="M705 978H1858V992H705Z" fill="#94afbe" />
      <path
        d="M755 852H835"
        stroke="#3d95a2"
        strokeWidth="7"
        strokeLinecap="round"
      />
      <path d="M755 872H904M755 887H876" stroke="#b7d0dc" strokeWidth="5" />
      {/* Monitor support, cable and bezel. */}
      <path
        d="M1233 681Q1251 723 1335 744"
        stroke="#8ca5b2"
        strokeWidth="3"
        fill="none"
      />
      <path d="M1202 671L1192 733H1280L1268 671" fill="#617c8b" />
      <path
        d="M1135 735H1339L1362 751H1117Z"
        fill="#4a6374"
        stroke="#718b9b"
        strokeWidth="2"
      />
      <rect
        x="926"
        y="306"
        width="618"
        height="370"
        rx="14"
        fill={`url(#${prefix}bezel)`}
        stroke="#748e9d"
        strokeWidth="3"
      />
      <path d="M949 317H1521" stroke="#7e94a1" strokeWidth="2" opacity=".5" />
      <rect x="948" y="328" width="574" height="324" rx="3" fill="#091d2b" />
      <circle
        cx="1514"
        cy="663"
        r="3"
        fill={interrupted > 0.5 ? "#d78578" : "#7fb9aa"}
      />
      <path
        d="M1212 663H1254"
        stroke="#65808e"
        strokeWidth="3"
        strokeLinecap="round"
      />
      <path
        d="M974 736H1535L1562 777H948Z"
        fill="#c27670"
        opacity={interrupted * 0.065}
      />
      {/* Keyboard and mouse: recognizable keys, grounded on the desktop. */}
      <path
        d="M1030 756H1412L1435 784H1009Z"
        fill="#d1dfe7"
        stroke="#9db4c2"
        strokeWidth="2"
      />
      {[0, 1, 2].map((r) => (
        <g key={r}>
          {Array.from({ length: 17 }, (_, i) => (
            <rect
              key={i}
              x={1038 + i * 21 - r * 4}
              y={760 + r * 6}
              width="17"
              height="4"
              rx=".8"
              fill="#f8fcfe"
              stroke="#a4bac7"
              strokeWidth=".7"
            />
          ))}
        </g>
      ))}
      <path d="M1141 780H1284" stroke="#fafcfd" strokeWidth="4" />
      <path
        d="M1460 769Q1451 748 1473 747Q1496 746 1502 768Q1484 782 1460 769Z"
        fill="#e0e9ee"
        stroke="#99b1bf"
        strokeWidth="2"
      />
      <path d="M1474 749L1477 760" stroke="#98b2c0" strokeWidth="2" />
      {/* Printer has a feeding sheet which stops on interruption. */}
      <g transform="translate(747 626)">
        <rect
          x="11"
          y="-44"
          width="101"
          height="89"
          rx="3"
          fill="#eef5f8"
          stroke="#aac2ce"
          strokeWidth="2"
        />
        <path d="M25-26H98M25-17H89M25-8H98" stroke="#bfd4de" strokeWidth="3" />
        <rect
          y="5"
          width="132"
          height="102"
          rx="10"
          fill="#e5eef3"
          stroke="#9fb9c8"
          strokeWidth="2"
        />
        <path d="M0 40H132" stroke="#bacdd9" strokeWidth="3" />
        <rect x="16" y="61" width="100" height="14" rx="3" fill="#6e8c9e" />
        <rect
          x="21"
          y="65"
          width="90"
          height={22 + paper}
          fill="white"
          stroke="#b7cbd7"
          strokeWidth="1.5"
        />
        <path
          d={`M33 ${78 + paper * 0.6}H96M33 ${85 + paper * 0.6}H86`}
          stroke="#cfdee6"
          strokeWidth="2"
        />
        <circle cx="111" cy="24" r="4" fill="#5a9c94" />
        <path d="M16 101H122" stroke="#abc0cc" strokeWidth="4" />
      </g>
      {/* A conventional desk phone, with a brief normal-status indicator. */}
      <g transform="translate(1589 674)">
        <path
          d="M0 25H112L135 67H-9Z"
          fill="#d8e5ec"
          stroke="#8ca9ba"
          strokeWidth="2"
        />
        <rect x="32" y="33" width="55" height="14" rx="2" fill="#95bac5" />
        {[0, 1, 2].map((r) =>
          [0, 1, 2].map((c) => (
            <rect
              key={r * 3 + c}
              x={42 + c * 13}
              y={50 + r * 5}
              width="8"
              height="3"
              rx="1"
              fill="#7697aa"
            />
          )),
        )}
        <path
          d="M-2 18Q-4 4 10 3H27V13H86V3H102Q119 5 114 20H89L81 15H33L25 20Z"
          fill="#7895a7"
          stroke="#55788e"
          strokeWidth="2"
        />
        <path
          d="M2 21Q-21 28-7 37Q-23 46-7 51"
          stroke="#829dac"
          strokeWidth="2"
          fill="none"
        />
        <circle
          cx="112"
          cy="33"
          r={3 + light}
          fill="#55b5a0"
          opacity={0.25 + light * 0.75}
        />
      </g>
      {/* Document tray and clipped blank administrative sheet, no personal data. */}
      <g transform="translate(1741 703)">
        <path
          d="M0 0H90L105 42H-12Z"
          fill="#9ebcc9"
          stroke="#739aaa"
          strokeWidth="2"
        />
        <path d="M2 3H86L96 33H-5Z" fill="#fafdff" />
        <path d="M-12 36H105V48H-12Z" fill="#81a6b7" />
        <text x="15" y="45" fill="white" fontSize="8" letterSpacing="1">
          DOCUMENTS
        </text>
      </g>
      <g transform={`translate(${800 + drift * 0.01} 761) rotate(-7)`}>
        <path
          d="M0 0H111L117 55H-6Z"
          fill="#8aa9b9"
          stroke="#638a9f"
          strokeWidth="2"
        />
        <path d="M7 6H103L107 48H1Z" fill="#fafdff" />
        <rect
          x="35"
          y="-3"
          width="45"
          height="12"
          rx="3"
          fill="#b7cbd6"
          stroke="#7c9cae"
        />
        <path
          d="M18 20H90M18 29H83M18 38H90"
          stroke="#cadbe4"
          strokeWidth="3"
        />
      </g>
    </g>
  );
}
