import {
  Composition,
  Audio,
  staticFile,
  getInputProps,
  interpolate,
  useCurrentFrame,
  Easing,
  Spring,
  Transition,
} from "remotion";
import { InteractiveMapPin } from "./components/InteractiveMapPin";
import { AnimatedBarChart } from "./components/AnimatedBarChart";
import { LegalDocHighlight } from "./components/LegalDocHighlight";
import { KineticQuoteCard } from "./components/KineticQuoteCard";
import { TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";

const TS_Transition = (TransitionSeries.Transition as unknown) as React.FC<{
  presentation: unknown;
  children: React.ReactNode;
}>;

type ThemeMode = "yellow" | "yellow_pink";

const THEMES: Record<
  ThemeMode,
  { primary: string; secondary: string; background: string }
> = {
  yellow: { primary: "#FACC15", secondary: "#EF4444", background: "#0D0F12" },
  yellow_pink: {
    primary: "#FACC15",
    secondary: "#FF2E93",
    background: "#0D0F12",
  },
};

type Scene = {
  component: string;
  title?: string;
  subtitle?: string;
  headline?: string;
  detail?: string;
  counter?: number;
  leftImg?: string;
  rightImg?: string;
  beforeImg?: string;
  afterImg?: string;
  leftLabel?: string;
  rightLabel?: string;
  media?: string;
  image?: string;
  component?: string;
  duration?: number;
  accentColor?: string;
  secondaryColor?: string;
  theme?: ThemeMode;
  qrUrl?: string;
  qrTitle?: string;
  lat?: number;
  lng?: number;
  location?: string;
  distance?: string;
  data?: { label: string; value: number; source: string }[];
  [key: string]: unknown;
};

type ThemeCtx = {
  primary: string;
  secondary: string;
  background: string;
};

function resolveTheme(s: Scene, manifest: any): ThemeCtx {
  const mode = (s.theme ?? manifest.theme ?? "yellow") as ThemeMode;
  const base = THEMES[mode] ?? THEMES.yellow;
  return {
    primary: s.accentColor ?? base.primary,
    secondary: s.secondaryColor ?? base.secondary,
    background: base.background,
  };
}

/* ---------- Shared helpers ---------- */
const KenBurns = ({ img, duration }: { img: string; duration: number }) => {
  const f = useCurrentFrame();
  const scale = interpolate(f, [0, duration], [1, 1.06]);
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        overflow: "hidden",
        position: "relative",
      }}
    >
      <Img
        src={staticFile(img)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale})`,
          transition: "transform linear",
        }}
      />
    </div>
  );
};

const Img = (props: { src: string; style?: React.CSSProperties }) => (
  <img {...props} />
);

/* ---------- 1. StatCounter ---------- */
const StatCounter = (props: Scene & { theme: ThemeCtx }) => {
  const { counter = 0, title = "", subtitle = "" } = props;
  const f = useCurrentFrame();
  const count = interpolate(f, [0, 90], [0, counter], { easing: Easing.out(Easing.cubic) });
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        textAlign: "center",
      }}
    >
      <div
        style={{
          fontFamily: '"Oswald", sans-serif',
          fontSize: 64,
          lineHeight: 1.15,
          fontWeight: 900,
          color: props.theme.primary,
          letterSpacing: "0.02em",
          textShadow: "0 4px 18px rgba(0,0,0,0.85)",
        }}
      >
        {Math.floor(count).toLocaleString()}
      </div>
      <div
        style={{
          marginTop: 16,
          fontFamily: '"Montserrat", sans-serif',
          fontSize: 36,
          lineHeight: 1.15,
          textTransform: "uppercase",
          color: props.theme.secondary,
          fontWeight: 700,
          maxWidth: "82%",
          padding: "0 8%",
          wordBreak: "break-word",
          textAlign: "center",
          marginLeft: "auto",
          marginRight: "auto",
        }}
      >
        {title}
      </div>
      {subtitle && (
        <div
          style={{
            marginTop: 10,
            fontSize: 30,
            color: "#cbd5e1",
            maxWidth: "82%",
            backgroundColor: "rgba(13, 15, 18, 0.90)",
            padding: "10px 20px",
            borderRadius: "8px",
            textShadow: "0 2px 6px rgba(0,0,0,0.9)",
            wordBreak: "break-word",
          }}
        >
          {subtitle}
        </div>
      )}
    </div>
  );
};

/* ---------- 2. HighlightBox ---------- */
const HighlightBox = (props: Scene & { theme: ThemeCtx }) => {
  const { title = "", subtitle = "", media } = props;
  const isPink = props.theme.secondary === "#FF2E93";
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        position: "relative",
        overflow: "hidden",
      }}
    >
      {media && (
        <Img
          src={staticFile(media)}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            opacity: 0.55,
          }}
        />
      )}
      <div
        style={{
          position: "absolute",
          top: 120,
          left: 120,
          right: 120,
          background: isPink
            ? "linear-gradient(135deg, rgba(255,46,147,0.25), rgba(250,204,21,0.25))"
            : "linear-gradient(135deg, rgba(250,204,21,0.25), rgba(239,68,68,0.25))",
          borderLeft: `8px solid ${props.theme.primary}`,
          backdropFilter: "blur(12px)",
          padding: 32,
          borderRadius: 12,
          border: `1px solid rgba(255,255,255,0.08)`,
        }}
      >
        <div
          style={{
            fontSize: 48,
            fontWeight: 800,
            color: "#fff",
            textTransform: "uppercase",
            letterSpacing: "-1px",
          }}
        >
          {title}
        </div>
        {subtitle && (
          <div
            style={{
              marginTop: 16,
              fontSize: 30,
              color: "#e2e8f0",
              backgroundColor: "rgba(13, 15, 18, 0.90)",
              padding: "10px 20px",
              borderRadius: "8px",
              wordBreak: "break-word",
            }}
          >
            {subtitle}
          </div>
        )}
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 60,
          left: 120,
          right: 120,
          height: 8,
          background: props.theme.primary,
          borderRadius: 4,
        }}
      />
    </div>
  );
};

/* ---------- 3. ThesisBanner ---------- */
const ThesisBanner = (props: Scene & { theme: ThemeCtx }) => {
  const { headline = "", detail = "" } = props;
  const words = detail.split(" ");
  const mid = Math.floor(words.length / 2);
  const punchline = words.slice(mid).join(" ");
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: 60,
        textAlign: "center",
      }}
    >
      <div
        style={{
          fontFamily: '"Oswald", sans-serif',
          fontSize: 64,
          lineHeight: 1.15,
          fontWeight: 900,
          marginBottom: 30,
          textTransform: "uppercase",
          letterSpacing: "0.02em",
          textShadow: "0 4px 18px rgba(0,0,0,0.85)",
        }}
      >
        {headline}
      </div>
      <div
        style={{
          fontFamily: '"Montserrat", sans-serif',
          fontSize: 36,
          lineHeight: 1.15,
          color: "#cbd5e1",
          maxWidth: "82%",
          marginLeft: "auto",
          marginRight: "auto",
          textAlign: "center",
        }}
      >
        {words.slice(0, mid).join(" ")}{" "}
        <span
          style={{
            background: props.theme.primary,
            color: props.theme.primary === "#FF2E93" ? "#0D0F12" : "#0D0F12",
            padding: "8px 16px",
            fontWeight: 900,
            fontSize: 36,
            borderRadius: 6,
          }}
        >
          {punchline}
        </span>
      </div>
    </div>
  );
};

/* ---------- 4. PinboardCompare ---------- */
const PinboardCompare = (props: Scene & { theme: ThemeCtx }) => {
  const { leftImg, rightImg, leftLabel = "PRE-LOSS", rightLabel = "POST-LOSS", title = "" } = props;
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: "#141723",
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: 40,
        gap: 24,
      }}
    >
      {title && (
        <div
          style={{
            fontSize: 44,
            fontWeight: 800,
            color: props.theme.primary,
            textTransform: "uppercase",
          }}
        >
          {title}
        </div>
      )}
      <div
        style={{
          display: "flex",
          gap: 40,
          alignItems: "center",
          position: "relative",
        }}
      >
        <div
          style={{
            width: 420,
            height: 280,
            background: "#2a3345",
            border: `4px solid ${props.theme.secondary}`,
            transform: "rotate(-6deg)",
            padding: 16,
            boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          {leftImg && <Img src={staticFile(leftImg)} style={{width:"100%",height:"100%",objectFit:"cover"}} />}
          <div
            style={{
              marginTop: 12,
              fontSize: 26,
              fontWeight: 700,
              color: props.theme.primary,
              textTransform: "uppercase",
            }}
          >
            {leftLabel}
          </div>
        </div>
        <div
          style={{
            width: 2,
            height: 260,
            background: `linear-gradient(to bottom, ${props.theme.primary}, transparent)`,
            position: "absolute",
            boxShadow: `0 0 20px ${props.theme.primary}`,
          }}
        />
        <div
          style={{
            width: 420,
            height: 280,
            background: "#2a3345",
            border: `4px solid ${props.theme.primary}`,
            transform: "rotate(6deg)",
            padding: 16,
            boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          {rightImg && <Img src={staticFile(rightImg)} style={{width:"100%",height:"100%",objectFit:"cover"}} />}
          <div
            style={{
              marginTop: 12,
              fontSize: 26,
              fontWeight: 700,
              color: props.theme.primary,
              textTransform: "uppercase",
            }}
          >
            {rightLabel}
          </div>
        </div>
      </div>
    </div>
  );
};

/* ---------- 5. OutlineMap ---------- */
const OutlineMap = (props: Scene & { theme: ThemeCtx }) => {
  const { lat = 33.7447, lng = -118.3739, location = "Site", title = "" } = props;
  const f = useCurrentFrame();
  const pulse = interpolate(f, [0, 60], [0.6, 1.4], { easing: Easing.inOut(Easing.sinusoidal) });
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      {title && (
        <div
          style={{
            fontSize: 44,
            fontWeight: 800,
            color: props.theme.primary,
            textTransform: "uppercase",
            marginBottom: 30,
          }}
        >
          {title}
        </div>
      )}
      <div
        style={{
          width: 700,
          height: 420,
          border: `3px solid ${props.theme.primary}`,
          borderRadius: "50%",
          position: "relative",
          boxShadow: `0 0 40px ${props.theme.primary}`,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: 30,
            height: 30,
            borderRadius: "50%",
            background: props.theme.primary,
            position: "absolute",
            top: "50%",
            left: "50%",
            transform: `translate(-50%, -50%) scale(${pulse})`,
            boxShadow: `0 0 30px ${props.theme.primary}`,
            animation: "none",
          }}
        />
        <div
          style={{
            width: 50,
            height: 50,
            border: `3px solid ${props.theme.primary}`,
            borderRadius: "50%",
            position: "absolute",
            top: "50%",
            left: "50%",
            transform: "translate(-50%, -50%)",
            opacity: 0.4,
          }}
        />
      </div>
      <div
        style={{
          marginTop: 24,
          fontSize: 36,
          fontWeight: 700,
          color: "#fff",
          textTransform: "uppercase",
        }}
      >
        {location}
      </div>
    </div>
  );
};

/* ---------- 6. DossierChecklist ---------- */
const DossierChecklist = (props: Scene & { theme: ThemeCtx }) => {
  const { title = "", media, items = ["Evidence secured", "Timeline verified", "Liability established"] } = props;
  const f = useCurrentFrame();
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        padding: 60,
        gap: 40,
      }}
    >
      <div style={{ flex: 1, minWidth: 0 }}>
        {media && (
          <div style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.5 }}>
            <Img src={staticFile(media)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </div>
        )}
      </div>
      <div
        style={{
          flex: 1,
          background: "#141723",
          border: `1px solid ${props.theme.primary}`,
          borderRadius: 12,
          padding: 32,
          minWidth: 0,
        }}
      >
        <div
          style={{
            fontSize: 40,
            fontWeight: 800,
            color: props.theme.primary,
            textTransform: "uppercase",
            marginBottom: 24,
          }}
        >
          {title}
        </div>
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
          {items.map((it, i) => {
            const show = f > i * 12;
            return (
              <li
                key={i}
                style={{
                  fontSize: 30,
                  color: show ? "#e2e8f0" : "#64748b",
                  marginBottom: 18,
                  display: "flex",
                  alignItems: "center",
                  gap: 16,
                  opacity: show ? 1 : 0.3,
                  transition: "opacity 0.3s ease",
                }}
              >
                <span
                  style={{
                    fontSize: 34,
                    color: props.theme.primary,
                    fontWeight: 900,
                  }}
                >
                  &#9745;
                </span>
                {it}
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
};

/* ---------- 7. SimpleLineChart ---------- */
const SimpleLineChart = (props: Scene & { theme: ThemeCtx }) => {
  const { title = "", data = [], media } = props;
  const f = useCurrentFrame();
  const maxVal = Math.max(...data.map((d) => d.value), 1);
  const pts = data.map((d, i) => {
    const x = 80 + (i / (data.length - 1 || 1)) * 560;
    const y = 340 - (d.value / maxVal) * 220;
    const reveal = f > i * 10 ? 1 : 0;
    return { x, y, reveal };
  });
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        padding: 60,
        gap: 40,
      }}
    >
      <div style={{ flex: 1, minWidth: 0 }}>
        {media && (
          <Img
            src={staticFile(media)}
            style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.5 }}
          />
        )}
      </div>
      <div
        style={{
          flex: 1,
          background: "#141723",
          border: `1px solid ${props.theme.primary}`,
          borderRadius: 12,
          padding: 32,
          minWidth: 0,
          position: "relative",
        }}
      >
        <div
          style={{
            fontSize: 40,
            fontWeight: 800,
            color: props.theme.primary,
            textTransform: "uppercase",
            marginBottom: 24,
          }}
        >
          {title}
        </div>
        <svg
          width="640"
          height="360"
          style={{ display: "block", margin: "0 auto" }}
        >
          <polyline
            points={pts.map((p) => `${p.x},${p.y}`).join(" ")}
            fill="none"
            stroke={props.theme.primary}
            strokeWidth="4"
            strokeLinecap="round"
            strokeLinejoin="round"
            style={{
              opacity: 0,
              animation: `draw 2s ease-out forwards`,
            }}
          />
          {pts.map((p, i) => (
            <circle
              key={i}
              cx={p.x}
              cy={p.y}
              r={6}
              fill={props.theme.secondary}
              style={{
                opacity: 0,
                animation: `pop 0.4s ease-out ${i * 0.15}s forwards`,
              }}
            />
          ))}
          {data.map((d, i) => (
            <text
              key={i}
              x={pts[i].x}
              y={pts[i].y - 14}
              fontSize="26"
              fill="#e2e8f0"
              textAnchor="middle"
              fontWeight="700"
            >
              {d.label}
            </text>
          ))}
        </svg>
      </div>
      <style>{`
        @keyframes draw { to { stroke-dashoffset: 0; } stroke-dasharray: 1400; stroke-dashoffset: 1400; }
        @keyframes pop { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }
      `}</style>
    </div>
  );
};

/* ---------- 8. RadialGauge ---------- */
const RadialGauge = (props: Scene & { theme: ThemeCtx }) => {
  const { title = "", counter = 64, subtitle = "" } = props;
  const f = useCurrentFrame();
  const show = f > 20;
  const pct = interpolate(f, [20, 90], [0, counter]);
  const dash = (pct / 100) * 440;
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      {title && (
        <div
          style={{
            fontSize: 44,
            fontWeight: 800,
            color: props.theme.primary,
            textTransform: "uppercase",
            marginBottom: 20,
          }}
        >
          {title}
        </div>
      )}
      <div
        style={{
          width: 300,
          height: 300,
          position: "relative",
        }}
      >
        <svg width="300" height="300">
          <circle
            cx="150"
            cy="150"
            r="110"
            fill="none"
            stroke="#1e293b"
            strokeWidth="18"
          />
          <circle
            cx="150"
            cy="150"
            r="110"
            fill="none"
            stroke={props.theme.primary}
            strokeWidth="18"
            strokeLinecap="round"
            style={{
              strokeDasharray: "440",
              strokeDashoffset: 440,
              opacity: show ? 1 : 0,
              animation: `gauge 1.5s ease-out ${show ? 0 : 999}s forwards`,
            }}
          />
        </svg>
        <div
          style={{
            position: "absolute",
            top: "50%",
            left: "50%",
            transform: "translate(-50%, -50%)",
            fontSize: 56,
            fontWeight: 900,
            color: props.theme.primary,
          }}
        >
          {Math.floor(pct)}%
        </div>
      </div>
      {subtitle && (
        <div
          style={{
            marginTop: 20,
            fontSize: 32,
            color: "#cbd5e1",
            backgroundColor: "rgba(13, 15, 18, 0.90)",
            padding: "10px 20px",
            borderRadius: "8px",
            wordBreak: "break-word",
          }}
        >
          {subtitle}
        </div>
      )}
      <style>{`@keyframes gauge { to { stroke-dashoffset: ${440 - dash}; }`}</style>
    </div>
  );
};

/* ---------- NodeFlow ---------- */
const NodeFlow = (props: Scene & { theme: ThemeCtx }) => {
  const { title = "", subtitle = "" } = props;
  const f = useCurrentFrame();
  const nodes = [
    { x: 260, y: 220, label: "Root" },
    { x: 480, y: 160, label: "Cause" },
    { x: 700, y: 280, label: "Impact" },
    { x: 920, y: 200, label: "Verdict" },
  ];
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: 60,
      }}
    >
      {title && (
        <div
          style={{
            fontSize: 44,
            fontWeight: 800,
            color: props.theme.primary,
            textTransform: "uppercase",
            marginBottom: 30,
          }}
        >
          {title}
        </div>
      )}
      <svg width="1100" height="420" style={{ display: "block" }}>
        {[0, 1, 2, 3].map((i) => {
          const n = nodes[i];
          const next = nodes[i + 1];
          if (next) {
            const showLine = f > i * 14;
            return (
              <React.Fragment key={`l${i}`}>
                <line
                  x1={n.x}
                  y1={n.y + 22}
                  x2={next.x}
                  y2={next.y + 22}
                  stroke={props.theme.secondary}
                  strokeWidth="4"
                  style={{
                    opacity: showLine ? 1 : 0,
                    animation: showLine ? "none" : "drawLine 1s ease-out forwards",
                    strokeDasharray: "300",
                    strokeDashoffset: 300,
                  }}
                />
              </React.Fragment>
            );
          }
          return null;
        })}
        {nodes.map((n, i) => {
          const show = f > i * 14;
          return (
            <g key={n.label} style={{ opacity: show ? 1 : 0, transform: show ? "scale(1)" : "scale(0.4)", transformOrigin: `${n.x}px ${n.y}px` }}>
              <circle
                cx={n.x}
                cy={n.y}
                r={26}
                fill="none"
                stroke={i % 2 === 0 ? props.theme.primary : props.theme.secondary}
                strokeWidth="5"
              />
              <text
                x={n.x}
                y={n.y + 8}
                fontSize="22"
                fill="#fff"
                textAnchor="middle"
                fontWeight="800"
              >
                {n.label}
              </text>
            </g>
          );
        })}
      </svg>
      {subtitle && (
        <div style={{ marginTop: 24, fontSize: 30, color: "#cbd5e1", backgroundColor: "rgba(13, 15, 18, 0.90)", padding: "10px 20px", borderRadius: "8px", wordBreak: "break-word" }}>{subtitle}</div>
      )}
    </div>
  );
};

/* ---------- QR overlay ---------- */
const QrDocumentOverlay = (props: Scene & { theme: ThemeCtx }) => {
  const { qrUrl, qrTitle = "Gumroad Guide", media } = props;
  const f = useCurrentFrame();
  const show = f > 10 && f < 310;
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: "rgba(13,15,18,0.85)",
        backdropFilter: "blur(8px)",
        position: "relative",
        opacity: show ? 1 : 0,
        transition: "opacity 0.5s ease",
      }}
    >
      {media && (
        <Img
          src={staticFile(media)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            opacity: 0.5,
          }}
        />
      )}
      <div
        style={{
          position: "absolute",
          top: 140,
          left: 140,
          right: 140,
          background: "#fff",
          border: `6px solid ${props.theme.primary}`,
          borderRadius: 16,
          padding: 32,
          maxWidth: 700,
        }}
      >
        <div
          style={{
            fontSize: 40,
            fontWeight: 900,
            color: "#0D0F12",
            textTransform: "uppercase",
            marginBottom: 16,
          }}
        >
          {qrTitle}
        </div>
        <div
          style={{
            fontSize: 28,
            color: "#334155",
            marginBottom: 24,
          }}
        >
          Scan to get the full property-disaster guide on Gumroad.
        </div>
        {qrUrl && (
          <div
            style={{
              fontSize: 24,
              color: "#0D0F12",
              fontWeight: 700,
              wordBreak: "break-all",
            }}
          >
            {qrUrl}
          </div>
        )}
      </div>
    </div>
  );
};

const QrFullScreenCard = (props: Scene & { theme: ThemeCtx }) => {
  const { qrUrl, qrTitle = "FREE 1-PAGE GUIDE" } = props;
  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: props.theme.background,
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        gap: 28,
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          fontSize: 44,
          fontWeight: 800,
          color: props.theme.primary,
          textTransform: "uppercase",
          textAlign: "center",
          whiteSpace: "normal",
          overflowWrap: "break-word",
        }}
      >
        {qrTitle}
      </div>
      <div
        style={{
          width: 340,
          height: 340,
          background: "#fff",
          borderRadius: 20,
          padding: 24,
          boxShadow: `0 0 60px ${props.theme.primary}`,
          border: `4px solid ${props.theme.primary}`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {qrUrl && (
          <div
            style={{
              fontSize: 20,
              color: "#0D0F12",
              fontWeight: 700,
              marginBottom: 16,
              textAlign: "center",
            }}
          >
            Scan — Gumroad
          </div>
        )}
        {/* QR code image or placeholder */}
        {qrUrl ? (
          <Img src={staticFile("/qr_code.png")} style={{ width: 260, height: 260 }} />
        ) : (
          <div
            style={{
              width: 260,
              height: 260,
              background: "#e2e8f0",
              border: `4px solid ${props.theme.primary}`,
            }}
          />
        )}
      </div>
      <div
        style={{
          fontSize: 24,
          color: "#cbd5e1",
          textAlign: "center",
          whiteSpace: "normal",
          overflowWrap: "break-word",
          maxWidth: 560,
        }}
      >
        SCAN HERE — OR USE THE LINK IN THE PINNED COMMENT
      </div>
    </div>
  );
};

const components: Record<string, React.FC<Scene & { theme: ThemeCtx }>> = {
  StatCounter,
  HighlightBox,
  ThesisBanner,
  PinboardCompare,
  OutlineMap,
  DossierChecklist,
  SimpleLineChart,
  RadialGauge,
  NodeFlow,
  KineticQuoteCard,
  InteractiveMapPin,
  AnimatedBarChart,
  LegalDocHighlight,
  QrFullScreenCard,
};

const TRANSITION_FRAMES = 12;

const resolveMedia = (s: Scene): Scene => {
  const resolved: Scene = { ...s };
  const mediaFields = [
    "image",
    "media",
    "leftImg",
    "rightImg",
    "beforeImg",
    "afterImg",
  ] as const;
  for (const field of mediaFields) {
    const val = resolved[field];
    if (val && typeof val === "string") {
      (resolved as unknown as Record<string, string>)[field] = staticFile(
        `/${val}`
      );
    }
  }
  return resolved;
};

export const MainDoc = () => {
  // Hardcoded test manifest to verify rendering works
  const manifest: any = {
    scenes: [
      {
        id: "test-1",
        component: "KineticQuoteCard",
        title: "TEST FRAME",
        subtitle: "Rendering test",
        quote: "TEST",
        keyWord: "TEST",
        attribution: "Test",
        accentColor: "#F59E0B",
        secondaryColor: "#EF4444",
        media_type: "graphic",
        media_license: "cc0",
        visual_subject: "Test",
      },
    ],
    durationInFrames: 180,
    fps: 30,
    audioFile: "",
    theme: { background: "#0D1117", surface: "#161B22", primary: "#F0F6FC", muted: "#8B949E", accentWarning: "#F59E0B", accentDanger: "#EF4444", gridInk: "#1F2937" },
  };
  const sceneCount = manifest.scenes?.length || 0;
  const durationInFrames = manifest.durationInFrames ?? sceneCount * 180;
  const totalFrames = durationInFrames;
  const perScene = Math.floor(totalFrames / sceneCount);
  return (
    <>
      <Audio src={staticFile(`/${manifest.audioFile || 'part1.mp3'}`)} />
      {sceneCount === 0 ? null : (
      <TransitionSeries durationInFrames={totalFrames}>
        {manifest.scenes.map((s: any, i: number) => {
          const Comp = components[s.component];
          if (!Comp) return null;
          const theme = resolveTheme(s, manifest);
          const resolved = resolveMedia(s);
          return (
            <TransitionSeries.Sequence key={i} durationInFrames={perScene}>
              <TS_Transition
                presentation={
                  i === 0 ? fade() : slide({ direction: "from-right" as const })
                }
              >
                <div
                  style={{
                    width: "100%",
                    height: "100%",
                    maxWidth: "78%",
                    padding: "0 10%",
                    boxSizing: "border-box",
                    margin: "0 auto",
                    textAlign: "center",
                    whiteSpace: "normal",
                    overflowWrap: "break-word",
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    justifyContent: "center",
                    gap: "18px",
                  }}
                >
                  <Comp {...resolved} theme={theme} />
                </div>
              </TS_Transition>
            </TransitionSeries.Sequence>
          );
        })}
      </TransitionSeries>
      )}
    </>
  );
};

export const RemotionRoot = () => {
  return (
    <Composition
      id="MainDoc"
      component={MainDoc}
      width={1920}
      height={1080}
      durationInFrames={180}
      fps={30}
    />
  );
};

