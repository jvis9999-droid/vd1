import { useCallback, useEffect, useRef } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { brand, clamp } from "../theme";

const MAP_WIDTH = 1920;
const MAP_HEIGHT = 1080;

// Exact coordinates for Malibu coastline pins and polygon
const MALIBU_POINTS = [
  { name: "POINT DUME DOME", lon: -118.8629, lat: 34.0008, desc: "RDJ Malibu Estate" },
  { name: "SEA LEVEL DRIVE SINKHOLE", lon: -118.7850, lat: 34.0259, desc: "Roadway Collapse" },
  { name: "PALISADES BURN SCAR", lon: -118.6500, lat: 34.0500, desc: "Wildfire Runoff Zone" },
  { name: "ZUMA BEACH", lon: -118.8341, lat: 34.0129, desc: "Coastal Erosion Corridor" },
];

type MapProps = {
  mode?: "beacon" | "route" | "country";
  location?: string;
  region?: string;
  fromLabel?: string;
  toLabel?: string;
  distance?: string;
  relationship?: string;
  lat?: number;
  lng?: number;
  centerLat?: number;
  centerLng?: number;
  iso3?: string;
};

// Canvas projection centered nicely in 1920x1080
const project = (lon: number, lat: number): [number, number] => {
  // Center roughly on Malibu (-118.80, 34.02)
  const centerLon = -118.80;
  const centerLat = 34.02;
  const scale = 35000;
  const x = MAP_WIDTH / 2 + (lon - centerLon) * scale;
  const y = MAP_HEIGHT / 2 - (lat - centerLat) * scale * 1.5;
  return [x, y];
};

export const SilhouetteTerritoryMap = ({
  mode = "beacon",
  location = "MALIBU COASTLINE",
  region = "SANTA MONICA MOUNTAINS",
  fromLabel = "MALIBU COAST",
  toLabel = "INTERIOR CANYONS",
  distance = "",
  relationship = "COAST · CANYON EXIT ROUTES",
}: MapProps) => {
  const frame = useCurrentFrame();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const drawOverlay = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    if (canvas.width !== MAP_WIDTH) canvas.width = MAP_WIDTH;
    if (canvas.height !== MAP_HEIGHT) canvas.height = MAP_HEIGHT;

    ctx.clearRect(0, 0, MAP_WIDTH, MAP_HEIGHT);
    ctx.lineJoin = "round";
    ctx.lineCap = "round";

    // 1. Draw bright, thick Malibu coastline polygon / region fill
    ctx.beginPath();
    const coastCoords = [
      [-118.95, 33.98],
      [-118.90, 34.01],
      [-118.85, 34.00],
      [-118.80, 34.03],
      [-118.75, 34.04],
      [-118.70, 34.06],
      [-118.65, 34.08],
      [-118.60, 34.05],
      [-118.62, 33.95],
      [-118.85, 33.94],
    ];
    coastCoords.forEach((pt, i) => {
      const [px, py] = project(pt[0], pt[1]);
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.closePath();
    ctx.fillStyle = "rgba(0, 210, 255, 0.08)";
    ctx.fill();
    ctx.strokeStyle = brand.cyan;
    ctx.lineWidth = 6;
    ctx.shadowColor = brand.cyan;
    ctx.shadowBlur = 18;
    ctx.stroke();

    // 2. Draw glowing PCH highway line traversing the coast
    ctx.beginPath();
    const pchCoords = [
      [-118.92, 33.99],
      [-118.87, 34.005],
      [-118.82, 34.02],
      [-118.78, 34.03],
      [-118.70, 34.05],
      [-118.63, 34.065],
    ];
    pchCoords.forEach((pt, i) => {
      const [px, py] = project(pt[0], pt[1]);
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.strokeStyle = "#FACC15"; // Electric Yellow accent
    ctx.lineWidth = 8;
    ctx.shadowColor = "#FACC15";
    ctx.shadowBlur = 24;
    ctx.stroke();
    ctx.shadowBlur = 0;

    // 3. Draw labeled pins (POINT DUME DOME, SEA LEVEL DRIVE SINKHOLE, PALISADES BURN SCAR, etc.)
    MALIBU_POINTS.forEach((pt, index) => {
      const [px, py] = project(pt.lon, pt.lat);
      
      // Pulse animation
      const pulse = interpolate((frame + index * 15) % 60, [0, 30, 60], [1, 1.4, 1], clamp);

      // Pin circle
      ctx.beginPath();
      ctx.arc(px, py, 12 * pulse, 0, Math.PI * 2);
      ctx.fillStyle = index === 0 ? "#FACC15" : brand.cyan;
      ctx.shadowColor = index === 0 ? "#FACC15" : brand.cyan;
      ctx.shadowBlur = 20;
      ctx.fill();
      ctx.shadowBlur = 0;

      // Inner dot
      ctx.beginPath();
      ctx.arc(px, py, 5, 0, Math.PI * 2);
      ctx.fillStyle = brand.obsidian;
      ctx.fill();

      // Pin Label Box
      ctx.font = "bold 22px Inter, sans-serif";
      ctx.fillStyle = brand.white;
      ctx.shadowColor = "rgba(0,0,0,0.9)";
      ctx.shadowBlur = 8;
      ctx.fillText(pt.name, px + 20, py + 8);

      ctx.font = "16px Inter, sans-serif";
      ctx.fillStyle = brand.cyan;
      ctx.fillText(pt.desc, px + 20, py + 32);
      ctx.shadowBlur = 0;
    });

  }, [frame]);

  useEffect(() => {
    drawOverlay();
  }, [drawOverlay]);

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: brand.obsidian, color: brand.white, fontFamily: brand.font }}>
      <canvas ref={canvasRef} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", zIndex: 2, pointerEvents: "none" }} />
      <div style={{ position: "absolute", top: 52, left: 76, zIndex: 20, maxWidth: 1500, paddingLeft: 20, borderLeft: `6px solid ${brand.cyan}`, textTransform: "uppercase", textShadow: "0 3px 14px rgba(0,0,0,.95)" }}>
        <div style={{ color: brand.cyan, fontSize: 25, fontWeight: 900, letterSpacing: 4 }}>MALIBU INFRASTRUCTURE CARTOGRAPHY</div>
        <div style={{ marginTop: 8, fontSize: 48, fontWeight: 900 }}>{location}</div>
        <div style={{ marginTop: 6, color: "#FACC15", fontSize: 27, fontWeight: 900, letterSpacing: 3 }}>{region}</div>
        {distance ? <div style={{ marginTop: 8, fontSize: 29, fontWeight: 900 }}>{distance}</div> : null}
        {relationship ? <div style={{ marginTop: 4, color: "rgba(248,250,252,.82)", fontSize: 21, fontWeight: 800 }}>{relationship}</div> : null}
      </div>
      <div style={{ position: "absolute", zIndex: 20, left: 24, bottom: 20, color: "rgba(248,250,252,.72)", background: "rgba(11,14,20,.78)", padding: "7px 10px", fontSize: 17, fontWeight: 700 }}>
        MAPPING ENGINE / MALIBU COASTLINE & FAULT CORRIDOR
      </div>
    </div>
  );
};
