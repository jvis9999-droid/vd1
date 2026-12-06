import { Composition, getInputProps } from "remotion";
import { MainDoc } from "./MainDoc";

export const RemotionRoot = () => {
  const manifest = getInputProps<any>() || { durationInFrames: 795, fps: 30 };
  return (
    <Composition
      id="MainDoc"
      component={MainDoc}
      width={1920}
      height={1080}
      durationInFrames={manifest.durationInFrames || 795}
      fps={manifest.fps ?? 30}
    />
  );
};
