import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";

export const CyberGridBackground: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const midFrame = Math.floor(durationInFrames / 2);

  const glowScale = interpolate(
    frame,
    [0, midFrame, durationInFrames],
    [0.88, 1.12, 0.94],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  const glowOpacity = interpolate(
    frame,
    [0, 20, midFrame, durationInFrames],
    [0.55, 0.95, 1, 0.8],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  const bracketOpacity = interpolate(frame, [0, 18], [0, 0.45], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const scanProgress = interpolate(frame, [0, durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const scanY = interpolate(
    scanProgress,
    [0, 1],
    [ASTRADE_THEME.video.safeTop, ASTRADE_THEME.video.height - ASTRADE_THEME.video.safeBottom],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
        overflow: "hidden",
      }}
    >
      {/* Subtle 60px Architectural Grid */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundSize: "60px 60px",
          backgroundImage:
            "linear-gradient(to right, rgba(255, 255, 255, 0.035) 1px, transparent 1px), linear-gradient(to bottom, rgba(255, 255, 255, 0.035) 1px, transparent 1px)",
          maskImage:
            "radial-gradient(circle at 50% 47%, rgba(0, 0, 0, 1) 34%, transparent 78%)",
          WebkitMaskImage:
            "radial-gradient(circle at 50% 47%, rgba(0, 0, 0, 1) 34%, transparent 78%)",
          pointerEvents: "none",
        }}
      />

      {/* Deterministic Radial Emerald Ambient Glow (Zero-Blur) */}
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: "46%",
          width: 980,
          height: 980,
          marginLeft: -490,
          marginTop: -490,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(16, 185, 129, 0.24) 0%, rgba(5, 150, 105, 0.09) 42%, rgba(11, 15, 25, 0) 72%)",
          transform: `scale(${glowScale})`,
          opacity: glowOpacity,
          pointerEvents: "none",
        }}
      />

      {/* Crisp Subtle Horizontal Telemetry Scanline */}
      <div
        style={{
          position: "absolute",
          left: 72,
          right: 72,
          top: scanY,
          height: 1,
          background:
            "linear-gradient(90deg, rgba(16,185,129,0) 0%, rgba(16,185,129,0.22) 50%, rgba(16,185,129,0) 100%)",
          opacity: bracketOpacity,
          pointerEvents: "none",
        }}
      />

      {/* Institutional Corner Brackets framing the 4:5 / Reels Safe Zone */}
      <div
        style={{
          position: "absolute",
          top: ASTRADE_THEME.video.safeTop - 24,
          left: 56,
          width: 28,
          height: 28,
          borderTop: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          borderLeft: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          opacity: bracketOpacity,
        }}
      />
      <div
        style={{
          position: "absolute",
          top: ASTRADE_THEME.video.safeTop - 24,
          right: 56,
          width: 28,
          height: 28,
          borderTop: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          borderRight: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          opacity: bracketOpacity,
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: ASTRADE_THEME.video.safeBottom - 24,
          left: 56,
          width: 28,
          height: 28,
          borderBottom: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          borderLeft: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          opacity: bracketOpacity,
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: ASTRADE_THEME.video.safeBottom - 24,
          right: 56,
          width: 28,
          height: 28,
          borderBottom: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          borderRight: `2px solid ${ASTRADE_THEME.colors.emerald}`,
          opacity: bracketOpacity,
        }}
      />
    </AbsoluteFill>
  );
};
