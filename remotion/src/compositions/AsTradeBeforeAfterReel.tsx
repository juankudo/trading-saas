import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { OutroPainCompact } from "../components/OutroPainCompact";
import { SceneAfter25D } from "../components/SceneAfter25D";
import { SceneBefore25D } from "../components/SceneBefore25D";
import { SceneBeforeAfterRealShowcase } from "../components/SceneBeforeAfterRealShowcase";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/beforeAfterReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type BeforeAfterReelTimeline = {
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  durationSeconds: number;
  audioSrc: string;
  acts: {
    before: { startFrame: number; durationFrames: number; doubtLocalFrame: number };
    after: { startFrame: number; durationFrames: number; unlockLocalFrame: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as BeforeAfterReelTimeline;

export const AsTradeBeforeAfterReel: React.FC<{ timeline?: BeforeAfterReelTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.acts.before.durationFrames}>
          <SceneBefore25D
            durationFrames={timeline.acts.before.durationFrames}
            doubtLocalFrame={timeline.acts.before.doubtLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.after.durationFrames}>
          <SceneAfter25D
            durationFrames={timeline.acts.after.durationFrames}
            unlockLocalFrame={timeline.acts.after.unlockLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <SceneBeforeAfterRealShowcase durationFrames={timeline.acts.showcase.durationFrames} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroPainCompact headline="Si quieres salir del estancamiento, AsTrade." />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
