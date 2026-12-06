import {
  Composition,
  staticFile,
  interpolate,
  useCurrentFrame,
} from "remotion";
import { TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";

const TS_Transition = (TransitionSeries.Transition as unknown) as React.FC<{
  presentation: unknown;
  children: React.ReactNode;
}>;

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
    durationInFrames: 795,
  },
];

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

const components: Record<string, React.FC<any>> = {
  KineticQuoteCard,
};

export const MainDoc = () => {
  const sceneCount = scenes.length;
  const totalFrames = 795;
  const perScene = Math.floor(totalFrames / sceneCount);
  return (
    <>
      <TransitionSeries durationInFrames={totalFrames}>
        {scenes.map((s: any, i: number) => {
          const Comp = components[s.component];
          if (!Comp) return null;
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
                  <Comp {...s} />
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
