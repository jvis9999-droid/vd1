import { useCallback, useEffect, useRef } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { feature } from "topojson-client";
import * as d3Geo from "d3-geo";
import worldCountries from "../map-data/countries-50m";
import { brand, clamp } from "../theme";

const FOREST_CITY: [number, number] = [103.591, 1.336];
const SINGAPORE: [number, number] = [103.819, 1.352];
const MAP_WIDTH = 1920;
const MAP_HEIGHT = 1080;
const ISO3_TO_NUMERIC: Record<string, string> = { MYS: "458", SGP: "702" };
const COUNTRIES = (
  feature(worldCountries as any, (worldCountries as any).objects.countries) as any
).features as any[];

// Simple mercator projection for lat/lng -> canvas pixels (no WebGL dependency)
const mercator = (lon: number, lat: number): [number, number] => {
  const x = ((lon + 180) / 360) * MAP_WIDTH;
  const y =
    (MAP_HEIGHT / 2) -
    (MAP_WIDTH * Math.log(Math.tan((Math.PI / 4) + (lat * Math.PI) / 360))) / (2 * Math.PI);
  return [x, y];
};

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

export const SilhouetteTerritoryMap = ({
  mode = "beacon",
  location = "FOREST CITY, JOHOR",
  region = "JOHOR STRAIT",
  fromLabel = "FOREST CITY",
  toLabel = "SINGAPORE",
  distance = "",
  relationship = "INTERNATIONAL BORDER",
  lat,
  lng,
  centerLat,
  centerLng,
  iso3 = "MYS",
}: MapProps) => {
  const frame = useCurrentFrame();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const target: [number, number] = [lng ?? FOREST_CITY[0], lat ?? FOREST_CITY[1]];

  const drawLandmass = (ctx: CanvasRenderingContext2D) => {
    // Dark-slate vector landmass/coastline (Johor peninsula silhouette)
    ctx.beginPath();
    ctx.moveTo(400, 700);
    ctx.lineTo(700, 550);
    ctx.lineTo(950, 480);
    ctx.lineTo(1100, 520);
    ctx.lineTo(1300, 600);
    ctx.lineTo(1500, 750);
    ctx.lineTo(1650, 900);
    ctx.lineTo(300, 950);
    ctx.closePath();
    ctx.fillStyle = "#334155";
    ctx.fill();
    ctx.strokeStyle = brand.cyan;
    ctx.lineWidth = 5;
    ctx.shadowColor = "rgba(0,210,255,.45)";
    ctx.shadowBlur = 16;
    ctx.stroke();
    ctx.shadowBlur = 0;
    // Coastline detail strokes
    ctx.beginPath();
    ctx.moveTo(500, 620);
    ctx.lineTo(650, 560);
    ctx.lineTo(800, 510);
    ctx.strokeStyle = "#475569";
    ctx.lineWidth = 2;
    ctx.stroke();
  };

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

    if (mode === "country") {
      const targetCountry = COUNTRIES.find(
        (country) => String(country.id) === (ISO3_TO_NUMERIC[iso3] || iso3),
      ) || COUNTRIES.find((country) => country.properties?.name === location);
      if (!targetCountry) throw new Error(`world-atlas country not found: ${iso3}`);

      const projection = d3Geo.geoMercator().fitExtent(
        [[150, 270], [MAP_WIDTH - 150, MAP_HEIGHT - 100]],
        targetCountry,
      );
      const path = d3Geo.geoPath(projection, ctx);
      ctx.beginPath();
      path(targetCountry);
      ctx.fillStyle = "#334155";
      ctx.fill();
      ctx.strokeStyle = brand.cyan;
      ctx.lineWidth = 6;
      ctx.shadowColor = "rgba(0,210,255,.42)";
      ctx.shadowBlur = 18;
      ctx.stroke();
      ctx.shadowBlur = 0;

      const centroid = projection(d3Geo.geoCentroid(targetCountry));
      if (centroid) {
        const pulse = interpolate(frame % 60, [0, 30, 60], [0.85, 1.4, 0.85], clamp);
        ctx.beginPath();
        ctx.arc(centroid[0], centroid[1], 30 * pulse, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(0,210,255,.22)";
        ctx.fill();
        ctx.beginPath();
        ctx.arc(centroid[0], centroid[1], 10, 0, Math.PI * 2);
        ctx.fillStyle = brand.cyan;
        ctx.fill();
      }
      return;
    }

    // Beacon / route modes — pure canvas rendering (no maplibre-gl / WebGL)
    drawLandmass(ctx);

    const [cx, cy] = mercator(target[0], target[1]);
    const p1: [number, number] = [cx, cy];
    drawBeacon(ctx, p1);

    if (mode === "route") {
      const [sx, sy] = mercator(SINGAPORE[0], SINGAPORE[1]);
      const p2: [number, number] = [sx, sy];
      drawRouteArc(ctx, p1, p2);
    }
  }, [frame, mode, iso3, location, target[0], target[1]]);

  useEffect(() => {
    drawOverlay();
  }, [drawOverlay]);

  const title = mode === "route" ? `${fromLabel} → ${toLabel}` : location;
  const subtitle = mode === "country" ? `COUNTRY SILHOUETTE / ${iso3}` : region;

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
        {mode === "country" ? "NATURAL EARTH / WORLD ATLAS" : "VECTOR LANDMASS / CANVAS RENDER"}
      </div>
    </div>
  );
};
