import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {Captions} from './Captions';
import {EndCard, HookText} from './Overlays';
import {CameraRig, FOV} from './scene/CameraRig';
import {Character} from './scene/Character';
import {poseFor} from './scene/poses';
import {SetPiece} from './scene/Sets';
import type {Timeline} from './types';

export const Episode: React.FC<Timeline> = (tl) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  return (
    <AbsoluteFill style={{backgroundColor: '#1a1a1a'}}>
      <ThreeCanvas width={width} height={height} camera={{fov: FOV, position: [0, 2.6, 10]}}>
        <CameraRig tl={tl} frame={frame} />
        <ambientLight intensity={0.9} />
        <hemisphereLight args={['#ffffff', '#8a7a6a', 0.9]} />
        <directionalLight position={[3, 8, 6]} intensity={1.6} />
        <directionalLight position={[-5, 3, 4]} intensity={0.5} />
        <SetPiece name={tl.set} />
        {tl.cast.map((m, i) => (
          <Character key={m.id} member={m} pose={poseFor(m, i, tl, frame)} />
        ))}
      </ThreeCanvas>
      <Captions tl={tl} />
      <HookText tl={tl} />
      <EndCard tl={tl} />
    </AbsoluteFill>
  );
};
