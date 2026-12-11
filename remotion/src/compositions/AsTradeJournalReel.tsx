import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { SceneJournalDiscovery25D } from "../components/SceneJournalDiscovery25D";
import { SceneJournalProblem25D } from "../components/SceneJournalProblem25D";
import { SceneJournalRealShowcase } from "../components/SceneJournalRealShowcase";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/journalReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";
import { IntroAnimada } from "./IntroAnimada";
import { OutroAnimada } from "./OutroAnimada";

export type JournalReelTimeline = {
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
    discovery: { startFrame: number; durationFrames: number; switchLocalFrame: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as JournalReelTimeline;

export const AsTradeJournalReel: React.FC<{ timeline?: JournalReelTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.introFrames}>
          <IntroAnimada
            eyebrow="BITÁCORA PRO MULTIPLATAFORMA"
            headline="Matemática > Emoción"
            subheadline="Del caos manual a la rentabilidad medible"
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.problem.durationFrames}>
          <SceneJournalProblem25D
            durationFrames={timeline.acts.problem.durationFrames}
            errorLocalFrame={timeline.acts.problem.errorLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.discovery.durationFrames}>
          <SceneJournalDiscovery25D
            durationFrames={timeline.acts.discovery.durationFrames}
            switchLocalFrame={timeline.acts.discovery.switchLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <SceneJournalRealShowcase durationFrames={timeline.acts.showcase.durationFrames} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroAnimada
            headline="Deja de operar a ciegas."
            subheadline="Multiplataforma · Múltiples cuentas · Para principiantes y expertos"
          />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
