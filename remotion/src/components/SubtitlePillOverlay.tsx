import React from "react";
import { useCurrentFrame } from "remotion";
import type { CalcReelTimeline } from "../compositions/AsTradeCalcReel";
import { ASTRADE_THEME } from "../theme";

export type SubtitlePillOverlayProps = {
  timeline: CalcReelTimeline;
};

export const SubtitlePillOverlay: React.FC<SubtitlePillOverlayProps> = ({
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

  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        top: 1355,
        width: 960,
        height: 120,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 50,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "nowrap",
          justifyContent: "center",
          alignItems: "center",
          gap: 14,
          fontFamily: ASTRADE_THEME.typography.headingFont,
          fontSize: 54,
          fontWeight: 800,
          lineHeight: 1.15,
          textAlign: "center",
          whiteSpace: "nowrap",
        }}
      >
        {activeCue.words.map((word, idx) => {
          const isActive = frame >= word.startFrame && frame <= word.endFrame;
          const isSpoken = frame > word.endFrame;

          return (
            <span
              key={`${activeCue.id}-${idx}-${word.text}`}
              style={{
                display: "inline-block",
                color: isActive ? "#ffffff" : isSpoken ? "#ffffff" : "#e2e8f0",
                backgroundColor: isActive ? ASTRADE_THEME.colors.emerald : "transparent",
                padding: isActive ? "5px 20px" : "5px 2px",
                borderRadius: 12,
                boxShadow: isActive ? "0 8px 26px rgba(16, 185, 129, 0.50)" : "none",
                textShadow: isActive ? "none" : "0 4px 16px rgba(0, 0, 0, 0.92)",
                transform: isActive ? "scale(1.04)" : "scale(1)",
                transformOrigin: "center center",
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
