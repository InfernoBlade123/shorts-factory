import React from 'react';
import type {SetName} from '../types';

type V3 = [number, number, number];

const B: React.FC<{s: V3; p: V3; c: string; r?: V3; e?: string}> = ({s, p, c, r, e}) => (
  <mesh position={p} rotation={r}>
    <boxGeometry args={s} />
    <meshStandardMaterial color={c} roughness={0.85} emissive={e ?? '#000000'} emissiveIntensity={e ? 0.6 : 0} />
  </mesh>
);

const WALL_Z = -3.2;

const Room: React.FC<{wall: string; floor: string; trim: string}> = ({wall, floor, trim}) => (
  <group>
    <B s={[30, 0.1, 30]} p={[0, -0.05, 5]} c={floor} />
    <B s={[30, 14, 0.2]} p={[0, 7, WALL_Z - 0.1]} c={wall} />
    <B s={[30, 0.35, 0.1]} p={[0, 0.17, WALL_Z + 0.05]} c={trim} />
  </group>
);

const Window: React.FC<{x: number; y: number; w?: number; h?: number}> = ({x, y, w = 1.8, h = 1.6}) => (
  <group position={[x, y, WALL_Z + 0.02]}>
    <B s={[w + 0.2, h + 0.2, 0.08]} p={[0, 0, 0]} c="#f4f1ea" />
    <B s={[w, h, 0.1]} p={[0, 0, 0.02]} c="#9fd3ff" e="#6fb6ff" />
    <B s={[0.08, h, 0.12]} p={[0, 0, 0.04]} c="#f4f1ea" />
    <B s={[w, 0.08, 0.12]} p={[0, 0, 0.04]} c="#f4f1ea" />
  </group>
);

const Classroom = () => (
  <group>
    <Room wall="#efe2c4" floor="#b98552" trim="#7a5230" />
    <B s={[4.6, 2.0, 0.1]} p={[0, 3.3, WALL_Z + 0.05]} c="#6b4a2b" />
    <B s={[4.3, 1.75, 0.12]} p={[0, 3.3, WALL_Z + 0.08]} c="#2f5d46" />
    <B s={[1.2, 0.04, 0.02]} p={[-0.9, 3.7, WALL_Z + 0.16]} c="#e8f0e8" />
    <B s={[0.8, 0.04, 0.02]} p={[0.6, 3.1, WALL_Z + 0.16]} c="#e8f0e8" />
    <Window x={-4.6} y={3.2} />
    <Window x={4.6} y={3.2} />
    <mesh position={[3.0, 5.0, WALL_Z + 0.05]} rotation={[Math.PI / 2, 0, 0]}>
      <cylinderGeometry args={[0.35, 0.35, 0.08, 32]} />
      <meshStandardMaterial color="#ffffff" />
    </mesh>
    {[-3.2, 3.2].map((x) => (
      <group key={x} position={[x, 0, -1.6]}>
        <B s={[1.6, 0.12, 0.9]} p={[0, 1.15, 0]} c="#d9a066" />
        <B s={[0.1, 1.1, 0.1]} p={[-0.7, 0.55, -0.35]} c="#555" />
        <B s={[0.1, 1.1, 0.1]} p={[0.7, 0.55, -0.35]} c="#555" />
        <B s={[0.1, 1.1, 0.1]} p={[-0.7, 0.55, 0.35]} c="#555" />
        <B s={[0.1, 1.1, 0.1]} p={[0.7, 0.55, 0.35]} c="#555" />
      </group>
    ))}
  </group>
);

const Bedroom = () => (
  <group>
    <Room wall="#b9c7ec" floor="#8d6b50" trim="#f2f2f2" />
    <Window x={2.6} y={3.2} />
    <group position={[-3.0, 0, -2.0]}>
      <B s={[2.4, 0.5, 2.0]} p={[0, 0.35, 0]} c="#5a3d2b" />
      <B s={[2.3, 0.3, 1.9]} p={[0, 0.75, 0]} c="#f3f3f3" />
      <B s={[2.3, 0.32, 1.3]} p={[0, 0.8, 0.3]} c="#e84a5f" />
      <B s={[0.8, 0.25, 0.5]} p={[-0.5, 1.0, -0.6]} c="#ffffff" />
      <B s={[2.4, 1.6, 0.15]} p={[0, 1.0, -1.0]} c="#5a3d2b" />
    </group>
    <B s={[1.1, 1.5, 0.05]} p={[-0.6, 3.6, WALL_Z + 0.05]} c="#ffcf4a" />
    <B s={[0.9, 1.2, 0.05]} p={[0.7, 3.4, WALL_Z + 0.05]} c="#5ad1a5" />
    <group position={[3.6, 0, -2.4]}>
      <B s={[0.9, 1.0, 0.7]} p={[0, 0.5, 0]} c="#f2f2f2" />
      <B s={[0.12, 0.6, 0.12]} p={[0, 1.3, 0]} c="#333" />
      <B s={[0.5, 0.35, 0.5]} p={[0, 1.7, 0]} c="#fff1b8" e="#ffd76a" />
    </group>
  </group>
);

const Street = () => {
  const buildings: Array<[number, number, string]> = [
    [-6, 9, '#d96c4a'], [-3, 12, '#6a8caf'], [0, 8, '#e3b04b'], [3, 11, '#8a6fb0'], [6, 9.5, '#5aa36e'],
  ];
  return (
    <group>
      <color attach="background" args={['#8fd0ff']} />
      <B s={[40, 0.1, 30]} p={[0, -0.05, 5]} c="#55585e" />
      <B s={[40, 0.25, 4]} p={[0, 0.12, -3.5]} c="#b9b9b9" />
      {[-6, -2, 2, 6].map((x) => (
        <B key={x} s={[1.6, 0.02, 0.2]} p={[x, 0.01, 1.8]} c="#f6f6f6" />
      ))}
      {buildings.map(([x, h, col]) => (
        <group key={x} position={[x, 0, -7]}>
          <B s={[2.9, h, 3]} p={[0, h / 2, 0]} c={col} />
          {Array.from({length: Math.floor(h / 1.6)}).map((_, row) =>
            [-0.7, 0.7].map((wx) => (
              <B key={`${row}-${wx}`} s={[0.6, 0.8, 0.05]} p={[wx, 1.4 + row * 1.6, 1.52]} c="#cfeaff" e="#9fd3ff" />
            )),
          )}
        </group>
      ))}
      <group position={[3.8, 0, -2.6]}>
        <B s={[0.15, 4.2, 0.15]} p={[0, 2.1, 0]} c="#2d2d2d" />
        <B s={[0.9, 0.12, 0.15]} p={[-0.4, 4.2, 0]} c="#2d2d2d" />
        <B s={[0.4, 0.2, 0.3]} p={[-0.8, 4.05, 0]} c="#fff6c8" e="#ffe58a" />
      </group>
    </group>
  );
};

const Cafe = () => (
  <group>
    <Room wall="#7a5640" floor="#e8dcc8" trim="#3b2a20" />
    {Array.from({length: 8}).map((_, i) => (
      <B key={i} s={[30, 0.02, 0.6]} p={[0, 0.005, -3 + i * 1.2]} c="#cbbba3" />
    ))}
    <group position={[0, 0, -2.4]}>
      <B s={[6, 1.3, 0.9]} p={[0, 0.65, 0]} c="#3b2a20" />
      <B s={[6.2, 0.1, 1.0]} p={[0, 1.33, 0]} c="#d9c3a5" />
      <B s={[0.5, 0.7, 0.5]} p={[1.8, 1.73, 0]} c="#c0c0c0" />
    </group>
    <B s={[3.2, 1.4, 0.06]} p={[0, 4.0, WALL_Z + 0.05]} c="#1e1e1e" />
    {[0, 1, 2].map((r) => (
      <B key={r} s={[2.2 - r * 0.4, 0.06, 0.02]} p={[-0.2, 4.4 - r * 0.35, WALL_Z + 0.1]} c="#f4e6c8" />
    ))}
    {[-4.5, 4.5].map((x) => (
      <group key={x} position={[x, 0, -1.2]}>
        <mesh position={[0, 1.1, 0]}>
          <cylinderGeometry args={[0.7, 0.7, 0.08, 32]} />
          <meshStandardMaterial color="#f2efe9" />
        </mesh>
        <B s={[0.12, 1.1, 0.12]} p={[0, 0.55, 0]} c="#333" />
      </group>
    ))}
    {[-5, 5].map((x) => (
      <mesh key={x} position={[x, 5.6, -1]}>
        <sphereGeometry args={[0.25, 16, 16]} />
        <meshStandardMaterial color="#fff0c0" emissive="#ffcf70" emissiveIntensity={0.8} />
      </mesh>
    ))}
  </group>
);

export const SetPiece: React.FC<{name: SetName}> = ({name}) => {
  switch (name) {
    case 'classroom':
      return <Classroom />;
    case 'bedroom':
      return <Bedroom />;
    case 'street':
      return <Street />;
    case 'cafe':
      return <Cafe />;
    default:
      return <Classroom />;
  }
};
