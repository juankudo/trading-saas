import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneStagnantProblem25DProps = {
  durationFrames: number;
  errorLocalFrame: number;
};

export const SceneStagnantProblem25D: React.FC<SceneStagnantProblem25DProps> = ({
  durationFrames,
  errorLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 15), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const monitorSpring = spring({ frame, fps, config: { damping: 14, mass: 0.7, stiffness: 110 } });
  const rotateY = interpolate(frame, [0, durationFrames], [-7, 5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const isReset = frame >= errorLocalFrame;

  const evalPct = isReset
    ? interpolate(frame, [errorLocalFrame, errorLocalFrame + 25], [4.2, 0.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : interpolate(frame, [20, errorLocalFrame], [0.5, 4.2], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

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
            padding: "8px 20px",
            borderRadius: 999,
            border: "1.5px solid rgba(244, 63, 94, 0.55)",
            backgroundColor: "rgba(244, 63, 94, 0.14)",
            color: "#fda4af",
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: "0.08em",
          }}
        >
          PRESO DE LAS EVALUACIONES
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
          Avanzas un poco y <span style={{ color: ASTRADE_THEME.colors.rose }}>vuelves a cero</span>
        </h2>
      </div>

      {/* 2.5D Monitor + Trader Silhouette */}
      <div
        style={{
          position: "absolute",
          top: 460,
          left: 70,
          right: 70,
          height: 750,
          perspective: 1200,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 850,
            height: 660,
            transform: `scale(${interpolate(monitorSpring, [0, 1], [0.9, 1])}) rotateX(6deg) rotateY(${rotateY}deg)`,
            transformStyle: "preserve-3d",
            position: "relative",
          }}
        >
          {/* Floating invisible rule alerts */}
          <div
            style={{
              position: "absolute",
              top: 20,
              left: 15,
              padding: "14px 18px",
              borderRadius: 16,
              backgroundColor: "#1a1120",
              border: "2px solid #f43f5e",
              color: "#fda4af",
              fontSize: 20,
              fontWeight: 800,
              transform: "translateZ(50px) rotate(-5deg)",
            }}
          >
            ⚠ Límite Diario · Max Drawdown
          </div>

          <div
            style={{
              position: "absolute",
              top: 30,
              right: 15,
              padding: "14px 18px",
              borderRadius: 16,
              backgroundColor: "#1a1120",
              border: "2px solid #f59e0b",
              color: "#fde68a",
              fontSize: 20,
              fontWeight: 800,
              transform: "translateZ(55px) rotate(5deg)",
            }}
          >
            Stop Loss · Break Even · Take Profit
          </div>

          {/* Central Monitor: Loop +4.2% -> Reset 0% */}
          <div
            style={{
              position: "absolute",
              top: 150,
              left: 60,
              right: 60,
              height: 410,
              borderRadius: 24,
              backgroundColor: "#0f172a",
              border: `3px solid ${isReset ? ASTRADE_THEME.colors.rose : "#475569"}`,
              boxShadow: "0 28px 60px rgba(0,0,0,0.82)",
              padding: 28,
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ color: "#f8fafc", fontSize: 26, fontWeight: 800 }}>Evaluación Fase 1 (Meta +8%)</span>
              <span
                style={{
                  color: isReset ? "#fda4af" : "#6ee7b7",
                  backgroundColor: isReset ? "rgba(244,63,94,0.18)" : "rgba(16,185,129,0.16)",
                  padding: "6px 14px",
                  borderRadius: 10,
                  fontFamily: ASTRADE_THEME.typography.monoFont,
                  fontSize: 26,
                  fontWeight: 900,
                }}
              >
                {isReset ? "RESET 0.0%" : `+${evalPct.toFixed(1)}%`}
              </span>
            </div>

            {/* Progress Bar that rises then snaps to 0 */}
            <div style={{ width: "100%", height: 28, borderRadius: 999, backgroundColor: "#1e293b", overflow: "hidden" }}>
              <div
                style={{
                  width: `${Math.min(100, (evalPct / 8.0) * 100)}%`,
                  height: "100%",
                  backgroundColor: isReset ? ASTRADE_THEME.colors.rose : ASTRADE_THEME.colors.emerald,
                }}
              />
            </div>

            <div style={{ display: "flex", justifyContent: "space-between", color: "#94a3b8", fontSize: 22, fontWeight: 700 }}>
              <span>Fase 1 → Reset → Fase 1</span>
              <span style={{ color: "#fda4af" }}>{isReset ? "Regla invisible rota" : "¿En qué estoy fallando?"}</span>
            </div>
          </div>

          {/* Stylized Trader Silhouette */}
          <svg
            width="220"
            height="140"
            viewBox="0 0 220 140"
            style={{ position: "absolute", bottom: -10, left: "50%", transform: "translateX(-50%) translateZ(90px)" }}
          >
            <circle cx="110" cy="40" r="26" fill="#334155" stroke="#64748b" strokeWidth="3" />
            <path d="M 55 130 C 55 82, 165 82, 165 130 Z" fill="#1e293b" stroke="#475569" strokeWidth="3" />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};
