import {
  Composition,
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

const scenes: any[] = [
  {
    id: "scene-1",
    title: "THE HOOK",
    subtitle: "$100 Billion Artificial Island",
    sentence: "One hundred billion dollars. An artificial island off the Johor Strait. A ghost metropolis.",
    quote: "$100 Billion. An artificial island. A ghost metropolis.",
    keyWord: "ghost",
    attribution: "Forest City, Johor",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
    audioFile: "assets/scene-1.mp3",
    startFrame: 0,
    durationInFrames: 795,
  },
];

export const MainDoc = () => {
  const s = scenes[0];
  const frame = useCurrentFrame();
  const pulse = interpolate(frame, [0, 45, 90], [1, 1.8, 1]);
  const ringOpacity = interpolate(frame, [0, 45, 90], [1, 0, 1]);
  const scale = interpolate(frame, [0, 30, 90], [1, 1.4, 1]);
  const index = s.quote.indexOf(s.keyWord);
  const highlighted = index >= 0 && s.keyWord.length > 0;
  const parts = highlighted
    ? [
        s.quote.slice(0, index),
        s.quote.slice(index, index + s.keyWord.length),
        s.quote.slice(index + s.keyWord.length),
      ]
    : [s.quote];
  return (
    <>
      <TransitionSeries durationInFrames={795}>
        <TransitionSeries.Sequence key={0} durationInFrames={795}>
          <TS_Transition presentation={fade()}>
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
                {s.attribution}
              </div>
            </div>
          </TS_Transition>
        </TransitionSeries.Sequence>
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
