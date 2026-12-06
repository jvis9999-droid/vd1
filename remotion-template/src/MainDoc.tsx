import {
  Composition,
  useCurrentFrame,
} from "remotion";

export const MainDoc = () => {
  const frame = useCurrentFrame();
  return (
    <div style={{ backgroundColor: "#FF0000", width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <h1 style={{ color: "#FFFFFF", fontSize: 72, fontWeight: "bold" }}>FRAME: {frame}</h1>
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
