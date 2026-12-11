import React from "react";
import { AbsoluteFill, Audio, Series, staticFile } from "remotion";
import { OutroPainCompact } from "../components/OutroPainCompact";
import { SceneBFOfferShowcase } from "../components/SceneBFOfferShowcase";
import { SceneBFUrgency25D } from "../components/SceneBFUrgency25D";
import { SubtitleOverlay } from "../components/SubtitleOverlay";
import defaultTimelineJson from "../data/bfLastHoursTimeline.json";
import { ASTRADE_THEME } from "../theme";
import type { CalcReelTimeline } from "./AsTradeCalcReel";

export type BFLastHoursTimeline = {
  fps: number;
  width: number;
  height: number;
  introFrames: number;
  outroFrames: number;
  totalFrames: number;
  durationSeconds: number;
  audioSrc: string;
  acts: {
    urgency: { startFrame: number; durationFrames: number; flipLocalFrame: number };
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

const DEFAULT_TIMELINE = defaultTimelineJson as BFLastHoursTimeline;

export const AsTradeBlackFridayLastHoursReel: React.FC<{ timeline?: BFLastHoursTimeline }> = ({
  timeline = DEFAULT_TIMELINE,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: ASTRADE_THEME.colors.backgroundBase }}>
      <Audio src={staticFile(timeline.audioSrc)} />

      <Series>
        <Series.Sequence durationInFrames={timeline.acts.urgency.durationFrames}>
          <SceneBFUrgency25D
            durationFrames={timeline.acts.urgency.durationFrames}
            flipLocalFrame={timeline.acts.urgency.flipLocalFrame}
          />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.acts.showcase.durationFrames}>
          <SceneBFOfferShowcase durationFrames={timeline.acts.showcase.durationFrames} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={timeline.outroFrames}>
          <OutroPainCompact
            headline="Termina hoy 23:59 CET · 20% OFF"
            ctaLabel="LINK EN BIO"
            offerText="7 DÍAS GRATIS · $0 HOY"
          />
        </Series.Sequence>
      </Series>

      <SubtitleOverlay timeline={timeline as unknown as CalcReelTimeline} />
    </AbsoluteFill>
  );
};
