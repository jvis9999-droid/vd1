import { Composition, Audio, staticFile } from "remotion";
import { TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";

const TS_Transition = (TransitionSeries.Transition as unknown) as React.FC<{
  presentation: unknown;
  children: React.ReactNode;
}>;
import manifest from "./current_manifest.json";
import { TimelineYearRoll } from "./components/TimelineYearRoll";
import { LegalDocHighlight } from "./components/LegalDocHighlight";
import { BigStatCounter } from "./components/BigStatCounter";
import { VersusSplitTable } from "./components/VersusSplitTable";
import { KineticQuoteCard } from "./components/KineticQuoteCard";
import { AnnotatedBrollFrame } from "./components/AnnotatedBrollFrame";
import { InteractiveMapPin } from "./components/InteractiveMapPin";
import { BeforeAfterSlider } from "./components/BeforeAfterSlider";
import { AnimatedBarChart } from "./components/AnimatedBarChart";

type Scene = {
  component: string;
  title?: string;
  subtitle?: string;
  years?: number[];
  currentYear?: number;
  eventTitle?: string;
  sentence?: string;
  highlightIdx?: number[];
  counter?: number;
  leftImg?: string;
  rightImg?: string;
  leftLabel?: string;
  rightLabel?: string;
  quote?: string;
  keyWord?: string;
  attribution?: string;
  media?: string;
  image?: string;
  headline?: string;
  detail?: string;
  lat?: number;
  lng?: number;
  location?: string;
  distance?: string;
  beforeImg?: string;
  afterImg?: string;
  data?: { label: string; value: number; source: string }[];
};

const components: Record<string, React.FC<Scene>> = {
  TimelineYearRoll,
  LegalDocHighlight,
  BigStatCounter,
  VersusSplitTable,
  KineticQuoteCard,
  AnnotatedBrollFrame,
  InteractiveMapPin,
  BeforeAfterSlider,
  AnimatedBarChart,
};

const sceneCount = manifest.scenes.length;
const durationInFrames = manifest.durationInFrames ?? sceneCount * 90;
const totalFrames = durationInFrames;
const perScene = Math.floor(totalFrames / sceneCount);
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

export const MainDoc = () => (
  <>
    <Audio src={staticFile("/part1.mp3")} />
    <TransitionSeries durationInFrames={totalFrames}>
      {manifest.scenes.map((s, i) => {
      const Comp = components[s.component];
      if (!Comp) return null;
      const resolved = resolveMedia(s);
      return (
        <TransitionSeries.Sequence key={i} durationInFrames={perScene}>
          <TS_Transition
            presentation={
              i === 0
                ? fade()
                : slide({ direction: "from-right" as const })
            }
          >
            <Comp {...resolved} />
          </TS_Transition>
        </TransitionSeries.Sequence>
      );
    })}
    </TransitionSeries>
  </>
);

export const RemotionRoot = () => (
  <Composition
    id="MainDoc"
    component={MainDoc}
    width={1920}
    height={1080}
    durationInFrames={totalFrames}
    fps={manifest.fps ?? 30}
  />
);
