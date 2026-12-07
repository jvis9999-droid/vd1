import { interpolate, useCurrentFrame } from "remotion";
import { brand, cadGrid, clamp } from "../theme";

type MapProps = {
  mode?: "beacon" | "route";
  location?: string;
  region?: string;
  fromLabel?: string;
  toLabel?: string;
  distance?: string;
  relationship?: string;
};

export const SilhouetteTerritoryMap = ({
  mode = "beacon",
  location = "FOREST CITY, JOHOR",
  region = "JOHOR",
  fromLabel = "JOHOR",
  toLabel = "SINGAPORE",
  distance = "CAUSEWAY CONNECTION",
  relationship = "CROSS-BORDER REGION",
}: MapProps) => {
  const frame = useCurrentFrame();
  const camera = interpolate(frame, [0, 120], [0.94, 1.055], clamp);
  const reveal = interpolate(frame, [0, 18], [0, 1], clamp);
  const pulse = interpolate(frame % 60, [0, 30, 60], [0.75, 1.35, 0.75]);
  const routeOffset = interpolate(frame, [0, 75], [640, 0], clamp);

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: brand.obsidian, color: brand.white, fontFamily: brand.font, filter: "contrast(1.14) brightness(1.10)" }}>
      <div style={{ position: "absolute", inset: 0, ...cadGrid }} />
      <div style={{ position: "absolute", top: 72, left: 84, zIndex: 3 }}>
        <div style={{ color: brand.cyan, fontSize: 25, fontWeight: 900, letterSpacing: 5 }}>LOCATION / {mode === "route" ? "RELATIONSHIP" : "TARGET"}</div>
        <div style={{ marginTop: 14, fontSize: 50, fontWeight: 900, letterSpacing: -1 }}>{mode === "route" ? `${fromLabel} → ${toLabel}` : location}</div>
      </div>
      <svg viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
        <g style={{ transform: `scale(${camera})`, transformOrigin: mode === "route" ? "50% 55%" : "57% 57%" }}>
          <path d="M-80 110 L250 95 L410 180 L620 140 L790 260 L1010 220 L1170 325 L1110 490 L950 530 L860 710 L690 760 L590 650 L390 690 L250 540 L70 500 L-80 590Z" fill="#182231" stroke="#334155" strokeWidth="5" />
          <path d="M1140 120 L1400 85 L1580 175 L1790 130 L1990 230 L1990 760 L1770 810 L1630 710 L1450 760 L1320 630 L1180 600 L1240 430 L1130 320Z" fill="#151E2B" stroke="#334155" strokeWidth="5" />
          <path d="M540 790 L710 740 L860 790 L1040 745 L1200 820 L1350 790 L1510 880 L1430 1040 L1170 1080 L820 1050 L610 980Z" fill="#111925" stroke="#2B3A4E" strokeWidth="4" />
          <path d="M0 690 C420 590 740 770 1050 650 S1580 520 1920 650" fill="none" stroke="#0B0E14" strokeWidth="92" opacity={0.9} />
          {mode === "beacon" ? (
            <g opacity={reveal}>
              <path d="M760 340 L1010 300 L1120 400 L1030 570 L850 620 L720 510Z" fill={brand.cyan} opacity={0.13} stroke={brand.cyan} strokeWidth={4} />
              <circle cx="930" cy="495" r="142" fill="none" stroke={brand.cyan} strokeWidth="5" opacity={0.18 * pulse} style={{ transform: `scale(${pulse})`, transformOrigin: "930px 495px" }} />
              <circle cx="930" cy="495" r="82" fill="none" stroke={brand.cyan} strokeWidth="7" opacity={0.5} />
              <circle cx="930" cy="495" r="22" fill={brand.cyan} />
              <circle cx="930" cy="495" r="7" fill={brand.white} />
              <path d="M960 475 L1190 330 L1570 330" fill="none" stroke={brand.cyan} strokeWidth="4" />
              <rect x="1190" y="270" width="570" height="120" fill={brand.glass} stroke={brand.cyan} strokeWidth="3" />
              <text x="1230" y="320" fill={brand.cyan} fontFamily={brand.font} fontSize="24" fontWeight="800" letterSpacing="4">TARGET REGION / {region}</text>
              <text x="1230" y="362" fill={brand.white} fontFamily={brand.font} fontSize="34" fontWeight="900">{location}</text>
            </g>
          ) : (
            <g opacity={reveal}>
              <path d="M590 560 Q950 130 1370 510" fill="none" stroke={brand.cyan} strokeWidth="10" strokeDasharray="24 20" strokeDashoffset={routeOffset} />
              <circle cx="590" cy="560" r="24" fill={brand.obsidian} stroke={brand.cyan} strokeWidth="9" />
              <circle cx="1370" cy="510" r="24" fill={brand.cyan} />
              <text x="500" y="630" fill={brand.white} fontFamily={brand.font} fontSize="32" fontWeight="900">{fromLabel}</text>
              <text x="1280" y="580" fill={brand.white} fontFamily={brand.font} fontSize="32" fontWeight="900">{toLabel}</text>
              <rect x="700" y="720" width="650" height="138" fill={brand.glass} stroke="#2C4155" strokeWidth="3" />
              <rect x="700" y="720" width="10" height="138" fill={brand.cyan} />
              <text x="750" y="775" fill={brand.cyan} fontFamily={brand.font} fontSize="26" fontWeight="900" letterSpacing="3">{distance}</text>
              <text x="750" y="825" fill={brand.white} fontFamily={brand.font} fontSize="34" fontWeight="800">{relationship}</text>
            </g>
          )}
        </g>
      </svg>
      <div style={{ position: "absolute", left: 84, bottom: 66, color: brand.muted, fontSize: 22, letterSpacing: 3 }}>GEOSPATIAL ANCHOR / SCHEMATIC — NOT TO SCALE</div>
    </div>
  );
};
