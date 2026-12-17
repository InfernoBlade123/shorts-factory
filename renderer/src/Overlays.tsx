import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {fontFamily, outline} from './Captions';
import type {Timeline} from './types';

export const HookText: React.FC<{tl: Timeline}> = ({tl}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const end = Math.round(2.6 * fps);
  if (frame > end) return null;
  const s = spring({frame, fps, config: {damping: 12}});
  const fade = interpolate(frame, [end - 6, end], [1, 0], {extrapolateLeft: 'clamp'});
  return (
    <div style={{position: 'absolute', top: '9%', width: '100%', display: 'flex', justifyContent: 'center', opacity: fade}}>
      <div style={{transform: `scale(${s}) rotate(-2deg)`, background: '#fff', borderRadius: 28, padding: '22px 44px', border: '8px solid #000', boxShadow: '0 12px 0 rgba(0,0,0,0.35)', maxWidth: 900}}>
        <div style={{fontFamily, fontSize: 82, color: '#111', textAlign: 'center', lineHeight: 1.05}}>{tl.hookText.toUpperCase()}</div>
      </div>
    </div>
  );
};

export const EndCard: React.FC<{tl: Timeline}> = ({tl}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const last = tl.lines[tl.lines.length - 1];
  const start = last ? last.endFrame + 4 : 0;
  if (frame < start) return null;
  const s = spring({frame: frame - start, fps, config: {damping: 10}});
  return (
    <div style={{position: 'absolute', inset: 0, background: `rgba(0,0,0,${0.45 * Math.min(1, s)})`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily, fontSize: 150, color: '#FFE14D', transform: `scale(${s})`, ...outline(18), textAlign: 'center', padding: '0 60px'}}>
        {tl.endCard.toUpperCase()}
      </div>
      <div style={{fontFamily, fontSize: 60, color: '#fff', marginTop: 30, opacity: s, ...outline(10)}}>FOLLOW FOR MORE</div>
    </div>
  );
};
