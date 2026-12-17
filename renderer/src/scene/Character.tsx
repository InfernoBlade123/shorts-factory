import React from 'react';
import type {CastMember} from '../types';
import type {Pose} from './poses';

// Sizes (world units). Feet at y=0, hips at 1.0, shoulders at 2.0, head centre at 2.38.
const HEAD = 0.76;
const HEAD_Y = 2.38;

const Box: React.FC<{
  size: [number, number, number];
  position?: [number, number, number];
  rotation?: [number, number, number];
  color: string;
  rough?: number;
}> = ({size, position, rotation, color, rough = 0.75}) => (
  <mesh position={position} rotation={rotation}>
    <boxGeometry args={size} />
    <meshStandardMaterial color={color} roughness={rough} />
  </mesh>
);

/** Limb that hangs from a pivot (shoulder or hip). */
const Limb: React.FC<{
  pivot: [number, number, number];
  rot: [number, number, number];
  color: string;
  endColor?: string;
  endFrom?: number;
}> = ({pivot, rot, color, endColor, endFrom = 0.82}) => (
  <group position={pivot} rotation={rot}>
    <Box size={[0.48, endColor ? endFrom : 1, 0.48]} position={[0, endColor ? -endFrom / 2 : -0.5, 0]} color={color} />
    {endColor ? (
      <Box size={[0.5, 1 - endFrom, 0.5]} position={[0, -endFrom - (1 - endFrom) / 2, 0]} color={endColor} />
    ) : null}
  </group>
);

const Face: React.FC<{pose: Pose}> = ({pose}) => {
  const z = HEAD / 2 + 0.006;
  const e = pose.emotion;
  const eyeH = pose.blink ? 0.02 : e === 'shocked' ? 0.19 : e === 'smug' ? 0.07 : 0.14;
  const eyeW = e === 'shocked' ? 0.12 : 0.1;
  // eyebrow angle: angry = inner ends down, sad = inner ends up
  const browTilt = e === 'angry' ? 0.45 : e === 'sad' ? -0.35 : 0;
  const browY = e === 'shocked' ? 0.27 : e === 'happy' ? 0.23 : e === 'angry' ? 0.17 : 0.2;
  const smugRaise = e === 'smug' ? 0.05 : 0;
  const open = Math.max(e === 'shocked' ? 0.1 : 0, pose.mouth * 0.16);
  const mouthW = e === 'happy' ? 0.26 : e === 'shocked' ? 0.14 : 0.2;
  const mouthX = e === 'smug' ? 0.05 : 0;
  const cornerDrop = e === 'sad' || e === 'angry' ? -1 : e === 'happy' || e === 'smug' ? 1 : 0;
  return (
    <group position={[0, 0, z]}>
      {/* eyes */}
      <Box size={[eyeW, eyeH, 0.01]} position={[-0.15, 0.06, 0]} color="#151515" rough={0.3} />
      <Box size={[eyeW, eyeH, 0.01]} position={[0.15, 0.06, 0]} color="#151515" rough={0.3} />
      {!pose.blink && eyeH > 0.05 ? (
        <>
          <Box size={[0.035, 0.035, 0.012]} position={[-0.13, 0.1, 0.001]} color="#ffffff" />
          <Box size={[0.035, 0.035, 0.012]} position={[0.17, 0.1, 0.001]} color="#ffffff" />
        </>
      ) : null}
      {/* eyebrows */}
      <Box size={[0.17, 0.04, 0.01]} position={[-0.15, browY, 0]} rotation={[0, 0, -browTilt]} color="#2b1d14" />
      <Box size={[0.17, 0.04, 0.01]} position={[0.15, browY + smugRaise, 0]} rotation={[0, 0, browTilt]} color="#2b1d14" />
      {/* mouth: centre bar opens with the voice; corners show the mood */}
      <Box size={[mouthW, 0.035 + open, 0.01]} position={[mouthX, -0.16 - open / 2, 0]} color="#3a0d0d" rough={0.4} />
      {cornerDrop !== 0 ? (
        <>
          <Box size={[0.06, 0.035, 0.01]} position={[mouthX - mouthW / 2 - 0.02, -0.16 + 0.025 * cornerDrop, 0]} rotation={[0, 0, -0.6 * cornerDrop]} color="#3a0d0d" />
          <Box size={[0.06, 0.035, 0.01]} position={[mouthX + mouthW / 2 + 0.02, -0.16 + 0.025 * cornerDrop, 0]} rotation={[0, 0, 0.6 * cornerDrop]} color="#3a0d0d" />
        </>
      ) : null}
    </group>
  );
};

const Hair: React.FC<{style: CastMember['hair']; color: string}> = ({style, color}) => {
  const h = HEAD / 2;
  if (style === 'none') return null;
  if (style === 'cap') {
    return (
      <group>
        <Box size={[HEAD + 0.04, 0.22, HEAD + 0.04]} position={[0, h + 0.06, 0]} color={color} />
        <Box size={[HEAD * 0.8, 0.05, 0.3]} position={[0, h - 0.03, h + 0.15]} color={color} />
      </group>
    );
  }
  return (
    <group>
      <Box size={[HEAD + 0.06, 0.16, HEAD + 0.06]} position={[0, h + 0.03, 0]} color={color} />
      <Box size={[HEAD + 0.06, 0.12, 0.1]} position={[0, h - 0.06, h + 0.02]} color={color} />
      <Box size={[HEAD + 0.06, style === 'long' ? 1.05 : 0.45, 0.12]} position={[0, style === 'long' ? -0.12 : h - 0.18, -h - 0.04]} color={color} />
      {style === 'long' ? (
        <>
          <Box size={[0.1, 0.75, HEAD * 0.6]} position={[-h - 0.04, -0.05, -0.12]} color={color} />
          <Box size={[0.1, 0.75, HEAD * 0.6]} position={[h + 0.04, -0.05, -0.12]} color={color} />
        </>
      ) : null}
    </group>
  );
};

export const Character: React.FC<{member: CastMember; pose: Pose}> = ({member, pose}) => {
  const c = member.colors;
  return (
    <group position={[pose.x, pose.y, 0]} rotation={[0, pose.bodyRotY, 0]}>
      {/* soft blob shadow on the floor */}
      <mesh position={[0, 0.01 - pose.y, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[0.75, 32]} />
        <meshBasicMaterial color="#000000" transparent opacity={Math.max(0.12, 0.3 - pose.y * 0.25)} />
      </mesh>
      <Limb pivot={[-0.25, 1.0, 0]} rot={[pose.legL, 0, 0]} color={c.pants} endColor={c.shoes} />
      <Limb pivot={[0.25, 1.0, 0]} rot={[pose.legR, 0, 0]} color={c.pants} endColor={c.shoes} />
      <Box size={[1.0, 1.0, 0.5]} position={[0, 1.5, 0]} color={c.shirt} />
      <Limb pivot={[-0.74, 1.94, 0]} rot={[pose.armL.x, 0, pose.armL.z]} color={c.shirt} endColor={c.skin} endFrom={0.62} />
      <Limb pivot={[0.74, 1.94, 0]} rot={[pose.armR.x, 0, pose.armR.z]} color={c.shirt} endColor={c.skin} endFrom={0.62} />
      <group position={[0, 2.0, 0]} rotation={[pose.headRotX, pose.headRotY, pose.headRotZ]}>
        <group position={[0, HEAD_Y - 2.0, 0]}>
          <Box size={[HEAD, HEAD, HEAD]} color={c.skin} rough={0.6} />
          <Face pose={pose} />
          <Hair style={member.hair} color={c.hair} />
        </group>
      </group>
    </group>
  );
};

export const HEAD_CENTER_Y = HEAD_Y;
