import { Composition } from "remotion";
import { MainDoc } from "./MainDoc";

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
