import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AnimatedTraderCharacter } from "./AnimatedTraderCharacter";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneAfter25DProps = {
  durationFrames: number;
  unlockLocalFrame: number;
};

export const SceneAfter25D: React.FC<SceneAfter25DProps> = ({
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

  const isChanged = frame >= unlockLocalFrame;
  const cardSpring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
  const growthProgress = interpolate(frame, [12, Math.max(30, durationFrames - 15)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const pillars = [
    { label: "HORARIO GANADOR", detail: "New York 09:30 ✓", delay: 6 },
    { label: "ERROR DETECTADO", detail: "Cero entradas Londres ✓", delay: 20 },
    { label: "CUÁNDO PARAR", detail: "Límite diario 3% ✓", delay: 34 },
  ];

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
            border: "1.5px solid rgba(16, 185, 129, 0.55)",
            backgroundColor: "rgba(16, 185, 129, 0.14)",
            color: ASTRADE_THEME.colors.emeraldLight,
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: "0.08em",
          }}
        >
          DESPUÉS CON ASTRADE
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
          {isChanged ? (
            <>
              No cambió el mercado.{" "}
              <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>Cambié yo.</span>
            </>
          ) : (
            <>
              Datos claros para <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>operar con control</span>
            </>
          )}
        </h2>
      </div>

      <div
        style={{
          position: "absolute",
          top: 440,
          left: 80,
          right: 80,
          height: 790,
          perspective: 1200,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 18,
          transform: `scale(${interpolate(cardSpring, [0, 1], [0.92, 1])}) rotateX(4deg)`,
        }}
      >
        {/* 3 Clarity Cards */}
        <div style={{ display: "flex", gap: 14, width: "100%" }}>
          {pillars.map((item) => {
            const op = interpolate(frame, [item.delay, item.delay + 12], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            return (
              <div
                key={item.label}
                style={{
                  flex: 1,
                  opacity: op,
                  padding: "16px 14px",
                  borderRadius: 18,
                  backgroundColor: "rgba(16, 185, 129, 0.12)",
                  border: `2px solid ${ASTRADE_THEME.colors.emerald}`,
                  textAlign: "center",
                }}
              >
                <div style={{ color: ASTRADE_THEME.colors.emeraldLight, fontSize: 18, fontWeight: 900 }}>
                  {item.label}
                </div>
                <div style={{ color: "#ffffff", fontSize: 16, fontWeight: 700, marginTop: 6 }}>
                  {item.detail}
                </div>
              </div>
            );
          })}
        </div>

        {/* Clean Rising Curve Card */}
        <div
          style={{
            width: "100%",
            height: 310,
            borderRadius: 24,
            backgroundColor: "#0f172a",
            border: `2.5px solid ${isChanged ? ASTRADE_THEME.colors.emerald : "#334155"}`,
            padding: 24,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 25, fontWeight: 800 }}>
              {isChanged ? "Control Total · Ejecución Disciplinada" : "Métricas Reales en Tiempo Real"}
            </span>
            <span style={{ color: ASTRADE_THEME.colors.emeraldLight, fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 26, fontWeight: 900 }}>
              +8.00% 📈
            </span>
          </div>

          <svg width="100%" height="185" viewBox="0 0 760 185">
            <path
              d="M 20 140 L 140 155 L 260 120 L 420 82 L 580 48 L 740 18"
              fill="none"
              stroke={ASTRADE_THEME.colors.emerald}
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray="900"
              strokeDashoffset={900 * (1 - growthProgress)}
            />
          </svg>
        </div>

        {/* Articulated Animated Trader Character (After Mode) */}
        <div style={{ marginTop: -22 }}>
          <AnimatedTraderCharacter mode="after" isHighlight={isChanged} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
