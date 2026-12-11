import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AnimatedTraderCharacter } from "./AnimatedTraderCharacter";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneRealityTruth25DProps = {
  durationFrames: number;
  unlockLocalFrame: number;
};

export const SceneRealityTruth25D: React.FC<SceneRealityTruth25DProps> = ({
  durationFrames,
  unlockLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 12), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isTransformed = frame >= unlockLocalFrame;
  const cardSpring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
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
          top: 265,
          left: 85,
          right: 85,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 14,
        }}
      >
        <div
          style={{
            padding: "9px 24px",
            borderRadius: 999,
            border: "2px solid rgba(16, 185, 129, 0.6)",
            backgroundColor: "rgba(16, 185, 129, 0.16)",
            color: ASTRADE_THEME.colors.emeraldLight,
            fontSize: 25,
            fontWeight: 900,
            letterSpacing: "0.08em",
          }}
        >
          TU REALIDAD EN DATOS
        </div>
        <h2
          style={{
            margin: 0,
            color: ASTRADE_THEME.colors.textPrimary,
            fontFamily: ASTRADE_THEME.typography.headingFont,
            fontSize: 52,
            fontWeight: 900,
            textAlign: "center",
            lineHeight: 1.12,
          }}
        >
          {isTransformed ? (
            <>
              Cuando ves tu realidad,{" "}
              <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>cambias.</span>
            </>
          ) : (
            <>
              AsTrade no te da señales.{" "}
              <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>Te muestra tu verdad.</span>
            </>
          )}
        </h2>
      </div>

      {/* XL 2-Column Comparison + Rising Curve + Trader */}
      <div
        style={{
          position: "absolute",
          top: 465,
          left: 80,
          right: 80,
          height: 730,
          perspective: 1200,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 18,
          transform: `scale(${interpolate(cardSpring, [0, 1], [0.92, 1])})`,
        }}
      >
        <div style={{ display: "flex", gap: 18, width: "100%" }}>
          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 20,
              backgroundColor: "rgba(15, 23, 42, 0.75)",
              border: "2px solid #334155",
              textAlign: "center",
              opacity: 0.75,
            }}
          >
            <div style={{ color: "#94a3b8", fontSize: 23, fontWeight: 900, textDecoration: "line-through" }}>
              SIN SEÑALES
            </div>
            <div style={{ color: "#cbd5e1", fontSize: 26, fontWeight: 700, marginTop: 6 }}>
              Cero atajos mágicos
            </div>
          </div>

          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 20,
              backgroundColor: "rgba(16, 185, 129, 0.14)",
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              textAlign: "center",
            }}
          >
            <div style={{ color: ASTRADE_THEME.colors.emeraldLight, fontSize: 23, fontWeight: 900 }}>
              TUS DATOS REALES ✓
            </div>
            <div style={{ color: "#ffffff", fontSize: 26, fontWeight: 800, marginTop: 6 }}>
              Espejo de tu operativa
            </div>
          </div>
        </div>

        <div
          style={{
            width: "100%",
            height: 295,
            borderRadius: 24,
            backgroundColor: "#0f172a",
            border: `3px solid ${ASTRADE_THEME.colors.emerald}`,
            boxShadow: "0 24px 55px rgba(0,0,0,0.8)",
            padding: "22px 26px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 28, fontWeight: 800 }}>
              {isTransformed ? "Cambio Real · Curva Estable" : "Métricas Claras en Vivo"}
            </span>
            <span style={{ color: ASTRADE_THEME.colors.emeraldLight, fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 30, fontWeight: 900 }}>
              +9.6% 📈
            </span>
          </div>

          <svg width="100%" height="175" viewBox="0 0 760 175">
            <path
              d="M 20 140 L 160 125 L 300 105 L 450 75 L 600 45 L 740 18"
              fill="none"
              stroke={ASTRADE_THEME.colors.emerald}
              strokeWidth="9"
              strokeLinecap="round"
              strokeDasharray="950"
              strokeDashoffset={950 * (1 - growthProgress)}
            />
          </svg>
        </div>

        <div style={{ marginTop: -24 }}>
          <AnimatedTraderCharacter mode="after" isHighlight={isTransformed} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
