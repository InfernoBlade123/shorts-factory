import React from 'react';
import {Composition} from 'remotion';
import {Episode} from './Episode';
import sample from './sample-props.json';
import type {Timeline} from './types';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Episode"
    component={Episode}
    defaultProps={sample as unknown as Timeline}
    durationInFrames={(sample as Timeline).durationInFrames}
    fps={30}
    width={1080}
    height={1920}
    calculateMetadata={({props}) => ({
      durationInFrames: props.durationInFrames,
      fps: props.fps,
      width: props.width,
      height: props.height,
    })}
  />
);
