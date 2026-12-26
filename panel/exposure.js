// Trang Exposure: thanh theo strike, Key Levels, bảng IV Rank và hai mặt 3D.
import { C, h, s, nf, pct, rankText, because, scope, strike, short, cash, day, dte, icon, pick, seg, svg, text, seg2 } from "./kit.js";
import { surface } from "./surface3d.js";
import { greekMarks, expoEst, nearRows } from "./indicators/exposure.js";

const GREEKS = [["gex", "GEX"], ["dex", "DEX"], ["vex", "VEX"], ["chex", "CHEX"]];
const UNIT = { gex: "USD per 1% move", dex: "USD delta", vex: "USD per vol point", chex: "delta per day, written with $ like the reference" };
const AXIS = 442, LEN = 378, PITCH = 14.25, TOP = 8;
let uid = 0;

const ramp = (id, col, left) => s("linearGradient", { id, x1: left ? 1 : 0, x2: left ? 0 : 1, y1: 0, y2: 0 }, [[0, 0.95], [0.3, 0.55], [0.65, 0.22], [1, 0.04]].map(([o, a]) => s("stop", { offset: o, "stop-color": col, "stop-opacity": a })));

// Thanh ngang theo strike. Trả svg; box là phần tử chứa để đặt tooltip.
export function bars(box, d) {
  const id = "ex" + ++uid, rows = nearRows(d).reverse(), n = rows.length, usd = d.unit === "usd", money = (v) => cash(v, { plus: true, usd });
  const H = 743, pitch = Math.min(PITCH, 727 / n), y = (i) => TOP + pitch * (i + 0.5), bh = pitch * 0.653;
  const yOf = (k) => { const i = rows.findIndex((r) => r[0] <= k); if (i < 0) return null; if (i === 0) return rows[0][0] === k ? y(0) : null; const a = rows[i - 1][0], b = rows[i][0]; return y(i - 1) + ((a - k) / (a - b)) * pitch; };
  const net = rows.map((r) => r[1] + r[2]), max = Math.max(1, ...net.map(Math.abs)), len = (v) => (Math.abs(v) / max) * LEN;
  const M = greekMarks(d), el = svg(963, H, `Net ${d.greek.toUpperCase()} by strike, ${d.ticker}`);
  el.setAttribute("tabindex", "0");
  const near = net.length ? rows.reduce((m, r, i) => (Math.abs(r[0] - d.spot) < Math.abs(rows[m][0] - d.spot) ? i : m), 0) : 0;
  el.append(s("defs", {}, ramp(id + "p", C.call, false), ramp(id + "n", C.put, true)), s("rect", { x: 58, y: y(near) - pitch / 2, width: 897, height: pitch, fill: "rgba(232,236,244,.07)" }));
  const focus = s("rect", { x: 58, width: 897, height: pitch, fill: "rgba(232,236,244,.05)", visibility: "hidden" });
  el.append(focus, seg2(AXIS, TOP, AXIS, TOP + pitch * n, "rgba(232,236,244,.3)", 1, "1,3"));
  const edge = {};
  if (M.cr) edge[M.cr] = C.call;
  if (M.ps) edge[M.ps] = C.put;
  if (M.wall) edge[M.wall] = C.wall; // trùng strike thì lấy màu wall
  rows.forEach((r, i) => {
    el.append(text(50, y(i) + 3.3, strike(r[0]), { "text-anchor": "end", style: edge[r[0]] ? `fill:${edge[r[0]]};font-weight:700` : null }));
    const v = net[i], w = len(v), hot = edge[r[0]];
    if (w > 0.3) el.append(s("rect", { x: v > 0 ? AXIS : AXIS - w, width: w, y: y(i) - bh / 2, height: bh, rx: Math.min(2, w / 2), fill: `url(#${id}${v > 0 ? "p" : "n"})`, stroke: hot || null, "stroke-width": hot ? 1.2 : null }));
  });
  // Mức và nhãn: nhãn phải xếp từ trên xuống, cách nhau ít nhất 12.
  // Nhãn theo greek đang xem; flip không có (mẫu ghi "—") thì không có nhãn flip.
  // Wall trùng CR hay PS thì mẫu ghi cả hai nhãn, wall nằm dưới 12; trùng PS thì cả hai ở bên trái (đọc 26/12/2026, phiên 10/12).
  const marks = [[M.cr, "CALL RESISTANCE", C.call, AXIS, 955, "5,4"], [M.ps, "PUT SUPPORT", C.put, 58, AXIS, "5,4"], [M.wall, M.wallName, C.wall, 58, 955, "5,4"], [M.flip, M.flipName, C.flip, 58, 955, "5,4"], [d.spot, "SPOT", C.ink2, 58, 955, "2,4"]]
    .map((m) => [...m, m[0] == null ? null : yOf(m[0])]).filter((m) => m[6] != null).sort((a, b) => a[6] - b[6]);
  const last = { left: -99, right: -99 };
  // Vẽ hết các đường trước rồi mới tới chữ: nhãn bị đẩy xuống vì mức sát nhau (CHEX: flip 678.55, CR 678, spot 677.99)
  // vẫn có viền tối che đường, không bị đường nét đứt cắt ngang.
  for (const [, name, col, x0, x1, dash, yy] of marks) el.append(seg2(x0, yy, x1, yy, name === "SPOT" ? "#e8ecf4" : col, name === "SPOT" ? 1.2 : 1, dash));
  for (const [v, name, col, , , , yy] of marks) {
    const spot = name === "SPOT", left = name === "PUT SUPPORT" || (name === M.wallName && v === M.ps), at = left ? "left" : "right", ly = (last[at] = Math.max(yy - 4, last[at] + 12));
    const label = `${name} ${spot || name === M.flipName ? nf(v) : strike(v)}`;
    // Nhãn bị đẩy khỏi chỗ của nó thì nằm đè lên đường mức khác: lót nền tối (chữ mono rộng khoảng 6,65 mỗi ký tự).
    if (ly > yy - 3.5) el.append(s("rect", { x: left ? 61 : 955 - label.length * 6.65 - 3, y: ly - 9, width: label.length * 6.65 + 6, height: 12, fill: "#0a0b0f" }));
    el.append(text(left ? 64 : 955, ly, label, { "text-anchor": left ? "start" : "end", style: `fill:${col};letter-spacing:.76px;paint-order:stroke;stroke:#0a0b0f;stroke-width:3px` }));
  }
  // Rê chuột hoặc phím mũi tên để đọc từng strike
  const vx = seg2(0, TOP, 0, TOP + pitch * n, "rgba(232,236,244,.35)", 1, "3,3", { visibility: "hidden" }), hx = seg2(58, 0, 955, 0, "rgba(232,236,244,.35)", 1, "3,3", { visibility: "hidden" });
  const chip = s("g", { visibility: "hidden" }, s("rect", { x: 14, y: -8, width: 40, height: 16, rx: 3, fill: "#1b2130" }), text(50, 3.3, "", { "text-anchor": "end", style: `fill:${C.ink}` }));
  const tip = h("div", { class: "tip", hidden: true });
  el.append(vx, hx, chip);
  let at = null;
  const show = (i, mx) => {
    at = i;
    const on = i != null, r = rows[i];
    for (const e of [focus, vx, hx, chip]) e.setAttribute("visibility", on ? "visible" : "hidden");
    tip.hidden = !on;
    if (!on) return;
    focus.setAttribute("y", y(i) - pitch / 2);
    for (const k of ["y1", "y2"]) hx.setAttribute(k, y(i));
    for (const k of ["x1", "x2"]) vx.setAttribute(k, mx);
    chip.setAttribute("transform", `translate(0,${y(i)})`);
    chip.lastChild.textContent = strike(r[0]);
    // Một dòng như mẫu: "$678 net +$120.1M | Net Call +$182.7M | Net Put −$62.6M"
    tip.replaceChildren(`$${strike(r[0])} net ${money(net[i])} | `, h("span", { class: "c", text: `Net Call ${money(r[1])}` }), " | ", h("span", { class: "p", text: `Net Put ${money(r[2])}` }));
    const b = el.getBoundingClientRect(), k = b.width / 963, w = tip.offsetWidth;
    tip.style.left = Math.max(0, mx * k + (mx > 700 ? -w - 14 : 14)) + "px";
    tip.style.top = Math.min(b.height - tip.offsetHeight, Math.max(0, y(i) * k + 10)) + "px";
  };
  el.onpointermove = (e) => { const b = el.getBoundingClientRect(), k = b.width / 963, i = Math.floor(((e.clientY - b.top) / k - TOP) / pitch); show(i >= 0 && i < n ? i : null, Math.min(955, Math.max(58, (e.clientX - b.left) / k))); };
  el.onpointerleave = el.onblur = () => show(null);
  el.onkeydown = (e) => { const j = { ArrowUp: -1, ArrowDown: 1 }[e.key]; if (!j) return; e.preventDefault(); show(Math.min(n - 1, Math.max(0, at == null ? near : at + j)), AXIS + 60); };
  box.replaceChildren(el, tip);
}

const GNAME = { gex: "Gamma", dex: "Delta", vex: "Vanna", chex: "Charm" };
export function levelTiles(d) {
  // Server cũ chưa có greek_levels thì dùng mức GEX như trước.
  // greek_levels_0dte là null khi phiên đó không có 0DTE: để "—", không mượn mức GEX.
  const old = (L) => (L ? { call_resistance: L.call_resistance, put_support: L.put_support, flip: L.gamma_flip, wall: L.gamma_wall } : {});
  const a = d.greek_levels || old(d.levels), z = d.greek_levels_0dte || ("greek_levels_0dte" in d ? {} : old(d.levels_0dte)), g = GNAME[d.greek] || "Gamma", f = (v) => (v == null ? "—" : "$" + strike(v));
  // Mức có cộng khối lượng ước lượng thì cạnh giá luôn có chữ "est."
  const tile = (name, v, k, date) => h("div", { class: "lvl", style: `--k:${k}` }, h("span", { text: name }), h("strong", {}, f(v), (date ? d.estimated_0dte : d.estimated) ? h("small", { style: "display:inline;margin-left:6px", text: "est." }) : null), date ? h("small", { text: d.front }) : null);
  const B = d.greek_balance || d.balance, [p, n] = [B[0], Math.abs(B[1])], usd = d.unit ? d.unit === "usd" : d.greek !== "chex";
  return [h("div", { class: "levels" }, tile("Call Resistance", a.call_resistance, C.call), tile("Put Support", a.put_support, C.put), tile(`${g} Flip`, a.flip, C.flip), tile(`${g} Wall`, a.wall, C.wall),
    tile("Call Res 0DTE", z.call_resistance, C.call, 1), tile("Put Sup 0DTE", z.put_support, C.put, 1), tile(`${g} Flip 0DTE`, z.flip, C.flip, 1), tile(`${g} Wall 0DTE`, z.wall, C.wall, 1)),
  h("div", { class: "bal" }, h("span", { text: "Dealer balance" }), h("b", {}, h("span", { class: "c", text: cash(p, { plus: true, usd }) }), " / ", h("span", { class: "p", text: cash(-n, { usd }) }))),
  h("div", { class: "split", role: "img", "aria-label": `Positive share ${nf((p / (p + n || 1)) * 100, 0)}%` }, h("i", { style: `flex:${p};background:${C.call}` }), h("i", { style: `flex:${n};background:${C.put}` }))];
}

function rankTable(d) {
  const r = d.rows.slice(-8), out = r.slice(-7).map((v, i, a) => { const prev = r[r.length - a.length + i - 1]; return { v, col: !prev || i === 0 || v[5] === prev[5] ? C.flip : v[5] > prev[5] ? C.call : C.put }; }).reverse();
  return h("table", { class: "rank" }, h("thead", {}, h("tr", {}, ["Date", "IV Rank", "EOD Price"].map((t) => h("th", { text: t })))), h("tbody", {}, out.map(({ v, col }) => h("tr", {}, h("td", { text: day(v[0]) }),
    h("td", {}, h("span", { class: "m" }, h("i", { style: `width:${Math.max(0, v[5] || 0)}%;background:${col}` })), h("span", { text: v[5] == null ? "–" : nf(v[5], 1) + "%" })), h("td", { text: "$" + nf(v[1]) })))));
}

export function exposure(app) {
  const st = { greek: "gex", exp: "all", est: false, map: "gex", kind: "gamma", v1: { yaw: -0.72, pitch: 0.5, zoom: 1 }, v2: { yaw: -0.72, pitch: 0.5, zoom: 1 } };
  const A = app.module, E = "/api/gex/", plain = (v) => (Math.abs(v) >= 1000 ? short(v, false, "") : nf(v, Math.abs(v) < 0.1 ? 4 : 3));
  const keys = A("Key Levels", { height: 330, follow: true, draw: (b, d) => b.replaceChildren(...levelTiles(d)), about: "Levels follow the greek picked above: walls and flip come from its net exposure by strike, and the 0DTE row uses the front expiry only. Calls count as positive and puts as negative for the dealer: an assumption, not reported positions." });
  const EST_ABOUT = "Off by default. Adds 0DTE volume estimated from the price path to the GEX of QQQ 0DTE and All expiries while the market is open, because the source has no volume per contract. Still below 95% against the reference display.";
  const estBtn = h("button", { type: "button", "aria-pressed": "false", title: EST_ABOUT, text: "Ước lượng khối lượng (chỉ QQQ)", onclick: () => { st.est = !st.est; estBtn.setAttribute("aria-pressed", String(st.est)); main.reload(); } }), estSay = h("span", { class: "sub", role: "status" }); // bật mà không cộng thì chữ cạnh nút nói vì sao
  let which; // nút chọn kỳ hạn: nguồn thiếu kỳ thì ghi "1/16 expiries" thay cho "All expiries"
  const main = A("Exposure by strike", { height: 743, bare: true, url: (t) => `${E}exposure?ticker=${t}&greek=${st.greek}&exp=${st.exp}${st.est ? "&est=1" : ""}`, date: true,
    draw: (b, d) => { bars(b, d); keys.show(d); which.redraw(); which.title = d.source_note || ""; estSay.textContent = expoEst(d, st.est).replace("· ", ""); }, reset: (error) => keys.show(null, error),
    head: (m) => [h("div", { class: "half" }, seg("Greek", GREEKS, () => st.greek, (v) => { st.greek = v; m.load(); })), h("span", { class: "live", title: "Refreshes every minute; the time of the numbers is in the bar at the top. SPY and GLD, 3 to 45 days out: gamma at strikes divisible by 5 is adjusted to match the reference display, not a pure Black-Scholes gamma. While the market is open, QQQ from 1 day out and SPY from 8 days out use a closer adjustment, with settings learned on Dec 23, 2026 and checked on Dec 24, 2026, so it can be off on other days. Only GEX of expiries 8 or more days out matched the reference display above 95%, on one session; the Expiry button's tooltip has the score of the group you picked." }, h("i"), "LIVE"),
      h("div", { class: "ctl half" }, m.date, (which = pick("Expiry", () => [["all", scope(m.data, "All expiries")], ...(m.data?.expiries || []).map((e) => [e.exp, dte(e)])], () => st.exp, (v) => { st.exp = v; m.load(); })), m.symbol)],
    about: `Units: ${GREEKS.map(([k, n]) => `${n} ${UNIT[k]}`).join(", ")}.` });
  const again = h("button", { type: "button", class: "refresh", "aria-label": "Refresh", html: icon.refresh, onclick: () => main.reload() });
  main.querySelector(".head").after(h("div", { class: "est" }, h("div", { class: "seg", role: "group", "aria-label": "Estimate" }, estBtn), estSay, again));
  const rank = A("IV Rank", { height: 265, symbol: false, url: (t) => `/api/vol/history?ticker=${t}&lookback=60&window=20`, draw: (b, d) => b.replaceChildren(rankTable(d), ...(d.rank == null && d.note ? [h("p", { class: "hint", text: because(d.note, /IV Rank/).join(" ") })] : [])),
    note: (d) => h("span", { class: "sub right", text: `${d.rank == null ? rankText(d) : nf(d.rank, 1) + "%"} · IV ${pct(d.rows.at(-1)[7])}` }) });
  const map = A("Exposure Surface", { height: 645, date: true, url: (t) => `${E}surface?ticker=${t}&kind=${st.map}`,
    tools: (m) => [seg("Greek", GREEKS, () => st.map, (v) => { st.map = v; m.load(); }), m.date],
    draw: (b, d) => surface(b, { z: d.z, xs: d.strikes.map(Math.round), ys: d.dte, diverging: true, height: 645, fmt: (v) => cash(v, { plus: true, usd: d.unit ? d.unit === "usd" : st.map !== "chex" }), label: `${st.map.toUpperCase()} by strike and expiry` }, st.v1),
    about: "Net exposure per 1 point of strike, so sparse far expiries compare with dense near ones. Colour and height use a square-root scale." });
  const greek = A("Greek Surface", { height: 645, date: true, url: (t) => `${E}surface?ticker=${t}&kind=${st.kind}`,
    tools: (m) => [m.date, pick("Greek", () => [["gamma", "Gamma"], ["delta", "Delta"], ["vega", "Vega"], ["vanna", "Vanna"], ["charm", "Charm"], ["iv", "IV"]], () => st.kind, (v) => { st.kind = v; m.load(); })],
    draw: (b, d) => surface(b, { z: d.z, xs: d.strikes.map(Math.round), ys: d.dte, height: 645, fmt: plain, label: `${st.kind} of one call by strike and expiry` }, st.v2), about: "Greek of one call option. Charm is per year." });
  return [h("div", { class: "stack" }, h("div", { class: "expo" }, main, h("div", { class: "side" }, keys, rank)), h("div", { class: "two" }, map, greek))];
}
