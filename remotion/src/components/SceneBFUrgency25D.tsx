import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneBFUrgency25DProps = {
  durationFrames: number;
  flipLocalFrame: number;
};

export const SceneBFUrgency25D: React.FC<SceneBFUrgency25DProps> = ({
  durationFrames,
  flipLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const entryOpacity = interpolate(frame, [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(15, durationFrames - 10), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const cardSpring = spring({ frame, fps, config: { damping: 14, mass: 0.65, stiffness: 120 } });
  const isOfferPhase = frame >= flipLocalFrame;
  const elapsedSecs = Math.floor(frame / fps);
  const secsLeft = Math.max(0, 59 - (elapsedSecs % 60));
  const clockStr = `23:59 CET · ${String(secsLeft).padStart(2, "0")}s`;

  const pulseScale = 1 + 0.025 * Math.sin(frame * 0.25);

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      {/* Top XL Urgency Header */}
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
            border: "2px solid rgba(244, 63, 94, 0.7)",
            backgroundColor: "rgba(244, 63, 94, 0.18)",
            color: "#fda4af",
            fontSize: 25,
            fontWeight: 900,
            letterSpacing: "0.08em",
            transform: `scale(${pulseScale})`,
          }}
        >
          ÚLTIMAS HORAS · BLACK FRIDAY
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
          {isOfferPhase ? (
            <>
              20% OFF en todos los planes +{" "}
              <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>7 días gratis</span>
            </>
          ) : (
            <>
              Hoy <span style={{ color: ASTRADE_THEME.colors.rose }}>23:59 hora España</span> termina todo
            </>
          )}
        </h2>
      </div>

      {/* Central XL Countdown & Offer Stage */}
      <div
        style={{
          position: "absolute",
          top: 470,
          left: 80,
          right: 80,
          height: 710,
          perspective: 1200,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
          transform: `scale(${interpolate(cardSpring, [0, 1], [0.92, 1])})`,
        }}
      >
        {/* Countdown Card */}
        <div
          style={{
            width: "100%",
            borderRadius: 26,
            backgroundColor: "#0f172a",
            border: `3px solid ${ASTRADE_THEME.colors.rose}`,
            boxShadow: "0 24px 60px rgba(0,0,0,0.82)",
            padding: "28px 30px",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 12,
          }}
        >
          <div style={{ color: "#fda4af", fontSize: 24, fontWeight: 900, letterSpacing: "0.08em" }}>
            CIERRE DEFINITIVO HOY
          </div>
          <div
            style={{
              fontFamily: ASTRADE_THEME.typography.monoFont,
              fontSize: 56,
              fontWeight: 900,
              color: "#ffffff",
              letterSpacing: 1,
            }}
          >
            {clockStr}
          </div>
          <div style={{ color: ASTRADE_THEME.colors.amber, fontSize: 25, fontWeight: 800 }}>
            ⏳ España (CET) · 7 de Diciembre
          </div>
        </div>

        {/* 2 Wide XL Offer Cards */}
        <div style={{ display: "flex", gap: 18, width: "100%" }}>
          <div
            style={{
              flex: 1,
              padding: "22px 20px",
              borderRadius: 22,
              backgroundColor: "rgba(16, 185, 129, 0.14)",
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              textAlign: "center",
            }}
          >
            <div style={{ color: ASTRADE_THEME.colors.emeraldLight, fontSize: 24, fontWeight: 900 }}>
              DESCUENTO ACTIVO
            </div>
            <div style={{ color: "#ffffff", fontSize: 44, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 6 }}>
              20% OFF
            </div>
            <div style={{ color: "#cbd5e1", fontSize: 22, fontWeight: 700, marginTop: 6 }}>
              Desde $20/mes
            </div>
          </div>

          <div
            style={{
              flex: 1,
              padding: "22px 20px",
              borderRadius: 22,
              backgroundColor: "rgba(245, 158, 11, 0.14)",
              border: `2.5px solid ${ASTRADE_THEME.colors.amber}`,
              textAlign: "center",
            }}
          >
            <div style={{ color: "#fde68a", fontSize: 24, fontWeight: 900 }}>
              PRUEBA SIN RIESGO
            </div>
            <div style={{ color: "#ffffff", fontSize: 44, fontWeight: 900, fontFamily: ASTRADE_THEME.typography.monoFont, marginTop: 6 }}>
              7 DÍAS
            </div>
            <div style={{ color: "#fde68a", fontSize: 22, fontWeight: 800, marginTop: 6 }}>
              $0 HOY · Cancela 1 clic
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
