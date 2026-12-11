import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneRealityShowcaseProps = {
  durationFrames: number;
};

export const SceneRealityShowcase: React.FC<SceneRealityShowcaseProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beat1End = Math.round(durationFrames * 0.34);
  const beat2End = Math.round(durationFrames * 0.68);
  const beat: 1 | 2 | 3 = frame < beat1End ? 1 : frame < beat2End ? 2 : 3;

  const beatStart = beat === 1 ? 0 : beat === 2 ? beat1End : beat2End;
  const beatDur = beat === 1 ? beat1End : beat === 2 ? beat2End - beat1End : Math.max(1, durationFrames - beat2End);
  const localF = Math.max(0, frame - beatStart);
  const s = spring({ frame: localF, fps, config: { damping: 14, mass: 0.6, stiffness: 120 } });

  const zoom = interpolate(localF, [0, beatDur], [1.0, 1.07], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cursorX = interpolate(localF, [8, Math.max(18, beatDur - 12)], [210, 630], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cursorY = interpolate(localF, [8, Math.max(18, beatDur - 12)], [260, 170], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(12, durationFrames - 10), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const config: Record<1 | 2 | 3, { badge: string; title: string; img: string; rotateY: number }> = {
    1: {
      badge: "DASHBOARD · TU REALIDAD",
      title: "Curva real y sesiones rentables",
      img: "screenshots/reality/reality_dashboard_truth.png",
      rotateY: -3,
    },
    2: {
      badge: "BITÁCORA PRO · PATRONES",
      title: "Por qué ganas un día y pierdes otro",
      img: "screenshots/reality/reality_journal_swings.png",
      rotateY: 3,
    },
    3: {
      badge: "CONTROL DE RIESGO · EN VIVO",
      title: "Límites claros antes de sobreoperar",
      img: "screenshots/reality/reality_goals_control.png",
      rotateY: -2,
    },
  };

  const active = config[beat];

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
            fontSize: 46,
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
          top: 430,
          left: 65,
          right: 65,
          height: 755,
          perspective: 1300,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 900,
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
