import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type ScenePainProblem25DProps = {
  durationFrames: number;
  errorLocalFrame: number;
};

export const ScenePainProblem25D: React.FC<ScenePainProblem25DProps> = ({
  durationFrames,
  errorLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 12), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const monitorSpring = spring({ frame, fps, config: { damping: 14, mass: 0.7, stiffness: 115 } });
  const rotateY = interpolate(frame, [0, durationFrames], [-7, 5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const isSelfRealization = frame >= errorLocalFrame;

  const lossBarPct = interpolate(frame, [18, Math.max(40, errorLocalFrame - 10)], [18, 92], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const floatA = Math.sin(frame * 0.09) * 5;
  const floatB = Math.cos(frame * 0.08) * 5;

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      {/* Top Hook Header */}
      <div
        style={{
          position: "absolute",
          top: 245,
          left: 90,
          right: 90,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 12,
        }}
      >
        <div
          style={{
            padding: "8px 22px",
            borderRadius: 999,
            border: "1.5px solid rgba(244, 63, 94, 0.65)",
            backgroundColor: "rgba(244, 63, 94, 0.16)",
            color: "#fda4af",
            fontSize: 24,
            fontWeight: 900,
            letterSpacing: "0.08em",
          }}
        >
          {isSelfRealization ? "LA VERDAD INCÓMODA" : "¿TE PASA ESTO?"}
        </div>
        <h2
          style={{
            margin: 0,
            color: ASTRADE_THEME.colors.textPrimary,
            fontFamily: ASTRADE_THEME.typography.headingFont,
            fontSize: 48,
            fontWeight: 900,
            textAlign: "center",
            lineHeight: 1.12,
          }}
        >
          {isSelfRealization ? (
            <>
              No era el mercado.{" "}
              <span style={{ color: ASTRADE_THEME.colors.rose }}>El problema era yo.</span>
            </>
          ) : (
            <>
              Cortas en <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>+$5</span> y pierdes{" "}
              <span style={{ color: ASTRADE_THEME.colors.rose }}>-$40</span>
            </>
          )}
        </h2>
      </div>

      {/* 2.5D Asymmetric Pain Stage */}
      <div
        style={{
          position: "absolute",
          top: 455,
          left: 70,
          right: 70,
          height: 760,
          perspective: 1200,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 860,
            height: 670,
            transform: `scale(${interpolate(monitorSpring, [0, 1], [0.9, 1])}) rotateX(6deg) rotateY(${rotateY}deg)`,
            transformStyle: "preserve-3d",
            position: "relative",
          }}
        >
          {/* Floating Emotion Badge 1: FOMO */}
          <div
            style={{
              position: "absolute",
              top: 15 + floatA,
              left: 15,
              padding: "14px 20px",
              borderRadius: 16,
              backgroundColor: "#1a1120",
              border: "2px solid #f43f5e",
              color: "#fda4af",
              fontSize: 21,
              fontWeight: 800,
              transform: "translateZ(50px) rotate(-5deg)",
            }}
          >
            ENTRADA TARDÍA · FOMO
          </div>

          {/* Floating Emotion Badge 2: Miedo */}
          <div
            style={{
              position: "absolute",
              top: 25 + floatB,
              right: 15,
              padding: "14px 20px",
              borderRadius: 16,
              backgroundColor: "#1e1b14",
              border: "2px solid #f59e0b",
              color: "#fde68a",
              fontSize: 21,
              fontWeight: 800,
              transform: "translateZ(55px) rotate(5deg)",
            }}
          >
            SALIDA TEMPRANA · MIEDO
          </div>

          {/* Central Monitor */}
          <div
            style={{
              position: "absolute",
              top: 145,
              left: 60,
              right: 60,
              height: 430,
              borderRadius: 24,
              backgroundColor: "#0f172a",
              border: `3px solid ${isSelfRealization ? ASTRADE_THEME.colors.rose : "#475569"}`,
              boxShadow: "0 28px 60px rgba(0,0,0,0.82)",
              padding: 30,
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            {/* Win cut early: +$5 */}
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10 }}>
                <span style={{ color: "#cbd5e1", fontSize: 23, fontWeight: 700 }}>Ganancia cortada por miedo</span>
                <span style={{ color: ASTRADE_THEME.colors.emeraldLight, fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 28, fontWeight: 900 }}>
                  +$5.00
                </span>
              </div>
              <div style={{ width: "100%", height: 26, borderRadius: 999, backgroundColor: "#1e293b", overflow: "hidden" }}>
                <div style={{ width: "14%", height: "100%", backgroundColor: ASTRADE_THEME.colors.emerald }} />
              </div>
            </div>

            {/* Loss running: -$40 */}
            <div>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10 }}>
                <span style={{ color: "#fda4af", fontSize: 23, fontWeight: 700 }}>Pérdida sin freno</span>
                <span style={{ color: ASTRADE_THEME.colors.rose, fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 28, fontWeight: 900 }}>
                  -$40.00
                </span>
              </div>
              <div style={{ width: "100%", height: 26, borderRadius: 999, backgroundColor: "#1e293b", overflow: "hidden" }}>
                <div style={{ width: `${lossBarPct}%`, height: "100%", backgroundColor: ASTRADE_THEME.colors.rose }} />
              </div>
            </div>

            {/* Bottom realization */}
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                paddingTop: 14,
                borderTop: "1.5px solid #1e293b",
              }}
            >
              <span style={{ color: "#64748b", fontSize: 22, fontWeight: 700, textDecoration: isSelfRealization ? "line-through" : "none" }}>
                “Culpa del mercado”
              </span>
              <span
                style={{
                  color: isSelfRealization ? "#fda4af" : "#94a3b8",
                  fontSize: 24,
                  fontWeight: 900,
                }}
              >
                {isSelfRealization ? "→ EL PROBLEMA ERA YO" : "Ratio 1 : 8 en contra"}
              </span>
            </div>
          </div>

          {/* Trader Silhouette */}
          <svg
            width="220"
            height="140"
            viewBox="0 0 220 140"
            style={{ position: "absolute", bottom: -15, left: "50%", transform: "translateX(-50%) translateZ(90px)" }}
          >
            <circle cx="110" cy="40" r="26" fill="#334155" stroke="#64748b" strokeWidth="3" />
            <path d="M 55 130 C 55 82, 165 82, 165 130 Z" fill="#1e293b" stroke="#475569" strokeWidth="3" />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};
