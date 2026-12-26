// Indicator Heat Tracker: lưới (Line, Dots, Surface), wall, gamma flip, GWAP. Số lấy từ /api/gex/heat.
// Chỉ cần thêm shared.js; không phụ thuộc Exposure hay EOD levels.
import { COLORS, rgb, clip, say, reason } from "./shared.js";

export const LAYERS = [
  { id: "heat", name: "Heat Tracker" },
  { id: "walls", name: "Walls" },
  { id: "flip", name: "Gamma flip" },
  { id: "gwap", name: "GWAP" },
];

// Giá trị mặc định của hộp cài đặt (contracts/heat-tracker-settings.md).
// Mẫu: Heat Tracker mới thêm có GWAP tắt (quan-sat-mau.md); All bật cả GWAP.
// estVol bật sẵn: người dùng chọn ngày 26/12/2026, tên mức vẫn kèm "est.".
export const HEAT = { greek: "gex", w1: true, w2: true, w3: true, flip: true, gwap: false, estVol: true, type: "line", n: 5, show: "value", at: "right", hold: true, labels: true,
  colours: "theme", pos: "#00d4ff", neg: "#ffb347", intensity: 0.684, strength: 1, dotCut: 0, dotStrength: 1, opacity: 0, cCall: "#00d4ff", cPut: "#ffb347", cFlip: "#a78bfa", cGwap: "#e8ecf4", scale: true, status: true, from: "1m", to: "M" };

// Ô dương đậm thì sáng dần sang màu nóng. Hai cặp đầu đo trên mẫu; màu khác thì pha thêm trắng.
const HOT = { "#00d4ff": [150, 248, 255], "#ffb347": [255, 244, 92] };

// Số tiền kiểu mẫu: +$1.07B, −$312M, +$848.5M.
const money = (v) => { const a = Math.abs(v), [n, u, d] = a >= 1e9 ? [a / 1e9, "B", 2] : a >= 1e6 ? [a / 1e6, "M", 1] : [a / 1e3, "K", 0]; return `${v < 0 ? "−" : "+"}$${n.toFixed(d)}${u}`; };

function tinter(pos, neg) {
  const hot = (c) => HOT[c] || rgb(c).map((x) => Math.round(x + (255 - x) * 0.55)), P = [rgb(pos), hot(pos)], N = [rgb(neg), hot(neg)];
  return (v, t, alpha) => { const [a, b] = v > 0 ? P : N, f = Math.max(0, (t - 0.6) / 0.4); return `rgba(${a.map((c, i) => Math.round(c + (b[i] - c) * f)).join(",")},${Math.min(1, alpha).toFixed(3)})`; };
}

// Khoảng cách px phổ biến giữa hai strike (trung vị). Lưới có thể lẫn strike lẻ như 584,78 cạnh 585, nên không lấy nhỏ nhất.
function rowGap(ks, y) {
  const d = ks.slice(1).map((k, i) => Math.abs(y(k) - y(ks[i]))).filter(isFinite).sort((a, b) => a - b);
  return d.length ? d[d.length >> 1] : 20;
}

// Nút "Ước lượng khối lượng": thay CR, PS, wall 2, 3 và flip bằng bản server tính thêm khối lượng 0DTE ước lượng (data.est).
// Lưới cũng đổi theo khi server có gửi (chỉ GEX). Mã nào server không có bản ước lượng thì giữ nguyên số thường.
const ESTS = new WeakMap();
export function withEst(data, on) {
  const e = data?.est;
  if (!on || !e?.walls?.length) return data;
  let got = ESTS.get(data);
  if (!got) {
    const w = e.walls.at(-1);
    got = { ...data, grid: e.grid?.length ? e.grid : data.grid, flips: e.flips, walls: e.walls, estOn: true, levels: { ...data.levels, call_walls: w[1], put_walls: w[2], flip: e.flips.at(-1)[1] } };
    ESTS.set(data, got);
  }
  return got;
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
// Lưới dùng để xếp hạng độ sáng ở khung 1 phút. Mẫu chỉ có số ở ô có khớp lệnh trong phút đó (49 đến 62% số ô), ô khác bằng 0 và không vào hạng.
// trtrade1 không cho biết ô nào có khớp lệnh, nên bỏ các strike xa giá, ít giao dịch: strike không chia hết 5 cách giá quá 40 điểm và strike chia hết 5
// quá 60 điểm khi giá là 670 (tính theo phần trăm giá). Chọn trên 6 phiên QQQ, chấm trên 5 phiên khác: ô đúng độ sáng từ 82,5% lên 86,8%; ngày 23/12 đọc
// từng ô trên mẫu, 24 strike quanh giá: GEX 62 → 76%, DEX 40 → 59%, VEX 61 → 79%, CHEX 47 → 62% (data/ours/heat-grid). Mã khác và khung khác chưa đo.
const FAR = [40 / 670, 60 / 670], TRADED = new WeakMap();
export function tradedGrid(data) {
  if (data.minutes !== 1 || !data.candles?.length) return data.grid;
  let got = TRADED.get(data.grid);
  if (!got) {
    got = data.grid.map((c, j) => { const s = data.candles[j]?.[4]; return s ? c.map((v, i) => (Math.abs(data.strikes[i] - s) > s * FAR[data.strikes[i] % 5 ? 0 : 1] ? 0 : v)) : c; });
    TRADED.set(data.grid, got);
  }
  return got;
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
// `cut` là Intensity của Dots: phần thêm riêng của tool, mẫu không có. Ẩn chấm nhỏ hơn `cut` lần ô lớn nhất của cùng cột; dưới 25% thì
// như mẫu. Ẩn sau bước chọn n strike, và hàng giữ cho cột sau vẫn tính trên các chấm trước khi ẩn, nên chấm chỉ mất đi, không thêm, không đổi bậc.
// Cách cũ cắt theo hạng trên cả lưới: chấm được chọn hầu như luôn có hạng cao, N = 5 ở 0,504 hay 0,684 không mất chấm nào (research.md mục 4).
export function dotsOf(grid, n, hold, cut = 0) {
  let held = new Set();
  return grid.map((c) => {
    const max = c.reduce((m, v) => Math.max(m, Math.abs(v || 0)), 0), pick = [];
    if (max) c.forEach((v, i) => { const a = Math.abs(v || 0); if (a >= DOT_MIN * max) pick.push([i, a * (hold && held.has(i) ? DOT_HOLD : 1), dotTier(a / max), a / max]); });
    pick.sort((p, q) => q[1] - p[1]).splice(n === "all" ? Infinity : +n);
    held = new Set(pick.map((p) => p[0]));
    return pick.filter((p) => cut <= DOT_MIN || p[3] >= cut).map(([i, , tier, share]) => ({ i, tier, share }));
  });
}
// Cỡ chấm, đo trên mẫu 25/12/2026 (specs/006-heat-dots-intensity/research.md): khi strike cách xa, chấm to theo khoảng cách, bậc 6 là 0,16 lần
// khoảng cách (110 px → 16-17, 214 → 33-34, 455 → 72-73), bậc 1 là một phần tư số đó (214 → 8, 455 → 18). Bốn bậc giữa là suy ra, nội suy theo
// mốc tỉ số của bậc. Khi strike sát nhau thì cỡ cũ lớn hơn và giữ nguyên.
const DOT_GAP = 0.16, DOT_GAP_TIER = [0.25, 0.571, 0.679, 0.786, 0.893, 1];
export const dotSize = (tier, barWidth, gap) => Math.max(dotOf(barWidth) * DOT_SIZE[tier - 1], DOT_GAP * gap * DOT_GAP_TIER[tier - 1]);
// Quầng sáng của chấm to: mẫu toả ra khoảng bằng bán kính (8 px quanh chấm 16 px, 15 px quanh chấm 33 px). Bóng mờ 0,9 bán kính, hiện dần khi chấm
// lớn hơn cỡ cũ và đủ khi gấp đôi, nên lúc strike sát nhau chấm vẫn như trước. Độ mờ và độ đậm bóng dò trên hai bộ số đo phần sáng ngoài lõi của mẫu
// (vệt bậc 6, khoảng cách 110 và 214 px): 0,9 và 0,4 cho ba điểm ảnh đầu 0,21 / 0,16 / 0,11 (mẫu 0,21 / 0,16 / 0,13) và 0,39 / 0,34 / 0,31 (mẫu 0,38 / 0,33 / 0,32).
const GLOW = 0.9, GLOW_ALPHA = 0.4;
const glowOf = (tier, barWidth, gap) => { const small = dotOf(barWidth) * DOT_SIZE[tier - 1]; return GLOW * Math.min(1, Math.max(0, (DOT_GAP * gap * DOT_GAP_TIER[tier - 1]) / small - 1)); };
// Chấm kèm bóng vẽ sẵn một lần cho mỗi (màu, bán kính, độ mờ, tỉ lệ điểm ảnh): chart vẽ lại mỗi lần rê chuột, bóng mờ tính cho từng chấm thì chậm.
const SPRITES = new Map();
function dotSprite(color, r0, blur0, dpr) {
  // Làm tròn tới 1/4 px để phóng to thu nhỏ trục giá không tạo ảnh mới liên tục.
  const r = Math.round(r0 * 4) / 4, blur = Math.round(blur0 * 4) / 4, key = `${color} ${r} ${blur} ${dpr}`;
  let s = SPRITES.get(key);
  if (s) return s;
  if (SPRITES.size > 400) SPRITES.clear();
  const pad = Math.ceil(r + blur * 2 + 1), cv = document.createElement("canvas"), g = cv.getContext("2d");
  cv.width = cv.height = Math.ceil(2 * pad * dpr);
  g.scale(dpr, dpr);
  // shadowBlur tính theo điểm ảnh của canvas, không theo phép scale ở trên.
  g.shadowColor = `rgba(${rgb(color).join(",")},${GLOW_ALPHA})`; g.shadowBlur = blur * dpr; g.fillStyle = color;
  g.beginPath(); g.arc(pad, pad, r, 0, Math.PI * 2); g.fill();
  s = { cv, pad };
  SPRITES.set(key, s);
  return s;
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
// Lõi của mức 1 và của mức 2, 3: đọc thẳng từ lệnh vẽ của mẫu 26/12/2026 (0,32 rồi 0,19; 0,17 rồi 0,10), gần số đo điểm ảnh trước đó (0,532 và 0,266).
const WALL_CORE = [0.51, 0.27], WALL_LIGHT = [[0.8, 0.008], [1.6, 0.005], [2.4, 0.004], [3.2, 0.003]];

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
    const picks = dotsOf(data.grid, S.n, S.hold, S.dotCut), xs = data.times.map((t) => view.xOf(t));
    // Cỡ và quầng sáng theo bậc chỉ phụ thuộc khoảng cách strike và bề rộng cột, tính một lần. Chấm có thể to hơn cột: mẫu cho chấm chồng nhau.
    const dpr = ctx.getTransform?.()?.a || 1, sprites = typeof document !== "undefined";
    const look = DOT_SIZE.map((_, k) => { const r = Math.max(0.7, dotSize(k + 1, view.barWidth, gap) / 2), b = glowOf(k + 1, view.barWidth, gap) * r; return { r, blur: b >= 0.5 ? b : 0 }; });
    picks.forEach((pick, j) => {
      if (xs[j] == null) return;
      for (const { i, tier } of pick) {
        const cy = y(data.strikes[i]), { r, blur } = look[tier - 1], color = data.grid[j][i] > 0 ? S.pos : S.neg;
        if (cy == null || cy < top - r - 2 * blur || cy > bottom + r + 2 * blur) continue;
        ctx.globalAlpha = DOT_ALPHA[tier - 1] * S.dotStrength;
        if (blur && sprites) { const { cv, pad } = dotSprite(color, r, blur, dpr); ctx.drawImage(cv, xs[j] - pad, cy - pad, 2 * pad, 2 * pad); continue; }
        ctx.fillStyle = color; ctx.beginPath(); ctx.arc(xs[j], cy, r, 0, Math.PI * 2); ctx.fill();
      }
    });
    ctx.globalAlpha = 1;
    const j = picks.length - 1, row = data.grid[j];
    if (!S.labels || j < 0) return [];
    return picks[j].map(({ i, share }) => ({ price: data.strikes[i], peak: share === 1, text: S.show === "peak" && share !== 1 ? `${Math.round(share * 100)}%` : money(row[i]), color: row[i] > 0 ? S.pos : S.neg, at: S.at, x: xs[j] }));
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
  const xs = data.times.map((t) => view.xOf(t)), cv = stripOf(tradedGrid(data), S, data.minutes), bar = lineOf(gap), W = xs.length;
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
    for (const [extra, a] of [[0, i ? WALL_CORE[1] : WALL_CORE[0] / 2], ...WALL_LIGHT]) { ctx.globalAlpha = i ? a : 2 * a; ctx.fillRect(from, cy - bar / 2 - extra, view.right - from, bar + 2 * extra); }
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
  const paths = [], path = (pts, color, dash, width, more) => {
    const at = pts.map(([t, p]) => { const x = view.xOf(t), yy = p == null ? null : y(p); return x == null || yy == null ? null : [x, yy]; });
    paths.push({ at, color, dash, width, ...more });
    return at.findLast(Boolean)?.[1] ?? null;
  };
  if (show("flip")) path(flipPath(data.flips), S.cFlip, [], 2, { under: 4.5 });
  if (show("gwap")) {
    // Không có GWAP thật thì vẽ đường ước lượng từ giá (gwaps_est), nét chấm thưa và luôn ghi "est.".
    const guess = data.gwaps.every((g) => g[1] == null) && data.gwaps_est?.some((g) => g[1] != null);
    const at = guess ? path(data.gwaps_est, S.cGwap, [2, 5], 1.4, { alpha: 0.75 }) : path(data.gwaps, S.cGwap, [6, 4], 1.4, { alpha: 0.75 });
    if (guess) { if (inside(at)) say(ctx, "GWAP est.", left + 4, at + 3, COLORS.dim, "left", 9 * (view.k || 1)); }
    else if (inside(at)) say(ctx, "GWAP", left + 4, at + 3, COLORS.dim, "left", 9 * (view.k || 1));
    // Bật GWAP mà nguồn không có số: ghi lý do ở góc dưới trái, không vẽ đường nào.
    else if (data.gwaps.length && data.gwaps.every((g) => g[1] == null)) say(ctx, `GWAP – ${reason(data, "GWAP")}`, left + 4, bottom - 6, COLORS.dim, "left", 9 * (view.k || 1));
  }
  ctx.restore();
  const out = levelsOf(data, on, S).map((l) => ({ ...l, value: convert(l.price), y: y(l.price), visible: inside(y(l.price)), digits }));
  out.dots = dots.map((d) => ({ ...d, y: y(d.price) }));
  out.paths = paths;
  return out;
}

// Tên nhãn flip theo greek của lưới, đọc trên mẫu 26/12/2026.
const FLIP_NAME = { gex: "GAMMA FLIP", dex: "DELTA FLIP", vex: "VANNA FLIP", chex: "CHARM FLIP" };
// Danh sách mức giá để chart chủ gắn nhãn. tag: có nhãn màu trên trục giá; wall 2 và 3 không có, như mẫu.
export function levelsOf(data, on = {}, style = HEAT) {
  const S = { ...HEAT, ...style }, L = data.levels, out = [], wall = [S.w1, S.w2, S.w3], est = data.estOn ? " est." : "";
  if (on.walls !== false) {
    L.call_walls.forEach((p, i) => wall[i] && out.push({ name: (i ? `CALL WALL ${i + 1}` : "CALL RESISTANCE") + est, price: p, color: S.cCall, main: !i, tag: !i }));
    L.put_walls.forEach((p, i) => wall[i] && out.push({ name: (i ? `PUT WALL ${i + 1}` : "PUT SUPPORT") + est, price: p, color: S.cPut, main: !i, tag: !i }));
  }
  if (on.flip !== false && S.flip && L.flip != null) out.push({ name: (FLIP_NAME[data.greek] || FLIP_NAME.gex) + est, price: L.flip, color: S.cFlip, main: true, tag: true, flip: true });
  return out;
}
