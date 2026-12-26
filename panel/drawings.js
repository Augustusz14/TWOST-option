// Hình vẽ tay trên chart: danh sách công cụ, cách vẽ từng loại và cách tìm hình dưới con trỏ.
// Thứ tự và tên công cụ theo cột bên trái của mẫu. Hình vẽ xong của mẫu trông thế nào thì chưa có ảnh, nên màu và chữ trên hình là tự chọn.
import { nf } from "./kit.js";

// [mã, tên, số điểm]. Nhóm có hơn một công cụ thì có mũi tên nhỏ mở danh sách; công cụ dùng sau cùng nằm trên nút.
export const GROUPS = [
  ["Lines tools", [["line", "Trend line", 2], ["ray", "Ray", 2], ["hline", "Horizontal line", 1], ["vline", "Vertical line", 1]]],
  ["", [["fib", "Fib retracement", 2]]],
  ["Forecast & measure tools", [["long", "Long position", 2], ["short", "Short position", 2]]],
  ["", [["rect", "Rectangle", 2]]],
  ["", [["text", "Text", 1]]],
  ["", [["ruler", "Measure", 2]]],
];
export const TOOLS = Object.fromEntries(GROUPS.flatMap((g) => g[1]).map(([k, name, points]) => [k, { name, points }]));
export const FIB = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1];

const INK = "#8ab4ff", UP = "#26a69a", DOWN = "#ef5350", FONT = '"Hanken Grotesk",system-ui,sans-serif';
const pct = (a, b) => `${b >= a ? "+" : "−"}${nf(Math.abs(b / a - 1) * 100)}%`;
// Lệnh mẫu: điểm một là giá vào, điểm hai là chốt lời; cắt lỗ đặt ở nửa quãng đó phía bên kia (lời/lỗ 2:1).
export const planOf = (m) => { const [entry, seen] = [m.p[0][1], m.p[1][1]], gain = Math.abs(seen - entry) * (m.k === "short" ? -1 : 1); return { entry, target: entry + gain, stop: entry - gain / 2 }; };
export const fibOf = (m) => FIB.map((f) => [f, m.p[1][1] + (m.p[0][1] - m.p[1][1]) * f]);

// q: { x(giờ), y(giá), bars(x0, x1) số nến giữa hai điểm, right, bottom }
export function drawShape(g, m, q, picked = false) {
  const x = m.p.map((p) => q.x(p[0]) ?? 0), y = m.p.map((p) => q.y(p[1]));
  const line = (x0, y0, x1, y1) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); };
  const fill = (x0, y0, x1, y1, color, alpha) => { g.globalAlpha = alpha; g.fillStyle = color; g.fillRect(Math.min(x0, x1), Math.min(y0, y1), Math.abs(x1 - x0), Math.abs(y1 - y0)); g.globalAlpha = 1; g.fillStyle = INK; };
  const say = (s, tx, ty, align = "left", color = INK) => { g.font = `500 ${11 * (q.k || 1)}px ${FONT}`; g.textAlign = align; g.textBaseline = "alphabetic"; g.fillStyle = color; g.fillText(s, tx, ty); g.fillStyle = INK; };
  g.save(); g.beginPath(); g.rect(0, 0, q.right, q.bottom); g.clip();
  g.strokeStyle = g.fillStyle = INK; g.lineWidth = 1.4;
  if (m.k === "hline") line(0, y[0], q.right, y[0]);
  else if (m.k === "vline") line(x[0], 0, x[0], q.bottom);
  else if (m.k === "line") line(x[0], y[0], x[1], y[1]);
  else if (m.k === "ray") { const f = x[1] === x[0] ? 0 : (q.right - x[0]) / (x[1] - x[0]); f > 1 ? line(x[0], y[0], q.right, y[0] + (y[1] - y[0]) * f) : line(x[0], y[0], x[1], y[1]); }
  else if (m.k === "text") { g.font = `500 13px ${FONT}`; g.textAlign = "left"; g.textBaseline = "middle"; g.fillText(m.text || "", x[0], y[0]); m.w = g.measureText(m.text || "").width; }
  else if (m.k === "fib") {
    const a = Math.min(...x), b = Math.max(...x);
    for (const [f, p] of fibOf(m)) { const yy = q.y(p); g.globalAlpha = f === 0 || f === 1 ? 1 : 0.65; line(a, yy, b, yy); g.globalAlpha = 1; say(`${f} (${nf(p)})`, a, yy - 4); }
    fill(a, y[0], b, y[1], INK, 0.06);
  } else if (m.k === "long" || m.k === "short") {
    const L = planOf(m), a = Math.min(...x), b = Math.max(...x), [e, t, s] = [L.entry, L.target, L.stop].map(q.y);
    fill(a, e, b, t, UP, 0.18); fill(a, e, b, s, DOWN, 0.18); line(a, e, b, e);
    const up = t < e, mid = (a + b) / 2;
    say(`Target ${nf(L.target)} (${pct(L.entry, L.target)})`, mid, up ? t - 5 : t + 13, "center", UP); say(`Stop ${nf(L.stop)} (${pct(L.entry, L.stop)})`, mid, up ? s + 13 : s - 5, "center", DOWN); say(`Entry ${nf(L.entry)} · 2:1`, mid, e - 5, "center", "#e1e4ea");
  } else {
    fill(x[0], y[0], x[1], y[1], INK, 0.14); g.strokeRect(x[0], y[0], x[1] - x[0], y[1] - y[0]);
    if (m.k === "ruler") { const [a, b] = [m.p[0][1], m.p[1][1]]; say(`${b >= a ? "+" : "−"}${nf(Math.abs(b - a))} (${pct(a, b)}) · ${q.bars(x[0], x[1])} bars`, (x[0] + x[1]) / 2, Math.min(y[0], y[1]) - 7, "center"); }
  }
  if (picked) for (let i = 0; i < x.length; i++) { g.fillStyle = "#0a0b0f"; g.lineWidth = 1.4; g.beginPath(); g.arc(m.k === "hline" ? q.right / 2 : x[i], m.k === "vline" ? q.bottom / 2 : y[i], 3.5, 0, Math.PI * 2); g.fill(); g.stroke(); }
  g.restore();
}

// Hình dưới con trỏ, hình vẽ sau nằm trên. Trả vị trí trong danh sách, không có thì -1.
export function hitShape(marks, [px, py], q, near = 5) {
  const seg = (x0, y0, x1, y1) => { const dx = x1 - x0, dy = y1 - y0, f = dx || dy ? Math.max(0, Math.min(1, ((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy))) : 0; return Math.hypot(px - x0 - f * dx, py - y0 - f * dy) <= near; };
  const between = (v, a, b) => v >= Math.min(a, b) - near && v <= Math.max(a, b) + near;
  for (let i = marks.length - 1; i >= 0; i--) {
    const m = marks[i], x = m.p.map((p) => q.x(p[0]) ?? 0), y = m.p.map((p) => q.y(p[1]));
    if (m.k === "hline" ? Math.abs(py - y[0]) <= near : m.k === "vline" ? Math.abs(px - x[0]) <= near : m.k === "line" ? seg(x[0], y[0], x[1], y[1])
      : m.k === "ray" ? seg(x[0], y[0], x[1] > x[0] ? q.right : x[1], x[1] > x[0] ? y[0] + ((y[1] - y[0]) * (q.right - x[0])) / (x[1] - x[0]) : y[1])
        : m.k === "text" ? between(px, x[0], x[0] + (m.w || 0)) && Math.abs(py - y[0]) <= 9
          : m.k === "long" || m.k === "short" ? between(px, x[0], x[1]) && between(py, q.y(planOf(m).target), q.y(planOf(m).stop)) : between(px, x[0], x[1]) && between(py, y[0], y[1])) return i;
  }
  return -1;
}
