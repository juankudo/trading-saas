import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { SceneMemoryVsDataCinematic } from "../components/SceneMemoryVsDataCinematic";
import { SubtitlePillOverlay } from "../components/SubtitlePillOverlay";
import defaultTimelineJson from "../data/memoryVsDataTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type MemoryVsDataBeat = {
  startFrame: number;
  durationFrames: number;
  videoSrc: string;
};

export type MemoryVsDataTimeline = {
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  durationSeconds: number;
  audioSrc: string;
  beats: {
    s01: MemoryVsDataBeat;
    s02: MemoryVsDataBeat;
    s03: MemoryVsDataBeat;
    s04: MemoryVsDataBeat;
    s05: MemoryVsDataBeat;
  };
  subtitles: {
    id: number;
    act: string;
    startFrame: number;
    endFrame: number;
    text: string;
    words: { text: string; startFrame: number; endFrame: number }[];
  }[];
};

const DEFAULT_TIMELINE = defaultTimelineJson as MemoryVsDataTimeline;

export const AsTradeMemoryVsDataReel: React.FC<{ timeline?: MemoryVsDataTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />
      <SceneMemoryVsDataCinematic timeline={timeline} />
      <SubtitlePillOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
