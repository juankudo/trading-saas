import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { SceneJanuaryWallCinematic } from "../components/SceneJanuaryWallCinematic";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/januaryWallTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type JanuaryWallTimeline = {
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  durationSeconds: number;
  audioSrc: string;
  beats: {
    hook: { startFrame: number; durationFrames: number };
    break: { startFrame: number; durationFrames: number };
    resolve: { startFrame: number; durationFrames: number };
    cta: { startFrame: number; durationFrames: number };
  };
  sfxCues: { id: string; frame: number; file: string }[];
  subtitles: {
    id: number;
    act: string;
    startFrame: number;
    endFrame: number;
    text: string;
    words: { text: string; startFrame: number; endFrame: number }[];
  }[];
};

const DEFAULT_TIMELINE = defaultTimelineJson as JanuaryWallTimeline;

export const AsTradeJanuaryWallReel: React.FC<{ timeline?: JanuaryWallTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />
      <SceneJanuaryWallCinematic timeline={timeline} />
      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
