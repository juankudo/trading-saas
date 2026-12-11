import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneBFOfferShowcaseProps = {
  durationFrames: number;
};

export const SceneBFOfferShowcase: React.FC<SceneBFOfferShowcaseProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beat1End = Math.round(durationFrames * 0.52);
  const beat: 1 | 2 = frame < beat1End ? 1 : 2;
  const beatStart = beat === 1 ? 0 : beat1End;
  const beatDur = beat === 1 ? beat1End : Math.max(1, durationFrames - beat1End);
  const localF = Math.max(0, frame - beatStart);
  const s = spring({ frame: localF, fps, config: { damping: 14, mass: 0.6, stiffness: 120 } });

  const zoom = interpolate(localF, [0, beatDur], [1.0, 1.07], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cursorX = interpolate(localF, [8, Math.max(18, beatDur - 12)], [210, 620], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cursorY = interpolate(localF, [8, Math.max(18, beatDur - 12)], [250, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(12, durationFrames - 10), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const active =
    beat === 1
      ? {
          badge: "BLACK FRIDAY · CIERRA 23:59 CET",
          title: "Mensual $20 · Trimestral $56 · Anual $200",
          img: "screenshots/bf_last_hours/bf_pricing_cards.png",
          rotateY: -3,
        }
      : {
          badge: "ACCESO PRO COMPLETO · $0 HOY",
          title: "Bitácora, Backtesting y Control de Riesgo",
          img: "screenshots/bf_last_hours/bf_app_dashboard.png",
          rotateY: 3,
        };

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      <div
        style={{
          position: "absolute",
          top: 265,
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
            padding: "9px 24px",
            borderRadius: 999,
            border: "2px solid rgba(16, 185, 129, 0.6)",
            backgroundColor: "rgba(16, 185, 129, 0.16)",
            color: ASTRADE_THEME.colors.emeraldLight,
            fontSize: 24,
            fontWeight: 900,
            letterSpacing: "0.08em",
          }}
        >
          {active.badge}
        </div>
        <h2
          style={{
            margin: 0,
            color: ASTRADE_THEME.colors.textPrimary,
            fontFamily: ASTRADE_THEME.typography.headingFont,
            fontSize: 44,
            fontWeight: 900,
            textAlign: "center",
          }}
        >
          {active.title}
        </h2>
      </div>

      <div
        style={{
          position: "absolute",
          top: 480,
          left: 65,
          right: 65,
          height: 705,
          perspective: 1300,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 880,
            maxHeight: 680,
            borderRadius: 24,
            overflow: "hidden",
            border: `3px solid ${ASTRADE_THEME.colors.emerald}`,
            boxShadow: "0 28px 60px rgba(0,0,0,0.82)",
            position: "relative",
            transform: `scale(${interpolate(s, [0, 1], [0.92, 1])}) rotateY(${active.rotateY}deg)`,
          }}
        >
          <Img
            src={staticFile(active.img)}
            style={{ width: "100%", display: "block", transform: `scale(${zoom})`, transformOrigin: "center center" }}
          />
          <svg
            width="46"
            height="46"
            viewBox="0 0 24 24"
            style={{ position: "absolute", left: cursorX, top: cursorY, pointerEvents: "none" }}
          >
            <path d="M4 2l16 10-7 2-3 7z" fill="#10b981" stroke="#ffffff" strokeWidth="1.5" />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};
