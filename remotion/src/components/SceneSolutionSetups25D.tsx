import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AsTradeLogoMark } from "./AsTradeLogoMark";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneSolutionSetups25DProps = {
  durationFrames: number;
  calcLocalFrame: number;
};

type SetupCardItem = {
  name: string;
  group: string;
  symbol: string;
  riskLabel: string;
  lots: string;
};

const ASSET_GROUPS = [
  "Forex Majors",
  "Forex Crosses",
  "Metales",
  "Índices",
] as const;

const SETUP_CARDS: readonly SetupCardItem[] = [
  {
    name: "Evaluación $50K",
    group: "Metales",
    symbol: "XAUUSD",
    riskLabel: "1.0% ($500)",
    lots: "2.50",
  },
  {
    name: "Evaluación $100K",
    group: "Forex Majors",
    symbol: "EURUSD",
    riskLabel: "0.5% ($500)",
    lots: "2.50",
  },
  {
    name: "Cuenta Pro $200K",
    group: "Forex Majors",
    symbol: "GBPUSD",
    riskLabel: "0.5% ($1,000)",
    lots: "5.00",
  },
  {
    name: "Cuenta $15K",
    group: "Forex Crosses",
    symbol: "GBPJPY",
    riskLabel: "1.0% ($150)",
    lots: "1.16",
  },
  {
    name: "Cuenta $25K",
    group: "Forex Majors",
    symbol: "USDJPY",
    riskLabel: "0.5% ($125)",
    lots: "0.96",
  },
  {
    name: "Cuenta $10K",
    group: "Metales",
    symbol: "XAGUSD",
    riskLabel: "1.0% ($100)",
    lots: "0.10",
  },
] as const;

export const SceneSolutionSetups25D: React.FC<SceneSolutionSetups25DProps> = ({
  durationFrames,
  calcLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const safeCalcFrame = Math.max(40, Math.min(durationFrames - 40, calcLocalFrame));

  const entrySpring = spring({
    frame,
    fps,
    config: { damping: 16, mass: 0.6, stiffness: 110 },
  });

  const entryOpacity = interpolate(frame, [0, 14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const entryRotateY = interpolate(entrySpring, [0, 1], [14, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const exitStart = Math.max(16, durationFrames - 14);
  const exitOpacity = interpolate(frame, [exitStart, durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isCalculated = frame >= safeCalcFrame;
  const calcSpring = spring({
    frame: Math.max(0, frame - safeCalcFrame),
    fps,
    config: { damping: 12, mass: 0.5, stiffness: 150 },
  });

  const slPulseScale = interpolate(
    frame,
    [safeCalcFrame, safeCalcFrame + 28],
    [0.94, 1.24],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );
  const slPulseOpacity = interpolate(
    frame,
    [safeCalcFrame, safeCalcFrame + 8, safeCalcFrame + 28],
    [0, 0.78, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  const typingStart = Math.max(18, safeCalcFrame - 22);
  const slInputText =
    frame < typingStart
      ? "--"
      : frame < safeCalcFrame - 10
        ? "2"
        : "20";

  const copyStart = safeCalcFrame + 45;

  const indicesSpring = spring({
    frame: Math.max(0, frame - (safeCalcFrame + 30)),
    fps,
    config: { damping: 14, mass: 0.5, stiffness: 140 },
  });
  const indicesVisible = frame >= safeCalcFrame + 30;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
        fontFamily: ASTRADE_THEME.typography.headingFont,
        color: ASTRADE_THEME.colors.textPrimary,
      }}
    >
      <CyberGridBackground />

      {/* Zero-Blur Emerald & Cyan Solution Radial Sweep */}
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
          background: isCalculated
            ? "radial-gradient(circle, rgba(16, 185, 129, 0.26) 0%, rgba(6, 182, 212, 0.1) 44%, rgba(11, 15, 25, 0) 74%)"
            : "radial-gradient(circle, rgba(6, 182, 212, 0.18) 0%, rgba(16, 185, 129, 0.08) 44%, rgba(11, 15, 25, 0) 72%)",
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
          perspective: 1400,
        }}
      >
        <div
          style={{
            width: "100%",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            transform: `rotateY(${entryRotateY}deg)`,
            transformStyle: "preserve-3d",
          }}
        >
          {/* Header Row with Canonical AsTradeLogoMark */}
          <div
            style={{
              width: "100%",
              height: 112,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 20,
            }}
          >
            <AsTradeLogoMark
              size={64}
              delay={2}
              gradientId="astrade_grad_solution"
              showPulseRing={false}
            />

            <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
              <div
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 8,
                  padding: "6px 18px",
                  borderRadius: 999,
                  backgroundColor: "rgba(16, 185, 129, 0.14)",
                  border: `1.5px solid ${ASTRADE_THEME.colors.emerald}`,
                  color: ASTRADE_THEME.colors.emeraldLight,
                  fontSize: 16,
                  fontWeight: 800,
                  letterSpacing: 2,
                  textTransform: "uppercase",
                  marginBottom: 8,
                }}
              >
                <span
                  style={{
                    width: 8,
                    height: 8,
                    borderRadius: "50%",
                    backgroundColor: ASTRADE_THEME.colors.emeraldLight,
                  }}
                />
                SOLUCIÓN · SETUPS ASTRADE
              </div>

              <h2
                style={{
                  margin: 0,
                  fontSize: 38,
                  fontWeight: 900,
                  lineHeight: 1.15,
                  letterSpacing: -0.6,
                  color: ASTRADE_THEME.colors.textPrimary,
                }}
              >
                1 Stop Loss. Todas tus cuentas listas.
              </h2>
            </div>
          </div>

          {/* 2.5D Master Stop Loss Control Card */}
          <div
            style={{
              width: "100%",
              height: 120,
              marginTop: 14,
              perspective: 1200,
            }}
          >
            <div
              style={{
                width: "100%",
                height: "100%",
                backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                border: `2px solid ${
                  isCalculated
                    ? ASTRADE_THEME.colors.emerald
                    : "rgba(6, 182, 212, 0.5)"
                }`,
                borderRadius: 20,
                padding: "16px 26px",
                boxSizing: "border-box",
                boxShadow: isCalculated
                  ? "0 20px 44px rgba(0, 0, 0, 0.65), 0 0 28px rgba(16, 185, 129, 0.25)"
                  : "0 18px 40px rgba(0, 0, 0, 0.6)",
                transform: "rotateX(4deg)",
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
                <div
                  style={{
                    width: 52,
                    height: 52,
                    borderRadius: 14,
                    backgroundColor: "rgba(245, 158, 11, 0.14)",
                    border: "1.5px solid rgba(245, 158, 11, 0.45)",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                  }}
                >
                  {/* Lightning Inline SVG */}
                  <svg
                    width="26"
                    height="26"
                    viewBox="0 0 24 24"
                    fill={ASTRADE_THEME.colors.amber}
                  >
                    <path d="M 14 2 L 4 14 h 8 l -1 8 L 21 10 h -8 l 1 -8 z" />
                  </svg>
                </div>

                <div>
                  <div
                    style={{
                      fontSize: 24,
                      fontWeight: 800,
                      color: ASTRADE_THEME.colors.textPrimary,
                    }}
                  >
                    Cálculo Rápido de Setups
                  </div>
                  <div
                    style={{
                      fontSize: 17,
                      fontWeight: 500,
                      color: ASTRADE_THEME.colors.textSecondary,
                      marginTop: 2,
                    }}
                  >
                    Ingresa 1 Stop Loss para sincronizar todas tus cuentas
                  </div>
                </div>
              </div>

              {/* Master SL Input Pill */}
              <div style={{ position: "relative" }}>
                {isCalculated && (
                  <div
                    style={{
                      position: "absolute",
                      inset: -4,
                      borderRadius: 18,
                      border: `2px solid ${ASTRADE_THEME.colors.emeraldLight}`,
                      transform: `scale(${slPulseScale})`,
                      opacity: slPulseOpacity,
                      pointerEvents: "none",
                    }}
                  />
                )}
                <div
                  style={{
                    backgroundColor: "#0d1117",
                    border: `2px solid ${
                      isCalculated
                        ? ASTRADE_THEME.colors.emeraldLight
                        : ASTRADE_THEME.colors.cyan
                    }`,
                    borderRadius: 14,
                    padding: "10px 22px",
                    minWidth: 205,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 12,
                    transform: isCalculated
                      ? `scale(${interpolate(calcSpring, [0, 1], [1.08, 1])})`
                      : "scale(1)",
                  }}
                >
                  <span
                    style={{
                      fontSize: 15,
                      fontWeight: 700,
                      color: ASTRADE_THEME.colors.textSecondary,
                    }}
                  >
                    SL:
                  </span>
                  <span
                    style={{
                      fontFamily: ASTRADE_THEME.typography.monoFont,
                      fontSize: 28,
                      fontWeight: 900,
                      fontVariantNumeric: "tabular-nums",
                      color: isCalculated
                        ? ASTRADE_THEME.colors.emeraldLight
                        : ASTRADE_THEME.colors.textPrimary,
                    }}
                  >
                    {slInputText} Pips
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Real Asset Groups Filter Strip */}
          <div
            style={{
              width: "100%",
              height: 48,
              marginTop: 14,
              display: "flex",
              justifyContent: "center",
              alignItems: "center",
              gap: 12,
            }}
          >
            {ASSET_GROUPS.map((groupName, idx) => {
              const gDelay = 12 + idx * 5;
              const gSpring = spring({
                frame: Math.max(0, frame - gDelay),
                fps,
                config: { damping: 14, mass: 0.5, stiffness: 140 },
              });
              const gOpacity = interpolate(frame, [gDelay, gDelay + 10], [0, 1], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              });

              return (
                <div
                  key={groupName}
                  style={{
                    opacity: gOpacity,
                    transform: `scale(${interpolate(gSpring, [0, 1], [0.88, 1])})`,
                    backgroundColor: ASTRADE_THEME.colors.backgroundSurfaceAlt,
                    border: `1.5px solid ${ASTRADE_THEME.colors.borderAccent}`,
                    borderRadius: 999,
                    padding: "8px 20px",
                    fontSize: 17,
                    fontWeight: 700,
                    color: ASTRADE_THEME.colors.emeraldLight,
                    display: "flex",
                    alignItems: "center",
                    gap: 8,
                  }}
                >
                  <span
                    style={{
                      width: 7,
                      height: 7,
                      borderRadius: "50%",
                      backgroundColor: ASTRADE_THEME.colors.cyan,
                    }}
                  />
                  {groupName}
                </div>
              );
            })}
          </div>

          {/* 6-Card Staggered 2.5D Setup Grid (2 columns x 3 rows) */}
          <div
            style={{
              width: "100%",
              height: 492,
              marginTop: 14,
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: 14,
              perspective: 1200,
            }}
          >
            {SETUP_CARDS.map((card, idx) => {
              const enterDelay = 16 + idx * 4;
              const enterSpring = spring({
                frame: Math.max(0, frame - enterDelay),
                fps,
                config: { damping: 14, mass: 0.55, stiffness: 135 },
              });
              const cardOpacity = interpolate(
                frame,
                [enterDelay, enterDelay + 10],
                [0, 1],
                {
                  extrapolateLeft: "clamp",
                  extrapolateRight: "clamp",
                }
              );

              const cardCalcStart = safeCalcFrame + idx * 5;
              const cardDone = frame >= cardCalcStart;
              const lotSpring = spring({
                frame: Math.max(0, frame - cardCalcStart),
                fps,
                config: { damping: 12, mass: 0.5, stiffness: 160 },
              });

              const isCopied = idx < 3 && frame >= copyStart + idx * 14;
              const tiltY = idx % 2 === 0 ? 3 : -3;

              return (
                <div
                  key={card.name}
                  style={{
                    opacity: cardOpacity,
                    transform: `rotateY(${tiltY}deg) scale(${interpolate(
                      enterSpring,
                      [0, 1],
                      [0.92, 1]
                    )})`,
                    backgroundColor: ASTRADE_THEME.colors.backgroundSurface,
                    border: `1.5px solid ${
                      isCopied
                        ? ASTRADE_THEME.colors.amber
                        : cardDone
                          ? ASTRADE_THEME.colors.emerald
                          : ASTRADE_THEME.colors.borderSubtle
                    }`,
                    borderRadius: 18,
                    padding: "16px 20px",
                    boxShadow: isCopied
                      ? "0 12px 28px rgba(0, 0, 0, 0.55), 0 0 18px rgba(245, 158, 11, 0.25)"
                      : cardDone
                        ? "0 12px 28px rgba(0, 0, 0, 0.55), 0 0 16px rgba(16, 185, 129, 0.2)"
                        : "0 10px 24px rgba(0, 0, 0, 0.45)",
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "space-between",
                    boxSizing: "border-box",
                  }}
                >
                  {/* Top Meta Row */}
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                    }}
                  >
                    <span
                      style={{
                        fontSize: 20,
                        fontWeight: 800,
                        color: ASTRADE_THEME.colors.textPrimary,
                      }}
                    >
                      {card.name}
                    </span>
                    <span
                      style={{
                        fontSize: 12,
                        fontWeight: 700,
                        padding: "4px 10px",
                        borderRadius: 999,
                        backgroundColor: "rgba(6, 182, 212, 0.14)",
                        border: "1px solid rgba(6, 182, 212, 0.35)",
                        color: "#67e8f9",
                      }}
                    >
                      {card.group}
                    </span>
                  </div>

                  {/* Middle Symbol + Risk Row */}
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      fontSize: 16,
                      color: ASTRADE_THEME.colors.textSecondary,
                    }}
                  >
                    <span
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontWeight: 800,
                        color: ASTRADE_THEME.colors.textPrimary,
                      }}
                    >
                      {card.symbol}
                    </span>
                    <span
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontWeight: 600,
                      }}
                    >
                      Riesgo: {card.riskLabel}
                    </span>
                  </div>

                  {/* Bottom Output Lots + Status Badge */}
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      paddingTop: 8,
                      borderTop: `1px solid ${ASTRADE_THEME.colors.borderSubtle}`,
                    }}
                  >
                    <div
                      style={{
                        fontFamily: ASTRADE_THEME.typography.monoFont,
                        fontSize: 28,
                        fontWeight: 900,
                        fontVariantNumeric: "tabular-nums",
                        color: cardDone
                          ? ASTRADE_THEME.colors.emeraldLight
                          : ASTRADE_THEME.colors.textMuted,
                        transform: cardDone
                          ? `scale(${interpolate(lotSpring, [0, 1], [0.85, 1])})`
                          : "scale(1)",
                      }}
                    >
                      {cardDone ? `${card.lots} lotes` : "---"}
                    </div>

                    {isCopied ? (
                      <div
                        style={{
                          backgroundColor: ASTRADE_THEME.colors.amber,
                          color: "#000000",
                          fontSize: 14,
                          fontWeight: 900,
                          padding: "5px 12px",
                          borderRadius: 8,
                          letterSpacing: 0.6,
                          display: "flex",
                          alignItems: "center",
                          gap: 6,
                        }}
                      >
                        <svg
                          width="14"
                          height="14"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="#000000"
                          strokeWidth="3"
                        >
                          <polyline points="20 6 9 17 4 12" />
                        </svg>
                        COPIADO
                      </div>
                    ) : (
                      <div
                        style={{
                          backgroundColor: cardDone
                            ? "rgba(16, 185, 129, 0.16)"
                            : "#0d1117",
                          border: `1px solid ${
                            cardDone
                              ? ASTRADE_THEME.colors.emerald
                              : ASTRADE_THEME.colors.borderSubtle
                          }`,
                          color: cardDone
                            ? ASTRADE_THEME.colors.emeraldLight
                            : ASTRADE_THEME.colors.textMuted,
                          fontSize: 14,
                          fontWeight: 800,
                          padding: "5px 12px",
                          borderRadius: 8,
                        }}
                      >
                        {cardDone ? "LISTO" : "ESPERA"}
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Indices Coverage Strip (NAS100 · $100,000 · 1.0% · SL: 25 Puntos -> 40.00 lotes) */}
          <div
            style={{
              width: "100%",
              height: 92,
              marginTop: 14,
              backgroundColor: ASTRADE_THEME.colors.backgroundSurfaceAlt,
              border: `1.5px solid ${ASTRADE_THEME.colors.borderAccent}`,
              borderRadius: 16,
              padding: "14px 24px",
              boxSizing: "border-box",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              opacity: indicesVisible ? 1 : 0.7,
              transform: indicesVisible
                ? `scale(${interpolate(indicesSpring, [0, 1], [0.96, 1])})`
                : "scale(1)",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
              <span
                style={{
                  fontSize: 15,
                  fontWeight: 800,
                  padding: "6px 14px",
                  borderRadius: 999,
                  backgroundColor: "rgba(16, 185, 129, 0.16)",
                  border: `1px solid ${ASTRADE_THEME.colors.emerald}`,
                  color: ASTRADE_THEME.colors.emeraldLight,
                }}
              >
                Índices
              </span>
              <span
                style={{
                  fontFamily: ASTRADE_THEME.typography.monoFont,
                  fontSize: 20,
                  fontWeight: 700,
                  color: ASTRADE_THEME.colors.textPrimary,
                }}
              >
                NAS100 · $100,000 · 1.0% · SL: 25 Puntos
              </span>
            </div>

            <div
              style={{
                fontFamily: ASTRADE_THEME.typography.monoFont,
                fontSize: 26,
                fontWeight: 900,
                fontVariantNumeric: "tabular-nums",
                color: indicesVisible
                  ? ASTRADE_THEME.colors.emeraldLight
                  : ASTRADE_THEME.colors.textMuted,
              }}
            >
              {indicesVisible ? "40.00 lotes" : "---"}
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
