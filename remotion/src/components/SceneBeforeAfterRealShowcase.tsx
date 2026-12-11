import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneBeforeAfterRealShowcaseProps = {
  durationFrames: number;
};

export const SceneBeforeAfterRealShowcase: React.FC<SceneBeforeAfterRealShowcaseProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beat1End = Math.round(durationFrames * 0.34);
  const beat2End = Math.round(durationFrames * 0.68);
  const beat: 1 | 2 | 3 = frame < beat1End ? 1 : frame < beat2End ? 2 : 3;

  const beatStart = beat === 1 ? 0 : beat === 2 ? beat1End : beat2End;
  const beatDur = beat === 1 ? beat1End : beat === 2 ? beat2End - beat1End : Math.max(1, durationFrames - beat2End);
  const localF = Math.max(0, frame - beatStart);
  const s = spring({ frame: localF, fps, config: { damping: 14, mass: 0.6, stiffness: 120 } });

  const zoom = interpolate(localF, [0, beatDur], [1.0, 1.06], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cursorX = interpolate(localF, [8, Math.max(18, beatDur - 12)], [210, 620], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cursorY = interpolate(localF, [8, Math.max(18, beatDur - 12)], [270, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(12, durationFrames - 10), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const config: Record<1 | 2 | 3, { badge: string; title: string; img: string; rotateY: number }> = {
    1: {
      badge: "DASHBOARD · EFECTIVIDAD POR SESIÓN",
      title: "Descubre exactamente en qué horario ganas",
      img: "screenshots/before_after/ba_dashboard_session.png",
      rotateY: -4,
    },
    2: {
      badge: "BITÁCORA PRO · HISTORIAL Y NOTAS",
      title: "Detecta cada error antes de repetirlo",
      img: "screenshots/before_after/ba_journal_errors.png",
      rotateY: 4,
    },
    3: {
      badge: "METAS & REGLAS · LÍMITE DIARIO",
      title: "Sabes con precisión cuándo tienes que parar",
      img: "screenshots/before_after/ba_goals_limits.png",
      rotateY: -3,
    },
  };

  const active = config[beat];

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      <div
        style={{
          position: "absolute",
          top: 245,
          left: 90,
          right: 90,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 12,
        }}
      >
        <div
          style={{
            padding: "8px 20px",
            borderRadius: 999,
            border: "1.5px solid rgba(16, 185, 129, 0.55)",
            backgroundColor: "rgba(16, 185, 129, 0.14)",
            color: ASTRADE_THEME.colors.emeraldLight,
            fontSize: 22,
            fontWeight: 800,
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
            fontSize: 42,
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
          left: 70,
          right: 70,
          height: 780,
          perspective: 1300,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 880,
            borderRadius: 24,
            overflow: "hidden",
            border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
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
            width="42"
            height="42"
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
