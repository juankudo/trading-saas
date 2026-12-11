import React from "react";
import { useCurrentFrame } from "remotion";
import type { CalcReelTimeline } from "../compositions/AsTradeCalcReel";
import { ASTRADE_THEME } from "../theme";

export type SubtitleOverlayProps = {
  timeline: CalcReelTimeline;
};

export const SubtitleOverlay: React.FC<SubtitleOverlayProps> = ({
  timeline,
}) => {
  const frame = useCurrentFrame();

  const bodyStart = timeline.introFrames;
  const bodyEnd = timeline.totalFrames - timeline.outroFrames;

  if (frame < bodyStart || frame >= bodyEnd) {
    return null;
  }

  const activeCue = timeline.subtitles.find(
    (cue) => frame >= cue.startFrame && frame <= cue.endFrame
  );

  if (!activeCue) {
    return null;
  }

  const isErrorCue =
    activeCue.act === "problem" &&
    frame >= timeline.acts.problem.startFrame + timeline.acts.problem.errorLocalFrame;

  const pillBorderColor = isErrorCue
    ? "rgba(244, 63, 94, 0.65)"
    : "rgba(16, 185, 129, 0.48)";

  const activeWordColor = isErrorCue
    ? ASTRADE_THEME.colors.rose
    : ASTRADE_THEME.colors.emeraldLight;

  const activeWordGlow = isErrorCue
    ? "0 0 18px rgba(244, 63, 94, 0.55)"
    : "0 0 18px rgba(16, 185, 129, 0.5)";

  return (
    <div
      style={{
        position: "absolute",
        left: ASTRADE_THEME.video.safeSides,
        top: 1215,
        width: ASTRADE_THEME.video.width - ASTRADE_THEME.video.safeSides * 2,
        height: 225,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 50,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          backgroundColor: "rgba(11, 15, 25, 0.94)",
          border: `1.5px solid ${pillBorderColor}`,
          borderRadius: 22,
          padding: "20px 32px",
          maxWidth: 890,
          boxShadow: "0 16px 40px rgba(0, 0, 0, 0.72)",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: "8px 14px",
          fontFamily: ASTRADE_THEME.typography.headingFont,
          fontSize: 46,
          fontWeight: 800,
          lineHeight: 1.22,
          textAlign: "center",
        }}
      >
        {activeCue.words.map((word, idx) => {
          const isActive = frame >= word.startFrame && frame <= word.endFrame;
          const isSpoken = frame > word.endFrame;

          const color = isActive
            ? activeWordColor
            : isSpoken
              ? ASTRADE_THEME.colors.textPrimary
              : "#cbd5e1";

          return (
            <span
              key={`${activeCue.id}-${idx}-${word.text}`}
              style={{
                display: "inline-block",
                color,
                transform: isActive ? "scale(1.08)" : "scale(1)",
                transformOrigin: "center bottom",
                textShadow: isActive ? activeWordGlow : "none",
              }}
            >
              {word.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};
