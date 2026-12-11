import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AnimatedTraderCharacter } from "./AnimatedTraderCharacter";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneNewYearOldCycle25DProps = {
  durationFrames: number;
  errorLocalFrame: number;
};

export const SceneNewYearOldCycle25D: React.FC<SceneNewYearOldCycle25DProps> = ({
  durationFrames,
  errorLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 8], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 12), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const monitorSpring = spring({
    frame,
    fps,
    config: { damping: 14, mass: 0.7, stiffness: 115 },
  });
  const isError = frame >= errorLocalFrame;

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
            border: "2px solid rgba(244, 63, 94, 0.65)",
            backgroundColor: "rgba(244, 63, 94, 0.16)",
            color: "#fda4af",
            fontSize: 24,
            fontWeight: 900,
            letterSpacing: "0.08em",
          }}
        >
          AÑO VIEJO · MISMO CICLO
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
          Dejas otro año atrás...{" "}
          <span style={{ color: ASTRADE_THEME.colors.rose }}>¿y el mismo ciclo?</span>
        </h2>
      </div>

      {/* Stage 2.5D: Strictly 2-Column XL Cards + Sawtooth Monitor + Animated Trader */}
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
          transform: `scale(${interpolate(monitorSpring, [0, 1], [0.92, 1])})`,
        }}
      >
        {/* 2 Wide XL Cards */}
        <div style={{ display: "flex", gap: 18, width: "100%" }}>
          <div
            style={{
              flex: 1,
              padding: "16px 20px",
              borderRadius: 20,
              backgroundColor: "rgba(245, 158, 11, 0.14)",
              border: `2.5px solid ${ASTRADE_THEME.colors.amber}`,
              textAlign: "center",
            }}
          >
            <div style={{ color: "#fde68a", fontSize: 23, fontWeight: 900 }}>
              ENERO · EUFORIA
            </div>
            <div
              style={{
                color: "#ffffff",
                fontSize: 34,
                fontWeight: 900,
                fontFamily: ASTRADE_THEME.typography.headingFont,
                marginTop: 4,
              }}
            >
              Sin registro
            </div>
          </div>

          <div
            style={{
              flex: 1,
              padding: "16px 20px",
              borderRadius: 20,
              backgroundColor: "rgba(244, 63, 94, 0.14)",
              border: `2.5px solid ${ASTRADE_THEME.colors.rose}`,
              textAlign: "center",
            }}
          >
            <div style={{ color: "#fda4af", fontSize: 23, fontWeight: 900 }}>
              OTRO REINICIO
            </div>
            <div
              style={{
                color: "#ffffff",
                fontSize: 34,
                fontWeight: 900,
                fontFamily: ASTRADE_THEME.typography.monoFont,
                marginTop: 4,
              }}
            >
              -$340 / Ciclo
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
            border: `3px solid ${isError ? ASTRADE_THEME.colors.rose : "#475569"}`,
            boxShadow: "0 24px 55px rgba(0, 0, 0, 0.8)",
            padding: "20px 26px",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#f8fafc", fontSize: 26, fontWeight: 800 }}>
              Ciclo Repetido · Sin Bitácora
            </span>
            <span
              style={{
                color: "#fda4af",
                backgroundColor: "rgba(244, 63, 94, 0.18)",
                border: "1.5px solid rgba(244, 63, 94, 0.55)",
                borderRadius: 10,
                padding: "5px 14px",
                fontFamily: ASTRADE_THEME.typography.monoFont,
                fontSize: 22,
                fontWeight: 900,
              }}
            >
              0% AVANCE
            </span>
          </div>

          <svg width="100%" height="145" viewBox="0 0 760 145">
            <path
              d="M 20 112 L 140 30 L 260 120 L 390 28 L 515 124 L 635 42 L 740 118"
              fill="none"
              stroke={ASTRADE_THEME.colors.rose}
              strokeWidth="8"
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeDasharray="1080"
              strokeDashoffset={1080 * (1 - sawtoothProgress)}
            />
          </svg>

          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span style={{ color: "#94a3b8", fontSize: 21, fontWeight: 700 }}>
              Sin plan diario ni control
            </span>
            <span
              style={{
                color: isError ? "#fda4af" : "#fde68a",
                backgroundColor: isError ? "rgba(244, 63, 94, 0.22)" : "rgba(245, 158, 11, 0.14)",
                border: `1.5px solid ${isError ? "rgba(244, 63, 94, 0.65)" : "rgba(245, 158, 11, 0.45)"}`,
                borderRadius: 999,
                padding: "4px 14px",
                fontSize: 21,
                fontWeight: 800,
              }}
            >
              {isError ? "Mismos errores sin ver" : "Euforia → Frustración"}
            </span>
          </div>
        </div>

        {/* Animated Trader Character (Before Mode) */}
        <div style={{ marginTop: -22 }}>
          <AnimatedTraderCharacter mode="before" isHighlight={isError} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
