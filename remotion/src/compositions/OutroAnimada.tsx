import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AsTradeLogoMark } from "../components/AsTradeLogoMark";
import { CyberGridBackground } from "../components/CyberGridBackground";
import { ASTRADE_THEME } from "../theme";

export interface OutroAnimadaProps {
  brandUrl?: string;
  headline?: string;
  subheadline?: string;
  offerText?: string;
  offerNote?: string;
}

const FOUR_PILLARS = [
  { code: "01", title: "Drawdown en Vivo", detail: "Límites y alerta anti-quiebre" },
  { code: "02", title: "Lotaje < 2s", detail: "Presets y tasas FX en vivo" },
  { code: "03", title: "Bitácora Analytics", detail: "Win Rate, Equity y fugas" },
  { code: "04", title: "Backtesting Pro", detail: "Reglas y Profit Split" },
] as const;

export const OutroAnimada: React.FC<OutroAnimadaProps> = ({
  brandUrl = ASTRADE_THEME.brand.url,
  headline = "Deja de operar a ciegas.",
  subheadline = "Domina la matemática de tu trading en cuentas de fondeo y reales",
  offerText = ASTRADE_THEME.brand.evergreenOffer,
  offerNote = "Cancela en 1 clic · Acceso completo Pro",
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // Brand lockup entrance
  const lockupSpring = spring({
    frame: Math.max(0, frame - 4),
    fps,
    config: { damping: 14, mass: 0.6, stiffness: 125 },
  });

  const lockupScale = interpolate(lockupSpring, [0, 1], [0.85, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const lockupOpacity = interpolate(frame, [4, 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Headline entrance
  const headSpring = spring({
    frame: Math.max(0, frame - 20),
    fps,
    config: { damping: 15, mass: 0.6, stiffness: 115 },
  });

  const headOpacity = interpolate(frame, [20, 36], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const headTranslateY = interpolate(headSpring, [0, 1], [26, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // CTA Box entrance & subtle border glow pulse
  const ctaSpring = spring({
    frame: Math.max(0, frame - 70),
    fps,
    config: { damping: 12, mass: 0.55, stiffness: 135 },
  });

  const ctaScale = interpolate(ctaSpring, [0, 1], [0.82, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const ctaOpacity = interpolate(frame, [70, 86], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const ctaGlow = interpolate(frame, [75, 115, 155], [22, 54, 30], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Evergreen Offer Badge entrance
  const offerOpacity = interpolate(frame, [92, 110], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const offerTranslateY = interpolate(frame, [92, 112], [18, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Clean fade-out (frames 166..180)
  const fadeOut = interpolate(
    frame,
    [durationInFrames - 14, durationInFrames],
    [1, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  // Split brandUrl nicely if matching astradehub.com
  const isDefaultUrl = brandUrl.toLowerCase() === "astradehub.com";

  return (
    <AbsoluteFill
      style={{
        fontFamily: ASTRADE_THEME.typography.headingFont,
        color: ASTRADE_THEME.colors.textPrimary,
        opacity: fadeOut,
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
          zIndex: 10,
        }}
      >
        {/* Horizontal Lockup: Canonical Logo + AsTrade Wordmark */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 26,
            marginBottom: 34,
            opacity: lockupOpacity,
            transform: `scale(${lockupScale})`,
          }}
        >
          <AsTradeLogoMark
            size={128}
            delay={4}
            gradientId="astrade_grad_outro"
            showPulseRing
          />
          <div style={{ textAlign: "left" }}>
            <div
              style={{
                fontSize: 64,
                fontWeight: 900,
                letterSpacing: -1.8,
                lineHeight: 1,
                color: ASTRADE_THEME.colors.textPrimary,
              }}
            >
              As
              <span
                style={{
                  color: ASTRADE_THEME.colors.emerald,
                  textShadow: "0 0 24px rgba(16, 185, 129, 0.55)",
                }}
              >
                Trade
              </span>
            </div>
            <div
              style={{
                marginTop: 8,
                fontSize: 16,
                fontWeight: 800,
                letterSpacing: 4,
                textTransform: "uppercase",
                color: ASTRADE_THEME.colors.emeraldLight,
              }}
            >
              {ASTRADE_THEME.brand.badge}
            </div>
          </div>
        </div>

        {/* Decisive Evergreen Headline */}
        <div
          style={{
            opacity: headOpacity,
            transform: `translateY(${headTranslateY}px)`,
            marginBottom: 30,
            maxWidth: 860,
          }}
        >
          <h2
            style={{
              margin: 0,
              fontSize: 54,
              fontWeight: 900,
              lineHeight: 1.15,
              letterSpacing: -0.8,
              color: ASTRADE_THEME.colors.textPrimary,
              marginBottom: 12,
            }}
          >
            {headline}
          </h2>
          <p
            style={{
              margin: 0,
              fontSize: 27,
              fontWeight: 500,
              lineHeight: 1.35,
              color: ASTRADE_THEME.colors.textSecondary,
            }}
          >
            {subheadline}
          </p>
        </div>

        {/* 4-Pillar Summary Grid (2x2) */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 16,
            width: "100%",
            maxWidth: 860,
            marginBottom: 38,
          }}
        >
          {FOUR_PILLARS.map((item, idx) => {
            const pDelay = 38 + idx * 7;
            const pSpring = spring({
              frame: Math.max(0, frame - pDelay),
              fps,
              config: { damping: 14, mass: 0.5, stiffness: 135 },
            });
            const pOpacity = interpolate(frame, [pDelay, pDelay + 12], [0, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const pScale = interpolate(pSpring, [0, 1], [0.88, 1], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });

            return (
              <div
                key={item.code}
                style={{
                  opacity: pOpacity,
                  transform: `scale(${pScale})`,
                  backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                  border: `1.5px solid ${ASTRADE_THEME.colors.borderAccent}`,
                  borderRadius: 18,
                  padding: "18px 22px",
                  textAlign: "left",
                  boxShadow: "0 10px 28px rgba(0, 0, 0, 0.45)",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 10,
                    marginBottom: 4,
                  }}
                >
                  <span
                    style={{
                      fontFamily: ASTRADE_THEME.typography.monoFont,
                      fontSize: 17,
                      fontWeight: 800,
                      color: ASTRADE_THEME.colors.emeraldLight,
                    }}
                  >
                    {item.code}
                  </span>
                  <span
                    style={{
                      fontSize: 23,
                      fontWeight: 800,
                      color: ASTRADE_THEME.colors.textPrimary,
                    }}
                  >
                    {item.title}
                  </span>
                </div>
                <div
                  style={{
                    fontSize: 18,
                    fontWeight: 500,
                    color: ASTRADE_THEME.colors.textSecondary,
                  }}
                >
                  {item.detail}
                </div>
              </div>
            );
          })}
        </div>

        {/* High-Contrast Monospace CTA Box */}
        <div
          style={{
            opacity: ctaOpacity,
            transform: `scale(${ctaScale})`,
            display: "inline-flex",
            alignItems: "center",
            gap: 20,
            padding: "22px 46px",
            borderRadius: 24,
            backgroundColor: ASTRADE_THEME.colors.backgroundBase,
            border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
            boxShadow: `0 20px 55px rgba(0, 0, 0, 0.85), 0 0 ${ctaGlow}px rgba(16, 185, 129, 0.45)`,
            marginBottom: 26,
          }}
        >
          {/* Vector Globe Icon (no Linux emoji box risk) */}
          <svg
            width="38"
            height="38"
            viewBox="0 0 24 24"
            fill="none"
            stroke={ASTRADE_THEME.colors.emeraldLight}
            strokeWidth="2.2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <circle cx="12" cy="12" r="10" />
            <line x1="2" y1="12" x2="22" y2="12" />
            <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z" />
          </svg>

          <span
            style={{
              fontFamily: ASTRADE_THEME.typography.monoFont,
              fontSize: 44,
              fontWeight: 800,
              letterSpacing: 0.8,
              color: ASTRADE_THEME.colors.textPrimary,
            }}
          >
            {isDefaultUrl ? (
              <>
                astrade
                <span style={{ color: ASTRADE_THEME.colors.emerald }}>hub</span>
                .com
              </>
            ) : (
              brandUrl
            )}
          </span>
        </div>

        {/* Evergreen Offer Pill */}
        <div
          style={{
            opacity: offerOpacity,
            transform: `translateY(${offerTranslateY}px)`,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 10,
          }}
        >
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
              textTransform: "uppercase",
              boxShadow: "0 0 24px rgba(16, 185, 129, 0.25)",
            }}
          >
            {offerText}
          </div>
          <div
            style={{
              fontSize: 20,
              fontWeight: 600,
              color: ASTRADE_THEME.colors.textSecondary,
              letterSpacing: 0.3,
            }}
          >
            {offerNote}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
