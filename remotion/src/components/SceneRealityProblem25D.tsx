import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AnimatedTraderCharacter } from "./AnimatedTraderCharacter";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneRealityProblem25DProps = {
  durationFrames: number;
  errorLocalFrame: number;
};

export const SceneRealityProblem25D: React.FC<SceneRealityProblem25DProps> = ({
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
  const isSwinging = frame >= errorLocalFrame;

  const sawtoothProgress = interpolate(frame, [10, Math.max(30, durationFrames - 20)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      {/* Mobile-First XL Header (Safe for 9:16 Reels + 4:5 IG Grid) */}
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
            border: "2px solid rgba(244, 63, 94, 0.65)",
            backgroundColor: "rgba(244, 63, 94, 0.16)",
            color: "#fda4af",
            fontSize: 25,
            fontWeight: 900,
            letterSpacing: "0.08em",
          }}
        >
          TRADER ESTANCADO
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
          No te falta estrategia.{" "}
          <span style={{ color: ASTRADE_THEME.colors.rose }}>Te falta verte.</span>
        </h2>
      </div>

      {/* XL 2-Column Stage + Animated Trader */}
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
          transform: `scale(${interpolate(monitorSpring, [0, 1], [0.92, 1])})`,
        }}
      >
        {/* 2 Wide XL Cards (Readable on Small Phones) */}
        <div style={{ display: "flex", gap: 18, width: "100%" }}>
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
              DÍA 1 · EUFORIA
            </div>
            <div style={{ color: "#ffffff", fontSize: 38, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 4 }}>
              +$320
            </div>
          </div>

          <div
            style={{
              flex: 1,
              padding: "18px 20px",
              borderRadius: 20,
              backgroundColor: "rgba(244, 63, 94, 0.14)",
              border: `2.5px solid ${ASTRADE_THEME.colors.rose}`,
              textAlign: "center",
            }}
          >
            <div style={{ color: "#fda4af", fontSize: 23, fontWeight: 900 }}>
              DÍA 2 · SIN FRENO
            </div>
            <div style={{ color: "#ffffff", fontSize: 38, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 4 }}>
              -$340
            </div>
          </div>
        </div>

        {/* Sawtooth Rollercoaster Monitor */}
        <div
          style={{
            width: "100%",
            height: 295,
            borderRadius: 24,
            backgroundColor: "#0f172a",
            border: `3px solid ${isSwinging ? ASTRADE_THEME.colors.rose : "#475569"}`,
            boxShadow: "0 24px 55px rgba(0,0,0,0.8)",
            padding: "22px 26px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 28, fontWeight: 800 }}>
              Ganas un día, pierdes todo al otro
            </span>
            <span style={{ color: "#fda4af", fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 28, fontWeight: 900 }}>
              0.0%
            </span>
          </div>

          <svg width="100%" height="175" viewBox="0 0 760 175">
            <path
              d="M 20 120 L 145 35 L 270 148 L 410 38 L 545 152 L 660 65 L 740 145"
              fill="none"
              stroke={ASTRADE_THEME.colors.rose}
              strokeWidth="9"
              strokeLinecap="round"
              strokeDasharray="1100"
              strokeDashoffset={1100 * (1 - sawtoothProgress)}
            />
          </svg>
        </div>

        {/* Animated Trader */}
        <div style={{ marginTop: -24 }}>
          <AnimatedTraderCharacter mode="before" isHighlight={isSwinging} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
