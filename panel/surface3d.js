// Mặt 3D vẽ bằng canvas: kéo để xoay, cuộn để phóng, nhấp đúp để về góc ban đầu, rê chuột để đọc điểm.
import { h } from "./kit.js";

const SEQ = [[0, [5, 5, 10]], [0.25, [3, 78, 96]], [0.5, [0, 212, 255]], [0.75, [89, 227, 255]], [1, [204, 246, 255]]];
const DIV = [[0, [255, 187, 89]], [0.25, [100, 71, 33]], [0.5, [5, 5, 10]], [0.75, [3, 84, 103]], [1, [26, 216, 255]]];
const HOME = { yaw: -0.72, pitch: 0.5, zoom: 1 };

function colour(stops, t) {
  t = Math.min(1, Math.max(0, t));
  const i = Math.max(1, stops.findIndex((x) => x[0] >= t)), [a, ca] = stops[i - 1], [b, cb] = stops[i], f = (t - a) / (b - a);
  return `rgb(${ca.map((v, j) => Math.round(v + (cb[j] - v) * f)).join(",")})`;
}
const gradient = (stops) => `linear-gradient(to top,${stops.map(([p, c]) => `rgb(${c}) ${p * 100}%`).join(",")})`;

// Nội suy bậc ba theo chiều kỳ hạn và chiều strike để mặt không bị gãy khúc.
function refine(z, k) {
  const cubic = (a, b, c, d, t) => b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
  const row = (r) => {
    const out = [];
    for (let i = 0; i < r.length - 1; i++) for (let j = 0; j < k; j++) {
      const v = [r[i - 1] ?? r[i], r[i], r[i + 1], r[i + 2] ?? r[i + 1]];
      out.push(v.includes(null) || v.includes(undefined) ? (j ? null : r[i]) : cubic(...v, j / k));
    }
    return out.concat(r.at(-1));
  };
  const wide = z.map(row), cols = wide[0].map((_, i) => row(wide.map((r) => r[i])));
  return cols[0].map((_, j) => cols.map((c) => c[j]));
}

// opt: { z[kỳ hạn][strike], xs, ys, xName, yName, fmt, diverging, height, label }
export function surface(host, opt, view = { ...HOME }) {
  const { xs, ys, fmt, diverging, height } = opt, stops = diverging ? DIV : SEQ;
  const canvas = h("canvas", { tabindex: 0, role: "img", "aria-label": opt.label, style: `height:${height}px` });
  const tip = h("div", { class: "tip", hidden: true });
  const box = h("div", { class: "box" }, canvas, tip);
  const flat = opt.z.flat().filter((v) => v != null), top = Math.max(...flat), low = Math.min(...flat);
  const amp = Math.max(Math.abs(top), Math.abs(low)) || 1;
  const [lo, hi] = diverging ? [-amp, amp] : [low, top === low ? low + 1 : top];
  // Dãn màu theo căn bậc hai khi hai phía: phần lớn strike nhỏ hơn đỉnh rất nhiều.
  const tone = (v) => (diverging ? 0.5 + Math.sign(v) * Math.sqrt(Math.abs(v) / amp) / 2 : (v - lo) / (hi - lo));
  const lift = (v) => (diverging ? (Math.sign(v) * Math.sqrt(Math.abs(v) / amp)) * 0.42 : (v - lo) / (hi - lo) * 0.8 - 0.4);
  const k = 3, z = refine(opt.z, k), R = z.length, N = z[0].length;
  const pos = (i, j) => [(i / (N - 1) - 0.5) * 1.7, (j / (R - 1) - 0.5) * 1.35];
  let pts = [], w = 0, frame = 0, drag = null;

  const project = (x, y, e) => {
    const cy = Math.cos(view.yaw), sy = Math.sin(view.yaw), cp = Math.cos(view.pitch), sp = Math.sin(view.pitch);
    const a = x * cy - y * sy, b = x * sy + y * cy, depth = b * cp + e * sp, up = e * cp - b * sp;
    const scale = (Math.min(w / 2.35, height / 1.75) * view.zoom * 4) / (4 - depth);
    return [w / 2 + a * scale, height / 2 - up * scale, depth];
  };
  const draw = () => {
    frame = 0;
    const dpr = devicePixelRatio || 1, g = canvas.getContext("2d");
    if (canvas.width !== Math.round(w * dpr) || canvas.height !== height * dpr) { canvas.width = Math.round(w * dpr); canvas.height = height * dpr; }
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, w, height);
    pts = z.map((r, j) => r.map((v, i) => { const [x, y] = pos(i, j); return v == null ? null : project(x, y, lift(v)); }));
    const base = -0.45, seg = (a, b) => { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); };
    g.strokeStyle = "rgba(232,236,244,.07)"; g.lineWidth = 1;
    const X = [0, 0.25, 0.5, 0.75, 1], near = (p, q) => (p[2] > q[2] ? 1 : -1);
    for (const f of X) seg(project((f - 0.5) * 1.7, -0.675, base), project((f - 0.5) * 1.7, 0.675, base));
    ys.forEach((_, j) => { const y = (j / (ys.length - 1) - 0.5) * 1.35; seg(project(-0.85, y, base), project(0.85, y, base)); });
    const quads = [];
    for (let j = 0; j < R - 1; j++) for (let i = 0; i < N - 1; i++) {
      const q = [pts[j][i], pts[j][i + 1], pts[j + 1][i + 1], pts[j + 1][i]];
      if (!q.includes(null)) quads.push([q[0][2] + q[1][2] + q[2][2] + q[3][2], q, (z[j][i] + z[j][i + 1] + z[j + 1][i + 1] + z[j + 1][i]) / 4, i, j]);
    }
    quads.sort((a, b) => a[0] - b[0]);
    for (const [, q, v, i, j] of quads) {
      g.beginPath(); q.forEach((p, n) => (n ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath();
      g.fillStyle = g.strokeStyle = colour(stops, tone(v)); g.lineWidth = 0.7; g.fill(); g.stroke();
      g.strokeStyle = "rgba(232,236,244,.13)"; g.lineWidth = 0.6;
      if (j % k === 0) seg(q[0], q[1]);
      if (i % (2 * k) === 0) seg(q[0], q[3]);
    }
    g.font = '9.5px "Fragment Mono",monospace'; g.fillStyle = "#5d6577"; g.textAlign = "center"; g.textBaseline = "middle";
    const front = near(project(0, 0.675, base), project(0, -0.675, base)), side = near(project(0.85, 0, base), project(-0.85, 0, base));
    for (const f of X) { const p = project((f - 0.5) * 1.7, front * 0.77, base); g.fillText(Math.round(xs[0] + (xs.at(-1) - xs[0]) * f), p[0], p[1]); }
    let last = null;
    ys.forEach((d, j) => { const p = project(side * 0.98, (j / (ys.length - 1) - 0.5) * 1.35, base); if (last && Math.hypot(p[0] - last[0], p[1] - last[1]) < 13) return; g.fillText(d + "d", p[0], p[1]); last = p; });
    const a = project(0, front * 0.95, base), b = project(side * 1.18, 0, base);
    g.fillText(opt.xName || "Strike", a[0], a[1]); g.fillText(opt.yName || "DTE", b[0], b[1]);
  };
  const ask = () => { frame ||= requestAnimationFrame(draw); };
  const reset = () => { Object.assign(view, HOME); ask(); };
  const read = (e) => {
    const r = canvas.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
    let best = 14 * 14, hit = null;
    for (let j = 0; j < R; j += k) for (let i = 0; i < N; i += k) {
      const p = pts[j]?.[i];
      if (!p) continue;
      const d = (p[0] - mx) ** 2 + (p[1] - my) ** 2 - p[2] * 40;
      if (d < best) { best = d; hit = [p, i / k, j / k]; }
    }
    tip.hidden = !hit;
    if (!hit) return;
    tip.textContent = `${opt.xName || "Strike"} ${xs[hit[1]]}  ·  ${ys[hit[2]]}d\n${fmt(opt.z[hit[2]][hit[1]])}`;
    tip.style.left = Math.min(hit[0][0] + 12, w - tip.offsetWidth - 4) + "px";
    tip.style.top = Math.max(4, hit[0][1] - tip.offsetHeight - 8) + "px";
  };
  canvas.onpointerdown = (e) => { drag = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); tip.hidden = true; };
  canvas.onpointermove = (e) => {
    if (!drag) return read(e);
    view.yaw += (e.clientX - drag[0]) * 0.008;
    view.pitch = Math.min(1.45, Math.max(-0.2, view.pitch + (e.clientY - drag[1]) * 0.006));
    drag = [e.clientX, e.clientY];
    ask();
  };
  canvas.onpointerup = canvas.onpointercancel = () => { drag = null; };
  canvas.onpointerleave = () => { tip.hidden = true; };
  canvas.ondblclick = reset;
  canvas.addEventListener("wheel", (e) => { e.preventDefault(); view.zoom = Math.min(3, Math.max(0.5, view.zoom * Math.exp(-e.deltaY * 0.0012))); ask(); }, { passive: false });
  canvas.onkeydown = (e) => {
    const m = { ArrowLeft: ["yaw", -0.1], ArrowRight: ["yaw", 0.1], ArrowUp: ["pitch", 0.08], ArrowDown: ["pitch", -0.08], "+": ["zoom", 0.1], "=": ["zoom", 0.1], "-": ["zoom", -0.1] }[e.key];
    if (e.key === "0" || e.key === "Home") reset();
    else if (m) view[m[0]] = m[0] === "zoom" ? Math.min(3, Math.max(0.5, view.zoom + m[1])) : view[m[0]] + m[1];
    else return;
    e.preventDefault(); ask();
  };
  if (opt.button) box.append(h("button", { type: "button", class: "reset", text: "reset view", onclick: reset }));
  const ramp = h("div", { class: "ramp", "aria-hidden": "true" }, h("span", { text: fmt(hi) }), h("i", { style: `background:${gradient(stops)}` }), h("span", { text: fmt(lo) }));
  host.replaceChildren(h("div", { class: "scene", style: `height:${height}px` }, box, ramp));
  new ResizeObserver(() => { if (box.clientWidth && box.clientWidth !== w) { w = box.clientWidth; ask(); } }).observe(box);
}
