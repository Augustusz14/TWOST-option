// Hộp cài đặt của indicator trên chart: ba tab, xem thử ngay, Ok và × giữ thay đổi, Cancel và Esc trả về cũ, Templates.
// Mục và lựa chọn theo specs/002-heat-tracker-exposure/contracts/heat-tracker-settings.md.
import { h, pick, icon, closeMenus } from "./kit.js";
import { THEMES } from "./indicators/shared.js";
import { HEAT } from "./indicators/heat-tracker.js";
import { EXPO } from "./indicators/exposure.js";
import { EOD } from "./indicators/eod-levels.js";

export const SPANS = ["1m", "2m", "3m", "5m", "10m", "15m", "30m", "45m", "1h", "2h", "3h", "4h", "D", "W", "M"];
export const GREEKS = [["gex", "GEX"], ["dex", "DEX"], ["vex", "VEX"], ["chex", "CHEX"]];
export const METRICS = [["gex", "Gamma"], ["dex", "Delta"], ["chex", "Charm"], ["vex", "Vanna"]];
export const drawnOn = (S, iv) => { const i = SPANS.indexOf(iv); return i >= SPANS.indexOf(S.from) && i <= SPANS.indexOf(S.to); };

// ---------- Lưu trên máy này ----------
const KEY = "option-desk:";
const read = (k) => { try { return JSON.parse(localStorage.getItem(KEY + k)) || {}; } catch { return {}; } };
const write = (k, v) => { try { localStorage.setItem(KEY + k, JSON.stringify(v)); } catch { /* trình duyệt chặn lưu: vẫn dùng được trong phiên này */ } };
// every: đang ở All intervals. Mẫu phân biệt nó với khoảng 1 đến M chọn tay (câu trạng thái khác nhau).
// rev: bản lưu của Heat Tracker trước 26/12/2026 luôn kèm estVol: false, là mặc định cũ chứ không phải người dùng tự tắt, nên bỏ qua.
const REV = 1;
const BASE = { heat: { ...HEAT, every: true, rev: REV }, expo: { ...EXPO, every: true }, eod: { ...EOD, every: true } };
// Chỉ nhận khoá còn dùng, để bản lưu cũ không mang theo mục lạ.
const clean = (id, v) => Object.fromEntries(Object.entries(BASE[id]).map(([k, d]) => [k, (typeof v?.[k] === typeof d || k === "n") && !(id === "heat" && k === "estVol" && v.rev !== REV) ? v?.[k] ?? d : d]));
export const loadSettings = (id) => clean(id, read(id));
export const saveSettings = (id, v) => write(id, v);
// Bộ dùng khi thêm lại indicator: bộ gốc, hoặc bộ người dùng đã chọn "Save as default".
export const defaultsOf = (id) => clean(id, read(id + ":default"));

// ---------- Mục của từng tab ----------
// Bốn lựa chọn khung, dùng chung cho tab Visibility và menu More của dòng chú giải.
export const spansFor = (iv) => [["Current interval and above", { from: iv, to: SPANS.at(-1), every: false }], ["Current interval and below", { from: SPANS[0], to: iv, every: false }], ["Current interval only", { from: iv, to: iv, every: false }], ["All intervals", { from: SPANS[0], to: SPANS.at(-1), every: true }]];
// Mẫu ghi khung bằng mã của chart: "1", "5", "60", "240", "D", "M" (đã thấy 1, 5, 60, 240, D, M); ô From/To vẫn ghi 1h, 4h.
// 2h, 3h (120, 180), W chưa thấy, theo cùng cách ghi.
const CODE = { "1m": "1", "2m": "2", "3m": "3", "5m": "5", "10m": "10", "15m": "15", "30m": "30", "45m": "45", "1h": "60", "2h": "120", "3h": "180", "4h": "240", D: "D", W: "W", M: "M" };
// Nút nhanh nào đang đúng: mẫu chỉ sáng một nút. Ở 1m, bấm below hay only đều sáng only; chọn tay từ 1m tới M thì sáng above (đọc 26/12/2026).
export function spanOn(S, iv) {
  if (S.every !== false && S.from === SPANS[0] && S.to === SPANS.at(-1)) return 3;
  const at = spansFor(iv);
  return [2, 0, 1].find((i) => at[i][1].from === S.from && at[i][1].to === S.to) ?? -1;
}
function visibility(S, iv) {
  const on = spanOn(S, iv), all = on === 3;
  const state = all ? "Currently drawn on every interval." : `Currently drawn on ${CODE[S.from]} to ${CODE[S.to]}.`;
  return [
    { head: "Intervals", rows: [["select", "from", "From", SPANS.map((x) => [x, x])], ["select", "to", "To", SPANS.map((x) => [x, x])]] },
    { head: "Or, relative to what is on screen", quick: spansFor(iv).map(([t, v], i) => [t, v, i === on]), state },
  ];
}
const palette = [["select", "colours", "Colours", [...Object.entries(THEMES).map(([k, t]) => [k, t[0]]), ["custom", "Custom colour"]]], ["color", "pos", "Positive"], ["color", "neg", "Negative"]];
const pc = (v) => `${Math.round(v * 1000) / 10}%`;
const output = { head: "Output values", cols: 2, toggles: [["scale", "Labels on price scale"], ["status", "Values in status line"]] };
const FORMS = {
  heat: {
    title: "Heat Tracker",
    tabs: (S, x) => ({
      Inputs: [{ rows: [["select", "greek", "Greek", GREEKS]] },
        { head: "Show", all: true, cols: 3, toggles: [["w1", "Wall 1 · CR / PS"], ["w2", "Wall 2"], ["w3", "Wall 3"], ["flip", "Flip"], ["gwap", "GWAP"]] },
        { head: "Estimate", cols: 1, toggles: [["estVol", "Ước lượng khối lượng (chỉ QQQ)"]], state: "Số ước lượng, chưa đạt 90%, vì trtrade1 không có khối lượng từng hợp đồng. Khớp Quantdecay ở khung 1m (Call Resistance, Put Support, Flip): GEX 76, 77, 77%; DEX 49, 47, 84%; VEX 63, 55, 49%; CHEX 70, 88, 64%. Tắt nút: GEX 68, 71, 49%; DEX 6, 28, 51%; VEX 77, 24, 55%; CHEX 70, 87, 31%." }],
      Style: [{ head: "Look", rows: [["select", "type", "Type", [["line", "Line"], ["dots", "Dots"], ["surface", "Surface (Universal)"]]],
        ...(S.type === "dots" ? [["select", "n", "Number of strikes", [[5, "5"], [10, "10"], ["all", "All"]]], ["select", "show", "Labels show", [["value", "Value"], ["peak", "% of peak"]]], ["select", "at", "Labels at", [["right", "Right edge"], ["last", "Last candle"], ["left", "Left edge"]]]] : []),
        ...palette,
        // Thang đo trên mẫu: Intensity 0–0,97 bước 0,002 (0 ghi "all"); Strength 0,1–1 bước 0,05; Opacity 0–0,94 bước 0,02 (0 ghi 100%).
        ...(S.type === "line" ? [["range", "intensity", "Intensity", 0, 0.97, 0.002, (v) => (v <= 0 ? "all" : pc(v))], ["range", "strength", "Strength", 0.1, 1, 0.05]] : []),
        // Dots của mẫu không có hai thanh này; tool thêm riêng, mặc định "all" và 100% thì chấm vẽ đúng như mẫu.
        // Intensity của Dots: ẩn chấm nhỏ hơn mức này so với chấm lớn nhất cùng phút; dưới 25% trùng mốc của mẫu nên ghi "all".
        ...(S.type === "dots" ? [["range", "dotCut", "Intensity", 0, 0.97, 0.002, (v) => (v <= 0.25 ? "all" : pc(v))], ["range", "dotStrength", "Strength", 0.1, 1, 0.05]] : []),
        ...(S.type === "surface" ? [["range", "opacity", "Opacity", 0, 0.94, 0.02, (v) => pc(1 - v)]] : [])] },
      ...(S.type === "dots" ? [{ head: "Show", all: true, cols: 3, toggles: [["hold", "Hold a row against a near-equal strike"], ["labels", "Labels"]] }] : []),
      { head: "Colours", pairs: [[["cCall", "Call walls"], ["cPut", "Put walls"]], [["cFlip", "Flip path"], ["cGwap", "GWAP path"]]] }, output],
      Visibility: visibility(S, x.iv),
    }),
  },
  // Hộp Exposure như mẫu: Metric, Session (blank = latest), Expiry, Width (px); Style chỉ có bốn màu và Output values.
  expo: {
    title: "Exposure",
    tabs: (S, x) => ({
      // Width như mẫu: gõ số ngoài 40–320 vẫn nhận và giữ sau Ok, drawExposure tự dừng ở 40 px và 40% bề ngang khung (đọc 26/12/2026).
      Inputs: [{ head: "Data", rows: [["select", "greek", "Metric", METRICS], ["date", "session", "Session (blank = latest)"], ["select", "exp", "Expiry", [["all", "All expiries"], ...x.expiries]], ["number", "width", "Width (px)", 40, 320, 10, "free"]] },
        // Mẫu không có mục này; tắt thì vẽ như cũ: thanh và vạch flip.
        { head: "Show", cols: 1, toggles: [["levels", "Levels: CR, PS, flip, wall"]] },
        { head: "Estimate", cols: 1, toggles: [["estVol", "Ước lượng khối lượng (chỉ QQQ)"]], state: "Số ước lượng, chưa đạt 95%. Chỉ GEX của 0DTE và All, lúc phiên mở. Khớp Quantdecay ở 16 lượt ngày 23 và 24/12, thứ tự CR, PS, flip, wall: All 15, 15, 11, 15; 0DTE 6, 4, 10, 6. Tắt nút: 15, 15, 6, 15 và 4, 1, 4, 4. Flip của All chỉ hơn ở ngày 23/12, ngày 24/12 kém đi." }],
      Style: [{ head: "Colours", solo: true, pairs: [[["pos", "Positive"], ["neg", "Negative"]], [["cFlip", "Flip"], ["cWall", "Wall"]]] }, output],
      Visibility: visibility(S, x.iv),
    }),
  },
  eod: {
    title: "EOD levels",
    tabs: (S, x) => ({
      Inputs: [{ rows: [["select", "greek", "Metric", METRICS], ["number", "most", "Most lines", 4, 24, 1], ["number", "boxH", "Box height (% of price)", 0.01, 0.5, 0.01]] },
        { head: "Show", all: true, cols: 2, toggles: [["zero", "0DTE levels"], ["ranks", "Ranked strikes"], ["lines", "Lines"], ["boxes", "Boxes"]] }],
      Style: [{ head: "Colours", pairs: [[["cCall", "Call resistance"], ["cPut", "Put support"]], [["cFlip", "Gamma flip"], ["cWall", "Gamma wall"]], [["cRank", "Ranked strikes"]]] }, output],
      Visibility: visibility(S, x.iv),
    }),
  },
};

// Đổi một mục, kèm các mục đi theo nó
export function change(id, S, k, v) {
  const n = { ...S, [k]: v };
  if (k === "colours" && THEMES[v]) { [, n.pos, n.neg, n.cFlip] = THEMES[v]; n.cCall = n.pos; n.cPut = n.neg; } // mẫu đổi luôn màu wall và flip
  // Mẫu (đọc 26/12/2026): Call walls theo Positive, Put walls theo Negative, trừ khi đã chỉnh riêng; đổi hai màu này thì Colours sang Custom colour.
  if ((k === "pos" || k === "neg") && "colours" in S) { const w = k === "pos" ? "cCall" : "cPut"; n.colours = "custom"; if (S[w] === S[k]) n[w] = v; }
  if (k === "from" || k === "to") n.every = false; // From lớn hơn To thì giữ nguyên và không vẽ ở khung nào, như mẫu (đọc 26/12/2026)
  return n;
}

// Màu mà nút "Follow the chart" trả về: màu của bộ đang chọn, ở Custom là màu nến của chart (mẫu: #26a69a, #ef5350); Call walls và Put walls theo Positive và Negative
// đang có; GWAP luôn #e8ecf4. Exposure và EOD levels không có bộ màu nên về màu gốc.
export function homeColour(id, S, k) {
  if (!("colours" in BASE[id])) return BASE[id][k];
  const th = THEMES[S.colours] || THEMES.candle;
  return { pos: th[1], neg: th[2], cCall: S.pos, cPut: S.neg, cFlip: th[3] }[k] ?? BASE[id][k];
}

// x: { iv, expiries }. onChange chạy sau mỗi lần đổi; onClose(giá trị cuối) khi đóng hộp.
export function openSettings(host, id, value, x, { onChange, onClose, tab = "Inputs" }) {
  const form = FORMS[id], start = { ...value };
  let S = { ...value }, now = tab, saved = false;
  const tabs = h("div", { class: "tabs", role: "tablist" }), body = h("div", { class: "opts", role: "tabpanel" });
  const box = h("dialog", { class: "settings", "aria-label": `${form.title} settings` });
  const apply = (next, redraw = true) => { S = next; onChange({ ...S }); if (redraw) draw(); };
  const set = (k, v, redraw) => apply(change(id, S, k, v), redraw);
  // Như mẫu, nút chỉ hiện khi màu đã khác. Bấm rồi thì nút mất, nên tiêu điểm về ô màu của nó.
  const undo = (keys, label) => (keys.every((k) => S[k] === homeColour(id, S, k)) ? null : h("button", { type: "button", class: "undo", "data-k": "undo-" + keys[0], "aria-label": label, title: "Follow the chart", html: icon.undo, onclick: () => {
    let n = { ...S };
    for (const k of keys) n = change(id, n, k, homeColour(id, S, k));
    if ((keys[0] === "pos" || keys[0] === "neg") && "colours" in BASE[id]) { const t = Object.entries(THEMES).find(([, q]) => q[1] === n.pos && q[2] === n.neg); n.colours = t ? t[0] : "custom"; }
    apply(n);
    body.querySelector(`[data-k="${keys[0]}"]`)?.focus();
  } }));
  const swatch = (k, label) => h("input", { type: "color", value: S[k], "data-k": k, "aria-label": label, oninput: (e) => set(k, e.target.value, false), onchange: () => draw() });
  const row = ([kind, k, label, a, b, c, fmt = pc]) => {
    // Ngày phiên: ô ngày của trình duyệt như mẫu, trống là phiên mới nhất, không quá hôm nay theo giờ New York. Đang gõ dở năm (0002, 0020) thì chưa nhận.
    if (kind === "date") { const max = new Date().toLocaleDateString("en-CA", { timeZone: "America/New_York" }); return h("div", { class: "line" }, h("span", { text: label }), h("input", { type: "date", class: "opt", max, value: S[k], "data-k": k, "aria-label": label,
      onchange: (e) => { const v = e.target.value, ok = v === "" || (v >= "2000-01-01" && v <= max); e.target.setAttribute("aria-invalid", String(!ok)); if (ok && v !== S[k]) set(k, v, false); } })); }
    // Số: áp dụng ngay khi gõ trong khoảng; rời ô với số ngoài khoảng thì kẹp vào khoảng. "free" (Width của Exposure): nhận mọi số, để trống là 0.
    if (kind === "number" && fmt === "free") return h("div", { class: "line" }, h("span", { text: label }), h("input", { type: "number", class: "opt", min: a, max: b, step: c, value: S[k], "data-k": k, "aria-label": label, oninput: (e) => set(k, +e.target.value, false), onchange: (e) => { e.target.value = S[k]; } }));
    if (kind === "number") return h("div", { class: "line" }, h("span", { text: label }), h("input", { type: "number", class: "opt", min: a, max: b, step: c, value: S[k], "data-k": k, "aria-label": label,
      oninput: (e) => { const v = +e.target.value; if (e.target.value !== "" && v >= a && v <= b) set(k, v, false); },
      onchange: (e) => { const v = e.target.value === "" ? S[k] : Math.min(b, Math.max(a, Math.round(+e.target.value / c) * c)); e.target.value = v; if (v !== S[k]) set(k, v, false); } }));
    if (kind === "select") { const p = pick(label, () => a, () => S[k], (v) => set(k, v), { cls: "opt" }); p.firstChild.dataset.k = k; return h("div", { class: "line" }, h("span", { text: label }), p); }
    if (kind === "color") return h("div", { class: "line" }, h("span", { text: label }), h("div", { class: "sw" }, swatch(k, label), undo([k], `Undo ${label}`)));
    const out = h("output", { text: fmt(S[k]) });
    return h("div", { class: "line" }, h("span", { text: label }), h("div", { class: "slide" }, h("input", { type: "range", min: a, max: b, step: c, value: S[k], "data-k": k, "aria-label": label, oninput: (e) => { out.textContent = fmt(+e.target.value); set(k, +e.target.value, false); } }), out));
  };
  const section = (q) => h("section", {}, q.head ? h("header", {}, h("h3", { text: q.head }), q.all ? h("div", {}, ...[["All", true], ["None", false]].map(([t, on]) => h("button", { type: "button", class: "mini", "data-k": q.head + t, text: t, onclick: () => apply({ ...S, ...Object.fromEntries(q.toggles.map(([k]) => [k, on])) }) }))) : null) : null,
    ...(q.rows || []).map(row),
    q.toggles ? h("div", { class: "togs", style: `--n:${q.cols}` }, q.toggles.map(([k, label]) => h("label", { title: label }, h("input", { type: "checkbox", checked: S[k], "data-k": k, onchange: (e) => set(k, e.target.checked, false) }), h("span", { text: label })))) : null,
    // solo (Exposure): mỗi màu một nút hoàn tác, như mẫu; hai indicator kia chung một nút cho cả hàng.
    ...(q.pairs || []).map((p) => q.solo ? h("div", { class: "pair", style: "grid-template-columns:1fr 24px 1fr 24px" }, ...p.flatMap(([k, label]) => { const u = undo([k], `Undo ${label}`) || h("span"); u.style.gridColumn = "auto"; return [h("label", {}, swatch(k, label), h("span", { text: label })), u]; })) : h("div", { class: "pair" }, ...p.map(([k, label]) => h("label", {}, swatch(k, label), h("span", { text: label }))), undo(p.map((c) => c[0]), `Undo ${p.map((c) => c[1]).join(" and ")}`))),
    q.quick ? h("div", { class: "quick" }, q.quick.map(([t, v, on]) => h("button", { type: "button", class: "line-btn", "data-k": t, "aria-pressed": String(on), text: t, onclick: () => apply({ ...S, ...v }) }))) : null,
    q.state ? h("p", { role: "status", text: q.state }) : null);

  function draw() {
    const all = form.tabs(S, x), hold = box.getRootNode().activeElement?.dataset?.k;
    tabs.replaceChildren(...Object.keys(all).map((t) => h("button", { type: "button", role: "tab", "aria-selected": String(t === now), tabindex: t === now ? 0 : -1, "data-k": "tab-" + t, text: t, onclick: () => { now = t; draw(); } })));
    body.replaceChildren(...all[now].map(section));
    if (hold) box.querySelector(`[data-k="${CSS.escape(hold)}"]`)?.focus();
  }
  tabs.onkeydown = (e) => {
    const names = Object.keys(form.tabs(S, x)), i = names.indexOf(now), j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: names.length - 1 }[e.key];
    if (j == null) return;
    e.preventDefault(); now = names[(j + names.length) % names.length]; draw(); tabs.querySelector('[aria-selected="true"]').focus();
  };

  // Templates: bộ cài đặt có tên, lưu ngay cả khi sau đó bấm Cancel
  const tpl = h("div", { class: "tpl", hidden: true }), open = h("button", { type: "button", class: "ghost", "aria-expanded": "false", html: icon.down, onclick: () => show(tpl.hidden) });
  open.prepend("Templates");
  const show = (on) => { tpl.hidden = !on; open.setAttribute("aria-expanded", String(on)); if (on) { list(); tpl.querySelector("button").focus(); } };
  function list(said = "") {
    const got = read(id + ":templates"), name = h("input", { type: "text", maxlength: 40, placeholder: "Save these settings as…", "aria-label": "Save these settings as" });
    const save = () => { const t = name.value.trim(); if (!t) return name.focus(); write(id + ":templates", { ...got, [t]: S }); list(`"${t}" saved`); tpl.querySelector("input").focus(); };
    name.onkeydown = (e) => { if (e.key === "Enter") { e.preventDefault(); save(); } };
    // Thứ tự và chữ như mẫu (đọc 26/12/2026). Mẫu chưa thử "Save as default": ở đây nó là bộ dùng khi gỡ rồi thêm lại indicator; Reset settings luôn về bộ gốc.
    const one = (text, onclick) => h("div", { class: "one" }, h("button", { type: "button", text, onclick }));
    tpl.replaceChildren(one("Reset settings", () => { show(false); apply({ ...BASE[id] }); open.focus(); }), one("Save as default", () => { write(id + ":default", S); list("Saved as the default for new ones"); tpl.querySelectorAll("button")[1].focus(); }),
      h("p", { class: "cap", text: "Templates · yours" }), ...(Object.keys(got).length ? [] : [h("p", { class: "none", text: "None saved yet — name the settings on screen below." })]),
      ...Object.keys(got).map((t) => h("div", { class: "one" }, h("button", { type: "button", text: t, onclick: () => { apply(clean(id, got[t])); list(`"${t}" applied here`); [...tpl.querySelectorAll("button")].find((q) => q.textContent === t)?.focus(); } }), h("button", { type: "button", "aria-label": `Delete template ${t}`, text: "×", onclick: () => { const { [t]: _, ...rest } = got; write(id + ":templates", rest); list(); tpl.querySelector("input").focus(); } }))),
      h("div", { class: "new" }, name, h("button", { type: "button", class: "ghost", text: "Save", onclick: save })), h("p", { class: "none", role: "status", hidden: !said, text: said }));
  }
  tpl.onkeydown = (e) => { if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); show(false); open.focus(); } };

  const done = (ok) => { saved = ok; box.close(); };
  box.append(h("div", { class: "top" }, h("h2", { text: form.title }), h("button", { type: "button", class: "shut", "aria-label": "Close", text: "×", onclick: () => done(true) })), tabs, body,
    h("div", { class: "foot" }, h("div", { class: "menu" }, open, tpl), h("button", { type: "button", class: "ghost", text: "Cancel", onclick: () => done(false) }), h("button", { type: "button", class: "ok", text: "Ok", onclick: () => done(true) })));
  box.addEventListener("click", (e) => { if (!tpl.hidden && !e.composedPath().some((n) => n === tpl || n === open)) show(false); });
  box.addEventListener("close", () => { closeMenus(); if (saved) saveSettings(id, S); else onChange(start); box.remove(); onClose?.(saved ? S : start); });
  host.append(box);
  draw();
  box.showModal();
  tabs.querySelector('[aria-selected="true"]').focus();
  return box;
}
