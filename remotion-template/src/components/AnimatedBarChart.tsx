import { interpolate, useCurrentFrame } from "remotion";

export const AnimatedBarChart = ({
  data = [{ label: "Item", value: 1, source: "Source" }],
}: {
  data?: { label: string; value: number; source: string }[];
}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ backgroundColor: "#0D0F12", width: "100%", height: "100%", minHeight: "1080px", padding: 80, boxSizing: "border-box", color: "#FFFFFF" }}>
      {data.map((d, i) => {
        const height = interpolate(frame, [0, 60], [0, d.value * 100]);
        const x = d.value * 100;
        return (
          <div
            key={i}
            style={{ position: "relative", marginBottom: 60, height: 220 }}
          >
            <div
              style={{
                width: x,
                height,
                background: "#FACC15",
                borderRadius: 8,
              }}
            />
            <div
              style={{
                position: "absolute",
                left: x + 12,
                top: height + 12,
                fontSize: 32,
                color: "#FACC15",
                fontWeight: "bold",
              }}
            >
              {d.label}
            </div>
            <div
              style={{
                position: "absolute",
                left: x + 12,
                top: height + 56,
                fontSize: 28,
                color: "#FFFFFF",
                opacity: 0.8,
              }}
            >
              {d.source}
            </div>
          </div>
        );
      })}
    </div>
  );
};
