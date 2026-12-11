import React from "react";
import { Composition } from "remotion";
import {
  AsTradeCalcReel,
  type CalcReelTimeline,
} from "./compositions/AsTradeCalcReel";
import {
  AsTradeJournalReel,
  type JournalReelTimeline,
} from "./compositions/AsTradeJournalReel";
import {
  AsTradeStagnantReel,
  type StagnantReelTimeline,
} from "./compositions/AsTradeStagnantReel";
import {
  AsTradePainReel,
  type PainReelTimeline,
} from "./compositions/AsTradePainReel";
import {
  AsTradeBeforeAfterReel,
  type BeforeAfterReelTimeline,
} from "./compositions/AsTradeBeforeAfterReel";
import {
  AsTradeRealityReel,
  type RealityReelTimeline,
} from "./compositions/AsTradeRealityReel";
import {
  AsTradeBlackFridayLastHoursReel,
  type BFLastHoursTimeline,
} from "./compositions/AsTradeBlackFridayLastHoursReel";
import {
  AsTradeNewYearReel,
  type NewYearReelTimeline,
} from "./compositions/AsTradeNewYearReel";
import {
  AsTradeJanuaryWallReel,
  type JanuaryWallTimeline,
} from "./compositions/AsTradeJanuaryWallReel";
import {
  AsTradeLabyrinthReel,
  type LabyrinthReelTimeline,
} from "./compositions/AsTradeLabyrinthReel";
import {
  AsTradeMemoryVsDataReel,
  type MemoryVsDataTimeline,
} from "./compositions/AsTradeMemoryVsDataReel";
import { IntroAnimada } from "./compositions/IntroAnimada";
import { OutroAnimada } from "./compositions/OutroAnimada";
import calcReelTimelineJson from "./data/calcReelTimeline.json";
import journalReelTimelineJson from "./data/journalReelTimeline.json";
import stagnantReelTimelineJson from "./data/stagnantReelTimeline.json";
import painReelTimelineJson from "./data/painReelTimeline.json";
import beforeAfterReelTimelineJson from "./data/beforeAfterReelTimeline.json";
import realityReelTimelineJson from "./data/realityReelTimeline.json";
import bfLastHoursTimelineJson from "./data/bfLastHoursTimeline.json";
import newYearReelTimelineJson from "./data/newYearReelTimeline.json";
import januaryWallTimelineJson from "./data/januaryWallTimeline.json";
import labyrinthReelTimelineJson from "./data/labyrinthReelTimeline.json";
import memoryVsDataTimelineJson from "./data/memoryVsDataTimeline.json";
import { ASTRADE_THEME } from "./theme";

const calcReelTimeline = calcReelTimelineJson as CalcReelTimeline;
const journalReelTimeline = journalReelTimelineJson as JournalReelTimeline;
const stagnantReelTimeline = stagnantReelTimelineJson as StagnantReelTimeline;
const painReelTimeline = painReelTimelineJson as PainReelTimeline;
const beforeAfterReelTimeline = beforeAfterReelTimelineJson as BeforeAfterReelTimeline;
const realityReelTimeline = realityReelTimelineJson as RealityReelTimeline;
const bfLastHoursTimeline = bfLastHoursTimelineJson as BFLastHoursTimeline;
const newYearReelTimeline = newYearReelTimelineJson as NewYearReelTimeline;
const januaryWallTimeline = januaryWallTimelineJson as JanuaryWallTimeline;
const labyrinthReelTimeline = labyrinthReelTimelineJson as LabyrinthReelTimeline;
const memoryVsDataTimeline = memoryVsDataTimelineJson as MemoryVsDataTimeline;

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="AsTradeIntro"
        component={IntroAnimada}
        durationInFrames={ASTRADE_THEME.video.introDurationFrames}
        fps={ASTRADE_THEME.video.fps}
        width={ASTRADE_THEME.video.width}
        height={ASTRADE_THEME.video.height}
        defaultProps={{
          eyebrow: "SISTEMA CUANTITATIVO DE TRADING",
          headline: "Matemática > Emoción",
          subheadline: "Control institucional para cuentas de fondeo y cuentas reales",
        }}
      />

      <Composition
        id="AsTradeOutro"
        component={OutroAnimada}
        durationInFrames={ASTRADE_THEME.video.outroDurationFrames}
        fps={ASTRADE_THEME.video.fps}
        width={ASTRADE_THEME.video.width}
        height={ASTRADE_THEME.video.height}
        defaultProps={{
          brandUrl: ASTRADE_THEME.brand.url,
          headline: "Deja de operar a ciegas.",
          subheadline: "Domina la matemática de tu trading en cuentas de fondeo y reales",
          offerText: ASTRADE_THEME.brand.evergreenOffer,
          offerNote: "Cancela en 1 clic · Acceso completo Pro",
        }}
      />

      <Composition
        id="AsTradeCalcReel"
        component={AsTradeCalcReel}
        durationInFrames={calcReelTimeline.totalFrames}
        fps={calcReelTimeline.fps}
        width={calcReelTimeline.width}
        height={calcReelTimeline.height}
        defaultProps={{
          timeline: calcReelTimeline,
        }}
      />

      <Composition
        id="AsTradeJournalReel"
        component={AsTradeJournalReel}
        durationInFrames={journalReelTimeline.totalFrames}
        fps={journalReelTimeline.fps}
        width={journalReelTimeline.width}
        height={journalReelTimeline.height}
        defaultProps={{
          timeline: journalReelTimeline,
        }}
      />

      <Composition
        id="AsTradeStagnantReel"
        component={AsTradeStagnantReel}
        durationInFrames={stagnantReelTimeline.totalFrames}
        fps={stagnantReelTimeline.fps}
        width={stagnantReelTimeline.width}
        height={stagnantReelTimeline.height}
        defaultProps={{
          timeline: stagnantReelTimeline,
        }}
      />

      <Composition
        id="AsTradePainReel"
        component={AsTradePainReel}
        durationInFrames={painReelTimeline.totalFrames}
        fps={painReelTimeline.fps}
        width={painReelTimeline.width}
        height={painReelTimeline.height}
        defaultProps={{
          timeline: painReelTimeline,
        }}
      />

      <Composition
        id="AsTradeBeforeAfterReel"
        component={AsTradeBeforeAfterReel}
        durationInFrames={beforeAfterReelTimeline.totalFrames}
        fps={beforeAfterReelTimeline.fps}
        width={beforeAfterReelTimeline.width}
        height={beforeAfterReelTimeline.height}
        defaultProps={{
          timeline: beforeAfterReelTimeline,
        }}
      />

      <Composition
        id="AsTradeRealityReel"
        component={AsTradeRealityReel}
        durationInFrames={realityReelTimeline.totalFrames}
        fps={realityReelTimeline.fps}
        width={realityReelTimeline.width}
        height={realityReelTimeline.height}
        defaultProps={{
          timeline: realityReelTimeline,
        }}
      />

      <Composition
        id="AsTradeBlackFridayLastHoursReel"
        component={AsTradeBlackFridayLastHoursReel}
        durationInFrames={bfLastHoursTimeline.totalFrames}
        fps={bfLastHoursTimeline.fps}
        width={bfLastHoursTimeline.width}
        height={bfLastHoursTimeline.height}
        defaultProps={{
          timeline: bfLastHoursTimeline,
        }}
      />

      <Composition
        id="AsTradeNewYearReel"
        component={AsTradeNewYearReel}
        durationInFrames={newYearReelTimeline.totalFrames}
        fps={newYearReelTimeline.fps}
        width={newYearReelTimeline.width}
        height={newYearReelTimeline.height}
        defaultProps={{
          timeline: newYearReelTimeline,
        }}
      />

      <Composition
        id="AsTradeJanuaryWallReel"
        component={AsTradeJanuaryWallReel}
        durationInFrames={januaryWallTimeline.totalFrames}
        fps={januaryWallTimeline.fps}
        width={januaryWallTimeline.width}
        height={januaryWallTimeline.height}
        defaultProps={{
          timeline: januaryWallTimeline,
        }}
      />

      <Composition
        id="AsTradeLabyrinthReel"
        component={AsTradeLabyrinthReel}
        durationInFrames={labyrinthReelTimeline.totalFrames}
        fps={labyrinthReelTimeline.fps}
        width={labyrinthReelTimeline.width}
        height={labyrinthReelTimeline.height}
        defaultProps={{
          timeline: labyrinthReelTimeline,
        }}
      />

      <Composition
        id="AsTradeMemoryVsDataReel"
        component={AsTradeMemoryVsDataReel}
        durationInFrames={memoryVsDataTimeline.totalFrames}
        fps={memoryVsDataTimeline.fps}
        width={memoryVsDataTimeline.width}
        height={memoryVsDataTimeline.height}
        defaultProps={{
          timeline: memoryVsDataTimeline,
        }}
      />
    </>
  );
};
