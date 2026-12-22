import { useCallback, useEffect, useRef } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { brand, clamp } from "../theme";

const MAP_WIDTH = 1920;
const MAP_HEIGHT = 1080;

// Approximate reference points for the Malibu / Santa Monica coastline (lon, lat).
const MALIBU_COAST: [number, number] = [-118.7798, 34.0259];
const ZUMA_BEACH: [number, number] = [-118.8341, 34.0129];
const POINT_DUME: [number, number] = [-118.8629, 34.0008];
const PACIFIC_COAST_HIGHWAY: [number, number] = [-118.7850, 34.0300];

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

// Simple mercator projection for lon/lat -> canvas pixels.
const mercator = (lon: number, lat: number): [number, number] => {
  const x = ((lon + 180) / 360) * MAP_WIDTH;
  const y =
    (MAP_HEIGHT / 2) -
    (MAP_WIDTH * Math.log(Math.tan((Math.PI / 4) + (lat * Math.PI) / 360))) / (2 * Math.PI);
  return [x, y];
};

export const SilhouetteTerritoryMap = ({
  mode = "beacon",
  location = "MALIBU COASTLINE",
  region = "SANTA MONICA MOUNTAINS",
  fromLabel = "MALIBU COAST",
  toLabel = "INTERIOR CANYONS",
  distance = "",
  relationship = "COAST \u00b7 CANYON EXIT ROUTES",
  lat,
  lng,
  centerLat,
  centerLng,
  iso3,
}: MapProps) => {
  const frame = useCurrentFrame();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const target: [number, number] = [lng ?? MALIBU_COAST[0], lat ?? MALIBU_COAST[1]];

  const drawBeacon = (ctx: CanvasRenderingContext2D, p: [number, number]) => {
    const pulse = interpolate(frame % 60, [0, 30, 60], [0.85, 1.55, 0.85], clamp);
    ctx.beginPath();
    ctx.arc(p[0], p[1], 32 * pulse, 0, Math.PI * 2);
    ctx.fillStyle = "rgba(0,210,255,.25)";
    ctx.fill();
    ctx.beginPath();
    ctx.arc(p[0], p[1], 11, 0, Math.PI * 2);
    ctx.fillStyle = brand.cyan;
    ctx.fill();
  };

  const drawRouteArc = (ctx: CanvasRenderingContext2D, p1: [number, number], p2: [number, number]) => {
    const reveal = interpolate(frame, [0, 45], [0, 1], clamp);
    const mid: [number, number] = [(p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 - 150];
    const end: [number, number] = [
      (1 - reveal) * (1 - reveal) * p1[0] + 2 * (1 - reveal) * reveal * mid[0] + reveal * reveal * p2[0],
      (1 - reveal) * (1 - reveal) * p1[1] + 2 * (1 - reveal) * reveal * mid[1] + reveal * reveal * p2[1],
    ];
    ctx.beginPath();
    ctx.moveTo(p1[0], p1[1]);
    ctx.quadraticCurveTo(mid[0], mid[1], end[0], end[1]);
    ctx.strokeStyle = brand.cyan;
    ctx.lineWidth = 8;
    ctx.setLineDash([34, 24]);
    ctx.lineDashOffset = -frame * 2;
    ctx.shadowColor = brand.cyan;
    ctx.shadowBlur = 22;
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.shadowBlur = 0;
    ctx.beginPath();
    ctx.arc(p2[0], p2[1], 12, 0, Math.PI * 2);
    ctx.fillStyle = brand.cyan;
    ctx.fill();
  };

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

    // Draw dynamic coastline reference points (Malibu / Point Dume / Zuma Beach / PCH).
    ctx.fillStyle = "#334155";
    const points = [
      { p: MALIBU_COAST, label: "MALIBU" },
      { p: ZUMA_BEACH, label: "ZUMA BEACH" },
      { p: POINT_DUME, label: "POINT DUME" },
      { p: PACIFIC_COAST_HIGHWAY, label: "PACIFIC COAST HWY" },
    ];
    for (const { p, label } of points) {
      const [px, py] = mercator(p[0], p[1]);
      ctx.beginPath();
      ctx.arc(px, py, 6, 0, Math.PI * 2);
      ctx.fill();
    }

    const [cx, cy] = mercator(target[0], target[1]);
    const p1: [number, number] = [cx, cy];
    drawBeacon(ctx, p1);

    if (mode === "route") {
      // Route from Malibu coast toward interior canyons.
      const p2: [number, number] = mercator(
        centerLng ?? -118.65,
        centerLat ?? 34.05
      );
      drawRouteArc(ctx, p1, p2);
    }
  }, [frame, mode, centerLat, centerLng, target[0], target[1]]);

  useEffect(() => {
    drawOverlay();
  }, [drawOverlay]);

  const title = mode === "route" ? `${fromLabel} → ${toLabel}` : location;
  const subtitle = mode === "country" ? `COUNTRY SILHOUETTE / ${iso3 || "USA"}` : region;

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: brand.obsidian, color: brand.white, fontFamily: brand.font }}>
      <canvas ref={canvasRef} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", zIndex: 2, pointerEvents: "none" }} />
      <div style={{ position: "absolute", top: 52, left: 76, zIndex: 20, maxWidth: 1500, paddingLeft: 20, borderLeft: `6px solid ${brand.cyan}`, textTransform: "uppercase", textShadow: "0 3px 14px rgba(0,0,0,.95)" }}>
        <div style={{ color: brand.cyan, fontSize: 25, fontWeight: 900, letterSpacing: 4 }}>CARTOGRAPHY / {mode.toUpperCase()}</div>
        <div style={{ marginTop: 8, fontSize: 48, fontWeight: 900 }}>{title}</div>
        {subtitle ? <div style={{ marginTop: 6, color: brand.cyan, fontSize: 27, fontWeight: 900, letterSpacing: 3 }}>{subtitle}</div> : null}
        {distance ? <div style={{ marginTop: 8, fontSize: 29, fontWeight: 900 }}>{distance}</div> : null}
        {relationship ? <div style={{ marginTop: 4, color: "rgba(248,250,252,.82)", fontSize: 21, fontWeight: 800 }}>{relationship}</div> : null}
      </div>
      <div style={{ position: "absolute", zIndex: 20, left: 24, bottom: 20, color: "rgba(248,250,252,.72)", background: "rgba(11,14,20,.78)", padding: "7px 10px", fontSize: 17, fontWeight: 700 }}>
        {mode === "country" ? "NATURAL EARTH / WORLD ATLAS" : "CARTOGRAPHY / MALIBU COASTLINE"}
      </div>
    </div>
  );
};
