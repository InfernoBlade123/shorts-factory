import {loadFont} from '@remotion/fonts';
import React from 'react';
import {interpolate, staticFile, useCurrentFrame} from 'remotion';
import type {Timeline, Word} from './types';
import {speakingLine} from './scene/poses';

export const fontFamily = 'Luckiest Guy';
loadFont({family: fontFamily, url: staticFile('fonts/LuckiestGuy.woff2')});

const CHUNK = 3;

export const outline = (px: number): React.CSSProperties => ({
  WebkitTextStroke: `${px}px #000`,
  paintOrder: 'stroke fill',
  textShadow: '0 8px 0 rgba(0,0,0,0.35)',
});

export const Captions: React.FC<{tl: Timeline}> = ({tl}) => {
  const frame = useCurrentFrame();
  const line = speakingLine(tl.lines, frame);
  if (!line) return null;
  const idx = Math.max(0, line.words.findIndex((w) => frame >= w.startFrame && frame < w.endFrame));
  const start = Math.floor(idx / CHUNK) * CHUNK;
  const chunk: Word[] = line.words.slice(start, start + CHUNK);
  const speaker = tl.cast.find((c) => c.id === line.speaker);
  return (
    <div style={{position: 'absolute', top: '64%', width: '100%', textAlign: 'center', padding: '0 70px', boxSizing: 'border-box'}}>
      {speaker ? (
        <div style={{fontFamily, fontSize: 46, color: speaker.colors.shirt, ...outline(8), marginBottom: 10}}>
          {speaker.name}
        </div>
      ) : null}
      <div style={{fontFamily, fontSize: 96, lineHeight: 1.1, color: '#fff', ...outline(14)}}>
        {chunk.map((w, i) => {
          const active = start + i === idx;
          const pop = active ? interpolate(frame - w.startFrame, [0, 4], [1.18, 1], {extrapolateRight: 'clamp'}) : 1;
          return (
            <span key={`${start + i}`} style={{display: 'inline-block', margin: '0 24px', transform: `scale(${pop})`, transformOrigin: 'center bottom', color: active ? '#FFE14D' : '#fff'}}>
              {w.text.toUpperCase()}
            </span>
          );
        })}
      </div>
    </div>
  );
};
