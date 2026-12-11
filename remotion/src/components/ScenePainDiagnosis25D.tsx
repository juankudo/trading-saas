import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type ScenePainDiagnosis25DProps = {
  durationFrames: number;
  unlockLocalFrame: number;
};

export const ScenePainDiagnosis25D: React.FC<ScenePainDiagnosis25DProps> = ({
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

  const isPlanActive = frame >= unlockLocalFrame;
  const cardSpring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
  const growthProgress = isPlanActive
    ? interpolate(frame, [unlockLocalFrame, Math.min(durationFrames - 15, unlockLocalFrame + 75)], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;

  const leaks = [
    { label: "MISMO HORARIO", detail: "15:30 – 16:15 · 18% Win", delay: 8 },
    { label: "POR VENGANZA", detail: "Re-entradas tras SL", delay: 24 },
    { label: "SIN PLAN", detail: "Sin límite diario", delay: 40 },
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
          DIAGNÓSTICO ASTRADE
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
          {isPlanActive ? (
            <>
              Ahora opero <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>2 veces/día, con plan</span>
            </>
          ) : (
            <>
              Vi exactamente <span style={{ color: ASTRADE_THEME.colors.rose }}>dónde perdía</span>
            </>
          )}
        </h2>
      </div>

      <div
        style={{
          position: "absolute",
          top: 465,
          left: 90,
          right: 90,
          height: 750,
          perspective: 1200,
          display: "flex",
          flexDirection: "column",
          gap: 22,
          transform: `scale(${interpolate(cardSpring, [0, 1], [0.92, 1])}) rotateX(4deg)`,
        }}
      >
        {/* 3 Leak Detection Cards */}
        <div style={{ display: "flex", gap: 16 }}>
          {leaks.map((item) => {
            const op = interpolate(frame, [item.delay, item.delay + 12], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            return (
              <div
                key={item.label}
                style={{
                  flex: 1,
                  opacity: isPlanActive ? 0.55 : op,
                  padding: "18px 16px",
                  borderRadius: 18,
                  backgroundColor: isPlanActive ? "rgba(15, 23, 42, 0.7)" : "rgba(244, 63, 94, 0.12)",
                  border: `2px solid ${isPlanActive ? "#334155" : ASTRADE_THEME.colors.rose}`,
                  textAlign: "center",
                }}
              >
                <div style={{ color: isPlanActive ? "#94a3b8" : "#fda4af", fontSize: 19, fontWeight: 900 }}>
                  {item.label}
                </div>
                <div style={{ color: "#e2e8f0", fontSize: 16, fontWeight: 600, marginTop: 6 }}>
                  {isPlanActive ? "CORREGIDO ✓" : item.detail}
                </div>
              </div>
            );
          })}
        </div>

        {/* Plan Switch + Rising Curve Card */}
        <div
          style={{
            flex: 1,
            borderRadius: 24,
            backgroundColor: "#0f172a",
            border: `2.5px solid ${isPlanActive ? ASTRADE_THEME.colors.emerald : "#334155"}`,
            padding: 28,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 26, fontWeight: 800 }}>
              {isPlanActive ? "Plan Activo: Máx. 2 Trades / Día" : "Patrón Detectado en Bitácora"}
            </span>
            <span
              style={{
                color: ASTRADE_THEME.colors.emeraldLight,
                fontFamily: ASTRADE_THEME.typography.monoFont,
                fontSize: 28,
                fontWeight: 900,
              }}
            >
              {isPlanActive ? "+21.0% 📈" : "Analizando..."}
            </span>
          </div>

          <svg width="100%" height="210" viewBox="0 0 760 210">
            <path
              d="M 20 135 L 140 165 L 260 155 L 400 105 L 560 58 L 740 20"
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
