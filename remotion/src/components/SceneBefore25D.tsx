import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AnimatedTraderCharacter } from "./AnimatedTraderCharacter";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneBefore25DProps = {
  durationFrames: number;
  doubtLocalFrame: number;
};

export const SceneBefore25D: React.FC<SceneBefore25DProps> = ({
  durationFrames,
  doubtLocalFrame,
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
  const isDoubt = frame >= doubtLocalFrame;

  const erraticProgress = interpolate(frame, [10, Math.max(30, durationFrames - 20)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const floatA = Math.sin(frame * 0.09) * 5;
  const floatB = Math.cos(frame * 0.08) * 5;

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
          ANTES DE ASTRADE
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
          Operando por <span style={{ color: ASTRADE_THEME.colors.rose }}>intuición y sin registro</span>
        </h2>
      </div>

      {/* 2.5D Monitor + Animated Trader */}
      <div
        style={{
          position: "absolute",
          top: 440,
          left: 70,
          right: 70,
          height: 800,
          perspective: 1200,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 860,
            height: 720,
            transform: `scale(${interpolate(monitorSpring, [0, 1], [0.9, 1])}) rotateX(6deg) rotateY(${rotateY}deg)`,
            transformStyle: "preserve-3d",
            position: "relative",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
          }}
        >
          {/* Floating Chaos Cards */}
          <div
            style={{
              position: "absolute",
              top: 10 + floatA,
              left: 15,
              padding: "12px 18px",
              borderRadius: 16,
              backgroundColor: "#1a1120",
              border: "2px solid #f43f5e",
              color: "#fda4af",
              fontSize: 20,
              fontWeight: 800,
              transform: "translateZ(50px) rotate(-5deg)",
            }}
          >
            SIN ANOTAR NADA
          </div>

          <div
            style={{
              position: "absolute",
              top: 20 + floatB,
              right: 15,
              padding: "12px 18px",
              borderRadius: 16,
              backgroundColor: "#1e1b14",
              border: "2px solid #f59e0b",
              color: "#fde68a",
              fontSize: 20,
              fontWeight: 800,
              transform: "translateZ(55px) rotate(5deg)",
            }}
          >
            ¿EN QUÉ GANO O PIERDO?
          </div>

          {/* Central Monitor */}
          <div
            style={{
              position: "absolute",
              top: 110,
              left: 65,
              right: 65,
              height: 360,
              borderRadius: 24,
              backgroundColor: "#0f172a",
              border: `3px solid ${isDoubt ? ASTRADE_THEME.colors.rose : "#475569"}`,
              boxShadow: "0 28px 60px rgba(0,0,0,0.82)",
              padding: 26,
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span style={{ color: "#f8fafc", fontSize: 25, fontWeight: 800 }}>Sin métricas ni historial</span>
              <span
                style={{
                  color: "#fda4af",
                  backgroundColor: "rgba(244,63,94,0.18)",
                  padding: "6px 14px",
                  borderRadius: 10,
                  fontFamily: ASTRADE_THEME.typography.monoFont,
                  fontSize: 23,
                  fontWeight: 900,
                }}
              >
                ??? %
              </span>
            </div>

            <svg width="100%" height="175" viewBox="0 0 660 175">
              <path
                d="M 20 75 L 120 45 L 220 120 L 330 60 L 450 138 L 560 95 L 640 155"
                fill="none"
                stroke={ASTRADE_THEME.colors.rose}
                strokeWidth="7"
                strokeLinecap="round"
                strokeDasharray="850"
                strokeDashoffset={850 * (1 - erraticProgress)}
              />
            </svg>

            <div style={{ display: "flex", justifyContent: "space-between", color: "#94a3b8", fontSize: 20, fontWeight: 700 }}>
              <span>Horario: Desconocido</span>
              <span style={{ color: "#fda4af" }}>{isDoubt ? "Adivinando cada trade" : "Pura intuición"}</span>
            </div>
          </div>

          {/* Articulated Animated Trader Character */}
          <div style={{ position: "absolute", bottom: 0, left: "50%", transform: "translateX(-50%)" }}>
            <AnimatedTraderCharacter mode="before" isHighlight={isDoubt} />
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
