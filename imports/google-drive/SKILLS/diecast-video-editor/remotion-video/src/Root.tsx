/**
 * Root — Remotion root component
 *
 * Registers the DiecastVideo composition with dynamic metadata
 * calculated from input props (total duration from all scenes).
 */

import React from "react";
import { Composition, CalculateMetadataFunction } from "remotion";
import { DiecastVideo } from "./DiecastVideo";
import type { DiecastVideoProps } from "./types";

const FPS = 30;
const WIDTH = 1080;
const HEIGHT = 1920;

const calculateMetadata: CalculateMetadataFunction<DiecastVideoProps> = ({
  props,
}) => {
  const totalDurationInFrames = props.scenes.reduce(
    (sum, scene) => sum + scene.durationInFrames,
    0
  );

  return {
    durationInFrames: Math.max(totalDurationInFrames, 1),
    fps: FPS,
    width: WIDTH,
    height: HEIGHT,
  };
};

// Default props for Remotion Studio preview
const defaultProps: DiecastVideoProps = {
  scenes: [],
  logoSrc: "",
  dimensionsText: "",
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="DiecastVideo"
        component={DiecastVideo}
        durationInFrames={300}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
        defaultProps={defaultProps}
        calculateMetadata={calculateMetadata}
      />
    </>
  );
};
