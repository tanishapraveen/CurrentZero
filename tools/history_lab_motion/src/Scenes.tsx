import { Img, staticFile } from "remotion";
import {
  CLUSTERS,
  RECIPIENTS,
  MAP_EMAILS,
  camera,
  mapEmailState,
  mix,
  ramp,
} from "./motion";

function Computer({ t, primary }: { t: number; primary: boolean }) {
  const arrival = primary ? ramp(t, 0.55, 1.25) : 1;
  return (
    <div
      style={{
        position: "absolute",
        width: 900,
        height: 740,
        left: -450,
        top: -370,
      }}
    >
      <Img
        src={staticFile("monitor.svg")}
        style={{ width: 900, height: 740 }}
      />
      <div
        style={{
          position: "absolute",
          left: 147,
          top: 97,
          width: 468,
          height: 312,
          overflow: "hidden",
          borderRadius: 5,
        }}
      >
        <Img
          src={staticFile("inbox.svg")}
          style={{ width: 468, height: 312 }}
        />
        <div
          style={{
            position: "absolute",
            left: 110,
            top: 110,
            width: 343,
            height: 35,
            background: "#f4f3e8",
            opacity: 1 - arrival,
          }}
        />
        <div
          style={{
            position: "absolute",
            left: 111,
            top: 111,
            width: 340,
            height: 32,
            background: "#e6cc8a",
            opacity: arrival,
            transform: `translateY(${mix(8, 0, arrival)}px)`,
            display: "flex",
            alignItems: "center",
            paddingLeft: 34,
            boxSizing: "border-box",
            color: "#33453e",
            fontSize: 15,
            fontWeight: 700,
          }}
        >
          ILOVEYOU
        </div>
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "linear-gradient(125deg, #ffffff12, transparent 55%)",
            pointerEvents: "none",
          }}
        />
      </div>
    </div>
  );
}

function Flow({
  t,
  x,
  y,
  delay,
}: {
  t: number;
  x: number;
  y: number;
  delay: number;
}) {
  const progress = ramp(t, delay, delay + 1.1);
  return (
    <g opacity={progress * 0.42}>
      <path
        d={`M0 0 Q${x * 0.35} ${y - 160} ${x} ${y}`}
        fill="none"
        stroke="#81b9ae"
        strokeWidth={2}
        pathLength={1}
        strokeDasharray={1}
        strokeDashoffset={1 - progress}
      />
    </g>
  );
}

export function Network({ t, opacity }: { t: number; opacity: number }) {
  const view = camera(t);
  return (
    <div
      style={{
        position: "absolute",
        left: 960,
        top: 525,
        opacity,
        transform: `scale(${view.scale}) translate(${-view.x}px, ${-view.y}px)`,
        transformOrigin: "0 0",
      }}
    >
      <svg
        width={11000}
        height={7000}
        viewBox="-5500 -3500 11000 7000"
        style={{
          position: "absolute",
          left: -5500,
          top: -3500,
          overflow: "visible",
          opacity: 1 - ramp(t, 21.4, 22.3),
        }}
      >
        {RECIPIENTS.filter((r) => !r.primary).map((r) => (
          <Flow key={r.id} t={t} {...r} />
        ))}
        {CLUSTERS.map((c) => (
          <Flow key={`c${c.id}`} t={t} {...c} />
        ))}
      </svg>
      {CLUSTERS.map((c) => {
        const reveal = ramp(t, c.delay, c.delay + 0.8);
        return (
          <div
            key={c.id}
            style={{
              position: "absolute",
              left: c.x,
              top: c.y,
              opacity: reveal * 0.8,
              transform: `scale(${c.depth * mix(0.8, 1, reveal)})`,
            }}
          >
            <Img
              src={staticFile("envelope.svg")}
              style={{
                position: "absolute",
                width: 185,
                height: 135,
                left: -92,
                top: -67,
              }}
            />
            {[0, 1, 2].map((n) => (
              <div
                key={n}
                style={{
                  position: "absolute",
                  width: 12,
                  height: 12,
                  borderRadius: "50%",
                  background: "#87b9ab",
                  left: -25 + n * 26,
                  top: 76,
                  opacity: 0.6,
                }}
              />
            ))}
          </div>
        );
      })}
      {RECIPIENTS.map((r) => (
        <div
          key={r.id}
          style={{
            position: "absolute",
            left: r.x,
            top: r.y,
            opacity: r.primary ? 1 : ramp(t, r.delay, r.delay + 0.85),
            transform: `translateY(${r.primary ? 0 : mix(70, 0, ramp(t, r.delay, r.delay + 1))}px) scale(${r.depth})`,
          }}
        >
          <Computer t={t} primary={r.primary} />
        </div>
      ))}
    </div>
  );
}

export function World({
  t,
  opacity,
  scale,
  dim,
}: {
  t: number;
  opacity: number;
  scale: number;
  dim: number;
}) {
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        opacity,
        transform: `scale(${scale})`,
      }}
    >
      <Img
        src={staticFile("world.svg")}
        style={{
          position: "absolute",
          width: 1760,
          height: 1056,
          left: 80,
          top: 12,
          opacity: 1 - dim * 0.66,
        }}
      />
      <svg
        viewBox="0 0 1920 1080"
        style={{
          position: "absolute",
          inset: 0,
          width: "100%",
          height: "100%",
          opacity: 0.15 * (1 - dim),
        }}
      >
        <ellipse
          cx="960"
          cy="530"
          rx="857"
          ry="462"
          fill="none"
          stroke="#a9c5b7"
          strokeWidth="1"
        />
        <ellipse
          cx="960"
          cy="530"
          rx="895"
          ry="482"
          fill="none"
          stroke="#a9c5b7"
          strokeWidth="1"
        />
      </svg>
      {MAP_EMAILS.map((email) => {
        const motion = mapEmailState(t, email.delay);
        return (
          <div
            key={email.id}
            style={{
              position: "absolute",
              left: email.x,
              top: email.y,
              width: email.size,
              opacity: motion.opacity,
              transform: `translate(-50%, ${motion.y}px) scale(${motion.scale})`,
              filter: "drop-shadow(0 4px 8px #02091199)",
            }}
          >
            <Img
              src={staticFile("envelope.svg")}
              style={{ width: "100%", display: "block" }}
            />
          </div>
        );
      })}
    </div>
  );
}
