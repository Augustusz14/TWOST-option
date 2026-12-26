// Indicator EOD levels: các mức chốt ở lần đóng cửa gần nhất, kẻ ngang chart. Số lấy từ /api/gex/eod.
// Chỉ cần thêm shared.js; không phụ thuộc Heat Tracker hay Exposure.
import { COLORS, clip, rule } from "./shared.js";

// EOD levels: mục, số và công tắc bật sẵn đọc trong hộp của mẫu ngày 22/12/2026 (Boxes tắt, hai nhãn Output values bật); màu đo trên ô màu của hộp đó.
export const EOD = { greek: "gex", most: 20, boxH: 0.04, zero: true, ranks: true, lines: true, boxes: false, cCall: COLORS.orange, cPut: COLORS.green, cFlip: "#3f8cff", cWall: COLORS.red, cRank: "#7f8ba3", scale: true, status: true, from: "1m", to: "M" };

// EOD levels: e là kết quả /api/gex/eod. Mức có tên đứng trước, strike xếp hạng (Γ-1 lớn nhất, server đã bỏ CR và PS mọi kỳ) lấp phần còn lại
// tới `most` đường; hai mức cùng giá dùng chung một đường. Đọc trên chart mẫu 25/12/2026: mức cùng loại của mọi kỳ và của 0DTE trùng giá thì một nhãn
// "CR · 0DTE"; mức chỉ của 0DTE ghi "PS 0DTE", đường nét đứt 5-4; strike vừa là mức 0DTE vừa có hạng thì đủ cả hai nhãn (660: "PS 0DTE" và "Γ-3").
// Nhãn flip đọc trên mẫu là "EOD Flip" (QQQ, Replay 23/12). Chữ viết tắt của wall và hạng ở DEX, VEX, CHEX là suy ra, chưa thấy trên mẫu.
const EOD_MARK = { gex: ["EOD Flip", "GW", "Γ"], dex: ["EOD Flip", "DW", "Δ"], vex: ["EOD Flip", "VW", "V"], chex: ["EOD Flip", "CW", "C"] };
export function eodLevels(e, style = EOD) {
  const S = { ...EOD, ...style }, [flip, wall, rank] = EOD_MARK[e.greek] || EOD_MARK.gex, out = [], at = new Set();
  const add = (price, name, color, plain = false, dash = false) => {
    if (price == null || (!at.has(price) && at.size >= S.most)) return;
    at.add(price); out.push({ price, name, color, plain, dash });
  };
  const zero = S.zero && e.zero ? e.zero : {}, kinds = [["call_resistance", "CR", S.cCall], ["put_support", "PS", S.cPut], ["gamma_flip", flip, S.cFlip], ["gamma_wall", wall, S.cWall]];
  for (const [k, name, color] of kinds) add(e[k], e[k] === zero[k] ? name + " · 0DTE" : name, color);
  for (const [k, name, color] of kinds) if (e[k] !== zero[k]) add(zero[k], name + " 0DTE", color, false, true);
  if (S.ranks) (e.ranks || []).forEach((k, i) => add(k, `${rank}-${i + 1}${e.lack ? " 0DTE" : ""}`, S.cRank, true)); // nguồn chỉ có 0DTE (GLD) thì hạng cũng là của 0DTE
  return out;
}
// Kẻ hết chiều ngang; hộp cao `boxH` % giá, tâm ở mức. Trả các mức có tên trong khung cho trục giá.
// part: "lines" chỉ vẽ hộp và đường (dưới nến), "labels" chỉ vẽ nhãn (trên mọi lớp khác), bỏ trống thì vẽ cả hai.
// Đo trên ảnh mẫu 21/12, tỉ lệ 1:1: đường 1 px, đậm đủ màu; nhãn chữ 11 px trong ô nền tối cao 16, đệm 5, mép phải cách trục giá 7 px. Nhãn đụng nhau
// thì lùi trái, cách 4 px, mức đứng trước ở ngoài cùng bên phải; không né nhãn Heat Tracker mà đè lên. Đường vẽ sau nằm trên: trùng giá thì thấy màu wall.
// Độ đậm của hộp là tự chọn: chưa thấy mẫu bật Boxes.
export function drawEod(ctx, e, view, { convert = (p) => p, style = EOD, part = "" } = {}) {
  const S = { ...EOD, ...style }, said = [], tags = [];
  if (!S.zero && !S.ranks && !S.lines && !S.boxes) return tags; // mẫu bấm None thì mất cả nhãn và ô giá, dù CR, PS mọi kỳ không thuộc nút nào (đọc 26/12/2026)
  clip(ctx, view);
  const seen = eodLevels(e, S).map((l) => ({ ...l, y: view.yOf(convert(l.price)) })).filter((l) => l.y != null && l.y >= view.top && l.y <= view.bottom);
  // Hộp và đường vẽ trước hết thảy, để không đè lên nhãn. Vẽ đúng thứ tự: ở 660 nói trên, mẫu cho đường xám liền của hạng nằm trên nét đứt của PS 0DTE.
  if (part !== "labels") for (const l of seen) {
    if (S.boxes) {
      const h = Math.max(3, Math.abs(view.yOf(convert(l.price * (1 - S.boxH / 200))) - view.yOf(convert(l.price * (1 + S.boxH / 200)))));
      ctx.globalAlpha = l.plain ? 0.08 : 0.18; ctx.fillStyle = l.color; ctx.fillRect(view.left, l.y - h / 2, view.right - view.left, h); ctx.globalAlpha = 1;
    }
    if (S.lines) rule(ctx, view.left, view.right, Math.round(l.y - 0.5) + 0.5, l.color, 1, l.dash ? [5, 4] : []);
  }
  if (part !== "lines") for (const l of seen) {
    const k = view.k || 1, tall = 16 * k; // cỡ 1: chữ 11 px, ô cao 16 như mẫu
    ctx.font = `500 ${11 * k}px "Hanken Grotesk",system-ui,sans-serif`;
    const w = ctx.measureText(l.name).width + 10, y = Math.round(l.y - 0.5) + 0.5;
    let x = view.right - 7;
    for (const q of said.filter((q) => Math.abs(q.y - y) < tall).sort((a, b) => b.x - a.x)) if (x - w < q.x + q.w + 4 && x > q.x - 4) x = q.x - 4;
    ctx.fillStyle = COLORS.bg; ctx.fillRect(x - w, y - tall / 2, w, tall);
    ctx.fillStyle = l.color; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillText(l.name, x - w + 5, y);
    if (!l.plain && !tags.some((t) => t.price === l.price)) tags.push({ price: l.price, value: convert(l.price), color: l.color, tag: true });
    said.push({ y, x: x - w, w });
  }
  ctx.restore();
  return tags;
}
