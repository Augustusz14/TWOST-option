// Khung trang: thanh trên, menu nổi, điều hướng và nạp dữ liệu cho các thẻ.
import { h, icon, pick, symbol, empty, card, closeMenus } from "./kit.js";
import { stamp, sourceTable } from "./sources.js";
import { volatility } from "./vol.js";
import { exposure } from "./exposure.js";
import { charts, alerts } from "./terminal.js";

const HERE = new URL(".", import.meta.url).href, TICKERS = ["QQQ", "SPY", "GLD"];
const FONTS = "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Fragment+Mono&family=Hanken+Grotesk:wght@400;500;600;700&display=swap";
const PAGES = {
  charts: { build: charts, bare: true },
  exposure: { build: exposure, title: "Exposure", lead: "Live dealer exposure by strike — hover a bar for its call/put split." },
  volatility: { build: volatility, title: "Volatility", lead: "Intraday premium flow, dealer drift and the vol gap, through the session." },
  triggers: { build: alerts, title: "Triggers", lead: "Rules checked every five minutes of the session, and what fired." },
};

export function mount(host, { base = "", route = true } = {}) {
  const root = host.shadowRoot || host.attachShadow({ mode: "open" });
  if (!document.querySelector(`link[href="${FONTS}"]`)) document.head.append(h("link", { rel: "stylesheet", href: FONTS }));
  const app = { ticker: "QQQ", status, api, module, tickers: TICKERS, symbol: box, onTicker: null, sources: null };
  let mods = [], live = [], page = "", inflight = new Map(), quote = null, gx = null, origin = "";

  // Hai thẻ cùng cần một địa chỉ thì chỉ gọi một lần.
  function api(url) {
    if (!inflight.has(url)) {
      const job = fetch(base + url).then(async (r) => { const j = await r.json(); if (!r.ok) throw new Error(j.error || `Error ${r.status}`); return j; }, () => { throw new Error("Local server not reachable. Run start.bat in the option folder."); });
      inflight.set(url, job);
      const done = () => setTimeout(() => { inflight.delete(url); draw(); }, 1500);
      job.then(done, done);
    }
    return inflight.get(url);
  }
  function setTicker(t) {
    app.ticker = t; quote = gx = null; // số của mã cũ không được đứng dưới tên mã mới
    for (const i of root.querySelectorAll(".sym")) i.value = t;
    live.forEach((m) => { m.data = null; m.load(); });
    app.onTicker?.();
    draw();
  }
  function box() { return symbol(TICKERS, () => app.ticker, setTicker); }

  // Một thẻ: tự nạp dữ liệu, giữ số cũ khi nạp lỗi, vẽ lại khi đổi lựa chọn.
  function module(title, o) {
    const m = { title, data: null, error: "", turn: 0 };
    mods.push(m);
    const body = h("div", { class: "plot" }), slots = { note: h("span", { hidden: true }), sub: h("div", { hidden: true }) }, from = h("p", { class: "from", hidden: true }); // from: nguồn và giờ của thẻ, nằm trong lề dưới nên không đổi chiều cao thẻ
    m.date = o.date ? pick("Date", () => [["now", !m.data && m.error ? "–" : today(m.data?.option_time)]], () => "now", () => {}, { cls: "date", chevron: false }) : null;
    if (m.date) m.date.firstChild.title = "This card shows the latest session.";
    m.symbol = o.symbol === false || o.follow ? null : box();
    m.paint = () => {
      const d = m.data, held = body.contains(root.activeElement); // đang đọc hình bằng phím mà số mới về thì tiêu điểm ở lại hình
      from.hidden = !d; from.textContent = d ? stamp(d) : ""; from.title = d?.source_note || "";
      if (!d) { m.date?.redraw(); slots.note.hidden = slots.sub.hidden = true; o.reset?.(m.error); return body.replaceChildren(m.error ? empty(m.error, o.height) : wait(o.height)); }
      slots.note.replaceChildren(...[o.note?.(d)].filter(Boolean)); slots.note.hidden = !slots.note.childNodes.length;
      slots.sub.replaceChildren(...[o.sub?.(d)].filter(Boolean)); slots.sub.hidden = !o.sub;
      try { if (o.draw(body, d) === false) body.replaceChildren(empty("No data for this selection.", o.height)); } catch (e) { console.error(e); body.replaceChildren(empty("This card could not be drawn.", o.height)); }
      m.date?.redraw();
      if (held) body.querySelector('[tabindex="0"]')?.focus({ preventScroll: true });
      if (d.option_time) status(d.option_time, d);
    };
    m.load = async () => {
      if (!o.url) return;
      const turn = ++m.turn, url = o.url(app.ticker);
      if (!m.data) m.paint();
      try { const d = await api(url); if (turn !== m.turn) return; m.data = d; m.error = ""; } catch (e) { if (turn !== m.turn) return; m.error = e.message; if (m.data) { from.textContent = `${stamp(m.data)} · not refreshed: ${m.error}`; return body.setAttribute("data-stale", ""); } }
      body.removeAttribute("data-stale");
      m.paint();
    };
    const tools = o.tools?.(m) || [];
    if (m.symbol && !o.head) tools.push(m.symbol);
    const el = o.bare ? h("section", { class: "card", "aria-label": title }, h("div", { class: "head" }, o.head(m)), body)
      : card(title, { note: slots.note, right: null, controls: tools, wrap: o.wrap, sub: o.sub ? slots.sub : null }, body);
    slots.note.className = "slot"; slots.sub.className = "slotsub";
    el.append(from);
    if (o.about) el.querySelector("h2")?.setAttribute("title", o.about);
    el.show = (d, error = "") => { m.data = d; m.error = error; m.paint(); };
    el.reload = m.load;
    if (o.url) { live.push(m); m.load(); } else m.paint();
    return el;
  }
  const wait = (height) => h("div", { class: "wait", style: `height:${height}px`, role: "status", "aria-label": "Loading" }, Array.from({ length: 44 }, (_, i) => h("i", { style: `height:${18 + 62 * Math.abs(Math.sin(i * 1.7) * Math.cos(i * 0.6))}%` })));
  const today = (iso) => { const [y, mo, d] = (iso || new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(new Date())).slice(0, 10).split("-"); return `${d}/${mo}/${y}`; };

  // ---------- Thanh trên ----------
  const market = h("span"), feed = h("button", { type: "button", "aria-haspopup": "dialog", "aria-expanded": "false" });
  // Bảng nguồn và giờ của mọi loại số đang có trên trang, mở từ ô trạng thái. Trang chart tự đưa danh sách (app.sources), trang khác lấy theo thẻ.
  const origins = h("div", { class: "sources", role: "dialog", "aria-label": "Source and time of every number on this page", tabindex: -1, hidden: true });
  const listed = () => app.sources?.() || mods.map((m) => [m.title, m.data, m.error]);
  const tell = (on) => { origins.hidden = !on; feed.setAttribute("aria-expanded", String(on)); if (on) origins.replaceChildren(sourceTable(listed())); };
  feed.onclick = (e) => { e.stopPropagation(); closeMenus(); shut(); tell(origins.hidden); if (!origins.hidden) origins.focus(); };
  origins.onclick = (e) => e.stopPropagation();
  origins.onkeydown = (e) => { if (e.key === "Escape") { tell(false); feed.focus(); } };
  // d: câu trả lời của máy chủ. Số GEX có giờ riêng (gex_time); câu trả lời không có giờ đó thì giữ giờ GEX của thẻ khác trên cùng trang. volume_time null nghĩa là nguồn không có khối lượng option: không ghi phần Volume.
  function status(iso, d) { if (iso) quote = Date.parse(iso); if (d) { origin = d.source || origin; if (d.gex_time) gx = { gex: Date.parse(d.gex_time), vol: d.volume_time ? Date.parse(d.volume_time) : null, source: d.source, note: d.source_note }; } draw(); }
  function draw() {
    if (!origins.hidden) tell(true);
    const p = Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", weekday: "short", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).formatToParts(new Date()).map((x) => [x.type, x.value]));
    const t = +p.hour * 60 + +p.minute, open = !["Sat", "Sun"].includes(p.weekday) && t >= 570 && t < 960, late = quote ? Math.max(0, Math.round((Date.now() - quote) / 60000)) : null;
    market.className = open ? "ok" : ""; market.replaceChildren(h("i"), open ? "OPEN" : "CLOSED");
    const age = (ms) => Math.max(0, Math.round((Date.now() - ms) / 60000)), hm = (ms) => new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(ms);
    // Vừa mở cửa mà nguồn chưa có khung của hôm nay thì số vẫn là của phiên trước: ghi đúng như vậy thay vì "GEX 1051m".
    const ny = (ms) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(ms), now = (ms) => open && ny(ms) === ny(Date.now());
    if (gx) {
      const g = age(gx.gex), v = gx.vol, on = now(gx.gex);
      feed.className = !open || g <= 5 ? "ok" : "bad";
      feed.replaceChildren(h("i"), (on ? `GEX ${g <= 1 ? "live" : g + "m"}` : `Last session · GEX ${hm(gx.gex)}`) + (v == null ? "" : ` · Volume ${on ? age(v) + "m" : hm(v)}`));
      feed.title = `GEX from ${gx.source} at ${hm(gx.gex)} ET${v == null ? "" : `; option volume at ${hm(v)} ET`}.${gx.note ? ` Note: ${gx.note.replace(/\.$/, "")}.` : ""}`;
      return;
    }
    feed.className = late == null ? "" : late <= 25 ? "ok" : "bad";
    feed.replaceChildren(h("i"), late == null ? (inflight.size ? "Loading…" : "No data") : now(quote) ? `Delayed ${late}m` : "Last session");
    feed.title = `Age of the newest option numbers${origin ? ` from ${origin}` : ""}.`;
  }
  const bar = h("header", { class: "bar" }, h("div", { class: "brand", html: icon.brand }, h("span", { text: "OPTION DESK" })), h("div", { class: "pills" }, h("div", { class: "pill" }, market, feed), h("span", { class: "tag", text: "Local" })), origins);

  // ---------- Menu nổi ----------
  const main = h("main"), pop = h("div", { class: "pop", hidden: true });
  const go = (p) => { if (!pop.hidden) { shut(); market2.focus(); } if (route) location.hash = p; else show(p); };
  const item = (p, ic, name, on) => h("button", { type: "button", "data-p": p, html: icon[ic], onclick: on || (() => go(p)) }, h("span", { text: name }));
  const market2 = item("market", "data", "Market Data", (e) => { e.stopPropagation(); closeMenus(); tell(false); pop.hidden = !pop.hidden; market2.setAttribute("aria-expanded", String(!pop.hidden)); if (!pop.hidden) pop.querySelector("button").focus(); });
  market2.setAttribute("aria-haspopup", "menu"); market2.setAttribute("aria-expanded", "false");
  const shut = () => { pop.hidden = true; market2.setAttribute("aria-expanded", "false"); };
  // Menu nhỏ dùng được bằng phím: mở ra là đứng ở mục đầu, mũi tên đổi mục, Escape đóng và trả về nút.
  pop.onkeydown = (e) => { const b = [...pop.children], i = b.indexOf(root.activeElement), j = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: b.length - 1 }[e.key]; if (j != null) { e.preventDefault(); b[(j + b.length) % b.length].focus(); } if (e.key === "Escape") { shut(); market2.focus(); } };
  pop.append(item("exposure", "expo", "Exposure"), item("volatility", "vol", "Volatility"));
  const dock = h("nav", { class: "dock", "aria-label": "Pages" }, pop, item("charts", "chart", "Terminal"), market2, item("triggers", "bell", "Triggers"));

  function show(p) {
    p = PAGES[p] ? p : "charts";
    if (p === page) return;
    page = p; main.toggleAttribute("data-bare", !!PAGES[p].bare); gx = null; live.forEach((m) => m.turn++); live = []; mods = []; app.onTicker = app.sources = null; tell(false); app.stop?.(); app.stop = null;
    const { build, title, lead, bare } = PAGES[p];
    for (const b of dock.querySelectorAll("button")) b.toggleAttribute("aria-current", false);
    for (const b of dock.querySelectorAll("button")) if (b.dataset.p === p || (b.dataset.p === "market" && ["exposure", "volatility"].includes(p))) b.setAttribute("aria-current", "page");
    main.replaceChildren(...(bare ? [] : [h("h1", { text: title }), h("p", { class: "lead", text: lead })]), ...build(app));
    scrollTo?.(0, 0);
  }
  const fromHash = () => show(location.hash.slice(1).split("?")[0]);
  const away = () => { closeMenus(); shut(); tell(false); };
  const css = h("link", { rel: "stylesheet", href: HERE + "theme.css" });
  root.replaceChildren(css, bar, dock, main); // màn rộng thì menu nằm trên thanh trên, nên phím Tab tới menu trước nội dung
  root.addEventListener("click", away);
  if (route) addEventListener("hashchange", fromHash);
  css.onload = () => (route ? fromHash() : show("exposure"));
  draw();
  const beat = setInterval(() => { draw(); if (!document.hidden) { live.forEach((m) => m.load()); app.tick?.(); } }, 60000);
  return { destroy() { clearInterval(beat); app.stop?.(); removeEventListener("hashchange", fromHash); root.replaceChildren(); } };
}
