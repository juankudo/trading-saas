import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { OutroPainCompact } from "../components/OutroPainCompact";
import { SceneNewYearDiscipline25D } from "../components/SceneNewYearDiscipline25D";
import { SceneNewYearOldCycle25D } from "../components/SceneNewYearOldCycle25D";
import { SceneNewYearShowcase } from "../components/SceneNewYearShowcase";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/newYearReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type NewYearReelTimeline = {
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
    discipline: { startFrame: number; durationFrames: number; unlockLocalFrame: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as NewYearReelTimeline;

export const AsTradeNewYearReel: React.FC<{ timeline?: NewYearReelTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.acts.problem.durationFrames}>
          <SceneNewYearOldCycle25D
            durationFrames={timeline.acts.problem.durationFrames}
            errorLocalFrame={timeline.acts.problem.errorLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.discipline.durationFrames}>
          <SceneNewYearDiscipline25D
            durationFrames={timeline.acts.discipline.durationFrames}
            unlockLocalFrame={timeline.acts.discipline.unlockLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <SceneNewYearShowcase durationFrames={timeline.acts.showcase.durationFrames} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroPainCompact
            headline="Rompe el ciclo este año en AsTrade."
            ctaLabel="EMPIEZA HOY EN"
            brandUrl={ASTRADE_THEME.brand.url}
            offerText="BITÁCORA PRO · DISCIPLINA REAL"
          />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
