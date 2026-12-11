import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneProblem25DProps = {
  durationFrames: number;
  errorLocalFrame: number;
};

const EXTERNAL_ACCOUNTS = [
  { label: "$10,000", risk: "$100" },
  { label: "$25,000", risk: "$250" },
  { label: "$50,000", risk: "$500" },
  { label: "$100,000", risk: "$1,000" },
  { label: "$200,000", risk: "$2,000" },
] as const;

const KEYBOARD_ROWS = [
  [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
  [10, 11, 12, 14, 15, 16, 17, 18, 19, 20],
  [21, 22, 23, 24, 25, 26, 27, 28, 29, 30],
] as const;

export const SceneProblem25D: React.FC<SceneProblem25DProps> = ({
  durationFrames,
  errorLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const exitStart = Math.max(16, durationFrames - 16);
  const exitProgress = interpolate(frame, [exitStart, durationFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitOpacity = 1 - exitProgress;

  const safeErrorFrame = Math.max(40, Math.min(durationFrames - 30, errorLocalFrame));
  const isError = frame >= safeErrorFrame;
  const mistakeStart = Math.round(safeErrorFrame * 0.6);

  const errorSpring = spring({
    frame: Math.max(0, frame - safeErrorFrame),
    fps,
    config: { damping: 12, mass: 0.5, stiffness: 180 },
  });

  // Deterministic decaying camera impact shake on SL mistake
  const shakeElapsed = frame - safeErrorFrame;
  const shakeDecay =
    isError && shakeElapsed < 24
      ? interpolate(shakeElapsed, [0, 24], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;
  const shakeX = Math.sin(shakeElapsed * 2.1) * shakeDecay * 10;
  const shakeY = Math.cos(shakeElapsed * 2.7) * shakeDecay * 7;

  // Deterministic account cycling before mistake phase
  const accountFloatIdx = interpolate(
    frame,
    [16, Math.max(24, mistakeStart)],
    [0, EXTERNAL_ACCOUNTS.length - 0.01],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );
  const activeAccountIdx = isError
    ? 3
    : Math.min(EXTERNAL_ACCOUNTS.length - 1, Math.floor(accountFloatIdx));
  const activeAccount = EXTERNAL_ACCOUNTS[activeAccountIdx];

  // Slow manual progress bar on external web page
  const calcBarPct = isError
    ? 100
    : Math.round(
        interpolate(frame % 75, [0, 74], [18, 94], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      );

  // Trader typing kinematics vs error shock recoil
  const isTyping = frame >= 18 && frame < safeErrorFrame;
  const leftArmOffset = isTyping
    ? Math.sin(frame * 0.55) * 6
    : isError
      ? interpolate(errorSpring, [0, 1], [0, -24])
      : 0;
  const rightArmOffset = isTyping
    ? Math.cos(frame * 0.55) * 6
    : isError
      ? interpolate(errorSpring, [0, 1], [0, -26])
      : 0;
  const headTiltDeg = isError ? interpolate(errorSpring, [0, 1], [0, -9]) : 0;
  const bodyRisePx = isError ? interpolate(errorSpring, [0, 1], [0, -10]) : 0;

  // Camera rig gentle float + exit pivot
  const camRotateY =
    interpolate(frame, [0, safeErrorFrame], [-4, 2], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }) +
    exitProgress * -14;
  const camRotateX = interpolate(frame, [0, safeErrorFrame], [5, 2], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Alert flash border pulse post-error
  const alertPulse = isError
    ? 0.55 + 0.45 * Math.sin((frame - safeErrorFrame) * 0.25)
    : 0;

  const stopLossDisplay =
    frame < mistakeStart
      ? "20.0"
      : frame < mistakeStart + 36
        ? "2_"
        : "2.0";

  const lotDisplay = isError
    ? "25.00"
    : frame < mistakeStart
      ? "..."
      : "2.50";

  const riskSpikeWidth = isError
    ? Math.round(interpolate(errorSpring, [0, 1], [32, 96]))
    : 28;

  const spinnerAngle = (frame * 8) % 360;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
        fontFamily: ASTRADE_THEME.typography.headingFont,
        color: ASTRADE_THEME.colors.textPrimary,
      }}
    >
      <CyberGridBackground />

      {/* Zero-Blur Radial Mood Tint (Amber tension -> Rose Red emergency) */}
      <div
        style={{
          position: "absolute",
          left: "50%",
          top: "44%",
          width: 960,
          height: 960,
          marginLeft: -480,
          marginTop: -480,
          borderRadius: "50%",
          background: isError
            ? "radial-gradient(circle, rgba(244, 63, 94, 0.28) 0%, rgba(244, 63, 94, 0.09) 44%, rgba(11, 15, 25, 0) 72%)"
            : "radial-gradient(circle, rgba(245, 158, 11, 0.16) 0%, rgba(245, 158, 11, 0.05) 42%, rgba(11, 15, 25, 0) 70%)",
          pointerEvents: "none",
        }}
      />

      {/* Safe-Zone Bounded 2.5D Stage (x: 90..990, y: 295..1255) */}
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
          opacity: entryOpacity * exitOpacity,
          paddingTop: 6,
          boxSizing: "border-box",
        }}
      >
        {/* Header Kicker + Headline */}
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
            width: "100%",
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              padding: "8px 22px",
              borderRadius: 999,
              backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
              border: `1.5px solid ${
                isError ? ASTRADE_THEME.colors.rose : ASTRADE_THEME.colors.amber
              }`,
              color: isError
                ? ASTRADE_THEME.colors.rose
                : ASTRADE_THEME.colors.amber,
              fontSize: 18,
              fontWeight: 800,
              letterSpacing: 2.2,
              textTransform: "uppercase",
              marginBottom: 12,
              boxShadow: isError
                ? "0 0 24px rgba(244, 63, 94, 0.35)"
                : "0 0 18px rgba(245, 158, 11, 0.2)",
            }}
          >
            {/* Warning Triangle Inline SVG */}
            <svg
              width="20"
              height="20"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="2.4"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
              <line x1="12" y1="9" x2="12" y2="14" />
              <line x1="12" y1="18" x2="12.01" y2="18" />
            </svg>
            {isError
              ? "ALERTA DE RIESGO · ERROR EN STOP LOSS"
              : "PROBLEMA · CÁLCULO MANUAL"}
          </div>

          <h2
            style={{
              margin: 0,
              fontSize: 38,
              fontWeight: 900,
              lineHeight: 1.15,
              letterSpacing: -0.6,
              color: isError
                ? "#fecdd3"
                : ASTRADE_THEME.colors.textPrimary,
              maxWidth: 860,
            }}
          >
            {isError
              ? "Un error en el Stop Loss dispara tu riesgo"
              : "5 cuentas distintas, 5 cálculos lentos..."}
          </h2>
        </div>

        {/* Floating Multi-Account 2.5D Badges */}
        <div
          style={{
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            gap: 12,
            marginTop: 16,
            width: "100%",
            height: 74,
          }}
        >
          {EXTERNAL_ACCOUNTS.map((acct, idx) => {
            const isSelected = idx === activeAccountIdx;
            const hoverY = Math.sin((frame + idx * 14) * 0.08) * 5;
            const chipTilt = (idx - 2) * 3;
            const borderColor = isError
              ? ASTRADE_THEME.colors.rose
              : isSelected
                ? ASTRADE_THEME.colors.amber
                : ASTRADE_THEME.colors.borderSubtle;
            const tagText = isError
              ? "Riesgo Alto"
              : isSelected
                ? "Calculando"
                : "Manual";

            return (
              <div
                key={acct.label}
                style={{
                  transform: `perspective(900px) translateY(${hoverY}px) rotateY(${chipTilt}deg) scale(${
                    isSelected ? 1.05 : 0.96
                  })`,
                  backgroundColor: isError
                    ? "rgba(244, 63, 94, 0.14)"
                    : ASTRADE_THEME.colors.backgroundSurface,
                  border: `1.5px solid ${borderColor}`,
                  borderRadius: 14,
                  padding: "8px 14px",
                  minWidth: 146,
                  textAlign: "center",
                  boxShadow: isSelected
                    ? `0 10px 24px rgba(0, 0, 0, 0.55), 0 0 18px ${
                        isError
                          ? "rgba(244, 63, 94, 0.35)"
                          : "rgba(245, 158, 11, 0.25)"
                      }`
                    : "0 8px 18px rgba(0, 0, 0, 0.45)",
                }}
              >
                <div
                  style={{
                    fontFamily: ASTRADE_THEME.typography.monoFont,
                    fontSize: 20,
                    fontWeight: 800,
                    fontVariantNumeric: "tabular-nums",
                    color: ASTRADE_THEME.colors.textPrimary,
                  }}
                >
                  {acct.label}
                </div>
                <div
                  style={{
                    fontSize: 12,
                    fontWeight: 700,
                    textTransform: "uppercase",
                    letterSpacing: 1,
                    color: isError
                      ? ASTRADE_THEME.colors.rose
                      : isSelected
                        ? ASTRADE_THEME.colors.amber
                        : ASTRADE_THEME.colors.textMuted,
                    marginTop: 2,
                  }}
                >
                  {tagText}
                </div>
              </div>
            );
          })}
        </div>

        {/* 2.5D CSS-3D Desk Stage */}
        <div
          style={{
            position: "relative",
            width: 880,
            height: 585,
            marginTop: 14,
            perspective: 1400,
            transformStyle: "preserve-3d",
          }}
        >
          <div
            style={{
              position: "relative",
              width: "100%",
              height: "100%",
              transformStyle: "preserve-3d",
              transform: `translate(${shakeX}px, ${shakeY}px) rotateX(${camRotateX}deg) rotateY(${camRotateY}deg)`,
            }}
          >
            {/* Red Alert Frame Glow Ring around Monitor on Error */}
            {isError && (
              <div
                style={{
                  position: "absolute",
                  left: 26,
                  top: 0,
                  width: 616,
                  height: 368,
                  borderRadius: 24,
                  border: `2.5px solid rgba(244, 63, 94, ${alertPulse})`,
                  boxShadow: `0 0 42px rgba(244, 63, 94, ${0.42 * alertPulse})`,
                  transform: `translateZ(28px) rotateX(6deg) rotateY(-8deg) scale(${interpolate(
                    errorSpring,
                    [0, 1],
                    [0.95, 1.02]
                  )})`,
                  pointerEvents: "none",
                }}
              />
            )}

            {/* 2.5D Tilted External Web Monitor */}
            <div
              style={{
                position: "absolute",
                left: 36,
                top: 10,
                width: 596,
                height: 348,
                backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                border: `2.5px solid ${
                  isError
                    ? ASTRADE_THEME.colors.rose
                    : ASTRADE_THEME.colors.borderSubtle
                }`,
                borderRadius: 20,
                boxShadow: isError
                  ? "0 28px 65px rgba(0, 0, 0, 0.8), 0 0 36px rgba(244, 63, 94, 0.4)"
                  : "0 28px 65px rgba(0, 0, 0, 0.78)",
                transform: "translateZ(36px) rotateX(6deg) rotateY(-8deg)",
                overflow: "hidden",
                display: "flex",
                flexDirection: "column",
              }}
            >
              {/* External Browser Top Bar */}
              <div
                style={{
                  height: 44,
                  backgroundColor: isError ? "#2b121b" : "#0d1117",
                  borderBottom: `1px solid ${
                    isError
                      ? "rgba(244, 63, 94, 0.45)"
                      : ASTRADE_THEME.colors.borderSubtle
                  }`,
                  padding: "0 16px",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                  <span
                    style={{
                      width: 10,
                      height: 10,
                      borderRadius: "50%",
                      backgroundColor: ASTRADE_THEME.colors.rose,
                    }}
                  />
                  <span
                    style={{
                      width: 10,
                      height: 10,
                      borderRadius: "50%",
                      backgroundColor: ASTRADE_THEME.colors.amber,
                    }}
                  />
                  <span
                    style={{
                      width: 10,
                      height: 10,
                      borderRadius: "50%",
                      backgroundColor: ASTRADE_THEME.colors.borderSubtle,
                    }}
                  />
                  <div
                    style={{
                      marginLeft: 10,
                      display: "flex",
                      alignItems: "center",
                      gap: 6,
                      backgroundColor: ASTRADE_THEME.colors.backgroundBase,
                      border: `1px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                      borderRadius: 8,
                      padding: "4px 12px",
                      fontFamily: ASTRADE_THEME.typography.monoFont,
                      fontSize: 14,
                      color: ASTRADE_THEME.colors.textSecondary,
                    }}
                  >
                    <svg
                      width="12"
                      height="12"
                      viewBox="0 0 24 24"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2.2"
                    >
                      <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
                      <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                    </svg>
                    calculadora-externa.web
                  </div>
                </div>

                <div
                  style={{
                    fontSize: 12,
                    fontWeight: 800,
                    letterSpacing: 0.8,
                    color: isError
                      ? ASTRADE_THEME.colors.rose
                      : ASTRADE_THEME.colors.amber,
                    textTransform: "uppercase",
                  }}
                >
                  Web Externa · Cálculo Manual
                </div>
              </div>

              {/* Monitor Screen Inner Calculator Body */}
              <div
                style={{
                  flex: 1,
                  padding: "16px 20px",
                  backgroundColor: isError ? "#1b0c12" : "#0d1117",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                }}
              >
                {/* Slow Loading / Error Banner */}
                {isError ? (
                  <div
                    style={{
                      backgroundColor: "rgba(244, 63, 94, 0.2)",
                      border: `1.5px solid ${ASTRADE_THEME.colors.rose}`,
                      borderRadius: 12,
                      padding: "10px 14px",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                      transform: `scale(${interpolate(
                        errorSpring,
                        [0, 1],
                        [0.9, 1]
                      )})`,
                    }}
                  >
                    <span
                      style={{
                        fontSize: 15,
                        fontWeight: 900,
                        letterSpacing: 0.8,
                        color: "#ffe4e6",
                      }}
                    >
                      ERROR EN STOP LOSS · LOTAJE EXCEDIDO
                    </span>
                    <span
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontSize: 14,
                        fontWeight: 800,
                        color: ASTRADE_THEME.colors.rose,
                      }}
                    >
                      x10 RIESGO
                    </span>
                  </div>
                ) : (
                  <div
                    style={{
                      backgroundColor: "rgba(245, 158, 11, 0.12)",
                      border: "1px solid rgba(245, 158, 11, 0.35)",
                      borderRadius: 10,
                      padding: "8px 14px",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <div
                      style={{ display: "flex", alignItems: "center", gap: 10 }}
                    >
                      <svg
                        width="16"
                        height="16"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke={ASTRADE_THEME.colors.amber}
                        strokeWidth="2.5"
                        style={{ transform: `rotate(${spinnerAngle}deg)` }}
                      >
                        <path d="M21 12a9 9 0 1 1-6.219-8.56" />
                      </svg>
                      <span
                        style={{
                          fontSize: 14,
                          fontWeight: 700,
                          color: ASTRADE_THEME.colors.amber,
                        }}
                      >
                        {frame < mistakeStart
                          ? "Recalculando tasa manual..."
                          : "Editando Stop Loss manualmente..."}
                      </span>
                    </div>
                    <div
                      style={{
                        width: 110,
                        height: 6,
                        borderRadius: 999,
                        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
                        overflow: "hidden",
                      }}
                    >
                      <div
                        style={{
                          width: `${calcBarPct}%`,
                          height: "100%",
                          backgroundColor: ASTRADE_THEME.colors.amber,
                        }}
                      />
                    </div>
                  </div>
                )}

                {/* Form Fields 2x2 Grid */}
                <div
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1fr 1fr",
                    gap: 12,
                  }}
                >
                  <div
                    style={{
                      backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                      border: `1px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                      borderRadius: 10,
                      padding: "8px 12px",
                    }}
                  >
                    <div
                      style={{
                        fontSize: 12,
                        color: ASTRADE_THEME.colors.textMuted,
                        fontWeight: 700,
                      }}
                    >
                      INSTRUMENTO
                    </div>
                    <div
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontSize: 19,
                        fontWeight: 800,
                        color: ASTRADE_THEME.colors.textPrimary,
                        marginTop: 2,
                      }}
                    >
                      XAUUSD
                    </div>
                  </div>

                  <div
                    style={{
                      backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                      border: `1px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                      borderRadius: 10,
                      padding: "8px 12px",
                    }}
                  >
                    <div
                      style={{
                        fontSize: 12,
                        color: ASTRADE_THEME.colors.textMuted,
                        fontWeight: 700,
                      }}
                    >
                      BALANCE CUENTA
                    </div>
                    <div
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontSize: 19,
                        fontWeight: 800,
                        fontVariantNumeric: "tabular-nums",
                        color: ASTRADE_THEME.colors.textPrimary,
                        marginTop: 2,
                      }}
                    >
                      {activeAccount.label}
                    </div>
                  </div>

                  <div
                    style={{
                      backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                      border: `1px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                      borderRadius: 10,
                      padding: "8px 12px",
                    }}
                  >
                    <div
                      style={{
                        fontSize: 12,
                        color: ASTRADE_THEME.colors.textMuted,
                        fontWeight: 700,
                      }}
                    >
                      RIESGO (%)
                    </div>
                    <div
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontSize: 19,
                        fontWeight: 800,
                        color: ASTRADE_THEME.colors.textPrimary,
                        marginTop: 2,
                      }}
                    >
                      1.0% ({activeAccount.risk})
                    </div>
                  </div>

                  <div
                    style={{
                      backgroundColor: isError
                        ? "rgba(244, 63, 94, 0.16)"
                        : frame >= mistakeStart
                          ? "rgba(245, 158, 11, 0.14)"
                          : ASTRADE_THEME.colors.backgroundSurface,
                      border: `1.5px solid ${
                        isError
                          ? ASTRADE_THEME.colors.rose
                          : frame >= mistakeStart
                            ? ASTRADE_THEME.colors.amber
                            : ASTRADE_THEME.colors.borderSubtle
                      }`,
                      borderRadius: 10,
                      padding: "8px 12px",
                    }}
                  >
                    <div
                      style={{
                        fontSize: 12,
                        color: isError
                          ? ASTRADE_THEME.colors.rose
                          : ASTRADE_THEME.colors.amber,
                        fontWeight: 800,
                      }}
                    >
                      STOP LOSS (PIPS)
                    </div>
                    <div
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontSize: 20,
                        fontWeight: 900,
                        fontVariantNumeric: "tabular-nums",
                        color: isError
                          ? "#ffe4e6"
                          : ASTRADE_THEME.colors.textPrimary,
                        marginTop: 2,
                      }}
                    >
                      {stopLossDisplay} Pips
                    </div>
                  </div>
                </div>

                {/* Output Lotage + Risk Meter Bar */}
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 16,
                    backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                    border: `1px solid ${
                      isError
                        ? ASTRADE_THEME.colors.rose
                        : ASTRADE_THEME.colors.borderSubtle
                    }`,
                    borderRadius: 12,
                    padding: "10px 14px",
                  }}
                >
                  <div>
                    <div
                      style={{
                        fontSize: 12,
                        fontWeight: 700,
                        color: ASTRADE_THEME.colors.textMuted,
                      }}
                    >
                      RESULTADO CALCULADO
                    </div>
                    <div
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontSize: 26,
                        fontWeight: 900,
                        fontVariantNumeric: "tabular-nums",
                        color: isError
                          ? ASTRADE_THEME.colors.rose
                          : ASTRADE_THEME.colors.textPrimary,
                      }}
                    >
                      {lotDisplay} LOTES
                    </div>
                  </div>

                  <div style={{ flex: 1, maxWidth: 260 }}>
                    <div
                      style={{
                        display: "flex",
                        justifyContent: "space-between",
                        fontSize: 12,
                        fontWeight: 800,
                        color: isError
                          ? ASTRADE_THEME.colors.rose
                          : ASTRADE_THEME.colors.textSecondary,
                        marginBottom: 6,
                      }}
                    >
                      <span>RIESGO REAL</span>
                      <span>
                        {isError ? "$4,850 EXCEDIDO" : activeAccount.risk}
                      </span>
                    </div>
                    <div
                      style={{
                        width: "100%",
                        height: 10,
                        borderRadius: 999,
                        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
                        overflow: "hidden",
                      }}
                    >
                      <div
                        style={{
                          width: `${riskSpikeWidth}%`,
                          height: "100%",
                          borderRadius: 999,
                          backgroundColor: isError
                            ? ASTRADE_THEME.colors.rose
                            : ASTRADE_THEME.colors.amber,
                        }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Monitor Neck Stand */}
            <div
              style={{
                position: "absolute",
                left: 310,
                top: 356,
                width: 48,
                height: 46,
                backgroundColor: "#1f242d",
                borderLeft: `2px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                borderRight: `2px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                transform: "translateZ(20px)",
              }}
            />

            {/* 2.5D Angled Desk Plane + Keyboard */}
            <div
              style={{
                position: "absolute",
                left: 30,
                top: 388,
                width: 810,
                height: 170,
                background:
                  "linear-gradient(180deg, #161b22 0%, #0d1117 100%)",
                border: `2px solid ${
                  isError
                    ? "rgba(244, 63, 94, 0.5)"
                    : ASTRADE_THEME.colors.borderSubtle
                }`,
                borderRadius: 22,
                boxShadow: "0 26px 50px rgba(0, 0, 0, 0.78)",
                transform: "translateZ(50px) rotateX(48deg)",
                display: "flex",
                alignItems: "center",
                justifyContent: "flex-start",
                paddingLeft: 56,
              }}
            >
              {/* Angled Mechanical Keyboard Deck */}
              <div
                style={{
                  width: 470,
                  padding: 12,
                  borderRadius: 14,
                  backgroundColor: ASTRADE_THEME.colors.backgroundBase,
                  border: `1.5px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                  display: "flex",
                  flexDirection: "column",
                  gap: 8,
                }}
              >
                {KEYBOARD_ROWS.map((row, rowIdx) => (
                  <div
                    key={rowIdx}
                    style={{
                      display: "flex",
                      gap: 8,
                      justifyContent: "center",
                    }}
                  >
                    {row.map((keyId) => {
                      const isEnterKey = keyId === 30;
                      const isKeyLit =
                        isTyping &&
                        (Math.floor(frame / 4) + keyId * 3) % 18 === 0;
                      const isEnterError =
                        isError && isEnterKey && shakeElapsed < 36;

                      return (
                        <div
                          key={keyId}
                          style={{
                            width: isEnterKey ? 58 : 34,
                            height: 22,
                            borderRadius: 6,
                            backgroundColor: isEnterError
                              ? ASTRADE_THEME.colors.rose
                              : isKeyLit
                                ? ASTRADE_THEME.colors.cyan
                                : ASTRADE_THEME.colors.backgroundSurfaceHover,
                            border: `1px solid ${
                              isEnterError
                                ? "#fecdd3"
                                : isKeyLit
                                  ? "#67e8f9"
                                  : ASTRADE_THEME.colors.borderSubtle
                            }`,
                          }}
                        />
                      );
                    })}
                  </div>
                ))}
              </div>
            </div>

            {/* Original Crisp SVG Vector Trader Character (Foreground Right) */}
            <div
              style={{
                position: "absolute",
                right: 12,
                top: 158,
                width: 280,
                height: 410,
                transform: `translateZ(95px) translateY(${bodyRisePx}px)`,
                pointerEvents: "none",
              }}
            >
              <svg
                width="280"
                height="410"
                viewBox="0 0 280 410"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
              >
                {/* Desk Shadow under Trader */}
                <ellipse
                  cx="148"
                  cy="390"
                  rx="95"
                  ry="14"
                  fill="rgba(0, 0, 0, 0.5)"
                />

                {/* Torso / Institutional Hoodie Silhouette */}
                <path
                  d="M 54 378 C 54 275, 86 226, 152 226 C 218 226, 246 275, 248 378 Z"
                  fill="#161b22"
                  stroke={
                    isError
                      ? ASTRADE_THEME.colors.rose
                      : ASTRADE_THEME.colors.borderSubtle
                  }
                  strokeWidth="3"
                />

                {/* Hoodie Collar & Rim Accent */}
                <path
                  d="M 102 232 C 122 260, 178 260, 198 232"
                  stroke={
                    isError
                      ? ASTRADE_THEME.colors.rose
                      : ASTRADE_THEME.colors.emerald
                  }
                  strokeWidth="3"
                  strokeLinecap="round"
                />

                {/* Neck */}
                <rect
                  x="130"
                  y="194"
                  width="38"
                  height="38"
                  rx="14"
                  fill="#d8a482"
                />

                {/* Head & Hair Group (tilts back on shock) */}
                <g
                  transform={`rotate(${headTiltDeg} 148 165)`}
                >
                  {/* Head Profile facing Monitor Left */}
                  <circle cx="144" cy="148" r="50" fill="#e5b899" />
                  {/* Stylized Hair */}
                  <path
                    d="M 94 140 C 94 98, 128 82, 166 90 C 194 96, 202 126, 192 152 C 182 124, 158 118, 128 122 C 110 124, 102 134, 94 140 Z"
                    fill="#1f2937"
                  />
                  {/* Glasses Frame */}
                  <rect
                    x="100"
                    y="136"
                    width="34"
                    height="20"
                    rx="6"
                    fill={
                      isError
                        ? "rgba(244, 63, 94, 0.65)"
                        : "rgba(6, 182, 212, 0.48)"
                    }
                    stroke="#0f172a"
                    strokeWidth="3"
                  />
                  <line
                    x1="134"
                    y1="145"
                    x2="164"
                    y2="145"
                    stroke="#0f172a"
                    strokeWidth="3"
                  />
                  {/* Expression Line (neutral -> shocked) */}
                  {isError ? (
                    <ellipse
                      cx="116"
                      cy="174"
                      rx="7"
                      ry="9"
                      fill="#7f1d1d"
                    />
                  ) : (
                    <path
                      d="M 108 174 Q 118 176 126 172"
                      stroke="#7c4a35"
                      strokeWidth="3"
                      strokeLinecap="round"
                    />
                  )}
                </g>

                {/* Left Typing Arm & Hand */}
                <g transform={`translate(0, ${leftArmOffset})`}>
                  <path
                    d="M 92 268 L 28 318 L 12 342"
                    stroke="#1f242d"
                    strokeWidth="26"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                  <circle cx="14" cy="342" r="14" fill="#e5b899" />
                </g>

                {/* Right Typing Arm & Hand */}
                <g transform={`translate(0, ${rightArmOffset})`}>
                  <path
                    d="M 186 276 L 106 328 L 76 348"
                    stroke="#28303d"
                    strokeWidth="28"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                  <circle cx="76" cy="348" r="15" fill="#e5b899" />
                </g>
              </svg>

              {/* Shock Exclamation SVG Badge on Error */}
              {isError && (
                <div
                  style={{
                    position: "absolute",
                    left: 34,
                    top: 64,
                    width: 56,
                    height: 56,
                    borderRadius: "50%",
                    backgroundColor: ASTRADE_THEME.colors.rose,
                    border: "3px solid #ffe4e6",
                    boxShadow: "0 0 28px rgba(244, 63, 94, 0.7)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    transform: `scale(${interpolate(
                      errorSpring,
                      [0, 1],
                      [0.4, 1]
                    )})`,
                  }}
                >
                  <svg
                    width="28"
                    height="28"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="#ffffff"
                    strokeWidth="3"
                    strokeLinecap="round"
                  >
                    <line x1="12" y1="5" x2="12" y2="14" />
                    <circle cx="12" cy="19" r="1" fill="#ffffff" />
                  </svg>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Bottom Telemetry Strip */}
        <div
          style={{
            width: "100%",
            height: 68,
            marginTop: 12,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            gap: 18,
          }}
        >
          <div
            style={{
              backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
              border: `1.5px solid ${
                isError
                  ? ASTRADE_THEME.colors.rose
                  : ASTRADE_THEME.colors.borderSubtle
              }`,
              borderRadius: 14,
              padding: "12px 24px",
              display: "flex",
              alignItems: "center",
              gap: 10,
              fontSize: 20,
              fontWeight: 700,
              color: isError
                ? "#fecdd3"
                : ASTRADE_THEME.colors.textSecondary,
            }}
          >
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: "50%",
                backgroundColor: isError
                  ? ASTRADE_THEME.colors.rose
                  : ASTRADE_THEME.colors.amber,
              }}
            />
            {isError
              ? "Lotaje errado: 25.00 lotes"
              : "Tiempo perdido: +4 min por entrada"}
          </div>

          <div
            style={{
              backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
              border: `1.5px solid ${
                isError
                  ? ASTRADE_THEME.colors.rose
                  : ASTRADE_THEME.colors.borderSubtle
              }`,
              borderRadius: 14,
              padding: "12px 24px",
              display: "flex",
              alignItems: "center",
              gap: 10,
              fontSize: 20,
              fontWeight: 700,
              color: isError
                ? ASTRADE_THEME.colors.rose
                : ASTRADE_THEME.colors.textSecondary,
            }}
          >
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: "50%",
                backgroundColor: isError
                  ? ASTRADE_THEME.colors.rose
                  : ASTRADE_THEME.colors.textMuted,
              }}
            />
            {isError
              ? "Impacto: -$4,850 en 1 solo trade"
              : "Sin sincronización multi-cuenta"}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
