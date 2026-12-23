// Một indicator duy nhất: lưới Heat Tracker + wall + gamma flip + GWAP, và ba lớp phụ (Exposure, EOD levels, OI x IV).
// Không phụ thuộc thư viện chart nào: chart chủ chỉ cần đưa hai hàm đổi toạ độ trong `view`.
//   view = { xOf(epochGiay) -> px | null, yOf(gia) -> px | null, left, right, top, bottom, barWidth }
export const LAYERS = [
  { id: "heat", name: "Heat Tracker" },
  { id: "walls", name: "Walls" },
  { id: "flip", name: "Gamma flip" },
  { id: "gwap", name: "GWAP" },
];
export const COLORS = { pos: "#00d4ff", neg: "#ffb347", flip: "#a78bfa", wall: "#7c6bc4", gwap: "#e8ecf4", ink: "#e8ecf4", dim: "#8a93a6", bg: "#0a0b0f", red: "#ff6b6b", orange: "#ff9f43", green: "#4cd07d" };
// Bộ màu dương / âm. Màu của "Dashboard theme" đọc trên mẫu; bốn bộ còn lại tự chọn, chưa đối chiếu.
export const THEMES = {
  theme: ["Dashboard theme (Settings)", "#00d4ff", "#ffb347"],
  cyan: ["Cyan / amber", "#22d3ee", "#f5a623"],
  gr: ["Green / red", "#22c55e", "#ef4444"],
  gv: ["Green / violet", "#3dd13d", "#8b5cf6"],
  candle: ["The chart's candle colours", "#26a69a", "#ef5350"],
};
// Giá trị mặc định của hộp cài đặt (contracts/heat-tracker-settings.md).
// Mẫu: Heat Tracker mới thêm có GWAP tắt (quan-sat-mau.md); All bật cả GWAP.
export const HEAT = { greek: "gex", w1: true, w2: true, w3: true, flip: true, gwap: false, estVol: false, type: "line", n: 5, show: "value", at: "right", hold: true, labels: true,
  colours: "theme", pos: "#00d4ff", neg: "#ffb347", intensity: 0.684, strength: 1, opacity: 0, cCall: "#00d4ff", cPut: "#ffb347", cFlip: "#a78bfa", cGwap: "#e8ecf4", scale: true, status: true, from: "1m", to: "M" };
// Exposure trên chart: Metric, Session (trống là mới nhất), Expiry, Width (px) 140 như hộp của mẫu.
export const EXPO = { greek: "gex", session: "", exp: "all", width: 140, pos: "#00d4ff", neg: "#ffb347", cFlip: "#a78bfa", cWall: "#7c6bc4", scale: true, status: true, from: "1m", to: "M" };
// Ô dương đậm thì sáng dần sang màu nóng. Hai cặp đầu đo trên mẫu; màu khác thì pha thêm trắng.
const HOT = { "#00d4ff": [150, 248, 255], "#ffb347": [255, 244, 92] };
const MONO = '"Fragment Mono",ui-monospace,monospace';
const num = (v) => String(Math.round(v * 100) / 100);
const rgb = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
// Chữ trên nền màu: trắng nếu nền tối, đen nếu nền sáng.
// Độ sáng tương đối theo sRGB; ngưỡng 0,4 cho chữ đen trên cyan và amber, chữ trắng trên tím như mẫu.
export const inkOn = (c) => { const [r, g, b] = rgb(c).map((x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.4 ? "#0a0b0f" : "#fff"; };
export function compact(v) {
  const a = Math.abs(v), s = v < 0 ? "−" : "+", [n, u] = a >= 1e9 ? [a / 1e9, "B"] : a >= 1e6 ? [a / 1e6, "M"] : a >= 1e3 ? [a / 1e3, "K"] : [a, ""];
  return s + (n >= 100 ? Math.round(n) : n.toFixed(n >= 10 ? 1 : 2)) + u;
}

// Số tiền kiểu mẫu: +$1.07B, −$312M, +$848.5M.
const money = (v) => { const a = Math.abs(v), [n, u, d] = a >= 1e9 ? [a / 1e9, "B", 2] : a >= 1e6 ? [a / 1e6, "M", 1] : [a / 1e3, "K", 0]; return `${v < 0 ? "−" : "+"}$${n.toFixed(d)}${u}`; };

// Quy đổi mức giá ETF sang hợp đồng tương lai theo tỉ lệ hiện tại (ví dụ QQQ -> NQ).
export const ratioConvert = (etfSpot, futureSpot) => (p) => p * (futureSpot / etfSpot);

function clip(ctx, v) { ctx.save(); ctx.beginPath(); ctx.rect(v.left, v.top, v.right - v.left, v.bottom - v.top); ctx.clip(); }
function tinter(pos, neg) {
  const hot = (c) => HOT[c] || rgb(c).map((x) => Math.round(x + (255 - x) * 0.55)), P = [rgb(pos), hot(pos)], N = [rgb(neg), hot(neg)];
  return (v, t, alpha) => { const [a, b] = v > 0 ? P : N, f = Math.max(0, (t - 0.6) / 0.4); return `rgba(${a.map((c, i) => Math.round(c + (b[i] - c) * f)).join(",")},${Math.min(1, alpha).toFixed(3)})`; };
}
// Khoảng cách px giữa hai strike kề nhau, để giới hạn bề dày thanh khi thu nhỏ.
function pitch(ks, y) {
  let m = Infinity;
  for (let i = 1; i < ks.length; i++) { const a = y(ks[i - 1]), b = y(ks[i]); if (a != null && b != null) m = Math.min(m, Math.abs(a - b)); }
  return isFinite(m) ? m : 20;
}
// Khoảng cách px phổ biến giữa hai strike (trung vị). Lưới có thể lẫn strike lẻ như 584,78 cạnh 585, nên không lấy nhỏ nhất.
function rowGap(ks, y) {
  const d = ks.slice(1).map((k, i) => Math.abs(y(k) - y(ks[i]))).filter(isFinite).sort((a, b) => a - b);
  return d.length ? d[d.length >> 1] : 20;
}
function rule(ctx, x0, x1, y, color, w = 1, dash = []) { ctx.beginPath(); ctx.setLineDash(dash); ctx.strokeStyle = color; ctx.lineWidth = w; ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke(); ctx.setLineDash([]); }
function say(ctx, s, x, y, color, align = "right", size = 9.5, alpha = 1) {
  ctx.font = `${size}px ${MONO}`; ctx.textAlign = align; ctx.textBaseline = "alphabetic"; ctx.globalAlpha = alpha;
  ctx.strokeStyle = COLORS.bg; ctx.lineWidth = 3; ctx.lineJoin = "round"; ctx.strokeText(s, x, y); ctx.fillStyle = color; ctx.fillText(s, x, y); ctx.globalAlpha = 1;
}

// Nút "Ước lượng khối lượng": thay CR, PS, wall 2, 3 và flip bằng bản server tính thêm khối lượng 0DTE ước lượng (data.est).
// Lưới không đổi. Mã nào server không có bản ước lượng thì giữ nguyên số thường.
const ESTS = new WeakMap();
export function withEst(data, on) {
  const e = data?.est;
  if (!on || !e?.walls?.length) return data;
  let got = ESTS.get(data);
  if (!got) {
    const w = e.walls.at(-1);
    got = { ...data, flips: e.flips, walls: e.walls, estOn: true, levels: { ...data.levels, call_walls: w[1], put_walls: w[2], flip: e.flips.at(-1)[1] } };
    ESTS.set(data, got);
  }
  return got;
}

// Lý do một phần để trống: đoạn trong source_note của server có nhắc tới phần đó, không có thì cả câu.
export function reason(d, word) {
  const s = d?.source_note || "";
  return s.split("; ").find((x) => x.includes(word)) || s || "the source has no number for this";
}

// ---- Quy luật vẽ của Heat Tracker, đo bằng điểm ảnh trên Replay 18/12/2026 (docs/heat-tracker-cai-dat.md) ----
// Hạng của ô = tỉ lệ ô khác 0 có |giá trị| nhỏ hơn hẳn nó, tính từ đầu phiên tới hết cột đó, trên cả 120 strike.
// Không dùng ô ở cột sau, nên cột đã vẽ không đổi màu khi phiên chạy tiếp.
const RANKS = new WeakMap();
export function ranksOf(grid) {
  const was = RANKS.get(grid);
  if (was) return was;
  const vals = Float64Array.from(new Set(grid.flatMap((c) => c.filter(Boolean).map(Math.abs)))).sort(), tree = new Int32Array(vals.length + 1);
  const find = (v) => { let lo = 0, hi = vals.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; vals[m] < v ? (lo = m + 1) : (hi = m); } return lo; };
  let n = 0;
  const out = grid.map((c) => {
    const at = c.map((v) => (v ? find(Math.abs(v)) : -1));
    for (const i of at) if (i >= 0) { n++; for (let q = i + 1; q < tree.length; q += q & -q) tree[q]++; }
    return at.map((i) => { if (i < 0) return -1; let sum = 0; for (let q = i; q > 0; q -= q & -q) sum += tree[q]; return sum / n; });
  });
  RANKS.set(grid, out);
  return out;
}
// Độ sáng có dấu của từng ô ở mức Intensity `cut`: (hạng - cut) / (1 - cut), dưới mức thì ẩn.
// Đoạn ẩn ngắn nằm giữa hai ô sáng cùng dấu được vẽ nối, độ sáng đi thẳng từ đầu này sang đầu kia. Giới hạn tính theo phút:
// khung 1m mẫu nối đoạn 7 cột và ngắt đoạn 9 cột; khung 5m nối 1 cột và ngắt 2 cột (đo 22/12, 16/12, 18/12; khung khác chưa đo).
const JOIN_MINUTES = 8;
export function litOf(grid, cut, minutes = 5) {
  const lit = ranksOf(grid).map((c, j) => c.map((r, i) => (r > cut ? (Math.sign(grid[j][i]) * (r - cut)) / (1 - cut) : 0)));
  const most = Math.max(1, Math.floor(JOIN_MINUTES / minutes));
  for (let i = 0; i < (grid[0]?.length || 0); i++) {
    for (let j = 0, last = -1; j < lit.length; j++) {
      const b = lit[j][i], a = last < 0 ? 0 : lit[last][i], n = j - last;
      if (!b) continue;
      if (n > 1 && n - 1 <= most && a * b > 0) for (let q = 1; q < n; q++) lit[last + q][i] = a + ((b - a) * q) / n;
      last = j;
    }
  }
  return lit;
}
// Dots: bậc 0 (ẩn) đến 6 theo tỉ số với ô lớn nhất cùng cột; dưới 25% thì ẩn, từ 25% đến 100% chia thành tám nấc bằng nhau,
// ba nấc thấp nhất vẽ giống nhau. Đường kính so với bậc 6, và độ đậm của từng bậc.
const DOT_MIN = 0.25, DOT_STEPS = [0, 0.375, 0.5, 0.625, 0.75, 0.875], DOT_SIZE = [0.435, 0.505, 0.585, 0.67, 0.84, 1], DOT_ALPHA = [0.22, 0.28, 0.345, 0.46, 0.655, 0.94];
export const dotTier = (share) => DOT_STEPS.filter((s) => (share - DOT_MIN) / (1 - DOT_MIN) >= s).length;
// Mỗi cột giữ n strike lớn nhất trong các ô được hiện. Hold: hàng đang giữ được chia 0,7 khi xếp hạng (đo được 1,415 đến 1,435).
const DOT_HOLD = 1 / 0.7;
export function dotsOf(grid, n, hold) {
  let held = new Set();
  return grid.map((c) => {
    const max = c.reduce((m, v) => Math.max(m, Math.abs(v || 0)), 0), pick = [];
    if (max) c.forEach((v, i) => { const a = Math.abs(v || 0); if (a >= DOT_MIN * max) pick.push([i, a * (hold && held.has(i) ? DOT_HOLD : 1), dotTier(a / max), a / max]); });
    pick.sort((p, q) => q[1] - p[1]).splice(n === "all" ? Infinity : +n);
    held = new Set(pick.map((p) => p[0]));
    return pick.map(([i, , tier, share]) => ({ i, tier, share }));
  });
}
// Ảnh cột x strike của kiểu Line: mỗi ô là một điểm ảnh, màu gốc nhân độ sáng. Vẽ giãn ra thì màu tự nối giữa hai tâm cột.
// Mỗi strike chiếm ba hàng giống nhau và hai cột ngoài cùng được lặp lại: khi phóng to, trình duyệt trộn cả điểm ảnh kề bên,
// không đệm thì dải bị nhoè vào hàng trong suốt và chỉ còn khoảng 60% bề dày.
const STRIPS = new WeakMap();
function stripOf(grid, S, minutes) {
  const key = `${S.intensity} ${S.pos} ${S.neg} ${minutes}`, was = STRIPS.get(grid);
  if (was?.key === key) return was.cv;
  const lit = litOf(grid, S.intensity, minutes), W = grid.length, H = grid[0].length, cv = document.createElement("canvas"), P = rgb(S.pos), N = rgb(S.neg);
  cv.width = W + 2; cv.height = H * 3;
  const g = cv.getContext("2d"), im = g.createImageData(W + 2, H * 3);
  const dot = (x, y, b, f) => { const p = (y * (W + 2) + x) * 4; for (let q = 0; q < 3; q++) im.data[p + q] = Math.round(b[q] * Math.abs(f)); im.data[p + 3] = 255; };
  lit.forEach((c, j) => c.forEach((f, i) => {
    if (!f) return;
    for (let r = 0; r < 3; r++) for (const x of [j + 1, ...(j ? [] : [0]), ...(j === W - 1 ? [W + 1] : [])]) dot(x, i * 3 + r, f > 0 ? P : N, f);
  }));
  g.putImageData(im, 0, 0);
  STRIPS.set(grid, { key, cv });
  return cv;
}
// Đường flip: chỗ đổi dấu của từng cột (phần tử thứ ba), trung bình đối xứng 1-2-3-2-1, ở hai đầu chỉ tính các cột có.
// Đường không ngắt cả khi số flip để trống vì ở quá xa giá.
export function flipPath(flips) {
  const raw = flips.map((f) => (f.length > 2 ? f[2] : f[1]));
  return flips.map(([t], j) => {
    let sum = 0, w = 0;
    if (raw[j] != null) for (let k = -2; k <= 2; k++) if (raw[j + k] != null) { sum += raw[j + k] * (3 - Math.abs(k)); w += 3 - Math.abs(k); }
    return [t, w ? sum / w : null];
  });
}
// Bề dày một dải ngang: 10% khoảng cách hai strike, cộng 0,2 px. Đo trên mẫu, khoảng cách → bề dày: 9 → 1,08; 19 → 2,11;
// 20,7 → 2,27; 42 → 4,4; 53 → 5,5; 109 → 10,9. Khung 1m, khoảng cách 15,2 → 1,65 đến 1,71.
const lineOf = (gap) => Math.max(1, gap * 0.1 + 0.2);
// Đường kính chấm bậc 6: 7 px, không phụ thuộc khoảng cách strike. Đo khung 1m ngày 22/12: cột 7 px hay 16 px, strike cách
// 3 px hay 15 px đều ra 7 px. Cột hẹp hơn 7 px chưa đo được, tạm lấy bằng bề rộng cột để chấm không đè nhau.
const dotOf = (barWidth) => Math.min(barWidth, 7);
// Hàng của một mức: đúng 10% khoảng cách, thu nhỏ thì ít nhất 2 px (quầng sáng bên dưới cộng thêm phần còn lại).
const levelLineOf = (gap) => Math.max(2, gap * 0.1);
// Ánh sáng cộng thêm trên hàng của một mức: [nới ra mỗi bên bao nhiêu px, độ đậm], ngoài cùng là quầng mờ.
const WALL_LIGHT = [[0, 0.266], [0.8, 0.008], [1.6, 0.005], [2.4, 0.004], [3.2, 0.003]];

// Ô lưới tại một điểm trên chart, cho tooltip: { strike, value, time } hoặc null.
export function cellAt(data, t, price, y) {
  const n = data.times.length, step = data.minutes * 60;
  let j = n - 1;
  while (j >= 0 && data.times[j] > t) j--;
  if (j < 0 || t >= data.times[j] + step || !data.strikes.length) return null;
  let i = 0;
  data.strikes.forEach((k, m) => { if (Math.abs(k - price) < Math.abs(data.strikes[i] - price)) i = m; });
  const half = rowGap(data.strikes, y) / 2 + 1;
  if (Math.abs(y(data.strikes[i]) - y(price)) > Math.max(4, half)) return null;
  return { strike: data.strikes[i], value: data.grid[j][i] || 0, time: data.times[j] };
}

// Lưới theo một trong ba kiểu. Kiểu Dots trả về nhãn của cột cuối để drawLevels ghi.
function heatLayer(ctx, data, view, y, S) {
  const { top, bottom } = view, inside = (v) => v != null && v >= top && v <= bottom, col = tinter(S.pos, S.neg), step = data.minutes * 60, gap = rowGap(data.strikes, y);
  let max = 1;
  for (const c of data.grid) for (const v of c) max = Math.max(max, Math.abs(v || 0));
  const span = (j) => {
    const t = data.times[j], x0 = view.xOf(t);
    if (x0 == null) return null;
    const next = view.xOf(t + step), a = Math.round(x0 - view.barWidth / 2);
    return [a, Math.max(1, Math.round((next != null ? next : x0 + view.barWidth) - view.barWidth / 2) - a), x0];
  };
  if (!data.grid.length || !data.strikes.length) return [];
  if (S.type === "dots") {
    const picks = dotsOf(data.grid, S.n, S.hold), big = dotOf(view.barWidth), xs = data.times.map((t) => view.xOf(t));
    picks.forEach((pick, j) => {
      if (xs[j] == null) return;
      for (const { i, tier } of pick) {
        const cy = y(data.strikes[i]);
        if (!inside(cy)) continue;
        ctx.globalAlpha = DOT_ALPHA[tier - 1]; ctx.fillStyle = data.grid[j][i] > 0 ? S.pos : S.neg;
        ctx.beginPath(); ctx.arc(xs[j], cy, Math.max(0.7, (big * DOT_SIZE[tier - 1]) / 2), 0, Math.PI * 2); ctx.fill();
      }
    });
    ctx.globalAlpha = 1;
    const j = picks.length - 1, row = data.grid[j];
    if (!S.labels || j < 0) return [];
    return picks[j].map(({ i, share }) => ({ price: data.strikes[i], peak: share === 1, text: S.show === "peak" ? `${Math.round(share * 100)}%` : money(row[i]), color: row[i] > 0 ? S.pos : S.neg, at: S.at, x: xs[j] }));
  }
  if (S.type === "surface") {
    // Mỗi ô phủ tới nửa khoảng với strike kề, nên lưới liền thành một mặt. Opacity: 0 là đậm nhất.
    const ys = data.strikes.map(y), lim = 1 - S.opacity;
    const edge = ys.map((v, i) => [i + 1 < ys.length ? (v + ys[i + 1]) / 2 : v - gap / 2, i ? (v + ys[i - 1]) / 2 : v + gap / 2]);
    data.times.forEach((t, j) => {
      const sp = span(j);
      if (!sp) return;
      data.strikes.forEach((k, i) => {
        const v = data.grid[j][i], [a, b] = edge[i];
        if (!v || b < top || a > bottom) return;
        const q = Math.sqrt(Math.abs(v) / max);
        if (q < 0.03) return;
        ctx.fillStyle = col(v, q, lim * (0.12 + 0.88 * q)); ctx.fillRect(sp[0], Math.min(a, b), sp[1], Math.abs(b - a) + 0.4);
      });
    });
    return [];
  }
  // Line: dải mảnh nối liền giữa các tâm cột, màu gốc nhân độ sáng (tối về đen). Strength là độ đậm của cả lớp.
  const xs = data.times.map((t) => view.xOf(t)), cv = stripOf(data.grid, S, data.minutes), bar = lineOf(gap), W = xs.length;
  ctx.save(); ctx.globalAlpha = S.strength; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "low";
  for (let a = 0; a < W; a++) {
    if (xs[a] == null) continue;
    let b = a;
    while (b + 1 < W && xs[b + 1] != null) b++;
    const dx = b > a ? (xs[b] - xs[a]) / (b - a) : view.barWidth;
    data.strikes.forEach((k, i) => { const cy = y(k); if (inside(cy)) ctx.drawImage(cv, a + 1, i * 3 + 1, b - a + 1, 1, xs[a] - dx / 2, cy - bar / 2, dx * (b - a + 1), bar); });
    a = b;
  }
  ctx.restore();
  return [];
}
// Hàng của các mức đang chọn: cộng thêm ánh sáng trên cả hàng tới mép phải, không theo Strength. Mức 1 (CR, PS) gấp đôi mức 2 và 3.
function wallRows(ctx, data, view, y, S) {
  const x0 = view.xOf(data.times[0]), bar = levelLineOf(rowGap(data.strikes, y)), from = x0 == null ? view.left : Math.max(view.left, x0 - view.barWidth / 2);
  ctx.save(); ctx.globalCompositeOperation = "lighter";
  for (const [ks, color] of [[data.levels.call_walls, S.cCall], [data.levels.put_walls, S.cPut]]) ks.forEach((k, i) => {
    const cy = y(k);
    if (![S.w1, S.w2, S.w3][i] || cy == null || cy < view.top || cy > view.bottom) return;
    ctx.fillStyle = color;
    for (const [extra, a] of WALL_LIGHT) { ctx.globalAlpha = i ? a : 2 * a; ctx.fillRect(from, cy - bar / 2 - extra, view.right - from, bar + 2 * extra); }
  });
  ctx.restore();
}

// style: cài đặt của hộp Heat Tracker (HEAT). on: lớp tắt từ ngoài, ví dụ khung ngày tắt lưới.
export function drawIndicator(ctx, data, view, { on = {}, convert = (p) => p, digits = 2, style = HEAT } = {}) {
  const S = { ...HEAT, ...style }, show = (id) => on[id] !== false && S[id] !== false, { left, top, bottom } = view;
  const y = (p) => view.yOf(convert(p)), inside = (v) => v != null && v >= top && v <= bottom;
  clip(ctx, view);
  const dots = on.heat !== false ? heatLayer(ctx, data, view, y, S) : [];
  if (on.heat !== false && on.walls !== false && data.times.length) wallRows(ctx, data, view, y, S);
  // Đường flip và GWAP của mẫu nằm trên nến, nên chỉ tính điểm ở đây; drawLevels vẽ, sau khi chart chủ đã vẽ nến.
  const paths = [], path = (pts, color, dash, width) => {
    const at = pts.map(([t, p]) => { const x = view.xOf(t), yy = p == null ? null : y(p); return x == null || yy == null ? null : [x, yy]; });
    paths.push({ at, color, dash, width });
    return at.findLast(Boolean)?.[1] ?? null;
  };
  if (show("flip")) path(flipPath(data.flips), S.cFlip, [], 2);
  if (show("gwap")) {
    // Không có GWAP thật thì vẽ đường ước lượng từ giá (gwaps_est), nét chấm thưa và luôn ghi "est.".
    const guess = data.gwaps.every((g) => g[1] == null) && data.gwaps_est?.some((g) => g[1] != null);
    const at = guess ? path(data.gwaps_est, S.cGwap, [2, 5], 1.4) : path(data.gwaps, S.cGwap, [6, 4], 1.4);
    if (guess) { if (inside(at)) say(ctx, "GWAP est.", left + 4, at + 3, COLORS.dim, "left", 9); }
    else if (inside(at)) say(ctx, "GWAP", left + 4, at + 3, COLORS.dim, "left", 9);
    // Bật GWAP mà nguồn không có số: ghi lý do ở góc dưới trái, không vẽ đường nào.
    else if (data.gwaps.length && data.gwaps.every((g) => g[1] == null)) say(ctx, `GWAP – ${reason(data, "GWAP")}`, left + 4, bottom - 6, COLORS.dim, "left", 9);
  }
  ctx.restore();
  const out = levelsOf(data, on, S).map((l) => ({ ...l, value: convert(l.price), y: y(l.price), visible: inside(y(l.price)), digits }));
  out.dots = dots.map((d) => ({ ...d, y: y(d.price) }));
  out.paths = paths;
  return out;
}

// Danh sách mức giá để chart chủ gắn nhãn. tag: có nhãn màu trên trục giá.
export function levelsOf(data, on = {}, style = HEAT) {
  const S = { ...HEAT, ...style }, L = data.levels, out = [], wall = [S.w1, S.w2, S.w3], est = data.estOn ? " est." : "";
  if (on.walls !== false) {
    L.call_walls.forEach((p, i) => wall[i] && out.push({ name: (i ? `CALL WALL ${i + 1}` : "CALL RESISTANCE") + est, price: p, color: S.cCall, main: !i, tag: !i }));
    L.put_walls.forEach((p, i) => wall[i] && out.push({ name: (i ? `PUT WALL ${i + 1}` : "PUT SUPPORT") + est, price: p, color: S.cPut, main: !i, tag: !i }));
  }
  if (on.flip !== false && S.flip && L.flip != null) out.push({ name: "GAMMA FLIP" + est, price: L.flip, color: S.cFlip, main: true, tag: true });
  return out;
}

// Đường nối thẳng, viền tối 1 px mỗi bên để đọc được khi đi ngang nến (đo trên mẫu 16/12: nét 2 px, cả viền 4 px).
function drawPaths(ctx, paths, view) {
  clip(ctx, view); ctx.lineJoin = ctx.lineCap = "round";
  for (const { at, color, dash, width } of paths || []) {
    const line = new Path2D();
    at.forEach((p, i) => p && (at[i - 1] ? line.lineTo(...p) : line.moveTo(...p)));
    ctx.strokeStyle = COLORS.bg; ctx.lineWidth = width + 2; ctx.stroke(line);
    ctx.setLineDash(dash); ctx.strokeStyle = color; ctx.lineWidth = width; ctx.stroke(line); ctx.setLineDash([]);
  }
  ctx.restore();
}

const LABEL_GAP = 11;
// Nhãn các mức ở mép phải; mức ngoài khung gom về mép trên (▲) hoặc dưới (▼).
// Nhãn Dots như mẫu: luôn kèm strike ("677 +$1.07B", ô lớn nhất cột thì "Peak 678 +$1.94B"). Mép phải và mép trái nằm trên
// đường của strike 6 px, cao hơn nhãn mức 2 px (đo mép phải, ảnh 1m phóng to 22/12; mép trái suy ra); nến cuối thì nằm giữa hàng, ngay bên phải nến, hết chỗ thì dồn về mép phải. Nhãn mức vẽ sau, đè lên nhãn Dots.
export function drawLevels(ctx, levels, view) {
  const { left, right, top, bottom } = view, X = right - 6, inside = (v) => v != null && v >= top && v <= bottom;
  drawPaths(ctx, levels.paths, view);
  ctx.save();
  for (const d of levels.dots || []) {
    if (!inside(d.y)) continue;
    const s = `${d.peak ? "Peak " : ""}${num(d.price)} ${d.text}`;
    if (d.at === "left") say(ctx, s, left + 7, d.y - 6, d.color, "left", 9.5, 0.85);
    else if (d.at === "right" || d.x == null) say(ctx, s, X, d.y - 6, d.color, "right", 9.5, 0.85);
    else {
      const x = d.x + view.barWidth / 2 + 6.5, room = s.length * 5.9 <= X - x;
      say(ctx, s, room ? x : X, d.y + 3, d.color, room ? "left" : "right", 9.5, 0.85);
    }
  }
  const text = (l) => `${l.name} ${l.name.startsWith("GAMMA FLIP") ? l.value.toFixed(l.digits) : num(l.value)}`;
  const above = levels.filter((l) => !l.visible && l.y != null && l.y < top).sort((a, b) => b.y - a.y), below = levels.filter((l) => !l.visible && l.y != null && l.y > bottom).sort((a, b) => a.y - b.y);
  // Đo trên ảnh mẫu 16, 18, 21/12 (tương quan chữ 0,97 đến 0,99): chữ nằm 4 px trên đường của nó; hai chữ gần hơn 11 px thì chữ
  // dưới bị đẩy xuống. Mức ngoài khung gom ở mép, mức gần giá nhất nằm sát mép, và mờ hơn mức trong khung.
  above.forEach((l, i) => say(ctx, `▲ ${text(l)}`, X, top + 10 + i * LABEL_GAP, l.color, "right", 9.5, l.main ? 0.85 : 0.43));
  below.forEach((l, i) => say(ctx, `▼ ${text(l)}`, X, bottom - 4 - i * LABEL_GAP, l.color, "right", 9.5, l.main ? 0.85 : 0.43));
  // Nhãn trong khung không tránh nhóm ở mép: mẫu để nó đúng trên đường của mình và đè lên nhãn mờ (ảnh 1m phóng to 22/12, mức 680).
  let last = -Infinity;
  for (const l of levels.filter((v) => v.visible).sort((a, b) => a.y - b.y)) { last = Math.max(l.y - 4, last + LABEL_GAP); say(ctx, text(l), X, last, l.color, "right", 9.5, l.main ? 1 : 0.85); }
  ctx.restore();
}

// Vùng 25% bên phải khung, nơi đặt Exposure và OI x IV.
const dockOf = (v) => { const w = Math.round((v.right - v.left) * 0.25); return { x0: v.right - 5 - w, x1: v.right - 5, w }; };
export function fadeBar(ctx, x, y, len, height, color, stroke, bright) {
  const g = ctx.createLinearGradient(x, 0, x + len, 0);
  for (const [o, a] of [[0, 0.95], [0.3, bright ? 0.85 : 0.55], [0.65, bright ? 0.5 : 0.22], [1, 0.04]]) g.addColorStop(o, color + Math.round(a * 255).toString(16).padStart(2, "0"));
  ctx.fillStyle = g;
  ctx.fillRect(Math.min(x, x + len), y - height / 2, Math.abs(len), height);
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1.1; ctx.strokeRect(Math.min(x, x + len), y - height / 2, Math.abs(len), height); }
}

// Exposure: d là kết quả /api/gex/exposure. Trả mức flip để gắn nhãn trục giá.
export function drawExposure(ctx, d, view, { convert = (p) => p, style = EXPO } = {}) {
  const S = { ...EXPO, ...style }, x1 = view.right - 5, w = Math.max(40, Math.min(view.right - view.left - 10, +S.width || EXPO.width)), x0 = x1 - w, ax = x0 + w / 2, y = (p) => view.yOf(convert(p)), max = Math.max(1, ...d.rows.map((r) => Math.abs(r[1] + r[2])));
  const gap = pitch(d.rows.map((r) => r[0]), y), tall = Math.min(18, gap * 0.6), M = greekMarks(d);
  clip(ctx, view);
  const ys = y(d.spot);
  if (ys != null) { ctx.fillStyle = "rgba(232,236,244,.06)"; ctx.fillRect(x0, ys - gap / 3, x1 - x0, (gap / 3) * 2); rule(ctx, x0, x1, ys, "#e8ecf4", 1.4, [2, 4]); }
  ctx.beginPath(); ctx.setLineDash([1, 3]); ctx.strokeStyle = "rgba(232,236,244,.3)"; ctx.lineWidth = 1; ctx.moveTo(ax, view.top); ctx.lineTo(ax, view.bottom); ctx.stroke(); ctx.setLineDash([]);
  for (const [k, c, p] of d.rows) {
    const v = c + p, yy = y(k);
    if (yy == null || !v) continue;
    const wall = k === M.wall ? S.cWall : k === M.cr ? S.pos : k === M.ps ? S.neg : null;
    fadeBar(ctx, ax, yy, Math.sign(v) * Math.max(1.5, (Math.abs(v) / max) * (w / 2)), tall, v > 0 ? S.pos : S.neg, wall, !!wall);
  }
  if (M.flip != null && y(M.flip) != null) rule(ctx, x0, x1, y(M.flip), S.cFlip, 1, [5, 4]);
  ctx.restore();
  return M.flip == null ? [] : [{ price: M.flip, value: convert(M.flip), color: S.cFlip, tag: true }];
}

// EOD levels: kẻ hết chiều ngang; mức trùng giá xếp nhãn cạnh nhau.
export function eodLevels(e) {
  const z = e.zero, out = [];
  const add = (price, name, color, plain) => price != null && out.push({ price, name, color, plain });
  add(e.call_resistance, "CR", COLORS.orange); add(e.put_support, "PS", COLORS.green); add(e.gamma_flip, "GF", COLORS.flip); add(e.gamma_wall, "GW", COLORS.red);
  add(z.call_resistance, "CR · 0DTE", COLORS.orange); add(z.put_support, "PS · 0DTE", COLORS.green); add(z.gamma_flip, "GF · 0DTE", COLORS.flip); add(z.gamma_wall, "GW · 0DTE", COLORS.red);
  const named = new Set(out.map((l) => l.price));
  e.gamma_ranks.forEach((k, i) => !named.has(k) && add(k, `Γ-${i + 1}`, COLORS.dim, true));
  return out;
}
// busy: các mức sẽ có nhãn riêng ở mép phải; nhãn EOD ngang hàng thì lùi sang trái cho khỏi đè.
export function drawEod(ctx, e, view, { convert = (p) => p, busy = [] } = {}) {
  clip(ctx, view);
  const used = new Map();
  for (const l of eodLevels(e)) {
    const y = view.yOf(convert(l.price));
    if (y == null || y < view.top || y > view.bottom) continue;
    const near = busy.some((b) => b.visible && y - b.y > -14 && y - b.y < 6);
    const x = used.get(l.price) ?? view.right - (near ? 112 : 5);
    ctx.globalAlpha = l.plain ? 0.75 : 0.85;
    if (!used.has(l.price)) rule(ctx, view.left, view.right, y, l.color, 1);
    ctx.globalAlpha = 1;
    ctx.font = '500 10.5px "Hanken Grotesk",system-ui,sans-serif';
    const w = ctx.measureText(l.name).width + 8;
    ctx.fillStyle = COLORS.bg; ctx.fillRect(x - w, y - 7, w, 14);
    ctx.fillStyle = l.color; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillText(l.name, x - w + 4, y + 0.5);
    used.set(l.price, x - w - 5);
  }
  ctx.restore();
}

// OI x IV: thanh call phía trên strike, put phía dưới, và đường IV màu trắng.
// bars: thanh OI call / put; iv: đường IV theo strike. OI × IV vẽ cả hai, Open interest chỉ thanh, Volatility skew chỉ đường.
export function drawOi(ctx, d, view, { convert = (p) => p, bars = true, iv = true } = {}) {
  const { x0, w } = dockOf(view), y = (p) => view.yOf(convert(p)), rows = d.rows, max = Math.max(1, ...rows.flatMap((r) => [r[1], r[2]])), tall = Math.min(6, pitch(rows.map((r) => r[0]), y) * 0.3);
  const ivs = rows.map((r) => r[3]).filter((v) => v != null), lo = Math.min(...ivs), hi = Math.max(...ivs);
  clip(ctx, view);
  if (bars) for (const [k, c, p] of rows) {
    const yy = y(k);
    if (yy == null) continue;
    ctx.fillStyle = COLORS.pos; ctx.fillRect(x0, yy - tall - 0.5, (c / max) * w * 0.92, tall);
    ctx.fillStyle = "#e09a35"; ctx.fillRect(x0, yy + 0.5, (p / max) * w * 0.92, tall);
  }
  if (!iv) return ctx.restore();
  ctx.beginPath();
  rows.forEach((r, i) => { const yy = y(r[0]); if (yy == null || r[3] == null) return; const x = x0 + ((r[3] - lo) / (hi - lo || 1)) * w; i ? ctx.lineTo(x, yy) : ctx.moveTo(x, yy); });
  ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.8; ctx.lineJoin = "round"; ctx.stroke();
  ctx.restore();
}

// Mức theo greek đang xem (server: greek_levels) và tên nhãn trục như mẫu:
// GEX: CALL RESISTANCE, PUT SUPPORT, GAMMA FLIP, GAMMA WALL; VEX: không có nhãn wall; CHEX: CHARM FLIP, CHARM WALL.
// DEX: mẫu mới thấy CALL RESISTANCE; DELTA FLIP và DELTA WALL là tên tự chọn, chưa thấy trên mẫu.
const MARK = { gex: ["GAMMA FLIP", "GAMMA WALL"], dex: ["DELTA FLIP", "DELTA WALL"], vex: ["VANNA FLIP", "VANNA WALL"], chex: ["CHARM FLIP", "CHARM WALL"] };
export function greekMarks(d) {
  const L = d.levels, G = d.greek_levels || { call_resistance: L.call_resistance, put_support: L.put_support, flip: L.gamma_flip, wall: L.gamma_wall };
  const [flipName, wallName] = MARK[d.greek] || MARK.gex;
  return { cr: G.call_resistance ?? null, ps: G.put_support ?? null, flip: G.flip ?? null, wall: wallName ? G.wall ?? null : null, flipName, wallName };
}

// Expected range: dải một phiên quanh giá mở cửa, rộng bằng expected move của kỳ gần nhất (server: vol.expected_move).
export function drawRange(ctx, m, view, t0, t1, { convert = (p) => p } = {}) {
  const a = view.xOf(t0), b = view.xOf(t1) ?? view.right, y = (p) => view.yOf(convert(p));
  if (a == null || m?.upper == null) return;
  const top = y(m.upper), bot = y(m.lower), mid = y(m.ref);
  clip(ctx, view);
  ctx.fillStyle = "rgba(232,236,244,.045)"; ctx.fillRect(a, top, b - a, bot - top);
  rule(ctx, a, b, top, "rgba(232,236,244,.45)", 1, [4, 4]); rule(ctx, a, b, bot, "rgba(232,236,244,.45)", 1, [4, 4]); rule(ctx, a, b, mid, "rgba(232,236,244,.25)", 1, [1, 3]);
  say(ctx, `+${num(m.move)}`, a + 4, top - 3, COLORS.dim, "left", 9); say(ctx, `−${num(m.move)}`, a + 4, bot + 11, COLORS.dim, "left", 9);
  ctx.restore();
}
