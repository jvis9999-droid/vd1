import {
  Composition,
  staticFile,
  interpolate,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { scenes, theme as manifestTheme, durationInFrames, fps } from "./manifest-data";
import { KineticQuoteCard } from "./components/KineticQuoteCard";
import { InteractiveMapPin } from "./components/InteractiveMapPin";
import { AnimatedBarChart } from "./components/AnimatedBarChart";
import { LegalDocHighlight } from "./components/LegalDocHighlight";
import { AnnotatedBrollFrame } from "./components/AnnotatedBrollFrame";

const TS_Transition = (TransitionSeries.Transition as unknown) as React.FC<{
  presentation: unknown;
  children: React.ReactNode;
}>;

const components: Record<string, React.FC<any>> = {
  KineticQuoteCard,
  InteractiveMapPin,
  AnimatedBarChart,
  LegalDocHighlight,
  AnnotatedBrollFrame,
};

const BACKGROUND = "#0D1117";

/* ---------- Ken Burns full-bleed background + dark vignette (every scene) ---------- */
const KenBurnsBG = (props: { media?: string }) => {
  const { media } = props;
  const frame = useCurrentFrame();
  if (!media) return null;
  const zoom = interpolate(frame, [0, 90], [1, 1.12]);
  return (
    <div
      style={{
        position: "absolute",
        top: 0,
        left: 0,
        width: "100%",
        height: "100%",
        overflow: "hidden",
        transform: `scale(${zoom})`,
        transformOrigin: "top left",
      }}
    >
      <div
        style={{
          width: "100%",
          height: "100%",
          backgroundImage: `url(${staticFile(`/${media}`)})`,
          backgroundSize: "cover",
          backgroundPosition: "center",
          opacity: 0.62,
        }}
      />
      {/* Dark gradient vignette (darkens edges, keeps center readable) */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: "100%",
          height: "100%",
          background:
            "radial-gradient(circle at center, transparent 35%, rgba(0,0,0,0.35) 70%, rgba(0,0,0,0.6) 100%)",
          pointerEvents: "none",
        }}
      />
    </div>
  );
};

/* ---------- Bold bottom subtitles / captions ---------- */
const BottomCaption = (props: { text?: string }) => {
  const { text } = props;
  if (!text) return null;
  return (
    <div
      style={{
        position: "absolute",
        bottom: 140,
        left: 0,
        right: 0,
        textAlign: "center",
        color: "#F0F6FC",
        fontSize: 42,
        fontWeight: "900",
        letterSpacing: "-0.01em",
        textTransform: "uppercase",
        textShadow: "0 4px 16px rgba(0,0,0,0.9)",
        paddingLeft: 80,
        paddingRight: 80,
        boxSizing: "border-box",
      }}
    >
      {text.toUpperCase()}
    </div>
  );
};

export const MainDoc = () => {
  const { width } = useVideoConfig();

  // Guard against empty scenes array.
  if (!scenes || scenes.length === 0) return null;

  const frame = useCurrentFrame();

  return (
    <div
      style={{
        backgroundColor: BACKGROUND,
        width: 1920,
        height: 1080,
        transform: `scale(${width / 1920})`,
        transformOrigin: "top left",
      }}
    >
      {/* Narration is muxed into the rendered MP3 via FFmpeg in the cloud pipeline
          (single non-looping voiceover). No <Audio> here to avoid double audio. */}
      <TransitionSeries durationInFrames={durationInFrames}>
        {scenes.map((scene: any, i: number) => {
          const Comp = components[scene.component];
          if (!Comp) return null;
          const sceneDuration = scene.durationInFrames || 90;
          return (
            <TransitionSeries.Sequence key={i} durationInFrames={sceneDuration}>
              <TS_Transition
                presentation={
                  i === 0 ? fade() : slide({ direction: "from-right" as const })
                }
              >
                <div
                  style={{
                    backgroundColor: BACKGROUND,
                    width: "100%",
                    height: "100%",
                    minHeight: "1080px",
                    position: "relative",
                    overflow: "hidden",
                  }}
                >
                  <KenBurnsBG media={scene.media} />
                  <Comp {...scene} theme={manifestTheme} />
                  <BottomCaption text={scene.sentence || scene.subtitle || ""} />
                </div>
              </TS_Transition>
            </TransitionSeries.Sequence>
          );
        })}
      </TransitionSeries>
    </div>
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
