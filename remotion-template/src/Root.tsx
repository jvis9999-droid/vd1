import { Composition, getInputProps } from "remotion";
import { MainDoc } from "./MainDoc";

export const RemotionRoot = () => {
  const manifest = getInputProps<any>() || {};
  const durationInFrames = manifest.durationInFrames || 180;
  return (
    <Composition
      id="MainDoc"
      component={MainDoc}
      width={1920}
      height={1080}
      durationInFrames={durationInFrames}
      fps={manifest.fps ?? 30}
    />
  );
};
