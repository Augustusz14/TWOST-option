// Cửa vào cho chart khác: gom ba indicator độc lập, mỗi cái một file trong indicators/, và hai lớp phụ (OI × IV, Expected range).
// Chart chỉ cần một indicator thì import thẳng file của nó.
export { COLORS, THEMES, inkOn, compact, ratioConvert, reason, drawLevels, fadeBar } from "./indicators/shared.js";
export { LAYERS, HEAT, withEst, ranksOf, tradedGrid, litOf, dotTier, dotsOf, dotSize, flipPath, cellAt, drawIndicator, levelsOf } from "./indicators/heat-tracker.js";
export { EXPO, greekMarks, expoLevels, drawExposure } from "./indicators/exposure.js";
export { EOD, eodLevels, drawEod } from "./indicators/eod-levels.js";
import { COLORS, num, clip, pitch, rule, say } from "./indicators/shared.js";

// Vùng 25% bên phải khung, nơi đặt Exposure và OI x IV.
const dockOf = (v, gap = 0) => { const w = Math.round((v.right - v.left) * 0.25), x1 = Math.max(v.left + w, v.right - 5 - gap); return { x0: x1 - w, x1, w }; };

// OI x IV: thanh call phía trên strike, put phía dưới, và đường IV màu trắng.
// bars: thanh OI call / put; iv: đường IV theo strike. OI × IV vẽ cả hai, Open interest chỉ thanh, Volatility skew chỉ đường.
// gap: chừa bên phải bấy nhiêu px cho thanh Exposure, để hai lớp đứng cạnh nhau thay vì đè lên nhau.
export function drawOi(ctx, d, view, { convert = (p) => p, bars = true, iv = true, gap = 0 } = {}) {
  const { x0, w } = dockOf(view, gap), y = (p) => view.yOf(convert(p)), rows = d.rows, max = Math.max(1, ...rows.flatMap((r) => [r[1], r[2]])), tall = Math.min(6, pitch(rows.map((r) => r[0]), y) * 0.3);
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

// Expected range: dải một phiên quanh giá mở cửa, rộng bằng expected move của kỳ gần nhất (server: vol.expected_move).
export function drawRange(ctx, m, view, t0, t1, { convert = (p) => p } = {}) {
  const a = view.xOf(t0), b = view.xOf(t1) ?? view.right, y = (p) => view.yOf(convert(p));
  if (a == null || m?.upper == null) return;
  const top = y(m.upper), bot = y(m.lower), mid = y(m.ref);
  clip(ctx, view);
  ctx.fillStyle = "rgba(232,236,244,.045)"; ctx.fillRect(a, top, b - a, bot - top);
  rule(ctx, a, b, top, "rgba(232,236,244,.45)", 1, [4, 4]); rule(ctx, a, b, bot, "rgba(232,236,244,.45)", 1, [4, 4]); rule(ctx, a, b, mid, "rgba(232,236,244,.25)", 1, [1, 3]);
  const k = view.k || 1;
  say(ctx, `+${num(m.move)}`, a + 4, top - 3, COLORS.dim, "left", 9 * k); say(ctx, `−${num(m.move)}`, a + 4, bot + 11 * k, COLORS.dim, "left", 9 * k);
  ctx.restore();
}
