import { h, xyChart, heatChart, surface, nf, pct, pts, big, usd, clock, day } from "./charts.js";
import { LAYERS } from "./indicators/heat-tracker.js";

const C = { blue: "#338ced", orange: "#e76624", aqua: "#00a888", yellow: "#d28e05", magenta: "#e24d8b", ink: "#cfcfcf" };
const SLOTS = [C.blue, C.orange, C.aqua, C.yellow, C.magenta];
const HERE = new URL(".", import.meta.url).href;

export function mount(host, { base = "" } = {}) {
  const root = host.shadowRoot || host.attachShadow({ mode: "open" });
  const st = { ticker: "QQQ", scope: "0dte", mode: "live", exp: 0, lookback: 60, window: 20, skew: 5, on: {}, table: {}, view: { a: -0.7, b: 0.5 } };
  const data = {}, errs = {};
  const cards = {}, status = h("div", { class: "status", role: "status" });
  let gen = 0, timer;

  const seg = (label, opts, get, set) => {
    const box = h("div", { class: "seg", role: "group", "aria-label": label });
    const draw = () => box.replaceChildren(...opts.map(([v, t]) => h("button", { type: "button", "aria-pressed": String(get() === v), text: t, onclick: () => { set(v); draw(); } })));
    draw();
    return box;
  };
  const pick = (label, opts, get, set) => {
    const e = h("select", { "aria-label": label, onchange: () => set(opts[e.selectedIndex][0]) }, ...opts.map(([v, t]) => h("option", { text: t, selected: get() === v })));
    return e;
  };
  const card = (id, title, src, { wide, controls = [], note, draw, table, key }) => {
    const body = h("div"), k = h("p", { class: "key" });
    const tb = h("button", { type: "button", class: "tb", "aria-pressed": "false", text: "Bảng số", onclick: () => { st.table[id] = !st.table[id]; tb.setAttribute("aria-pressed", String(st.table[id])); paint(id); } });
    const el = h("section", { class: "card" + (wide ? " wide" : ""), "aria-label": title }, h("div", { class: "top" }, h("h2", { text: title }), h("div", { class: "ctl" }, ...controls, table ? tb : null)), k, body, note ? h("p", { class: "note", text: note }) : null);
    cards[id] = { el, body, k, src, draw, table, key };
    return el;
  };
  const keyLine = (list) => list.flatMap(([a, b], i) => [i ? "  ·  " : "", a + " ", h("b", { text: b })]);
  const paint = (id) => {
    const c = cards[id], d = data[c.src];
    if (!d) return c.body.replaceChildren(h("p", { class: "empty", text: errs[c.src] || "Đang tải…" }));
    c.k.replaceChildren(...(c.key ? keyLine(c.key(d)) : []));
    if (errs[c.src]) c.k.append(`  ·  số cũ (${errs[c.src]})`);
    if (st.table[id]) {
      const t = c.table(d);
      return c.body.replaceChildren(h("div", { class: "scroll", tabindex: 0 }, h("table", {}, h("thead", {}, h("tr", {}, ...t.head.map((x) => h("th", { text: x })))), h("tbody", {}, ...t.rows.map((r) => h("tr", {}, ...r.map((x) => h("td", { text: x }))))))));
    }
    c.draw(c.body, d);
  };
  const near = (d, n) => d.expiries.slice(0, n);
  const label = (e) => `${e.dte}DTE (${day(e.exp)})`;
  const tail = (d, n) => d.rows.slice(-n);
  const cat = (list) => Object.fromEntries(list.map((t, i) => [i, t]));

  // ---------- Tải dữ liệu ----------
  const urls = {
    heat: () => `/api/gex/heat?ticker=${st.ticker}&scope=${st.scope}&mode=${encodeURIComponent(st.mode)}`,
    snap: () => `/api/vol/snapshot?ticker=${st.ticker}`,
    intra: () => `/api/vol/intraday?ticker=${st.ticker}&exp=${st.exp}`,
    hist: () => `/api/vol/history?ticker=${st.ticker}&lookback=${st.lookback}&window=${st.window}`,
    trig: () => `/api/triggers?ticker=${st.ticker}`,
  };
  const load = async (src) => {
    const g = gen, u = urls[src]();
    try {
      const r = await fetch(base + u), j = await r.json();
      if (g !== gen || u !== urls[src]()) return;
      if (!r.ok) throw new Error(j.error || `Lỗi ${r.status}`);
      data[src] = j; delete errs[src];
    } catch (e) {
      if (g !== gen || u !== urls[src]()) return;
      errs[src] = e instanceof TypeError ? "Chưa kết nối được máy chủ cục bộ. Hãy chạy start.bat trong thư mục option." : e.message;
    }
    for (const id in cards) if (cards[id].src === src) paint(id);
    showStatus();
  };
  const all = () => Object.keys(urls).forEach(load);
  const reload = (src) => { load(src); };
  const showStatus = () => {
    const at = data.snap?.option_time || data.heat?.option_time, bad = Object.keys(errs).length;
    status.className = "status" + (bad ? " bad" : "");
    const spot = data.snap?.spot;
    status.textContent = at ? `${st.ticker} ${nf(spot)} · số option lúc ${at.slice(11, 16)} New York (nguồn ${data.snap?.source || data.heat?.source || "chưa rõ"})${bad ? " · có phần chưa cập nhật" : ""}` : bad ? Object.values(errs)[0] : "Đang tải…";
  };

  // ---------- Các thẻ ----------
  const layerBtns = LAYERS.map((l) => { const b = h("button", { type: "button", class: "tb", "aria-pressed": "true", text: l.name, onclick: () => { st.on[l.id] = st.on[l.id] === false; b.setAttribute("aria-pressed", String(st.on[l.id] !== false)); paint("heat"); } }); return b; });
  const list = [
    card("heat", "Heat Tracker", "heat", {
      wide: true,
      controls: [...layerBtns, pick("Kỳ hạn", [["0dte", "0DTE"], ["week", "5 kỳ gần nhất"], ["all", "Mọi kỳ hạn"]], () => st.scope, (v) => { st.scope = v; reload("heat"); }), pick("Trọng số", [["live", "OI + giao dịch trong ngày"], ["oi", "Chỉ OI"], ["volume", "Chỉ khối lượng"]], () => st.mode, (v) => { st.mode = v; reload("heat"); })],
      key: (d) => [["Call wall", d.levels.call_walls.map((x) => nf(x, 0)).join(" / ") || "–"], ["Put wall", d.levels.put_walls.map((x) => nf(x, 0)).join(" / ") || "–"], ["Gamma flip", nf(d.levels.flip)], ["GWAP", nf(d.levels.gwap)], ["GEX ròng mỗi 1%", usd(d.levels.net_gex)]],
      draw: (b, d) => { heatChart(b, d, st.on); if (d.odd_oi.length) b.append(h("p", { class: "note", text: `OI thấp bất thường, có thể sai: ${d.odd_oi.join(", ")}.` })); },
      note: "Xanh là GEX dương, cam là GEX âm, ô càng đậm GEX càng lớn. Quy ước call dương, put âm là giả định về vị thế dealer, không phải số liệu thật của họ. Wall tính từ mọi kỳ hạn; flip là chỗ GEX ròng 0DTE đổi dấu giữa hai strike; GWAP là strike bình quân luỹ kế theo gamma × khối lượng 0DTE.",
      table: (d) => ({ head: ["Strike", "GEX lúc mở cửa", "GEX mới nhất"], rows: d.strikes.map((k, i) => [nf(k, 0), usd(d.grid[0][i]), usd(d.grid.at(-1)[i])]).reverse() }),
    }),
    card("vol", "Volatility Flow", "intra", {
      controls: [pick("Kỳ đáo hạn", [[0, "Kỳ gần nhất"], [1, "Kỳ thứ hai"], [2, "Kỳ thứ ba"]], () => st.exp, (v) => { st.exp = v; reload("intra"); })],
      key: (d) => { const l = (i) => [...d.rows].reverse().find((r) => r[i] != null)?.[i]; return [["IV", pct(l(2))], ["RV", pct(l(3))], ["Giá", nf(l(1))], ["Kỳ hạn", `${d.dte}DTE`]]; },
      draw: (b, d) => xyChart(b, { label: "IV và RV trong phiên", x: { fmt: clock, ticks: d.rows.filter((r) => r[0] % 1800 === 0).map((r) => [r[0], clock(r[0])]) }, panes: [
        { h: 150, fmt: (v) => pct(v, 0), tipFmt: pct, series: [{ name: "IV ATM", color: C.blue, pts: d.rows.map((r) => [r[0], r[2]]) }, { name: "RV 30 phút", color: C.orange, pts: d.rows.map((r) => [r[0], r[3]]) }] },
        { h: 80, title: "Giá", fmt: (v) => nf(v, 0), tipFmt: nf, series: [{ name: "Giá", color: C.ink, pts: d.rows.map((r) => [r[0], r[1]]) }] },
        { h: 70, title: "Hợp đồng call trừ put, cộng dồn", zero: true, fmt: big, series: [{ name: "Call − put", color: C.aqua, area: true, pts: d.rows.map((r) => [r[0], r[6]]) }] }] }),
      note: "IV lấy từ call và put gần giá nhất. Nguồn chỉ có IV từng nến cho 0DTE.",
      table: (d) => ({ head: ["Giờ", "Giá", "IV", "RV", "Call − put"], rows: d.rows.map((r) => [clock(r[0]), nf(r[1]), pct(r[2]), pct(r[3]), big(r[6])]) }),
    }),
    card("flow", "Flow Tracker", "intra", {
      key: (d) => { const s = (i) => (d.rows.some((r) => r[i] != null) ? d.rows.reduce((a, r) => a + (r[i] || 0), 0) : null), c = s(4), p = s(5); return [["Call", usd(c)], ["Put", usd(p)], ["P/C", c ? nf(p / c) : "–"]]; },
      draw: (b, d) => { if (d.rows.every((r) => r[4] == null)) return b.replaceChildren(h("p", { class: "empty", text: d.source_note || "Nguồn không có khối lượng." })); let c = 0, p = 0; const cum = d.rows.map((r) => r[4] == null ? [r[0], null] : [r[0], (c += r[4]) - (p += r[5])]); xyChart(b, { label: "Premium call và put", x: { fmt: clock, ticks: d.rows.filter((r) => r[0] % 1800 === 0).map((r) => [r[0], clock(r[0])]) }, panes: [
        { h: 190, fmt: usd, series: [{ name: "Premium call", type: "bar", color: C.blue, pts: d.rows.map((r) => [r[0], r[4]]) }, { name: "Premium put", type: "bar", color: C.orange, pts: d.rows.map((r) => [r[0], r[5]]) }] },
        { h: 90, title: "Call trừ put, cộng dồn", zero: true, fmt: usd, series: [{ name: "Call − put", color: C.aqua, area: true, pts: cum }] }] }); },
      note: "Ước tính bằng khối lượng × giá đóng nến, chỉ gồm các strike gần giá. Nguồn không cho biết lệnh là mua hay bán.",
      table: (d) => ({ head: ["Giờ", "Premium call", "Premium put"], rows: d.rows.map((r) => [clock(r[0]), usd(r[4]), usd(r[5])]) }),
    }),
    card("rank", "IV Rank", "hist", {
      controls: [pick("Số phiên", [[20, "20 phiên"], [60, "60 phiên"], [120, "120 phiên"]], () => st.lookback, (v) => { st.lookback = v; reload("hist"); })],
      key: (d) => { const l = d.rows.at(-1); return [["Rank", nf(d.rank, 1) + "%"], [`IV (${d.vol_index})`, pct(l[2])], ["IV 30 ngày ATM", pct(l[3])], ["RV", pct(l[4])]]; },
      draw: (b, d) => { const r = tail(d, st.lookback), dl = cat(r.map((x) => day(x[0]))); xyChart(b, { label: "IV Rank", x: { fmt: (i) => dl[Math.round(i)], ticks: r.map((x, i) => [i, day(x[0])]).filter((_, i) => i % Math.ceil(r.length / 7) === 0) }, panes: [
        { h: 150, min: 0, max: 100, fmt: (v) => nf(v, 0) + "%", tipFmt: (v) => nf(v, 1) + "%", bands: [[0, 20], [80, 100]], series: [{ name: "IV Rank", color: C.blue, pts: r.map((x, i) => [i, x[5]]) }] },
        { h: 120, title: "IV và RV", fmt: (v) => pct(v, 0), tipFmt: pct, series: [{ name: `IV theo ${d.vol_index}`, color: C.aqua, pts: r.map((x, i) => [i, x[2]]) }, { name: "IV 30 ngày ATM", color: C.magenta, pts: r.map((x, i) => [i, x[3]]) }, { name: `RV ${d.window} phiên`, color: C.orange, pts: r.map((x, i) => [i, x[4]]) }] }] }); },
      note: "Rank tính trên chỉ số vol 30 ngày vì có đủ 1 năm lịch sử. IV 30 ngày ATM là số tự tính, chỉ có khoảng một tháng và dài dần theo từng ngày chạy.",
      table: (d) => ({ head: ["Ngày", "Giá", "IV chỉ số", "IV30 ATM", "RV", "Rank"], rows: tail(d, st.lookback).map((r) => [r[0], nf(r[1]), pct(r[2]), pct(r[3]), pct(r[4]), nf(r[5], 1)]).reverse() }),
    }),
    card("vrp", "Volatility Risk Premium", "hist", {
      controls: [pick("Cửa sổ RV", [[10, "RV 10 phiên"], [20, "RV 20 phiên"], [30, "RV 30 phiên"]], () => st.window, (v) => { st.window = v; reload("hist"); })],
      key: (d) => [["IV trừ RV", pts(d.vrp)], ["Rank", nf(d.vrp_rank, 0) + "%"]],
      draw: (b, d) => { const r = tail(d, 150), dl = cat(r.map((x) => day(x[0]))); xyChart(b, { label: "Volatility Risk Premium", x: { fmt: (i) => dl[Math.round(i)], ticks: r.map((x, i) => [i, day(x[0])]).filter((_, i) => i % 22 === 0) }, panes: [
        { h: 160, fmt: (v) => pct(v, 0), tipFmt: pct, series: [{ name: "IV", color: C.blue, pts: r.map((x, i) => [i, x[2]]) }, { name: `RV ${d.window} phiên`, color: C.orange, pts: r.map((x, i) => [i, x[4]]) }] },
        { h: 110, title: "IV trừ RV (điểm)", zero: true, fmt: (v) => nf(v, 0), tipFmt: pts, series: [{ name: "Chênh lệch", color: C.aqua, area: true, pts: r.map((x, i) => [i, x[6]]) }] }] }); },
      table: (d) => ({ head: ["Ngày", "IV", "RV", "IV − RV"], rows: tail(d, 150).map((r) => [r[0], pct(r[2]), pct(r[4]), pts(r[6])]).reverse() }),
    }),
    card("skew", "Volatility Skew", "snap", {
      controls: [pick("Số kỳ hạn", [[2, "2 kỳ gần nhất"], [5, "5 kỳ gần nhất"]], () => st.skew, (v) => { st.skew = v; paint("skew"); })],
      key: (d) => near(d, 3).map((e) => [`${e.dte}DTE ATM`, pct(e.atm_iv)]),
      draw: (b, d) => { const lo = d.spot * 0.93, hi = d.spot * 1.07; xyChart(b, { label: "IV theo strike", x: { fmt: (v) => nf(v, 0), tip: (v) => `Strike ${nf(v, v % 1 ? 1 : 0)}`, min: lo, max: hi }, vrefs: [{ x: d.spot, label: `Giá ${nf(d.spot)}` }], panes: [{ h: 260, fmt: (v) => pct(v, 0), tipFmt: pct, series: near(d, st.skew).map((e, i) => ({ name: label(e), color: SLOTS[i], pts: e.strikes.map((k, j) => [k, e.iv[j]]).filter((p) => p[0] >= lo && p[0] <= hi) })) }] }); },
      note: "Bên trái giá dùng put, bên phải dùng call (option ngoài tiền).",
      table: (d) => { const e = d.expiries[0]; return { head: ["Strike", "Loại", `IV ${label(e)}`], rows: e.strikes.map((k, i) => [nf(k, 0), e.side[i] === "C" ? "Call" : "Put", pct(e.iv[i])]) }; },
    }),
    card("smile", "Volatility Smile", "snap", {
      key: (d) => { const e = d.expiries[0]; return [["Kỳ hạn", label(e)], ["ATM", pct(e.atm_iv)], ["Sai số khớp", `±${nf(e.fit_error)} điểm${e.fit_ok ? "" : ", kém tin cậy"}`]]; },
      draw: (b, d) => xyChart(b, { label: "IV theo delta", x: { fmt: (v) => nf(v * 100, 0), min: 0, max: 1, tip: (v) => v < 0.5 ? `${nf(v * 100, 0)}Δ put` : `${nf((1 - v) * 100, 0)}Δ call`, ticks: [[0.1, "10Δ put"], [0.25, "25Δ put"], [0.5, "ATM"], [0.75, "25Δ call"], [0.9, "10Δ call"]] }, panes: [{ h: 260, fmt: (v) => pct(v, 0), tipFmt: pct, series: [...near(d, 5).map((e, i) => ({ name: label(e), color: SLOTS[i], pts: e.smile })), { name: "", quiet: true, type: "dots", color: SLOTS[0], pts: d.expiries[0].smile_points || [] }] }] }),
      note: "Đường là smile đã khớp, chấm là báo giá thật của kỳ gần nhất.",
      table: (d) => ({ head: ["Kỳ hạn", "ATM", "Sai số khớp"], rows: d.expiries.map((e) => [label(e), pct(e.atm_iv), nf(e.fit_error)]) }),
    }),
    card("rr", "Risk Reversal / Butterfly", "snap", {
      key: (d) => { const e = d.expiries.find((x) => x.dte >= 25) || d.expiries.at(-1); return [["RR25", pts(e.rr25)], ["BF25", pts(e.bf25)], ["Kỳ hạn", label(e)]]; },
      draw: (b, d) => { const e = near(d, 10); xyChart(b, { label: "RR25 và BF25 theo kỳ hạn", x: { labels: cat(e.map((x) => x.dte + "d")), fmt: String }, panes: [{ h: 250, fmt: (v) => nf(v, 0), tipFmt: pts, series: [{ name: "RR25 (âm: put đắt hơn)", type: "bar", color: C.orange, dim: new Set(e.map((x, i) => x.fit_ok ? -1 : i)), pts: e.map((x, i) => [i, x.rr25]) }, { name: "BF25", color: C.blue, markers: true, pts: e.map((x, i) => [i, x.bf25]) }] }] }); },
      note: "Đơn vị là điểm vol. Cột mờ là kỳ hạn có smile khớp kém.",
      table: (d) => ({ head: ["Kỳ hạn", "RR25", "BF25", "Tin cậy"], rows: d.expiries.map((e) => [label(e), pts(e.rr25), pts(e.bf25), e.fit_ok ? "Có" : "Kém"]) }),
    }),
    card("term", "Term Structure", "snap", {
      key: (d) => [["Hình dạng", d.term_shape], ["Kỳ gần nhất", pct(d.expiries[0].atm_iv)], ["30 ngày", pct(d.iv30)]],
      draw: (b, d) => { const e = d.expiries.filter((x) => x.dte <= 125), m = Object.fromEntries(e.map((x) => [Math.sqrt(x.dte), label(x)])); xyChart(b, { label: "IV ATM theo kỳ hạn", x: { fmt: (v) => nf(v * v, 0), tip: (v) => m[v], ticks: e.map((x) => [Math.sqrt(x.dte), x.dte + "d"]) }, panes: [{ h: 250, fmt: (v) => pct(v, 0), tipFmt: pct, series: [{ name: "IV ATM", color: C.blue, markers: true, pts: e.map((x) => [Math.sqrt(x.dte), x.atm_iv]) }] }] }); },
      note: "Trục ngang giãn ở kỳ hạn ngắn để dễ đọc.",
      table: (d) => ({ head: ["Kỳ hạn", "IV ATM", "Forward"], rows: d.expiries.map((e) => [label(e), pct(e.atm_iv), nf(e.forward)]) }),
    }),
    card("move", "Expected Move", "snap", {
      key: (d) => { const m = d.expected_move; return m ? [["Biên độ", `±${nf(m.move)} (${pct(m.pct, 2)})`], ["Trên", nf(m.upper)], ["Dưới", nf(m.lower)]] : []; },
      draw: (b, d) => { const m = d.expected_move; if (!m) return b.replaceChildren(h("p", { class: "empty", text: "Chưa có giá trong phiên." })); xyChart(b, { label: "Giá trong biên độ kỳ vọng", x: { fmt: clock, ticks: m.path.filter((p) => p[0] % 1800 === 0).map((p) => [p[0], clock(p[0])]) }, panes: [{ h: 250, fmt: (v) => nf(v, 0), tipFmt: nf, min: m.lower - m.move * 0.2, max: m.upper + m.move * 0.2, refs: [{ y: m.upper, label: `Trên ${nf(m.upper)}` }, { y: m.ref, label: `Mốc ${nf(m.ref)}` }, { y: m.lower, label: `Dưới ${nf(m.lower)}` }], series: [{ name: "Giá", color: C.blue, pts: m.path }] }] }); },
      note: "Giá mở cửa × IV ATM kỳ gần nhất × √(1/252): biên độ một phiên theo giá option, không phải dự báo.",
      table: (d) => { const m = d.expected_move || {}; return { head: ["Mức", "Giá"], rows: [["Trên", nf(m.upper)], ["Mốc", nf(m.ref)], ["Dưới", nf(m.lower)]] }; },
    }),
    card("surf", "Volatility Surface", "snap", {
      key: (d) => [["Từ", d.surface.dte[0] + "d"], ["đến", d.surface.dte.at(-1) + "d"]], note: "Kéo chuột hoặc bấm vào hình rồi dùng phím mũi tên để xoay.",
      draw: (b, d) => surface(b, d.surface, st.view),
      table: (d) => { const s = d.surface, ix = s.strikes.map((_, i) => i).filter((i) => i % 5 === 0); return { head: ["Kỳ hạn", ...ix.map((i) => nf(s.strikes[i], 0))], rows: s.dte.map((t, j) => [t + "d", ...ix.map((i) => pct(s.iv[j][i]))]) }; },
    }),
  ];
  const alerts = h("div");
  const SEV = { critical: "Khẩn", warn: "Chú ý", info: "Tin" };
  cards.trig = { el: null, body: alerts, k: h("p"), src: "trig", draw: (b, d) => {
    const row = (e, old) => h("li", {}, h("time", { text: old ? `${day(e.time.slice(0, 10))} ${e.time.slice(11, 16)}` : e.time.slice(11, 16) }), h("span", { class: "sev " + e.severity, text: SEV[e.severity] }), h("span", { text: e.message + (e.estimate ? " (ước lượng)" : "") }));
    const list = [...d.events.map((e) => row(e)), ...d.older.map((e) => row(e, true))];
    const wasOpen = b.querySelector("details")?.open;
    b.replaceChildren(
      h("ul", { class: "alerts" }, ...(list.length ? list : [h("li", {}, h("span", { text: d.last_tick ? "Chưa có trigger nào bắn." : "Bộ trigger chạy mỗi 5 phút trong giờ giao dịch, chưa có lần chạy nào." }))])),
      h("details", { open: !!wasOpen }, h("summary", { text: `Trạng thái ${new Set(d.rules.map((r) => r.id)).size} luật${d.last_tick ? ", chạy lúc " + d.last_tick.slice(11, 16) + " New York" : ""}` }),
        h("div", { class: "scroll", tabindex: 0 }, h("table", {}, h("thead", {}, h("tr", {}, ...["Luật", "Mức", "Trạng thái", "Ngưỡng đã kiểm"].map((x) => h("th", { text: x })))), h("tbody", {}, ...d.rules.map((r) => h("tr", {}, h("td", { text: r.name + ({ up: ", phía trên", down: ", phía dưới", call: ", call", put: ", put" }[r.side] || "") }), h("td", { text: SEV[r.severity] }), h("td", { text: r.status }), h("td", { text: r.verified ? "Có" : "Chưa" })))))),
        d.skew_days < 15 ? h("p", { class: "note", text: `Luật RR25 và BF25 cần 15 phiên lịch sử, hiện có ${d.skew_days}.` }) : null));
  } };
  const alertBox = h("section", { class: "card wide", "aria-label": "Trigger" }, h("h2", { text: "Trigger" }), alerts);

  const head = h("header", {}, h("h1", { text: "Volatility và Heat Tracker" }), seg("Mã", [["QQQ", "QQQ"], ["SPY", "SPY"], ["GLD", "GLD"]], () => st.ticker, (v) => {
    st.ticker = v; gen++;
    for (const k in data) delete data[k];
    for (const k in errs) delete errs[k];
    Object.keys(cards).forEach((id) => { cards[id].k.replaceChildren(); paint(id); });
    showStatus(); all();
  }), status);
  root.replaceChildren(h("link", { rel: "stylesheet", href: HERE + "style.css" }), h("div", { class: "wrap" }, head, h("div", { class: "grid" }, list[0], alertBox, ...list.slice(1))));

  let w = 0;
  const ro = new ResizeObserver(([e]) => { if (Math.abs(e.contentRect.width - w) > 4) { w = e.contentRect.width; Object.keys(cards).forEach((id) => data[cards[id].src] && paint(id)); } });
  ro.observe(host);
  Object.keys(cards).forEach(paint);
  all();
  timer = setInterval(() => { if (!document.hidden) all(); }, 60000);
  return { destroy() { gen++; clearInterval(timer); ro.disconnect(); root.replaceChildren(); } };
}
