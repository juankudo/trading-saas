import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AsTradeLogoMark } from "./AsTradeLogoMark";
import { CyberGridBackground } from "./CyberGridBackground";

export interface OutroPainCompactProps {
  headline?: string;
  ctaLabel?: string;
  brandUrl?: string;
  offerText?: string;
}

export const OutroPainCompact: React.FC<OutroPainCompactProps> = ({
  headline = "Si estás estancado, prueba AsTrade.",
  ctaLabel = "LINK EN BIO",
  brandUrl = ASTRADE_THEME.brand.url,
  offerText = ASTRADE_THEME.brand.evergreenOffer,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const lockupSpring = spring({ frame: Math.max(0, frame - 2), fps, config: { damping: 14, mass: 0.6, stiffness: 130 } });
  const ctaSpring = spring({ frame: Math.max(0, frame - 18), fps, config: { damping: 12, mass: 0.55, stiffness: 140 } });

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [durationInFrames - 12, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        fontFamily: ASTRADE_THEME.typography.headingFont,
        color: ASTRADE_THEME.colors.textPrimary,
        opacity: entryOpacity * fadeOut,
      }}
    >
      <CyberGridBackground />

      <AbsoluteFill
        style={{
          paddingTop: ASTRADE_THEME.video.safeTop,
          paddingBottom: ASTRADE_THEME.video.safeBottom,
          paddingLeft: ASTRADE_THEME.video.safeSides,
          paddingRight: ASTRADE_THEME.video.safeSides,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          gap: 32,
          zIndex: 10,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 24,
            transform: `scale(${interpolate(lockupSpring, [0, 1], [0.85, 1])})`,
          }}
        >
          <AsTradeLogoMark size={120} delay={2} gradientId="astrade_grad_pain_outro" showPulseRing />
          <div style={{ textAlign: "left" }}>
            <div style={{ fontSize: 64, fontWeight: 900, letterSpacing: -1.8, lineHeight: 1 }}>
              As<span style={{ color: ASTRADE_THEME.colors.emerald }}>Trade</span>
            </div>
            <div
              style={{
                marginTop: 8,
                fontSize: 16,
                fontWeight: 800,
                letterSpacing: 4,
                color: ASTRADE_THEME.colors.emeraldLight,
              }}
            >
              {ASTRADE_THEME.brand.badge}
            </div>
          </div>
        </div>

        <h2 style={{ margin: 0, fontSize: 52, fontWeight: 900, lineHeight: 1.15, maxWidth: 860 }}>
          {headline}
        </h2>

        <div
          style={{
            transform: `scale(${interpolate(ctaSpring, [0, 1], [0.85, 1])})`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 16,
            padding: "26px 50px",
            borderRadius: 24,
            backgroundColor: ASTRADE_THEME.colors.backgroundBase,
            border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
            boxShadow: "0 20px 55px rgba(0, 0, 0, 0.85), 0 0 36px rgba(16, 185, 129, 0.42)",
          }}
        >
          <div style={{ fontSize: 28, fontWeight: 900, letterSpacing: 2.5, color: ASTRADE_THEME.colors.emeraldLight }}>
            {ctaLabel}
          </div>
          <div style={{ fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 44, fontWeight: 800 }}>
            {brandUrl}
          </div>
        </div>

        <div
          style={{
            padding: "12px 32px",
            borderRadius: 999,
            backgroundColor: "rgba(16, 185, 129, 0.16)",
            border: `1.5px solid ${ASTRADE_THEME.colors.emeraldLight}`,
            color: ASTRADE_THEME.colors.emeraldLight,
            fontSize: 24,
            fontWeight: 900,
            letterSpacing: 2.2,
          }}
        >
          {offerText}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
