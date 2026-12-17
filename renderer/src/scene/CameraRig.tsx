import {useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import type {PerspectiveCamera} from 'three';
import type {Line, Timeline} from '../types';
import {castX, currentLine} from './poses';

export const FOV = 40;
const H_TAN = Math.tan(((FOV / 2) * Math.PI) / 180) * (9 / 16);
const distFor = (width: number) => width / (2 * H_TAN);

type Cam = {pos: [number, number, number]; target: [number, number, number]};

export const cameraFor = (tl: Timeline, line: Line | undefined, frame: number): Cam => {
  const xs = castX(tl.cast.length);
  const si = line ? tl.cast.findIndex((c) => c.id === line.speaker) : -1;
  const sx = si >= 0 ? xs[si] : 0;
  const p = line ? Math.min(1, Math.max(0, (frame - line.startFrame) / Math.max(1, line.endFrame - line.startFrame))) : 0;
  const push = 1 - 0.06 * p; // slow push-in during each line
  // big movements need room: never do a close-up on a jump or a walk-in
  const moving = line?.action === 'jump' || line?.action === 'walk_in';
  const shot = moving && line?.shot === 'closeup_speaker' ? 'two_shot' : line?.shot ?? 'wide';

  if (shot === 'closeup_speaker' && si >= 0) {
    return {pos: [sx * 0.8, 2.55, 4.7 * push], target: [sx, 2.05, 0]};
  }
  if (shot === 'two_shot' && si >= 0 && xs.length >= 2) {
    // speaker plus nearest neighbour
    let ni = si === 0 ? 1 : si - 1;
    if (si > 0 && si < xs.length - 1 && Math.abs(xs[si + 1] - sx) < Math.abs(xs[si - 1] - sx)) ni = si + 1;
    const cx = (sx + xs[ni]) / 2;
    const d = distFor(Math.abs(sx - xs[ni]) + 2.0);
    return {pos: [cx, 2.5, d * push], target: [cx, 1.8, 0]};
  }
  const spread = Math.max(...xs) - Math.min(...xs);
  const d = distFor(spread + 2.4);
  return {pos: [0, 2.7, d * push], target: [0, 1.55, 0]};
};

export const CameraRig: React.FC<{tl: Timeline; frame: number}> = ({tl, frame}) => {
  const camera = useThree((s) => s.camera) as PerspectiveCamera;
  const {pos, target} = cameraFor(tl, currentLine(tl.lines, frame), frame);
  useLayoutEffect(() => {
    camera.fov = FOV;
    camera.near = 0.1;
    camera.far = 200;
    camera.position.set(...pos);
    camera.lookAt(...target);
    camera.updateProjectionMatrix();
  }, [camera, pos, target]);
  return null;
};
