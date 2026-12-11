import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AnimatedTraderCharacter } from "./AnimatedTraderCharacter";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneNewYearDiscipline25DProps = {
  durationFrames: number;
  unlockLocalFrame: number;
};

export const SceneNewYearDiscipline25D: React.FC<SceneNewYearDiscipline25DProps> = ({
  durationFrames,
  unlockLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 12), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isUnlocked = frame >= unlockLocalFrame;
  const cardSpring = spring({
    frame,
    fps,
    config: { damping: 14, mass: 0.65, stiffness: 120 },
  });
  const growthProgress = interpolate(frame, [10, Math.max(25, durationFrames - 15)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      {/* Mobile-First XL Header */}
      <div
        style={{
          position: "absolute",
          top: 280,
          left: 85,
          right: 85,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 12,
        }}
      >
        <div
          style={{
            padding: "8px 24px",
            borderRadius: 999,
            border: "2px solid rgba(16, 185, 129, 0.6)",
            backgroundColor: "rgba(16, 185, 129, 0.16)",
            color: ASTRADE_THEME.colors.emeraldLight,
            fontSize: 24,
            fontWeight: 900,
            letterSpacing: "0.08em",
          }}
        >
          AÑO NUEVO · DISCIPLINA REAL
        </div>
        <h2
          style={{
            margin: 0,
            color: ASTRADE_THEME.colors.textPrimary,
            fontFamily: ASTRADE_THEME.typography.headingFont,
            fontSize: 50,
            fontWeight: 900,
            textAlign: "center",
            lineHeight: 1.12,
          }}
        >
          {isUnlocked ? (
            <>
              Rompe el ciclo y{" "}
              <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>cumple tus metas.</span>
            </>
          ) : (
            <>
              Empieza el año con{" "}
              <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>bitácora y plan diario</span>
            </>
          )}
        </h2>
      </div>

      {/* Stage 2.5D: Strictly 2-Column XL Cards + Growth Monitor + Animated Trader */}
      <div
        style={{
          position: "absolute",
          top: 470,
          left: 80,
          right: 80,
          height: 720,
          perspective: 1200,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 16,
          transform: `scale(${interpolate(cardSpring, [0, 1], [0.92, 1])})`,
        }}
      >
        {/* 2-Column XL Comparison Cards */}
        <div style={{ display: "flex", gap: 18, width: "100%" }}>
          <div
            style={{
              flex: 1,
              padding: "16px 20px",
              borderRadius: 20,
              backgroundColor: "rgba(15, 23, 42, 0.78)",
              border: "2px solid #334155",
              textAlign: "center",
              opacity: 0.75,
            }}
          >
            <div
              style={{
                color: "#94a3b8",
                fontSize: 23,
                fontWeight: 900,
                textDecoration: "line-through",
              }}
            >
              AÑO VIEJO
            </div>
            <div
              style={{
                color: "#cbd5e1",
                fontSize: 27,
                fontWeight: 700,
                textDecoration: "line-through",
                marginTop: 6,
              }}
            >
              Operar por impulso
            </div>
          </div>

          <div
            style={{
              flex: 1,
              padding: "16px 20px",
              borderRadius: 20,
              backgroundColor: "rgba(16, 185, 129, 0.14)",
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              textAlign: "center",
            }}
          >
            <div style={{ color: ASTRADE_THEME.colors.emeraldLight, fontSize: 23, fontWeight: 900 }}>
              AÑO NUEVO ✓
            </div>
            <div style={{ color: "#ffffff", fontSize: 28, fontWeight: 800, marginTop: 6 }}>
              Bitácora diaria
            </div>
          </div>
        </div>

        {/* Central 2.5D Monitor */}
        <div
          style={{
            width: "100%",
            height: 280,
            borderRadius: 24,
            backgroundColor: "#0f172a",
            border: `3px solid ${isUnlocked ? ASTRADE_THEME.colors.emerald : ASTRADE_THEME.colors.cyan}`,
            boxShadow: "0 24px 55px rgba(0, 0, 0, 0.8)",
            padding: "20px 26px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 25, fontWeight: 800 }}>
              Progreso Constante · Metas Claras
            </span>
            <span
              style={{
                color: ASTRADE_THEME.colors.emeraldLight,
                fontFamily: ASTRADE_THEME.typography.monoFont,
                fontSize: 29,
                fontWeight: 900,
              }}
            >
              +14.8% 📈
            </span>
          </div>

          <svg width="100%" height="145" viewBox="0 0 760 145">
            <path
              d="M 20 126 L 160 110 L 300 90 L 450 64 L 600 38 L 740 16"
              fill="none"
              stroke={ASTRADE_THEME.colors.emerald}
              strokeWidth="8"
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeDasharray="920"
              strokeDashoffset={920 * (1 - growthProgress)}
            />
          </svg>

          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#67e8f9", fontSize: 21, fontWeight: 700 }}>
              Sesión New York · Riesgo 1.0%
            </span>
            <span
              style={{
                color: ASTRADE_THEME.colors.emeraldLight,
                backgroundColor: "rgba(16, 185, 129, 0.16)",
                border: "1.5px solid rgba(16, 185, 129, 0.55)",
                borderRadius: 999,
                padding: "4px 14px",
                fontSize: 21,
                fontWeight: 800,
              }}
            >
              {isUnlocked ? "Disciplina diaria activa ✓" : "Plan diario en marcha"}
            </span>
          </div>
        </div>

        {/* Animated Trader Character (After Mode) */}
        <div style={{ marginTop: -22 }}>
          <AnimatedTraderCharacter mode="after" isHighlight={isUnlocked} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
