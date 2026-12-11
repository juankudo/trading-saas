import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { SceneLabyrinthCinematic } from "../components/SceneLabyrinthCinematic";
import { SubtitlePillOverlay } from "../components/SubtitlePillOverlay";
import defaultTimelineJson from "../data/labyrinthReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type LabyrinthReelTimeline = {
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  durationSeconds: number;
  audioSrc: string;
  beats: {
    torches: { startFrame: number; durationFrames: number };
    scan: { startFrame: number; durationFrames: number };
    exit: { startFrame: number; durationFrames: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as LabyrinthReelTimeline;

export const AsTradeLabyrinthReel: React.FC<{ timeline?: LabyrinthReelTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />
      <SceneLabyrinthCinematic timeline={timeline} />
      <SubtitlePillOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
