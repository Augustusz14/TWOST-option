// Phần dùng chung của ba indicator Heat Tracker, Exposure, EOD levels: màu, chữ, nét kẻ, nhãn mức ở mép phải.
// File này không import indicator nào.
// Không phụ thuộc thư viện chart nào: chart chủ chỉ cần đưa hai hàm đổi toạ độ trong `view`.
//   view = { xOf(epochGiay) -> px | null, yOf(gia) -> px | null, left, right, top, bottom, barWidth }

export const COLORS = { pos: "#00d4ff", neg: "#ffb347", flip: "#a78bfa", wall: "#7c6bc4", gwap: "#e8ecf4", ink: "#e8ecf4", dim: "#8a93a6", bg: "#0a0b0f", red: "#ff6b6b", orange: "#ff9f43", green: "#4cd07d" };

// Bộ màu: tên, dương, âm, flip. Cả năm bộ đọc trên hộp cài đặt và trên ô của mẫu (24/12/2026). Call walls theo màu dương, Put walls theo màu âm.
export const THEMES = {
  theme: ["Dashboard theme (Settings)", "#00d4ff", "#ffb347", "#a78bfa"],
  cyan: ["Cyan / amber", "#00d4ff", "#ffb347", "#a78bfa"],
  gr: ["Green / red", "#00ff9c", "#ff4d6d", "#6ec8ff"],
  gv: ["Green / violet", "#3ecf3e", "#5f2fd8", "#ffb84d"],
  candle: ["The chart's candle colours", "#26a69a", "#ef5350", "#a78bfa"],
};

const MONO = '"Fragment Mono",ui-monospace,monospace';

export const num = (v) => String(Math.round(v * 100) / 100);

export const rgb = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));

// Chữ trên nền màu: trắng nếu nền tối, đen nếu nền sáng.
// Độ sáng tương đối theo sRGB; ngưỡng 0,5 cho chữ đen trên cyan và amber, chữ trắng trên cam, xanh lá, xanh dương, tím như mẫu.
export const inkOn = (c) => { const [r, g, b] = rgb(c).map((x) => { x /= 255; return x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.5 ? "#0a0d12" : "#fff"; };

export function compact(v) {
  const a = Math.abs(v), s = v < 0 ? "−" : "+", [n, u] = a >= 1e9 ? [a / 1e9, "B"] : a >= 1e6 ? [a / 1e6, "M"] : a >= 1e3 ? [a / 1e3, "K"] : [a, ""];
  return s + (n >= 100 ? Math.round(n) : n.toFixed(n >= 10 ? 1 : 2)) + u;
}

// Quy đổi mức giá ETF sang hợp đồng tương lai theo tỉ lệ hiện tại (ví dụ QQQ -> NQ).
export const ratioConvert = (etfSpot, futureSpot) => (p) => p * (futureSpot / etfSpot);

export function clip(ctx, v) { ctx.save(); ctx.beginPath(); ctx.rect(v.left, v.top, v.right - v.left, v.bottom - v.top); ctx.clip(); }

// Khoảng cách px giữa hai strike kề nhau, để giới hạn bề dày thanh khi thu nhỏ.
export function pitch(ks, y) {
  let m = Infinity;
  for (let i = 1; i < ks.length; i++) { const a = y(ks[i - 1]), b = y(ks[i]); if (a != null && b != null) m = Math.min(m, Math.abs(a - b)); }
  return isFinite(m) ? m : 20;
}

export function rule(ctx, x0, x1, y, color, w = 1, dash = []) { ctx.beginPath(); ctx.setLineDash(dash); ctx.strokeStyle = color; ctx.lineWidth = w; ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke(); ctx.setLineDash([]); }

export function say(ctx, s, x, y, color, align = "right", size = 9.5, alpha = 1) {
  ctx.font = `${size}px ${MONO}`; ctx.textAlign = align; ctx.textBaseline = "alphabetic"; ctx.globalAlpha = alpha;
  ctx.strokeStyle = COLORS.bg; ctx.lineWidth = 3; ctx.lineJoin = "round"; ctx.strokeText(s, x, y); ctx.fillStyle = color; ctx.fillText(s, x, y); ctx.globalAlpha = 1;
}

// Lý do một phần để trống: đoạn trong source_note của server có nhắc tới phần đó, không có thì cả câu.
export function reason(d, word) {
  const s = d?.source_note || "";
  return s.split("; ").find((x) => x.includes(word)) || s || "the source has no number for this";
}

export const LABEL_GAP = 11;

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

// Nhãn các mức ở mép phải; mức ngoài khung gom về mép trên (▲) hoặc dưới (▼).
// Nhãn Dots như mẫu: luôn kèm strike ("677 +$1.07B", ô lớn nhất cột thì "Peak 678 +$1.94B"). Mép phải và mép trái nằm trên
// đường của strike 6 px, cao hơn nhãn mức 2 px (đo mép phải, ảnh 1m phóng to 22/12; mép trái suy ra); nến cuối thì nằm giữa hàng, ngay bên phải nến, hết chỗ thì dồn về mép phải. Nhãn mức vẽ sau, đè lên nhãn Dots.
export function drawLevels(ctx, levels, view) {
  const { left, right, top, bottom } = view, X = right - 6, inside = (v) => v != null && v >= top && v <= bottom;
  drawPaths(ctx, levels.paths, view);
  ctx.save();
  for (const d of levels.dots || []) {
    const up = d.y < top, off = !inside(d.y), s = `${off ? (up ? "▲ " : "▼ ") : ""}${d.peak ? "Peak " : ""}${num(d.price)} ${d.text}`;
    if (d.y == null || (off && !d.peak)) continue;
    // Ô lớn nhất cột nằm ngoài khung thì vẫn ghi, ghim ở mép (đọc trên mẫu, Replay 23/12: chân chữ cách mép trên 12 px, mép dưới 5 px); hàng khác thì bỏ.
    const yy = off ? (up ? top + 12 : bottom - 5) : d.y - 6, a = d.peak ? (off ? 0.95 : 1) : 0.85;
    if (d.at === "left") say(ctx, s, left + 6, yy, d.color, "left", 9.5, a);
    else if (off || d.at === "right" || d.x == null) say(ctx, s, X, yy, d.color, "right", 9.5, a);
    else {
      const x = d.x + view.barWidth / 2 + 6.5, room = s.length * 5.9 <= X - x;
      say(ctx, s, room ? x : X, d.y + 3, d.color, room ? "left" : "right", 9.5, a);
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
  for (const l of levels.filter((v) => v.visible).sort((a, b) => a.y - b.y)) { last = Math.max(l.y - 4, last + LABEL_GAP); say(ctx, text(l), X, last, l.color, "right", 9.5, l.main ? 0.95 : 0.8); } // độ đậm đọc trên mẫu, Replay 23/12 15:59
  ctx.restore();
}

export function fadeBar(ctx, x, y, len, height, color, stroke, bright) {
  const g = ctx.createLinearGradient(x, 0, x + len, 0);
  for (const [o, a] of [[0, 0.95], [0.3, bright ? 0.85 : 0.55], [0.65, bright ? 0.5 : 0.22], [1, 0.04]]) g.addColorStop(o, color + Math.round(a * 255).toString(16).padStart(2, "0"));
  ctx.fillStyle = g;
  ctx.fillRect(Math.min(x, x + len), y - height / 2, Math.abs(len), height);
  if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 1.1; ctx.strokeRect(Math.min(x, x + len), y - height / 2, Math.abs(len), height); }
}
