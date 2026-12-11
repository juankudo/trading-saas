import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneRealAppShowcaseProps = {
  durationFrames: number;
  copyClickLocalFrame?: number;
};

export const SceneRealAppShowcase: React.FC<SceneRealAppShowcaseProps> = ({
  durationFrames,
  copyClickLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beat1End = Math.round(durationFrames * 0.295);
  const beat2End = Math.round(durationFrames * 0.64);
  const clickFrame =
    copyClickLocalFrame !== undefined
      ? copyClickLocalFrame
      : Math.round(durationFrames * 0.385);

  const entryOpacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitOpacity = interpolate(
    frame,
    [Math.max(14, durationFrames - 12), durationFrames],
    [1, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  const currentBeat: 1 | 2 | 3 =
    frame < beat1End ? 1 : frame < beat2End ? 2 : 3;

  const beatStart =
    currentBeat === 1 ? 0 : currentBeat === 2 ? beat1End : beat2End;
  const beatDuration =
    currentBeat === 1
      ? beat1End
      : currentBeat === 2
        ? beat2End - beat1End
        : Math.max(1, durationFrames - beat2End);
  const beatLocalFrame = Math.max(0, frame - beatStart);

  const beatSpring = spring({
    frame: beatLocalFrame,
    fps,
    config: { damping: 14, mass: 0.6, stiffness: 120 },
  });

  const beatEntryOpacity = interpolate(beatLocalFrame, [0, 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const frameScale = interpolate(beatSpring, [0, 1], [0.92, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Smooth 2.5D rotation angle per beat
  const rotateY =
    currentBeat === 1
      ? interpolate(beatLocalFrame, [0, beatDuration], [-8, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : currentBeat === 2
        ? interpolate(beatLocalFrame, [0, beatDuration], [8, -3], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        : interpolate(beatLocalFrame, [0, beatDuration], [-6, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });

  const rotateX = currentBeat === 1 ? 4 : currentBeat === 2 ? 5 : 3;

  // Beat 2 click ripple & emerald pulse around SL / Copy action
  const showClickRipple =
    currentBeat === 2 && frame >= clickFrame && frame < clickFrame + 32;
  const rippleProgress = showClickRipple
    ? interpolate(frame, [clickFrame, clickFrame + 30], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
      })
    : 0;
  const rippleScale = interpolate(rippleProgress, [0, 1], [0.5, 2.2]);
  const rippleOpacity = interpolate(rippleProgress, [0, 0.25, 1], [0, 0.9, 0]);

  const beat2PulseScale =
    currentBeat === 2
      ? 1 + 0.04 * Math.sin(beatLocalFrame * 0.2)
      : 1;

  const badgeConfig =
    currentBeat === 1
      ? {
          text: "Múltiples Cuentas",
          sub: "App Real · Vista Vertical",
          color: ASTRADE_THEME.colors.emeraldLight,
          border: ASTRADE_THEME.colors.emerald,
          bg: "rgba(16, 185, 129, 0.14)",
        }
      : currentBeat === 2
        ? {
            text: "1 Solo Stop Loss",
            sub: "App Real · Setups Calculados",
            color: "#67e8f9",
            border: ASTRADE_THEME.colors.cyan,
            bg: "rgba(6, 182, 212, 0.14)",
          }
        : {
            text: "Copiado en 1 Clic",
            sub: "App Real · Listo para Ejecutar",
            color: ASTRADE_THEME.colors.amber,
            border: ASTRADE_THEME.colors.amber,
            bg: "rgba(245, 158, 11, 0.14)",
          };

  const screenshotSrc =
    currentBeat === 1
      ? staticFile("screenshots/calc_vertical_stack.png")
      : currentBeat === 2
        ? staticFile("screenshots/calc_setups_calculated.png")
        : staticFile("screenshots/calc_setups_copied.png");

  return (
    <AbsoluteFill
      style={{
        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
        fontFamily: ASTRADE_THEME.typography.headingFont,
        color: ASTRADE_THEME.colors.textPrimary,
      }}
    >
      <CyberGridBackground />

      {/* Zero-Blur Radial Showcase Glow */}
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: "45%",
          width: 980,
          height: 980,
          marginLeft: -490,
          marginTop: -490,
          borderRadius: "50%",
          background:
            currentBeat === 3
              ? "radial-gradient(circle, rgba(245, 158, 11, 0.2) 0%, rgba(16, 185, 129, 0.1) 45%, rgba(11, 15, 25, 0) 74%)"
              : "radial-gradient(circle, rgba(16, 185, 129, 0.24) 0%, rgba(6, 182, 212, 0.09) 44%, rgba(11, 15, 25, 0) 74%)",
          pointerEvents: "none",
        }}
      />

      {/* Safe-Zone Bounded 2.5D Showcase Stage (x: 90..990, y: 295..1255) */}
      <div
        style={{
          position: "absolute",
          left: ASTRADE_THEME.video.safeSides,
          top: 295,
          width: 900,
          height: 960,
          overflow: "hidden",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "space-between",
          opacity: entryOpacity * exitOpacity,
          paddingTop: 6,
          paddingBottom: 10,
          boxSizing: "border-box",
        }}
      >
        {/* Top Floating Zero-Blur Callout Pill + Beat Subtitle */}
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 10,
            opacity: beatEntryOpacity,
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 12,
              padding: "10px 26px",
              borderRadius: 999,
              backgroundColor: badgeConfig.bg,
              border: `2px solid ${badgeConfig.border}`,
              color: badgeConfig.color,
              fontSize: 24,
              fontWeight: 900,
              letterSpacing: 0.6,
              boxShadow: `0 12px 30px rgba(0, 0, 0, 0.55), 0 0 22px ${badgeConfig.bg}`,
            }}
          >
            {currentBeat === 3 ? (
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="3"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <polyline points="20 6 9 17 4 12" />
              </svg>
            ) : (
              <span
                style={{
                  width: 11,
                  height: 11,
                  borderRadius: "50%",
                  backgroundColor: badgeConfig.color,
                }}
              />
            )}
            {badgeConfig.text}
          </div>

          <div
            style={{
              fontSize: 18,
              fontWeight: 700,
              letterSpacing: 1.6,
              textTransform: "uppercase",
              color: ASTRADE_THEME.colors.textSecondary,
            }}
          >
            {badgeConfig.sub}
          </div>
        </div>

        {/* 2.5D Device Frame holding Fresh @2x Calculator Screenshot */}
        <div
          style={{
            flex: 1,
            width: "100%",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            perspective: 1400,
            marginTop: 8,
            marginBottom: 8,
          }}
        >
          <div
            style={{
              position: "relative",
              opacity: beatEntryOpacity,
              transform: `rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale(${frameScale})`,
              backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
              border: `2.5px solid ${
                currentBeat === 3
                  ? ASTRADE_THEME.colors.amber
                  : ASTRADE_THEME.colors.emerald
              }`,
              borderRadius: 24,
              padding: 12,
              boxShadow:
                currentBeat === 3
                  ? "0 28px 70px rgba(0, 0, 0, 0.8), 0 0 32px rgba(245, 158, 11, 0.25)"
                  : "0 28px 70px rgba(0, 0, 0, 0.8), 0 0 32px rgba(16, 185, 129, 0.24)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Img
              src={screenshotSrc}
              style={{
                maxWidth: currentBeat === 1 ? 470 : 850,
                maxHeight: currentBeat === 1 ? 740 : currentBeat === 2 ? 640 : 540,
                width: "auto",
                height: "auto",
                objectFit: "contain",
                borderRadius: 16,
                display: "block",
              }}
            />

            {/* Beat 2 Zero-Blur Emerald Pulse Ring over Stop Loss / Setup zone */}
            {currentBeat === 2 && (
              <div
                style={{
                  position: "absolute",
                  right: 36,
                  top: 32,
                  width: 220,
                  height: 76,
                  borderRadius: 16,
                  border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
                  boxShadow: "0 0 22px rgba(16, 185, 129, 0.45)",
                  transform: `scale(${beat2PulseScale})`,
                  pointerEvents: "none",
                }}
              />
            )}

            {/* Beat 2 Expanding SVG Click Ripple at copyClickLocalFrame */}
            {showClickRipple && (
              <div
                style={{
                  position: "absolute",
                  right: 120,
                  top: 190,
                  width: 90,
                  height: 90,
                  marginRight: -45,
                  marginTop: -45,
                  pointerEvents: "none",
                  transform: `scale(${rippleScale})`,
                  opacity: rippleOpacity,
                }}
              >
                <svg width="90" height="90" viewBox="0 0 90 90" fill="none">
                  <circle
                    cx="45"
                    cy="45"
                    r="36"
                    stroke={ASTRADE_THEME.colors.amber}
                    strokeWidth="4"
                  />
                  <circle
                    cx="45"
                    cy="45"
                    r="20"
                    stroke={ASTRADE_THEME.colors.emeraldLight}
                    strokeWidth="3"
                  />
                </svg>
              </div>
            )}
          </div>
        </div>

        {/* Bottom 3-Beat Progress Pill Strip */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 14,
            height: 44,
          }}
        >
          {[
            { beat: 1 as const, label: "1. Responsive" },
            { beat: 2 as const, label: "2. Setups 20 Pips" },
            { beat: 3 as const, label: "3. Copiado" },
          ].map((step) => {
            const active = currentBeat === step.beat;
            return (
              <div
                key={step.beat}
                style={{
                  padding: "8px 18px",
                  borderRadius: 999,
                  backgroundColor: active
                    ? "rgba(16, 185, 129, 0.16)"
                    : ASTRADE_THEME.colors.backgroundSurface,
                  border: `1.5px solid ${
                    active
                      ? step.beat === 3
                        ? ASTRADE_THEME.colors.amber
                        : ASTRADE_THEME.colors.emerald
                      : ASTRADE_THEME.colors.borderSubtle
                  }`,
                  color: active
                    ? ASTRADE_THEME.colors.textPrimary
                    : ASTRADE_THEME.colors.textMuted,
                  fontSize: 16,
                  fontWeight: 800,
                }}
              >
                {step.label}
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
