import {
  getInputProps,
  Img,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {
  fps as generatedFps,
  scenes as generatedScenes,
  theme as manifestTheme,
} from "./manifest-data";
import { KineticQuoteCard } from "./components/KineticQuoteCard";
import { InteractiveMapPin } from "./components/InteractiveMapPin";
import { AnimatedBarChart } from "./components/AnimatedBarChart";
import { LegalDocHighlight } from "./components/LegalDocHighlight";
import { AnnotatedBrollFrame } from "./components/AnnotatedBrollFrame";

const STAGE_WIDTH = 1920;
const STAGE_HEIGHT = 1080;
const BACKGROUND = "#0D1117";
const ACCENT = "#F59E0B";

const components: Record<string, React.FC<any>> = {
  KineticQuoteCard,
  InteractiveMapPin,
  AnimatedBarChart,
  LegalDocHighlight,
  AnnotatedBrollFrame,
};

const FALLBACK_SCENES = [
  {
    id: "manifest-fallback",
    component: "KineticQuoteCard",
    title: "MANIFEST RECOVERY",
    subtitle: "Scene data was not supplied",
    sentence: "The render is healthy. Scene data needs attention.",
    quote: "THE RENDER IS HEALTHY. SCENE DATA NEEDS ATTENTION.",
    keyWord: "HEALTHY",
    attribution: "Sinking Assets render safeguard",
    durationInFrames: 120,
  },
];

type ManifestInput = {
  scenes?: any[];
  fps?: number;
};

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const mediaSrc = (media?: string) => {
  if (!media) return "";
  const normalized = media.replace(/\\/g, "/").replace(/^public\//, "");
  if (/^(https?:|data:|blob:)/.test(normalized)) return normalized;
  return staticFile(normalized);
};

const KenBurnsBG = ({
  media,
  durationInFrames,
}: {
  media?: string;
  durationInFrames: number;
}) => {
  const frame = useCurrentFrame();
  const zoom = interpolate(
    frame,
    [0, Math.max(1, durationInFrames - 1)],
    [1, 1.12],
    clamp,
  );
  const src = mediaSrc(media);

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        overflow: "hidden",
        backgroundColor: "#142131",
        backgroundImage:
          "radial-gradient(circle at 72% 28%, #29465B 0%, #142131 44%, #0D1117 100%)",
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage:
            "linear-gradient(rgba(245,158,11,.10) 2px, transparent 2px), linear-gradient(90deg, rgba(245,158,11,.10) 2px, transparent 2px)",
          backgroundSize: "120px 120px",
        }}
      />
      {src ? (
        <Img
          src={src}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${zoom})`,
            transformOrigin: "center center",
          }}
        />
      ) : null}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background:
            "radial-gradient(circle at 50% 40%, rgba(13,17,23,.08) 15%, rgba(13,17,23,.48) 66%, rgba(13,17,23,.88) 100%), linear-gradient(0deg, rgba(13,17,23,.94) 0%, transparent 45%, rgba(13,17,23,.28) 100%)",
        }}
      />
    </div>
  );
};

const SceneHeader = ({ title, subtitle }: { title?: string; subtitle?: string }) => {
  if (!title && !subtitle) return null;
  return (
    <div
      style={{
        position: "absolute",
        zIndex: 20,
        top: 52,
        left: 80,
        right: 80,
        paddingLeft: 22,
        borderLeft: `8px solid ${ACCENT}`,
        fontFamily: "Arial, Helvetica, sans-serif",
        textTransform: "uppercase",
        textShadow: "0 3px 12px rgba(0,0,0,.95)",
      }}
    >
      <div style={{ color: ACCENT, fontSize: 28, fontWeight: 900, letterSpacing: 3 }}>
        {title}
      </div>
      {subtitle ? (
        <div style={{ color: "#F0F6FC", fontSize: 34, fontWeight: 800, marginTop: 8 }}>
          {subtitle}
        </div>
      ) : null}
    </div>
  );
};

const BottomCaption = ({
  text,
  durationInFrames,
}: {
  text?: string;
  durationInFrames: number;
}) => {
  const frame = useCurrentFrame();
  if (!text) return null;
  const words = text.trim().split(/\s+/);
  const progress = Math.min(1, Math.max(0, frame / Math.max(1, durationInFrames - 1)));
  const activeWord = Math.min(words.length - 1, Math.floor(progress * words.length));

  return (
    <div
      style={{
        position: "absolute",
        zIndex: 30,
        bottom: 42,
        left: 60,
        right: 60,
        padding: "24px 34px",
        borderTop: `4px solid ${ACCENT}`,
        background: "linear-gradient(90deg, rgba(13,17,23,.96), rgba(13,17,23,.82), rgba(13,17,23,.96))",
        boxShadow: "0 10px 40px rgba(0,0,0,.65)",
        color: "#F0F6FC",
        fontFamily: "Arial, Helvetica, sans-serif",
        fontSize: 40,
        lineHeight: 1.25,
        fontWeight: 900,
        letterSpacing: 0.3,
        textAlign: "center",
        textTransform: "uppercase",
        textShadow: "0 3px 10px rgba(0,0,0,.95)",
        boxSizing: "border-box",
      }}
    >
      {words.map((word, index) => (
        <span
          key={`${word}-${index}`}
          style={{
            color: index === activeWord ? ACCENT : "#F0F6FC",
            opacity: index <= activeWord ? 1 : 0.58,
          }}
        >
          {word}{index < words.length - 1 ? " " : ""}
        </span>
      ))}
    </div>
  );
};

const SceneBody = ({
  scene,
  index,
  durationInFrames,
}: {
  scene: any;
  index: number;
  durationInFrames: number;
}) => {
  const frame = useCurrentFrame();
  const Comp = components[scene.component] || KineticQuoteCard;
  const opacity = interpolate(frame, [0, 7], [0, 1], clamp);
  const translateX = interpolate(frame, [0, 10], [index === 0 ? 0 : 70, 0], clamp);

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        overflow: "hidden",
        backgroundColor: BACKGROUND,
        opacity,
        transform: `translateX(${translateX}px)`,
      }}
    >
      <KenBurnsBG media={scene.media} durationInFrames={durationInFrames} />
      <div style={{ position: "absolute", inset: 0, zIndex: 10 }}>
        <Comp
          {...scene}
          quote={scene.quote || scene.sentence || scene.title}
          sentence={scene.sentence_highlight || scene.sentence}
          theme={manifestTheme}
        />
      </div>
      <SceneHeader title={scene.title} subtitle={scene.subtitle} />
      <BottomCaption
        text={scene.sentence || scene.subtitle || scene.title}
        durationInFrames={durationInFrames}
      />
    </div>
  );
};

export const MainDoc = () => {
  const input = getInputProps() as ManifestInput;
  const { width, height, fps } = useVideoConfig();
  const inputScenes = Array.isArray(input.scenes)
    ? input.scenes.filter((scene) => scene && typeof scene === "object")
    : [];
  const importedScenes = Array.isArray(generatedScenes)
    ? generatedScenes.filter((scene) => scene && typeof scene === "object")
    : [];
  const activeScenes = inputScenes.length
    ? inputScenes
    : importedScenes.length
      ? importedScenes
      : FALLBACK_SCENES;
  const sourceFps = Number(input.fps || generatedFps || 30);
  const timingScale = fps / (sourceFps > 0 ? sourceFps : 30);
  const stageScale = width / STAGE_WIDTH;

  let cursor = 0;
  const normalizedScenes = activeScenes.map((scene) => {
    const sourceDuration = Math.max(1, Number(scene.durationInFrames) || 90);
    const durationInFrames = Math.max(1, Math.round(sourceDuration * timingScale));
    const requestedStart = Number(scene.startFrame);
    const from = Number.isFinite(requestedStart)
      ? Math.max(0, Math.round(requestedStart * timingScale))
      : cursor;
    cursor = Math.max(cursor, from + durationInFrames);
    return { scene, from, durationInFrames };
  });

  return (
    <div
      style={{
        position: "relative",
        width,
        height,
        overflow: "hidden",
        backgroundColor: BACKGROUND,
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: STAGE_WIDTH,
          height: STAGE_HEIGHT,
          transform: `scale(${stageScale})`,
          transformOrigin: "top left",
          overflow: "hidden",
          backgroundColor: BACKGROUND,
        }}
      >
        {normalizedScenes.map(({ scene, from, durationInFrames }, index) => (
          <Sequence
            key={scene.id || `scene-${index}`}
            from={from}
            durationInFrames={durationInFrames}
            name={scene.title || scene.id || `Scene ${index + 1}`}
          >
            <SceneBody scene={scene} index={index} durationInFrames={durationInFrames} />
          </Sequence>
        ))}
      </div>
    </div>
  );
};
