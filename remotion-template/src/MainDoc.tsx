import { Composition } from "remotion";

export const MainDoc = () => {
  return (
    <div style={{ backgroundColor: "#0D1117", width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", color: "#FFFFFF", fontSize: 72, fontWeight: "bold", textTransform: "uppercase" }}>
      TEST RENDER
    </div>
  );
};

export const RemotionRoot = () => {
  return (
    <Composition id="MainDoc" component={MainDoc} width={1920} height={1080} durationInFrames={795} fps={30} />
  );
};
