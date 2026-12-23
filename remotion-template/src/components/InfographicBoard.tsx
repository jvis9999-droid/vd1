import { useCurrentFrame, interpolate } from "remotion";
import { brand, clamp } from "../theme";

export const InfographicBoard = ({
  title = "INFOGRAPHIC DIAGRAM",
  subtitle = "TECHNICAL ANALYSIS",
  media = "",
}: {
  title?: string;
  subtitle?: string;
  media?: string;
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 20], [0, 1], clamp);

  return (
    <div style={{
      position: "absolute",
      inset: 0,
      background: brand.obsidian,
      color: brand.white,
      fontFamily: brand.font,
      display: "flex",
      flexDirection: "column",
      justifyContent: "center",
      alignItems: "center",
      padding: 60,
      opacity,
    }}>
      <div style={{ width: "100%", maxWidth: 1600, display: "flex", justifyContent: "space-between", alignItems: "flex-end", marginBottom: 30 }}>
        <div>
          <div style={{ color: brand.cyan, fontSize: 24, fontWeight: 900, letterSpacing: 4, textTransform: "uppercase" }}>TECHNICAL ARCHITECTURE</div>
          <div style={{ fontSize: 56, fontWeight: 900, textTransform: "uppercase", marginTop: 8 }}>{title}</div>
        </div>
        <div style={{ background: "rgba(0,210,255,0.15)", border: `2px solid ${brand.cyan}`, padding: "12px 24px", fontSize: 20, fontWeight: 800, letterSpacing: 2, color: brand.cyan }}>
          {subtitle}
        </div>
      </div>

      <div style={{ width: "100%", maxWidth: 1600, height: 700, background: "#131822", border: "2px solid #1E293B", borderRadius: 16, display: "flex", overflow: "hidden", position: "relative" }}>
        {media ? (
          <div style={{ flex: 1, position: "relative", overflow: "hidden" }}>
            <img src={media} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            <div style={{ position: "absolute", inset: 0, background: "linear-gradient(90deg, rgba(11,14,20,0.8) 0%, transparent 50%)" }} />
          </div>
        ) : null}

        <div style={{ flex: 1, padding: 50, display: "flex", flexDirection: "column", justifyContent: "center" }}>
          <div style={{ fontSize: 32, fontWeight: 900, color: "#FACC15", marginBottom: 20, textTransform: "uppercase" }}>Key Engineering Parameters</div>
          <div style={{ fontSize: 24, color: "rgba(255,255,255,0.85)", lineHeight: 1.6, marginBottom: 30 }}>
            Every structural and financial variable is modeled against Pacific storm surges, Malibu seismic fault lines, and municipal infrastructure constraints.
          </div>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 }}>
            <div style={{ background: "rgba(0,210,255,0.08)", borderLeft: `6px solid ${brand.cyan}`, padding: 20 }}>
              <div style={{ fontSize: 18, color: brand.cyan, fontWeight: 800, textTransform: "uppercase" }}>Structural Integrity</div>
              <div style={{ fontSize: 28, fontWeight: 900, marginTop: 4 }}>Reinforced Monolithic</div>
            </div>
            <div style={{ background: "rgba(250,204,21,0.08)", borderLeft: `6px solid #FACC15`, padding: 20 }}>
              <div style={{ fontSize: 18, color: "#FACC15", fontWeight: 800, textTransform: "uppercase" }}>Financial Exposure</div>
              <div style={{ fontSize: 28, fontWeight: 900, marginTop: 4 }}>High-Risk Zone</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
