import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { SceneStagnantBreakthrough25D } from "../components/SceneStagnantBreakthrough25D";
import { SceneStagnantProblem25D } from "../components/SceneStagnantProblem25D";
import { SceneStagnantRealShowcase } from "../components/SceneStagnantRealShowcase";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/stagnantReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";
import { IntroAnimada } from "./IntroAnimada";
import { OutroAnimada } from "./OutroAnimada";

export type StagnantReelTimeline = {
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
    breakthrough: { startFrame: number; durationFrames: number; unlockLocalFrame: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as StagnantReelTimeline;

export const AsTradeStagnantReel: React.FC<{ timeline?: StagnantReelTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.introFrames}>
          <IntroAnimada
            eyebrow="ESTÁNDAR CUANTITATIVO DE TRADING"
            headline="Matemática > Emoción"
            subheadline="Sal del estancamiento en evaluaciones y escala con datos"
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.problem.durationFrames}>
          <SceneStagnantProblem25D
            durationFrames={timeline.acts.problem.durationFrames}
            errorLocalFrame={timeline.acts.problem.errorLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.breakthrough.durationFrames}>
          <SceneStagnantBreakthrough25D
            durationFrames={timeline.acts.breakthrough.durationFrames}
            unlockLocalFrame={timeline.acts.breakthrough.unlockLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <SceneStagnantRealShowcase durationFrames={timeline.acts.showcase.durationFrames} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroAnimada
            headline="Rompe el bucle hoy."
            subheadline="Control de Drawdown · Backtesting Pro · Métricas Reales"
          />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
