import React from "react";
import {
  AbsoluteFill,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import type { MemoryVsDataTimeline } from "../compositions/AsTradeMemoryVsDataReel";
import { ASTRADE_THEME } from "../theme";
import { AsTradeLogoMark } from "./AsTradeLogoMark";

const CrossIcon: React.FC<{ size?: number; color?: string }> = ({ size = 24, color = "#fda4af" }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{ flexShrink: 0 }}>
    <circle cx="12" cy="12" r="10" fill="rgba(244, 63, 94, 0.22)" stroke={color} strokeWidth="2" />
    <path d="M8.5 8.5L15.5 15.5M15.5 8.5L8.5 15.5" stroke={color} strokeWidth="2.6" strokeLinecap="round" />
  </svg>
);

const CheckIcon: React.FC<{ size?: number; color?: string }> = ({ size = 24, color = "#6ee7b7" }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" style={{ flexShrink: 0 }}>
    <circle cx="12" cy="12" r="10" fill="rgba(16, 185, 129, 0.22)" stroke={color} strokeWidth="2" />
    <path
      d="M7.5 12.5L10.5 15.5L16.5 9"
      stroke={color}
      strokeWidth="2.6"
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  </svg>
);

const CandleUpIcon: React.FC<{ size?: number }> = ({ size = 34 }) => (
  <svg width={size} height={size} viewBox="0 0 36 36" fill="none" style={{ flexShrink: 0 }}>
    <line x1="18" y1="3" x2="18" y2="33" stroke="#34d399" strokeWidth="2.5" strokeLinecap="round" />
    <rect x="11" y="9" width="14" height="16" rx="3" fill="#10b981" stroke="#a7f3d0" strokeWidth="1.5" />
    <path d="M25 8L31 4M31 4H26M31 4V9" stroke="#6ee7b7" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);

export const SceneMemoryVsDataCinematic: React.FC<{ timeline: MemoryVsDataTimeline }> = ({
  timeline,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const { s01, s02, s03, s04, s05 } = timeline.beats;
  const totalFrames = timeline.totalFrames;

  const beatList = [
    { key: "s01", ...s01, rate: 0.78 },
    { key: "s02", ...s02, rate: 0.80 },
    { key: "s03", ...s03, rate: 0.80 },
    { key: "s04", ...s04, rate: 0.80 },
    { key: "s05", ...s05, rate: 0.75 },
  ];

  // Active shot checks
  const inS01 = frame < s02.startFrame;
  const inS02 = frame >= s02.startFrame && frame < s03.startFrame;
  const inS03 = frame >= s03.startFrame && frame < s04.startFrame;
  const inS04 = frame >= s04.startFrame && frame < s05.startFrame;
  const inS05 = frame >= s05.startFrame;

  // Glitch transition flash at s01 -> s02 cut
  const glitchIntensity = interpolate(
    frame,
    [s02.startFrame - 6, s02.startFrame, s02.startFrame + 6],
    [0, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // CTA timing inside s05
  const ctaDelay = s05.startFrame + Math.min(24, Math.floor(s05.durationFrames * 0.25));
  const ctaReveal = interpolate(frame, [ctaDelay, ctaDelay + 18], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const ctaSpring = spring({
    frame: Math.max(0, frame - ctaDelay),
    fps,
    config: { damping: 14, mass: 0.65, stiffness: 130 },
  });
  const bgDimInS05 = interpolate(frame, [ctaDelay, ctaDelay + 18], [1, 0.2], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const endFade = interpolate(frame, [totalFrames - 8, totalFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Entrance springs per beat
  const s01Spring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
  const s02Spring = spring({ frame: Math.max(0, frame - s02.startFrame), fps, config: { damping: 14, mass: 0.65 } });
  const s03Spring = spring({ frame: Math.max(0, frame - s03.startFrame), fps, config: { damping: 14, mass: 0.65 } });
  const s04Spring = spring({ frame: Math.max(0, frame - s04.startFrame), fps, config: { damping: 14, mass: 0.65 } });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#040814",
        fontFamily: ASTRADE_THEME.typography.uiFont,
        opacity: endFade,
      }}
    >
      {/* Underlying 3D Pixar Animated Video Clips (Wan 2.1 Fun Camera) */}
      <div style={{ position: "absolute", inset: 0, opacity: inS05 ? bgDimInS05 : 1 }}>
        {beatList.map((b) => {
          const localF = frame - b.startFrame;
          const zoom = interpolate(localF, [0, b.durationFrames], [1.0, 1.045], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          // Cap consumed source duration <= 2.75s so 3.06s Wan 2.1 clips never hit EOF black frames
          const safeRate = Number(
            Math.min(b.rate, Math.max(0.48, 2.75 / Math.max(0.5, b.durationFrames / fps))).toFixed(3)
          );
          return (
            <Sequence key={b.key} from={b.startFrame} durationInFrames={b.durationFrames}>
              <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: "50% 45%" }}>
                <OffthreadVideo
                  src={staticFile(b.videoSrc)}
                  muted
                  playbackRate={safeRate}
                  style={{ width: "100%", height: "100%", objectFit: "cover" }}
                />
              </AbsoluteFill>
            </Sequence>
          );
        })}
      </div>

      {/* Top & Bottom Dark Readability Gradient Vignettes (Zero-Blur) */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 520,
          background: "linear-gradient(180deg, rgba(3,7,18,0.92) 0%, rgba(3,7,18,0.68) 55%, rgba(3,7,18,0) 100%)",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 620,
          background: "linear-gradient(0deg, rgba(3,7,18,0.94) 0%, rgba(3,7,18,0.65) 55%, rgba(3,7,18,0) 100%)",
          pointerEvents: "none",
        }}
      />

      {/* S01: Split-Screen Hook Overlays (0:00 - 0:03) */}
      {inS01 && (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          {/* Center cyan energy beam */}
          <div
            style={{
              position: "absolute",
              left: 538,
              top: 380,
              bottom: 240,
              width: 4,
              background: "linear-gradient(180deg, transparent 0%, #22d3ee 20%, #34d399 80%, transparent 100%)",
              boxShadow: "0 0 18px rgba(34, 211, 238, 0.85)",
            }}
          />

          {/* Main Dual Hook Banner */}
          <div
            style={{
              position: "absolute",
              top: 165,
              left: 55,
              right: 55,
              padding: "22px 28px",
              borderRadius: 24,
              backgroundColor: "rgba(6, 11, 24, 0.90)",
              border: "2px solid rgba(56, 189, 248, 0.55)",
              boxShadow: "0 20px 50px rgba(0,0,0,0.75)",
              textAlign: "center",
              transform: `scale(${interpolate(s01Spring, [0, 1], [0.92, 1])})`,
            }}
          >
            <div
              style={{
                fontSize: 22,
                fontWeight: 900,
                letterSpacing: 3,
                color: "#94a3b8",
                marginBottom: 8,
              }}
            >
              FIN DE AÑO
            </div>
            <div
              style={{
                fontFamily: ASTRADE_THEME.typography.headingFont,
                fontSize: 48,
                fontWeight: 900,
                lineHeight: 1.15,
                color: "#ffffff",
              }}
            >
              <span style={{ color: "#fbbf24" }}>¿TU MEMORIA...</span>
              <br />
              <span style={{ color: "#38bdf8" }}>O LOS DATOS?</span>
            </div>
          </div>

          {/* Left vs Right Headers */}
          <div
            style={{
              position: "absolute",
              top: 405,
              left: 44,
              width: 452,
              textAlign: "center",
              padding: "10px 14px",
              borderRadius: 14,
              backgroundColor: "rgba(69, 26, 3, 0.88)",
              border: "1.5px solid rgba(245, 158, 11, 0.65)",
              color: "#fde68a",
              fontSize: 24,
              fontWeight: 900,
            }}
          >
            TU MEMORIA
          </div>
          <div
            style={{
              position: "absolute",
              top: 405,
              right: 44,
              width: 452,
              textAlign: "center",
              padding: "10px 14px",
              borderRadius: 14,
              backgroundColor: "rgba(6, 40, 48, 0.88)",
              border: "1.5px solid rgba(34, 211, 238, 0.65)",
              color: "#a5f3fc",
              fontSize: 24,
              fontWeight: 900,
            }}
          >
            ASTRADE · DATOS
          </div>

          {/* Floating Left Euphoria Thought Pill */}
          <div
            style={{
              position: "absolute",
              top: 535,
              left: 48,
              maxWidth: 440,
              padding: "16px 22px",
              borderRadius: 22,
              backgroundColor: "#ffffff",
              border: "2.5px solid #10b981",
              boxShadow: "0 16px 36px rgba(0,0,0,0.65)",
              display: "flex",
              alignItems: "center",
              gap: 14,
              transform: `translateY(${Math.sin(frame * 0.14) * 5}px)`,
            }}
          >
            <CandleUpIcon size={36} />
            <div style={{ fontSize: 26, fontWeight: 900, color: "#0f172a", lineHeight: 1.15 }}>
              “¡Este año me fue genial!”
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* Rewind / Glitch Flash between s01 and s02 */}
      {glitchIntensity > 0.02 && (
        <AbsoluteFill style={{ pointerEvents: "none", opacity: glitchIntensity }}>
          <div style={{ position: "absolute", inset: 0, backgroundColor: "rgba(34, 211, 238, 0.28)" }} />
          <div
            style={{
              position: "absolute",
              top: 460,
              left: 0,
              right: 0,
              height: 36,
              backgroundColor: "rgba(244, 63, 94, 0.55)",
            }}
          />
          <div
            style={{
              position: "absolute",
              top: 960,
              left: 0,
              right: 0,
              height: 52,
              backgroundColor: "rgba(16, 185, 129, 0.45)",
            }}
          />
        </AbsoluteFill>
      )}

      {/* S02: Memory Bias Overlays (0:03 - 0:07) */}
      {inS02 && (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          <div
            style={{
              position: "absolute",
              top: 175,
              left: 65,
              right: 65,
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 16,
              transform: `scale(${interpolate(s02Spring, [0, 1], [0.92, 1])})`,
            }}
          >
            <div
              style={{
                padding: "9px 22px",
                borderRadius: 999,
                backgroundColor: "rgba(69, 26, 3, 0.90)",
                border: "2px solid #f59e0b",
                color: "#fde68a",
                fontSize: 24,
                fontWeight: 900,
                letterSpacing: 1.5,
              }}
            >
              31 DE DICIEMBRE · 10% EUFORIA
            </div>
            <div
              style={{
                padding: "20px 30px",
                borderRadius: 22,
                backgroundColor: "rgba(15, 23, 42, 0.90)",
                border: "2px solid rgba(251, 191, 36, 0.55)",
                textAlign: "center",
                fontFamily: ASTRADE_THEME.typography.headingFont,
                fontSize: 44,
                fontWeight: 900,
                lineHeight: 1.18,
                color: "#ffffff",
                boxShadow: "0 18px 44px rgba(0,0,0,0.75)",
              }}
            >
              “Solo recuerdas los <span style={{ color: "#fbbf24" }}>días buenos</span>”
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* S03: AsTrade Reality Diagnostic Panel (0:07 - 0:11) */}
      {inS03 && (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          <div
            style={{
              position: "absolute",
              top: 175,
              left: 65,
              right: 65,
              padding: "20px 28px",
              borderRadius: 22,
              backgroundColor: "rgba(6, 12, 26, 0.92)",
              border: "2px solid rgba(34, 211, 238, 0.65)",
              boxShadow: "0 20px 50px rgba(0,0,0,0.8)",
              transform: `scale(${interpolate(s03Spring, [0, 1], [0.92, 1])})`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 14 }}>
              <span style={{ fontSize: 22, fontWeight: 900, letterSpacing: 2, color: "#38bdf8" }}>
                AUDITORÍA DE FIN DE AÑO
              </span>
              <span
                style={{
                  padding: "5px 14px",
                  borderRadius: 999,
                  backgroundColor: "rgba(244, 63, 94, 0.2)",
                  border: "1.5px solid #f43f5e",
                  color: "#fda4af",
                  fontSize: 20,
                  fontWeight: 900,
                }}
              >
                90% SESGO
              </span>
            </div>

            <div style={{ display: "flex", gap: 16 }}>
              <div
                style={{
                  flex: 1,
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                  padding: "14px 18px",
                  borderRadius: 14,
                  backgroundColor: "rgba(127, 29, 29, 0.45)",
                  border: "1.5px solid rgba(244, 63, 94, 0.7)",
                }}
              >
                <CrossIcon size={28} />
                <span style={{ fontSize: 30, fontWeight: 900, color: "#ffffff" }}>Sobreoperar</span>
              </div>
              <div
                style={{
                  flex: 1,
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                  padding: "14px 18px",
                  borderRadius: 14,
                  backgroundColor: "rgba(127, 29, 29, 0.45)",
                  border: "1.5px solid rgba(244, 63, 94, 0.7)",
                }}
              >
                <CrossIcon size={28} />
                <span style={{ fontSize: 30, fontWeight: 900, color: "#ffffff" }}>FOMO</span>
              </div>
            </div>
          </div>

          {/* Crisp overlay shield covering the monitor's AI header + subtext in s03 */}
          <div
            style={{
              position: "absolute",
              top: 775,
              left: 448,
              width: 495,
              padding: "14px 20px",
              borderRadius: 14,
              backgroundColor: "#07101f",
              border: "1.5px solid rgba(56, 189, 248, 0.72)",
              boxShadow: "0 10px 26px rgba(0,0,0,0.65)",
              display: "flex",
              flexDirection: "column",
              gap: 6,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 21, fontWeight: 900, color: "#e0f2fe" }}>AsTrade · Diagnóstico</span>
              <span style={{ fontSize: 18, fontWeight: 800, color: "#fda4af" }}>Patrones repetidos</span>
            </div>
            <div style={{ fontSize: 17, fontWeight: 700, color: "#94a3b8" }}>
              Frecuencia de errores · Coste anual real
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* S04: Solution / Plan de Consistencia 2027 (0:11 - 0:15) */}
      {inS04 && (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          <div
            style={{
              position: "absolute",
              top: 175,
              left: 65,
              right: 65,
              padding: "22px 28px",
              borderRadius: 22,
              backgroundColor: "rgba(6, 18, 28, 0.92)",
              border: `2px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 20px 50px rgba(0,0,0,0.8), 0 0 32px rgba(16,185,129,0.28)",
              transform: `scale(${interpolate(s04Spring, [0, 1], [0.92, 1])})`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 10 }}>
              <CheckIcon size={26} />
              <span style={{ fontSize: 22, fontWeight: 900, letterSpacing: 1.5, color: ASTRADE_THEME.colors.emeraldLight }}>
                ROMPE EL CICLO
              </span>
            </div>
            <div
              style={{
                fontFamily: ASTRADE_THEME.typography.headingFont,
                fontSize: 44,
                fontWeight: 900,
                lineHeight: 1.15,
                color: "#ffffff",
              }}
            >
              Audita tus <span style={{ color: "#34d399" }}>decisiones.</span>
            </div>
          </div>

          {/* Crisp overlay shield covering the monitor's AI header + subtext in s04 */}
          <div
            style={{
              position: "absolute",
              top: 718,
              left: 452,
              width: 505,
              padding: "14px 20px",
              borderRadius: 14,
              backgroundColor: "#06131f",
              border: `1.5px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 10px 26px rgba(0,0,0,0.65)",
              display: "flex",
              flexDirection: "column",
              gap: 6,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
              <span style={{ fontSize: 22, fontWeight: 900, color: "#ffffff" }}>Plan de Consistencia 2027</span>
              <CheckIcon size={24} />
            </div>
            <div style={{ fontSize: 17, fontWeight: 700, color: "#a7f3d0" }}>
              Métricas auditadas · Ejecución disciplinada
            </div>
          </div>
        </AbsoluteFill>
      )}

      {/* S05: Closing Brand CTA (0:15 - 0:18+, safely above SubtitlePillOverlay at y=1355) */}
      {ctaReveal > 0.02 && (
        <div
          style={{
            position: "absolute",
            top: 390,
            left: 85,
            right: 85,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
            gap: 28,
            opacity: ctaReveal,
            transform: `scale(${interpolate(ctaSpring, [0, 1], [0.88, 1])})`,
            pointerEvents: "none",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
            <AsTradeLogoMark size={120} delay={ctaDelay} gradientId="astrade_grad_mvd_cta" showPulseRing />
            <div style={{ textAlign: "left" }}>
              <div
                style={{
                  fontFamily: ASTRADE_THEME.typography.headingFont,
                  fontSize: 64,
                  fontWeight: 900,
                  letterSpacing: -1.5,
                  lineHeight: 1,
                  color: "#ffffff",
                }}
              >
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

          <h2
            style={{
              margin: 0,
              fontFamily: ASTRADE_THEME.typography.headingFont,
              fontSize: 48,
              fontWeight: 900,
              lineHeight: 1.18,
              color: "#ffffff",
              maxWidth: 900,
            }}
          >
            Deja de adivinar.
            <br />
            Empieza a medir en AsTrade.
          </h2>

          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 12,
              padding: "26px 52px",
              borderRadius: 24,
              backgroundColor: ASTRADE_THEME.colors.backgroundBase,
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 20px 55px rgba(0, 0, 0, 0.85), 0 0 36px rgba(16, 185, 129, 0.45)",
            }}
          >
            <div style={{ fontSize: 28, fontWeight: 900, letterSpacing: 2.5, color: ASTRADE_THEME.colors.emeraldLight }}>
              LINK EN BIO
            </div>
            <div style={{ fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 44, fontWeight: 800, color: "#ffffff" }}>
              {ASTRADE_THEME.brand.url}
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
