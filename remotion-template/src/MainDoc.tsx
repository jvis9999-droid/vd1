import {
  getInputProps,
  Img,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { fps as generatedFps, scenes as generatedScenes } from "./manifest-data";
import { brand, cadGrid, clamp } from "./theme";
import { KineticQuoteCard } from "./components/KineticQuoteCard";
import { InteractiveMapPin } from "./components/InteractiveMapPin";
import { AnimatedBarChart } from "./components/AnimatedBarChart";
import { LegalDocHighlight } from "./components/LegalDocHighlight";
import { AnnotatedBrollFrame } from "./components/AnnotatedBrollFrame";
import { SilhouetteTerritoryMap } from "./components/SilhouetteTerritoryMap";
import { PunchInStatCounter } from "./components/PunchInStatCounter";
import { TranslucentZoneOverlay } from "./components/TranslucentZoneOverlay";
import { ThesisStatementCard } from "./components/ThesisStatementCard";
import { ActorNodeBoard } from "./components/ActorNodeBoard";
import { SplitChecklistPanel } from "./components/SplitChecklistPanel";
import { TelemetryCurveAndGauge } from "./components/TelemetryCurveAndGauge";
import { QrCard } from "./components/QrCard";
import { InfographicBoard } from "./components/InfographicBoard";

const STAGE_WIDTH = 1920;
const STAGE_HEIGHT = 1080;
const components: Record<string, React.FC<any>> = {
  KineticQuoteCard,
  InteractiveMapPin,
  AnimatedBarChart,
  LegalDocHighlight,
  AnnotatedBrollFrame,
  SilhouetteTerritoryMap,
  PunchInStatCounter,
  TranslucentZoneOverlay,
  ThesisStatementCard,
  ActorNodeBoard,
  SplitChecklistPanel,
  TelemetryCurveAndGauge,
  QrCard,
  InfographicBoard,
};
const FULLSCREEN_GRAPHICS = new Set([
  "SilhouetteTerritoryMap",
  "ThesisStatementCard",
  "ActorNodeBoard",
  "TelemetryCurveAndGauge",
  "KineticQuoteCard",
  "InteractiveMapPin",
  "AnimatedBarChart",
  "LegalDocHighlight",
  "InfographicBoard",
  "QrCard",
]);
const TRANSITION_PATTERN = ["snap", "snap", "dissolve", "snap", "snap", "wipe", "snap", "snap", "dissolve", "snap"];
const FALLBACK_SCENES = [{
  id: "manifest-fallback",
  component: "ThesisStatementCard",
  sentence: "The render is healthy. Scene data needs attention.",
  highlight: "render is healthy",
  durationInFrames: 120,
}];

type ManifestInput = { scenes?: any[]; fps?: number; bottom_captions?: boolean };

const mediaSrc = (media?: string) => {
  if (!media) return "";
  const normalized = media.replace(/\\/g, "/").replace(/^public\//, "");
  return /^(https?:|data:|blob:)/.test(normalized) ? normalized : staticFile(normalized);
};

const KenBurnsBG = ({ media, durationInFrames }: { media?: string; durationInFrames: number }) => {
  const frame = useCurrentFrame();
  const end = Math.max(1, durationInFrames - 1);
  const zoom = interpolate(frame, [0, end], [1, 1.10], clamp);
  const panX = interpolate(frame, [0, end], [-8, 8], clamp);
  const panY = interpolate(frame, [0, end], [4, -4], clamp);
  const src = mediaSrc(media);
  const isVideo = /\.(mp4|webm|mov)(?:$|\?)/i.test(media || "");
  const style: React.CSSProperties = {
    position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover",
    transform: `translate(${panX}px, ${panY}px) scale(${zoom})`, transformOrigin: "center",
  };

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: brand.obsidian }}>
      <div style={{ position: "absolute", inset: 0, ...cadGrid }} />
      {src ? isVideo ? <OffthreadVideo src={src} muted style={style} /> : <Img src={src} style={style} /> : null}
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 40%, rgba(11,14,20,.06) 15%, rgba(11,14,20,.34) 68%, rgba(11,14,20,.80) 100%), linear-gradient(0deg, rgba(11,14,20,.80), transparent 42%)" }} />
    </div>
  );
};

const SceneHeader = ({ title, subtitle }: { title?: string; subtitle?: string }) => {
  if (!title && !subtitle) return null;
  return (
    <div style={{ position: "absolute", zIndex: 20, top: 50, left: 72, maxWidth: 920, paddingLeft: 20, borderLeft: `6px solid ${brand.cyan}`, fontFamily: brand.font, textTransform: "uppercase", textShadow: "0 3px 14px rgba(0,0,0,.95)" }}>
      <div style={{ color: brand.cyan, fontSize: 25, fontWeight: 900, letterSpacing: 4 }}>{title}</div>
      {subtitle ? <div style={{ color: brand.white, fontSize: 31, fontWeight: 800, marginTop: 7 }}>{subtitle}</div> : null}
    </div>
  );
};

const SourceTag = ({ source }: { source?: string }) => {
  if (!source) return null;
  return <div style={{ position: "absolute", zIndex: 31, right: 34, bottom: 22, maxWidth: 760, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", color: "rgba(248,250,252,.76)", background: "rgba(11,14,20,.68)", padding: "8px 12px", fontFamily: brand.font, fontSize: 18, fontWeight: 700, letterSpacing: 1 }}>{source}</div>;
};

const BottomCaption = ({ text, durationInFrames }: { text?: string; durationInFrames: number }) => {
  const frame = useCurrentFrame();
  if (!text) return null;
  const words = text.trim().split(/\s+/);
  const progress = Math.min(1, Math.max(0, frame / Math.max(1, durationInFrames - 1)));
  const activeWord = Math.min(words.length - 1, Math.floor(progress * words.length));
  return (
    <div style={{ position: "absolute", zIndex: 30, bottom: 42, left: 60, right: 60, padding: "22px 32px", borderTop: `4px solid ${brand.cyan}`, background: "rgba(11,14,20,.92)", color: brand.white, fontFamily: brand.font, fontSize: 38, lineHeight: 1.25, fontWeight: 900, textAlign: "center", textTransform: "uppercase", boxSizing: "border-box" }}>
      {words.map((word, index) => <span key={`${word}-${index}`} style={{ color: index === activeWord ? brand.cyan : brand.white, opacity: index <= activeWord ? 1 : 0.58 }}>{word}{index < words.length - 1 ? " " : ""}</span>)}
    </div>
  );
};

const SceneBody = ({ scene, index, durationInFrames, captionsEnabled }: { scene: any; index: number; durationInFrames: number; captionsEnabled: boolean }) => {
  const compName = scene.component || "KineticQuoteCard";
  const Component = components[compName] || KineticQuoteCard;
  const isFullscreen = FULLSCREEN_GRAPHICS.has(compName);
  const media = scene.media;
  const sentence = scene.sentence || scene.narration || scene.text || "";

  return (
    <div style={{ position: "relative", width: "100%", height: "100%", overflow: "hidden" }}>
      {!isFullscreen ? <KenBurnsBG media={media} durationInFrames={durationInFrames} /> : null}
      <Component {...scene} durationInFrames={durationInFrames} />
      {!isFullscreen ? <SceneHeader title={scene.title} subtitle={scene.subtitle} /> : null}
      <SourceTag source={scene.media_source} />
      {captionsEnabled && !isFullscreen ? <BottomCaption text={sentence} durationInFrames={durationInFrames} /> : null}
    </div>
  );
};

export const MainDoc = () => {
  const inputProps = getInputProps() as ManifestInput;
  const scenes = (inputProps?.scenes && inputProps.scenes.length > 0 ? inputProps.scenes : generatedScenes) || FALLBACK_SCENES;
  const bottomCaptionsEnabled = inputProps?.bottom_captions ?? false;

  let cursor = 0;
  return (
    <div style={{ width: STAGE_WIDTH, height: STAGE_HEIGHT, backgroundColor: brand.obsidian, position: "relative", overflow: "hidden" }}>
      {scenes.map((scene: any, i: number) => {
        const duration = Number(scene.durationInFrames) || 90;
        const from = cursor;
        cursor += duration;
        return (
          <Sequence key={scene.id || `scene-${i}`} from={from} durationInFrames={duration}>
            <SceneBody scene={scene} index={i} durationInFrames={duration} captionsEnabled={bottomCaptionsEnabled} />
          </Sequence>
        );
      })}
    </div>
  );
};
