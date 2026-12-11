import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ASTRADE_THEME } from "../theme";

export type AnimatedTraderCharacterProps = {
  mode: "before" | "after";
  isHighlight?: boolean;
};

export const AnimatedTraderCharacter: React.FC<AnimatedTraderCharacterProps> = ({
  mode,
  isHighlight = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enterSpring = spring({ frame, fps, config: { damping: 14, mass: 0.7, stiffness: 115 } });
  const isBefore = mode === "before";

  // Posture & breathing
  const breathY = isBefore ? Math.sin(frame * 0.18) * 2.5 : Math.sin(frame * 0.08) * 1.4;
  const torsoTilt = isBefore
    ? Math.sin(frame * 0.14) * 2.2 - (isHighlight ? 2.5 : 0)
    : interpolate(enterSpring, [0, 1], [3, 0]);

  // Head tilt & confident nod in "after" highlight
  const headRotate = isBefore
    ? Math.sin(frame * 0.16) * 4.5 + (isHighlight ? -5 : 0)
    : isHighlight
      ? Math.sin(frame * 0.22) * 3.0
      : Math.sin(frame * 0.06) * 1.2;

  // Eye darting in "before" vs calm focus in "after"
  const pupilOffsetX = isBefore ? Math.sin(frame * 0.28) * 4.0 : 0.8;
  const pupilOffsetY = isBefore ? Math.cos(frame * 0.22) * 1.5 : -0.5;

  // Mouse-clicking hand motion
  const rightHandTap = isBefore ? Math.abs(Math.sin(frame * 0.55)) * -5 : Math.sin(frame * 0.09) * 1.5;

  // Left hand gesture: scratching/raising in doubt in "before", resting calmly on desk in "after"
  const leftHandLift = isBefore
    ? isHighlight
      ? -28 + Math.sin(frame * 0.25) * 4
      : -12 + Math.sin(frame * 0.18) * 4
    : 0;

  // Monitor screen-glow color reflected onto glasses & shoulders
  const glowColor = isBefore ? ASTRADE_THEME.colors.rose : ASTRADE_THEME.colors.emerald;
  const glowOpacity = isBefore
    ? 0.22 + 0.12 * Math.abs(Math.sin(frame * 0.2))
    : 0.24 + 0.06 * Math.sin(frame * 0.08);

  return (
    <div
      style={{
        position: "relative",
        width: 380,
        height: 235,
        display: "flex",
        alignItems: "flex-end",
        justifyContent: "center",
        transform: `translateZ(95px) scale(${interpolate(enterSpring, [0, 1], [0.88, 1])})`,
      }}
    >
      {/* Zero-blur monitor ambient reflection behind character */}
      <div
        style={{
          position: "absolute",
          bottom: 30,
          width: 320,
          height: 180,
          borderRadius: "50%",
          background: isBefore
            ? `radial-gradient(circle, rgba(244, 63, 94, ${glowOpacity}) 0%, rgba(11, 15, 25, 0) 72%)`
            : `radial-gradient(circle, rgba(16, 185, 129, ${glowOpacity}) 0%, rgba(6, 182, 212, 0.12) 45%, rgba(11, 15, 25, 0) 72%)`,
          pointerEvents: "none",
        }}
      />

      <svg width="360" height="225" viewBox="0 0 360 225" fill="none">
        {/* Floating reaction cues */}
        {isBefore ? (
          <g transform={`translate(0, ${Math.sin(frame * 0.15) * 4})`}>
            <text x="68" y="54" fill="#fda4af" fontSize="28" fontWeight="900">
              ?
            </text>
            <text x="278" y="48" fill="#fde68a" fontSize="26" fontWeight="900">
              !
            </text>
          </g>
        ) : (
          <g transform={`translate(0, ${Math.sin(frame * 0.1) * 3})`}>
            <rect x="248" y="22" width="96" height="30" rx="15" fill="rgba(16,185,129,0.18)" stroke="#10b981" strokeWidth="1.8" />
            <text x="296" y="42" textAnchor="middle" fill="#6ee7b7" fontSize="14" fontWeight="800">
              CON PLAN ✓
            </text>
          </g>
        )}

        {/* Torso & Hoodie */}
        <g transform={`translate(0, ${breathY}) rotate(${torsoTilt} 180 190)`}>
          {/* Back chair silhouette */}
          <rect x="115" y="75" width="130" height="125" rx="28" fill="#0f172a" stroke="#334155" strokeWidth="2.5" />

          {/* Hoodie shoulders & chest */}
          <path
            d="M 88 205 C 92 142, 130 124, 180 124 C 230 124, 268 142, 272 205 Z"
            fill="#1e293b"
            stroke={isBefore ? "#475569" : "#10b981"}
            strokeWidth="2.5"
          />
          {/* Hoodie collar & subtle monitor glow trim */}
          <path
            d="M 148 128 Q 180 148 212 128"
            stroke={glowColor}
            strokeWidth="3"
            strokeLinecap="round"
            opacity="0.7"
          />
          {/* Neck */}
          <rect x="167" y="106" width="26" height="24" rx="8" fill="#e2b49a" />

          {/* Articulated Head */}
          <g transform={`rotate(${headRotate} 180 96)`}>
            {/* Ears & Headset */}
            <circle cx="143" cy="78" r="8" fill="#d49e82" />
            <circle cx="217" cy="78" r="8" fill="#d49e82" />
            <path d="M 139 74 C 139 36, 221 36, 221 74" stroke="#475569" strokeWidth="4" fill="none" />
            <rect x="135" y="66" width="10" height="24" rx="5" fill="#334155" stroke={glowColor} strokeWidth="1.5" />
            <rect x="215" y="66" width="10" height="24" rx="5" fill="#334155" stroke={glowColor} strokeWidth="1.5" />

            {/* Face */}
            <rect x="147" y="44" width="66" height="68" rx="30" fill="#f1c7ae" />
            {/* Hair */}
            <path
              d="M 145 64 C 145 34, 215 32, 215 64 C 206 52, 188 48, 174 52 C 160 54, 151 58, 145 64 Z"
              fill="#0f172a"
            />

            {/* Eyebrows */}
            {isBefore ? (
              <>
                <path d="M 157 68 L 172 72" stroke="#1e293b" strokeWidth="3.2" strokeLinecap="round" />
                <path d="M 203 68 L 188 72" stroke="#1e293b" strokeWidth="3.2" strokeLinecap="round" />
              </>
            ) : (
              <>
                <path d="M 157 69 Q 165 65 173 69" stroke="#1e293b" strokeWidth="3" strokeLinecap="round" />
                <path d="M 187 69 Q 195 65 203 69" stroke="#1e293b" strokeWidth="3" strokeLinecap="round" />
              </>
            )}

            {/* Eyes */}
            <ellipse cx="165" cy="79" rx="6" ry="5" fill="#ffffff" />
            <ellipse cx="195" cy="79" rx="6" ry="5" fill="#ffffff" />
            <circle cx={165 + pupilOffsetX} cy={79 + pupilOffsetY} r="3" fill="#0f172a" />
            <circle cx={195 + pupilOffsetX} cy={79 + pupilOffsetY} r="3" fill="#0f172a" />

            {/* Glasses catching screen reflection */}
            <rect x="153" y="71" width="24" height="16" rx="5" fill={glowColor} fillOpacity="0.18" stroke="#334155" strokeWidth="2.2" />
            <rect x="183" y="71" width="24" height="16" rx="5" fill={glowColor} fillOpacity="0.18" stroke="#334155" strokeWidth="2.2" />
            <line x1="177" y1="78" x2="183" y2="78" stroke="#334155" strokeWidth="2.2" />

            {/* Mouth */}
            {isBefore ? (
              <path d="M 170 97 Q 180 93 190 97" stroke="#9f5848" strokeWidth="2.8" strokeLinecap="round" />
            ) : (
              <path d="M 169 94 Q 180 101 191 94" stroke="#9f5848" strokeWidth="2.8" strokeLinecap="round" />
            )}
          </g>
        </g>

        {/* Desk Surface */}
        <rect x="28" y="196" width="304" height="20" rx="8" fill="#0f172a" stroke="#334155" strokeWidth="2" />

        {/* Notebook / Plan Prop on Left */}
        <rect
          x="52"
          y="186"
          width="48"
          height="12"
          rx="3"
          fill={isBefore ? "#334155" : "#065f46"}
          stroke={isBefore ? "#f43f5e" : "#10b981"}
          strokeWidth="1.5"
        />

        {/* Left Arm / Hand */}
        <g transform={`translate(0, ${leftHandLift})`}>
          <path
            d="M 105 162 Q 112 190 138 194"
            stroke="#1e293b"
            strokeWidth="16"
            strokeLinecap="round"
            fill="none"
          />
          <circle cx="140" cy="194" r="9" fill="#f1c7ae" stroke="#334155" strokeWidth="1.5" />
        </g>

        {/* Right Arm / Hand on Mouse */}
        <g transform={`translate(0, ${rightHandTap})`}>
          <path
            d="M 255 162 Q 252 188 232 193"
            stroke="#1e293b"
            strokeWidth="16"
            strokeLinecap="round"
            fill="none"
          />
          <rect x="220" y="186" width="22" height="12" rx="6" fill="#334155" stroke={glowColor} strokeWidth="1.5" />
          <circle cx="230" cy="191" r="8.5" fill="#f1c7ae" stroke="#334155" strokeWidth="1.5" />
        </g>
      </svg>
    </div>
  );
};
