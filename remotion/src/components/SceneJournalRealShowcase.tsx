import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";
import { CyberGridBackground } from "./CyberGridBackground";

export type SceneJournalRealShowcaseProps = {
  durationFrames: number;
};

export const SceneJournalRealShowcase: React.FC<SceneJournalRealShowcaseProps> = ({ durationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beat1End = Math.round(durationFrames * 0.32);
  const beat2End = Math.round(durationFrames * 0.66);
  const beat: 1 | 2 | 3 = frame < beat1End ? 1 : frame < beat2End ? 2 : 3;

  const beatStart = beat === 1 ? 0 : beat === 2 ? beat1End : beat2End;
  const localF = Math.max(0, frame - beatStart);
  const s = spring({ frame: localF, fps, config: { damping: 14, mass: 0.6, stiffness: 120 } });

  const entryOpacity = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const exitOpacity = interpolate(frame, [Math.max(12, durationFrames - 12), durationFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const titles: Record<1 | 2 | 3, { badge: string; title: string }> = {
    1: { badge: "APP REAL · REGISTRO EN SEGUNDOS", title: "Ingresa cada entrada sin fricción" },
    2: { badge: "100% MULTIPLATAFORMA (PC & MÓVIL)", title: "Tus métricas reales en cualquier lugar" },
    3: { badge: "PRINCIPIANTES Y EXPERTOS", title: "Agrupa cuentas y sigue varios balances" },
  };

  return (
    <AbsoluteFill style={{ opacity: entryOpacity * exitOpacity, fontFamily: ASTRADE_THEME.typography.uiFont }}>
      <CyberGridBackground />

      {/* Header */}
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
          {titles[beat].badge}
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
          {titles[beat].title}
        </h2>
      </div>

      {/* Real App Captures in 2.5D Frame */}
      <div
        style={{
          position: "absolute",
          top: 430,
          left: 80,
          right: 80,
          height: 780,
          perspective: 1300,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {beat === 1 && (
          <div
            style={{
              width: 820,
              borderRadius: 24,
              overflow: "hidden",
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 28px 60px rgba(0,0,0,0.8)",
              transform: `scale(${interpolate(s, [0, 1], [0.92, 1])}) rotateY(-4deg)`,
            }}
          >
            <Img src={staticFile("screenshots/journal/journal_trade_entry.png")} style={{ width: "100%", display: "block" }} />
          </div>
        )}

        {beat === 2 && (
          <div
            style={{
              width: 900,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 20,
              transform: `scale(${interpolate(s, [0, 1], [0.92, 1])})`,
            }}
          >
            <div
              style={{
                width: 610,
                borderRadius: 20,
                overflow: "hidden",
                border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
                boxShadow: "0 24px 50px rgba(0,0,0,0.8)",
                transform: "rotateY(6deg)",
              }}
            >
              <Img src={staticFile("screenshots/journal/journal_metrics_desktop.png")} style={{ width: "100%", display: "block" }} />
            </div>
            <div
              style={{
                width: 250,
                borderRadius: 28,
                overflow: "hidden",
                border: `3px solid ${ASTRADE_THEME.colors.cyan}`,
                boxShadow: "0 24px 50px rgba(0,0,0,0.85)",
                transform: "rotateY(-8deg)",
              }}
            >
              <Img src={staticFile("screenshots/journal/journal_metrics_mobile.png")} style={{ width: "100%", display: "block" }} />
            </div>
          </div>
        )}

        {beat === 3 && (
          <div
            style={{
              width: 880,
              borderRadius: 24,
              overflow: "hidden",
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 28px 60px rgba(0,0,0,0.8)",
              transform: `scale(${interpolate(s, [0, 1], [0.92, 1])}) rotateY(4deg)`,
            }}
          >
            <Img src={staticFile("screenshots/journal/journal_multiaccount_groups.png")} style={{ width: "100%", display: "block" }} />
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
