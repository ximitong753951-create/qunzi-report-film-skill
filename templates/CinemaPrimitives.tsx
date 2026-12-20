import React from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { THEME_V2 } from "./themeV2";

/** Zero-black-flash shot wrapper: incoming shot cross-dissolves over still-live outgoing shot. */
export const ShotLayer: React.FC<{
  fadeInFrames?: number;
  isFirst?: boolean;
  fadeOutEndFrames?: number;
  totalDuration?: number;
  children: React.ReactNode;
}> = ({
  fadeInFrames = 11,
  isFirst = false,
  fadeOutEndFrames = 0,
  totalDuration = 120,
  children,
}) => {
  const frame = useCurrentFrame();
  const inOpacity = isFirst
    ? interpolate(frame, [0, 12], [0, 1], { extrapolateRight: "clamp" })
    : interpolate(frame, [0, fadeInFrames], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.out(Easing.cubic),
      });
  const outOpacity =
    fadeOutEndFrames > 0
      ? interpolate(frame, [totalDuration - fadeOutEndFrames, totalDuration], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;
  return <AbsoluteFill style={{ opacity: inOpacity * outOpacity }}>{children}</AbsoluteFill>;
};

export const CinemaVideo: React.FC<{
  src: string;
  durationFrames: number;
  startFrom?: number;
  zoomFrom?: number;
  zoomTo?: number;
  brightness?: number;
}> = ({ src, durationFrames, startFrom = 0, zoomFrom = 1.0, zoomTo = 1.045, brightness = 1.0 }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, durationFrames], [zoomFrom, zoomTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: THEME_V2.obsidian }}>
      <OffthreadVideo
        src={staticFile(src)}
        startFrom={startFrom}
        muted
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale})`,
          filter: `brightness(${brightness}) contrast(1.03) saturate(1.02)`,
        }}
      />
    </AbsoluteFill>
  );
};

export const CinemaStill: React.FC<{
  src: string;
  durationFrames: number;
  zoomFrom?: number;
  zoomTo?: number;
  brightness?: number;
}> = ({ src, durationFrames, zoomFrom = 1.02, zoomTo = 1.06, brightness = 0.92 }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, durationFrames], [zoomFrom, zoomTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: THEME_V2.obsidian }}>
      <Img
        src={staticFile(src)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${scale})`,
          filter: `brightness(${brightness}) contrast(1.04)`,
        }}
      />
    </AbsoluteFill>
  );
};

export const CinemaScrim: React.FC<{
  variant?: "bottom" | "left" | "right" | "vignette" | "centerDark" | "heavyBottom";
}> = ({ variant = "bottom" }) => {
  const backgrounds: Record<string, string> = {
    bottom:
      "linear-gradient(180deg, rgba(7,13,25,0.22) 0%, rgba(7,13,25,0.06) 36%, rgba(7,13,25,0.58) 72%, rgba(4,8,17,0.92) 100%)",
    heavyBottom:
      "linear-gradient(180deg, rgba(7,13,25,0.28) 0%, rgba(7,13,25,0.18) 32%, rgba(7,13,25,0.78) 68%, rgba(4,8,17,0.96) 100%)",
    left:
      "linear-gradient(90deg, rgba(4,8,17,0.92) 0%, rgba(7,13,25,0.74) 40%, rgba(7,13,25,0.24) 70%, rgba(7,13,25,0.12) 100%)",
    right:
      "linear-gradient(270deg, rgba(4,8,17,0.92) 0%, rgba(7,13,25,0.72) 42%, rgba(7,13,25,0.20) 72%, rgba(7,13,25,0.10) 100%)",
    vignette:
      "radial-gradient(ellipse at center, rgba(7,13,25,0.15) 35%, rgba(4,8,17,0.78) 100%)",
    centerDark:
      "radial-gradient(ellipse at center, rgba(4,8,17,0.76) 0%, rgba(7,13,25,0.52) 55%, rgba(4,8,17,0.82) 100%)",
  };
  return <AbsoluteFill style={{ background: backgrounds[variant], pointerEvents: "none" }} />;
};

export const GoldRule: React.FC<{
  width: number | string;
  delay?: number;
  duration?: number;
  fromCenter?: boolean;
  color?: "gold" | "cyan";
  style?: React.CSSProperties;
}> = ({ width, delay = 0, duration = 16, fromCenter = false, color = "gold", style }) => {
  const frame = useCurrentFrame();
  const prog = interpolate(frame, [delay, delay + duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const bg =
    color === "cyan"
      ? "linear-gradient(90deg, rgba(56,189,248,0) 0%, #38BDF8 35%, #BAE6FD 50%, #38BDF8 65%, rgba(56,189,248,0) 100%)"
      : fromCenter
      ? THEME_V2.goldHoriz
      : "linear-gradient(90deg, #E5C17B 0%, rgba(229,193,123,0.55) 65%, rgba(229,193,123,0) 100%)";
  return (
    <div
      style={{
        width,
        height: 1.5,
        background: bg,
        transform: `scaleX(${prog})`,
        transformOrigin: fromCenter ? "center center" : "left center",
        ...style,
      }}
    />
  );
};

export const GoldText: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({
  children,
  style,
}) => (
  <span
    style={{
      backgroundImage: THEME_V2.goldGradient,
      WebkitBackgroundClip: "text",
      WebkitTextFillColor: "transparent",
      filter: "drop-shadow(0 4px 18px rgba(229, 193, 123, 0.24))",
      ...style,
    }}
  >
    {children}
  </span>
);

/**
 * Zero-0%-bug, Zero-jitter & Zero-lag KPI counter (v1.1):
 * - Starts at 72% of target (NEVER renders 0万 / 0% on frame 0!)
 * - Strict whiteSpace:"nowrap" + flexShrink:0 + tabular-nums (NEVER line-wraps/jitters!)
 * - Duration clamped to <= 22 frames (default 16f) so numbers ALWAYS lock on final target
 *   BEFORE the narrator finishes speaking the figure (prevents half-rolled mismatch like 489/500TB).
 */
export const HeroCounter: React.FC<{
  target: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  comma?: boolean;
  startFrame?: number;
  duration?: number;
  fontSize?: number;
  colorMode?: "gold" | "white" | "cyan" | "orange";
  sheen?: boolean;
}> = ({
  target,
  decimals = 0,
  prefix = "",
  suffix = "",
  comma = true,
  startFrame = 0,
  duration = 16,
  fontSize = 96,
  colorMode = "gold",
  sheen = true,
}) => {
  const frame = useCurrentFrame();
  const safeDuration = Math.max(8, Math.min(22, duration));
  const t = interpolate(frame, [startFrame, startFrame + safeDuration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const val = target * (0.72 + 0.28 * t);
  const formatted = comma
    ? val.toLocaleString("en-US", {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals,
      })
    : val.toFixed(decimals);

  const sheenProg = interpolate(
    frame,
    [startFrame + safeDuration - 4, startFrame + safeDuration + 10],
    [-40, 140],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const sheenActive =
    sheen && frame >= startFrame + safeDuration - 4 && frame <= startFrame + safeDuration + 10;

  const textStyle: React.CSSProperties =
    colorMode === "gold"
      ? {
          backgroundImage: THEME_V2.goldGradient,
          WebkitBackgroundClip: "text",
          WebkitTextFillColor: "transparent",
          filter: "drop-shadow(0 6px 22px rgba(229,193,123,0.32))",
        }
      : colorMode === "cyan"
      ? { color: THEME_V2.iceCyan, textShadow: "0 4px 20px rgba(56,189,248,0.36)" }
      : colorMode === "orange"
      ? { color: THEME_V2.orange, textShadow: "0 4px 20px rgba(243,101,35,0.34)" }
      : { color: THEME_V2.white, textShadow: "0 4px 18px rgba(0,0,0,0.65)" };

  return (
    <span
      style={{
        position: "relative",
        display: "inline-block",
        whiteSpace: "nowrap",
        flexShrink: 0,
        fontFamily: THEME_V2.fontSans,
        fontSize,
        fontWeight: 900,
        lineHeight: 1.05,
        letterSpacing: "-0.02em",
        fontVariantNumeric: "tabular-nums",
        overflow: "hidden",
        ...textStyle,
      }}
    >
      {prefix}
      {formatted}
      {suffix}
      {sheenActive && (
        <span
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(120deg, transparent ${sheenProg - 18}%, rgba(255,250,230,0.72) ${sheenProg}%, transparent ${sheenProg + 18}%)`,
            mixBlendMode: "screen",
            pointerEvents: "none",
          }}
        />
      )}
    </span>
  );
};

export const HeavyReveal: React.FC<{
  delay?: number;
  offsetY?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ delay = 0, offsetY = 26, children, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({
    frame: Math.max(0, frame - delay),
    fps,
    config: { damping: 24, stiffness: 160, mass: 1.1 },
  });
  const op = interpolate(frame, [delay, delay + 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div style={{ opacity: op, transform: `translateY(${(1 - s) * offsetY}px)`, ...style }}>
      {children}
    </div>
  );
};

export const AnamorphicGoldWipe: React.FC<{ triggerFrames: number[] }> = ({ triggerFrames }) => {
  const frame = useCurrentFrame();
  let activeDelta: number | null = null;
  for (const tf of triggerFrames) {
    const d = frame - tf;
    if (d >= -8 && d <= 10) {
      activeDelta = d;
      break;
    }
  }
  if (activeDelta === null) return null;
  const prog = (activeDelta + 8) / 18;
  const xPct = interpolate(prog, [0, 1], [-28, 128]);
  const intensity = Math.sin(prog * Math.PI);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden", zIndex: 80 }}>
      <div
        style={{
          position: "absolute",
          top: 0,
          bottom: 0,
          left: `${xPct - 18}%`,
          width: "36%",
          background:
            "linear-gradient(90deg, rgba(229,193,123,0) 0%, rgba(229,193,123,0.22) 38%, rgba(255,244,214,0.52) 50%, rgba(243,101,35,0.18) 64%, rgba(229,193,123,0) 100%)",
          opacity: intensity * 0.88,
          mixBlendMode: "screen",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: "49%",
          left: 0,
          right: 0,
          height: 3,
          background:
            "linear-gradient(90deg, rgba(229,193,123,0) 0%, rgba(255,243,205,0.85) 50%, rgba(229,193,123,0) 100%)",
          boxShadow: "0 0 28px 8px rgba(229,193,123,0.45)",
          opacity: intensity * 0.78,
          transform: `scaleX(${0.4 + intensity * 0.6})`,
          mixBlendMode: "screen",
        }}
      />
    </AbsoluteFill>
  );
};
