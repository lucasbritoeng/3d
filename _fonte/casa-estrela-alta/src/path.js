import { nav } from './data.js';
const G = nav.g.map(b => { const s = atob(b), a = new Uint8Array(nav.w * nav.h); for (let i = 0; i < a.length; i++) a[i] = (s.charCodeAt(i >> 3) >> (7 - (i & 7))) & 1; return a; });
const W = nav.w, H = nav.h, ix = (x, y) => [Math.floor((x - nav.x) / nav.s), Math.floor((y - nav.y) / nav.s)], xy = (i, j) => [nav.x + (i + .5) * nav.s, nav.y + (j + .5) * nav.s];
export const free = (f, x, y) => { const [i, j] = ix(x, y); return i >= 0 && j >= 0 && i < W && j < H && G[f][j * W + i] === 1; };
export function near(f, x, y, max = 2.5) { if (free(f, x, y)) return [x, y]; const [a, b] = ix(x, y); let best = null, bd = (max / nav.s) ** 2; const R = Math.ceil(max / nav.s); for (let j = Math.max(0, b - R); j <= Math.min(H - 1, b + R); j++) for (let i = Math.max(0, a - R); i <= Math.min(W - 1, a + R); i++) if (G[f][j * W + i]) { const d = (i - a) ** 2 + (j - b) ** 2; if (d < bd) { bd = d; best = [i, j]; } } return best && xy(...best); }
const los = (f, a, b) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(d / .05); for (let k = 0; k <= n; k++) if (!free(f, a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)) return false; return true; };
function astar(f, A, B) {
  const [ai, aj] = ix(...A), [bi, bj] = ix(...B), s = aj * W + ai, t = bj * W + bi, g = new Float32Array(W * H).fill(1e9), from = new Int32Array(W * H).fill(-1), done = new Uint8Array(W * H), heap = [[0, s]]; g[s] = 0;
  const up = e => { heap.push(e); let i = heap.length - 1; while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break;[heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } }, pop = () => { const r = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[i][0] <= heap[c][0]) break;[heap[i], heap[c]] = [heap[c], heap[i]]; i = c; } } return r; };
  const open = (i, j) => i >= 0 && j >= 0 && i < W && j < H && G[f][j * W + i];
  while (heap.length) { const [, u] = pop(); if (done[u]) continue; done[u] = 1; if (u === t) break; const i = u % W, j = (u - i) / W; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { if (!a && !b) continue; const x = i + a, y = j + b; if (!open(x, y) || (a && b && (!open(x, j) || !open(i, y)))) continue; let pen = 0; for (const [p, q] of [[2, 0], [-2, 0], [0, 2], [0, -2]]) if (!open(x + p, y + q)) pen += .5; const v = y * W + x, c = g[u] + Math.hypot(a, b) * (1 + pen); if (c < g[v]) { g[v] = c; from[v] = u; up([c + Math.hypot(x - bi, y - bj), v]); } } }
  if (from[t] < 0 && s !== t) return null; const P = []; for (let u = t; u >= 0; u = from[u]) P.push(xy(u % W, Math.floor(u / W))); P.reverse(); P[0] = A; P[P.length - 1] = B;
  const o = [P[0]]; let k = 0; while (k < P.length - 1) { let n = Math.min(P.length - 1, k + 60); while (n > k + 1 && !los(f, P[k], P[n])) n--; o.push(P[n]); k = n; } return o;
}
export const floorZ = (x, y) => y < -1.5 ? -.4 : y < 0 ? -.25 : y < 2.15 ? -.25 + .22 * y / 2.15 : 0;
const UP = [[2.1, 8.55, 0], [2.1, 8.2, .08], [2.1, 5.3, 1.5], [2.2, 4.85, 1.5], [3.2, 4.85, 1.6], [3.3, 5.3, 1.72], [3.3, 8.1, 3.15], [3.3, 8.6, 3.15]];
// caminho com altura: [x, y, z]
export function route(A, B) {
  const fl = z => z > 2.4 ? 1 : 0, fa = fl(A[2]), fb = fl(B[2]), lift = (f, L) => L && L.map(p => [p[0], p[1], f ? 3.15 : floorZ(...p)]);
  const na = near(fa, A[0], A[1]), nb = near(fb, B[0], B[1]); if (!na || !nb) return null; if (fa === fb) return lift(fa, astar(fa, na, nb));
  const S = fa ? [...UP].reverse() : UP, p = near(fa, S[0][0], S[0][1]), q = near(fb, S.at(-1)[0], S.at(-1)[1]), a = lift(fa, astar(fa, na, p)), b = lift(fb, astar(fb, q, nb)); return a && b && [...a, ...S, ...b];
}
