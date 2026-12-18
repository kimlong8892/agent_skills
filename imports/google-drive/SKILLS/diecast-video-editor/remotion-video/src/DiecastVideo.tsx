/**
 * DiecastVideo — Main composition for the diecast video editor
 *
 * Renders all scenes in sequence using <Series>,
 * with a floating logo watermark and optional top-left dimension badge overlay.
 */

import React from "react";
import { AbsoluteFill, Series } from "remotion";
import type { DiecastVideoProps } from "./types";
import { Scene } from "./components/Scene";
import { FloatingLogo } from "./components/FloatingLogo";
import { DimensionOverlay } from "./components/DimensionOverlay";

export const DiecastVideo: React.FC<DiecastVideoProps> = ({
  scenes,
  logoSrc,
  dimensionsText,
}) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {/* Scenes rendered in sequence */}
      <Series>
        {scenes.map((scene, index) => (
          <Series.Sequence
            key={index}
            durationInFrames={scene.durationInFrames}
          >
            <Scene scene={scene} />
          </Series.Sequence>
        ))}
      </Series>

      {/* Top-Left Dimension Badge Overlay (TikTok Shop compliance) */}
      {dimensionsText ? (
        <DimensionOverlay dimensionsText={dimensionsText} />
      ) : null}

      {/* Floating logo watermark — always on top */}
      {logoSrc && <FloatingLogo logoSrc={logoSrc} />}
    </AbsoluteFill>
  );
};
