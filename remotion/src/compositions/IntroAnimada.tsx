import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AsTradeLogoMark } from "../components/AsTradeLogoMark";
import { CyberGridBackground } from "../components/CyberGridBackground";
import { ASTRADE_THEME } from "../theme";

export interface IntroAnimadaProps {
  eyebrow?: string;
  headline?: string;
  subheadline?: string;
}

const PILLARS_SHORT = [
  "Drawdown en Vivo",
  "Lotaje < 2s",
  "Bitácora Analytics",
  "Backtesting Pro",
] as const;

export const IntroAnimada: React.FC<IntroAnimadaProps> = ({
  eyebrow = "SISTEMA CUANTITATIVO DE TRADING",
  headline = "Matemática > Emoción",
  subheadline = "Control institucional para cuentas de fondeo y cuentas reales",
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // Brand lockup entrance
  const brandSpring = spring({
    frame: Math.max(0, frame - 18),
    fps,
    config: { damping: 14, mass: 0.6, stiffness: 120 },
  });

  const brandOpacity = interpolate(frame, [18, 32], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const brandTranslateY = interpolate(brandSpring, [0, 1], [28, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Emerald divider expansion
  const dividerWidth = interpolate(frame, [30, 50], [0, 260], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Eyebrow + headline entrance
  const titleSpring = spring({
    frame: Math.max(0, frame - 36),
    fps,
    config: { damping: 15, mass: 0.55, stiffness: 115 },
  });

  const titleOpacity = interpolate(frame, [36, 52], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const titleTranslateY = interpolate(titleSpring, [0, 1], [32, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Clean fade-out at end of 4s Intro (frames 106..120)
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 14, durationInFrames],
    [1, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  return (
    <AbsoluteFill
      style={{
        fontFamily: ASTRADE_THEME.typography.headingFont,
        color: ASTRADE_THEME.colors.textPrimary,
        opacity: fadeOut,
      }}
    >
      <CyberGridBackground />

      {/* Safe-zone container (1080x1920 -> safe 4:5 center + Reels HUD clear) */}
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
          zIndex: 10,
        }}
      >
        {/* Canonical Animated Logo Tile */}
        <div style={{ marginBottom: 34 }}>
          <AsTradeLogoMark
            size={196}
            delay={4}
            gradientId="astrade_grad_intro"
            showPulseRing
          />
        </div>

        {/* Wordmark + Institutional Badge */}
        <div
          style={{
            opacity: brandOpacity,
            transform: `translateY(${brandTranslateY}px)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            marginBottom: 34,
          }}
        >
          <div
            style={{
              fontSize: 88,
              fontWeight: 900,
              letterSpacing: -2.2,
              lineHeight: 1,
              color: ASTRADE_THEME.colors.textPrimary,
            }}
          >
            As
            <span
              style={{
                color: ASTRADE_THEME.colors.emerald,
                textShadow: "0 0 28px rgba(16, 185, 129, 0.55)",
              }}
            >
              Trade
            </span>
          </div>
          <div
            style={{
              marginTop: 14,
              fontSize: 20,
              fontWeight: 800,
              letterSpacing: 5.5,
              textTransform: "uppercase",
              color: ASTRADE_THEME.colors.emeraldLight,
            }}
          >
            {ASTRADE_THEME.brand.badge}
          </div>
        </div>

        {/* Accent Divider */}
        <div
          style={{
            width: dividerWidth,
            height: 3,
            borderRadius: 999,
            background: `linear-gradient(90deg, ${ASTRADE_THEME.colors.emeraldDark}, ${ASTRADE_THEME.colors.emeraldLight})`,
            boxShadow: "0 0 18px rgba(16, 185, 129, 0.5)",
            marginBottom: 34,
          }}
        />

        {/* Evergreen Hook Card */}
        <div
          style={{
            opacity: titleOpacity,
            transform: `translateY(${titleTranslateY}px)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            maxWidth: 860,
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              padding: "10px 26px",
              borderRadius: 999,
              backgroundColor: "rgba(16, 185, 129, 0.14)",
              border: `1.5px solid ${ASTRADE_THEME.colors.emerald}`,
              color: ASTRADE_THEME.colors.emeraldLight,
              fontSize: 19,
              fontWeight: 800,
              letterSpacing: 2.6,
              textTransform: "uppercase",
              marginBottom: 24,
              boxShadow: "0 0 24px rgba(16, 185, 129, 0.22)",
            }}
          >
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: "50%",
                backgroundColor: ASTRADE_THEME.colors.emeraldLight,
                display: "inline-block",
              }}
            />
            {eyebrow}
          </div>

          <h1
            style={{
              margin: 0,
              fontSize: 64,
              fontWeight: 900,
              lineHeight: 1.15,
              letterSpacing: -1,
              color: ASTRADE_THEME.colors.textPrimary,
              marginBottom: 18,
            }}
          >
            {headline}
          </h1>

          <p
            style={{
              margin: 0,
              fontSize: 30,
              fontWeight: 600,
              lineHeight: 1.38,
              color: ASTRADE_THEME.colors.textSecondary,
              maxWidth: 760,
            }}
          >
            {subheadline}
          </p>
        </div>

        {/* 4-Pillar Telemetry Strip */}
        <div
          style={{
            marginTop: 42,
            display: "flex",
            flexWrap: "wrap",
            justifyContent: "center",
            gap: 14,
            maxWidth: 860,
          }}
        >
          {PILLARS_SHORT.map((pillar, idx) => {
            const pDelay = 58 + idx * 5;
            const pSpring = spring({
              frame: Math.max(0, frame - pDelay),
              fps,
              config: { damping: 14, mass: 0.5, stiffness: 140 },
            });
            const pOpacity = interpolate(frame, [pDelay, pDelay + 10], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const pScale = interpolate(pSpring, [0, 1], [0.85, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });

            return (
              <div
                key={pillar}
                style={{
                  opacity: pOpacity,
                  transform: `scale(${pScale})`,
                  padding: "10px 18px",
                  borderRadius: 12,
                  backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                  border: `1px solid ${ASTRADE_THEME.colors.borderAccent}`,
                  color: ASTRADE_THEME.colors.textPrimary,
                  fontSize: 20,
                  fontWeight: 700,
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                }}
              >
                <span
                  style={{
                    width: 8,
                    height: 8,
                    borderRadius: "50%",
                    backgroundColor: ASTRADE_THEME.colors.emerald,
                    display: "inline-block",
                  }}
                />
                {pillar}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
