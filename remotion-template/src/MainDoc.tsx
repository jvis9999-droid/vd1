import { Composition } from "remotion";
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
    title: "THE HOOK",
    subtitle: "$100 Billion Artificial Island",
    sentence: "One hundred billion dollars. An artificial island off the Johor Strait. A ghost metropolis.",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
  },
  {
    id: "scene-2",
    title: "JOHOR STRAIT MAP REVEAL",
    subtitle: "Forest City, Johor — artificial island",
    sentence: "Forest City, Johor. Promised as a futuristic megacity. Now, nearly empty.",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
  },
  {
    id: "scene-3",
    title: "OCCUPANCY COLLAPSE",
    subtitle: "Units sold vs. promised",
    sentence: "Ninety percent of units unsold. Occupancy collapsed. Values sinking.",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
  },
  {
    id: "scene-4",
    title: "DOCUMENT CALLOUT",
    subtitle: "The paper trail behind the promise",
    sentence: "The land titles. The master plan. The documents behind the $100 billion promise.",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
  },
];

export const MainDoc = () => {
  const sceneCount = scenes.length;
  const totalFrames = 795;
  const perScene = Math.floor(totalFrames / sceneCount);
  return (
    <TransitionSeries durationInFrames={totalFrames}>
      {scenes.map((s: any, i: number) => {
        return (
          <TransitionSeries.Sequence key={i} durationInFrames={perScene}>
            <TS_Transition presentation={i === 0 ? fade() : slide({ direction: "from-right" as const })}>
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
                <h1 style={{ color: s.accentColor, fontSize: 72, fontWeight: "bold", textTransform: "uppercase", textAlign: "center", maxWidth: 1400 }}>
                  {s.title}
                </h1>
                <p style={{ color: "#FFFFFF", fontSize: 36, textAlign: "center", maxWidth: "82%" }}>
                  {s.subtitle}
                </p>
                <p style={{ color: s.accentColor, fontSize: 28, marginTop: 20, textAlign: "center" }}>
                  {s.sentence}
                </p>
              </div>
            </TS_Transition>
          </TransitionSeries.Sequence>
        );
      })}
    </TransitionSeries>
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
