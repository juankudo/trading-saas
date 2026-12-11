import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneJournalProblem25DProps = {
  durationFrames: number;
  errorLocalFrame: number;
};

export const SceneJournalProblem25D: React.FC<SceneJournalProblem25DProps> = ({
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
  const rotateY = interpolate(frame, [0, durationFrames], [-8, 4], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const isCritical = frame >= errorLocalFrame;

  const dropProgress = interpolate(frame, [30, Math.max(60, durationFrames - 40)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const floatA = Math.sin(frame * 0.08) * 6;
  const floatB = Math.cos(frame * 0.07) * 6;

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      {/* Top Header */}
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
            border: "1.5px solid rgba(244, 63, 94, 0.55)",
            backgroundColor: "rgba(244, 63, 94, 0.14)",
            color: "#fda4af",
            fontSize: 24,
            fontWeight: 800,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
          }}
        >
          OPERANDO A CIEGAS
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
          Sin registro claro, <span style={{ color: ASTRADE_THEME.colors.rose }}>no hay rentabilidad</span>
        </h2>
      </div>

      {/* 2.5D Stage: Trader at PC + Chaos Notes (Excel / Paper / OneNote) */}
      <div
        style={{
          position: "absolute",
          top: 460,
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
            height: 680,
            transform: `scale(${interpolate(monitorSpring, [0, 1], [0.9, 1])}) rotateX(6deg) rotateY(${rotateY}deg)`,
            transformStyle: "preserve-3d",
            position: "relative",
          }}
        >
          {/* Floating Chaos Card 1: Excel */}
          <div
            style={{
              position: "absolute",
              top: 20 + floatA,
              left: 10,
              width: 280,
              padding: 16,
              borderRadius: 16,
              backgroundColor: "#141b2d",
              border: "2px solid #22c55e",
              boxShadow: "0 18px 36px rgba(0,0,0,0.65)",
              transform: "translateZ(50px) rotate(-6deg)",
            }}
          >
            <div style={{ color: "#4ade80", fontSize: 20, fontWeight: 800, marginBottom: 8 }}>Excel_Trades_Final2.xlsx</div>
            <div style={{ color: "#f87171", fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 18 }}>
              #REF! · Stop Loss ???
            </div>
            <div style={{ color: "#94a3b8", fontSize: 16, marginTop: 4 }}>Celdas rotas · Sin sesión</div>
          </div>

          {/* Floating Chaos Card 2: Paper / OneNote */}
          <div
            style={{
              position: "absolute",
              top: 30 + floatB,
              right: 10,
              width: 290,
              padding: 16,
              borderRadius: 16,
              backgroundColor: "#1e1b2e",
              border: "2px solid #a855f7",
              boxShadow: "0 18px 36px rgba(0,0,0,0.65)",
              transform: "translateZ(60px) rotate(6deg)",
            }}
          >
            <div style={{ color: "#c084fc", fontSize: 20, fontWeight: 800, marginBottom: 8 }}>Papel &amp; OneNote</div>
            <div style={{ color: "#e2e8f0", fontSize: 17, textDecoration: "line-through" }}>
              Break Even? Take Profit?
            </div>
            <div style={{ color: "#fda4af", fontSize: 16, marginTop: 4 }}>Notas sueltas sin métricas</div>
          </div>

          {/* Central 2.5D Monitor: Falling Equity Curve */}
          <div
            style={{
              position: "absolute",
              top: 170,
              left: 70,
              right: 70,
              height: 410,
              borderRadius: 24,
              backgroundColor: "#0f172a",
              border: `3px solid ${isCritical ? ASTRADE_THEME.colors.rose : "#475569"}`,
              boxShadow: "0 28px 60px rgba(0,0,0,0.8)",
              padding: 26,
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ color: "#f8fafc", fontSize: 26, fontWeight: 800 }}>Cuentas en Caída</span>
              <span
                style={{
                  color: "#fda4af",
                  backgroundColor: "rgba(244,63,94,0.18)",
                  padding: "6px 14px",
                  borderRadius: 10,
                  fontFamily: ASTRADE_THEME.typography.monoFont,
                  fontSize: 24,
                  fontWeight: 800,
                }}
              >
                -11.4% 📉
              </span>
            </div>

            {/* Falling SVG Curve */}
            <svg width="100%" height="190" viewBox="0 0 660 190">
              <path
                d="M 20 30 L 140 55 L 260 45 L 390 110 L 520 135 L 640 170"
                fill="none"
                stroke="#f43f5e"
                strokeWidth="7"
                strokeLinecap="round"
                strokeDasharray="800"
                strokeDashoffset={800 * (1 - dropProgress)}
              />
            </svg>

            <div style={{ display: "flex", justifyContent: "space-between", color: "#94a3b8", fontSize: 22, fontWeight: 700 }}>
              <span>$25K → $22.1K</span>
              <span>$50K → $44.3K</span>
              <span style={{ color: "#fda4af" }}>¿Por qué pierdo?</span>
            </div>
          </div>

          {/* Stylized Trader Silhouette at Desk */}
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
