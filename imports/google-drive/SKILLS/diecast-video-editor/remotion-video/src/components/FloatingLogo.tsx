/**
 * FloatingLogo — Semi-transparent watermark that moves around the video
 *
 * The logo stays parked at a position and smoothly transitions to a new
 * position every ~20 seconds. Stays semi-transparent (opacity ~0.2)
 * to prevent video copying while keeping the focus on the product.
 */

import React from "react";
import {
  useCurrentFrame,
  useVideoConfig,
  Img,
  interpolate,
  Easing,
  staticFile,
} from "remotion";

interface FloatingLogoProps {
  /** Absolute path to logo image */
  logoSrc: string;
  /** Logo size in pixels */
  size?: number;
  /** Base opacity (0-1) */
  opacity?: number;
}

/** Safe positions for 1080x1920 canvas (Top-left reserved for Dimension Badge) */
const POSITIONS = [
  { x: 920, y: 120 },     // top-right
  { x: 60, y: 1700 },     // bottom-left
  { x: 880, y: 1400 },    // bottom-right
  { x: 460, y: 900 },     // center
  { x: 900, y: 800 },     // right-middle
  { x: 80, y: 1100 },     // left-middle
  { x: 500, y: 200 },     // top-center
];

export const FloatingLogo: React.FC<FloatingLogoProps> = ({
  logoSrc,
  size = 110,
  opacity = 0.2,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Change position every ~20 seconds
  const cycleDuration = Math.round(20 * fps); // 600 frames at 30fps
  const moveDuration = Math.round(1.5 * fps);  // 45 frames (1.5 seconds) to move
  const totalPositions = POSITIONS.length;

  const currentPosIndex = Math.floor(frame / cycleDuration) % totalPositions;
  const nextPosIndex = (currentPosIndex + 1) % totalPositions;
  const frameInCycle = frame % cycleDuration;

  const currentPos = POSITIONS[currentPosIndex];
  const nextPos = POSITIONS[nextPosIndex];

  // Remain stationary for (cycleDuration - moveDuration), then glide to next position
  const moveStartFrame = cycleDuration - moveDuration;
  const moveProgress = interpolate(
    frameInCycle,
    [moveStartFrame, cycleDuration],
    [0, 1],
    {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.cubic),
    }
  );

  const x = interpolate(moveProgress, [0, 1], [currentPos.x, nextPos.x]);
  const y = interpolate(moveProgress, [0, 1], [currentPos.y, nextPos.y]);

  // Subtle opacity pulsing (slow, gentle)
  const opacityPulse = interpolate(
    Math.sin((frame / fps) * Math.PI * 0.2),
    [-1, 1],
    [opacity * 0.8, opacity * 1.2]
  );

  // Subtle rotation
  const rotation = interpolate(
    Math.sin((frame / fps) * Math.PI * 0.1),
    [-1, 1],
    [-3, 3]
  );

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: size,
        height: size,
        opacity: opacityPulse,
        transform: `rotate(${rotation}deg)`,
        pointerEvents: "none",
        zIndex: 20,
        filter: "blur(0.5px)",
      }}
    >
      <Img
        src={staticFile(logoSrc)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "contain",
          borderRadius: "50%",
        }}
      />
    </div>
  );
};
