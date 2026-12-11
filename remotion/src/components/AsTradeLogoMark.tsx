import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";

/**
 * Canonical 2-path SVG geometry verbatim from assets/logo/astrade-mark.svg
 * Shape 1: Solid Architectural Arch & Right Leg
 * Shape 2: Dynamic Wave / Momentum Crossbar & Lower Left Leg
 */
export const CANONICAL_ARCH_PATH =
  "M 124 308 L 204 122 C 216 92, 234 68, 256 68 C 278 68, 296 92, 308 122 L 456 448 C 462 460, 454 470, 440 470 L 374 470 C 362 470, 354 462, 348 450 L 282 236 C 274 210, 266 196, 256 196 C 246 196, 238 210, 230 236 L 192 292 L 124 308 Z";

export const CANONICAL_WAVE_PATH =
  "M 56 448 C 50 460, 58 470, 72 470 L 138 470 C 150 470, 158 462, 164 450 L 176 414 C 186 380, 204 362, 244 362 C 276 362, 304 342, 328 298 L 314 270 C 290 300, 262 316, 234 316 C 202 316, 184 324, 170 336 L 186 312 L 118 328 L 92 382 C 76 416, 64 436, 56 448 Z";

export interface AsTradeLogoMarkProps {
  size?: number;
  delay?: number;
  gradientId?: string;
  showPulseRing?: boolean;
}

export const AsTradeLogoMark: React.FC<AsTradeLogoMarkProps> = ({
  size = 180,
  delay = 0,
  gradientId = "astrade_grad_canonical",
  showPulseRing = true,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const localFrame = Math.max(0, frame - delay);

  // Tile entrance physics
  const tileSpring = spring({
    frame: localFrame,
    fps,
    config: { damping: 12, mass: 0.6, stiffness: 130 },
  });

  const tileScale = interpolate(tileSpring, [0, 1], [0.62, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const tileOpacity = interpolate(frame, [delay, delay + 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const glowSpread = interpolate(
    frame,
    [delay + 6, delay + 28, delay + 56],
    [14, 52, 32],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  // Shape 1 (Architectural Arch) entrance
  const archSpring = spring({
    frame: Math.max(0, frame - (delay + 3)),
    fps,
    config: { damping: 14, mass: 0.55, stiffness: 145 },
  });

  const archOpacity = interpolate(frame, [delay + 3, delay + 13], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const archTranslateY = interpolate(archSpring, [0, 1], [22, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Shape 2 (Momentum Crossbar Wave) staggered entrance
  const waveSpring = spring({
    frame: Math.max(0, frame - (delay + 9)),
    fps,
    config: { damping: 13, mass: 0.5, stiffness: 155 },
  });

  const waveOpacity = interpolate(frame, [delay + 9, delay + 20], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const waveTranslateX = interpolate(waveSpring, [0, 1], [-18, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const waveTranslateY = interpolate(waveSpring, [0, 1], [14, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Zero-Blur Emerald Pulse Ring
  const pulseScale = interpolate(frame, [delay + 12, delay + 50], [0.95, 1.46], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const pulseOpacity = interpolate(
    frame,
    [delay + 12, delay + 22, delay + 50],
    [0, 0.72, 0],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    }
  );

  const borderRadius = Math.round(size * 0.24);
  const innerPad = Math.round(size * 0.14);

  return (
    <div
      style={{
        position: "relative",
        width: size,
        height: size,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      {showPulseRing && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            borderRadius,
            border: `2px solid ${ASTRADE_THEME.colors.emeraldLight}`,
            transform: `scale(${pulseScale})`,
            opacity: pulseOpacity,
            pointerEvents: "none",
          }}
        />
      )}

      <div
        style={{
          width: size,
          height: size,
          borderRadius,
          padding: innerPad,
          background:
            "linear-gradient(135deg, rgba(16, 185, 129, 0.18) 0%, rgba(17, 24, 39, 0.96) 55%, rgba(5, 150, 105, 0.28) 100%)",
          border: `2.5px solid ${ASTRADE_THEME.colors.emerald}`,
          boxShadow: `0 0 ${glowSpread}px rgba(16, 185, 129, 0.48), inset 0 0 22px rgba(16, 185, 129, 0.22)`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          transform: `scale(${tileScale})`,
          opacity: tileOpacity,
        }}
      >
        <svg
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 512 512"
          fill="none"
          style={{ width: "100%", height: "100%", overflow: "visible" }}
        >
          <defs>
            <linearGradient
              id={gradientId}
              x1="60"
              y1="460"
              x2="380"
              y2="50"
              gradientUnits="userSpaceOnUse"
            >
              <stop offset="0%" stopColor={ASTRADE_THEME.colors.emeraldDark} />
              <stop offset="50%" stopColor={ASTRADE_THEME.colors.emerald} />
              <stop offset="100%" stopColor={ASTRADE_THEME.colors.emeraldLight} />
            </linearGradient>
          </defs>

          <g
            style={{
              opacity: archOpacity,
              transform: `translateY(${archTranslateY}px)`,
            }}
          >
            <path d={CANONICAL_ARCH_PATH} fill={`url(#${gradientId})`} />
          </g>

          <g
            style={{
              opacity: waveOpacity,
              transform: `translate(${waveTranslateX}px, ${waveTranslateY}px)`,
            }}
          >
            <path d={CANONICAL_WAVE_PATH} fill={`url(#${gradientId})`} />
          </g>
        </svg>
      </div>
    </div>
  );
};
