// Indicator Exposure trên chart: thanh GEX, DEX, VEX, CHEX theo strike ở mép phải và các mức CR, PS, flip, wall. Số lấy từ /api/gex/exposure.
// Chỉ cần thêm shared.js; không phụ thuộc Heat Tracker hay EOD levels. (Trang Exposure đầy đủ là panel/exposure.js.)
import { LABEL_GAP, num, rgb, clip, pitch, rule, say } from "./shared.js";

// Exposure trên chart: Metric, Session (trống là mới nhất), Expiry, Width (px) 140 như hộp của mẫu.
// estVol: hỏi server số có cộng khối lượng ước lượng (est=1), mặc định tắt. levels: kẻ và ghi nhãn CR, PS, flip, wall ngang cả chart. Phần thêm riêng của tool, mặc định tắt: mẫu chỉ vạch các mức trong dải bên phải.
export const EXPO = { greek: "gex", session: "", exp: "all", width: 140, levels: false, estVol: false, pos: "#00d4ff", neg: "#ffb347", cFlip: "#a78bfa", cWall: "#7c6bc4", scale: true, status: true, from: "1m", to: "M" };

// Mức theo greek đang xem (server: greek_levels) và tên nhãn trục như mẫu:
// GEX: CALL RESISTANCE, PUT SUPPORT, GAMMA FLIP, GAMMA WALL; VEX: không có nhãn wall; CHEX: CHARM FLIP, CHARM WALL.
// DEX: DELTA FLIP, DELTA WALL (đã thấy trên trang Exposure của mẫu, đọc 21 và 23/12/2026).
const MARK = { gex: ["GAMMA FLIP", "GAMMA WALL"], dex: ["DELTA FLIP", "DELTA WALL"], vex: ["VANNA FLIP", "VANNA WALL"], chex: ["CHARM FLIP", "CHARM WALL"] };
export function greekMarks(d) {
  const L = d.levels, G = d.greek_levels || { call_resistance: L.call_resistance, put_support: L.put_support, flip: L.gamma_flip, wall: L.gamma_wall };
  const [flipName, wallName] = MARK[d.greek] || MARK.gex;
  return { cr: G.call_resistance ?? null, ps: G.put_support ?? null, flip: G.flip ?? null, wall: wallName ? G.wall ?? null : null, flipName, wallName };
}

// Trên chart, Charm của mẫu gọi CR là strike dương nhất, PS là strike âm nhất như mọi greek khác (Replay 17/12/2026 11:00: CR 640 xanh, PS 680 cam). Trang
// Exposure và EOD levels của mẫu thì ngược lại, và số server trả theo hai trang đó (greek_levels).
export function chartMarks(d) {
  const M = greekMarks(d);
  return d.greek === "chex" ? { ...M, cr: M.ps, ps: M.cr } : M;
}

// Chữ ở chú giải khi bật ước lượng khối lượng (mặc định tắt). Số đang hiện có phần ước lượng thì luôn ghi; bật mà không cộng thì nói vì sao.
export function expoEst(d, on) {
  if (d.estimated) return "· est. volume";
  if (!on) return "";
  if (!d.est) return "· est. volume: loading";
  return "· est. volume: " + (d.ticker !== "QQQ" ? "QQQ only" : d.greek !== "gex" ? "GEX only" : d.exp !== "all" && d.exp !== d.front ? "0DTE and All only" : "market hours only");
}

// Bốn mức của greek và kỳ hạn đang chọn. Tên ngắn kèm greek để không lẫn với nhãn của Heat Tracker và EOD levels;
// các mức cùng giá (hay gặp: wall trùng CR hoặc PS) gộp thành một nhãn.
export function expoLevels(d, style = EXPO) {
  const S = { ...EXPO, ...style }, M = chartMarks(d), at = new Map();
  if (!S.levels) return [];
  const dte = d.exp && d.exp !== "all" ? d.expiries?.find((e) => e.exp === d.exp)?.dte : null;
  for (const [name, price, color] of [["CR", M.cr, S.pos], ["PS", M.ps, S.neg], ["FLIP", M.flip, S.cFlip], ["WALL", M.wall, S.cWall]]) {
    if (price == null) continue;
    if (at.has(price)) at.get(price).names.push(name); else at.set(price, { names: [name], price, color });
  }
  const tail = ` · ${(d.greek || "gex").toUpperCase()}${dte == null ? "" : ` ${dte}DTE`}${d.estimated ? " est." : ""}`;
  return [...at.values()].map(({ names, price, color }) => ({ name: names.join(" + ") + tail, price, color, main: true, tag: true }));
}

// Bề rộng cột trên chart: tối thiểu 40 px, tối đa 40% bề ngang, trống hoặc 0 thì về mặc định, như mẫu.
export const dockWidth = (S, view) => Math.max(40, Math.min((view.right - (view.left || 0)) * 0.4, +S.width || EXPO.width));

// n cột gần giá nhất, cho trang Exposure và bảng cạnh chart: server gửi mọi strike cách giá tới 20%.
export function nearRows(d, n = 51) {
  const r = d.rows; let mid = 0;
  r.forEach((x, i) => { if (Math.abs(x[0] - d.spot) < Math.abs(r[mid][0] - d.spot)) mid = i; });
  const lo = Math.max(0, Math.min(mid - (n >> 1), r.length - n));
  return r.slice(lo, lo + n);
}

// Màu số peak ở chú giải: theo dấu của greek ròng tại strike đó. Strike nằm ngoài các cột đã gửi thì không tô.
export function peakColor(d, S) {
  const r = d.rows.find((x) => x[0] === d.peak);
  return r ? (r[1] + r[2] < 0 ? S.neg : S.pos) : null;
}

// Hàng strike nằm ngang con trỏ, cho chú thích: { strike, call, put } hoặc null. y: đổi giá sang điểm ảnh, at: tung độ con trỏ.
export function rowAt(d, y, at) {
  const gap = pitch(d.rows.map((r) => r[0]), y);
  let best = null, off = Math.max(4, gap / 2 + 1);
  for (const [k, call, put] of d.rows) { const yy = y(k), far = yy == null ? Infinity : Math.abs(yy - at); if (far < off) { off = far; best = { strike: k, call, put }; } }
  return best;
}

// Cột của một strike. Cột CR, PS, wall sáng hơn (màu nhân 1,45, độ đậm nhân 1,9) và có viền, góc ngoài bo 3 px, như mẫu.
// Phần tô để góc vuông: đầu cột chỉ còn đậm 4% nên góc bo không nhìn ra.
function bar(ctx, x, y, len, tall, color, edge) {
  const g = ctx.createLinearGradient(x, 0, x + len, 0), c = edge ? rgb(color).map((v) => Math.min(255, Math.round(v * 1.45))) : rgb(color), top = y - tall / 2, end = x + len, s = Math.sign(len);
  for (const [o, a] of [[0, 0.95], [0.3, 0.55], [0.65, 0.22], [1, 0.04]]) g.addColorStop(o, `rgba(${c},${Math.min(1, edge ? a * 1.9 : a)})`);
  ctx.fillStyle = g;
  ctx.fillRect(Math.min(x, end), top, Math.abs(len), tall);
  if (!edge) return;
  const r = Math.min(3, Math.abs(len) / 2, tall / 2), low = top + tall;
  ctx.beginPath(); ctx.moveTo(x, top); ctx.lineTo(end - s * r, top); ctx.arcTo(end, top, end, top + r, r); ctx.lineTo(end, low - r); ctx.arcTo(end, low, end - s * r, low, r); ctx.lineTo(x, low); ctx.closePath();
  ctx.globalAlpha = 0.85; ctx.strokeStyle = edge; ctx.lineWidth = 1.2; ctx.stroke(); ctx.globalAlpha = 1;
}

// Exposure: d là kết quả /api/gex/exposure. Trả các mức cho trục giá và cho nhóm ▲▼ của mức ngoài khung; tắt `levels` thì trả CR, PS, flip không tên (chỉ nhãn trục).
// Số đo đọc từ lệnh vẽ của mẫu (26/12/2026, Replay 17/12 lúc 11:00, 12 mức phóng trục giá, 9 bề rộng). X là mép phải, W là Width:
// nền SPOT từ X−W−2 tới X−2, cao một bước strike (ít nhất 3 px); vạch từ X−W+2 tới X−10; trục cột ở X−W/2−2; cột dài 2 tới W/2−10 px, cao bước strike trừ 5 (2 tới 18 px).
// Cột dài nhất là của các strike đang thấy (tính cả một bước strike ngoài mép), nên kéo hay phóng trục giá thì cột dài ngắn theo.
// Vạch nét đứt 5-4 đậm 0,75: CR chỉ ở nửa dương, PS ở nửa âm, flip và wall cả dải. W dưới 40 thì vẽ 40, quá 40% bề ngang khung thì dừng ở đó, 0 thì 140.
// part: "bars" chỉ vẽ dải thanh (mẫu vẽ dưới nến), "labels" chỉ vẽ phần Levels của tool, bỏ trống thì vẽ cả hai. spot: giá cho vạch SPOT, bỏ trống thì
// lấy giá của ảnh; Replay của mẫu giữ nguyên thanh, chỉ vạch SPOT chạy theo giá (đọc 26/12/2026).
// Nhãn mức trong khung nằm ở mép trái, vì mép phải đã có nhãn Heat Tracker và EOD. avoid: khung chú giải góc trên trái { right, bottom }, nhãn ngang hàng thì lùi qua phải.
export function drawExposure(ctx, d, view, { convert = (p) => p, style = EXPO, digits = 2, avoid = null, part = "", spot = d.spot } = {}) {
  const S = { ...EXPO, ...style }, X = view.right, w = dockWidth(S, view), x0 = X - w + 2, x1 = X - 10, ax = X - w / 2 - 2, y = (p) => view.yOf(convert(p)), M = chartMarks(d);
  clip(ctx, view);
  if (part !== "labels") band();
  function band() {
    const gap = pitch(d.rows.map((r) => r[0]), y), tall = Math.max(2, Math.min(18, gap - 5)), ys = y(spot);
    if (ys != null) {
      const deep = Math.max(3, gap);
      ctx.fillStyle = "rgba(232,236,244,.07)"; ctx.fillRect(X - w - 2, ys - deep / 2, w, deep);
      ctx.globalAlpha = 0.9; rule(ctx, x0, x1, ys, "#ffffff", 1.2, [2, 4]); ctx.globalAlpha = 1;
    }
    ctx.beginPath(); ctx.setLineDash([1, 3]); ctx.strokeStyle = "rgba(232,236,244,.18)"; ctx.lineWidth = 1; ctx.moveTo(ax, view.top + 4); ctx.lineTo(ax, view.bottom - 4); ctx.stroke(); ctx.setLineDash([]);
    const near = d.rows.map(([k, c, p]) => [k, c + p, y(k)]).filter(([, v, yy]) => v && yy != null && yy > view.top - gap && yy < view.bottom + gap), max = Math.max(1, ...near.map(([, v]) => Math.abs(v)));
    for (const [k, v, yy] of near) bar(ctx, ax, yy, Math.sign(v) * Math.max(2, (Math.abs(v) / max) * (w / 2 - 10)), tall, v > 0 ? S.pos : S.neg, k === M.wall ? S.cWall : k === M.cr ? S.pos : k === M.ps ? S.neg : null);
    ctx.globalAlpha = 0.75;
    for (const [p, a, b, color] of [[M.cr, ax, x1, S.pos], [M.ps, x0, ax, S.neg], [M.flip, x0, x1, S.cFlip], [M.wall, x0, x1, S.cWall]]) if (p != null && y(p) != null) rule(ctx, a, b, y(p), color, 1, [5, 4]);
    ctx.globalAlpha = 1;
  }
  const levels = expoLevels(d, S).map((l) => { const yy = y(l.price); return { ...l, value: convert(l.price), y: yy, visible: yy != null && yy >= view.top && yy <= view.bottom, digits }; });
  const seen = part === "bars" ? [] : levels.filter((l) => l.visible).sort((a, b) => a.y - b.y);
  ctx.globalAlpha = 0.6;
  for (const l of seen) rule(ctx, view.left, x0, l.y, l.color, 1, [7, 5]);
  let last = -Infinity;
  for (const l of seen) {
    last = Math.max(l.y - 4, last + LABEL_GAP * (view.k || 1));
    say(ctx, `${l.name} ${num(l.value)}`, avoid && last - 10 < avoid.bottom ? avoid.right + 8 : view.left + 6, last, l.color, "left", 9.5 * (view.k || 1));
  }
  ctx.restore();
  if (S.levels) return levels;
  // Hai ô giá chồng nhau thì mẫu giữ ô nằm cao hơn, không theo tên mức (CHEX 17/12: flip 650.75 còn, CR 640 mất), nên trả từ giá cao xuống thấp.
  return [[M.cr, S.pos], [M.flip, S.cFlip], [M.ps, S.neg]].filter(([p]) => p != null).sort((a, b) => b[0] - a[0]).map(([p, color]) => ({ price: p, value: convert(p), color, tag: true }));
}
