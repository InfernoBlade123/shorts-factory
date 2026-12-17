export type Emotion = 'neutral' | 'happy' | 'angry' | 'sad' | 'shocked' | 'smug';
export type Action = 'none' | 'wave' | 'point' | 'shrug' | 'facepalm' | 'jump' | 'walk_in';
export type Shot = 'wide' | 'two_shot' | 'closeup_speaker';
export type SetName = 'classroom' | 'bedroom' | 'street' | 'cafe';

export type Word = {text: string; startFrame: number; endFrame: number};

export type Line = {
  speaker: string;
  text: string;
  emotion: Emotion;
  action: Action;
  shot: Shot;
  startFrame: number;
  endFrame: number;
  words: Word[];
};

export type CastMember = {
  id: string;
  name: string;
  hair: 'short' | 'long' | 'cap' | 'none';
  colors: {skin: string; shirt: string; pants: string; hair: string; shoes: string};
};

export type Timeline = {
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  set: SetName;
  cast: CastMember[];
  lines: Line[];
  mouth: Record<string, number[]>;
  hookText: string;
  endCard: string;
};
