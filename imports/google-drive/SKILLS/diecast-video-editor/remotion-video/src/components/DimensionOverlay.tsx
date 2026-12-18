/**
 * DimensionOverlay — Hiển thị kích thước thực tế sản phẩm ở góc trên bên trái
 * theo yêu cầu chuẩn chính sách TikTok Shop.
 */

import React from "react";
import {
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";

interface DimensionOverlayProps {
  dimensionsText: string;
}

export const DimensionOverlay: React.FC<DimensionOverlayProps> = ({
  dimensionsText,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!dimensionsText) {
    return null;
  }

  // Animation xuất hiện mượt mà ở đầu video (0 -> 15 frames)
  const entrance = spring({
    frame,
    fps,
    config: {
      damping: 14,
      mass: 0.6,
      stiffness: 100,
    },
  });

  const opacity = interpolate(frame, [0, 12], [0, 1], {
    extrapolateRight: "clamp",
  });

  const translateY = interpolate(entrance, [0, 1], [-20, 0]);

  return (
    <div
      style={{
        position: "absolute",
        top: 70, // Safe area góc trên bên trái (tránh bị che bởi status bar TikTok)
        left: 45,
        zIndex: 50,
        pointerEvents: "none",
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 10,
          background: "linear-gradient(135deg, rgba(15, 23, 42, 0.88) 0%, rgba(30, 41, 59, 0.82) 100%)",
          backdropFilter: "blur(16px)",
          WebkitBackdropFilter: "blur(16px)",
          border: "1.5px solid rgba(245, 158, 11, 0.65)",
          borderRadius: 20,
          padding: "12px 22px",
          boxShadow: "0 10px 30px rgba(0, 0, 0, 0.6), 0 0 20px rgba(245, 158, 11, 0.25)",
        }}
      >
        <span
          style={{
            display: "inline-block",
            width: 10,
            height: 10,
            borderRadius: "50%",
            backgroundColor: "#22C55E",
            boxShadow: "0 0 10px #22C55E",
            flexShrink: 0,
          }}
        />
        <span
          style={{
            fontSize: 25,
            fontWeight: 700,
            color: "#FFFFFF",
            letterSpacing: 0.5,
            textShadow: "0 2px 8px rgba(0,0,0,0.8)",
            fontFamily: "system-ui, -apple-system, 'SF Pro Display', Roboto, sans-serif",
            whiteSpace: "nowrap",
          }}
        >
          {dimensionsText.startsWith("📐") ? dimensionsText : `📐 ${dimensionsText}`}
        </span>
      </div>
    </div>
  );
};
