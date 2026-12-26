// Phần dùng chung: tạo phần tử, định dạng số, nút điều khiển, thẻ và các nét vẽ SVG.
const NS = "http://www.w3.org/2000/svg";
export const C = { call: "#00d4ff", put: "#ffb347", flip: "#a78bfa", wall: "#7c6bc4", ink: "#e8ecf4", ink2: "#c0c7d4", axis: "#5d6577", grid: "rgba(232,236,244,.06)", hair: "#262e3f" };

function build(el, props, kids) {
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === "text") el.textContent = v;
    else if (k === "html") el.innerHTML = v; // chỉ dùng cho icon viết sẵn trong mã
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  el.append(...kids.flat().filter((x) => x != null && x !== false));
  return el;
}
export const h = (tag, props, ...kids) => build(document.createElement(tag), props, kids);
export const s = (tag, props, ...kids) => build(document.createElementNS(NS, tag), props, kids);

// ---------- Số và giờ ----------
export const nf = (v, d = 2) => (v == null || !isFinite(v) ? "–" : v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }));
export const pct = (v, d = 1) => (v == null ? "–" : nf(v * 100, d) + "%");
// Lý do để trống, lấy câu của server. Câu gộp nhiều số ("HV20 và VRP cần thêm …; HRV30 cần thêm …") thì thẻ nào chỉ nêu số của thẻ đó.
export const because = (t, own) => String(t || "").split(/(?<=\.)\s+|;\s+/).filter((v) => v && (!own || !v.includes("cần thêm") || own.test(v)));
// IV rank: thiếu phiên cho số phiên đang chọn thì hiện rank 252 phiên của nguồn, có nhãn riêng để không lẫn hai số.
export const rankText = (d) => (d.rank != null ? `rank ${nf(d.rank, 1)}%` : d.rank_252 != null ? `252-session rank ${nf(d.rank_252, 1)}%` : "rank –");
// Phạm vi kỳ hạn của số "mọi kỳ hạn": nguồn chỉ có greek của n trong m kỳ thì ghi "n/m expiries"; còn kỳ đang tải lại thì thêm "loading k".
export const scope = (d, all = "all expiries") => { const { expiries_have: n, expiries_want: m, expiries_waiting: k } = d || {}; return (n < m ? `${n}/${m} expiries` : all) + (k > 0 ? `, loading ${k}` : ""); };
export const strike = (v) => (v == null ? "–" : String(Math.round(v * 100) / 100));
// Số tiền trong tooltip như mẫu: B 2 số lẻ (+$5.37B), M 1 số lẻ (−$62.6M), K không số lẻ (+$310K).
// Dưới 1K và K dưới 100 chưa thấy trên mẫu. usd=false (đơn vị cổ phiếu) thì bỏ dấu $.
export function cash(v, { plus = false, usd = true } = {}) {
  if (v == null || !isFinite(v)) return "–";
  const a = Math.abs(v), [n, u, k] = a >= 1e9 ? [a / 1e9, "B", 2] : a >= 1e6 ? [a / 1e6, "M", 1] : a >= 1e3 ? [a / 1e3, "K", 0] : [a, "", 0];
  return (v < 0 ? "−" : plus ? "+" : "") + (usd ? "$" : "") + n.toFixed(k) + u;
}
export function short(v, plus = false, unit = "$") {
  if (v == null || !isFinite(v)) return "–";
  const a = Math.abs(v), sign = v < 0 ? "−" : plus ? "+" : "";
  const [n, u] = a >= 1e9 ? [a / 1e9, "B"] : a >= 1e6 ? [a / 1e6, "M"] : a >= 1e3 ? [a / 1e3, "K"] : [a, ""];
  return sign + unit + (n >= 100 || !u ? nf(n, u && n < 1000 ? 1 : 0) : nf(n, u === "B" ? 2 : 1)) + u;
}
const ny = (o) => new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", ...o });
const T = ny({ hour: "2-digit", minute: "2-digit", hourCycle: "h23" }), D = ny({ month: "short", day: "numeric" }), K = ny({ year: "numeric", month: "2-digit", day: "2-digit" });
export const clock = (t) => T.format(new Date(t * 1000));
export const dayOf = (t) => D.format(new Date(t * 1000));
export const dateKey = (t) => K.format(new Date(t * 1000));
export const day = (iso) => dayOf(Date.parse(iso + "T17:00:00Z") / 1000);
export const dte = (e) => `${e.dte}DTE · ${day(e.exp)}`;

// ---------- Icon tự vẽ, lưới 16 ----------
const I = (d, w = 1.4) => `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
export const icon = {
  brand: I('<path d="M2 12.5c3 0 3.5-9 6-9s3 9 6 9"/><path d="M2 14.5h12M8 3.5v11" stroke-opacity=".45"/>', 1.2),
  down: I('<path d="m4 6 4 4 4-4"/>', 1.5),
  refresh: I('<path d="M13.2 6.2A5.5 5.5 0 1 0 13.5 9"/><path d="M13.5 2.8v3.6H9.9"/>'),
  home: I('<rect x="2.5" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="9" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="2.5" y="9" width="4.5" height="4.5" rx="1"/><rect x="9" y="9" width="4.5" height="4.5" rx="1"/>'),
  chart: I('<path d="M5 3v10M11 3v10"/><rect x="3.4" y="5" width="3.2" height="5"/><rect x="9.4" y="6.5" width="3.2" height="4"/>'),
  data: I('<path d="M2.5 13.5h11M4 11V8M7 11V4M10 11V6.5M13 11V9"/>'),
  expo: I('<path d="M8 2v12M8 4h5M8 7h3M8 10H3M8 13H5"/>'),
  vol: I('<path d="M2 11c2-7 4-7 6-3s4 4 6-4"/>'),
  bell: I('<path d="M4 11V7.5a4 4 0 0 1 8 0V11l1 1.5H3zM6.8 14.2h2.4"/>'),
  eye: I('<path d="M1.8 8S4 4 8 4s6.2 4 6.2 4S12 12 8 12 1.8 8 1.8 8z"/><circle cx="8" cy="8" r="1.8"/>', 1.2),
  up: I('<path d="m4 10 4-4 4 4"/>', 1.5),
  cross: I('<path d="M8 2.5v11M2.5 8h11"/><circle cx="8" cy="8" r="1.1" fill="currentColor"/>', 1.2),
  line: I('<path d="m3 13 10-10"/><circle cx="3" cy="13" r="1.2"/><circle cx="13" cy="3" r="1.2"/>', 1.2),
  hline: I('<path d="M2 8h12"/><circle cx="8" cy="8" r="1.2"/>', 1.2),
  rect: I('<rect x="3" y="4.5" width="10" height="7"/>', 1.2),
  ruler: I('<path d="M2.5 10.5 10.5 2.5l3 3-8 8zM5 8l1.4 1.4M7.2 5.8l1.4 1.4"/>', 1.2),
  trash: I('<path d="M3 4.5h10M6 4.5V3h4v1.5M4.3 4.5l.6 9h6.2l.6-9"/>', 1.2),
  fit: I('<path d="M2.5 6V2.5H6M10 2.5h3.5V6M13.5 10v3.5H10M6 13.5H2.5V10"/>', 1.2),
  one: I('<rect x="2.5" y="3" width="11" height="10" rx="1"/>', 1.2),
  two: I('<rect x="2.5" y="3" width="11" height="10" rx="1"/><path d="M8 3v10"/>', 1.2),
  three: I('<rect x="2.5" y="3" width="11" height="10" rx="1"/><path d="M6.2 3v10M9.8 3v10"/>', 1.2),
  undo: I('<path d="M6 3 3 6l3 3"/><path d="M3 6h6.5a3.5 3.5 0 0 1 0 7H6"/>', 1.2),
  redo: I('<path d="m10 3 3 3-3 3"/><path d="M13 6H6.5a3.5 3.5 0 0 0 0 7H10"/>', 1.2),
  eyeOff: I('<path d="M1.8 8S4 4 8 4s6.2 4 6.2 4S12 12 8 12 1.8 8 1.8 8z"/><path d="m3 13 10-10"/>', 1.2),
  gear: I('<circle cx="8" cy="8" r="2.1"/><path d="M8 1.8v1.7M8 12.5v1.7M1.8 8h1.7M12.5 8h1.7M3.6 3.6l1.2 1.2M11.2 11.2l1.2 1.2M3.6 12.4l1.2-1.2M11.2 4.8l1.2-1.2"/>', 1.2),
  x: I('<path d="m4 4 8 8M12 4l-8 8"/>', 1.3),
  single: I('<rect x=".8" y="2.6" width="14.4" height="10.8" rx=".8"/>', 1.2),
  candle: I('<path d="M5 2.5V5M5 11v2.5M11 3.5V6M11 10v2.5"/><rect x="3.5" y="5" width="3" height="6"/><rect x="9.5" y="6" width="3" height="4"/>', 1.1),
  trend: I('<path d="m2.5 11.5 3.5-4 3 2.5 4.5-6"/>', 1.2),
  copy: I('<rect x="5.5" y="5.5" width="8" height="8" rx="1.4"/><path d="M3 10.5A1.2 1.2 0 0 1 2.5 9.5V4A1.5 1.5 0 0 1 4 2.5h5.5a1.2 1.2 0 0 1 1 .5"/>', 1.2),
  panel: I('<rect x="2.5" y="3" width="11" height="10" rx="1"/><path d="M9.8 3v10"/>', 1.2),
  history: I('<path d="M2.6 6.2A5.6 5.6 0 1 1 2.5 9.3"/><path d="M2.5 2.8v3.5H6M8 5v3.2l2.2 1.3"/>', 1.2),
  fib: I('<path d="M2.5 3h11M2.5 5.5h11M2.5 8h11M2.5 10.5h11M2.5 13h11"/>', 1.1),
  long: I('<rect x="2.5" y="3" width="11" height="10" rx="1"/><path d="M2.5 9.2h11"/>', 1.2),
  frame: I('<rect x="2.8" y="3.8" width="10.4" height="8.4"/><circle cx="2.8" cy="3.8" r="1" fill="currentColor"/><circle cx="13.2" cy="12.2" r="1" fill="currentColor"/>', 1.2),
  text: I('<path d="M3.5 5V3.2h9V5M8 3.2v9.6M6.2 12.8h3.6"/>', 1.2),
  magnet: I('<path d="M3.5 2.8v5a4.5 4.5 0 0 0 9 0v-5h-2.7v5a1.8 1.8 0 0 1-3.6 0v-5zM3.5 5.4h2.7M9.8 5.4h2.7"/>', 1.2),
  unlock: I('<rect x="3.5" y="7.5" width="9" height="6" rx="1"/><path d="M5.5 7.5V5a2.5 2.5 0 0 1 4.9-.7"/>', 1.2),
  lock: I('<rect x="3.5" y="7.5" width="9" height="6" rx="1"/><path d="M5.5 7.5V5a2.5 2.5 0 0 1 5 0v2.5"/>', 1.2),
  prev: I('<path d="m9.8 3.5-4.5 4.5 4.5 4.5"/>', 1.3),
  next: I('<path d="m6.2 3.5 4.5 4.5-4.5 4.5"/>', 1.3),
  first: I('<path d="M3 4v8M8.5 4v8L4 8zM13.5 4v8L9 8z" fill="currentColor"/>', .8),
  back: I('<path d="M4 3.8v8.4"/><path d="M12 4v8L5.8 8z" fill="currentColor"/>', 1.2),
  play: I('<path d="M5 3.5v9L12.5 8z" fill="currentColor"/>', .8),
  pause: I('<path d="M5.5 3.8v8.4M10.5 3.8v8.4"/>', 2.2),
  step: I('<path d="M12 3.8v8.4"/><path d="M4 4v8l6.2-4z" fill="currentColor"/>', 1.2),
  more: I('<circle cx="3.5" cy="8" r=".6" fill="currentColor"/><circle cx="8" cy="8" r=".6" fill="currentColor"/><circle cx="12.5" cy="8" r=".6" fill="currentColor"/>', 1.4),
};

// ---------- Điều khiển ----------
let closeOpen = null;
export const closeMenus = () => { closeOpen?.(); closeOpen = null; };

// Giữ menu nằm trọn trong chỗ nhìn thấy: cửa sổ, và khung .desk nếu menu ở trong đó (khung này cắt phần tràn).
function fit(list) {
  const q = list.closest("dialog, .desk"), b = q?.matches(".desk") ? q.getBoundingClientRect() : { left: 0, right: Infinity };
  const lo = Math.max(b.left, 0) + 8, hi = Math.min(b.right, document.documentElement.clientWidth) - 8, r = list.getBoundingClientRect();
  const dx = r.left < lo ? lo - r.left : r.right > hi ? Math.max(hi - r.right, lo - r.left) : 0;
  if (dx) list.style.transform = `translateX(${Math.round(dx / (list.currentCSSZoom || 1))}px)`; // menu nằm trong hàng nút có zoom thì px của nó cũng bị phóng
}

// Phím trong một danh sách menu: mũi tên, Home, End; Escape đóng mà không đóng luôn hộp thoại chứa nó.
function keys(list, btn) {
  list.onkeydown = (ev) => {
    const items = [...list.children], i = items.indexOf(ev.target);
    const j = { ArrowDown: i + 1, ArrowUp: i - 1, Home: 0, End: items.length - 1 }[ev.key];
    if (j != null) { ev.preventDefault(); items[(j + items.length) % items.length].focus(); }
    if (ev.key === "Escape") { ev.preventDefault(); ev.stopPropagation(); closeMenus(); btn.focus(); }
    if (ev.key === "Tab") closeMenus();
  };
}
// label: hàm trả chữ hiện trên nút, khi chữ đó khác lựa chọn đang giữ.
export function pick(label, options, get, set, { cls = "pick", chevron = true, label: shown } = {}) {
  const now = () => options().find((o) => o[0] === get()) || options()[0] || ["", "–"];
  const btn = h("button", { type: "button", class: cls, "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": label });
  const box = h("div", { class: "menu" }, btn);
  const draw = () => { btn.replaceChildren(shown ? shown() : now()[1]); if (chevron) btn.insertAdjacentHTML("beforeend", icon.down); };
  let list;
  const close = () => { list?.remove(); list = null; btn.setAttribute("aria-expanded", "false"); };
  btn.onclick = (e) => {
    e.stopPropagation();
    if (list) return closeMenus();
    closeMenus();
    list = h("div", { class: "list", role: "menu", "aria-label": label }, options().map(([v, t]) => h("button", {
      type: "button", role: "menuitemradio", "aria-checked": String(v === get()), text: t,
      onclick: () => { closeMenus(); btn.focus(); if (v !== get()) { set(v); draw(); } },
    })));
    keys(list, btn);
    box.append(list);
    fit(list);
    btn.setAttribute("aria-expanded", "true");
    (list.querySelector('[aria-checked="true"]') || list.firstChild)?.focus();
    closeOpen = close;
  };
  draw();
  box.redraw = draw;
  return box;
}
// Menu lệnh: items() trả [[chữ, hàm], ...]; khác pick ở chỗ không giữ lựa chọn nào.
export function actions(label, items, { cls = "act", html = icon.more, key } = {}) {
  const btn = h("button", { type: "button", class: cls, "aria-haspopup": "menu", "aria-expanded": "false", "aria-label": label, title: label, html, "data-k": key });
  const box = h("div", { class: "menu" }, btn);
  let list;
  const close = () => { list?.remove(); list = null; btn.setAttribute("aria-expanded", "false"); };
  btn.onclick = (e) => {
    e.stopPropagation();
    if (list) return closeMenus();
    closeMenus();
    // Mục: [chữ, hàm, { sub: dòng mô tả, checked: true/false, disabled, items: các mục con, mark: biểu tượng, cut: kẻ vạch ngăn phía trên }]. Mục có items thì mở danh sách con ngay trong menu, dòng đầu quay lại.
    const row = ([t, fn, o = {}]) => h("button", {
      type: "button", role: o.checked == null ? "menuitem" : "menuitemcheckbox", "aria-checked": o.checked == null ? null : String(o.checked), "aria-disabled": o.disabled ? "true" : null, "aria-haspopup": o.items ? "menu" : null, class: [o.items ? "sub" : o.sub ? "two" : "", o.mark ? "mk" : "", o.cut ? "cut" : ""].filter(Boolean).join(" ") || null,
      onclick: (ev) => { ev.stopPropagation(); if (o.disabled) return; if (o.items) return into(t, o.items); closeMenus(); btn.focus(); fn(); },
    }, o.mark ? h("i", { html: o.mark, "aria-hidden": "true" }) : null, h("span", { text: t }), o.sub ? h("small", { text: o.sub }) : null);
    const into = (t, rows) => {
      list.replaceChildren(h("button", { type: "button", role: "menuitem", class: "up", "aria-label": `Back, ${t}`, onclick: (ev) => { ev.stopPropagation(); list.replaceChildren(...items().map(row)); [...list.children].find((b) => b.textContent === t)?.focus(); } }, h("span", { text: t })), ...rows.map(row));
      fit(list); list.children[1]?.focus();
    };
    list = h("div", { class: "list", role: "menu", "aria-label": label }, items().map(row));
    keys(list, btn);
    const step = list.onkeydown;
    list.onkeydown = (ev) => { const go = ev.key === "ArrowRight" ? ev.target.closest?.(".sub") : ev.key === "ArrowLeft" ? list.querySelector(".up") : null; if (go) { ev.preventDefault(); ev.stopPropagation(); go.click(); } else step(ev); };
    box.append(list);
    fit(list);
    btn.setAttribute("aria-expanded", "true");
    list.firstChild?.focus();
    closeOpen = close;
  };
  return box;
}

export function seg(label, options, get, set) {
  const box = h("div", { class: "seg", role: "group", "aria-label": label });
  const draw = () => [...box.children].forEach((b, i) => b.setAttribute("aria-pressed", String(options[i][0] === get())));
  box.append(...options.map(([v, t]) => h("button", { type: "button", text: t, onclick: () => { set(v); draw(); } })));
  draw();
  return box;
}

// Ô nhập mã: gõ rồi Enter, hoặc rời ô. Mã không hỗ trợ thì trả lại mã cũ.
export function symbol(tickers, get, set) {
  const e = h("input", { class: "sym", "aria-label": `Symbol (${tickers.join(", ")})`, title: tickers.join(", "), maxlength: 5, spellcheck: "false", autocomplete: "off", value: get() });
  const commit = () => {
    const v = e.value.trim().toUpperCase();
    if (tickers.includes(v) && v !== get()) set(v);
    e.value = get();
  };
  e.onchange = commit;
  e.onfocus = () => e.select();
  e.onkeydown = (ev) => {
    if (ev.key === "Enter") commit();
    const d = { ArrowDown: 1, ArrowUp: -1 }[ev.key];
    if (d) { ev.preventDefault(); set(tickers[(tickers.indexOf(get()) + d + tickers.length) % tickers.length]); e.value = get(); e.select(); }
  };
  return e;
}

// ---------- SVG ----------
export const svg = (w, hh, label) => s("svg", { class: "chart", viewBox: `0 0 ${w} ${hh}`, role: "img", "aria-label": label });
export function lin(d0, d1, r0, r1) {
  const f = (v) => r0 + ((v - d0) / (d1 - d0 || 1)) * (r1 - r0);
  f.inv = (r) => d0 + ((r - r0) / (r1 - r0 || 1)) * (d1 - d0);
  return f;
}
export const text = (x, y, t, a = {}) => s("text", { x, y, text: t, ...a });
export const seg2 = (x1, y1, x2, y2, stroke, w = 1, dash, extra) => s("line", { x1, y1, x2, y2, stroke, "stroke-width": w, "stroke-dasharray": dash, ...extra });

// Đường qua các điểm; điểm null cắt đường. Bản mượt là Catmull-Rom đổi sang Bezier, lực căng 1/6.
export function path(pts, smooth = false) {
  let out = "";
  for (const run of runs(pts)) {
    out += `M${run[0][0].toFixed(2)},${run[0][1].toFixed(2)}`;
    for (let i = 1; i < run.length; i++) {
      const [a, b, c, d] = [run[i - 2] || run[i - 1], run[i - 1], run[i], run[i + 1] || run[i]];
      out += smooth
        ? `C${(b[0] + (c[0] - a[0]) / 6).toFixed(2)},${(b[1] + (c[1] - a[1]) / 6).toFixed(2)} ${(c[0] - (d[0] - b[0]) / 6).toFixed(2)},${(c[1] - (d[1] - b[1]) / 6).toFixed(2)} ${c[0].toFixed(2)},${c[1].toFixed(2)}`
        : `L${c[0].toFixed(2)},${c[1].toFixed(2)}`;
    }
  }
  return out;
}
export function runs(pts) {
  const out = [[]];
  for (const p of pts) p[1] == null || !isFinite(p[1]) ? out.at(-1).length && out.push([]) : out.at(-1).push(p);
  return out.filter((r) => r.length);
}
export const line = (pts, color, w, a = {}, smooth = false) => s("path", { d: path(pts, smooth), fill: "none", stroke: color, "stroke-width": w, "stroke-linejoin": "round", "stroke-linecap": a["stroke-dasharray"] ? null : "round", ...a });

export function extent(values, pad = 0.08) {
  const v = values.filter((x) => x != null && isFinite(x));
  if (!v.length) return [0, 1];
  let lo = Math.min(...v), hi = Math.max(...v);
  if (lo === hi) { lo -= Math.abs(lo) * 0.01 || 1; hi += Math.abs(hi) * 0.01 || 1; }
  const p = (hi - lo) * pad;
  return [lo - p, hi + p];
}
export const ticks = (lo, hi, n) => Array.from({ length: n }, (_, i) => lo + ((hi - lo) * i) / (n - 1));

// Rê chuột trên biểu đồ: at(x) trả { x, text } trong hệ toạ độ viewBox, hoặc null.
export function hover(box, el, w, at, { top, bottom }) {
  const mark = s("line", { y1: top, y2: bottom, stroke: "rgba(232,236,244,.28)", "stroke-width": 1, "stroke-dasharray": "2,3", visibility: "hidden" });
  const tip = h("div", { class: "tip", hidden: true });
  el.append(mark);
  box.append(tip);
  const off = () => { mark.setAttribute("visibility", "hidden"); tip.hidden = true; };
  el.addEventListener("pointermove", (e) => {
    const r = el.getBoundingClientRect(), k = r.width / w, hit = at((e.clientX - r.left) / k, (e.clientY - r.top) / k);
    if (!hit) return off();
    mark.setAttribute("x1", hit.x); mark.setAttribute("x2", hit.x); mark.setAttribute("visibility", "visible");
    tip.textContent = hit.text; tip.hidden = false;
    const px = hit.x * k, b = box.getBoundingClientRect(), half = tip.offsetWidth;
    tip.style.left = (px + 12 + half > b.width ? px - 12 - half : px + 12) + "px";
    tip.style.top = Math.max(0, e.clientY - b.top - tip.offsetHeight - 10) + "px";
  });
  el.addEventListener("pointerleave", off);
}

export const empty = (t, height) => h("div", { class: "empty", style: `height:${height}px`, role: "status", text: t });
export const card = (title, { note, noteCls = "", right, controls = [], wrap = false, sub, cls = "" } = {}, ...body) => h("section", { class: "card " + cls, "aria-label": title },
  h("div", { class: "head" }, h("h2", { text: title }), note, right, wrap ? h("span", { class: "brk" }) : null, controls.length ? h("div", { class: "ctl" }, controls) : null), sub, ...body);
