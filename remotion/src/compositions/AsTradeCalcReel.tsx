import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { SceneProblem25D } from "../components/SceneProblem25D";
import { SceneRealAppShowcase } from "../components/SceneRealAppShowcase";
import { SceneSolutionSetups25D } from "../components/SceneSolutionSetups25D";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/calcReelTimeline.json";
import { ASTRADE_THEME } from "../theme";
import { IntroAnimada } from "./IntroAnimada";
import { OutroAnimada } from "./OutroAnimada";

export type SubtitleWord = {
  text: string;
  startFrame: number;
  endFrame: number;
};

export type SubtitleCue = {
  id: number;
  act: "problem" | "solution" | "showcase";
  startFrame: number;
  endFrame: number;
  text: string;
  words: SubtitleWord[];
};

export type SfxCue = {
  id: string;
  frame: number;
  file: string;
};

export type CalcReelTimeline = {
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  durationSeconds: number;
  audioSrc: string;
  acts: {
    problem: {
      startFrame: number;
      durationFrames: number;
      errorLocalFrame: number;
    };
    solution: {
      startFrame: number;
      durationFrames: number;
      calcLocalFrame: number;
    };
    showcase: {
      startFrame: number;
      durationFrames: number;
    };
  };
  sfxCues: SfxCue[];
  subtitles: SubtitleCue[];
};

export type AsTradeCalcReelProps = {
  timeline?: CalcReelTimeline;
};

const DEFAULT_TIMELINE = defaultTimelineJson as CalcReelTimeline;

export const AsTradeCalcReel: React.FC<AsTradeCalcReelProps> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  const copyCue = timeline.sfxCues.find((cue) => cue.id === "copy_click");
  const fallbackClickLocal = Math.round(
    timeline.acts.showcase.durationFrames * 0.385
  );
  const copyClickLocalFrame = copyCue
    ? Math.max(
        36,
        Math.min(
          timeline.acts.showcase.durationFrames - 36,
          copyCue.frame - timeline.acts.showcase.startFrame
        )
      )
    : fallbackClickLocal;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
      }}
    >
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.introFrames}>
          <IntroAnimada />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.problem.durationFrames}>
          <SceneProblem25D
            durationFrames={timeline.acts.problem.durationFrames}
            errorLocalFrame={timeline.acts.problem.errorLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.solution.durationFrames}>
          <SceneSolutionSetups25D
            durationFrames={timeline.acts.solution.durationFrames}
            calcLocalFrame={timeline.acts.solution.calcLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <SceneRealAppShowcase
            durationFrames={timeline.acts.showcase.durationFrames}
            copyClickLocalFrame={copyClickLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroAnimada />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline} />
    </AbsoluteFill>
  );
};
