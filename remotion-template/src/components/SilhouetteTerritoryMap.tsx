import { useEffect, useRef, useCallback } from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { brand, clamp } from "../theme";
import worldCountries from "../map-data/countries-50m";
import { feature } from "topojson-client";
import * as d3Geo from "d3-geo";

const FOREST_CITY = [103.591, 1.336];
const SINGAPORE = [103.819, 1.352];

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
  distance = "CAUSEWAY LINKAGE",
  relationship = "INTERNATIONAL BORDER",
  lat,
  lng,
  centerLat,
  centerLng,
  iso3 = "MYS",
}: MapProps) => {
  const { width, height } = useVideoConfig();
  const frame = useCurrentFrame();
  const containerRef = useRef<HTMLDivElement | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);

  const draw = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const w = (canvas.width = width || 1920);
    const h = (canvas.height = height || 1080);
    ctx.clearRect(0, 0, w, h);

    const targetLat = lat ?? FOREST_CITY[1];
    const targetLng = lng ?? FOREST_CITY[0];
    const cx = centerLng ?? (mode === "route" ? (FOREST_CITY[0] + SINGAPORE[0]) / 2 : targetLng);
    const cy = centerLat ?? (mode === "route" ? (FOREST_CITY[1] + SINGAPORE[1]) / 2 : targetLat);

    // Accurate mercator projection from real lat/lng (d3-geo).
    const scale = mode === "country" ? 130 : 7000;
    const projection = d3Geo.geoMercator()
      .scale(scale)
      .translate([w / 2, h / 2 + (mode === "country" ? 60 : 0)])
      .center([cx, cy])
      .precision(0.1);

    const countries = (feature(worldCountries as any, (worldCountries as any).objects.countries) as any).features;
    const target = countries.find((f: any) => f.id === iso3) || countries.find((f: any) => f.properties?.name === location) || countries[0];

    // Draw country silhouette (Malaysia/Singapore outlines).
    ctx.fillStyle = "#131822";
    ctx.strokeStyle = "#263449";
    ctx.lineWidth = 3;
    const path = d3Geo.geoPath(projection, ctx);
    ctx.beginPath();
    path(target);
    ctx.fill();
    ctx.stroke();

    // Pulsing cyan beacon at target point.
    const pulse = interpolate(frame % 60, [0, 30, 60], [0.85, 1.55, 0.85]);
    if (target) {
      const centroid = d3Geo.geoCentroid(target);
      if (centroid) {
        ctx.beginPath();
        ctx.arc(centroid[0], centroid[1], 26 * pulse, 0, 2 * Math.PI);
        ctx.fillStyle = "rgba(0,210,255,0.30)";
        ctx.fill();
        ctx.beginPath();
        ctx.arc(centroid[0], centroid[1], 10 * pulse, 0, 2 * Math.PI);
        ctx.fillStyle = brand.cyan;
        ctx.fill();
      }
    }

    // Route arc (Forest City -> Singapore) as a glowing cyan dashed curve.
    if (mode === "route") {
      const p1 = projection(FOREST_CITY as [number, number]);
      const p2 = projection(SINGAPORE as [number, number]);
      if (p1 && p2) {
        const mid = [(p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 - 220];
        const reveal = interpolate(frame, [0, 60], [1, 0], clamp);
        ctx.beginPath();
        ctx.moveTo(p1[0], p1[1]);
        ctx.quadraticCurveTo(mid[0], mid[1], p2[0], p2[1]);
        ctx.strokeStyle = brand.cyan;
        ctx.lineWidth = 7;
        ctx.lineCap = "round";
        ctx.setLineDash([40 * reveal, 28]);
        ctx.lineDashOffset = -120 * reveal;
        ctx.shadowColor = brand.cyan;
        ctx.shadowBlur = 22;
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.shadowBlur = 0;
        ctx.beginPath();
        ctx.arc(p1[0], p1[1], 11, 0, 2 * Math.PI);
        ctx.fillStyle = brand.obsidian;
        ctx.fill();
        ctx.strokeStyle = brand.cyan;
        ctx.lineWidth = 4;
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(p2[0], p2[1], 11, 0, 2 * Math.PI);
        ctx.fillStyle = brand.cyan;
        ctx.fill();
      }
    }
  }, [frame, width, height, mode, lat, lng, centerLat, centerLng, iso3, location]);

  useEffect(() => {
    draw();
  }, [draw]);

  const title = mode === "route" ? `${fromLabel} → ${toLabel}` : location;
  const subtitle = mode === "country" ? `COUNTRY SILHOUETTE / ${iso3}` : region;

  return (
    <div
      ref={containerRef}
      style={{
        position: "absolute",
        inset: 0,
        overflow: "hidden",
        background: brand.obsidian,
        color: brand.white,
        fontFamily: brand.font,
      }}
    >
      <canvas ref={canvasRef} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", zIndex: 2 }} />
      <div style={{ position: "absolute", top: 52, left: 76, zIndex: 20, paddingLeft: 20, borderLeft: `6px solid ${brand.cyan}`, fontFamily: brand.font, textTransform: "uppercase", textShadow: "0 3px 14px rgba(0,0,0,.95)" }}>
        <div style={{ color: brand.cyan, fontSize: 25, fontWeight: 900, letterSpacing: 4 }}>CARTOGRAPHY / {mode.toUpperCase()}</div>
        <div style={{ marginTop: 8, fontSize: 48, fontWeight: 900 }}>{title}</div>
        {subtitle ? <div style={{ marginTop: 6, color: brand.cyan, fontSize: 27, fontWeight: 900, letterSpacing: 3 }}>{subtitle}</div> : null}
        {distance ? <div style={{ marginTop: 8, color: brand.white, fontSize: 29, fontWeight: 900 }}>{distance}</div> : null}
        {relationship ? <div style={{ marginTop: 4, color: "rgba(248,250,252,.82)", fontSize: 21, fontWeight: 800 }}>{relationship}</div> : null}
      </div>
    </div>
  );
};
