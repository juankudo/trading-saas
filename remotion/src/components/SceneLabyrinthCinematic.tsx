import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { LabyrinthReelTimeline } from "../compositions/AsTradeLabyrinthReel";
import { ASTRADE_THEME } from "../theme";
import { AsTradeLogoMark } from "./AsTradeLogoMark";

type WallBox = {
  x: number;
  y: number;
  w: number;
  h: number;
  zone: 0 | 1 | 2 | 3; // 0 = perimeter/base, 1..3 = illuminated in scan waves
};

const MAZE_WALLS: WallBox[] = [
  // Outer perimeter (Exit open at right edge y: 185..295)
  { x: 20, y: 20, w: 800, h: 18, zone: 0 },
  { x: 20, y: 442, w: 800, h: 18, zone: 0 },
  { x: 20, y: 20, w: 18, h: 440, zone: 0 },
  { x: 802, y: 20, w: 18, h: 165, zone: 3 },
  { x: 802, y: 295, w: 18, h: 165, zone: 3 },
  // Trap loop barrier & dividers
  { x: 145, y: 222, w: 175, h: 16, zone: 1 },
  { x: 345, y: 295, w: 16, h: 110, zone: 1 },
  // 3 Interior navigation walls
  { x: 265, y: 38, w: 18, h: 127, zone: 1 },
  { x: 410, y: 125, w: 18, h: 170, zone: 2 },
  { x: 560, y: 38, w: 18, h: 157, zone: 3 },
  // Lower right accent maze walls for architectural depth
  { x: 560, y: 295, w: 18, h: 147, zone: 2 },
  { x: 675, y: 95, w: 127, h: 16, zone: 3 },
  { x: 675, y: 335, w: 127, h: 16, zone: 3 },
];

const HERO_PATH = [
  { x: 105, y: 115 }, // Start
  { x: 240, y: 115 }, // P1: wall 1
  { x: 240, y: 185 },
  { x: 385, y: 185 }, // P2: wall 2
  { x: 385, y: 85 },
  { x: 535, y: 85 },  // P3: wall 3
  { x: 535, y: 240 },
  { x: 845, y: 240 }, // Exit portal
] as const;

const TORCH_RUNNERS = [
  { phase: 0.0, radiusX: 90, radiusY: 50, speed: 0.055 },
  { phase: 1.25, radiusX: 82, radiusY: 46, speed: 0.058 },
  { phase: 2.5, radiusX: 96, radiusY: 52, speed: 0.052 },
  { phase: 3.8, radiusX: 76, radiusY: 42, speed: 0.060 },
  { phase: 5.1, radiusX: 88, radiusY: 48, speed: 0.054 },
] as const;

const StatusIcon: React.FC<{ kind: "warn" | "cross" | "check" | "scan"; color: string }> = ({
  kind,
  color,
}) => {
  if (kind === "warn") {
    return (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" style={{ flexShrink: 0 }}>
        <path
          d="M12 3L22 20H2L12 3Z"
          stroke={color}
          strokeWidth="2.4"
          strokeLinejoin="round"
        />
        <line x1="12" y1="9.5" x2="12" y2="14" stroke={color} strokeWidth="2.4" strokeLinecap="round" />
        <circle cx="12" cy="17" r="1.2" fill={color} />
      </svg>
    );
  }
  if (kind === "cross") {
    return (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" style={{ flexShrink: 0 }}>
        <path d="M6 6L18 18M18 6L6 18" stroke={color} strokeWidth="2.8" strokeLinecap="round" />
      </svg>
    );
  }
  if (kind === "scan") {
    return (
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" style={{ flexShrink: 0 }}>
        <circle cx="12" cy="12" r="8" stroke={color} strokeWidth="2.4" />
        <circle cx="12" cy="12" r="3" fill={color} />
      </svg>
    );
  }
  return (
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" style={{ flexShrink: 0 }}>
      <path
        d="M5 12.5L9.5 17L19 7"
        stroke={color}
        strokeWidth="2.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
};

export const SceneLabyrinthCinematic: React.FC<{ timeline: LabyrinthReelTimeline }> = ({
  timeline,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const torchesStart = timeline.beats.torches.startFrame;
  const torchesDur = timeline.beats.torches.durationFrames;
  const scanStart = timeline.beats.scan.startFrame;
  const scanDur = timeline.beats.scan.durationFrames;
  const exitStart = timeline.beats.exit.startFrame;
  const exitDur = timeline.beats.exit.durationFrames;
  const ctaStart = timeline.beats.cta.startFrame;
  const totalFrames = timeline.totalFrames;

  const isTorches = frame < scanStart;
  const isScan = frame >= scanStart && frame < exitStart;
  const isExit = frame >= exitStart && frame < ctaStart;

  // Torch flame power: burns bright early, flickers out mid-torches
  const torchPower = interpolate(
    frame,
    [torchesStart + torchesDur * 0.42, torchesStart + torchesDur * 0.72],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Illumination waves 1, 2, 3 during scan
  const wave1 = interpolate(frame, [scanStart + scanDur * 0.20, scanStart + scanDur * 0.36], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const wave2 = interpolate(frame, [scanStart + scanDur * 0.48, scanStart + scanDur * 0.65], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const wave3 = interpolate(frame, [scanStart + scanDur * 0.75, scanStart + scanDur * 0.92], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Hero position across scan (0 -> P3) and exit (P3 -> Exit portal)
  const scanWalkProg =
    frame < scanStart
      ? 0
      : frame < exitStart
        ? interpolate(frame, [scanStart, exitStart - 6], [0, 1], {
            easing: Easing.bezier(0.28, 0.08, 0.25, 1),
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        : 1;

  const exitWalkProg =
    frame < exitStart
      ? 0
      : interpolate(frame, [exitStart, ctaStart - 8], [0, 1], {
          easing: Easing.bezier(0.3, 0.1, 0.25, 1),
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });

  let heroX = HERO_PATH[0].x;
  let heroY = HERO_PATH[0].y;

  if (frame >= scanStart && frame < exitStart) {
    // Move through waypoints 0..5 (Start -> P1 -> P2 -> P3)
    const idxFloat = scanWalkProg * 5;
    const i0 = Math.min(4, Math.floor(idxFloat));
    const f = idxFloat - i0;
    heroX = HERO_PATH[i0].x + (HERO_PATH[i0 + 1].x - HERO_PATH[i0].x) * f;
    heroY = HERO_PATH[i0].y + (HERO_PATH[i0 + 1].y - HERO_PATH[i0].y) * f;
  } else if (frame >= exitStart) {
    // Walk calmly from P3 (idx 5) -> down -> straight out SALIDA (idx 7)
    const idxFloat = 5 + exitWalkProg * 2;
    const i0 = Math.min(6, Math.floor(idxFloat));
    const f = idxFloat - i0;
    heroX = HERO_PATH[i0].x + (HERO_PATH[i0 + 1].x - HERO_PATH[i0].x) * f;
    heroY = HERO_PATH[i0].y + (HERO_PATH[i0 + 1].y - HERO_PATH[i0].y) * f;
  }

  // Typewriter prompt text inside oversized AsTrade UI card
  let terminalText = "";
  let statusBadge = "0 registros";
  let statusIcon: "warn" | "cross" | "check" | "scan" = "warn";
  let statusColor = "#fda4af";
  let statusBg = "rgba(244, 63, 94, 0.16)";
  let statusBorder = "rgba(244, 63, 94, 0.55)";
  let subPillText = "Mismo pasillo · Ciclo repetido";
  let subPillIcon: "warn" | "cross" | "check" | "scan" = "warn";

  if (isTorches) {
    const full = "Motivación al 100% · Sin bitácora";
    const chars = Math.min(full.length, Math.floor(interpolate(frame, [6, torchesDur * 0.55], [0, full.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
    terminalText = full.slice(0, chars);
  } else if (isScan) {
    statusColor = ASTRADE_THEME.colors.emeraldLight;
    statusBg = "rgba(16, 185, 129, 0.16)";
    statusBorder = "rgba(16, 185, 129, 0.55)";
    const local = frame - scanStart;
    if (local < scanDur * 0.38) {
      statusIcon = "scan";
      statusBadge = "Escaneando 1 / 3";
      const full = "1. Pared: FOMO entrada tarde";
      const chars = Math.min(full.length, Math.floor((local / (scanDur * 0.32)) * full.length));
      terminalText = full.slice(0, chars);
      subPillIcon = "cross";
      subPillText = "Callejón bloqueado marcado";
    } else if (local < scanDur * 0.72) {
      statusIcon = "scan";
      statusBadge = "Escaneando 2 / 3";
      const full = "2. Ventaja: Sesión NY 09:30";
      const chars = Math.min(full.length, Math.floor(((local - scanDur * 0.38) / (scanDur * 0.28)) * full.length));
      terminalText = full.slice(0, chars);
      subPillIcon = "check";
      subPillText = "Pasillo central iluminado";
    } else {
      statusIcon = "check";
      statusBadge = "Mapa 3 / 3";
      const full = "3. Plan fijo · Riesgo controlado";
      const chars = Math.min(full.length, Math.floor(((local - scanDur * 0.72) / (scanDur * 0.22)) * full.length));
      terminalText = full.slice(0, chars);
      subPillIcon = "check";
      subPillText = "Ruta directa a la salida";
    }
  } else {
    statusIcon = "check";
    statusBadge = "MAPA COMPLETO";
    statusColor = ASTRADE_THEME.colors.emeraldLight;
    statusBg = "rgba(16, 185, 129, 0.18)";
    statusBorder = "rgba(16, 185, 129, 0.65)";
    terminalText = "Datos claros → Salida directa";
    subPillIcon = "check";
    subPillText = "Sin vueltas en círculo";
  }

  const cardSpring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
  const mazeTiltY = Math.sin(frame * 0.03) * 1.8;

  // Fade out 2 zones gently when CTA takes center stage
  const sceneDim = interpolate(frame, [ctaStart + 18, ctaStart + 42], [1, 0.08], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const ctaReveal = interpolate(frame, [ctaStart + 20, ctaStart + 42], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const ctaSpring = spring({
    frame: Math.max(0, frame - (ctaStart + 20)),
    fps,
    config: { damping: 14, mass: 0.65, stiffness: 125 },
  });

  const endFade = interpolate(frame, [totalFrames - 10, totalFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at 50% 44%, #0b1633 0%, #050a18 55%, #03050d 100%)",
        fontFamily: ASTRADE_THEME.typography.uiFont,
        opacity: endFade,
      }}
    >
      {/* 2-Zone DgmtAIBNBq7-Style High-Contrast Stage */}
      <div style={{ position: "absolute", inset: 0, opacity: sceneDim }}>
        {/* ZONE 1: Oversized AsTrade Bitácora Card (y: 285..710) */}
        <div
          style={{
            position: "absolute",
            top: 285,
            left: 85,
            width: 910,
            borderRadius: 24,
            backgroundColor: "#0c1426",
            border: `2.5px solid ${isTorches ? "#2a3b5c" : ASTRADE_THEME.colors.emerald}`,
            boxShadow: isTorches
              ? "0 24px 60px rgba(0, 0, 0, 0.85)"
              : "0 24px 60px rgba(0, 0, 0, 0.85), 0 0 34px rgba(16, 185, 129, 0.25)",
            padding: "24px 28px",
            transform: `scale(${interpolate(cardSpring, [0, 1], [0.94, 1])})`,
          }}
        >
          {/* Card Header */}
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 18 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
              <AsTradeLogoMark size={38} delay={0} gradientId="astrade_grad_lab_card" />
              <span
                style={{
                  fontFamily: ASTRADE_THEME.typography.headingFont,
                  fontSize: 32,
                  fontWeight: 900,
                  color: "#ffffff",
                }}
              >
                As<span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>Trade</span>
              </span>
            </div>

            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 8,
                padding: "8px 18px",
                borderRadius: 999,
                backgroundColor: statusBg,
                border: `1.5px solid ${statusBorder}`,
                color: statusColor,
                fontSize: 23,
                fontWeight: 800,
              }}
            >
              <StatusIcon kind={statusIcon} color={statusColor} />
              <span>{statusBadge}</span>
            </div>
          </div>

          {/* Oversized Live Typewriter Prompt Box */}
          <div
            style={{
              backgroundColor: "#070c18",
              border: "1.5px solid #1e2d48",
              borderRadius: 18,
              padding: "22px 24px",
              minHeight: 158,
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              gap: 18,
            }}
          >
            <div
              style={{
                fontFamily: ASTRADE_THEME.typography.monoFont,
                fontSize: 33,
                fontWeight: 700,
                color: "#f8fafc",
                lineHeight: 1.3,
              }}
            >
              {terminalText}
              <span style={{ color: ASTRADE_THEME.colors.emeraldLight, opacity: frame % 16 < 9 ? 1 : 0 }}> |</span>
            </div>

            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 9,
                  padding: "8px 16px",
                  borderRadius: 10,
                  backgroundColor: isTorches ? "rgba(245, 158, 11, 0.16)" : "rgba(16, 185, 129, 0.16)",
                  border: `1.5px solid ${isTorches ? "#f59e0b" : ASTRADE_THEME.colors.emerald}`,
                  color: isTorches ? "#fde68a" : "#6ee7b7",
                  fontSize: 23,
                  fontWeight: 800,
                }}
              >
                <StatusIcon kind={subPillIcon} color={isTorches ? "#fde68a" : "#6ee7b7"} />
                <span>{subPillText}</span>
              </div>

              <div
                style={{
                  width: 48,
                  height: 48,
                  borderRadius: 12,
                  backgroundColor: isTorches ? "#334155" : ASTRADE_THEME.colors.emerald,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: isTorches ? "#94a3b8" : "#052e16",
                  fontSize: 26,
                  fontWeight: 900,
                }}
              >
                ↑
              </div>
            </div>
          </div>
        </div>

        {/* ZONE 2: Top-Down 2.5D Isometric Labyrinth (y: 745..1310) */}
        <div
          style={{
            position: "absolute",
            top: 745,
            left: 65,
            width: 950,
            height: 565,
            perspective: 1150,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              width: 890,
              height: 510,
              borderRadius: 24,
              backgroundColor: "#060b16",
              border: `2px solid ${wave3 > 0.5 ? ASTRADE_THEME.colors.emerald : "#1e293b"}`,
              boxShadow: "0 30px 70px rgba(0, 0, 0, 0.85)",
              transform: `rotateX(22deg) rotateY(${mazeTiltY}deg)`,
              position: "relative",
              overflow: "hidden",
            }}
          >
            {/* Overhead Map Illumination Radial Spotlights (Zero-Blur) */}
            <div
              style={{
                position: "absolute",
                inset: 0,
                background:
                  "radial-gradient(circle at 28% 35%, rgba(16,185,129,0.22) 0%, transparent 45%), radial-gradient(circle at 60% 45%, rgba(6,182,212,0.18) 0%, transparent 50%), radial-gradient(circle at 88% 50%, rgba(16,185,129,0.28) 0%, transparent 45%)",
                opacity: Math.max(wave1 * 0.4, wave2 * 0.7, wave3),
                pointerEvents: "none",
              }}
            />

            <svg width="890" height="510" viewBox="0 0 840 480" style={{ display: "block" }}>
              {/* Subtle Maze Floor Grid */}
              {[80, 160, 240, 320, 400].map((gy) => (
                <line key={gy} x1="20" y1={gy} x2="820" y2={gy} stroke="#111c33" strokeWidth="1.5" />
              ))}
              {[120, 220, 320, 420, 520, 620, 720].map((gx) => (
                <line key={gx} x1={gx} y1="20" x2={gx} y2="460" stroke="#111c33" strokeWidth="1.5" />
              ))}

              {/* Repetitive Trap Loop Dashed Crimson Track */}
              <ellipse
                cx="205"
                cy="345"
                rx="95"
                ry="54"
                fill="none"
                stroke="#f43f5e"
                strokeWidth="3.5"
                strokeDasharray="10 8"
                opacity={0.75}
              />

              {/* Illuminated Direct Exit Path */}
              <polyline
                points={HERO_PATH.map((p) => `${p.x},${p.y}`).join(" ")}
                fill="none"
                stroke="#34d399"
                strokeWidth="6"
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeDasharray="12 8"
                opacity={wave3}
              />

              {/* Extruded 2.5D Labyrinth Walls (Side Bevel + Top Cap) */}
              {MAZE_WALLS.map((w, i) => {
                const lit =
                  w.zone === 0
                    ? wave3 * 0.6
                    : w.zone === 1
                      ? wave1
                      : w.zone === 2
                        ? wave2
                        : wave3;
                return (
                  <g key={i}>
                    {/* 2.5D extruded vertical wall side */}
                    <rect
                      x={w.x}
                      y={w.y + 10}
                      width={w.w}
                      height={w.h}
                      rx="4"
                      fill={lit > 0.5 ? "#064e3b" : "#0b1222"}
                    />
                    {/* Top cap */}
                    <rect
                      x={w.x}
                      y={w.y}
                      width={w.w}
                      height={w.h}
                      rx="4"
                      fill={lit > 0.5 ? "#10b981" : "#1e293b"}
                      stroke={lit > 0.5 ? "#6ee7b7" : "#334155"}
                      strokeWidth="1.5"
                    />
                  </g>
                );
              })}

              {/* SALIDA Portal on Right Edge */}
              <g>
                <rect
                  x="795"
                  y="192"
                  width="32"
                  height="96"
                  rx="8"
                  fill="rgba(16, 185, 129, 0.25)"
                  stroke="#34d399"
                  strokeWidth="2.5"
                />
                <text
                  x="780"
                  y="218"
                  textAnchor="end"
                  fill="#6ee7b7"
                  fontSize="18"
                  fontWeight="900"
                  letterSpacing="1.5"
                >
                  SALIDA →
                </text>
              </g>

              {/* High-Contrast DgmtAIBNBq7-Style [ ? ] Confusion Badges in Trap */}
              {[
                { x: 112, y: 292 },
                { x: 266, y: 368 },
              ].map((b, idx) => (
                <g key={idx} transform={`translate(${b.x}, ${b.y + Math.sin(frame * 0.14 + idx) * 4})`}>
                  <rect width="38" height="38" rx="9" fill="#f59e0b" stroke="#fde68a" strokeWidth="2" />
                  <text x="19" y="27" textAnchor="middle" fill="#0b0f19" fontSize="24" fontWeight="900">
                    ?
                  </text>
                </g>
              ))}

              {/* [ × ] Dead-end markers revealed during scan */}
              {wave1 > 0.4 && (
                <g transform="translate(278, 86)" opacity={wave1}>
                  <rect width="34" height="34" rx="8" fill="#f43f5e" stroke="#fda4af" strokeWidth="2" />
                  <text x="17" y="24" textAnchor="middle" fill="#ffffff" fontSize="21" fontWeight="900">
                    ×
                  </text>
                </g>
              )}
              {wave2 > 0.4 && (
                <g transform="translate(425, 185)" opacity={wave2}>
                  <rect width="34" height="34" rx="8" fill="#f43f5e" stroke="#fda4af" strokeWidth="2" />
                  <text x="17" y="24" textAnchor="middle" fill="#ffffff" fontSize="21" fontWeight="900">
                    ×
                  </text>
                </g>
              )}

              {/* 5 Torch Runners Stuck Circling in Left-Bottom Trap */}
              {TORCH_RUNNERS.map((tr, idx) => {
                const ang = frame * tr.speed + tr.phase;
                const rx = 205 + Math.cos(ang) * tr.radiusX;
                const ry = 345 + Math.sin(ang) * tr.radiusY;
                const flameR = 8 + Math.sin(frame * 0.5 + idx) * 2.5;
                return (
                  <g key={idx} transform={`translate(${rx}, ${ry})`}>
                    {torchPower > 0.05 && (
                      <>
                        <circle
                          cx="14"
                          cy="-4"
                          r={36 * torchPower}
                          fill="rgba(249, 115, 22, 0.24)"
                        />
                        <circle cx="14" cy="-4" r={flameR * torchPower} fill="#f97316" />
                        <circle cx="14" cy="-4" r={flameR * 0.55 * torchPower} fill="#facc15" />
                      </>
                    )}
                    <circle cx="0" cy="0" r="12" fill="#475569" stroke="#94a3b8" strokeWidth="2" />
                    <circle cx="0" cy="0" r="5.5" fill="#cbd5e1" />
                  </g>
                );
              })}

              {/* Hero Trader & Sonar Ring */}
              <g transform={`translate(${heroX}, ${heroY})`}>
                <circle
                  cx="0"
                  cy="0"
                  r={28 + Math.sin(frame * 0.16) * 4}
                  fill="rgba(16, 185, 129, 0.22)"
                  stroke="#34d399"
                  strokeWidth="2"
                />
                <circle cx="0" cy="0" r="15" fill="#10b981" stroke="#ffffff" strokeWidth="3" />
                <circle cx="0" cy="0" r="6" fill="#ffffff" />
              </g>
            </svg>
          </div>
        </div>
      </div>

      {/* CTA Closing Overlay (Centered in Safe Zone) */}
      {ctaReveal > 0.02 && (
        <div
          style={{
            position: "absolute",
            top: 430,
            left: 85,
            right: 85,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
            gap: 30,
            opacity: ctaReveal,
            transform: `scale(${interpolate(ctaSpring, [0, 1], [0.88, 1])})`,
            pointerEvents: "none",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
            <AsTradeLogoMark size={126} delay={ctaStart + 20} gradientId="astrade_grad_lab_cta" showPulseRing />
            <div style={{ textAlign: "left" }}>
              <div
                style={{
                  fontFamily: ASTRADE_THEME.typography.headingFont,
                  fontSize: 64,
                  fontWeight: 900,
                  letterSpacing: -1.5,
                  lineHeight: 1,
                  color: "#ffffff",
                }}
              >
                As<span style={{ color: ASTRADE_THEME.colors.emerald }}>Trade</span>
              </div>
              <div
                style={{
                  marginTop: 8,
                  fontSize: 16,
                  fontWeight: 800,
                  letterSpacing: 4,
                  color: ASTRADE_THEME.colors.emeraldLight,
                }}
              >
                {ASTRADE_THEME.brand.badge}
              </div>
            </div>
          </div>

          <h2
            style={{
              margin: 0,
              fontFamily: ASTRADE_THEME.typography.headingFont,
              fontSize: 48,
              fontWeight: 900,
              lineHeight: 1.18,
              color: "#ffffff",
              maxWidth: 900,
            }}
          >
            No te falta esfuerzo.
            <br />
            Te falta ver el mapa.
          </h2>

          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 12,
              padding: "26px 52px",
              borderRadius: 24,
              backgroundColor: ASTRADE_THEME.colors.backgroundBase,
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 20px 55px rgba(0, 0, 0, 0.85), 0 0 36px rgba(16, 185, 129, 0.45)",
            }}
          >
            <div style={{ fontSize: 28, fontWeight: 900, letterSpacing: 2.5, color: ASTRADE_THEME.colors.emeraldLight }}>
              LINK EN BIO
            </div>
            <div style={{ fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 44, fontWeight: 800, color: "#ffffff" }}>
              {ASTRADE_THEME.brand.url}
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
