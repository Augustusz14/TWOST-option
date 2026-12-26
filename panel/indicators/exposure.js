// Indicator Exposure trên chart: thanh GEX, DEX, VEX, CHEX theo strike ở mép phải và các mức CR, PS, flip, wall. Số lấy từ /api/gex/exposure.
// Chỉ cần thêm shared.js; không phụ thuộc Heat Tracker hay EOD levels. (Trang Exposure đầy đủ là panel/exposure.js.)
import { LABEL_GAP, num, clip, pitch, rule, say, fadeBar } from "./shared.js";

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
  const S = { ...EXPO, ...style }, M = greekMarks(d), at = new Map();
  if (!S.levels) return [];
  const dte = d.exp && d.exp !== "all" ? d.expiries?.find((e) => e.exp === d.exp)?.dte : null;
  for (const [name, price, color] of [["CR", M.cr, S.pos], ["PS", M.ps, S.neg], ["FLIP", M.flip, S.cFlip], ["WALL", M.wall, S.cWall]]) {
    if (price == null) continue;
    if (at.has(price)) at.get(price).names.push(name); else at.set(price, { names: [name], price, color });
  }
  const tail = ` · ${(d.greek || "gex").toUpperCase()}${dte == null ? "" : ` ${dte}DTE`}${d.estimated ? " est." : ""}`;
  return [...at.values()].map(({ names, price, color }) => ({ name: names.join(" + ") + tail, price, color, main: true, tag: true }));
}

// Hàng strike nằm ngang con trỏ, cho chú thích: { strike, call, put } hoặc null. y: đổi giá sang điểm ảnh, at: tung độ con trỏ.
export function rowAt(d, y, at) {
  const gap = pitch(d.rows.map((r) => r[0]), y);
  let best = null, off = Math.max(4, gap / 2 + 1);
  for (const [k, call, put] of d.rows) { const yy = y(k), far = yy == null ? Infinity : Math.abs(yy - at); if (far < off) { off = far; best = { strike: k, call, put }; } }
  return best;
}

// Exposure: d là kết quả /api/gex/exposure. Trả các mức cho trục giá và cho nhóm ▲▼ của mức ngoài khung; tắt `levels` thì trả CR, PS, flip không tên (chỉ nhãn trục).
// Số đo trên mẫu (indicator Exposure, Replay 23/12, Width 140, một cỡ màn hình): dải từ mép phải trừ 138 tới trừ 10, trục cột ở trừ 72, cột dài 2 đến 60 px;
// vạch nét đứt 5-4, CR chỉ ở nửa dương, PS ở nửa âm, flip và wall cả dải. Width khác 140 thì co giãn theo cùng tỉ lệ, chưa đo.
// part: "bars" chỉ vẽ dải thanh (mẫu vẽ dưới nến), "labels" chỉ vẽ phần Levels của tool, bỏ trống thì vẽ cả hai. spot: giá cho vạch SPOT, bỏ trống thì
// lấy giá của ảnh; Replay của mẫu giữ nguyên thanh, chỉ vạch SPOT chạy theo giá (đọc 26/12/2026).
// Nhãn mức trong khung nằm ở mép trái, vì mép phải đã có nhãn Heat Tracker và EOD. avoid: khung chú giải góc trên trái { right, bottom }, nhãn ngang hàng thì lùi qua phải.
export function drawExposure(ctx, d, view, { convert = (p) => p, style = EXPO, digits = 2, avoid = null, part = "", spot = d.spot } = {}) {
  const S = { ...EXPO, ...style }, w = Math.max(40, Math.min(view.right - view.left - 10, +S.width || EXPO.width)), x0 = view.right - w + 2, x1 = view.right - 10, ax = view.right - w / 2 - 2, long = w / 2 - 10, y = (p) => view.yOf(convert(p)), max = Math.max(1, ...d.rows.map((r) => Math.abs(r[1] + r[2])));
  const gap = pitch(d.rows.map((r) => r[0]), y), tall = Math.min(18, gap * 0.6), M = greekMarks(d);
  clip(ctx, view);
  if (part !== "labels") band();
  function band() {
  const ys = y(spot);
  if (ys != null) { ctx.fillStyle = "rgba(232,236,244,.06)"; ctx.fillRect(x0, ys - gap / 3, x1 - x0, (gap / 3) * 2); rule(ctx, x0, x1, ys, "#e8ecf4", 1.4, [2, 4]); }
  ctx.beginPath(); ctx.setLineDash([1, 3]); ctx.strokeStyle = "rgba(232,236,244,.3)"; ctx.lineWidth = 1; ctx.moveTo(ax, view.top); ctx.lineTo(ax, view.bottom); ctx.stroke(); ctx.setLineDash([]);
  for (const [k, c, p] of d.rows) {
    const v = c + p, yy = y(k);
    if (yy == null || !v) continue;
    const wall = k === M.wall ? S.cWall : k === M.cr ? S.pos : k === M.ps ? S.neg : null;
    fadeBar(ctx, ax, yy, Math.sign(v) * Math.max(2, (Math.abs(v) / max) * long), tall, v > 0 ? S.pos : S.neg, wall, !!wall);
  }
  for (const [p, a, b, color] of [[M.wall, x0, x1, S.cWall], [M.cr, ax, x1, S.pos], [M.ps, x0, ax, S.neg], [M.flip, x0, x1, S.cFlip]]) if (p != null && y(p) != null) rule(ctx, a, b, y(p), color, 1, [5, 4]);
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
  return [[M.cr, S.pos], [M.flip, S.cFlip], [M.ps, S.neg]].filter(([p]) => p != null).map(([p, color]) => ({ price: p, value: convert(p), color, tag: true }));
}
