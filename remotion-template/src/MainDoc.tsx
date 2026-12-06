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
  const { quote = "", keyWord = "", attribution = "" } = props;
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
          fontSize: 64,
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
                ? { background: "#F59E0B", color: "#0D1117", padding: "4px 10px", borderRadius: 4 }
                : {}
            }
          >
            {part}
          </span>
        ))}
      </div>
      <div style={{ marginTop: 40, fontSize: 36, opacity: 0.85 }}>
        {attribution}
      </div>
    </div>
  );
};

/* ---------- 2. InteractiveMapPin ---------- */
const InteractiveMapPin = (props: any) => {
  const { lat = 33.7447, lng = -118.3739, location = "Site", distance = "" } = props;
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
          background: "#FACC15",
          border: "3px solid #0D0F12",
          borderRadius: "50% 50% 50% 0",
          transformOrigin: "bottom",
          boxShadow: "0 0 30px rgba(250, 204, 21, 0.6), 0 0 60px rgba(250, 204, 21, 0.3)",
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
          color: "#FACC15",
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
  const { data = [{ label: "Item", value: 1, source: "Source" }] } = props;
  const frame = useCurrentFrame();
  return (
    <div style={{ backgroundColor: "#0D0F12", width: "100%", height: "100%", minHeight: "1080px", padding: 80, boxSizing: "border-box", color: "#FFFFFF" }}>
      {data.map((d: any, i: number) => {
        const height = interpolate(frame, [0, 60], [0, d.value * 100]);
        const x = d.value * 100;
        return (
          <div
            key={i}
            style={{ position: "relative", marginBottom: 60, height: 220 }}
          >
            <div
              style={{
                width: x,
                height,
                background: "#FACC15",
                borderRadius: 8,
              }}
            />
            <div
              style={{
                position: "absolute",
                left: x + 12,
                top: height + 12,
                fontSize: 32,
                color: "#FACC15",
                fontWeight: "bold",
              }}
            >
              {d.label}
            </div>
            <div
              style={{
                position: "absolute",
                left: x + 12,
                top: height + 56,
                fontSize: 28,
                color: "#FFFFFF",
                opacity: 0.8,
              }}
            >
              {d.source}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/* ---------- 4. LegalDocHighlight ---------- */
const LegalDocHighlight = (props: any) => {
  const { sentence = "", highlightIdx = [2, 3] } = props;
  const words = sentence.split(" ");
  return (
    <div
      style={{
        backgroundColor: "#0D0F12",
        width: "100%",
        height: "100%",
        minHeight: "1080px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        fontFamily: "serif",
        color: "#FFFFFF",
        fontSize: 32,
        lineHeight: 1.8,
      }}
    >
      <div style={{ maxWidth: 1400, textAlign: "center" }}>
        {words.map((w: string, i: number) => (
          <span key={i} style={{ marginRight: 8 }}>
            {highlightIdx.includes(i) ? (
              <span
                style={{
                  backgroundColor: "rgba(250, 204, 21, 0.4)",
                  padding: "4px 10px",
                  borderRadius: 4,
                  fontWeight: "bold",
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

const components: Record<string, React.FC<any>> = {
  KineticQuoteCard,
  InteractiveMapPin,
  AnimatedBarChart,
  LegalDocHighlight,
};

const scenes: any[] = [
  {
    id: "scene-1",
    component: "KineticQuoteCard",
    title: "THE HOOK",
    subtitle: "$100 Billion Artificial Island",
    sentence: "One hundred billion dollars. An artificial island off the Johor Strait. A ghost metropolis.",
    quote: "$100 Billion. An artificial island. A ghost metropolis.",
    keyWord: "ghost",
    attribution: "Forest City, Johor",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
    visual_subject: "Dark slate kinetic quote card with amber highlight on the word ghost",
    media_type: "graphic",
    media_license: "cc0",
    audioFile: "assets/scene-1.mp3",
    startFrame: 0,
    durationInFrames: 240,
  },
  {
    id: "scene-2",
    component: "InteractiveMapPin",
    title: "JOHOR STRAIT MAP REVEAL",
    subtitle: "Forest City, Johor — artificial island",
    sentence: "Forest City, Johor. Promised as a futuristic megacity. Now, nearly empty.",
    lat: 1.4636,
    lng: 103.9516,
    location: "FOREST CITY, JOHOR",
    distance: "Johor Strait — 240-Acre Slide Zone",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
    visual_subject: "Dark vector map of the Johor Strait with a glowing amber radar ring and pin over Forest City",
    media_type: "graphic",
    media_license: "cc0",
    audioFile: "assets/scene-2.mp3",
    startFrame: 240,
    durationInFrames: 300,
  },
  {
    id: "scene-3",
    component: "AnimatedBarChart",
    title: "OCCUPANCY COLLAPSE",
    subtitle: "Units sold vs. promised",
    sentence: "Ninety percent of units unsold. Occupancy collapsed. Values sinking.",
    data: [
      { label: "Promised", value: 100, source: "Master plan" },
      { label: "Sold", value: 12, source: "Sales registry" },
      { label: "Occupied", value: 5, source: "Utility records" },
    ],
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
    visual_subject: "Financial bar chart on dark blueprint grid, steep drop from promised to occupied",
    media_type: "graphic",
    media_license: "cc0",
    audioFile: "assets/scene-3.mp3",
    startFrame: 540,
    durationInFrames: 360,
  },
  {
    id: "scene-4",
    component: "LegalDocHighlight",
    title: "DOCUMENT CALLOUT",
    subtitle: "The paper trail behind the promise",
    sentence: "The land titles. The master plan. The documents behind the $100 billion promise.",
    sentence_highlight: "The land titles. The master plan. The documents behind the $100 billion promise.",
    highlightIdx: [0, 4, 8],
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
    visual_subject: "Serif legal document callout on dark slate with amber highlighted key phrases",
    media_type: "graphic",
    audioFile: "assets/scene-4.mp3",
    startFrame: 900,
    durationInFrames: 300,
  },
];

export const MainDoc = () => {
  const sceneCount = scenes.length;
  const totalFrames = 795;
  const perScene = Math.floor(totalFrames / sceneCount);
  return (
    <>
      <Audio src={staticFile(`/${scenes[0]?.audioFile || 'part1.mp3'}`)} />
      <TransitionSeries durationInFrames={totalFrames}>
        {scenes.map((s: any, i: number) => {
          const Comp = components[s.component];
          if (!Comp) return null;
          const themeCtx = resolveTheme(s);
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
      durationInFrames={795}
      fps={30}
    />
  );
};
