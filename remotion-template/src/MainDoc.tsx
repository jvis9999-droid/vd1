import { Composition } from "remotion";

const scenes: any[] = [
  {
    id: "scene-1",
    title: "THE HOOK",
    subtitle: "$100 Billion Artificial Island",
    sentence: "One hundred billion dollars. An artificial island off the Johor Strait. A ghost metropolis.",
    accentColor: "#F59E0B",
    secondaryColor: "#EF4444",
  },
];

export const MainDoc = () => {
  const s = scenes[0];
  return (
    <div style={{ backgroundColor: "#0D1117", width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column" }}>
      <h1 style={{ color: s.accentColor, fontSize: 72, fontWeight: "bold", textTransform: "uppercase" }}>{s.title}</h1>
      <p style={{ color: "#FFFFFF", fontSize: 36, textAlign: "center" }}>{s.subtitle}</p>
      <p style={{ color: s.accentColor, fontSize: 28, marginTop: 20, textAlign: "center" }}>{s.sentence}</p>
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
      durationInFrames={795}
      fps={30}
    />
  );
};
