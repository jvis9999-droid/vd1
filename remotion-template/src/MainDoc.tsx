import {
  Composition,
  Audio,
  staticFile,
  interpolate,
  useCurrentFrame,
  Easing,
  Spring,
} from "remotion";
import { TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { scenes, theme as manifestTheme, durationInFrames, fps } from "./manifest-data";

const TS_Transition = (TransitionSeries.Transition as unknown) as React.FC<{
  presentation: unknown;
  children: React.ReactNode;
}>;

type ThemeCtx = {
  primary: string;
  secondary: string;
  background: string;
};

const TRANSITION_FRAMES = 12;

const resolveTheme = (s: any): ThemeCtx => {
  return {
    primary: s.accentColor ?? "#F59E0B",
    secondary: s.secondaryColor ?? "#EF4444",
    background: "#0D1117",
  };
};

const resolveMedia = (s: any): any => {
  const resolved: any = { ...s };
  const mediaFields = ["image", "media", "leftImg", "rightImg", "beforeImg", "afterImg"] as const;
  for (const field of mediaFields) {
    const val = resolved[field];
    if (val && typeof val === "string") {
      (resolved as any)[field] = staticFile(`/${val}`);
    }
  }
  return resolved;
};

/* ---------- 1. KineticQuoteCard ---------- */
const KineticQuoteCard = (props: any) => {
  const { quote = "", keyWord = "", attribution = "", accentColor = "#F59E0B", secondaryColor = "#EF4444" } = props;
  const index = quote.indexOf(keyWord);
  const highlighted = index >= 0 && keyWord.length > 0;
  const parts = highlighted
    ? [
        quote.slice(0, index),
        quote.slice(index, index + keyWord.length),
        quote.slice(index + keyWord.length),
      ]
    : [quote];
  return (
    <div
      style={{
        backgroundColor: "#0D1117",
        width: "100%",
        height: "100%",
        minHeight: "1080px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        color: "#FFFFFF",
        fontFamily: "serif",
      }}
    >
      <div
        style={{
          fontSize: 72,
          lineHeight: 1.4,
          textAlign: "center",
          maxWidth: 1400,
        }}
      >
        {parts.map((part: string, i: number) => (
          <span
            key={i}
            style={
              i === 1 && highlighted
                ? { background: accentColor, color: "#0D1117", padding: "8px 16px", borderRadius: 6 }
                : {}
            }
          >
            {part}
          </span>
        ))}
      </div>
      <div style={{ marginTop: 40, fontSize: 36, opacity: 0.85, fontStyle: "italic" }}>
        {attribution}
      </div>
    </div>
  );
};

/* ---------- 2. InteractiveMapPin ---------- */
const InteractiveMapPin = (props: any) => {
  const { lat = 33.7447, lng = -118.3739, location = "Site", distance = "", accentColor = "#F59E0B", secondaryColor = "#EF4444" } = props;
  const frame = useCurrentFrame();
  const pulse = interpolate(frame, [0, 45, 90], [1, 1.8, 1]);
  const ringOpacity = interpolate(frame, [0, 45, 90], [1, 0, 1]);
  const scale = interpolate(frame, [0, 30, 90], [1, 1.4, 1]);
  const x = ((lng + 180) / 360) * 100;
  const y = ((90 - lat) / 180) * 100;
  return (
    <div
      style={{
        backgroundColor: "#0D0F12",
        width: "100%",
        height: "100%",
        minHeight: "1080px",
        color: "#FFFFFF",
        position: "relative",
        overflow: "hidden",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: "100%",
          height: "100%",
          backgroundImage:
            "linear-gradient(#FACC15 1px, transparent 1px), linear-gradient(90deg, #FACC15 1px, transparent 1px)",
          backgroundSize: "120px 120px",
          opacity: 0.15,
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: `${x}%`,
          top: `${y}%`,
          transform: `translate(-50%, -50%) scale(${pulse})`,
          width: 120,
          height: 120,
          border: "2px solid #FACC15",
          borderRadius: "50%",
          opacity: ringOpacity,
          pointerEvents: "none",
          animation: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: `${x}%`,
          top: `${y}%`,
          transform: `translate(-50%, -50%) scale(${scale})`,
          width: 40,
          height: 40,
          background: accentColor,
          border: "3px solid #0D0F12",
          borderRadius: "50% 50% 50% 0",
          transformOrigin: "bottom",
          boxShadow: `0 0 30px rgba(250, 204, 21, 0.6), 0 0 60px rgba(250, 204, 21, 0.3)`,
          zIndex: 10,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: `${x}%`,
          top: `${y}%`,
          transform: "translate(-50%, -150%)",
          fontSize: 32,
          fontWeight: "bold",
          color: accentColor,
          whiteSpace: "normal",
          textAlign: "center",
          textShadow: "0 2px 4px rgba(0,0,0,0.8)",
          zIndex: 10,
          width: 200,
          left: `calc(${x}% - 100px)`,
        }}
      >
        {location}
      </div>
      <div
        style={{
          position: "absolute",
          left: `${x}%`,
          top: `${y}%`,
          transform: "translate(-50%, -105%)",
          fontSize: 24,
          color: "#FFFFFF",
          opacity: 0.9,
          whiteSpace: "normal",
          textAlign: "center",
          zIndex: 10,
        }}
      >
        {distance}
      </div>
    </div>
  );
};

/* ---------- 3. AnimatedBarChart ---------- */
const AnimatedBarChart = (props: any) => {
  const { data = [{ label: "Item", value: 1, source: "Source" }], accentColor = "#F59E0B", secondaryColor = "#EF4444" } = props;
  const frame = useCurrentFrame();
  return (
    <div style={{ backgroundColor: "#0D0F12", width: "100%", height: "100%", minHeight: "1080px", padding: 80, boxSizing: "border-box", color: "#FFFFFF", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
      <div style={{ display: "flex", gap: 60, flexWrap: "wrap", justifyContent: "center" }}>
        {data.map((d: any, i: number) => {
          const height = interpolate(frame, [0, 60], [0, d.value * 100]);
          const barHeight = Math.min(height, 600);
          return (
            <div
              key={i}
              style={{ position: "relative", marginBottom: 60, width: 200, textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center" }}
            >
              <div
                style={{
                  width: 100,
                  height: barHeight,
                  background: accentColor,
                  borderRadius: 8,
                  margin: "0 auto",
                  transition: "height 0.5s ease-out",
                }}
              />
              <div
                style={{
                  marginTop: 12,
                  fontSize: 32,
                  color: accentColor,
                  fontWeight: "bold",
                }}
              >
                {d.label}
              </div>
              <div
                style={{
                  marginTop: 6,
                  fontSize: 24,
                  color: "#E2E8F0",
                  opacity: 0.8,
                }}
              >
                {d.source}
              </div>
              <div
                style={{
                  position: "absolute",
                  top: -30,
                  left: 0,
                  right: 0,
                  fontSize: 28,
                  color: "#FFFFFF",
                  fontWeight: "bold",
                  textAlign: "center",
                }}
              >
                {Math.round(d.value)}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

/* ---------- 4. LegalDocHighlight ---------- */
const LegalDocHighlight = (props: any) => {
  const { sentence = "", highlightIdx = [2, 3], accentColor = "#F59E0B", secondaryColor = "#EF4444" } = props;
  const words = sentence.split(" ");
  return (
    <div
      style={{
        backgroundColor: "#0D1117",
        width: "100%",
        height: "100%",
        minHeight: "1080px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        fontFamily: "Georgia, serif",
        color: "#FFFFFF",
        fontSize: 32,
        lineHeight: 1.8,
        padding: 48,
        boxSizing: "border-box",
      }}
    >
      <div style={{ maxWidth: 1400, textAlign: "center" }}>
        {words.map((w: string, i: number) => (
          <span key={i} style={{ marginRight: 8 }}>
            {highlightIdx.includes(i) ? (
              <span
                style={{
                  backgroundColor: "rgba(250, 204, 21, 0.4)",
                  padding: "6px 12px",
                  borderRadius: 6,
                  fontWeight: "bold",
                  color: "#0D1117",
                }}
              >
                {w}
              </span>
            ) : (
              w
            )}
          </span>
        ))}
      </div>
      <div
        style={{
          marginTop: 40,
          height: 12,
          width: 600,
          background: "linear-gradient(90deg, transparent, #FACC15, transparent)",
        }}
      />
    </div>
  );
};

/* ---------- AnnotatedBrollFrame (fallback when no component) ---------- */
const AnnotatedBrollFrame = (props: any) => {
  const { title = "", subtitle = "", accentColor = "#F59E0B", secondaryColor = "#EF4444" } = props;
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, 90], [1, 1.06]);
  return (
    <div
      style={{
        backgroundColor: "#0D1117",
        width: "100%",
        height: "100%",
        minHeight: "1080px",
        position: "relative",
        overflow: "hidden",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          width: "100%",
          height: "100%",
          position: "absolute",
          top: 0,
          left: 0,
          opacity: 0.25,
          background: `radial-gradient(circle at 50% 50%, rgba(250, 204, 21, 0.15) 0%, transparent 70%)`,
          transform: `scale(${scale})`,
          transition: "transform linear",
        }}
      />
      <div style={{ position: "relative", zIndex: 1, padding: 48, boxSizing: "border-box", width: "100%", height: "100%" }}>
        <h1 style={{ color: accentColor, fontSize: 72, fontWeight: "bold", textTransform: "uppercase", textAlign: "center", maxWidth: 1400 }}>
          {title}
        </h1>
        <p style={{ color: "#FFFFFF", fontSize: 36, textAlign: "center", maxWidth: "82%", marginTop: 16 }}>
          {subtitle}
        </p>
      </div>
    </div>
  );
};

const components: Record<string, React.FC<any>> = {
  KineticQuoteCard,
  InteractiveMapPin,
  AnimatedBarChart,
  LegalDocHighlight,
};

export const MainDoc = () => {
  const frame = useCurrentFrame();
  const sceneCount = scenes.length;
  const totalFrames = durationInFrames;
  const perScene = Math.floor(totalFrames / sceneCount);
  const sceneIndex = Math.min(Math.floor(frame / perScene), sceneCount - 1);
  const s = scenes[sceneIndex];
  const themeCtx = resolveTheme(s);
  const resolved = resolveMedia(s);
  return (
    <>
      <Audio src={staticFile(`/${resolved.audioFile || 'part1.mp3'}`)} />
      <TransitionSeries durationInFrames={totalFrames}>
        {scenes.map((scene: any, i: number) => {
          const Comp = components[scene.component] || AnnotatedBrollFrame;
          if (!Comp) return null;
          return (
            <TransitionSeries.Sequence key={i} durationInFrames={perScene}>
              <TS_Transition
                presentation={i === 0 ? fade() : slide({ direction: "from-right" as const })}
              >
                <div
                  style={{
                    backgroundColor: themeCtx.background,
                    width: "100%",
                    height: "100%",
                    minHeight: "1080px",
                    padding: 48,
                    boxSizing: "border-box",
                  }}
                >
                  <Comp {...resolved} theme={themeCtx} />
                </div>
              </TS_Transition>
            </TransitionSeries.Sequence>
          );
        })}
      </TransitionSeries>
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
      durationInFrames={durationInFrames}
      fps={fps}
    />
  );
};
