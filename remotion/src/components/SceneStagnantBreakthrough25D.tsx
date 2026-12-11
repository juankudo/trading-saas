import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneStagnantBreakthrough25DProps = {
  durationFrames: number;
  unlockLocalFrame: number;
};

export const SceneStagnantBreakthrough25D: React.FC<SceneStagnantBreakthrough25DProps> = ({
  durationFrames,
  unlockLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 15), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isUnlocked = frame >= unlockLocalFrame;
  const cardSpring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
  const growthProgress = isUnlocked
    ? interpolate(frame, [unlockLocalFrame, Math.min(durationFrames - 20, unlockLocalFrame + 90)], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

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
          SISTEMA ANTI-QUIEBRE ASTRADE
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
          {isUnlocked ? (
            <>
              Reglas bajo control. <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>Escala sin miedo.</span>
            </>
          ) : (
            <>
              Alertas en vivo y <span style={{ color: ASTRADE_THEME.colors.cyan }}>Backtesting Pro</span>
            </>
          )}
        </h2>
      </div>

      <div
        style={{
          position: "absolute",
          top: 470,
          left: 90,
          right: 90,
          height: 750,
          perspective: 1200,
          display: "flex",
          flexDirection: "column",
          gap: 24,
          transform: `scale(${interpolate(cardSpring, [0, 1], [0.92, 1])}) rotateX(4deg)`,
        }}
      >
        <div style={{ display: "flex", gap: 20 }}>
          <div
            style={{
              flex: 1,
              padding: 22,
              borderRadius: 20,
              backgroundColor: "rgba(16, 185, 129, 0.12)",
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
            }}
          >
            <div style={{ color: ASTRADE_THEME.colors.emeraldLight, fontSize: 20, fontWeight: 800 }}>DAILY DRAWDOWN</div>
            <div style={{ color: "#ffffff", fontSize: 42, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 6 }}>
              0.5% / 5% ✓
            </div>
          </div>
          <div
            style={{
              flex: 1,
              padding: 22,
              borderRadius: 20,
              backgroundColor: "rgba(6, 182, 212, 0.12)",
              border: `2.5px solid ${ASTRADE_THEME.colors.cyan}`,
            }}
          >
            <div style={{ color: "#67e8f9", fontSize: 20, fontWeight: 800 }}>CONSISTENCIA</div>
            <div style={{ color: "#ffffff", fontSize: 42, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 6 }}>
              15% / 30% ✓
            </div>
          </div>
        </div>

        <div
          style={{
            flex: 1,
            borderRadius: 24,
            backgroundColor: "#0f172a",
            border: `2.5px solid ${isUnlocked ? ASTRADE_THEME.colors.emerald : "#334155"}`,
            padding: 28,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 26, fontWeight: 800 }}>
              {isUnlocked ? "Evaluación Superada · Cuenta Fondeada" : "Validación en Backtesting Pro"}
            </span>
            <span style={{ color: ASTRADE_THEME.colors.emeraldLight, fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 28, fontWeight: 900 }}>
              {isUnlocked ? "+8.50% 🏆" : "Simulando..."}
            </span>
          </div>

          <svg width="100%" height="210" viewBox="0 0 760 210">
            <path
              d="M 20 175 L 150 150 L 290 130 L 440 90 L 590 50 L 740 20"
              fill="none"
              stroke={ASTRADE_THEME.colors.emerald}
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray="900"
              strokeDashoffset={900 * (1 - growthProgress)}
            />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};
