// Trang Volatility: 10 thẻ. Toạ độ theo docs/layout-mau.md.
import { C, h, s, nf, pct, rankText, because, empty, strike, short, clock, day, dte, pick, svg, lin, text, seg2, line, extent, ticks, hover, runs } from "./kit.js";
import { surface } from "./surface3d.js";

const LINES = ["#facc15", "#22d3ee", "#f472b6", "#4ade80", "#fb923c", "#818cf8", "#f87171", "#2dd4bf", "#c084fc", "#a3e635", "#38bdf8", "#fbbf24"];
const SMILE = [C.call, "#3987e5", "#d95926", "#b06fe8", "#c98500"];
let uid = 0;

const T = (color, t) => h("span", { style: `color:${color}`, text: t });
const readout = (parts, right) => h("p", { class: "readout" }, parts.flatMap((p, i) => (i ? ["·", p] : [p])), right ? h("em", { text: right }) : null);
const note = (t, cls = "") => h("span", { class: "sub " + cls, text: t });
// Ghi lý do lên hình, mỗi ý một dòng, có viền tối để đọc được trên các đường.
const why = (el, x, y, t, own) => because(t, own).forEach((v, i) => el.append(text(x, y + i * 14, v, { "text-anchor": "middle", style: "paint-order:stroke;stroke:#0a0b0f;stroke-width:4px" })));
const box = (l, r, t, b, n, stroke, w) => ticks(t, b, n).map((y) => seg2(l, y, r, y, stroke, w));
const SHAPE = { "đảo ngược": "inverted — front carries the premium", "dốc lên": "upward — calm front", "phẳng": "flat — no premium by tenor" };
const fade = (id, rows) => s("linearGradient", { id, gradientUnits: "userSpaceOnUse", x1: 0, x2: 0, y1: rows[0], y2: rows[1] }, rows[2].map(([o, c, a]) => s("stop", { offset: o, "stop-color": c, "stop-opacity": a })));

// Khung thời gian của một buổi đã chọn
const cut = (rows, win) => (win ? rows.filter((r) => r[0] > rows.at(-1)[0] - win * 60) : rows);
const everyFifth = (el, rows, x, y) => rows.forEach((r, i) => i % 5 === 0 && el.append(text(x(i), y, clock(r[0]), { "text-anchor": "middle", class: "s9" })));

function volFlow(d, st) {
  const rows = cut(d.rows, st.win), n = rows.length, W = 1191 / n, x = (i) => 66 + W * (i + 0.5), el = svg(1319, 510, "Volatility Flow"), id = "vf" + ++uid;
  const [a0, a1] = extent(rows.flatMap((r) => [r[2], r[3]])), px = extent(rows.map((r) => r[1])), y = lin(a0, a1, 358, 10), yp = lin(px[0], px[1], 358, 10);
  const net = rows.map((r) => r[6]), m = Math.max(1, ...net.map((v) => Math.abs(v || 0))) * 1.08, yn = lin(-m, m, 486, 370);
  el.append(s("defs", {}, fade(id, [370, 486, [[0, C.call, 0.32], [0.5, C.call, 0], [0.5, C.put, 0], [1, C.put, 0.32]]]), fade(id + "l", [370, 486, [[0, C.call, 1], [0.5, C.call, 1], [0.5, C.put, 1], [1, C.put, 1]]])),
    ...box(66, 1257, 10, 358, 3, C.grid, 1), ...box(66, 1257, 370, 486, 3, C.grid, 1), seg2(66, 428, 1257, 428, "rgba(232,236,244,.22)"));
  for (const v of ticks(a1, a0, 3)) el.append(text(60, y(v) + 3, pct(v), { "text-anchor": "end", class: "s9" }));
  for (const v of ticks(px[1], px[0], 3)) el.append(text(1264, yp(v) + 3, nf(v), { class: "s9" }));
  // Không có số call trừ put (nguồn không có khối lượng): bỏ thang số, ghi lý do.
  if (net.some((v) => v != null)) el.append(text(60, 373, short(m, true, ""), { "text-anchor": "end", class: "s9" }), text(60, 489, short(-m, true, ""), { "text-anchor": "end", class: "s9" }));
  else why(el, 661, 404, d.source_note || "The source has no contract volume");
  const flow = rows.map((_, i) => [x(i), net[i] == null ? null : yn(net[i])]);
  for (const r of runs(flow)) el.append(s("path", { d: `M${r[0][0]},428` + r.map((p) => `L${p[0].toFixed(1)},${p[1].toFixed(1)}`).join("") + `L${r.at(-1)[0]},428Z`, fill: `url(#${id})` }));
  el.append(line(flow, `url(#${id}l)`, 1.1), line(rows.map((r, i) => [x(i), yp(r[1])]), C.ink, 1.5),
    line(rows.map((r, i) => [x(i), r[2] == null ? null : y(r[2])]), C.call, 1.4, {}, true), line(rows.map((r, i) => [x(i), r[3] == null ? null : y(r[3])]), C.put, 1.4, {}, true));
  const last = rows.at(-1)[1], ly = yp(last);
  el.append(seg2(66, ly, 1257, ly, "rgba(232,236,244,.5)", 1, "3,3"), s("rect", { x: 1260, y: ly - 7, width: 52, height: 14, rx: 2, fill: "#1b2130" }), text(1264, ly + 3.2, nf(last), { class: "s9", style: `fill:${C.ink}` }));
  everyFifth(el, rows, x, 502);
  return [el, 1319, (mx) => { const i = Math.floor((mx - 66) / W), r = rows[i]; return r && { x: x(i), text: `${clock(r[0])}  ${nf(r[1])}\nIV ${pct(r[2])}  ARV est. ${pct(r[3])}\nCall − put ${short(r[6], true, "")}` }; }, { top: 10, bottom: 486 }];
}

function flowTracker(d, st) {
  const rows = cut(d.rows, st.win), n = rows.length, W = 1191 / n, x = (i) => 66 + W * (i + 0.5), el = svg(1319, 480, "Flow Tracker"), id = "ft" + ++uid;
  const call = st.side !== "put", put = st.side !== "call";
  let c = 0, p = 0;
  const cum = rows.map((r) => [r[3] == null ? null : (c += r[3]), r[4] == null ? null : (p += r[4])]); // luỹ kế mang dấu
  const all = rows.flatMap((r, i) => [call && r[1], put && r[2], call && cum[i][0], put && cum[i][1]]).filter((v) => typeof v === "number");
  const [lo, hi] = extent([0, ...all], 0.06), y = lin(lo, hi, 456, 10), z = y(0), bw = Math.min(4.4, W * 0.45);
  const g = (nm, col, up) => s("linearGradient", { id: id + nm, x1: 0, x2: 0, y1: up ? 0 : 1, y2: up ? 1 : 0 }, s("stop", { offset: 0, "stop-color": col, "stop-opacity": 0.95 }), s("stop", { offset: 1, "stop-color": col, "stop-opacity": 0.15 }));
  el.append(s("defs", {}, g("cu", C.call, 1), g("cd", C.call, 0), g("pu", C.put, 1), g("pd", C.put, 0)), ...box(66, 1257, 10, 456, 3, C.grid, 1), seg2(66, z, 1257, z, "rgba(232,236,244,.22)"));
  for (const v of ticks(hi, lo, 3)) el.append(text(60, y(v) + 3, short(v), { "text-anchor": "end", class: "s9" }));
  const bar = (i, v, dx, k) => v && el.append(s("rect", { x: x(i) + dx, width: bw, y: Math.min(z, y(v)), height: Math.max(0.6, Math.abs(y(v) - z)), rx: 1, fill: `url(#${id}${k}${v > 0 ? "u" : "d"})` }));
  rows.forEach((r, i) => { if (call) bar(i, r[1], -bw - 0.3, "c"); if (put) bar(i, r[2], 0, "p"); });
  if (call) el.append(line(cum.map((v, i) => [x(i), v[0] == null ? null : y(v[0])]), C.call, 1.4, {}, true));
  if (put) el.append(line(cum.map((v, i) => [x(i), v[1] == null ? null : y(v[1])]), C.put, 1.4, {}, true));
  everyFifth(el, rows, x, 472);
  return [el, 1319, (mx) => { const i = Math.floor((mx - 66) / W), r = rows[i]; return r && { x: x(i), text: `${clock(r[0])}\nCalls ${short(r[1])}  drift ${short(cum[i][0], true)}\nPuts  ${short(r[2])}  drift ${short(cum[i][1], true)}` }; }, { top: 10, bottom: 456 },
    d.pc != null ? h("div", { class: "pc", text: `P/C ${nf(d.pc)}`, style: d.pc > 1 ? "color:#ffb347" : null }) : null];
}

const plot = (name) => svg(630, 450, name);
const across = (n, l, r) => (i) => l + ((r - l) * i) / Math.max(1, n - 1);

function ivRank(d, st) {
  const r = d.rows.slice(-st.look), n = r.length, x = across(n, 44, 617.5), y = lin(0, 100, 427.9, 14.2), el = plot("IV Rank");
  el.append(s("rect", { x: 44, y: 14.2, width: 573.5, height: y(80) - 14.2, fill: C.put, opacity: 0.07 }), s("rect", { x: 44, y: y(20), width: 573.5, height: 427.9 - y(20), fill: C.call, opacity: 0.07 }));
  for (const v of [0, 20, 50, 80, 100]) el.append(seg2(44, y(v), 617.5, y(v), C.hair, 0.6), text(38, y(v) + 3, v + "%", { "text-anchor": "end" }));
  const px = extent(r.map((v) => v[1])), hv = extent(r.map((v) => v[8]), 0.12), yp = lin(px[0], px[1], 427.9, 14.2), yh = lin(hv[0], hv[1], 427.9, 14.2), l = r.at(-1);
  el.append(line(r.map((v, i) => [x(i), yp(v[1])]), C.ink, 1.1, { "stroke-dasharray": "4,3", opacity: 0.85 }, true), line(r.map((v, i) => [x(i), v[8] == null ? null : yh(v[8])]), C.put, 1.3, { opacity: 0.9 }, true),
    line(r.map((v, i) => [x(i), v[5] == null ? null : y(v[5])]), C.call, 1.6, {}, true), l[5] == null ? "" : s("circle", { cx: 617.5, cy: y(l[5]), r: 3, fill: C.call }), text(612, yp(l[1]) - 6, nf(l[1]), { "text-anchor": "end", style: `fill:${C.ink}` }));
  if (r.every((v) => v[5] == null)) why(el, 330, 190, d.note, /IV Rank|HRV/);
  [0, 15, 30, 45, 59].map((v) => Math.round((v / 59) * (n - 1))).forEach((i, j) => el.append(text(x(i), 443, day(r[i][0]), { "text-anchor": j === 0 ? "start" : j === 4 ? "end" : "middle" })));
  return [el, 630, (mx) => { const v = r[Math.round(((mx - 44) / 573.5) * (n - 1))]; return v && mx > 40 && { x: x(r.indexOf(v)), text: `${day(v[0])}  $${nf(v[1])}\nRank ${v[5] == null ? "–" : nf(v[5], 1) + "%"}  IV ${pct(v[7])}\nHRV ${pct(v[8])}${v[9] ? "\nIV estimated" : ""}` }; }, { top: 14.2, bottom: 427.9 }];
}

function skew(d, st) {
  const el = plot("Volatility Skew"), id = "sk" + ++uid, lo = d.spot * 0.8845, hi = d.spot * 1.1155, x = lin(lo, hi, 46, 615.5);
  const list = d.expiries.slice(0, Math.max(0, d.expiries.findIndex((e) => e.exp === st.exp)) + 1);
  const legs = list.map((e) => { const f = (w) => e.strikes.map((k, i) => [k, e.iv[i], e.side[i]]).filter((p) => p[2] === w && p[0] >= lo && p[0] <= hi && p[1] != null); return { e, c: st.side === "puts" ? [] : f("C"), p: st.side === "calls" ? [] : f("P") }; });
  const vals = legs.flatMap((l) => [...l.c, ...l.p].map((p) => p[1])).sort((a, b) => a - b), q = (f) => vals[Math.floor(f * (vals.length - 1))];
  const [a, b] = extent([q(0.01), q(0.985)]), y = lin(a, b, 419.9, 14.2);
  el.append(s("defs", {}, s("clipPath", { id }, s("rect", { x: 46, y: 14.2, width: 569.5, height: 405.7 }))), ...box(46, 615.5, 14.2, 419.9, 5, C.hair, 0.6));
  for (const v of ticks(b, a, 5)) el.append(text(40, y(v) + 3, pct(v, 0), { "text-anchor": "end" }));
  for (const v of ticks(lo, hi, 5)) el.append(text(x(v), 435, nf(v, 0), { "text-anchor": "middle" }));
  const g = s("g", { "clip-path": `url(#${id})` });
  legs.map((l, i) => [l, i]).reverse().forEach(([l, i]) => {
    const col = LINES[i % 12], w = i ? 1.2 : 2.4, op = i ? 0.75 : 1;
    g.append(line(l.c.map((p) => [x(p[0]), y(p[1])]), col, w, { opacity: op }), line(l.p.map((p) => [x(p[0]), y(p[1])]), col, w, { "stroke-dasharray": "6,3", opacity: op }),
      s("circle", { cx: x(d.spot), cy: y(l.e.atm_iv), r: i ? 2.2 : 3.2, fill: col }));
  });
  el.append(g, seg2(x(d.spot), 14.2, x(d.spot), 419.9, "rgba(232,236,244,.5)", 1, "4,3"), text(x(d.spot), 10, nf(d.spot), { "text-anchor": "middle", style: `fill:${C.ink}` }));
  legs.forEach((l, i) => el.append(text(52, 35 + i * 11, `${l.e.dte}DTE  ${pct(l.e.atm_iv)}`, { class: "s9", style: `fill:${LINES[i % 12]}`, opacity: i ? 0.9 : 1 })));
  [["calls", null, 21.2], ["puts", "6,3", 33.2]].forEach(([t, dash, yy]) => el.append(seg2(523.6, yy, 539.6, yy, C.ink2, 1.4, dash), text(545.6, yy + 3, t, { class: "s9" })));
  const first = legs[0], pts = [...first.p, ...first.c];
  return [el, 630, (mx) => { if (!pts.length) return null; const k = x.inv(mx), v = pts.reduce((m, p) => (Math.abs(p[0] - k) < Math.abs(m[0] - k) ? p : m)); return mx > 40 && { x: x(v[0]), text: `$${strike(v[0])} ${v[2] === "C" ? "call" : "put"} · ${first.e.dte}DTE\nIV ${pct(v[1])}` }; }, { top: 14.2, bottom: 419.9 }];
}

const from = (d, exp, n) => { const i = Math.max(0, d.expiries.findIndex((e) => e.exp === exp)); return d.expiries.slice(i, i + n); };

function smile(d, st) {
  const el = plot("Volatility Smile"), list = from(d, st.exp, 5), x = lin(0.05, 0.95, 46, 613.5), inn = (p) => p[0] >= 0.05 && p[0] <= 0.95 && p[1] != null;
  const [a, b] = extent([...list.flatMap((e) => e.smile.filter(inn).map((p) => p[1])), ...(list[0].smile_points || []).filter(inn).map((p) => p[1])]), y = lin(a, b, 421.9, 16.2);
  el.append(...box(46, 613.5, 16.2, 421.9, 5, C.hair, 0.6));
  for (const v of ticks(b, a, 5)) el.append(text(40, y(v) + 3, pct(v, 0), { "text-anchor": "end" }));
  for (const [v, t] of [[0.25, "25Δ put"], [0.5, "ATM"], [0.75, "25Δ call"]]) el.append(seg2(x(v), 16.2, x(v), 421.9, "rgba(232,236,244,.16)", 1, "3,4"), text(x(v), 438, t, { "text-anchor": "middle" }));
  list.map((e, i) => [e, i]).reverse().forEach(([e, i]) => el.append(line(e.smile.filter(inn).map((p) => [x(p[0]), y(p[1])]), SMILE[i], i ? 1.5 : 2.4, { opacity: i ? 0.85 : 1, "stroke-dasharray": e.fit_ok ? null : "4,3" })));
  for (const p of (list[0].smile_points || []).filter(inn)) el.append(s("circle", { cx: x(p[0]), cy: y(p[1]), r: 2, fill: C.call, opacity: 0.55 }));
  list.forEach((e, i) => el.append(seg2(52 + i * 62, 24.2, 62 + i * 62, 24.2, SMILE[i], 2), text(66 + i * 62, 27.4, e.dte + "d", { class: "s9", style: i ? null : `fill:${C.ink};font-weight:700` })));
  return [el, 630, (mx) => { const v = x.inv(mx); if (v < 0.05 || v > 0.95) return null; const lab = v < 0.5 ? `${nf(v * 100, 0)}Δ put` : `${nf((1 - v) * 100, 0)}Δ call`; return { x: mx, text: [lab, ...list.map((e) => e.smile.length ? `${String(e.dte).padStart(3)}DTE ${pct(near(e.smile, v))}` : null).filter(Boolean)].join("\n") }; }, { top: 16.2, bottom: 421.9 }];
}
const near = (pts, v) => pts.reduce((m, p) => (Math.abs(p[0] - v) < Math.abs(m[0] - v) ? p : m))[1];

function riskReversal(d, st) {
  const el = plot("Risk Reversal / Butterfly"), list = from(d, st.exp, 8).filter((e) => e.rr25 != null), n = list.length;
  if (!n) return null;
  const x = across(n, 48, 613.6), [a, b] = extent([0, ...list.flatMap((e) => [e.rr25, e.bf25])]), y = lin(a, b, 421.8, 16.2);
  el.append(...box(48, 613.6, 16.2, 421.8, 2, C.hair, 0.6), seg2(48, y(0), 613.6, y(0), "rgba(232,236,244,.28)"));
  for (const v of [b, 0, a]) el.append(text(42, y(v) + 3, nf(v, 1), { "text-anchor": "end" }));
  list.forEach((e, i) => el.append(s("rect", { x: x(i) - 9, width: 18, y: Math.min(y(0), y(e.rr25)), height: Math.max(0.8, Math.abs(y(e.rr25) - y(0))), rx: 1.5, fill: e.rr25 < 0 ? C.put : C.call, opacity: e.fit_ok ? 0.85 : 0.18 }),
    text(x(i), 438, e.dte + "d", { "text-anchor": "middle", opacity: e.fit_ok ? 1 : 0.45 })));
  const ok = list.every((e) => e.fit_ok);
  el.append(line(list.map((e, i) => [x(i), y(e.bf25)]), "#f2f4f8", 1.8, { "stroke-dasharray": ok ? null : "3,3", opacity: ok ? 1 : 0.5 }, true));
  list.forEach((e, i) => el.append(s("circle", { cx: x(i), cy: y(e.bf25), r: 2.6, fill: "#f2f4f8", opacity: e.fit_ok ? 1 : 0.5 })));
  el.append(text(605.6, 28, "RR (bars) — negative = puts richer", { "text-anchor": "end", class: "s9", style: `fill:${C.put}` }), text(605.6, 40, "BF (line) — wings against the middle", { "text-anchor": "end", class: "s9", style: "fill:#f2f4f8" }));
  return [el, 630, (mx) => { const i = Math.round(((mx - 48) / 565.6) * (n - 1)), e = list[i]; return e && { x: x(i), text: `${dte(e)}\nRR ${nf(e.rr25)}  BF ${nf(e.bf25)}${e.fit_ok ? "" : "\nloose fit"}` }; }, { top: 16.2, bottom: 421.8 }];
}

function term(d) {
  const el = plot("Term Structure"), e = d.expiries, x = lin(Math.sqrt(e[0].dte), Math.sqrt(e.at(-1).dte), 46, 615.5), [a, b] = extent(e.map((v) => v.atm_iv)), y = lin(a, b, 412.8, 21.1);
  el.append(...box(46, 615.5, 21.1, 412.8, 3, C.hair, 0.6), line(e.map((v) => [x(Math.sqrt(v.dte)), y(v.atm_iv)]), C.call, 2));
  for (const v of ticks(b, a, 3)) el.append(text(40, y(v) + 3, pct(v), { "text-anchor": "end" }));
  let last = -99;
  e.forEach((v) => { const p = x(Math.sqrt(v.dte)); el.append(s("circle", { cx: p, cy: y(v.atm_iv), r: 3, fill: C.call })); if (p - last > 27) { el.append(text(Math.min(p, 606), 432, v.dte + "d", { "text-anchor": "middle" })); last = p; } });
  return [el, 630, (mx) => { const v = e.reduce((m, q) => (Math.abs(x(Math.sqrt(q.dte)) - mx) < Math.abs(x(Math.sqrt(m.dte)) - mx) ? q : m)); return { x: x(Math.sqrt(v.dte)), text: `${dte(v)}\nATM IV ${pct(v.atm_iv)}` }; }, { top: 21.1, bottom: 412.8 }];
}

function move(d) {
  const m = d.expected_move, el = plot("Expected Move"), id = "em" + ++uid;
  if (!m) return null;
  const y = lin(m.ref, m.upper, 219, 129.9), t0 = m.path[0][0], open = t0 - ((t0 - 3600 * 14) % 86400) , start = Math.min(t0, open), x = lin(start, start + 419 * 60, 56, 615.6);
  el.append(s("defs", {}, s("clipPath", { id }, s("rect", { x: 56, y: 8, width: 559.6, height: 415 }))),
    seg2(56, 129.9, 615.6, 129.9, C.call, 1, "5,4", { opacity: 0.6 }), seg2(56, 308.1, 615.6, 308.1, C.call, 1, "5,4", { opacity: 0.6 }), seg2(56, 219, 615.6, 219, "rgba(232,236,244,.4)", 1, "2,4"),
    text(50, 133, nf(m.upper), { "text-anchor": "end", style: `fill:${C.call}` }), text(50, 222, nf(m.ref), { "text-anchor": "end", style: `fill:${C.ink2}` }), text(50, 311, nf(m.lower), { "text-anchor": "end", style: `fill:${C.call}` }),
    s("g", { "clip-path": `url(#${id})` }, line(m.path.map((p) => [x(p[0]), y(p[1])]), C.put, 1.6)));
  [[0, "start"], [210, "middle"], [419, "end"]].forEach(([v, a]) => el.append(text(x(start + v * 60), 436, clock(start + v * 60), { "text-anchor": a })));
  return [el, 630, (mx) => { const t = x.inv(mx), p = m.path.reduce((q, v) => (Math.abs(v[0] - t) < Math.abs(q[0] - t) ? v : q)); return { x: x(p[0]), text: `${clock(p[0])}  $${nf(p[1])}\n${nf((p[1] - m.ref) / m.move)}× expected move` }; }, { top: 14, bottom: 423 }];
}

function premium(d, st) {
  const r = d.rows.filter((v) => v[7] != null && v[4] != null).slice(-120), n = r.length, x = across(n, 44, 615.5), el = plot("Volatility Risk Premium");
  if (!n) return null; // chưa đủ phiên để có vol thực hiện
  const [a, b] = extent(r.flatMap((v) => [v[7], v[4]])), y = lin(a, b, 423.8, 16.1), iv = r.map((v, i) => [x(i), y(v[7])]), rv = r.map((v, i) => [x(i), y(v[4])]), l = r.at(-1);
  el.append(...box(44, 615.5, 16.1, 423.8, 3, C.hair, 0.6), s("path", { d: "M" + [...iv, ...rv.slice().reverse()].map((p) => p.map((v) => v.toFixed(1)).join(",")).join("L") + "Z", fill: C.put, opacity: 0.1 }),
    line(rv, C.put, 1.2, { "stroke-dasharray": "4,3" }), line(iv, C.call, 1.8));
  for (const v of ticks(b, a, 3)) el.append(text(38, y(v) + 3, pct(v, 0), { "text-anchor": "end" }));
  const up = l[7] > l[4] ? -7 : 13;
  el.append(text(612, y(l[7]) + up, "implied", { "text-anchor": "end", style: `fill:${C.call}` }), text(612, y(l[4]) + (up < 0 ? 13 : -7), `realised ${st.hv}d`, { "text-anchor": "end", style: `fill:${C.put}` }),
    text(44, 440, day(r[0][0])), text(615.5, 440, day(l[0]), { "text-anchor": "end" }));
  return [el, 630, (mx) => { const i = Math.round(((mx - 44) / 571.5) * (n - 1)), v = r[i]; return v && { x: x(i), text: `${day(v[0])}\nImplied ${pct(v[7])}  Realised ${pct(v[4])}\nPremium ${nf(v[6], 1)} pts` }; }, { top: 16.1, bottom: 423.8 }];
}

// ---------- Ghép trang ----------
export function volatility(app) {
  const st = { flow: { min: 5, win: 0, exp: 0 }, prem: { min: 5, win: 0, exp: 0, side: "both" }, look: 60, skew: { side: "both" }, smile: {}, rr: {}, hv: 20, view: { yaw: -0.72, pitch: 0.5, zoom: 1 } };
  const draw = (fn, state) => (b, d) => {
    const got = fn(d, state);
    if (!got) return d.note ? void b.replaceChildren(empty(because(d.note, /VRP/).join(" "), 450)) : false;
    const [el, w, at, range, extra] = got;
    b.replaceChildren(el, ...(extra ? [extra] : []));
    hover(b, el, w, at, range);
  };
  const mins = (o, again) => pick("Interval", () => [[1, "1m"], [5, "5m"], [15, "15m"]], () => o.min, (v) => { o.min = v; again(); });
  const span = (o, again) => pick("Time range", () => [[0, "All"], [120, "Last 2h"], [60, "Last 1h"]], () => o.win, (v) => { o.win = v; again(); });
  const slot = (o, again) => pick("Expiry", () => [[0, "0DTE"], [1, "Next"], [2, "Third"]], () => o.exp, (v) => { o.exp = v; again(); });
  const expiry = (o, again, m, word) => pick("Expiry", () => [[undefined, word], ...(m.data?.expiries || []).map((e) => [e.exp, dte(e)])], () => o.exp, (v) => { o.exp = v; again(); });

  const A = app.module, V = "/api/vol/", E = "/api/gex/";
  const flow = A("Volatility Flow", { height: 510, url: (t) => `${V}intraday?ticker=${t}&exp=${st.flow.exp}&minutes=${st.flow.min}`, draw: draw(volFlow, st.flow), date: true,
    tools: (m) => [m.date, mins(st.flow, m.load), span(st.flow, m.paint), slot(st.flow, m.load)],
    sub: (d) => { const l = (i) => { const r = d.rows.findLast((v) => v[i] != null); return pct(r?.[i]) + (r && r !== d.rows.at(-1) ? ` at ${clock(r[0])}` : ""); }; return readout([T(C.call, `IV ${l(2)}`), T(C.put, `ARV est. ${l(3)}`)]); }, // số cuối không phải của nến cuối thì ghi giờ của nó
    about: "IV: at the money per bar, worked out from the 0DTE greeks up to ten minutes before the close, after that it is too unstable and stays blank; other expiries have no per-bar IV. ARV est.: our own 30-minute realised vol, annualised; the reference ARV formula is not matched yet, so the number can differ. Lower pane: call minus put contracts, cumulative; blank when the source has no contract volume." });
  const tracker = A("Flow Tracker", { height: 480, url: (t) => `${E}flow?ticker=${t}&exp=${st.prem.exp}&minutes=${st.prem.min}`, draw: draw(flowTracker, st.prem), date: true,
    tools: (m) => [pick("Side", () => [["both", "Call / Put"], ["call", "Call"], ["put", "Put"]], () => st.prem.side, (v) => { st.prem.side = v; m.paint(); }), m.date, mins(st.prem, m.load), span(st.prem, m.paint), slot(st.prem, m.load)],
    about: "Needs the price and volume of each contract. Bars: premium traded. Lines: running total signed by whether each contract traded up or down in the bar, an estimate, because the source does not say who was the aggressor. P/C: session put volume over call volume." });
  const rank = A("IV Rank", { height: 450, url: (t) => `${V}history?ticker=${t}&lookback=${st.look}&window=20`, draw: draw(ivRank, st),
    tools: (m) => [pick("Lookback", () => [[20, "20 sessions"], [60, "60 sessions"], [120, "120 sessions"]], () => st.look, (v) => { st.look = v; m.load(); })],
    sub: (d) => { const l = d.rows.at(-1); return readout([T(C.call, rankText(d)), T(C.ink, `IV ${pct(l[7])}`), T(C.put, `HRV ${pct(l[8])}`), T(C.ink, `$${nf(l[1])}`)], day(l[0])); },
    about: "IV: 30-day at-the-money at each session close, from trtrade1; the history is short and grows by one session a day. Rank needs as many sessions as the lookback; until then the 252-session rank published by trtrade1 is shown with its own label. HRV: 30 sessions. Price and HRV use their own scale." });
  const sk = A("Volatility Skew", { height: 450, url: (t) => `${V}snapshot?ticker=${t}`, draw: draw(skew, st.skew), date: true,
    tools: (m) => [m.date, expiry(st.skew, m.paint, m, "Nearest"), pick("Side", () => [["both", "Calls · Puts"], ["calls", "Calls"], ["puts", "Puts"]], () => st.skew.side, (v) => { st.skew.side = v; m.paint(); })] });
  const smi = A("Volatility Smile", { height: 450, wrap: true, url: (t) => `${V}snapshot?ticker=${t}`, draw: draw(smile, st.smile), date: true,
    tools: (m) => [m.date, expiry(st.smile, m.paint, m, "Nearest")],
    note: (d) => { const e = from(d, st.smile.exp, 1)[0]; return note(`${e.dte}DTE · ATM ${pct(e.atm_iv)} · fit ±${nf(e.fit_error, 1)}${e.fit_ok ? "" : " — too loose to quote"}`, "right"); } });
  const rr = A("Risk Reversal / Butterfly", { height: 450, wrap: true, url: (t) => `${V}snapshot?ticker=${t}`, draw: draw(riskReversal, st.rr), date: true,
    tools: (m) => [m.date, expiry(st.rr, m.paint, m, "Nearest")],
    note: (d) => { const e = from(d, st.rr.exp, 8).find((v) => v.fit_ok && v.rr25 != null); return note(e ? `${e.dte}DTE · RR ${nf(e.rr25)} · BF ${nf(e.bf25)}` : "no expiry fits closely enough to quote", "right"); } });
  const ts = A("Term Structure", { height: 450, wrap: true, url: (t) => `${V}snapshot?ticker=${t}`, draw: draw(term, st), date: true,
    tools: (m) => [pick("Compare", () => [[0, "Today only"]], () => 0, () => {}), m.date], note: (d) => note(SHAPE[d.term_shape] || d.term_shape, "right") });
  const em = A("Expected Move", { height: 450, url: (t) => `${V}snapshot?ticker=${t}`, draw: draw(move, st), date: true, tools: (m) => [m.date],
    note: (d) => { const m = d.expected_move; if (!m) return null; const e = note(`±${nf(m.move)} (${pct(m.pct, 2)}) · ATM IV ${pct(m.iv)}`); e.title = `${m.iv_note}. Centre: price at ${m.ref_time} ET.`; return e; },
    about: "Price at 09:00, or the first price of the session when that is missing, × at-the-money IV × √(1/252). During the session the IV is the previous close's for the nearest expiry; after the close it is this close's for the next expiry. The range options imply, not a forecast." });
  const vrp = A("Volatility Risk Premium", { height: 450, url: (t) => `${V}history?ticker=${t}&lookback=60&window=${st.hv}`, draw: draw(premium, st),
    tools: (m) => [pick("Realised window", () => [[10, "10d realised"], [20, "20d realised"], [30, "30d realised"]], () => st.hv, (v) => { st.hv = v; m.load(); })],
    note: (d) => (d.vrp == null ? null : note(`${nf(d.vrp, 1)} pts · rank ${d.vrp_rank == null ? "–" : nf(d.vrp_rank, 0) + "%"}`, d.vrp < 0 ? "warn" : "")) });
  const sf = A("Volatility Surface", { height: 340, url: (t) => `${V}snapshot?ticker=${t}`, date: true, tools: (m) => [m.date],
    draw: (b, d) => { surface(b, { z: d.surface.iv, xs: d.surface.strikes.map((v) => Math.round(v)), ys: d.surface.dte, fmt: (v) => pct(v), height: 340, button: true, label: "Implied volatility by strike and expiry" }, st.view); b.append(h("p", { class: "hint", text: "Drag to orbit · scroll to zoom · double-click to reset · hover reads a point" })); } });
  return [h("div", { class: "stack" }, flow, tracker, h("div", { class: "two" }, rank, sk, smi, rr, ts, em, vrp, sf))];
}
