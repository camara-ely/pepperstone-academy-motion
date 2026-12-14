// The approved curves and recipes as plain functions (Remotion, HTML, canvas). No dependencies.
//   import { recipe } from "./motion.js";
//   const s = recipe("chip.in.scale", t);   // t = seconds since the piece entered; returns 82 … 100.9 … 100
import tokens from "./tokens.json" with { type: "json" };

export function bezier([x1, y1, x2, y2], x) {
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  let lo = 0, hi = 1, s = x;
  for (let i = 0; i < 40; i++) {
    s = (lo + hi) / 2;
    if (3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3 < x) lo = s; else hi = s;
  }
  return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3;
}

const curve = (name, u) => name === "smooth" ? u * u * (3 - 2 * u) : name ? bezier(tokens.curves[name], u) : u;

export function play(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t0, a, c] = keys[i - 1], [t1, b] = keys[i];
    if (t < t1) return a + (b - a) * curve(c, (t - t0) / (t1 - t0));
  }
  return keys[keys.length - 1][1];
}

export const recipe = (path, t) => play(path.split(".").reduce((o, k) => o[k], tokens), t);
export { tokens };
