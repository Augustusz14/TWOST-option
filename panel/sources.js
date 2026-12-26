// Nguồn và giờ của từng loại số (T012): một dòng ngắn cho mỗi thẻ, và bảng của cả trang mở từ ô trạng thái trên cùng.
import { h, clock, dayOf, day } from "./kit.js";

// Máy chủ chỉ hỏi trtrade1. Câu trả lời nào chưa ghi tên nguồn (gex/surface, triggers) thì lấy tên này.
const ONLY = "trtrade1";

// Giờ của chính bộ số trong câu trả lời, theo New York: mốc greek, mốc báo giá, lần kiểm rule, ngày chốt, hoặc dòng cuối của bảng.
export function timeOf(d) {
  const at = d.gex_time || d.option_time || d.last_tick, last = Array.isArray(d.rows) ? d.rows.at(-1)?.[0] : null;
  if (at) return `${day(at.slice(0, 10))} ${at.slice(11, 16)} ET`;
  if (d.date) return `close of ${day(d.date)}`;
  if (typeof last === "string") return `session ${day(last)}`; // lịch sử theo ngày
  if (typeof last === "number") return d.step >= 86400 ? `session ${dayOf(last)}` : `last bar ${dayOf(last)} ${clock(last)} ET`;
  return d.at || null;
}
export const stamp = (d) => `${d.source || ONLY} · ${timeOf(d) || "no time given"}`;

// list: [[tên loại số, câu trả lời hoặc null, lỗi], ...]
export const sourceTable = (list) => h("table", {}, h("thead", {}, h("tr", {}, ["Number", "Source", "Time (New York)"].map((t) => h("th", { scope: "col", text: t })))),
  h("tbody", {}, list.map(([name, d, error]) => h("tr", {},
    h("th", { scope: "row" }, name, ...[d?.source_note, error && d ? `Not refreshed: ${error}` : error].filter(Boolean).map((t) => h("small", { text: t }))),
    h("td", { text: d ? d.source || ONLY : "–" }), h("td", { text: d ? timeOf(d) || "–" : error ? "no data" : "loading" })))));
