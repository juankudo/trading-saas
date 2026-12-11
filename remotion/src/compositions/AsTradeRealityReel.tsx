import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { OutroPainCompact } from "../components/OutroPainCompact";
import { SceneRealityProblem25D } from "../components/SceneRealityProblem25D";
import { SceneRealityShowcase } from "../components/SceneRealityShowcase";
import { SceneRealityTruth25D } from "../components/SceneRealityTruth25D";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/realityReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type RealityReelTimeline = {
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  durationSeconds: number;
  audioSrc: string;
  acts: {
    problem: { startFrame: number; durationFrames: number; errorLocalFrame: number };
    reality: { startFrame: number; durationFrames: number; unlockLocalFrame: number };
    showcase: { startFrame: number; durationFrames: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as RealityReelTimeline;

export const AsTradeRealityReel: React.FC<{ timeline?: RealityReelTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.acts.problem.durationFrames}>
          <SceneRealityProblem25D
            durationFrames={timeline.acts.problem.durationFrames}
            errorLocalFrame={timeline.acts.problem.errorLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.reality.durationFrames}>
          <SceneRealityTruth25D
            durationFrames={timeline.acts.reality.durationFrames}
            unlockLocalFrame={timeline.acts.reality.unlockLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <SceneRealityShowcase durationFrames={timeline.acts.showcase.durationFrames} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroPainCompact headline="No te falta estrategia. Te falta verte." />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
