/**
 * AnimatedCaption — TikTok-style word-by-word animated subtitles
 *
 * Displays captions with the current word highlighted in gold,
 * showing a sliding window of ~6 words at a time.
 */

import React, { useMemo } from "react";
import {
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import type { Caption } from "../types";

interface AnimatedCaptionProps {
  captions: Caption[];
  /** Offset in frames from the start of the composition (for scenes in a Series) */
  startFrame?: number;
}

/** How many words to show in the sliding window */
const WINDOW_SIZE = 6;

export const AnimatedCaption: React.FC<AnimatedCaptionProps> = ({
  captions,
  startFrame = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const currentTimeMs = ((frame - startFrame) / fps) * 1000;

  // Find active word index
  const activeIndex = useMemo(() => {
    for (let i = captions.length - 1; i >= 0; i--) {
      if (currentTimeMs >= captions[i].startMs) {
        return i;
      }
    }
    return -1;
  }, [captions, currentTimeMs]);

  if (activeIndex < 0) return null;

  // Sliding window: show words around active index
  const windowStart = Math.max(
    0,
    Math.floor(activeIndex / WINDOW_SIZE) * WINDOW_SIZE
  );
  const windowEnd = Math.min(captions.length, windowStart + WINDOW_SIZE);
  const visibleCaptions = captions.slice(windowStart, windowEnd);

  // Entrance animation for each new window group
  const windowGroupFrame = useMemo(() => {
    const firstCaption = visibleCaptions[0];
    if (!firstCaption) return 0;
    return Math.floor((firstCaption.startMs / 1000) * fps) + startFrame;
  }, [visibleCaptions, fps, startFrame]);

  const entranceProgress = spring({
    frame: frame - windowGroupFrame,
    fps,
    config: {
      damping: 15,
      stiffness: 120,
      mass: 0.8,
    },
  });

  const containerY = interpolate(entranceProgress, [0, 1], [30, 0]);
  const containerOpacity = interpolate(entranceProgress, [0, 1], [0, 1]);

  return (
    <div
      style={{
        position: "absolute",
        bottom: "22%",
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        pointerEvents: "none",
        zIndex: 10,
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          alignItems: "center",
          gap: "6px 10px",
          maxWidth: "90%",
          padding: "12px 24px",
          borderRadius: "16px",
          backgroundColor: "rgba(0, 0, 0, 0.45)",
          backdropFilter: "blur(8px)",
          transform: `translateY(${containerY}px)`,
          opacity: containerOpacity,
        }}
      >
        {visibleCaptions.map((caption, i) => {
          const globalIndex = windowStart + i;
          const isActive = globalIndex === activeIndex;
          const isPast = globalIndex < activeIndex;

          // Scale animation for active word
          const wordScale = isActive
            ? spring({
                frame:
                  frame -
                  Math.floor((caption.startMs / 1000) * fps) -
                  startFrame,
                fps,
                config: { damping: 12, stiffness: 200, mass: 0.5 },
              })
            : 1;

          const scale = isActive
            ? interpolate(wordScale, [0, 1], [0.85, 1.12])
            : 1;

          return (
            <span
              key={`${globalIndex}-${caption.text}`}
              style={{
                fontFamily: "'Inter', 'Noto Sans', sans-serif",
                fontSize: 52,
                fontWeight: 800,
                lineHeight: 1.3,
                color: isActive ? "#FFD700" : isPast ? "#E2E8F0" : "#FFFFFF",
                textShadow: isActive
                  ? "0 0 20px rgba(255, 215, 0, 0.6), 0 2px 8px rgba(0,0,0,0.8)"
                  : "0 2px 6px rgba(0,0,0,0.8), 0 0 3px rgba(0,0,0,0.5)",
                transform: `scale(${scale})`,
                transition: "color 0.1s ease",
                display: "inline-block",
              }}
            >
              {caption.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};
