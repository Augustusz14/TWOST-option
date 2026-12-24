// Indicator EOD levels: các mức chốt lúc đóng cửa phiên trước, kẻ ngang chart. Số lấy từ /api/gex/eod.
// Chỉ cần thêm shared.js; không phụ thuộc Heat Tracker hay Exposure.
import { COLORS, LABEL_GAP, clip, rule } from "./shared.js";

// EOD levels: tên mục và ba số Most lines 20, Box height 0,04% đọc trong hộp của mẫu (docs/heat-tracker-cai-dat.md mục 7). Công tắc nào bật sẵn, màu,
// và độ đậm của hộp là tự chọn, chưa đối chiếu. Nhãn trục giá tắt sẵn vì trục đã có nhãn của Heat Tracker và Exposure.
export const EOD = { greek: "gex", most: 20, boxH: 0.04, zero: true, ranks: true, lines: true, boxes: true, cCall: COLORS.orange, cPut: COLORS.green, cFlip: COLORS.flip, cWall: COLORS.red, cRank: COLORS.dim, scale: false, status: true, from: "1m", to: "M" };

// EOD levels: e là kết quả /api/gex/eod (các mức lúc đóng cửa phiên trước). Mức có tên đứng trước, strike xếp hạng (Γ-1 lớn nhất) lấp phần còn lại
// tới `most` đường; hai mức cùng giá dùng chung một đường.
const EOD_MARK = { gex: ["GF", "GW", "Γ"], dex: ["DF", "DW", "Δ"], vex: ["VF", "VW", "V"], chex: ["CF", "CW", "C"] };
export function eodLevels(e, style = EOD) {
  const S = { ...EOD, ...style }, [flip, wall, rank] = EOD_MARK[e.greek] || EOD_MARK.gex, out = [], at = new Set();
  const add = (price, name, color, plain = false) => {
    if (price == null || (!at.has(price) && at.size >= S.most)) return;
    at.add(price); out.push({ price, name, color, plain });
  };
  const four = (m, tail) => { add(m.call_resistance, "CR" + tail, S.cCall); add(m.put_support, "PS" + tail, S.cPut); add(m.gamma_flip, flip + tail, S.cFlip); add(m.gamma_wall, wall + tail, S.cWall); };
  four(e, "");
  if (S.zero && e.zero) four(e.zero, " · 0DTE");
  const named = new Set(at);
  if (S.ranks) (e.ranks || []).forEach((k, i) => !named.has(k) && add(k, `${rank}-${i + 1}${e.lack ? " · 0DTE" : ""}`, S.cRank, true)); // nguồn chỉ có 0DTE (GLD) thì hạng cũng là của 0DTE
  return out;
}
// Kẻ hết chiều ngang; hộp cao `boxH` % giá, tâm ở mức. Mức trùng giá xếp nhãn cạnh nhau. Trả các mức có tên trong khung cho trục giá.
// part: "lines" chỉ vẽ hộp và đường (dưới nến), "labels" chỉ vẽ nhãn (trên các lớp khác), bỏ trống thì vẽ cả hai.
// busy: { y } của các mức mà drawLevels sẽ ghi nhãn ở mép phải, kể cả mức ngoài khung (gom ở mép ▲▼). Nhãn EOD nào đụng thì nhích lên hoặc xuống,
// hết chỗ mới lùi trái; hai nhãn EOD đụng nhau thì xếp cạnh nhau. Nhãn hạng sát một nhãn EOD đã có thì bỏ, đường vẫn vẽ.
export function drawEod(ctx, e, view, { convert = (p) => p, busy = [], style = EOD, part = "" } = {}) {
  const S = { ...EOD, ...style }, said = [], tags = [];
  const over = busy.filter((b) => b.y < view.top), under = busy.filter((b) => b.y > view.bottom);
  const taken = [...busy.filter((b) => b.y >= view.top && b.y <= view.bottom).map((b) => b.y), ...over.map((_, i) => view.top + 14 + i * LABEL_GAP), ...under.map((_, i) => view.bottom - i * LABEL_GAP)];
  const hit = (c) => taken.some((y) => c + 7 > y - 14 && c - 7 < y - 2);
  clip(ctx, view);
  const seen = eodLevels(e, S).map((l) => ({ ...l, y: view.yOf(convert(l.price)) })).filter((l) => l.y != null && l.y >= view.top && l.y <= view.bottom);
  // Hộp và đường vẽ trước hết thảy, để không đè lên nhãn. Vẽ ngược thứ tự: mức có tên nằm trên strike xếp hạng.
  if (part !== "labels") for (const l of [...seen].reverse()) {
    if (S.boxes) {
      const h = Math.max(3, Math.abs(view.yOf(convert(l.price * (1 - S.boxH / 200))) - view.yOf(convert(l.price * (1 + S.boxH / 200)))));
      ctx.globalAlpha = l.plain ? 0.08 : 0.18; ctx.fillStyle = l.color; ctx.fillRect(view.left, l.y - h / 2, view.right - view.left, h);
    }
    if (S.lines) { ctx.globalAlpha = l.plain ? 0.4 : 0.85; rule(ctx, view.left, view.right, l.y, l.color, 1); }
  }
  ctx.globalAlpha = 1;
  if (part !== "lines") for (const l of seen) {
    const { y } = l;
    const at = [0, 6, 9, 13, -6, -10, -14].map((d) => y + d).find((c) => !hit(c)), c = at ?? y, row = said.filter((q) => Math.abs(q.c - c) < 14);
    if (l.plain && row.length) continue;
    const x = Math.min(view.right - (at == null ? 112 : 5), ...row.map((q) => q.x - 5));
    ctx.font = '500 10.5px "Hanken Grotesk",system-ui,sans-serif';
    const w = ctx.measureText(l.name).width + 8;
    ctx.fillStyle = COLORS.bg; ctx.fillRect(x - w, c - 7, w, 14);
    ctx.fillStyle = l.color; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillText(l.name, x - w + 4, c + 0.5);
    if (!l.plain && !tags.some((t) => t.price === l.price)) tags.push({ price: l.price, value: convert(l.price), color: l.color, tag: true });
    said.push({ c, x: x - w });
  }
  ctx.restore();
  return tags;
}
