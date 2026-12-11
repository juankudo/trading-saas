import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { OutroPainCompact } from "../components/OutroPainCompact";
import { ScenePainDiagnosis25D } from "../components/ScenePainDiagnosis25D";
import { ScenePainProblem25D } from "../components/ScenePainProblem25D";
import { ScenePainRealShowcase } from "../components/ScenePainRealShowcase";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/painReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type PainReelTimeline = {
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
    diagnosis: { startFrame: number; durationFrames: number; unlockLocalFrame: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as PainReelTimeline;

export const AsTradePainReel: React.FC<{ timeline?: PainReelTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.acts.problem.durationFrames}>
          <ScenePainProblem25D
            durationFrames={timeline.acts.problem.durationFrames}
            errorLocalFrame={timeline.acts.problem.errorLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.diagnosis.durationFrames}>
          <ScenePainDiagnosis25D
            durationFrames={timeline.acts.diagnosis.durationFrames}
            unlockLocalFrame={timeline.acts.diagnosis.unlockLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <ScenePainRealShowcase durationFrames={timeline.acts.showcase.durationFrames} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroPainCompact />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
