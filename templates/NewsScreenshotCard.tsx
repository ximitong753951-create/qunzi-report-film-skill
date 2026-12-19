import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { THEME_V2 } from "./themeV2";

export interface NewsShotItem {
  portal: string;
  accent: string;
  badge: string;
  img: string;
  headline: string;
  tilt?: number;
  isTv?: boolean;
}

/**
 * High-prestige mock online news webpage / TV broadcast news screenshot card.
 * Keeps every readable text element >= 22px while simulating realistic browser chrome & editorial layout.
 */
export const NewsScreenshotCard: React.FC<{
  item: NewsShotItem;
  delay?: number;
}> = ({ item, delay = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dt = frame - delay;
  const s = spring({
    frame: Math.max(0, dt),
    fps,
    config: { damping: 22, stiffness: 160, mass: 1.05 },
  });
  const op = interpolate(dt, [-2, 10], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const tilt = item.tilt ?? 0;

  return (
    <div
      style={{
        opacity: op,
        transform: `translateY(${(1 - s) * 28}px) rotate(${tilt * s}deg)`,
        display: "flex",
        flexDirection: "column",
        borderRadius: 10,
        overflow: "hidden",
        border: "1.5px solid rgba(229,193,123,0.48)",
        backgroundColor: "#EEF1F6",
        boxShadow: "0 20px 48px rgba(0,0,0,0.78), 0 0 24px rgba(229,193,123,0.12)",
        fontFamily: THEME_V2.fontSans,
      }}
    >
      {/* Simulated Browser Chrome Top Bar (pure CSS shapes, zero <22px text) */}
      <div
        style={{
          height: 30,
          backgroundColor: "#141B2D",
          display: "flex",
          alignItems: "center",
          padding: "0 12px",
          gap: 7,
          flexShrink: 0,
        }}
      >
        <div style={{ width: 9, height: 9, borderRadius: "50%", backgroundColor: "#EF4444" }} />
        <div style={{ width: 9, height: 9, borderRadius: "50%", backgroundColor: "#F59E0B" }} />
        <div style={{ width: 9, height: 9, borderRadius: "50%", backgroundColor: "#22C55E" }} />
        <div
          style={{
            flex: 1,
            height: 14,
            marginLeft: 8,
            borderRadius: 7,
            backgroundColor: "rgba(255,255,255,0.12)",
            border: "1px solid rgba(255,255,255,0.08)",
          }}
        />
      </div>

      {/* Authoritative News Portal / TV Masthead */}
      <div
        style={{
          backgroundColor: item.accent,
          padding: "9px 14px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          flexShrink: 0,
        }}
      >
        <div style={{ fontSize: 22, fontWeight: 800, color: "#FFFFFF", letterSpacing: "0.02em" }}>
          {item.portal}
        </div>
        <div
          style={{
            width: 8,
            height: 8,
            borderRadius: "50%",
            backgroundColor: item.isTv ? "#F87171" : "#FDE68A",
            boxShadow: item.isTv ? "0 0 8px #EF4444" : "none",
          }}
        />
      </div>

      {/* Real Documentary News Photo Thumbnail */}
      <div style={{ position: "relative", height: 158, overflow: "hidden", flexShrink: 0 }}>
        <Img
          src={staticFile(item.img)}
          style={{ width: "100%", height: "100%", objectFit: "cover", display: "block" }}
        />
        {item.isTv && (
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              bottom: 0,
              padding: "4px 12px",
              background:
                "linear-gradient(90deg, rgba(15,58,125,0.92) 0%, rgba(185,28,28,0.88) 100%)",
              fontSize: 22,
              fontWeight: 700,
              color: "#FFFFFF",
            }}
          >
            专题报道 · {item.badge}
          </div>
        )}
      </div>

      {/* Editorial Article Viewport */}
      <div
        style={{
          flex: 1,
          padding: "14px 16px",
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          backgroundColor: "#F1F4F9",
        }}
      >
        <div style={{ fontSize: 22, fontWeight: 800, color: "#0F172A", lineHeight: 1.32 }}>
          {item.headline}
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 7, marginTop: 10 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <div
              style={{
                width: 54,
                height: 7,
                borderRadius: 3,
                backgroundColor: item.accent,
                opacity: 0.78,
              }}
            />
            <div style={{ flex: 1, height: 6, borderRadius: 3, backgroundColor: "#CBD5E1" }} />
          </div>
          <div style={{ width: "94%", height: 6, borderRadius: 3, backgroundColor: "#CBD5E1" }} />
          <div style={{ width: "76%", height: 6, borderRadius: 3, backgroundColor: "#DCE3EC" }} />
        </div>
      </div>
    </div>
  );
};
