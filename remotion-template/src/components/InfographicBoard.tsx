import { useCurrentFrame, interpolate } from "remotion";
import { brand, clamp } from "../theme";

export const InfographicBoard = ({
  title = "INFOGRAPHIC DIAGRAM",
  subtitle = "TECHNICAL ANALYSIS",
}: {
  title?: string;
  subtitle?: string;
  media?: string;
}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 20], [0, 1], clamp);
  const pulse = interpolate(frame % 60, [0, 30, 60], [0.8, 1.2, 0.8], clamp);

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
        {/* Pure inline SVG vector architecture schematic */}
        <div style={{ flex: 1, position: "relative", overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center", background: "#0B0E14" }}>
          <svg width="100%" height="100%" viewBox="0 0 800 700" style={{ position: "absolute", inset: 0 }}>
            <defs>
              <linearGradient id="gridGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stopColor="#00D2FF" stopOpacity="0.2" />
                <stop offset="100%" stopColor="#FACC15" stopOpacity="0.1" />
              </linearGradient>
            </defs>
            <rect width="800" height="700" fill="#0B0E14" />
            <path d="M 0,100 L 800,100 M 0,200 L 800,200 M 0,300 L 800,300 M 0,400 L 800,400 M 0,500 L 800,500 M 0,600 L 800,600" stroke="#1E293B" strokeWidth="1" />
            <path d="M 100,0 L 100,700 M 200,0 L 200,700 M 300,0 L 300,700 M 400,0 L 400,700 M 500,0 L 500,700 M 600,0 L 600,700 M 700,0 L 700,700" stroke="#1E293B" strokeWidth="1" />
            
            {/* Structural Dome & Foundation Vectors */}
            <circle cx="400" cy="350" r="180" fill="none" stroke="#00D2FF" strokeWidth="3" strokeDasharray="8 4" opacity="0.6" />
            <path d="M 220,350 Q 400,120 580,350 Z" fill="url(#gridGrad)" stroke="#00D2FF" strokeWidth="4" />
            <rect x="260" y="350" width="280" height="120" fill="rgba(250,204,21,0.12)" stroke="#FACC15" strokeWidth="3" rx="8" />
            
            {/* Glowing nodes */}
            <circle cx="400" cy="235" r={8 * pulse} fill="#FACC15" />
            <circle cx="260" cy="410" r="6" fill="#00D2FF" />
            <circle cx="540" cy="410" r="6" fill="#00D2FF" />
            <line x1="400" y1="235" x2="260" y2="410" stroke="#FACC15" strokeWidth="2" strokeDasharray="4 4" />
            <line x1="400" y1="235" x2="540" y2="410" stroke="#FACC15" strokeWidth="2" strokeDasharray="4 4" />
            
            <text x="400" y="380" fill="#FFFFFF" fontSize="22" fontWeight="bold" textAnchor="middle" fontFamily="sans-serif">MONOLITHIC DOME SHELL</text>
            <text x="400" y="415" fill="#00D2FF" fontSize="16" fontWeight="bold" textAnchor="middle" fontFamily="sans-serif">SEISMIC ISOLATION CORE</text>
          </svg>
        </div>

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
