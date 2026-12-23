import { interpolate, useCurrentFrame } from "remotion";
import { brand, clamp } from "../theme";

export const TranslucentZoneOverlay = ({
  label = "",
  detail = "",
  x = 49,
  y = 25,
  width = 39,
  height = 46,
}: {
  label?: string;
  detail?: string;
  x?: number;
  y?: number;
  width?: number;
  height?: number;
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 16], [0, 1], clamp);

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", fontFamily: brand.font }}>
      {/* Cyan ZONE box overlay removed so B-roll plays clean full-bleed; keeping only subtle caption if label is present */}
      {label ? (
        <div style={{
          position: "absolute",
          left: 40,
          bottom: 40,
          padding: "16px 24px",
          background: "rgba(11, 14, 20, 0.85)",
          color: brand.white,
          borderLeft: `6px solid ${brand.cyan}`,
          boxShadow: "0 12px 38px rgba(0,0,0,.45)",
          opacity,
        }}>
          <div style={{ fontSize: 28, fontWeight: 900, letterSpacing: 2, textTransform: "uppercase" }}>{label}</div>
          {detail ? <div style={{ marginTop: 4, color: brand.cyan, fontSize: 20, fontWeight: 800, letterSpacing: 2, textTransform: "uppercase" }}>{detail}</div> : null}
        </div>
      ) : null}
    </div>
  );
};
