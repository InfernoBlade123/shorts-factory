// Render cost knobs. Defaults are the engine's full quality. Set at bundle time through REMOTION_* environment
// variables (Remotion passes those into the page), e.g. REMOTION_AO_SAMPLES=8 for faster software rendering.
const num = (v: string | undefined, d: number) => (v !== undefined && v !== "" && !isNaN(Number(v)) ? Number(v) : d);
const env = (typeof process !== "undefined" ? process.env : {}) as Record<string, string | undefined>;
export const QUALITY = {
  /** ambient-occlusion samples (0 = no AO pass) */
  aoSamples: num(env.REMOTION_AO_SAMPLES, 16),
  /** size of the ambient-occlusion buffers relative to the frame (0.5 = half width and height, ~4x cheaper) */
  aoScale: num(env.REMOTION_AO_SCALE, 1),
  /** multisample anti-aliasing of the scene render */
  msaa: num(env.REMOTION_MSAA, 4),
  /** frames drawn per motion-blurred frame */
  blurSamples: num(env.REMOTION_BLUR_SAMPLES, 8),
};
