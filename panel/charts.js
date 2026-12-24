// Biểu đồ thuần JavaScript: đường/cột nhiều ngăn (SVG), nến + indicator và bề mặt 3D (canvas).
import { drawIndicator } from "./indicators/heat-tracker.js";
import { drawLevels } from "./indicators/shared.js";

const NS = "http://www.w3.org/2000/svg";
export const h = (tag, props = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k === "text") e.textContent = v;
    else if (v != null && v !== false) e.setAttribute(k, v === true ? "" : v);
  }
  e.append(...kids.filter((x) => x != null));
  return e;
};
const s = (tag, attrs = {}, text) => {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) if (v != null) e.setAttribute(k, v);
  if (text != null) e.textContent = text;
  return e;
};

// ---------- Định dạng ----------
export const nf = (v, d = 2) => v == null ? "–" : v.toLocaleString("vi-VN", { minimumFractionDigits: d, maximumFractionDigits: d });
export const pct = (v, d = 1) => v == null ? "–" : nf(v * 100, d) + "%";
export const pts = (v) => v == null ? "–" : (v > 0 ? "+" : "") + nf(v, 1) + " điểm";
export const big = (v) => {
  if (v == null) return "–";
  const a = Math.abs(v), sign = v < 0 ? "−" : "";
  const [n, u] = a >= 1e9 ? [a / 1e9, " tỷ"] : a >= 1e6 ? [a / 1e6, " tr"] : a >= 1e4 ? [a / 1e3, "K"] : [a, ""];
  return sign + nf(n, u && n < 100 ? 1 : 0) + u;
};
export const usd = (v) => v == null ? "–" : (v < 0 ? "−$" : "$") + big(Math.abs(v));
const ET = "America/New_York";
export const clock = (t) => new Date(t * 1000).toLocaleTimeString("vi-VN", { timeZone: ET, hour: "2-digit", minute: "2-digit" });
export const day = (d) => `${d.slice(8, 10)}/${d.slice(5, 7)}`;

export function ticks(lo, hi, n = 4) {
  const raw = (hi - lo) / n || 1, mag = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((m) => m >= raw);
  const out = [];
  for (let v = Math.ceil(lo / step - 1e-9) * step; v <= hi + step * 1e-6; v += step) out.push(+v.toFixed(10));
  return out;
}

// ---------- Đường / cột nhiều ngăn chung trục x ----------
export function xyChart(host, spec) {
  const W = Math.max(280, host.clientWidth), R = 58, L = 6, T = 8, gap = 22, B = 20;
  const H = T + spec.panes.reduce((a, p) => a + p.h, 0) + gap * (spec.panes.length - 1) + B;
  const xs = [...new Set(spec.panes.flatMap((p) => p.series.flatMap((q) => q.pts.map((d) => d[0]))))].sort((a, b) => a - b);
  if (!xs.length) return host.replaceChildren(h("p", { class: "empty", text: "Chưa có dữ liệu cho phần này." }));
  const cat = spec.x.labels, pad = cat || spec.panes.some((p) => p.series.some((q) => q.type === "bar"));
  const x0 = spec.x.min ?? xs[0], x1 = spec.x.max ?? xs[xs.length - 1], span = x1 - x0 || 1;
  let gapX = Infinity;
  for (let i = 1; i < xs.length; i++) gapX = Math.min(gapX, xs[i] - xs[i - 1]);
  if (!isFinite(gapX)) gapX = span;
  const slot = pad ? ((W - L - R) * gapX) / (span + gapX) : 0;
  const X = (v) => L + slot / 2 + ((v - x0) / span) * (W - L - R - slot);
  const svg = s("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}`, role: "img", tabindex: 0, "aria-label": spec.label });
  const marks = [];
  let top = T;
  for (const p of spec.panes) {
    const vals = p.series.flatMap((q) => q.pts.map((d) => d[1])).filter((v) => v != null).concat((p.refs || []).filter((r) => !r.soft).map((r) => r.y));
    if (p.zero || p.series.some((q) => q.type === "bar")) vals.push(0);
    let lo = p.min ?? Math.min(...vals), hi = p.max ?? Math.max(...vals);
    if (lo === hi) { lo -= 1; hi += 1; }
    const m = (hi - lo) * 0.06;
    if (p.min == null && !(lo === 0)) lo -= m;
    if (p.max == null && !(hi === 0)) hi += m;
    const y0 = top + p.h, Y = (v) => y0 - ((v - lo) / (hi - lo)) * p.h;
    for (const [a, b] of p.bands || []) svg.append(s("rect", { x: L, width: W - L - R, y: Y(b), height: Y(a) - Y(b), class: "band" }));
    for (const v of ticks(lo, hi, p.h > 110 ? 4 : 2)) {
      svg.append(s("line", { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: v === 0 ? "axis0" : "grid" }));
      svg.append(s("text", { x: W - R + 7, y: Y(v) + 4, class: "tick" }, p.fmt(v)));
    }
    if (p.title) svg.append(s("text", { x: L, y: top - 6 + (top === T ? 14 : 0), class: "pane" }, p.title));
    const bars = p.series.filter((q) => q.type === "bar"), bw = Math.min(24, Math.max(1.5, (slot * 0.72) / (bars.length || 1) - 2));
    for (const q of p.series) {
      const good = q.pts.filter((d) => d[1] != null);
      if (q.type === "bar") {
        const k = bars.indexOf(q);
        for (const [x, v] of good) {
          const bx = X(x) - (bars.length * (bw + 2) - 2) / 2 + k * (bw + 2), a = Y(0), b = Y(v), r = Math.min(4, bw / 2, Math.abs(a - b));
          const up = b < a ? 1 : -1;
          svg.append(s("path", { d: `M${bx},${a}V${b + up * r}Q${bx},${b} ${bx + r},${b}H${bx + bw - r}Q${bx + bw},${b} ${bx + bw},${b + up * r}V${a}Z`, fill: q.color, opacity: q.dim?.has(x) ? 0.35 : 1 }));
        }
      } else if (q.type === "dots") {
        for (const [x, v] of good) svg.append(s("circle", { cx: X(x), cy: Y(v), r: 2, fill: q.color, opacity: 0.55 }));
      } else {
        let d = "", pen = false, seg = [], areas = "";
        const close = () => { if (q.area && seg.length > 1) areas += `M${seg[0][0]},${Y(Math.max(lo, 0))}` + seg.map((c) => `L${c}`).join("") + `L${seg.at(-1)[0]},${Y(Math.max(lo, 0))}Z`; seg = []; };
        for (const [x, v] of q.pts) {
          if (v == null) { if (!q.connect) { pen = false; close(); } continue; }
          d += `${pen ? "L" : "M"}${X(x).toFixed(1)},${Y(v).toFixed(1)}`; pen = true; seg.push([X(x), Y(v)]);
        }
        close();
        if (areas) svg.append(s("path", { d: areas, fill: q.color, opacity: 0.1 }));
        svg.append(s("path", { d, fill: "none", stroke: q.color, "stroke-width": 2, "stroke-dasharray": q.dash, "stroke-linejoin": "round", "stroke-linecap": "round" }));
        if (q.markers) for (const [x, v] of good) svg.append(s("circle", { cx: X(x), cy: Y(v), r: 4, fill: q.color, class: "ring" }));
      }
      if (!q.quiet) marks.push({ q, p, Y, map: new Map(good) });
    }
    for (const r of p.refs || []) {
      if (r.y < lo || r.y > hi) continue;
      svg.append(s("line", { x1: L, x2: W - R, y1: Y(r.y), y2: Y(r.y), class: "ref" }), s("text", { x: L + 4, y: Y(r.y) - 5, class: "reft" }, r.label));
    }
    p._y = [top, y0];
    top = y0 + gap;
  }
  const bottom = H - B;
  for (const r of spec.vrefs || []) if (r.x >= x0 && r.x <= x1) {
    svg.append(s("line", { x1: X(r.x), x2: X(r.x), y1: T, y2: bottom, class: "ref" }));
    svg.append(s("text", { x: X(r.x) + 5, y: T + 10, class: "reft" }, r.label));
  }
  const want = cat ? xs.map((v) => [v, cat[v]]) : spec.x.ticks ? spec.x.ticks : ticks(x0, x1, Math.floor(W / 130)).map((v) => [v, spec.x.fmt(v)]);
  let lastX = -99;
  for (const [v, t] of want) {
    const px = X(v), half = String(t).length * 3.2;
    if (px - half < lastX + 8 || v < x0 || v > x1) continue;
    const at = Math.min(Math.max(px, L + half), W - R - half);
    svg.append(s("text", { x: at, y: H - 5, class: "tick", "text-anchor": "middle" }, t));
    lastX = at + half;
  }

  // Con trỏ và ô chú thích, dùng được bằng chuột hoặc phím mũi tên
  const cross = s("line", { y1: T, y2: bottom, class: "cross", visibility: "hidden" }), dots = s("g");
  svg.append(cross, dots);
  const tip = h("div", { class: "tip", hidden: true });
  let cur = -1;
  const showAt = (i) => {
    cur = Math.max(0, Math.min(xs.length - 1, i));
    const v = xs[cur], px = X(v);
    cross.setAttribute("x1", px); cross.setAttribute("x2", px); cross.setAttribute("visibility", "visible");
    dots.replaceChildren(); tip.replaceChildren(h("b", { text: (cat ? cat[v] : (spec.x.tip || spec.x.fmt)(v)) }));
    for (const m of marks) {
      if (!m.map.has(v)) continue;
      const val = m.map.get(v);
      if (m.q.type !== "bar") dots.append(s("circle", { cx: px, cy: m.Y(val), r: 4, fill: m.q.color, class: "ring" }));
      tip.append(h("div", {}, h("i", { style: `background:${m.q.color}` }), h("span", { text: m.q.name }), h("em", { text: (m.q.fmt || m.p.tipFmt || m.p.fmt)(val) })));
    }
    tip.hidden = false;
    const tw = tip.offsetWidth;
    tip.style.left = Math.max(0, px + 14 + tw > W ? px - tw - 14 : px + 14) + "px";
    tip.style.top = "14px";
  };
  const hide = () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); dots.replaceChildren(); };
  svg.addEventListener("pointermove", (e) => {
    const px = e.clientX - svg.getBoundingClientRect().left;
    let best = 0;
    xs.forEach((v, i) => { if (Math.abs(X(v) - px) < Math.abs(X(xs[best]) - px)) best = i; });
    showAt(best);
  });
  svg.addEventListener("pointerleave", hide);
  svg.addEventListener("blur", hide);
  svg.addEventListener("keydown", (e) => {
    const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (d) { e.preventDefault(); showAt(cur < 0 ? xs.length - 1 : cur + d); }
  });
  const named = spec.panes.flatMap((p) => p.series).filter((q) => q.name && !q.quiet);
  const legend = named.length > 1 ? h("div", { class: "legend" }, ...named.map((q) => h("span", {}, h("i", { class: q.type === "bar" ? "sq" : q.dash ? "dash" : "", style: `--c:${q.color}` }), q.name))) : null;
  host.replaceChildren(...[legend, h("div", { class: "plot" }, svg, tip)].filter(Boolean));
}

function fitCanvas(c, w, ht) {
  const r = window.devicePixelRatio || 1;
  c.width = w * r; c.height = ht * r; c.style.width = w + "px"; c.style.height = ht + "px";
  const g = c.getContext("2d");
  g.setTransform(r, 0, 0, r, 0, 0);
  return g;
}

// ---------- Nến 5 phút với indicator nằm dưới ----------
export function heatChart(host, data, on) {
  const W = Math.max(300, host.clientWidth), H = Math.min(560, Math.max(380, W * 0.5)), R = 58, B = 22, T = 6;
  const c = h("canvas", { tabindex: 0, role: "img", "aria-label": `Heat Tracker ${data.ticker}` }), tip = h("div", { class: "tip", hidden: true });
  const ctx = fitCanvas(c, W, H);
  const cs = data.candles, step = data.minutes * 60;
  const live = cs.filter((k) => k[0] >= data.times[0]), first = Math.max(0, cs.findIndex((k) => k[0] >= data.times[0]) - 12);
  const view = cs.slice(first);
  const t0 = view[0][0], t1 = Math.max(view.at(-1)[0] + step * 14, t0 + step * 48);
  const inner = W - R, bw = (inner / ((t1 - t0) / step)) * 0.66;
  const xOf = (t) => ((t - t0) / (t1 - t0)) * inner + bw / 2;
  let lo = Math.min(...view.map((k) => k[3])), hi = Math.max(...view.map((k) => k[2]));
  for (const l of [data.levels.call_walls[0], data.levels.put_walls[0], data.levels.flip]) if (l != null && Math.abs(l - data.spot) < data.spot * 0.015) { lo = Math.min(lo, l); hi = Math.max(hi, l); }
  const m = (hi - lo) * 0.1; lo -= m; hi += m;
  const yOf = (p) => T + ((hi - p) / (hi - lo)) * (H - T - B);
  const v = { xOf, yOf, left: 0, right: inner, top: T, bottom: H - B, barWidth: bw / 0.66 };
  const paint = (mx, my) => {
    ctx.fillStyle = "#161616"; ctx.fillRect(0, 0, W, H);
    ctx.font = "11px system-ui, sans-serif"; ctx.textBaseline = "middle"; ctx.lineWidth = 1;
    for (const p of ticks(lo, hi, 7)) {
      ctx.strokeStyle = "#262626"; ctx.beginPath(); ctx.moveTo(0, yOf(p)); ctx.lineTo(inner, yOf(p)); ctx.stroke();
      ctx.fillStyle = "#9c9c9c"; ctx.textAlign = "left"; ctx.fillText(nf(p, p % 1 ? 1 : 0), inner + 7, yOf(p));
    }
    ctx.textAlign = "center";
    for (let t = Math.ceil(t0 / 1800) * 1800, last = -99; t <= t1; t += 1800) if (xOf(t) - last > 56) { ctx.fillStyle = "#9c9c9c"; ctx.fillText(clock(t), xOf(t), H - 9); last = xOf(t); }
    const levels = drawIndicator(ctx, data, v, { on });
    for (const [t, o, hh, l, cl] of view) {
      const x = xOf(t), up = cl >= o;
      ctx.strokeStyle = ctx.fillStyle = up ? "#efefef" : "#7a7a7a"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x, yOf(hh)); ctx.lineTo(x, yOf(l)); ctx.stroke();
      const a = yOf(Math.max(o, cl)), b = yOf(Math.min(o, cl));
      ctx.fillRect(x - bw / 2, a, bw, Math.max(1, b - a));
    }
    drawLevels(ctx, levels, v);
    const sy = yOf(data.spot);
    ctx.fillStyle = "#efefef"; ctx.fillRect(inner, sy - 9, R, 18); ctx.fillStyle = "#161616"; ctx.textAlign = "left"; ctx.font = "600 11px system-ui, sans-serif"; ctx.fillText(nf(data.spot), inner + 6, sy);
    if (mx != null) { ctx.strokeStyle = "#6f6f6f"; ctx.beginPath(); ctx.moveTo(mx, T); ctx.lineTo(mx, H - B); ctx.moveTo(0, my); ctx.lineTo(inner, my); ctx.stroke(); }
  };
  c.addEventListener("pointermove", (e) => {
    const r = c.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top;
    if (mx > inner || my > H - B) return hide();
    const p = hi - ((my - T) / (H - T - B)) * (hi - lo), t = t0 + ((mx - bw / 2) / inner) * (t1 - t0);
    let i = 0; data.strikes.forEach((k, n) => { if (Math.abs(k - p) < Math.abs(data.strikes[i] - p)) i = n; });
    const j = Math.round((t - data.times[0]) / step), row = data.grid[j];
    paint(mx, my);
    const line = (a, b) => h("div", {}, h("span", { text: a }), h("em", { text: b }));
    tip.replaceChildren(h("b", { text: `Strike ${nf(data.strikes[i], 0)}` }), line("Giờ New York", clock(row ? data.times[j] : t)), line("GEX mỗi 1%", row ? usd(row[i]) : "ngoài phiên"));
    if (row) tip.append(line("Gamma flip", nf(data.flips[j][1])), line("GWAP", nf(data.gwaps[j][1])));
    tip.hidden = false;
    tip.style.left = Math.max(0, mx + 16 + tip.offsetWidth > W ? mx - tip.offsetWidth - 16 : mx + 16) + "px";
    tip.style.top = Math.min(H - tip.offsetHeight - 24, my + 12) + "px";
  });
  const hide = () => { tip.hidden = true; paint(); };
  c.addEventListener("pointerleave", hide);
  paint();
  host.replaceChildren(h("div", { class: "plot" }, c, tip));
}

// ---------- Bề mặt IV 3D ----------
const RAMP = ["#0e3d7e", "#1757ac", "#2370cd", "#338ced", "#6aabf1", "#9dc8f7", "#cce3fd"].map((x) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16)));
const ramp = (u) => { const f = Math.max(0, Math.min(1, u)) * (RAMP.length - 1), i = Math.min(RAMP.length - 2, Math.floor(f)); return `rgb(${RAMP[i].map((a, k) => Math.round(a + (RAMP[i + 1][k] - a) * (f - i)))})`; };
export function surface(host, d, state) {
  const W = Math.max(280, host.clientWidth), H = 340, c = h("canvas", { tabindex: 0, role: "img", "aria-label": "Bề mặt IV theo strike và kỳ hạn; kéo để xoay" });
  const g = fitCanvas(c, W, H), Z = d.iv, flat = Z.flat().filter((v) => v != null);
  if (d.dte.length < 2 || !flat.length) return host.replaceChildren(h("p", { class: "empty", text: "Chưa đủ kỳ hạn để dựng bề mặt." }));
  const lo = Math.min(...flat), hi = [...flat].sort((a, b) => a - b)[Math.floor(flat.length * 0.98)], n = d.strikes.length;
  const yy = d.dte.map((v) => Math.sqrt(v)), y0 = yy[0], y1 = yy.at(-1);
  const proj = (i, j, z) => {
    const x = (i / (n - 1)) * 2 - 1, y = ((yy[j] - y0) / (y1 - y0)) * 2 - 1, zz = Math.min(1.15, (z - lo) / (hi - lo)) * 0.95;
    const sb = Math.sin(state.b), cb = Math.cos(state.b), S = Math.min(W * 0.33, (H - 44) / (2.83 * sb + 1.1 * cb));
    const ca = Math.cos(state.a), sa = Math.sin(state.a), X = x * ca - y * sa, Y = x * sa + y * ca;
    return [W / 2 + X * S, 14 + S * (1.415 * sb + 1.1 * cb) + Y * S * sb - zz * S * cb, Y];
  };
  const paint = () => {
    g.fillStyle = "#161616"; g.fillRect(0, 0, W, H);
    g.strokeStyle = "#383838"; g.lineWidth = 1; g.beginPath();
    const ring = [[0, 0], [n - 1, 0], [n - 1, yy.length - 1], [0, yy.length - 1], [0, 0]];
    ring.forEach(([i, j], q) => { const p = proj(i, j, lo); q ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); }); g.stroke();
    const quads = [];
    for (let j = 0; j < yy.length - 1; j++) for (let i = 0; i < n - 1; i++) {
      const v = [Z[j][i], Z[j][i + 1], Z[j + 1][i + 1], Z[j + 1][i]];
      if (v.some((q) => q == null)) continue;
      const p = [proj(i, j, v[0]), proj(i + 1, j, v[1]), proj(i + 1, j + 1, v[2]), proj(i, j + 1, v[3])];
      quads.push([p.reduce((a, q) => a + q[2], 0), p, (v[0] + v[1] + v[2] + v[3]) / 4]);
    }
    quads.sort((a, b) => a[0] - b[0]);
    for (const [, p, v] of quads) { g.beginPath(); p.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); g.fillStyle = g.strokeStyle = ramp((v - lo) / (hi - lo)); g.fill(); g.stroke(); }
    g.fillStyle = "#9c9c9c"; g.font = "11px system-ui, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
    const front = Math.cos(state.a) >= 0 ? yy.length - 1 : 0, side = Math.sin(state.a) >= 0 ? n - 1 : 0;
    for (const i of [0, Math.floor((n - 1) / 2), n - 1]) { const p = proj(i, front, lo); g.fillText(nf(d.strikes[i], 0), p[0], p[1] + 14); }
    let last = null;
    d.dte.forEach((v, j) => { const p = proj(side, j, lo); if (!last || Math.hypot(p[0] - last[0], p[1] - last[1]) > 26) { g.fillText(v + "d", p[0] + 18, p[1] + 6); last = p; } });
  };
  let drag = null;
  c.addEventListener("pointerdown", (e) => { drag = [e.clientX, e.clientY, state.a, state.b]; c.setPointerCapture(e.pointerId); });
  c.addEventListener("pointermove", (e) => { if (!drag) return; state.a = drag[2] - (e.clientX - drag[0]) / 160; state.b = Math.max(0.15, Math.min(1.2, drag[3] + (e.clientY - drag[1]) / 200)); paint(); });
  c.addEventListener("pointerup", () => { drag = null; });
  c.addEventListener("keydown", (e) => { const k = { ArrowLeft: [0.1, 0], ArrowRight: [-0.1, 0], ArrowUp: [0, -0.08], ArrowDown: [0, 0.08] }[e.key]; if (k) { e.preventDefault(); state.a += k[0]; state.b = Math.max(0.15, Math.min(1.2, state.b + k[1])); paint(); } });
  paint();
  host.replaceChildren(h("div", { class: "scale" }, h("span", { text: pct(lo) }), h("i"), h("span", { text: pct(hi) })), c);
}
