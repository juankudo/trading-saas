import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneNewYearShowcaseProps = {
  durationFrames: number;
};

type BeatConfig = {
  badge: string;
  title: string;
  img: string;
  rotateY: number;
  cursorFrom: [number, number];
  cursorTo: [number, number];
};

export const SceneNewYearShowcase: React.FC<SceneNewYearShowcaseProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beat1End = Math.round(durationFrames * 0.34);
  const beat2End = Math.round(durationFrames * 0.68);
  const beat: 1 | 2 | 3 = frame < beat1End ? 1 : frame < beat2End ? 2 : 3;

  const beatStart = beat === 1 ? 0 : beat === 2 ? beat1End : beat2End;
  const beatDur = beat === 1 ? beat1End : beat === 2 ? beat2End - beat1End : Math.max(1, durationFrames - beat2End);
  const localF = Math.max(0, frame - beatStart);
  const s = spring({ frame: localF, fps, config: { damping: 14, mass: 0.6, stiffness: 120 } });

  const zoom = interpolate(localF, [0, beatDur], [1.0, 1.03], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exitOpacity = interpolate(frame, [Math.max(12, durationFrames - 10), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const config: Record<1 | 2 | 3, BeatConfig> = {
    1: {
      badge: "DASHBOARD · CURVA Y SESIONES",
      title: "Mide tu progreso real desde el día uno",
      img: "screenshots/new_year/ny_dashboard_discipline.png",
      rotateY: -3,
      cursorFrom: [210, 260],
      cursorTo: [640, 180],
    },
    2: {
      badge: "BITÁCORA PRO · DISCIPLINA DIARIA",
      title: "Cada registro evita repetir viejos errores",
      img: "screenshots/new_year/ny_journal_notes.png",
      rotateY: 3,
      cursorFrom: [620, 220],
      cursorTo: [240, 360],
    },
    3: {
      badge: "METAS & REGLAS · ROMPE EL CICLO",
      title: "Límites claros para cumplir cada objetivo",
      img: "screenshots/new_year/ny_goals_rules.png",
      rotateY: -2,
      cursorFrom: [250, 320],
      cursorTo: [610, 210],
    },
  };

  const active = config[beat];
  const cursorX = interpolate(localF, [8, Math.max(18, beatDur - 12)], [active.cursorFrom[0], active.cursorTo[0]], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const cursorY = interpolate(localF, [8, Math.max(18, beatDur - 12)], [active.cursorFrom[1], active.cursorTo[1]], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      {/* Mobile-First XL Header */}
      <div
        style={{
          position: "absolute",
          top: 280,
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
            padding: "8px 24px",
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
            fontSize: 48,
            fontWeight: 900,
            textAlign: "center",
            lineHeight: 1.12,
          }}
        >
          {active.title}
        </h2>
      </div>

      {/* Stage 2.5D Screenshot Frame (Zero-Blur, No Clipping) */}
      <div
        style={{
          position: "absolute",
          top: 455,
          left: 65,
          right: 65,
          height: 735,
          perspective: 1200,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 900,
            height: 680,
            backgroundColor: ASTRADE_THEME.colors.backgroundBase,
            borderRadius: 24,
            overflow: "hidden",
            border: `3px solid ${ASTRADE_THEME.colors.emerald}`,
            boxShadow: "0 28px 60px rgba(0, 0, 0, 0.82)",
            position: "relative",
            transform: `scale(${interpolate(s, [0, 1], [0.92, 1])}) rotateY(${active.rotateY}deg)`,
          }}
        >
          <Img
            src={staticFile(active.img)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "contain",
              display: "block",
              transform: `scale(${zoom})`,
              transformOrigin: "center center",
            }}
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
