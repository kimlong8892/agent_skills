/**
 * Scene — A single scene in the diecast video
 *
 * Combines:
 * - OffthreadVideo with playback rate adjustment to match audio duration
 * - Audio track for voiceover
 */

import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  Audio,
  staticFile,
} from "remotion";
import type { SceneData } from "../types";

interface SceneProps {
  scene: SceneData;
}

export const Scene: React.FC<SceneProps> = ({ scene }) => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {/* Video layer — stretched/compressed to match audio duration, MUTED to eliminate any AI-generated BGM */}
      <OffthreadVideo
        src={staticFile(scene.videoSrc)}
        playbackRate={scene.playbackRate}
        muted
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
        }}
      />

      {/* Audio voiceover layer */}
      <Audio src={staticFile(scene.audioSrc)} />
    </AbsoluteFill>
  );
};
