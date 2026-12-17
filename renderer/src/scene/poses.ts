import type {CastMember, Emotion, Line, Timeline} from '../types';

/** Where each cast member stands, left to right.
 * Arm naming: armL is the arm on screen-left (-x), armR on screen-right (+x);
 * positive z-rotation swings armR outward, negative swings armL outward;
 * negative x-rotation swings an arm forward toward the camera. */
export const castX = (count: number): number[] =>
  count === 1 ? [0] : count === 2 ? [-1.25, 1.25] : [-2.3, 0, 2.3];

/** Line being spoken now, else the most recent one (keeps shots stable in gaps). */
export const currentLine = (lines: Line[], frame: number): Line | undefined => {
  let last: Line | undefined;
  for (const l of lines) {
    if (l.startFrame <= frame) last = l;
  }
  return last ?? lines[0];
};

export const speakingLine = (lines: Line[], frame: number): Line | undefined =>
  lines.find((l) => frame >= l.startFrame && frame < l.endFrame);

export type Pose = {
  x: number;
  y: number;
  bodyRotY: number;
  headRotX: number;
  headRotY: number;
  headRotZ: number;
  armL: {x: number; z: number};
  armR: {x: number; z: number};
  legL: number;
  legR: number;
  emotion: Emotion;
  mouth: number;
  blink: boolean;
};

const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const ease = (p: number) => 0.5 - Math.cos(Math.PI * clamp(p)) / 2;

/** Emotion of this character's most recent line, held for 1 s afterwards. */
const emotionFor = (id: string, lines: Line[], frame: number, fps: number): Emotion => {
  let e: Emotion = 'neutral';
  for (const l of lines) {
    if (l.speaker === id && l.startFrame <= frame && frame < l.endFrame + fps) e = l.emotion;
  }
  return e;
};

export const poseFor = (
  member: CastMember,
  index: number,
  tl: Timeline,
  frame: number,
): Pose => {
  const fps = tl.fps;
  const xs = castX(tl.cast.length);
  const homeX = xs[index];
  const t = frame / fps;
  const phase = index * 1.7;
  const own = tl.lines.find((l) => l.speaker === member.id && frame >= l.startFrame && frame < l.endFrame);
  const talking = speakingLine(tl.lines, frame);
  const mouth = tl.mouth[member.id]?.[frame] ?? 0;
  const emotion = emotionFor(member.id, tl.lines, frame, fps);

  // Face the middle of the group a little; turn head toward whoever is talking.
  const bodyRotY = homeX === 0 ? 0 : homeX < 0 ? 0.35 : -0.35;
  let headRotY = 0;
  if (talking && talking.speaker !== member.id) {
    const si = tl.cast.findIndex((c) => c.id === talking.speaker);
    const dx = (xs[si] ?? 0) - homeX;
    headRotY = clamp(dx * 0.25, -0.5, 0.5) - bodyRotY * 0.4;
  } else if (own) {
    headRotY = -bodyRotY * 0.5; // talk toward camera
  }

  const pose: Pose = {
    x: homeX,
    y: 0.015 * Math.sin(t * 2.2 + phase),
    bodyRotY,
    headRotX: own ? mouth * 0.07 + 0.03 * Math.sin(t * 5 + phase) : 0.02 * Math.sin(t * 1.3 + phase),
    headRotY,
    headRotZ: 0,
    armL: {x: 0.05 * Math.sin(t * 2.2 + phase), z: -0.06},
    armR: {x: -0.05 * Math.sin(t * 2.2 + phase), z: 0.06},
    legL: 0,
    legR: 0,
    emotion,
    mouth,
    blink: (frame + index * 37) % Math.round(fps * 3.3) < 4,
  };

  if (emotion === 'sad') pose.headRotX += 0.18;
  if (emotion === 'angry') pose.headRotX -= 0.06;
  if (emotion === 'smug') pose.headRotZ = 0.12;

  if (own) {
    const since = frame - own.startFrame;
    const len = Math.max(1, own.endFrame - own.startFrame);
    const towardCenter = homeX <= 0 ? 1 : -1;
    switch (own.action) {
      case 'wave': {
        const up = ease(since / 8);
        pose.armR = {x: 0, z: 2.7 * up + 0.35 * up * Math.sin(since * 0.6)};
        break;
      }
      case 'point': {
        const up = ease(since / 6);
        // point toward the middle of the group with the arm on that side
        if (towardCenter > 0) pose.armR = {x: -1.45 * up, z: 0.25 * up};
        else pose.armL = {x: -1.45 * up, z: -0.25 * up};
        break;
      }
      case 'shrug': {
        const up = Math.sin(Math.PI * clamp(since / Math.min(len, 24)));
        pose.armL = {x: -0.5 * up, z: -0.6 * up};
        pose.armR = {x: -0.5 * up, z: 0.6 * up};
        pose.headRotZ += 0.15 * up;
        pose.y += 0.05 * up;
        break;
      }
      case 'facepalm': {
        const up = ease(since / 8);
        pose.armR = {x: -2.5 * up, z: -0.45 * up};
        pose.headRotX += 0.25 * up;
        break;
      }
      case 'jump': {
        const p = clamp(since / 14);
        pose.y += 0.6 * Math.sin(Math.PI * p);
        pose.armL = {x: 0, z: -1.2 * Math.sin(Math.PI * p)};
        pose.armR = {x: 0, z: 1.2 * Math.sin(Math.PI * p)};
        break;
      }
      case 'walk_in': {
        const p = clamp(since / 24);
        const from = homeX <= 0 ? -4.5 : 4.5;
        pose.x = from + (homeX - from) * ease(p);
        if (p < 1) {
          const swing = 0.6 * Math.sin(since * 0.7);
          pose.legL = swing;
          pose.legR = -swing;
          pose.armL = {x: -swing, z: -0.06};
          pose.armR = {x: swing, z: 0.06};
          pose.bodyRotY = homeX <= 0 ? 1.2 : -1.2;
        }
        break;
      }
      default:
        break;
    }
  } else {
    // A character with a walk_in line stays off-screen until that line starts.
    const entry = tl.lines.find((l) => l.speaker === member.id && l.action === 'walk_in');
    const firstOwn = tl.lines.find((l) => l.speaker === member.id);
    if (entry && entry === firstOwn && frame < entry.startFrame) pose.x = homeX <= 0 ? -4.5 : 4.5;
  }
  return pose;
};
