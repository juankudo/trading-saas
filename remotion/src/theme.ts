/**
 * AsTrade Dark Glow Institutional Theme — Remotion Tokens
 * Synced with content/config/theme.json and scripts/render/intro_outro_motion.html
 * Zero-Blur Standard: NO backdrop-filter: blur, NO filter: blur.
 */
export const ASTRADE_THEME = {
  colors: {
    backgroundBase: "#0b0f19",
    backgroundSurface: "#161b22",
    backgroundSurfaceAlt: "#111625",
    backgroundSurfaceHover: "#1f242d",
    borderSubtle: "#30363d",
    borderAccent: "rgba(16, 185, 129, 0.35)",
    emerald: "#10b981",
    emeraldLight: "#34d399",
    emeraldDark: "#059669",
    emeraldDeep: "#047857",
    cyan: "#06b6d4",
    amber: "#f59e0b",
    rose: "#f43f5e",
    textPrimary: "#ffffff",
    textSecondary: "#94a3b8",
    textMuted: "#64748b",
  },
  typography: {
    headingFont:
      "'Plus Jakarta Sans', 'Montserrat', 'Inter', 'Liberation Sans', 'DejaVu Sans', system-ui, -apple-system, sans-serif",
    uiFont:
      "'Inter', 'Segoe UI', 'Liberation Sans', 'DejaVu Sans', system-ui, -apple-system, sans-serif",
    monoFont:
      "'JetBrains Mono', 'Consolas', 'DejaVu Sans Mono', 'Courier New', monospace",
  },
  video: {
    width: 1080,
    height: 1920,
    fps: 30,
    introDurationFrames: 120, // 4.0s
    outroDurationFrames: 180, // 6.0s
    // Vertical 9:16 safe-zone compatible with 4:5 profile grid crop (central 1080x1350 -> y: 285..1635)
    // and Instagram Reels UI overlays (top >= 250, bottom <= 1520, sides >= 90)
    safeTop: 285,
    safeBottom: 400,
    safeSides: 90,
  },
  brand: {
    name: "AsTrade",
    badge: "TRADING JOURNAL PRO",
    url: "astradehub.com",
    evergreenOffer: "7 DÍAS GRATIS · $0 HOY",
  },
} as const;
