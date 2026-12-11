import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ASTRADE_THEME } from "../theme";
import { AsTradeLogoMark } from "./AsTradeLogoMark";
import { CyberGridBackground } from "./CyberGridBackground";
import type { JanuaryWallTimeline } from "../compositions/AsTradeJanuaryWallReel";

const FLOOR_Y = 1090;
const WALL_X = 650;
const WALL_TOP_Y = 580;

const STEP_LABELS = ["NY", "RR", "SL", "PLAN", "DATA", "LOG", "EDGE", "2027"] as const;

type RunnerSpec = {
  startX: number;
  speed: number;
  jumpPhase: number;
  jumpHeight: number;
  scale: number;
  opacity: number;
};

const RUNNERS: RunnerSpec[] = Array.from({ length: 14 }, (_, idx) => ({
  startX: 70 + ((idx * 37) % 190),
  speed: 1.05 + ((idx * 19) % 7) * 0.12,
  jumpPhase: (idx * 0.23) % 1.0,
  jumpHeight: 115 + ((idx * 29) % 5) * 26,
  scale: 0.78 + ((idx * 11) % 4) * 0.08,
  opacity: 0.55 + ((idx * 13) % 4) * 0.1,
}));

const MOTES = Array.from({ length: 24 }, (_, idx) => ({
  x: 60 + ((idx * 97) % 960),
  baseY: 220 + ((idx * 131) % 920),
  size: 3 + (idx % 4) * 1.5,
  speed: 0.03 + (idx % 5) * 0.012,
  phase: idx * 0.7,
  emerald: idx % 3 !== 0,
}));

export const SceneJanuaryWallCinematic: React.FC<{ timeline: JanuaryWallTimeline }> = ({
  timeline,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const hookStart = timeline.beats.hook.startFrame;
  const hookDur = timeline.beats.hook.durationFrames;
  const breakStart = timeline.beats.break.startFrame;
  const breakDur = timeline.beats.break.durationFrames;
  const resolveStart = timeline.beats.resolve.startFrame;
  const resolveDur = timeline.beats.resolve.durationFrames;
  const ctaStart = timeline.beats.cta.startFrame;
  const totalFrames = timeline.totalFrames;

  // Damped camera shake on wall impacts during hook
  const hitFrames = [hookStart + 12, hookStart + 34, hookStart + 58];
  let shakeX = 0;
  let shakeY = 0;
  for (const hf of hitFrames) {
    if (frame >= hf && frame < hf + 12) {
      const decay = 1 - (frame - hf) / 12;
      shakeX += Math.sin(frame * 2.1) * 5 * decay;
      shakeY += Math.cos(frame * 2.5) * 4 * decay;
    }
  }

  // Continuous single-take camera rig
  const easeSmooth = Easing.bezier(0.25, 0.1, 0.25, 1);

  const cameraZoom =
    frame < breakStart
      ? interpolate(frame, [hookStart, breakStart], [1.0, 1.04], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : frame < resolveStart
        ? interpolate(frame, [breakStart, breakStart + Math.round(breakDur * 0.55)], [1.04, 1.18], {
            easing: easeSmooth,
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        : frame < ctaStart
          ? interpolate(frame, [resolveStart, ctaStart], [1.18, 1.06], {
              easing: easeSmooth,
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          : interpolate(frame, [ctaStart, Math.min(totalFrames, ctaStart + 40)], [1.06, 1.0], {
              easing: easeSmooth,
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });

  const cameraX =
    frame < breakStart
      ? 0
      : frame < resolveStart
        ? interpolate(frame, [breakStart, breakStart + Math.round(breakDur * 0.55)], [0, 72], {
            easing: easeSmooth,
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        : frame < ctaStart
          ? interpolate(frame, [resolveStart, ctaStart], [72, -32], {
              easing: easeSmooth,
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          : interpolate(frame, [ctaStart, Math.min(totalFrames, ctaStart + 40)], [-32, 0], {
              easing: easeSmooth,
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });

  const cameraY =
    frame < breakStart
      ? 0
      : frame < resolveStart
        ? interpolate(frame, [breakStart, breakStart + Math.round(breakDur * 0.55)], [0, 36], {
            easing: easeSmooth,
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        : frame < ctaStart
          ? interpolate(frame, [resolveStart, ctaStart], [36, 175], {
              easing: easeSmooth,
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            })
          : interpolate(frame, [ctaStart, Math.min(totalFrames, ctaStart + 42)], [175, 490], {
              easing: easeSmooth,
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });

  const worldCtaFade = interpolate(frame, [ctaStart, ctaStart + 24], [1, 0.14], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Hero position & walk cycle across beats
  const resolveProgress =
    frame < resolveStart
      ? 0
      : interpolate(frame, [resolveStart, ctaStart - 8], [0, 1], {
          easing: Easing.bezier(0.32, 0.08, 0.24, 1),
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });

  const getStepPos = (idx: number) => ({
    x: 285 + idx * 42,
    y: 1032 - idx * 64,
  });

  // Path waypoints: idle (215, 1090) -> steps 0..7 -> wall top (735, 580) -> crest walk (830, 580)
  const waypoints = [
    { x: 215, y: FLOOR_Y },
    ...Array.from({ length: 8 }, (_, k) => {
      const p = getStepPos(k);
      return { x: p.x + 28, y: p.y };
    }),
    { x: 735, y: WALL_TOP_Y },
    { x: 830, y: WALL_TOP_Y },
  ];

  let heroX = waypoints[0].x;
  let heroY = waypoints[0].y;
  let isWalking = false;

  if (resolveProgress > 0) {
    isWalking = resolveProgress < 0.98;
    const scaled = resolveProgress * (waypoints.length - 1);
    const i0 = Math.min(waypoints.length - 2, Math.floor(scaled));
    const frac = scaled - i0;
    heroX = waypoints[i0].x + (waypoints[i0 + 1].x - waypoints[i0].x) * frac;
    heroY = waypoints[i0].y + (waypoints[i0 + 1].y - waypoints[i0].y) * frac;
  }

  const walkSwing = isWalking ? Math.sin(frame * 0.45) : 0;
  const walkBob = isWalking ? Math.abs(Math.sin(frame * 0.45)) * -4 : Math.sin(frame * 0.08) * 1.5;

  // Holographic tablet visibility (opens in break, stays until hero starts climbing)
  const tabletOpenProgress = spring({
    frame: Math.max(0, frame - (breakStart + 6)),
    fps,
    config: { damping: 14, mass: 0.6, stiffness: 130 },
  });
  const tabletFadeOut = interpolate(frame, [resolveStart - 5, resolveStart + 18], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const tabletVisible = frame >= breakStart + 4 && tabletFadeOut > 0.02;

  // Header editorial badge & headline (fades out cleanly before CTA)
  const headerFadeOut = interpolate(frame, [ctaStart - 16, ctaStart - 2], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const headerConfig =
    frame < breakStart
      ? {
          badge: "EL MURO DE ENERO",
          badgeColor: "#fda4af",
          badgeBorder: "rgba(244, 63, 94, 0.65)",
          badgeBg: "rgba(244, 63, 94, 0.16)",
          title: (
            <>
              El <span style={{ color: ASTRADE_THEME.colors.rose }}>90%</span> repite el mismo año
            </>
          ),
        }
      : frame < resolveStart
        ? {
            badge: "DATOS > MOTIVACIÓN",
            badgeColor: ASTRADE_THEME.colors.emeraldLight,
            badgeBorder: "rgba(16, 185, 129, 0.65)",
            badgeBg: "rgba(16, 185, 129, 0.16)",
            title: (
              <>
                Cada registro crea <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>tu escalera</span>
              </>
            ),
          }
        : {
            badge: "CONSISTENCIA EN ASTRADE",
            badgeColor: ASTRADE_THEME.colors.emeraldLight,
            badgeBorder: "rgba(16, 185, 129, 0.65)",
            badgeBg: "rgba(16, 185, 129, 0.16)",
            title: (
              <>
                La constancia <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>cruza el muro</span>
              </>
            ),
          };

  // Integrated Horizon CTA reveal
  const ctaSpring = spring({
    frame: Math.max(0, frame - (ctaStart + 4)),
    fps,
    config: { damping: 14, mass: 0.65, stiffness: 120 },
  });
  const ctaOpacity = interpolate(frame, [ctaStart, ctaStart + 16], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const endFade = interpolate(frame, [totalFrames - 10, totalFrames], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const exhaustedBlend = interpolate(frame, [resolveStart, resolveStart + 25], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: ASTRADE_THEME.colors.backgroundBase,
        fontFamily: ASTRADE_THEME.typography.uiFont,
        opacity: endFade,
      }}
    >
      <CyberGridBackground />

      {/* Parallax Atmospheric Horizon Dawn & Volumetric God-Rays (Zero-Blur) */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          transform: `translate3d(${cameraX * 0.25}px, ${cameraY * 0.25}px, 0)`,
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            position: "absolute",
            left: "50%",
            top: 200,
            width: 1100,
            height: 900,
            marginLeft: -550,
            background:
              "radial-gradient(ellipse at center, rgba(16, 185, 129, 0.20) 0%, rgba(6, 182, 212, 0.08) 42%, rgba(11, 15, 25, 0) 72%)",
          }}
        />
        <svg width="1080" height="1920" viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <defs>
            <linearGradient id="godRayGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#34d399" stopOpacity="0.16" />
              <stop offset="100%" stopColor="#10b981" stopOpacity="0" />
            </linearGradient>
          </defs>
          <polygon points="700,80 860,80 620,1150 420,1150" fill="url(#godRayGrad)" />
          <polygon points="880,100 1020,100 840,1150 690,1150" fill="url(#godRayGrad)" opacity="0.7" />
        </svg>

        {MOTES.map((m, idx) => {
          const yOff = ((frame * m.speed * 18 + m.phase * 40) % 240) * -1;
          const xDrift = Math.sin(frame * m.speed + m.phase) * 14;
          return (
            <div
              key={idx}
              style={{
                position: "absolute",
                left: m.x + xDrift,
                top: m.baseY + yOff,
                width: m.size,
                height: m.size,
                borderRadius: "50%",
                backgroundColor: m.emerald ? "#34d399" : "#94a3b8",
                opacity: m.emerald ? 0.45 : 0.25,
              }}
            />
          );
        })}
      </div>

      {/* Main Single-Take 2.5D World Camera Rig */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          opacity: worldCtaFade,
          transformOrigin: "540px 820px",
          transform: `translate3d(${cameraX + shakeX}px, ${cameraY + shakeY}px, 0) scale(${cameraZoom})`,
        }}
      >
        {/* Perspective Ground Plane */}
        <svg
          width="1080"
          height="1920"
          viewBox="0 0 1080 1920"
          style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
        >
          <defs>
            <linearGradient id="floorGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#111827" />
              <stop offset="100%" stopColor="#070a12" />
            </linearGradient>
          </defs>
          <rect x="0" y={FLOOR_Y} width="1080" height={1920 - FLOOR_Y} fill="url(#floorGrad)" />
          <line x1="0" y1={FLOOR_Y} x2="1080" y2={FLOOR_Y} stroke="#334155" strokeWidth="2.5" />
          {[0, 180, 360, 540, 720, 900, 1080].map((gx) => (
            <line
              key={gx}
              x1={gx}
              y1={FLOOR_Y}
              x2={540 + (gx - 540) * 1.8}
              y2={1920}
              stroke="#1e293b"
              strokeWidth="1.5"
            />
          ))}
        </svg>

        {/* Crimson Impact Glow at Wall Base */}
        <div
          style={{
            position: "absolute",
            left: WALL_X - 160,
            top: FLOOR_Y - 220,
            width: 320,
            height: 260,
            background: "radial-gradient(circle, rgba(244,63,94,0.22) 0%, rgba(11,15,25,0) 70%)",
            opacity: 1 - exhaustedBlend * 0.65,
            pointerEvents: "none",
          }}
        />

        {/* Giant 2.5D Monolith Wall + "METAS 2027" Billboard (embedded below top ledge so hero walks unobstructed on top) */}
        <div
          style={{
            position: "absolute",
            left: WALL_X - 24,
            top: WALL_TOP_Y - 76,
            width: 440,
            height: FLOOR_Y - WALL_TOP_Y + 76,
          }}
        >
          {/* 3D Left Bevel Face */}
          <div
            style={{
              position: "absolute",
              left: 0,
              top: 76,
              width: 24,
              height: FLOOR_Y - WALL_TOP_Y,
              background: "linear-gradient(180deg, #334155 0%, #1e293b 55%, #0f172a 100%)",
              borderTop: `3px solid ${ASTRADE_THEME.colors.emeraldLight}`,
              borderLeft: "2px solid #475569",
            }}
          />

          {/* Main Monolith Wall Body */}
          <div
            style={{
              position: "absolute",
              left: 24,
              top: 76,
              width: 410,
              height: FLOOR_Y - WALL_TOP_Y,
              background: "linear-gradient(180deg, #1e293b 0%, #0f172a 50%, #090d16 100%)",
              borderTop: `3px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "inset 0 18px 36px rgba(16, 185, 129, 0.12)",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-evenly",
              paddingLeft: 24,
            }}
          >
            {[0, 1, 2, 3, 4].map((seam) => (
              <div key={seam} style={{ height: 2, width: "100%", backgroundColor: "rgba(148, 163, 184, 0.10)" }} />
            ))}
          </div>

          {/* Illuminated Upper-Face Billboard: METAS 2027 */}
          <div
            style={{
              position: "absolute",
              left: 46,
              top: 108,
              padding: "12px 28px",
              borderRadius: 16,
              backgroundColor: "#0b1120",
              border: `3px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 14px 36px rgba(0, 0, 0, 0.85), 0 0 28px rgba(16, 185, 129, 0.42)",
              color: "#ffffff",
              fontFamily: ASTRADE_THEME.typography.headingFont,
              fontSize: 34,
              fontWeight: 900,
              letterSpacing: "0.08em",
              whiteSpace: "nowrap",
            }}
          >
            METAS <span style={{ color: ASTRADE_THEME.colors.emeraldLight }}>2027</span>
          </div>
        </div>

        {/* Crowd of 14 Articulated Grey Figures Running, Jumping & Falling */}
        <svg
          width="1080"
          height="1920"
          viewBox="0 0 1080 1920"
          style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
        >
          {RUNNERS.map((r, idx) => {
            const cycleLen = 68;
            const localT = ((frame * r.speed + r.jumpPhase * cycleLen) % cycleLen) / cycleLen;
            let rx = WALL_X - 42;
            let ry = FLOOR_Y;
            let legSwing = 0;
            let leanDeg = 14;

            if (exhaustedBlend > 0.7) {
              // Exhausted slumped poses at the wall base during resolution
              rx = 360 + (idx % 6) * 44;
              ry = FLOOR_Y;
              leanDeg = 28;
            } else if (localT < 0.45) {
              const runP = localT / 0.45;
              rx = r.startX + (WALL_X - 135 - r.startX) * runP;
              ry = FLOOR_Y;
              legSwing = Math.sin(frame * 0.55 * r.speed + idx) * 14;
            } else if (localT < 0.78) {
              const jumpP = (localT - 0.45) / 0.33;
              rx = WALL_X - 135 + 95 * jumpP;
              ry = FLOOR_Y - 4 * r.jumpHeight * jumpP * (1 - jumpP);
              legSwing = 10;
              leanDeg = -8;
            } else {
              const fallP = (localT - 0.78) / 0.22;
              rx = WALL_X - 40 - 75 * fallP;
              ry = FLOOR_Y - (1 - fallP) * 55;
              leanDeg = -22;
            }

            const shockProg = localT >= 0.72 && localT < 0.92 ? (localT - 0.72) / 0.2 : -1;

            return (
              <g key={idx} opacity={r.opacity * (1 - exhaustedBlend * 0.25)}>
                {shockProg >= 0 && exhaustedBlend < 0.6 && (
                  <circle
                    cx={WALL_X - 24}
                    cy={FLOOR_Y - r.jumpHeight * 0.72}
                    r={10 + shockProg * 36}
                    fill="none"
                    stroke="#f43f5e"
                    strokeWidth={3 * (1 - shockProg)}
                    opacity={1 - shockProg}
                  />
                )}
                <g transform={`translate(${rx}, ${ry}) scale(${r.scale}) rotate(${leanDeg})`}>
                  <ellipse cx="0" cy="0" rx="18" ry="5" fill="#020617" opacity="0.5" />
                  <line x1="-2" y1="-28" x2={-10 + legSwing} y2="0" stroke="#64748b" strokeWidth="7" strokeLinecap="round" />
                  <line x1="2" y1="-28" x2={10 - legSwing} y2="0" stroke="#475569" strokeWidth="7" strokeLinecap="round" />
                  <rect x="-11" y="-66" width="22" height="40" rx="10" fill="#64748b" />
                  <line x1="4" y1="-58" x2={16 - legSwing * 0.6} y2="-36" stroke="#94a3b8" strokeWidth="6" strokeLinecap="round" />
                  <circle cx="0" cy="-79" r="12" fill="#94a3b8" />
                </g>
              </g>
            );
          })}
        </svg>

        {/* 8 Glowing Isometric Data Stairs Materializing from Hologram */}
        {Array.from({ length: 8 }, (_, k) => {
          const spawnStart = breakStart + Math.round(breakDur * (0.18 + k * 0.085));
          const flySpring = spring({
            frame: Math.max(0, frame - spawnStart),
            fps,
            config: { damping: 14, mass: 0.6, stiffness: 135 },
          });
          if (frame < spawnStart) return null;

          const target = getStepPos(k);
          const x = interpolate(flySpring, [0, 1], [275, target.x]);
          const y = interpolate(flySpring, [0, 1], [855, target.y]) - Math.sin(flySpring * Math.PI) * 55;
          const stepped = resolveProgress >= (k + 0.5) / 10;

          return (
            <div
              key={k}
              style={{
                position: "absolute",
                left: x,
                top: y,
                width: 68,
                height: 24,
                opacity: Math.min(1, flySpring * 1.4),
              }}
            >
              {/* Top Glowing Face */}
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  borderRadius: 6,
                  background: stepped
                    ? "linear-gradient(90deg, #6ee7b7, #34d399)"
                    : "linear-gradient(90deg, #10b981, #059669)",
                  border: `2px solid ${stepped ? "#ffffff" : "#6ee7b7"}`,
                  boxShadow: stepped
                    ? "0 0 26px rgba(110, 231, 183, 0.85)"
                    : "0 8px 20px rgba(16, 185, 129, 0.45)",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  color: "#052e16",
                  fontFamily: ASTRADE_THEME.typography.monoFont,
                  fontSize: 13,
                  fontWeight: 900,
                }}
              >
                {STEP_LABELS[k]}
              </div>
              {/* Extruded Lower Bevel */}
              <div
                style={{
                  position: "absolute",
                  left: 2,
                  right: 2,
                  top: 22,
                  height: 12,
                  borderRadius: "0 0 5px 5px",
                  backgroundColor: "#047857",
                  opacity: 0.9,
                }}
              />
            </div>
          );
        })}

        {/* Holographic 2.5D Floating Tablet with Real @2x app.html Screenshot */}
        {tabletVisible && (
          <div
            style={{
              position: "absolute",
              left: 270,
              top: 635,
              width: 315,
              perspective: 1100,
              opacity: tabletFadeOut * Math.min(1, tabletOpenProgress * 1.5),
            }}
          >
            <div
              style={{
                borderRadius: 18,
                overflow: "hidden",
                border: `2.5px solid ${ASTRADE_THEME.colors.emeraldLight}`,
                backgroundColor: "#0b0f19",
                boxShadow: "0 18px 45px rgba(0, 0, 0, 0.85), 0 0 30px rgba(16, 185, 129, 0.45)",
                transform: `scale(${interpolate(tabletOpenProgress, [0, 1], [0.4, 1])}) rotateY(-10deg) rotateX(4deg)`,
                padding: 6,
              }}
            >
              <Img
                src={staticFile("screenshots/january_wall/january_wall_journal.png")}
                style={{ width: "100%", display: "block", borderRadius: 12 }}
              />
            </div>
          </div>
        )}

        {/* Full-Body Articulated Hero Trader Character */}
        <div
          style={{
            position: "absolute",
            left: heroX - 55,
            top: heroY - 155 + walkBob,
            width: 110,
            height: 155,
            pointerEvents: "none",
          }}
        >
          {/* Emerald Hero Rim Aura */}
          <div
            style={{
              position: "absolute",
              left: -25,
              top: -15,
              width: 160,
              height: 180,
              borderRadius: "50%",
              background: "radial-gradient(circle, rgba(16, 185, 129, 0.32) 0%, rgba(11, 15, 25, 0) 70%)",
            }}
          />
          <svg width="110" height="155" viewBox="0 0 110 155" fill="none">
            <ellipse cx="55" cy="150" rx="26" ry="6" fill="#020617" opacity="0.7" />
            {/* Legs */}
            <line
              x1="48"
              y1="98"
              x2={42 + walkSwing * 14}
              y2="148"
              stroke="#0f172a"
              strokeWidth="12"
              strokeLinecap="round"
            />
            <line
              x1="62"
              y1="98"
              x2={68 - walkSwing * 14}
              y2="148"
              stroke="#1e293b"
              strokeWidth="12"
              strokeLinecap="round"
            />
            {/* Shoes */}
            <ellipse cx={44 + walkSwing * 14} cy="148" rx="9" ry="4" fill="#10b981" />
            <ellipse cx={70 - walkSwing * 14} cy="148" rx="9" ry="4" fill="#34d399" />

            {/* Hoodie Torso */}
            <rect x="34" y="48" width="42" height="56" rx="16" fill="#1e293b" stroke="#10b981" strokeWidth="2.5" />
            {/* Back Arm */}
            <line
              x1="38"
              y1="58"
              x2={26 - walkSwing * 10}
              y2="92"
              stroke="#334155"
              strokeWidth="10"
              strokeLinecap="round"
            />
            {/* Front Arm (raised toward holographic tablet during break) */}
            <line
              x1="70"
              y1="58"
              x2={tabletVisible ? 88 : 78 + walkSwing * 10}
              y2={tabletVisible ? 64 : 92}
              stroke="#334155"
              strokeWidth="10"
              strokeLinecap="round"
            />
            <circle cx={tabletVisible ? 90 : 78 + walkSwing * 10} cy={tabletVisible ? 64 : 93} r="5.5" fill="#f1c7ae" />

            {/* Head & Illuminated Glasses */}
            <circle cx="55" cy="28" r="18" fill="#f1c7ae" />
            <path d="M 37 26 C 37 8, 73 8, 73 26 C 67 18, 45 18, 37 26 Z" fill="#0f172a" />
            <rect x="52" y="21" width="17" height="10" rx="3" fill="#34d399" fillOpacity="0.35" stroke="#34d399" strokeWidth="1.8" />
          </svg>
        </div>
      </div>

      {/* Top Safe-Zone Editorial Header (Fades before Horizon CTA) */}
      {headerFadeOut > 0.02 && (
        <div
          style={{
            position: "absolute",
            top: 265,
            left: 85,
            right: 85,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 12,
            opacity: headerFadeOut,
            pointerEvents: "none",
          }}
        >
          <div
            style={{
              padding: "9px 24px",
              borderRadius: 999,
              border: `2px solid ${headerConfig.badgeBorder}`,
              backgroundColor: headerConfig.badgeBg,
              color: headerConfig.badgeColor,
              fontSize: 25,
              fontWeight: 900,
              letterSpacing: "0.08em",
            }}
          >
            {headerConfig.badge}
          </div>
          <h2
            style={{
              margin: 0,
              color: ASTRADE_THEME.colors.textPrimary,
              fontFamily: ASTRADE_THEME.typography.headingFont,
              fontSize: 48,
              fontWeight: 900,
              textAlign: "center",
              lineHeight: 1.12,
            }}
          >
            {headerConfig.title}
          </h2>
        </div>
      )}

      {/* Integrated Horizon CTA Lockup (No Discounts, Direct Brand CTA) */}
      {ctaOpacity > 0.02 && (
        <div
          style={{
            position: "absolute",
            top: 410,
            left: 85,
            right: 85,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            textAlign: "center",
            gap: 28,
            opacity: ctaOpacity,
            transform: `scale(${interpolate(ctaSpring, [0, 1], [0.88, 1])})`,
            pointerEvents: "none",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
            <AsTradeLogoMark size={118} delay={ctaStart + 4} gradientId="astrade_grad_jan_wall" showPulseRing />
            <div style={{ textAlign: "left" }}>
              <div style={{ fontFamily: ASTRADE_THEME.typography.headingFont, fontSize: 62, fontWeight: 900, letterSpacing: -1.5, lineHeight: 1, color: "#ffffff" }}>
                As<span style={{ color: ASTRADE_THEME.colors.emerald }}>Trade</span>
              </div>
              <div style={{ marginTop: 8, fontSize: 16, fontWeight: 800, letterSpacing: 4, color: ASTRADE_THEME.colors.emeraldLight }}>
                {ASTRADE_THEME.brand.badge}
              </div>
            </div>
          </div>

          <h2
            style={{
              margin: 0,
              fontFamily: ASTRADE_THEME.typography.headingFont,
              fontSize: 50,
              fontWeight: 900,
              lineHeight: 1.15,
              color: "#ffffff",
              maxWidth: 850,
            }}
          >
            Empieza a construir tu escalera hoy.
          </h2>

          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 12,
              padding: "24px 48px",
              borderRadius: 24,
              backgroundColor: ASTRADE_THEME.colors.backgroundBase,
              border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
              boxShadow: "0 20px 55px rgba(0, 0, 0, 0.85), 0 0 36px rgba(16, 185, 129, 0.42)",
            }}
          >
            <div style={{ fontSize: 27, fontWeight: 900, letterSpacing: 2.5, color: ASTRADE_THEME.colors.emeraldLight }}>
              LINK EN BIO
            </div>
            <div style={{ fontFamily: ASTRADE_THEME.typography.monoFont, fontSize: 44, fontWeight: 800, color: "#ffffff" }}>
              {ASTRADE_THEME.brand.url}
            </div>
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
