import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneJournalDiscovery25DProps = {
  durationFrames: number;
  switchLocalFrame: number;
};

export const SceneJournalDiscovery25D: React.FC<SceneJournalDiscovery25DProps> = ({
  durationFrames,
  switchLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 15), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isFiltered = frame >= switchLocalFrame;
  const cardSpring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
  const growthProgress = isFiltered
    ? interpolate(frame, [switchLocalFrame, Math.min(durationFrames - 20, switchLocalFrame + 90)], [0, 1], {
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
          top: 250,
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
            textTransform: "uppercase",
          }}
        >
          BITÁCORA PRO ASTRADE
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
          {isFiltered ? (
            <>
              Fuera Londres. <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>Cuentas creciendo.</span>
            </>
          ) : (
            <>
              Descubre qué sesión <span style={{ color: ASTRADE_THEME.colors.rose }}>drena tu cuenta</span>
            </>
          )}
        </h2>
      </div>

      {/* 2.5D Discovery Dashboard */}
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
        {/* Session Comparison Cards */}
        <div style={{ display: "flex", gap: 22 }}>
          <div
            style={{
              flex: 1,
              padding: 24,
              borderRadius: 22,
              backgroundColor: isFiltered ? "rgba(15, 23, 42, 0.7)" : "rgba(244, 63, 94, 0.12)",
              border: `2.5px solid ${isFiltered ? "#334155" : ASTRADE_THEME.colors.rose}`,
              opacity: isFiltered ? 0.55 : 1,
            }}
          >
            <div style={{ color: "#fda4af", fontSize: 22, fontWeight: 800 }}>SESIÓN LONDRES</div>
            <div style={{ color: "#ffffff", fontSize: 46, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 8 }}>
              28% Win
            </div>
            <div style={{ color: "#f87171", fontSize: 20, fontWeight: 700, marginTop: 6 }}>
              {isFiltered ? "DESACTIVADA ✓" : "MAYORÍA DE PÉRDIDAS"}
            </div>
          </div>

          <div
            style={{
              flex: 1,
              padding: 24,
              borderRadius: 22,
              backgroundColor: "rgba(16, 185, 129, 0.12)",
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
            }}
          >
            <div style={{ color: ASTRADE_THEME.colors.emeraldLight, fontSize: 22, fontWeight: 800 }}>SESIÓN NEW YORK</div>
            <div style={{ color: "#ffffff", fontSize: 46, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 8 }}>
              68% Win
            </div>
            <div style={{ color: "#6ee7b7", fontSize: 20, fontWeight: 700, marginTop: 6 }}>
              ALTA RENTABILIDAD
            </div>
          </div>
        </div>

        {/* Rising Equity Curve Card */}
        <div
          style={{
            flex: 1,
            borderRadius: 24,
            backgroundColor: "#0f172a",
            border: `2.5px solid ${isFiltered ? ASTRADE_THEME.colors.emerald : "#334155"}`,
            padding: 28,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 28, fontWeight: 800 }}>
              {isFiltered ? "Cuentas en Crecimiento" : "Registro: Stop Loss · Break Even · Take Profit"}
            </span>
            <span
              style={{
                color: ASTRADE_THEME.colors.emeraldLight,
                fontFamily: ASTRADE_THEME.typography.monoFont,
                fontSize: 28,
                fontWeight: 900,
              }}
            >
              {isFiltered ? "+6.50% 📈" : "Analizando..."}
            </span>
          </div>

          <svg width="100%" height="210" viewBox="0 0 760 210">
            <path
              d="M 20 175 L 150 155 L 280 165 L 420 110 L 580 65 L 740 25"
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
