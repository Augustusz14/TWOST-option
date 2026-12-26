// Phép tính của Replay, không đụng giao diện: chọn phiên, và cắt số tới giờ đang xem để không khung nào lộ số của tương lai (specs/008-replay-nhu-mau).
// Giờ là giây epoch. Ngày là chữ YYYY-MM-DD nên so bằng < và > được.

// 09:31 tính từ 09:00, giây: lúc mẫu đổi Exposure từ bảng cuối phiên trước sang bảng đầu phiên (đo 09 tới 23/12/2026), rồi giữ tới hết phiên.
export const TURN = 31 * 60;

// Phiên mở được cho ngày người dùng chọn: đúng ngày đó, hoặc phiên kế khi là ngày nghỉ (mẫu: chọn 26/11/2026 ra 27/11). Ngoài khoảng nguồn có thì null.
export const pickDay = (days, d) => (days.includes(d) ? d : days.length && d > days[0] && d < days.at(-1) ? days.find((x) => x > d) : null);

export const priorDay = (days, d) => days[days.indexOf(d) - 1] ?? null;

// Phần địa chỉ chọn bảng Exposure trong Replay; null khi không có phiên trước để lấy OI. since: số giây từ 09:00 của giờ đang xem.
export function expoPart(days, d, since) {
  const p = priorDay(days, d);
  return p && (since < TURN ? `&session=${p}` : `&session=${d}&replay=1`);
}

// Ảnh chụp d đã có ở giờ t chưa. t null: không Replay.
export const known = (d, t) => t == null || !d?.option_time || Date.parse(d.option_time) / 1000 <= t;

// Flip và GWAP của lưới gamma ở giờ t: cột cuối cùng đã chạy xong. at: giờ cột đó xong; null khi chưa cột nào xong.
export function gammaAt(d, t) {
  const step = d.minutes * 60, n = d.times.filter((x) => x + step <= t).length;
  return { flip: d.flips[n - 1]?.[1] ?? null, gwap: d.gwaps[n - 1]?.[1] ?? null, at: n ? d.times[n - 1] + step : null };
}

// Những lần trigger bắn trong ngày `day` tới giờ t. older: lần bắn của các phiên trước hôm nay, vì phiên đang xem lại có thể là một phiên đã qua.
export const firedBy = (d, day, t) => ({ ...d, events: [...d.events, ...(d.older || [])].filter((e) => e.time.slice(0, 10) === day && Date.parse(e.time) / 1000 <= t), older: [] });
