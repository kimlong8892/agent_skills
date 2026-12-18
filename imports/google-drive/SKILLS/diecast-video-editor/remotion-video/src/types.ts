/**
 * Shared types for Diecast Video Editor v2 Remotion project
 */

export interface Caption {
  text: string;
  startMs: number;
  endMs: number;
}

export interface SceneData {
  /** Absolute path to video file (.mp4) */
  videoSrc: string;
  /** Absolute path to audio file (.mp3) */
  audioSrc: string;
  /** Duration of this scene in frames (based on audio duration) */
  durationInFrames: number;
  /** Playback rate to sync video with audio: videoDur / audioDur */
  playbackRate: number;
  /** Optional word-level captions */
  captions?: Caption[];
}

export interface DiecastVideoProps {
  [key: string]: unknown;
  /** Array of scenes in order */
  scenes: SceneData[];
  /** Absolute path to logo image for watermark */
  logoSrc: string;
  /** Product dimension text (TikTok Shop AI Policy) displayed in last 4 seconds */
  dimensionsText?: string;
}
