// Trang chart: nến, các indicator trên chart, công cụ vẽ, replay và các khung bên phải. Kèm trang Triggers.
import { C, h, nf, pct, strike, scope, short, cash, clock, dayOf, dateKey, day, icon, pick, actions, closeMenus } from "./kit.js";
import { COLORS, inkOn, reason, drawLevels, fadeBar } from "./indicators/shared.js";
import { withEst, drawIndicator, cellAt } from "./indicators/heat-tracker.js";
import { greekMarks, chartMarks, expoEst, rowAt, drawExposure, dockWidth, nearRows, peakColor } from "./indicators/exposure.js";
import { drawEod, eodLevels } from "./indicators/eod-levels.js";
import { drawOi, drawRange } from "./indicator.js";
import { openSettings, loadSettings, saveSettings, defaultsOf, spansFor, spanOn, drawnOn } from "./settings.js";
import { levelTiles } from "./exposure.js";
import { GROUPS, TOOLS, drawShape, hitShape } from "./drawings.js";
import { stamp } from "./sources.js";
import { pickDay, expoPart, known, gammaAt, firedBy } from "./replay.js";

const UP = "#26a69a", DOWN = "#ef5350";
const FRAMES = ["1m", "3m", "5m", "15m", "30m", "1h", "4h", "D", "W"];
// Bề rộng thân nến, điểm ảnh thật, theo công thức của TradingView (lightweight-charts, optimalCandlestickWidth): khoảng cách nến 2,5–4 px thì thân 3 px;
// rộng hơn thì thân chiếm từ 100% giảm dần về 80% khoảng cách.
const candleWidth = (space, r) => {
  if (space >= 2.5 && space <= 4) return Math.floor(3 * r);
  const k = 1 - (0.2 * Math.atan(Math.max(4, space) - 4)) / (Math.PI * 0.5);
  return Math.max(Math.floor(r), Math.min(Math.floor(space * k * r), Math.floor(space * r)));
};
// Kiểu chart "TradingView": khung chart là chart nhúng chính thức của TradingView, nến của TradingView có bấc thật (trtrade1 chỉ có một giá mỗi phút).
// Đó là iframe của tradingview.com, không đọc được trục giá và trục giờ của nó, nên lớp vẽ của tool (Heat Tracker, Exposure, EOD levels, hình vẽ)
// không đặt lên được; các khung bên phải vẫn lấy số trtrade1. Địa chỉ dựng giống tv.js của TradingView: chart nằm trong shadow DOM nên script nhúng của họ không chạy được.
// Mã lấy giá CFD của broker Vantage: widget ghi "Indicative data", không chậm. Mã sàn Mỹ (NASDAQ:QQQ, BATS:QQQ) trong widget luôn "Cboe One · 15 min delayed".
// Giá CFD là giá báo của broker, không phải lệnh khớp ở sàn; đo 24/12 phút 12:36: Vantage 681,24–681,36, trtrade1 681,27 rồi 681,45.
const TV_SYMBOL = { QQQ: "VANTAGE:QQQ", SPY: "VANTAGE:SPY", GLD: "VANTAGE:GLD" };
const TV_FRAME = { "1m": "1", "3m": "3", "5m": "5", "15m": "15", "30m": "30", "1h": "60", "4h": "240", D: "D", W: "W" };
const tvUrl = (ticker, frame, eth) => "https://s.tradingview.com/widgetembed/?hideideas=1&overrides=%7B%7D&enabled_features=%5B%5D&disabled_features=%5B%5D&locale=en#" + encodeURIComponent(JSON.stringify({
  symbol: TV_SYMBOL[ticker] || ticker, frameElementId: "tv-chart", interval: TV_FRAME[frame] || "5", hide_top_toolbar: "1", hide_side_toolbar: "0", allow_symbol_change: "0", save_image: "0",
  theme: "dark", style: "1", timezone: "America/New_York", extended_hours: eth, backgroundColor: "#0a0b0f", gridColor: "rgba(232,236,244,0.05)", withdateranges: "0",
}));
// Tên và thứ tự như menu Indicators của mẫu (11 mục). Mô tả là lời của mình, không chép mẫu.
const IND = [["range", "Expected range"], ["heat", "Heat Tracker"], ["eod", "EOD levels"], ["expo", "Exposure"], ["openi", "Open interest"], ["oi", "OI × IV"], ["ladder", "Heat ladder"], ["skew", "Volatility skew"], ["flowt", "Flow Tracker"], ["volf", "Volatility Flow"], ["big", "Big Option Trades"]];
const NAME = Object.fromEntries(IND);
const ABOUT = {
  range: "Band of one session's expected move around the 09:30 price, from the front expiry's at-the-money IV at the previous close. It stays put all day.",
  heat: "Net greek per strike under the candles, all expiries, one column per bar, with walls, gamma flip and GWAP.",
  eod: "Levels from the last close: call resistance, put support, gamma flip and wall, all expiries and 0DTE.",
  expo: "Net exposure per strike as bars along the right edge of the chart, with its call resistance, put support, flip and wall.",
  openi: "Call and put open interest per strike, worked out from the source's greeks (a few percent off).",
  oi: "Open interest per strike with the implied-vol curve.",
  skew: "Implied vol per strike as a curve.",
};
// Có tên trên menu của mẫu nhưng chưa ghi được hình trên chart của mẫu, nên chưa dựng.
const TODO = new Set(["ladder", "flowt", "volf", "big"]);
// Khung biểu đồ -> số phút một cột lưới Heat Tracker (mỗi nến một cột từ 09:30). Khung không có ở đây (4h, D, W)
// thì Heat Tracker tắt và dòng trạng thái ghi "off on this interval", kể cả khi Visibility là every interval (như mẫu).
const HEAT_MIN = { "1m": 1, "2m": 2, "3m": 3, "5m": 5, "10m": 10, "15m": 15, "30m": 30, "45m": 45, "1h": 60, "2h": 120, "3h": 180 };
// "live N": số ô có giá trị, dấu chấm phân cách hàng nghìn như mẫu (31.404)
const thousands = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
const TZ = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", timeZoneName: "short" });
const tzOf = (t) => TZ.formatToParts(new Date(t * 1000)).find((p) => p.type === "timeZoneName")?.value || "ET";
// Nhãn giờ của con trỏ như mẫu: "Fri 18 Dec '26  12:50"
const DAYS = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", weekday: "short", day: "numeric", month: "short", year: "2-digit" });
const longDay = (t) => { const p = Object.fromEntries(DAYS.formatToParts(new Date(t * 1000)).map((q) => [q.type, q.value])); return `${p.weekday} ${p.day} ${p.month} '${p.year}`; };
const HMS = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hour: "numeric", minute: "numeric", second: "numeric", hourCycle: "h23" });
// 09:00 giờ New York của ngày chứa t (giây)
const nineOf = (t) => { const p = Object.fromEntries(HMS.formatToParts(new Date(t * 1000)).map((q) => [q.type, +q.value])); return t - ((p.hour - 9) * 3600 + p.minute * 60 + p.second); };
const SEV = { critical: DOWN, warn: C.put, info: C.call };
const MONO = '"Fragment Mono",monospace', SANS = '"Hanken Grotesk",system-ui,sans-serif';
const rth = (t) => { const c = clock(t); return c >= "09:30" && c < "16:00"; };
// Nguồn có vài nến lẻ 16:00–16:14 (option ETF chạy tới 16:15); chừng đó chưa phải là có nến ngoài giờ.
const extended = (t) => { const c = clock(t); return c < "09:30" || c >= "16:15"; };

// Lớp hình trên chart, từ dưới lên; "bars" là nến. Exposure nằm dưới nến như mẫu. Menu More của dòng chú giải đổi được thứ tự này; nhãn mức luôn ở trên cùng.
const LAYER = ["eod", "heat", "oi", "openi", "skew", "range", "expo", "bars"];
// Ghi chú của Exposure nêu tỉ lệ chưa đạt mà chưa nêu lý do: thêm lý do ở đây, cho chú giải và bảng nguồn.
const because = (d) => d.source_note + (/chưa đạt/.test(d.source_note) ? "; trtrade1 không có khối lượng từng hợp đồng và thiếu một số kỳ hạn" : "");
const LATEST = "latest session only, no numbers for this day";
const NOSNAP = "no snapshot at this time", NOPRIOR = "no earlier session for open interest";
const isoDay = new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }), iso = (t) => isoDay.format(new Date(t * 1000));
const NET = { gex: "gamma", dex: "delta", vex: "vanna", chex: "charm" };

export function charts(app) {
  const st = { iv: "5m", eth: true, type: "candles", on: { heat: true, expo: true, eod: true }, list: ["heat", "expo", "eod"], set: { heat: loadSettings("heat"), expo: loadSettings("expo"), eod: loadSettings("eod") }, tool: "cross", magnet: false, lock: false, hide: false, log: false, side: true, frames: 2, slots: ["expo", "trig", "levels"], open: true, replay: null, day: null, order: [...LAYER] };
  const v = { bw: 7, off: 5, lo: null, hi: null }; // off: số nến trống bên phải; lo/hi: khung giá tự chọn, null là tự co
  const D = { bars: [], step: 300 };
  // Các phiên Replay mở được, cũ trước mới sau; hỏi mỗi lần mở Replay. st.day: ngày đang xem trong Replay, địa chỉ nào cũng kèm ngày đó.
  // Máy chủ trả cho phiên mới nhất đúng câu trả lời thường, nên số giống hệt lúc không Replay.
  let days = [], daysErr = "";
  const past = () => (st.day && st.day !== days.at(-1) ? st.day : null), ses = (d) => (d ? `&session=${d}` : "");
  let marks = [], redo = [], picked = null, draft = null, mouse = null, keyed = false, notch = 1, drag = null, frame = 0, bars = [], err = "", wall = [];
  const canvas = h("canvas", { tabindex: 0, role: "img", "aria-label": "Price chart with option levels", "aria-description": "Arrows pan. Plus and minus zoom. Ctrl with up or down stretches the price scale. Shift with arrows moves the crosshair. Home resets the view." }), zone = h("div", { class: "canvas" }, canvas);
  const ohlc = h("div", { class: "ohlc" }), key = h("div", { class: "key" }), count = h("span", { class: "end", role: "status" });
  const tip = h("div", { class: "tip", hidden: true, role: "tooltip" });
  let tv = h("iframe", { class: "tv", id: "tv-chart", title: "TradingView chart", hidden: true, scrolling: "no", allowfullscreen: true, referrerpolicy: "no-referrer" });
  zone.append(ohlc, key, tip, tv);
  // Giá trị đã Ok: chú giải lấy flip, CR/PS từ đây (mẫu: tắt Flip thì chữ flip trong chú giải chỉ đổi sau Ok).
  st.saved = { heat: { ...st.set.heat }, expo: { ...st.set.expo }, eod: { ...st.set.eod } };

  // ---------- Dữ liệu ----------
  const intraday = () => D.step < 86400, wide = () => st.eth && !D.only; // wide: đang hiện nến ngoài giờ
  // Replay lúc T chỉ có nến và cột đã đóng: khung 1m lúc 11:00 thì nến cuối là 10:59 (mẫu: giá lúc T là giá đóng của nến trước đó). Nến dở dang không vẽ, vì số của nó đã gồm cả phút sau T.
  const closed = () => { const all = st.replay >= (span()?.[1] ?? Infinity); return (t) => all || t + D.step <= st.replay; };
  const sift = () => {
    let b = D.bars;
    if (intraday() && !wide()) b = b.filter((x) => rth(x[0]));
    if (st.replay != null) { const ok = closed(); b = b.filter((x) => ok(x[0])); }
    bars = b;
  };
  // want: địa chỉ mới nhất của mỗi lớp; câu trả lời của lần gọi cũ (greek cũ, mã cũ) bị bỏ.
  const want = {}, fault = {};
  const get = async (name, url, why = "") => {
    want[name] = url;
    if (!url) { D[name] = null; fault[name] = why || (name === "expo" ? daysErr || NOPRIOR : ""); legend(); ask(); return; }
    try { const d = await app.api(url); if (want[name] !== url) return; D[name] = d; fault[name] = ""; if (d.gex_time && st.replay == null) app.status(d.option_time, d); } catch (e) { if (want[name] === url) fault[name] = e.message; }
    legend(); ask();
  };
  const URL = {
    bars: () => `/api/bars?ticker=${app.ticker}&interval=${st.iv}${ses(st.day)}`,
    heat: () => (HEAT_MIN[st.iv] ? `/api/gex/heat?ticker=${app.ticker}&scope=all&mode=live&greek=${st.set.heat.greek}&minutes=${HEAT_MIN[st.iv]}${ses(st.day)}` : null),
    // Kỳ hạn đã lưu mà mã này không có (đã đáo hạn, hoặc đổi mã) thì lấy tất cả kỳ. session: ngày phiên, trống là phiên đang xem trong Replay, không thì mới nhất.
    // Trong Replay (Session để trống): OI phiên trước với giá, IV lúc 09:31 của ngày đang xem, đứng yên cả phiên; trước 09:31 là bảng cuối phiên trước (mẫu, specs/008-replay-nhu-mau).
    // Ô Session trong Replay chỉ đổi OI, IV sang bảng của ngày đó (oi=); giá vẫn là giá của ngày đang xem. Ngoài Replay thì là bảng của chính phiên đó.
    expo: () => {
      const S = st.set.expo, x = S.exp, part = st.day ? expoPart(days, st.day, st.replay - nineOf(st.replay)) : S.session ? `&session=${S.session}` : "";
      if (part == null) return null;
      const ok = x === "all" || D.expo?.ticker === app.ticker && D.expo.expiries.some((e) => e.exp === x) && !(st.day && x < st.day);
      return `/api/gex/exposure?ticker=${app.ticker}&greek=${S.greek}&exp=${ok ? x : "all"}${part}${S.session && part.endsWith("&replay=1") ? `&oi=${S.session}` : ""}${S.estVol ? "&est=1" : ""}`;
    },
    // Trong Replay: mức chốt của phiên TRƯỚC ngày đang xem, kể cả khi ngày đó là phiên vừa đóng cửa (mẫu cũng vậy, 24/12/2026).
    eod: () => `/api/gex/eod?ticker=${app.ticker}&greek=${st.set.eod.greek}${ses(st.day)}`,
  };
  const loadBars = async () => { const u = URL.bars(); try { const d = await app.api(u); if (u !== URL.bars()) return; D.bars = d.rows; D.step = d.step; D.from = d; err = ""; const only = D.only = intraday() && d.rows.length > 0 && !d.rows.some((x) => extended(x[0])); eth.disabled = only; press(eth, wide()); eth.title = only ? d.source_note || "The source has regular-hours bars only" : "Extended hours"; if (st.replay != null) jump(st.replay); else sift(); } catch (e) { err = e.message; } ask(); };
  const load = () => {
    const t = app.ticker;
    loadBars();
    get("heat", URL.heat()); get("expo", URL.expo()); get("eod", URL.eod());
    // Thẻ Gamma regime lấy lưới GEX 5 phút riêng, để không phụ thuộc khung và greek của Heat Tracker (Heat Tracker tắt ở 4h, D).
    // Cùng địa chỉ với Heat Tracker ở khung 5m, nên khung mặc định chỉ gọi một lần.
    get("gex", `/api/gex/heat?ticker=${t}&scope=all&mode=live&greek=gex&minutes=5${ses(st.day)}`);
    // Ba loại này server chỉ tính cho phiên mới nhất: Replay ngày cũ thì để trống kèm lý do, không lấy số của ngày khác.
    const u = (path) => (past() ? null : `${path}?ticker=${t}`);
    get("lay", u("/api/gex/layers"), LATEST); get("trig", u("/api/triggers"), LATEST); get("snap", u("/api/vol/snapshot"), LATEST);
  };
  const loadDays = async () => { const t = app.ticker; try { const d = await app.api(`/api/sessions?ticker=${t}`); if (t === app.ticker) { days = d.days; daysErr = ""; } } catch (e) { if (t === app.ticker) daysErr = e.message; } };
  // Số ô có giá trị cộng dồn theo cột, nhớ theo lưới đang có; replay lấy tới cột cuối đã chạy.
  const counted = new WeakMap();
  const liveCells = (d) => {
    let c = counted.get(D.heat);
    if (!c) { let s = 0; c = D.heat.grid.map((col) => (s += col.reduce((a, v) => a + (v ? 1 : 0), 0))); counted.set(D.heat, c); }
    return d.times.length ? c[d.times.length - 1] : 0;
  };
  // Ở chế độ replay chỉ giữ các cột đã xong: cột của nến đang đứng chưa có (mẫu, 1m: 09:30 chưa có cột, 09:31 có 1 cột, 16:01 đủ 390)
  const heatNow = () => {
    const d = withEst(D.heat, st.set.heat.estVol);
    if (!d || st.replay == null) return d;
    const n = d.times.filter(closed()).length, w = d.walls?.[n - 1];
    return { ...d, times: d.times.slice(0, n), grid: d.grid.slice(0, n), flips: d.flips.slice(0, n), gwaps: d.gwaps.slice(0, n), gwaps_est: d.gwaps_est?.slice(0, n), walls: d.walls?.slice(0, n),
      levels: { ...d.levels, flip: d.flips[n - 1]?.[1] ?? null, gwap: d.gwaps[n - 1]?.[1] ?? null, ...(w ? { call_walls: w[1], put_walls: w[2] } : n ? {} : { call_walls: [], put_walls: [] }) } }; // chưa có cột thì chưa có mức, không lấy mức cuối ngày
  };

  // ---------- Toạ độ ----------
  // K: cỡ chữ theo bề rộng màn hình, lấy từ biến --t trong theme.css để chữ trên canvas và chữ của nút to nhỏ cùng nhau. AXW, AXH: trục giá, trục giờ (73 và 24 px ở cỡ 1, như mẫu).
  let W = 0, H = 0, K = 1, AXW = 73, AXH = 24;
  const box = () => ({ left: 0, right: W - AXW, top: 0, bottom: H - AXH });
  const xi = (i) => W - AXW - (bars.length - 1 - i + v.off + 0.5) * v.bw;
  const ix = (x) => bars.length - 1 + v.off + 0.5 - (W - AXW - x) / v.bw;
  const xOf = (t) => {
    if (!bars.length || t < bars[0][0]) return null;
    let a = 0, b = bars.length - 1;
    while (a < b) { const m = (a + b + 1) >> 1; bars[m][0] <= t ? (a = m) : (b = m - 1); }
    const extra = (t - bars[a][0]) / D.step;
    return xi(a) + (a === bars.length - 1 ? extra : Math.min(1, extra)) * v.bw;
  };
  const timeAt = (x) => { const i = Math.round(ix(x)), n = bars.length; return i < 0 ? bars[0]?.[0] : i < n ? bars[i][0] : bars[n - 1][0] + (i - n + 1) * D.step; };
  let range = [0, 1];
  // Thang log (nút L): mọi phép đổi giá sang điểm ảnh đi qua F, nên indicator và hình vẽ tự theo.
  const F = (p) => (st.log ? Math.log(p) : p), Fi = (q) => (st.log ? Math.exp(q) : q);
  const frac = (p) => (F(range[1]) - F(p)) / (F(range[1]) - F(range[0]));
  const yOf = (p) => frac(p) * (H - AXH);
  const priceAt = (y) => Fi(F(range[1]) - (y / (H - AXH)) * (F(range[1]) - F(range[0])));
  const fit = () => {
    if (v.lo != null) return (range = [v.lo, v.hi]);
    const a = Math.max(0, Math.floor(ix(0))), part = bars.slice(a, Math.ceil(ix(W - AXW)) + 1);
    if (!part.length) return;
    const lo = F(Math.min(...part.map((b) => b[3]))), hi = F(Math.max(...part.map((b) => b[2]))), pad = (hi - lo || (st.log ? 0.001 : 1)) * 0.1;
    range = [Fi(lo - pad), Fi(hi + pad)];
  };

  // ---------- Vẽ ----------
  const ask = () => { frame ||= requestAnimationFrame(paint); };
  function paint() {
    frame = 0;
    W = zone.clientWidth; H = zone.clientHeight;
    if (!W || !H) return;
    K = +getComputedStyle(zone).getPropertyValue("--t") || 1; AXW = Math.round(73 * K); AXH = Math.round(24 * K);
    const dpr = devicePixelRatio || 1, g = canvas.getContext("2d"), cw = Math.round(W * dpr), ch = Math.round(H * dpr);
    if (canvas.width !== cw || canvas.height !== ch) { canvas.width = cw; canvas.height = ch; canvas.style.width = W + "px"; canvas.style.height = H + "px"; }
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    // Kiểu TradingView: mã, khung hay ETH đổi thì thay khung nhúng mới, vì cài đặt nằm sau dấu # nên chỉ đổi địa chỉ thì chart không tải lại.
    // Nút ETH theo TradingView, không theo nến trtrade1.
    const onTv = st.type === "tv";
    tv.hidden = !onTv; canvas.hidden = ohlc.hidden = key.hidden = rail.hidden = rb.disabled = onTv;
    eth.disabled = !onTv && !!D.only; press(eth, onTv ? st.eth : wide());
    if (onTv) {
      tip.hidden = true;
      const src = tvUrl(app.ticker, st.iv, st.eth);
      if (tv.dataset.src !== src) { const f = tv.cloneNode(false); f.dataset.src = f.src = src; tv.replaceWith(f); tv = f; }
      wall.forEach((w) => w.paint?.());
      return;
    }
    g.fillStyle = "#0a0b0f"; g.fillRect(0, 0, W, H);
    const b = box();
    if (!bars.length) { g.fillStyle = "#5d6577"; g.font = `12px ${SANS}`; g.textAlign = "center"; g.fillText(err || (D.bars.length ? "No closed candle yet at this time" : "Loading…"), W / 2, H / 2); ohlc.replaceChildren(); wall.forEach((w) => w.paint?.()); return; } // không để giá của mã cũ dưới tên mã mới
    fit();
    const a = Math.max(0, Math.floor(ix(0)) - 1), z = Math.min(bars.length - 1, Math.ceil(ix(b.right)) + 1);
    if (intraday()) { g.fillStyle = "rgba(232,236,244,.055)"; for (let i = a; i <= z; i++) if (!rth(bars[i][0])) g.fillRect(xi(i) - v.bw / 2, 0, v.bw + 0.3, b.bottom); }
    // Lưới và nhãn trục
    g.strokeStyle = "rgba(232,236,244,.05)"; g.lineWidth = 1; g.font = `500 ${11.5 * K}px ${SANS}`; g.textBaseline = "middle";
    // Bước trục giá: số nhỏ nhất dạng 1, 2, 2,5, 5 mà hai vạch cách nhau từ 40 px (ảnh mẫu 21 và 22/12: bước 1 ở 41 px, bước 2,5 ở 47 px, bước 0,5 ở 39,6 px thì không dùng).
    const tags = [], span = range[1] - range[0], raw = span / Math.max(2, b.bottom / 40), mag = 10 ** Math.floor(Math.log10(raw)), step = (mag < 0.1 ? [1, 2, 5, 10] : [1, 2, 2.5, 5, 10]).map((m) => m * mag).find((m) => m >= raw);
    notch = step / 10; tally();
    for (let p = Math.ceil(range[0] / step) * step; p < range[1]; p += step) { const y = Math.round(yOf(p)) + 0.5; g.beginPath(); g.moveTo(0, y); g.lineTo(b.right, y); g.stroke(); tags.push([y, nf(p)]); }
    // Trục giờ trên ảnh mẫu: nến rộng 7 px thì mỗi 12 nến một mốc, 10,4 px thì 8 nến, 16 px thì 6 nến.
    const every = [1, 2, 3, 4, 6, 8, 12, 24, 48, 96].find((n) => n * v.bw >= 72) || 192, slots = [];
    for (let i = a; i <= z; i++) { const t = bars[i][0]; if (intraday() ? (Math.floor(t / D.step) % every === 0) : i % every === 0) slots.push([xi(i), !intraday() ? dayOf(t) : i && dateKey(t) !== dateKey(bars[i - 1][0]) ? dayOf(t) : clock(t)]); }
    for (const [x] of slots) { g.beginPath(); g.moveTo(Math.round(x) + 0.5, 0); g.lineTo(Math.round(x) + 0.5, b.bottom); g.stroke(); }

    const view = { ...b, xOf, yOf, barWidth: v.bw, k: K }, on = st.on, hd = heatNow(), axis = [], HS = st.set.heat, XS = st.set.expo;
    const heatOn = on.heat && hd && drawnOn(HS, st.iv), expoOn = on.expo && D.expo && expoFits() && drawnOn(XS, st.iv);
    const ES = st.set.eod, eodOn = on.eod && D.eod?.ticker === app.ticker && D.eod.greek === ES.greek && drawnOn(ES, st.iv);
    let lv = [];
    const gap = expoOn ? dockWidth(XS, view) + 10 : 0; // OI, IV đứng bên trái thanh Exposure khi cả hai cùng bật
    const layer = {
      eod: () => { if (eodOn) drawEod(g, D.eod, view, { style: ES, part: "lines" }); },
      // Khung ngày trở lên chỉ còn các mức: lưới, flip và GWAP là số trong phiên
      heat: () => { if (heatOn) lv = drawIndicator(g, hd, view, { on: intraday() ? {} : { heat: false, flip: false, gwap: false }, style: HS }); },
      oi: () => { if (now("lay") && on.oi) drawOi(g, D.lay.oi, view, { gap }); },
      openi: () => { if (now("lay") && on.openi) drawOi(g, D.lay.oi, view, { iv: false, gap }); },
      skew: () => { if (now("lay") && on.skew) drawOi(g, D.lay.oi, view, { bars: false, gap }); },
      range: () => { const s = on.range && now("snap")?.expected_range && intraday() && session(); if (s) drawRange(g, D.snap.expected_range, view, s[0], s[1]); },
      expo: () => { if (expoOn) drawExposure(g, D.expo, view, { style: XS, part: "bars", spot: st.replay == null ? D.expo.spot : bars.at(-1)[4] }); }, // Replay: vạch SPOT chạy theo giá, như mẫu
      bars: () => candles(g, a, z, b),
    };
    for (const id of st.order) layer[id]();
    if (expoOn) {
      const x = drawExposure(g, D.expo, view, { style: XS, part: "labels", avoid: keyBox() });
      if (XS.scale) axis.push(...x.map((l) => ({ ...l, from: "expo" })));
      lv = Object.assign([...lv, ...x.filter((l) => l.name && !l.visible).map((l) => ({ ...l, tag: false }))], { dots: lv.dots, paths: lv.paths });
    }
    drawLevels(g, lv, view);
    const eodAt = eodOn ? drawEod(g, D.eod, view, { style: ES, part: "labels" }) : []; // nhãn EOD nằm trên nhãn mức, như mẫu
    if (ES.scale) axis.push(...eodAt.map((l) => ({ ...l, from: "eod" })));
    if (!st.hide) for (const m of [...marks, draft].filter(Boolean)) drawShape(g, m, plot(), m === picked);

    // Trục giá và trục giờ
    g.fillStyle = "#0a0b0f"; g.fillRect(b.right, 0, AXW, H); g.fillRect(0, b.bottom, W, AXH);
    g.strokeStyle = "rgba(232,236,244,.1)"; g.beginPath(); g.moveTo(b.right + 0.5, 0); g.lineTo(b.right + 0.5, b.bottom + 0.5); g.moveTo(0, b.bottom + 0.5); g.lineTo(W, b.bottom + 0.5); g.stroke();
    g.fillStyle = "#c0c7d4"; g.textAlign = "left"; g.textBaseline = "middle"; g.font = `500 ${11.5 * K}px ${SANS}`;
    for (const [y, s] of tags) g.fillText(s, b.right + 5, y);
    g.fillStyle = "#5d6577"; g.textAlign = "center"; g.font = `${11 * K}px ${SANS}`;
    for (const [x, s] of slots) if (x > 16 && x < b.right - 12) g.fillText(s, x, b.bottom + 13 * K);
    const last = bars.at(-1), up = last[4] >= last[1], ly = yOf(last[4]), col = up ? UP : DOWN;
    g.save(); g.beginPath(); g.rect(0, 0, b.right, b.bottom); g.clip(); g.strokeStyle = col; g.setLineDash([1.5, 3]); g.beginPath(); g.moveTo(0, ly); g.lineTo(b.right, ly); g.stroke(); g.setLineDash([]); g.restore();
    // Đồng hồ tới lúc đóng nến đếm theo giờ thật như TradingView, không đợi nến cuối là nến đang chạy: trtrade1 chậm 1–2 phút nên ở khung 1m
    // nến cuối gần như luôn đã đóng và đồng hồ không bao giờ hiện. Chỉ hiện khi số còn mới (nến cuối bắt đầu chưa quá một nến cộng 5 phút), tức thị trường đang chạy.
    const age = Date.now() / 1000 - last[0], left = D.step - (age % D.step), live = intraday() && st.replay == null && age >= 0 && age < D.step + 300;
    // Nhãn màu trên trục giá. Hai ô chồng nhau thì mẫu bỏ ô đứng sau theo thứ tự giá, CR, flip, PS (đọc 26/12/2026: cách 18,7 px còn cả hai, 11,4 px thì mất ô CR sát giá).
    // Nhiều indicator cùng bật thì các ô xếp chung từ giá cao xuống thấp; trùng giá thì indicator đứng trước trong chú giải thắng (đọc 26/12/2026).
    const turn = (l) => st.list.indexOf(l.from), cent = (l) => Math.round(l.value * 100);
    const own = [...(HS.scale ? lv.filter((l) => l.tag).map((l) => ({ ...l, from: "heat" })) : []), ...axis].sort((p, q) => cent(q) - cent(p) || turn(p) - turn(q));
    const chips = [{ y: ly, h: (live ? 30 : 18) * K, s: nf(last[4]), c: col, ink: "#fff", sub: live ? `${String(Math.floor(left / 60)).padStart(2, "0")}:${String(Math.floor(left % 60)).padStart(2, "0")}` : null },
      ...own.map((l) => ({ y: yOf(l.value), h: 18 * K, s: nf(l.value), c: l.color, ink: inkOn(l.color) }))], seen = [];
    for (const c of chips.filter((c) => c.y >= 0 && c.y <= b.bottom)) if (seen.every((q) => Math.abs(q.y - c.y) >= (q.h + c.h) / 2)) seen.push(c);
    for (const c of seen) { g.fillStyle = c.c; g.fillRect(b.right + 1, c.y - c.h / 2, AXW - 2, c.h); g.fillStyle = c.ink; g.textAlign = "left"; g.font = `500 ${11.5 * K}px ${SANS}`; g.fillText(c.s, b.right + 5, c.sub ? c.y - 6 * K : c.y + 0.5); if (c.sub) { g.font = `500 ${10 * K}px ${SANS}`; g.fillText(c.sub, b.right + 5, c.y + 7 * K); } }
    cross(g, b);
    hover(heatOn && intraday() ? hd : null, expoOn, eodOn, b);
    head();
    fill();
    wall.forEach((w) => w.paint?.());
  }
  // Mép phải và mép dưới của chú giải, tính trên khung chart (chú giải có zoom theo K nên không dùng offset được)
  const keyBox = () => { const q = key.getBoundingClientRect(), o = zone.getBoundingClientRect(); return { right: q.right - o.left, bottom: q.bottom - o.top }; };
  function candles(g, a, z, b) {
    g.save(); g.beginPath(); g.rect(0, 0, b.right, b.bottom); g.clip();
    if (st.type === "line") { g.beginPath(); for (let i = a; i <= z; i++) g.lineTo(xi(i), yOf(bars[i][4])); g.strokeStyle = C.ink; g.lineWidth = 1.5; g.stroke(); return g.restore(); }
    // Vẽ theo điểm ảnh thật của màn hình như TradingView (lightweight-charts): toạ độ nhân dpr rồi làm tròn, nên cạnh không nhoè.
    const r = devicePixelRatio || 1, line = Math.max(1, Math.floor(r)), X = (i) => Math.round(xi(i) * r), Y = (p) => Math.round(yOf(p) * r);
    g.setTransform(1, 0, 0, 1, 0, 0);
    if (st.type === "ohlc") {
      // Thanh: thân dọc cao→thấp rộng một nét, vạch mở bên trái, vạch đóng bên phải, dài 1,5 lần bề rộng thanh.
      const half = Math.floor(line / 2), side = Math.ceil(Math.max(line, Math.floor(v.bw * 0.3 * r)) * 1.5), ticks = v.bw * r >= 3 * line;
      for (let i = a; i <= z; i++) {
        const [, o, hi, lo, c] = bars[i], cx = X(i), left = cx - half, top = Y(hi) - half, tall = Math.max(Y(lo) + half - top, line);
        const at = (p) => Math.min(Math.max(top, Y(p) - half), top + tall - line);
        g.fillStyle = c >= o ? UP : DOWN;
        g.fillRect(left, top, line, tall);
        if (ticks) { g.fillRect(cx - side, at(o), left - (cx - side), line); g.fillRect(left + line, at(c), cx + side - (left + line - 1), line); }
      }
      return g.restore();
    }
    // Nến: thân rộng theo khoảng cách nến, cùng chẵn lẻ với bấc để bấc nằm chính giữa; bấc rộng floor(dpr), vẽ thành hai đoạn trên và dưới thân;
    // thân thấp nhất một điểm ảnh; hai nến kề nhau không đè lên nhau.
    let body = candleWidth(v.bw, r);
    if (body >= 2 && body % 2 !== line % 2) body--;
    for (const [w, part] of [[line, "wick"], [body, "body"]]) {
      let edge = null;
      for (let i = a; i <= z; i++) {
        const [, o, hi, lo, c] = bars[i], top = Y(Math.max(o, c)), bot = Y(Math.min(o, c)), right = X(i) - Math.floor(w / 2) + w - 1;
        let left = right - w + 1;
        if (edge !== null) left = Math.min(Math.max(edge + 1, left), right);
        g.fillStyle = c >= o ? UP : DOWN;
        if (part === "wick") { g.fillRect(left, Y(hi), right - left + 1, top - Y(hi)); g.fillRect(left, bot + 1, right - left + 1, Y(lo) - bot); } else g.fillRect(left, top, right - left + 1, bot - top + 1);
        edge = right;
      }
    }
    g.restore();
  }
  const plot = () => ({ x: xOf, y: yOf, bars: (x0, x1) => Math.round((x1 - x0) / v.bw), right: W - AXW, bottom: H - AXH, k: K });
  function cross(g, b) {
    if (!mouse || drag || mouse[0] > b.right || mouse[1] > b.bottom) return;
    const [mx, my] = mouse, i = Math.round(ix(mx)), x = xi(i);
    g.strokeStyle = "rgba(192,199,212,.5)"; g.setLineDash([3, 3]); g.lineWidth = 1; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, b.bottom); g.moveTo(0, my); g.lineTo(b.right, my); g.stroke(); g.setLineDash([]);
    g.fillStyle = "#2a3140"; g.fillRect(b.right + 1, my - 9 * K, AXW - 2, 18 * K);
    const t = timeAt(mx), s = intraday() ? `${longDay(t)}  ${clock(t)}` : longDay(t);
    g.font = `500 ${11 * K}px ${SANS}`; const w = g.measureText(s).width + 12; g.fillStyle = "#232730"; g.fillRect(x - w / 2, b.bottom + 2, w, 19 * K);
    g.fillStyle = "#e8ecf4"; g.textBaseline = "middle"; g.textAlign = "left"; g.fillText(nf(priceAt(my)), b.right + 5, my + 0.5); g.fillStyle = "#fff"; g.textAlign = "center"; g.fillText(s, x, b.bottom + 12 * K);
  }
  // Phiên chính của ngày cuối trên chart: 09:30 tới 16:00
  function session() {
    const last = D.bars.at(-1);
    if (!last) return null;
    const k = dateKey(last[0]), f = D.bars.find((x) => dateKey(x[0]) === k && rth(x[0]));
    return f ? [f[0], f[0] + 23400] : null;
  }
  // Rê chuột lên một ô lưới: strike, giá trị greek của ô, giờ cột và O/C của nến dưới con trỏ, như tooltip của mẫu.
  // Exposure: con trỏ ở đâu ngang một strike thì đọc strike đó, ba dòng. EOD levels: các mức cách con trỏ không quá 6 px (mẫu gộp 640,95 với 640, tức ít nhất 5,8 px;
  // 6 là tự chọn). Từ hai nhóm trở lên thì mỗi nhóm có tên, như mẫu.
  function hover(d, expoOn, eodOn, b) {
    const on = mouse && !drag && mouse[0] < b.right && mouse[1] < b.bottom;
    const c = on && d ? cellAt(d, timeAt(mouse[0]), priceAt(mouse[1]), yOf) : null, r = on && expoOn ? rowAt(D.expo, yOf, mouse[1]) : null;
    const lv = on && eodOn ? eodLevels(D.eod, st.set.eod).filter((l) => { const yy = yOf(l.price); return yy != null && Math.abs(yy - mouse[1]) <= 6; }) : [];
    const money = (q) => cash(q, { plus: true, usd: D.expo.unit === "usd" }), line = (cls, ...kids) => h("div", { class: cls }, ...kids);
    const groups = [["HEAT TRACKER", c ? cellTip(d, c, line) : []],
      ["EOD LEVELS", lv.map((l) => line("", h("span", { text: l.name }), h("span", { style: `color:${l.color}`, text: `$${strike(l.price)}` })))],
      ["EXPOSURE", r ? [line("k", `$${strike(r.strike)}  net ${money(r.call + r.put)}`), line("v", h("span", { class: "c", text: `Net Call ${money(r.call)}` })), line("v", h("span", { class: "p", text: `Net Put ${money(r.put)}` }))] : []]].filter((q) => q[1].length);
    if (!groups.length) return void (tip.hidden = true);
    tip.replaceChildren(...groups.flatMap(([name, lines]) => (groups.length > 1 ? [line("nm", name), ...lines] : lines)));
    tip.hidden = false;
    const w = tip.offsetWidth, hh = tip.offsetHeight;
    // Mẫu lật sang trái khi con trỏ qua 62% bề ngang, lên trên khi qua 60% bề cao (đọc 26/12/2026: đổi trong khoảng 61,3–62,0% và 59,6–60,4%); hết chỗ thì cũng lật.
    tip.style.left = `${Math.max(4, mouse[0] > b.right * 0.62 || mouse[0] + 14 + w > b.right - 4 ? mouse[0] - w - 14 : mouse[0] + 14)}px`;
    tip.style.top = `${Math.max(4, mouse[1] > b.bottom * 0.6 || mouse[1] + 12 + hh > b.bottom ? mouse[1] - hh - 10 : mouse[1] + 12)}px`;
  }
  function cellTip(d, c, line) {
    const bar = bars[Math.min(bars.length - 1, Math.max(0, Math.round(ix(mouse[0]))))], gk = st.set.heat.greek;
    // Số của cột lấy từ ảnh lúc cột kết thúc. Phút đó trtrade1 không có ảnh (held_minutes) thì server dùng ảnh trước đó: ghi rõ là ảnh phút nào.
    const end = c.time + d.minutes * 60;
    let used = end;
    while (d.held_minutes?.includes(used)) used -= 60;
    return [line("k", `$${strike(c.strike)}`),
      line("", h("span", { text: gk.toUpperCase() }), h("span", { style: `color:${c.value < 0 ? st.set.heat.neg : st.set.heat.pos}`, text: cash(c.value, { plus: true, usd: d.unit ? d.unit === "usd" : gk !== "chex" }) })),
      line("dim", `${clock(c.time)} ${tzOf(c.time)} · O ${nf(bar[1])} C ${nf(bar[4])}`), ...(used < end ? [line("dim", `no ${clock(end)} snapshot, ${clock(used)} used`)] : [])];
  }
  // Dòng giá như mẫu: "QQQ · 5m  O 676.73  H 677.10 … +0.33 (0.05%)"; phần trăm dương không có dấu cộng.
  function head() {
    const i = mouse && mouse[0] < W - AXW ? Math.min(bars.length - 1, Math.max(0, Math.round(ix(mouse[0])))) : bars.length - 1, x = bars[i], prev = bars[i - 1] || x, ch = x[4] - prev[4], c = x[4] >= x[1] ? UP : DOWN;
    const val = (k, q) => h("span", {}, h("i", { text: k }), " ", h("span", { style: `color:${c}`, text: nf(q) }));
    ohlc.replaceChildren(h("b", { text: `${app.ticker} · ${st.iv}` }), val("O", x[1]), val("H", x[2]), val("L", x[3]), val("C", x[4]), h("span", { style: `color:${c}`, text: `${ch >= 0 ? "+" : "-"}${nf(Math.abs(ch))} (${ch >= 0 ? "" : "-"}${nf(Math.abs(ch / prev[4]) * 100)}%)` }));
  }

  // ---------- Chú giải indicator ----------
  // Mỗi dòng: tên (bấm để ẩn hiện), số tại con trỏ, rồi các nút ẩn hiện, cài đặt, gỡ, thêm.
  const vals = {};
  const n2 = (q) => (q == null ? "–" : nf(q));
  const dteOf = (e) => (st.day ? Math.round((Date.parse(e.exp) - Date.parse(st.day)) / 864e5) : e.dte); // Replay đếm từ ngày đang xem, kể cả trước 09:31 khi bảng còn là của phiên trước
  // Phần chữ trong dòng trạng thái: chuỗi là nhãn (chữ xám), [số, màu, chú thích] là số (chữ đều nét), tx(...) là câu báo.
  const tx = (t) => ({ t });
  const miss = (name) => [tx(D[name] && !now(name) ? NOSNAP : [LATEST, NOPRIOR].includes(fault[name]) ? fault[name] : fault[name] ? "error: " + fault[name] : "…")]; // đang tải, hoặc lý do nguồn báo
  function info(id) {
    const o = now("lay")?.oi;
    // Mẫu: "Heat Tracker | grid 120×78 | live 6.985 (75%) | CR 677 | PS 674 | flip 676.08"; không có GWAP, không theo con trỏ.
    // Tắt "Values in status line" thì chỉ còn tên, ngay lập tức. CR, PS, flip là chữ trắng, và vẫn ghi khi nút Wall 1 hay Flip đang tắt (đọc trên mẫu 24/12).
    if (id === "heat") {
      const d = heatNow(), S = st.set.heat;
      if (!S.status) return [];
      if (!HEAT_MIN[st.iv]) return [tx("· off on this interval")];
      if (!d) return miss("heat");
      if (!drawnOn(S, st.iv)) return [tx("· off on this interval")];
      // live N (P%): N ô khác 0, P = N / (hàng × cột). Đúng cách đếm của mẫu (16/12: 28.979 ô, lưới ghi lại đếm ra đúng số đó). Mẫu ra P thấp hơn
      // vì ô của mẫu bằng 0 khi hợp đồng không khớp lệnh trong phút đó; trtrade1 không cho biết điều này.
      const L = d.levels, R = d.strikes.length, n = d.times.length, N = liveCells(d), P = R * n ? Math.round((100 * N) / (R * n)) : 0;
      if (!n) {
        // Chưa có cột (mẫu, Replay 1m): tới 09:00 chỉ còn tên; 09:01–09:30 ghi "grid 120×N live 0 (0%)", N là số nến của khung tính từ 09:00.
        // Khung khác chưa quan sát: tạm lấy số nến của khung tính từ 09:00.
        const t = st.replay ?? Date.now() / 1000, m = (t - nineOf(t)) / 60;
        if (m <= 0) return [];
        return ["grid", [`${R}×${m <= 30 ? Math.floor(m / HEAT_MIN[st.iv]) : 0}`], "live", ["0 (0%)"]];
      }
      const head = ["grid", [`${R}×${n}`], "live", [`${thousands(N)} (${P}%)`]];
      return [...head,
        "CR", [strike(L.call_walls[0])], "PS", [strike(L.put_walls[0])], ...(L.flip != null ? ["flip", [n2(L.flip)]] : []), // trống thì mẫu bỏ hẳn chữ flip; lý do ở chú thích của dòng
        ...(d.greek !== S.greek ? [tx(`· loading ${S.greek.toUpperCase()}…`)] : S.estVol ? [tx(d.estOn ? "· est. volume" : `· est. volume: ${app.ticker === "QQQ" && d.greek !== "gex" ? "GEX" : "QQQ"} only`)] : [])];
    }
    if (id === "expo") {
      const d = D.expo, S = st.set.expo, K = st.saved.expo;
      if (!S.status) return [];
      if (!d) return miss("expo");
      if (!drawnOn(S, st.iv)) return [tx("· off on this interval")];
      if (!expoFits()) return [tx(NOSNAP)];
      // Phiên cũ: lần gọi đầu mất chừng 16 giây; lỗi (400) thì báo lỗi và nói đang hiện phiên nào.
      if (S.session && !st.day && d.session !== S.session) return [tx(fault.expo ? `error: ${fault.expo} (showing ${d.session || "latest"})` : `loading session ${S.session}…`)];
      if (fault.expo) return [tx(`error: ${fault.expo}`)];
      // Mẫu: "Exposure peak 680.00", chọn một kỳ thì "Exposure expiry 2026-12-23 · 0DTE peak 660.00"; Metric nào cũng ghi như vậy, không có tên greek (đọc 24/12). Nguồn có mấy trong bao nhiêu kỳ
      // và vì sao flip trống thì nằm ở chú thích của dòng.
      const M = chartMarks(d), it = d.expiries.find((q) => q.exp === d.exp), one = d.exp && d.exp !== "all" ? `${d.exp} · ${it ? dteOf(it) : "?"}DTE` : null;
      return [...(S.session ? ["session", [st.day || S.session]] : []), ...(one ? ["expiry", [one]] : []), "peak", [n2(d.peak ?? d.levels.gamma_wall), peakColor(d, S)],
        ...(S.levels ? ["CR", [strike(M.cr), K.pos], "PS", [strike(M.ps), K.neg], ...(M.flip == null ? [] : ["flip", [n2(M.flip), K.cFlip]]), "wall", [strike(M.wall), K.cWall]] : []), ...(expoEst(d, S.estVol) ? [tx(expoEst(d, S.estVol))] : [])];
    }
    const m = now("snap")?.expected_range;
    if (id === "range") return m ? ["±", [nf(m.move)], [`${nf(m.lower)} / ${nf(m.upper)}`], "open", [nf(m.ref)]] : miss("snap");
    if (id === "openi") return o ? ["C", [short(o.call, false, ""), COLORS.pos], "P", [short(o.put, false, ""), COLORS.neg], "most at", [strike(o.most_at)]] : miss("lay");
    if (id === "skew") return o ? ["ATM IV", [pct(o.atm_iv)]] : miss("lay");
    // Mẫu ghi bốn mức đầu tiên có số: "CR 680.00 PS 630.00 GW 680.00 CR 0DTE 680.00" (22/12, không có flip), "CR 680.00 PS 630.00 EOD Flip 674.18 GW 680.00" (23/12).
    // Nguồn không có số mọi kỳ (GLD) thì ghi "–", lý do ở chú thích.
    if (id === "eod") {
      const e = D.eod, S = st.set.eod, K = st.saved.eod;
      if (!S.status) return [];
      if (!e || e.greek !== S.greek || e.ticker !== app.ticker) return miss("eod");
      if (!drawnOn(S, st.iv)) return [tx("· off on this interval")];
      const four = [["CR", "call_resistance", K.cCall], ["PS", "put_support", K.cPut], ["EOD Flip", "gamma_flip", K.cFlip], ["GW", "gamma_wall", K.cWall]];
      const got = [...four.map(([n, k, c]) => [n, e[k], c, e.lack]), ...(S.zero ? four.map(([n, k, c]) => [`${n} 0DTE`, e.zero?.[k], c]) : [])].filter(([n, q, , why]) => q != null || (why && n !== "EOD Flip"));
      return [...got.slice(0, 4).flatMap(([n, q, c, why]) => [n, [n2(q), c, why]]), ...(fault.eod ? [tx(`· not refreshed: ${fault.eod}`)] : [])];
    }
    return o ? ["C", [short(o.call, false, ""), COLORS.pos], "P", [short(o.put, false, ""), COLORS.neg], "most at", [strike(o.most_at)], "IV", [pct(o.atm_iv)]] : miss("lay");
  }
  // Chỉ chạm DOM khi chữ đổi, nên rê chuột không làm chú giải nháy hay mất focus.
  function fill() {
    for (const [id] of IND) {
      const el = vals[id];
      if (!el?.isConnected) continue;
      const parts = info(id), sig = JSON.stringify(parts);
      if (el.dataset.sig === sig) continue;
      el.dataset.sig = sig;
      // Khoảng cách do CSS lo (4px nhãn–số, 7px giữa các cặp, như mẫu); dấu cách cỡ chữ 0 giữ lại cho trình đọc màn hình và khi chép chữ.
      el.replaceChildren(...parts.flatMap((q) => [h("span", { class: "sp", text: " " }), typeof q === "string" ? h("i", { text: q }) : Array.isArray(q) ? h("b", { text: q[0], style: q[1] ? `color:${q[1]}` : null, title: q[2] || null }) : h("span", { class: "tx", text: q.t })]));
    }
    const x = D.expo, y = D.lay;
    // OI là số suy ngược, nên các dòng dùng nó ghi nguồn và lưu ý của server.
    if (y) for (const id of ["openi", "oi", "skew"]) if (vals[id]?.isConnected) vals[id].parentNode.title = `Source: ${y.source}${y.source_note ? ` (${y.source_note})` : ""}. Expiry ${y.exp}, quotes ${y.option_time?.slice(0, 16).replace("T", " ") || "–"} ET.`;
    if (D.eod && vals.eod?.isConnected) vals.eod.parentNode.title = `Close of ${D.eod.date}: ${n2(D.eod.close)}. Source: ${D.eod.source} (${D.eod.source_note}).${D.eod.lack ? ` ${D.eod.lack}.` : ""}`;
    // Dòng Heat Tracker của mẫu không có chú thích; ở đây có, để mọi dòng đều nói nguồn, giờ và lý do flip trống.
    if (vals.heat?.isConnected) { const d = heatNow(); vals.heat.parentNode.title = d ? `Source: ${stamp(d)}, ${scope(d)}.${d.source_note ? ` ${d.source_note}.` : ""}${d.times.length && d.levels.flip == null ? ` Flip is blank: net ${NET[d.greek] || "gamma"} does not change sign within 0.684% of the price.` : ""}` : ""; }
    const m = D.snap?.expected_range;
    if (vals.range?.isConnected && m) vals.range.parentNode.title = `Source: ${stamp(D.snap)}. ${m.iv_note}. Centre: price at ${m.ref_time} ET.`;
    if (vals.expo?.isConnected && x) vals.expo.parentNode.title = `Source: ${x.source}${x.source_note ? ` (${because(x)})` : ""}. Session ${x.session || "latest"}, ${scope(x)}, greeks at ${x.gex_time?.slice(0, 16).replace("T", " ") || "–"} ET.${x.flip_note ? ` Flip: ${x.flip_note}` : ""}${expoFits() ? "" : " The source keeps only this one snapshot, so Replay draws it from that minute on."}`;
  }
  const focusKey = () => { const a = key.getRootNode().activeElement; return a && key.contains(a) ? a.dataset.k : null; };
  const refocus = (k) => { const b = k && key.querySelector(`[data-k="${k}"]`); if (b) b.focus(); return !!b; };
  // Dữ liệu về định kỳ chỉ cập nhật số; dựng lại dòng giữa lúc nhấn và nhả chuột sẽ làm mất cú bấm.
  let built = "";
  function legend() {
    const now = JSON.stringify([st.open, st.list, st.list.map((id) => !!st.on[id])]);
    drawn();
    if (now === built && key.firstChild) return fill();
    built = now;
    const keep = focusKey();
    const row = ([id, name]) => {
      const has = !!st.set[id], act = (k, label, html, fn) => h("button", { type: "button", class: "act", "data-k": `${id}-${k}`, "aria-label": `${label} ${name}`, title: label, html, onclick: fn });
      const more = actions(`More options for ${name}`, () => menu(id), { key: `${id}-more` });
      vals[id] = h("span", { class: "vals" });
      return h("div", { class: "row" + (st.on[id] ? "" : " off") }, h("button", { type: "button", "data-k": `${id}-name`, "aria-pressed": String(!!st.on[id]), text: name, onclick: () => flip(id) }), vals[id],
        h("span", { class: "acts" }, act("eye", st.on[id] ? "Hide" : "Show", st.on[id] ? icon.eye : icon.eyeOff, () => flip(id)), has ? act("gear", "Settings", icon.gear, () => settings(id)) : null, act("remove", "Remove", icon.trash, () => remove(id)), more));
    };
    for (const id in vals) delete vals[id];
    key.replaceChildren(...(st.open ? st.list.map((id) => row([id, NAME[id]])) : []), h("div", { class: "row more" }, h("button", { type: "button", "data-k": "fold", "aria-label": st.open ? "Collapse" : `Show ${st.list.length} indicator${st.list.length === 1 ? "" : "s"}`, html: st.open ? icon.up : `${icon.down}<span>${st.list.length}</span>`, onclick: () => { st.open = !st.open; legend(); } })));
    fill();
    if (keep && !refocus(keep)) canvas.focus({ preventScroll: true });
  }
  // Mục và thứ tự như menu More của mẫu (đọc 26/12/2026). "Move to" và "No scale" có tên trong menu, còn hình thì chưa ghi được nên chưa dựng.
  const menu = (id) => {
    const at = shown().indexOf(id), top = at === shown().length - 1, S = st.set[id], todo = { disabled: true, sub: "Not built yet: how it draws on the reference chart is not recorded." };
    return [["Visual order", null, { mark: icon.panel, items: [["Bring to front", () => lift(id, Infinity), { disabled: top }], ["Bring forward", () => lift(id, at + 1), { disabled: top }], ["Send backward", () => lift(id, at - 1), { disabled: !at }], ["Send to back", () => lift(id, 0), { disabled: !at }]] }],
      ...(S ? [["Visibility on intervals", null, { mark: icon.eye, items: spansFor(st.iv).map(([t, q], i) => [t, () => keep(id, { ...S, ...q }), { checked: i === spanOn(S, st.iv) }]) }]] : []),
      ["Move to", null, { mark: icon.fit, items: [["New pane above", null, todo], ["New pane below", null, todo]] }], ["Pin to scale (now price)", null, { mark: icon.copy, items: [["Pinned to price scale", () => {}, { checked: true }], ["No scale (fullscreen)", null, todo]] }],
      [st.on[id] ? "Hide" : "Show", () => flip(id), { mark: st.on[id] ? icon.eyeOff : icon.eye, cut: true }], ["Remove", () => remove(id), { mark: icon.trash }], ...(S ? [["Settings…", () => settings(id), { mark: icon.gear, cut: true }]] : [])];
  };
  // Thứ tự lớp chỉ tính các lớp đang có trên chart, gồm cả nến.
  const shown = () => st.order.filter((k) => k === "bars" || st.list.includes(k));
  const lift = (id, to) => { const rest = shown().filter((k) => k !== id), after = rest[Math.min(to, rest.length) - 1], o = st.order.filter((k) => k !== id); o.splice(after ? o.indexOf(after) + 1 : 0, 0, id); st.order = o; ask(); };
  const flip = (id) => { st.on[id] = !st.on[id]; if (st.on[id] && !st.list.includes(id)) st.list.push(id); legend(); ask(); };
  // Menu Indicators: chưa có trên chart thì thêm vào cuối chú giải, có rồi thì gỡ
  const toggle = (id) => (st.list.includes(id) ? remove(id, false) : flip(id));
  // Đổi cài đặt: greek hoặc kỳ hạn khác thì tải lại lớp đó.
  const use = (id, S) => { const was = st.set[id]; st.set[id] = S; if (S.greek !== was.greek || S.exp !== was.exp || S.session !== was.session || (id === "expo" && S.estVol !== was.estVol)) get(id, URL[id]()); legend(); ask(); };
  const keep = (id, S) => { use(id, S); st.saved[id] = { ...S }; saveSettings(id, S); };
  // Gỡ rồi thêm lại thì indicator về cài đặt mặc định và về chỗ cũ trong thứ tự lớp
  const remove = (id, back = true) => { st.list = st.list.filter((x) => x !== id); st.on[id] = false; const o = st.order.filter((k) => k !== id); o.splice(o.indexOf(LAYER.slice(0, LAYER.indexOf(id)).reverse().find((k) => o.includes(k))) + 1, 0, id); st.order = o; if (st.set[id]) keep(id, defaultsOf(id)); else { legend(); ask(); } if (back) refocus("fold"); };
  function settings(id, tab = "Inputs") {
    closeMenus();
    const exp = D.expo?.ticker === app.ticker ? D.expo.expiries.filter((e) => !st.day || e.exp >= st.day).map((e) => [e.exp, `${e.exp} · ${dteOf(e)}DTE`]) : [];
    // Đổi greek của Heat Tracker thì mẫu chỉ đổi hình sau Ok; Metric của Exposure đổi ngay, Cancel trả về (đọc 26/12/2026). EOD levels chưa đọc nên vẫn đổi ngay.
    const hold = id === "heat" && st.set[id].greek;
    openSettings(desk, id, st.set[id], { iv: st.iv, expiries: exp }, { tab, onChange: (S) => use(id, hold ? { ...S, greek: hold } : S), onClose: (S) => { use(id, { ...S }); st.saved[id] = { ...S }; fill(); refocus(`${id}-gear`) || canvas.focus({ preventScroll: true }); } });
  }

  // ---------- Chuột và phím ----------
  const at = (e) => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const point = ([x, y]) => {
    let p = priceAt(y);
    const b = bars[Math.round(ix(x))];
    if (st.magnet && b) p = b.slice(1, 5).reduce((m, q) => (Math.abs(q - p) < Math.abs(m - p) ? q : m));
    return [timeAt(x), p];
  };
  const add = (m) => { marks.push(m); redo = []; draft = null; picked = m; setTool("cross"); legend(); };
  const drop = (m) => { if (!m) return; marks = marks.filter((q) => q !== m); redo.push(m); picked = null; legend(); ask(); };
  // Chữ: gõ ngay tại chỗ bấm, Enter hoặc bấm ra ngoài thì giữ, Escape thì bỏ.
  const write = (p) => {
    const box = h("input", { class: "jot", type: "text", maxlength: 80, "aria-label": "Text", style: `left:${p[0]}px;top:${p[1] - 11}px` }), at = point(p);
    let open = true;
    const done = (keep) => { if (!open) return; open = false; const text = box.value.trim(); box.remove(); if (keep && text) add({ k: "text", p: [at], text }); else setTool("cross"); ask(); };
    box.onkeydown = (e) => { e.stopPropagation(); if (e.key === "Enter" || e.key === "Escape") { done(e.key === "Enter"); canvas.focus({ preventScroll: true }); } };
    box.onblur = () => done(true);
    zone.append(box); setTimeout(() => box.focus());
  };
  // Đặt một điểm của công cụ đang cầm: bấm chuột, hoặc Enter tại con trỏ bằng phím.
  const place = (p) => {
    if (st.tool === "text") return write(p);
    if (TOOLS[st.tool].points === 1) add({ k: st.tool, p: [point(p)] });
    else if (draft) { draft.p[1] = point(p); add(draft); }
    else draft = { k: st.tool, p: [point(p), point(p)], from: p };
    ask();
  };
  // Con trỏ bằng phím: sang trái, phải một nến; lên, xuống một phần mười khoảng cách hai vạch trục giá. Ra khỏi mép thì chart cuộn theo.
  const aim = (dx, dy) => {
    if (!bars.length) return;
    const b = box(), i = mouse ? Math.max(0, Math.round(ix(mouse[0])) + dx) : Math.min(bars.length - 1, Math.floor(ix(b.right - v.bw / 2)));
    const p = mouse ? (Math.round(priceAt(mouse[1]) / notch) + dy) * notch : bars[Math.max(0, i)][4];
    if (xi(i) < 0) v.off -= 1; else if (xi(i) > b.right) v.off += 1;
    keyed = true; mouse = [Math.min(b.right - 1, Math.max(0, xi(i))), Math.min(b.bottom - 1, Math.max(0, yOf(p)))];
    if (draft) draft.p[1] = point(mouse);
    ask();
  };
  // Chọn công cụ trên cột: tiêu điểm về chart; đi bằng phím thì con trỏ hiện sẵn ở nến cuối.
  const take = (k) => { setTool(k); canvas.focus({ preventScroll: true }); if (k !== "cross" && !mouse && canvas.matches(":focus-visible")) aim(0, 0); };
  const tally = () => { const n = marks.length, t = keyed && st.tool !== "cross" ? "Arrows move · Enter sets a point · Esc cancels" : `${app.ticker} · ${n} drawing${n === 1 ? "" : "s"}`; if (count.textContent !== t) count.textContent = t; };
  canvas.onpointerdown = (e) => {
    if (!bars.length) return;
    canvas.focus({ preventScroll: true });
    const p = at(e), b = box();
    canvas.setPointerCapture(e.pointerId);
    if (p[0] > b.right) { drag = { k: "price", y: p[1], r: [...range] }; return; }
    if (p[1] > b.bottom) { drag = { k: "time", x: p[0], bw: v.bw }; return; }
    if (st.tool === "cross" && e.shiftKey) { st.tool = "ruler"; } // Shift + kéo: đo, như mẫu
    if (st.tool !== "cross") return place(p);
    // Bấm trúng một hình thì chọn nó: kéo thân để dời cả hình, kéo đầu mút để sửa một điểm. Khoá hoặc đang ẩn thì không.
    const m = st.hide || st.lock ? null : marks[hitShape(marks, p, plot())];
    picked = m || null;
    if (m) { const q = m.p.map((c) => [xOf(c[0]) ?? 0, yOf(c[1])]), end = q.findIndex((c) => Math.hypot(c[0] - p[0], c[1] - p[1]) <= 7); drag = { k: "mark", m, from: p, at: q, end }; return ask(); }
    drag = { k: "pan", x: p[0], y: p[1], off: v.off, r: [...range], free: v.lo != null };
  };
  canvas.onpointermove = (e) => {
    const p = (mouse = at(e)), b = box();
    keyed = false;
    canvas.style.cursor = p[0] > b.right ? "ns-resize" : p[1] > b.bottom ? "ew-resize" : drag?.k === "pan" ? "grabbing" : st.tool === "cross" && !st.hide && !st.lock && (drag || hitShape(marks, p, plot()) >= 0) ? "pointer" : "crosshair";
    if (draft) draft.p[1] = point(p);
    if (drag?.k === "mark") drag.m.p = drag.at.map((c, i) => (drag.end >= 0 && i !== drag.end ? drag.m.p[i] : (drag.end >= 0 ? point : ([x, y]) => [timeAt(x), priceAt(y)])([c[0] + p[0] - drag.from[0], c[1] + p[1] - drag.from[1]])));
    if (drag?.k === "pan") {
      v.off = Math.min(bars.length ? (W - AXW) / v.bw - 3 : 5, Math.max(5 - bars.length, drag.off - (p[0] - drag.x) / v.bw));
      if (drag.free) { const [lo, hi] = drag.r.map(F), d = ((p[1] - drag.y) / b.bottom) * (hi - lo); v.lo = Fi(lo + d); v.hi = Fi(hi + d); }
    } else if (drag?.k === "price") { const f = Math.exp((p[1] - drag.y) / 220), [lo, hi] = drag.r.map(F), m = (lo + hi) / 2, half = ((hi - lo) / 2) * f; v.lo = Fi(m - half); v.hi = Fi(m + half); } else if (drag?.k === "time") v.bw = Math.min(40, Math.max(1.2, drag.bw * Math.exp((p[0] - drag.x) / 260)));
    ask();
  };
  canvas.onpointerup = canvas.onpointercancel = (e) => { drag = null; if (draft && Math.hypot(at(e)[0] - draft.from[0], at(e)[1] - draft.from[1]) > 6) add(draft); ask(); };
  canvas.onpointerleave = () => { mouse = null; ask(); };
  canvas.onblur = () => { if (keyed) { keyed = false; mouse = null; ask(); } };
  const home = () => { v.lo = v.hi = null; v.off = 5; v.bw = 7; ask(); };
  canvas.ondblclick = (e) => { if (at(e)[0] > W - AXW) { v.lo = v.hi = null; ask(); } else home(); };
  const zoom = (f, x) => { const i = ix(x), w = Math.min(40, Math.max(1.2, v.bw * f)); v.off = i - (bars.length - 1) - 0.5 + (W - AXW - x) / w; v.bw = w; ask(); };
  canvas.addEventListener("wheel", (e) => { e.preventDefault(); const [x] = at(e); if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) v.off -= (e.deltaX || e.deltaY) / v.bw / 2; else zoom(Math.exp(-e.deltaY * 0.0015), x); ask(); }, { passive: false });
  canvas.onkeydown = (e) => {
    const quick = e.altKey && { KeyT: "line", KeyF: "fib", KeyR: e.shiftKey ? "rect" : null, KeyH: e.ctrlKey || e.metaKey ? "hide" : null }[e.code]; // phím tắt như mẫu
    if (quick) { e.preventDefault(); return quick === "hide" ? eye.click() : take(quick); }
    const way = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.key], busy = st.tool !== "cross";
    if (way && (busy || e.shiftKey)) { e.preventDefault(); return aim(...way); }
    if (busy && e.key === "Enter") { e.preventDefault(); if (!mouse) aim(0, 0); return place(mouse); }
    // Khung giá: lên, xuống thì dời 5%; kèm Ctrl thì co giãn 10%.
    if (way?.[1] && bars.length) { e.preventDefault(); const [lo, hi] = (v.lo != null ? [v.lo, v.hi] : range).map(F), d = (hi - lo) * (e.ctrlKey ? -0.05 : 0.05) * way[1]; v.lo = Fi(e.ctrlKey ? lo - d : lo + d); v.hi = Fi(hi + d); return ask(); }
    const n = { ArrowLeft: () => (v.off -= 5), ArrowRight: () => (v.off += 5), "+": () => zoom(1.15, W - AXW), "=": () => zoom(1.15, W - AXW), "-": () => zoom(1 / 1.15, W - AXW), Home: home, Escape: () => { draft = picked = null; if (keyed) { keyed = false; mouse = null; } setTool("cross"); }, Delete: () => drop(picked || marks.at(-1)), Backspace: () => drop(picked) }[e.key];
    if (!n) return;
    e.preventDefault(); n(); ask();
  };

  // ---------- Thanh công cụ ----------
  const tb = (ic, label, fn, o = {}) => h("button", { type: "button", class: "tb" + (o.text ? "" : " sq"), "aria-label": label, title: label, "aria-pressed": o.press == null ? null : String(o.press), html: ic || "", onclick: fn }, o.text ? h("span", { text: o.text }) : null);
  const rail = h("div", { class: "rail", role: "toolbar", "aria-label": "Drawing tools" }), press = (b, on) => b.setAttribute("aria-pressed", String(on));
  // Cột công cụ theo thứ tự của mẫu. Nhóm nhiều công cụ có mũi tên mở danh sách; nút giữ công cụ chọn sau cùng.
  const KEYS = { line: " (Alt+T)", fib: " (Alt+F)", rect: " (Alt+Shift+R)", ruler: " (Shift + drag)" }, SHAPE = { rect: "frame", ray: "line", vline: "hline", short: "long" };
  const cursor = tb(icon.cross, "Cross", () => setTool("cross"), { press: true });
  const tools = GROUPS.map(([group, list]) => {
    const g = { on: list[0][0], list, el: null }, btn = tb("", "", () => take(g.on), { press: false });
    g.show = () => { const [k, name] = list.find((t) => t[0] === g.on); btn.innerHTML = icon[SHAPE[k] || k]; btn.title = name + (KEYS[k] || ""); btn.setAttribute("aria-label", name); press(btn, st.tool === k); btn.classList.toggle("turn", k === "vline" || k === "short"); };
    g.el = h("div", { class: "tool" }, btn, list.length > 1 ? actions(group, () => list.map(([k, name]) => [name, () => take(k), { checked: k === g.on }]), { cls: "arr", html: icon.next }) : null);
    return g;
  });
  function setTool(k) { st.tool = k; if (k !== "cross") picked = null; else draft = null; press(cursor, k === "cross"); for (const g of tools) { if (g.list.some((t) => t[0] === k)) g.on = k; g.show(); } ask(); }
  const mag = tb(icon.magnet, "Magnet: snap to open, high, low, close", () => press(mag, (st.magnet = !st.magnet)), { press: false });
  const lock = tb(icon.unlock, "Lock all drawings", () => { press(lock, (st.lock = !st.lock)); lock.innerHTML = st.lock ? icon.lock : icon.unlock; lock.title = st.lock ? "Unlock all drawings" : "Lock all drawings"; picked = null; ask(); }, { press: false });
  const eye = tb(icon.eye, "Hide all drawings (Ctrl+Alt+H)", () => { press(eye, (st.hide = !st.hide)); eye.innerHTML = st.hide ? icon.eyeOff : icon.eye; picked = null; ask(); }, { press: false });
  const bin = tb(icon.trash, "Remove drawings", () => { redo = []; marks = []; picked = null; legend(); ask(); });
  rail.append(cursor, ...tools.map((g) => g.el), h("hr"), mag, lock, eye, bin);
  // Bấm bằng chuột xong thì trả tiêu điểm về chart: cột mờ lại khi chuột rời đi và phím tắt dùng được ngay. Đi bằng bàn phím (detail = 0) thì giữ nguyên chỗ.
  rail.onclick = (e) => { if (e.detail) canvas.focus({ preventScroll: true }); };
  setTool("cross");

  const iv = h("div", { role: "group", "aria-label": "Interval", style: "display:flex;gap:1px" });
  // Đổi khung chỉ đổi trạng thái nhấn của nút, không dựng lại nút: dựng lại thì đi bằng bàn phím bị mất tiêu điểm.
  iv.append(...FRAMES.map((f) => h("button", { type: "button", class: "tb", text: f, onclick: () => setIv(f) })));
  const drawIv = () => [...iv.children].forEach((b) => press(b, b.textContent === st.iv));
  const setIv = (f) => { const was = URL.heat(); st.iv = f; pause(); v.lo = v.hi = null; v.off = 5; D.bars = []; bars = []; drawIv(); more.redraw(); act.textContent = `${app.ticker} · ${st.iv}`; if (URL.heat() !== was) { D.heat = null; get("heat", URL.heat()); } legend(); ask(); loadBars(); };
  const more = pick("All intervals", () => FRAMES.map((f) => [f, { "1h": "1 hour", "4h": "4 hours", D: "1 day", W: "1 week" }[f] || `${parseInt(f)} minute${f === "1m" ? "" : "s"}`]), () => st.iv, setIv, { cls: "tb", chevron: true, label: () => "" });
  // "TradingView candles": chart nhúng của TradingView; Replay của tool chạy trên nến trtrade1 nên tắt khi chọn kiểu này.
  const type = pick("Chart type", () => [["candles", "Candles"], ["ohlc", "Bars"], ["line", "Line"], ["tv", "TradingView candles"]], () => st.type, (k) => { st.type = k; if (k === "tv") stopReplay(); ask(); }, { cls: "tb", label: () => h("span", { class: "ic", html: icon.candle }) });
  const eth = tb(null, "Extended hours", () => { press(eth, (st.eth = !st.eth)); if (st.replay != null) jump(st.replay); sift(); ask(); }, { text: "ETH", press: true });
  eth.classList.add("eth");
  const ind = actions("Indicators", () => IND.map(([id, n]) => [n, () => toggle(id), TODO.has(id) ? { sub: "Not built yet: how it draws on the reference chart is not recorded.", disabled: true } : { sub: ABOUT[id], checked: st.list.includes(id) }]), { cls: "tb", html: `${icon.trend}<span>Indicators</span>`, key: "indicators" });
  const frames = h("div", { class: "frames" }, app.symbol(), h("span", { class: "gap" }), iv, more, h("span", { class: "gap" }), type, eth, h("span", { class: "gap" }), ind);
  drawIv();

  // Replay: một đồng hồ chạy trong phiên của ngày cuối; nến, lưới Heat Tracker và các mức chỉ hiện tới giờ đó.
  // Hàng nút, thứ tự và kích thước đo trên ảnh mẫu 22/12. Thanh trượt chạy hết phiên: 04:00–20:00 khi có nến ngoài giờ (16:00 nằm ở 75%, như mẫu), không thì 09:30–16:00.
  let play = 0, speed = 5, begin = null; // begin: giờ bắt đầu xem; nút về đầu trở lại đây, không phải 09:30 (mẫu, 26/12/2026)
  // Hai đầu của đồng hồ, giây; null khi không có phiên trong ngày. Phiên đang chạy hoặc đóng sớm thì dừng ở nến cuối.
  const span = () => {
    const last = D.bars.at(-1);
    if (!intraday() || !last) return null;
    const nine = nineOf(last[0]), from = nine + (wide() ? -18000 : 1800), to = nine + (wide() ? 39600 : 25200), own = D.bars.filter((x) => x[0] >= from && x[0] < to);
    return own.length ? [from, Math.min(to, own.at(-1)[0] + D.step)] : null;
  };
  // Số chỉ có một ảnh chụp thì Replay chưa tới giờ chụp là chưa có: không vẽ số của tương lai.
  const now = (name) => (known(D[name], st.replay) ? D[name] : null);
  const expoFits = () => st.replay == null || !D.expo?.gex_time || st.replay >= Date.parse(D.expo.gex_time) / 1000;
  const jump = (t) => { const s = span(); if (!s) { if (!intraday()) return stopReplay(); st.replay = t; return clockface(); } st.replay = Math.max(s[0], Math.min(s[1], t)); if (st.replay === s[1]) pause(); sift(); if (st.day && URL.expo() !== want.expo) get("expo", URL.expo()); clockface(); legend(); ask(); };
  // Nhảy tới một giờ: khung giá đã kéo tay mà nến cuối nằm ngoài thì về tự động, để chart không trống.
  const seek = (t) => { jump(t); const c = bars.at(-1)?.[4]; if (v.lo != null && c != null && (c < Math.min(v.lo, v.hi) || c > Math.max(v.lo, v.hi))) v.lo = v.hi = null; };
  const move = (d) => jump(st.replay + d * D.step);
  const pause = () => { clearInterval(play); play = 0; run.innerHTML = icon.play; run.title = "Play"; run.setAttribute("aria-label", "Play"); };
  // Tốc độ tính bằng phút của phiên mỗi giây, khung nào cũng vậy (mẫu: 5× ở khung 5m chạy 30 phút trong 6 giây).
  const start = () => { clearInterval(play); let t = performance.now(); const bar = (D.step / 60 / speed) * 1000; play = setInterval(() => { const n = Math.floor((performance.now() - t) / bar + 0.01); if (n > 0 && D.bars.length) { t += n * bar; move(n); } }, Math.max(33, Math.min(bar, 250))); run.innerHTML = icon.pause; run.title = "Pause"; run.setAttribute("aria-label", "Pause"); };
  const key2 = (ic, label, fn, cls = "go") => h("button", { type: "button", class: cls, "aria-label": label, title: label, html: ic, onclick: fn });
  const restart = () => { const s = span(); if (s) seek(begin != null && begin < s[1] ? begin : nineOf(s[1]) + 1800); };
  const run = key2(icon.play, "Play", () => { if (play) return pause(); const s = span(); if (s && st.replay >= s[1]) restart(); start(); });
  // Đổi ngày: giữ giờ đang xem; khung giá và khung giờ về tự động (mẫu, 26/12/2026). Số của ngày cũ bị xoá ngay, để không vẽ số ngày này dưới tên ngày kia.
  // Câu báo nằm đè dưới thanh Replay và tự tắt, để thanh không đổi chiều cao và chart không nhảy.
  const say = h("small", { class: "say", role: "status" });
  let hush = 0;
  const tell = (text) => { say.textContent = text; clearTimeout(hush); if (text) hush = setTimeout(() => (say.textContent = ""), 6000); };
  const empty = () => { Object.assign(D, { bars: [], from: null, heat: null, gex: null, expo: null, eod: null, lay: null, trig: null, snap: null }); for (const k in fault) fault[k] = ""; bars = []; };
  const setDay = (d) => { st.replay = begin = nineOf(Date.parse(`${d}T17:00:00Z`) / 1000) + st.replay - nineOf(st.replay); st.day = d; };
  // Ngày nghỉ thì sang phiên kế (mẫu: chọn 26/11/2026 ra 27/11); ngoài khoảng nguồn có thì ở nguyên.
  const goDay = (asked) => {
    const d = pickDay(days, asked);
    if (!d) { clockface(); return tell(days.length ? `No trtrade1 numbers for ${asked}. Sessions run from ${days[0]} to ${days.at(-1)}` : `Other days not available: ${daysErr || "loading the list"}`); }
    tell(d === asked ? "" : `No session on ${asked}, opened ${d}`);
    if (d === st.day || st.replay == null) return clockface();
    pause();
    setDay(d);
    empty(); home(); build(); clockface(); legend(); load();
  };
  const turn = (n) => { const i = days.indexOf(st.day), d = days[i + n]; if (i >= 0 && d) goDay(d); else tell(!days.length ? `Other days not available: ${daysErr || "loading the list"}` : n < 0 ? `trtrade1 starts at ${days[0]}` : "This is the latest session"); };
  const before = key2(icon.prev, "Previous trading day", () => turn(-1), "box"), after = key2(icon.next, "Next trading day", () => turn(1), "box");
  const day2 = h("input", { class: "box dmy", type: "date", "aria-label": "Replay date" });
  day2.onchange = () => { if (day2.value >= "2000") goDay(day2.value); }; // đang gõ dở năm (0002, 0020) thì chưa nhận
  day2.onblur = () => clockface();
  const hour = h("input", { class: "box", type: "text", inputmode: "numeric", maxlength: 5, "aria-label": "Replay time, New York", title: "Type a time, HH:MM" });
  hour.onchange = () => { const m = /^(\d{1,2}):?(\d{2})$/.exec(hour.value.trim()), ok = m && +m[1] < 24 && +m[2] < 60; if (ok && st.replay != null) { pause(); seek(nineOf(st.replay) + (+m[1] - 9) * 3600 + m[2] * 60); begin = st.replay; } clockface(); };
  hour.onkeydown = (e) => { if (e.key === "Enter") hour.blur(); };
  const rate = h("select", { class: "rate", "aria-label": "Speed, session minutes per second", title: "Session minutes per second", onchange: () => { speed = +rate.value; if (play) start(); } }, [1, 2, 5, 10, 30, 60].map((n) => h("option", { value: n, text: `${n}×` })));
  rate.value = String(speed);
  const slide = h("input", { type: "range", "aria-label": "Replay position", oninput: () => { pause(); seek(+slide.value); } });
  const rp = h("div", { class: "replay", hidden: true, role: "toolbar", "aria-label": "Replay" }, h("span", { class: "now", text: "Replay" }),
    h("span", { class: "days" }, before, day2, after), h("span", { class: "days" }, hour, h("small", { text: "ET" })), say,
    h("span", { class: "days steps" }, key2(icon.first, "Back to the start", () => { pause(); restart(); }), key2(icon.back, "Step back", () => { pause(); move(-1); }), run, key2(icon.step, "Step forward", () => { pause(); move(1); })),
    rate, slide, h("button", { type: "button", class: "tb", html: `${icon.x}<span>Exit</span>`, "aria-label": "Exit replay", onclick: () => stopReplay() }));
  function clockface() {
    if (st.replay == null) return;
    const s = span(), held = hour.getRootNode().activeElement, i = days.indexOf(st.day);
    if (held !== day2) day2.value = iso(st.replay);
    if (days.length && day2.max !== days.at(-1)) Object.assign(day2, { min: days[0], max: days.at(-1) }); // đặt lại lúc đang gõ thì trình duyệt quên chữ số vừa gõ
    before.setAttribute("aria-disabled", String(i < 1)); after.setAttribute("aria-disabled", String(i < 0 || i === days.length - 1));
    if (held !== hour || play) hour.value = clock(st.replay);
    slide.disabled = !s;
    if (!s) return;
    const full = nineOf(s[1]) + (wide() ? 39600 : 25200);
    Object.assign(slide, { min: s[0], max: full, step: D.step, value: st.replay });
    slide.style.setProperty("--at", `${((st.replay - s[0]) / (full - s[0])) * 100}%`);
    slide.setAttribute("aria-valuetext", `${clock(st.replay)} ET`);
  }
  function stopReplay() {
    if (st.replay == null) return;
    pause();
    const old = past(), was = URL.eod();
    st.replay = st.day = begin = null; rp.hidden = true; tell(""); press(rb, false);
    if (old) { empty(); home(); build(); load(); } else { D.expo = null; get("expo", URL.expo()); if (URL.eod() !== was) get("eod", URL.eod()); }
    sift(); legend(); ask();
  }
  const rb = tb(icon.history, "Replay the session", () => {
    if (st.replay != null) return stopReplay();
    const s = span();
    if (!s) return;
    rp.hidden = false; press(rb, true); v.lo = v.hi = null; v.off = 5;
    jump(nineOf(s[1]) + 1800); begin = st.replay; // 09:30 như hướng dẫn mẫu mục 10: chưa nến nào của phiên đóng, nến đầu hiện ở bước kế
    loadDays().then(() => { if (st.replay == null || st.day || !days.length) return; st.day = days.at(-1); D.eod = D.expo = null; clockface(); legend(); ask(); get("eod", URL.eod()); get("expo", URL.expo()); });
  }, { text: "Replay", press: false });

  const desk = h("div", { class: "desk", "data-frames": st.frames }), sideBtn = tb(icon.panel, "Side panel", () => { st.side = !st.side; press(sideBtn, st.side); desk.classList.toggle("solo", !st.side); side.hidden = !st.side; ask(); }, { text: "Side panel", press: true });
  const single = tb(icon.single, "Chart only", () => { if (st.side) sideBtn.click(); }, { text: "Single" });
  const layouts = pick("Saved layouts", () => [["", "Layouts"], [1, "1 frame"], [2, "2 frames"], [3, "3 frames"]], () => "", (n) => { if (n) { if (!st.side) sideBtn.click(); setFrames(n); } }, { cls: "tb", label: () => h("span", { class: "ic", html: `${icon.copy}<span>Layouts</span>` }) });
  const undoB = tb(icon.undo, "Undo drawing", () => { if (marks.length) { redo.push(marks.pop()); picked = null; legend(); ask(); } }), redoB = tb(icon.redo, "Redo drawing", () => { if (redo.length) { marks.push(redo.pop()); legend(); ask(); } });
  function drawn() { const n = marks.length; tally(); undoB.disabled = !n; redoB.disabled = !redo.length; bin.disabled = !n; bin.title = `Remove ${n} drawing${n === 1 ? "" : "s"}`; }
  const bar = h("div", { class: "tools" }, single, layouts, sideBtn, rb, undoB, redoB, count, tb(icon.fit, "Reset view", home));
  const logB = h("button", { type: "button", class: "log", text: "L", title: "Logarithmic price scale", "aria-label": "Logarithmic price scale", "aria-pressed": "false", onclick: () => { st.log = !st.log; press(logB, st.log); ask(); } });
  zone.append(logB);
  const pane = h("section", { class: "pane", "aria-label": "Chart" }, bar, rp, h("div", { class: "body" }, rail, h("div", { class: "zone" }, frames, zone)));

  // ---------- Khung bên phải ----------
  const KINDS = { expo: ["Exposure", expoFrame], trig: ["Triggers", trigFrame], levels: ["Key Levels", levelFrame] };
  const row = h("div", { class: "wall" }), sizes = [1, 2, 3].map((n) => tb(icon[["one", "two", "three"][n - 1]], `${n} frame${n > 1 ? "s" : ""}`, () => setFrames(n), { press: n === st.frames }));
  const act = h("span"), side = h("aside", { class: "side2", "aria-label": "Side panel" }, h("div", { class: "strip" }, act, h("small", { text: "Active" }), h("div", { class: "end" }, sizes)), row);
  function setFrames(n) { st.frames = desk.dataset.frames = n; sizes.forEach((b, i) => press(b, i + 1 === n)); build(); }
  function build() {
    act.textContent = `${app.ticker} · ${st.iv}`;
    wall = [];
    row.replaceChildren(...st.slots.slice(0, st.frames).map((_, i) => {
      const f = h("section", { class: "frame" }), mk = () => { const b = KINDS[st.slots[i]][1](), held = f.contains(f.getRootNode().activeElement); wall[i] = b; f.replaceChildren(h("header", {}, pick("Frame content", () => Object.entries(KINDS).map(([k, x]) => [k, x[0]]), () => st.slots[i], (k) => { st.slots[i] = k; mk(); }), h("span", { class: "end", text: app.ticker })), ...b.el); f.setAttribute("aria-label", KINDS[st.slots[i]][0]); if (held) f.querySelector("header button").focus(); ask(); };
      mk();
      return f;
    }));
  }
  const oiOf = (d) => (d.oi_session ? ` · OI ${day(d.oi_session)}` : ""); // Replay: OI là của phiên trước, phải nói ra
  // Khung Exposure dùng chung trục giá với chart, nên strike nằm ngang hàng với nến
  function expoFrame() {
    const c = h("canvas", { role: "img", "aria-label": "Net GEX by strike" }), fill = h("div", { class: "fill" }, c), read = h("div", { class: "read" });
    const paintIt = () => {
      const d = D.expo, w = fill.clientWidth, hh = fill.clientHeight;
      if (!d) read.textContent = fault.expo === NOPRIOR ? NOPRIOR : fault.expo ? `error: ${fault.expo}` : "Loading…";
      else if (!expoFits()) read.textContent = NOSNAP;
      if (!d || !expoFits()) c.width = 0; // bỏ hình cũ, để không còn cột của giờ khác
      if (!d || !expoFits() || !w || !bars.length) return;
      const spot = st.replay == null ? d.spot : bars.at(-1)[4]; // Replay: cột đứng yên, chỉ giá chạy
      const dpr = devicePixelRatio || 1, g = c.getContext("2d");
      c.width = Math.round(w * dpr); c.height = Math.round(hh * dpr); c.style.width = w + "px"; c.style.height = hh + "px"; g.setTransform(dpr, 0, 0, dpr, 0, 0);
      const shift = zone.getBoundingClientRect().top - fill.getBoundingClientRect().top, below = -shift > zone.clientHeight * 0.6;
      // Màn hẹp: khung nằm dưới chart nên không còn ngang hàng, chia lại cùng khoảng giá theo chiều cao khung
      const y = below ? (p) => frac(p) * hh : (p) => yOf(p) + shift, ax = w * 0.35, lane = 36 * K, len = ax - lane, L = d.levels;
      const net = nearRows(d).map((r) => [r[0], r[1] + r[2]]), max = Math.max(1, ...net.map((r) => Math.abs(r[1]))), gap = Math.abs(y(net[1]?.[0] ?? 1) - y(net[0]?.[0] ?? 0)), tall = Math.min(18, gap * 0.6), skip = Math.max(1, Math.ceil((12 * K) / gap));
      read.replaceChildren("peak ", h("span", { style: `color:${peakColor(d, COLORS) || COLORS.pos}`, text: nf(d.peak ?? L.gamma_wall) }), d.estimated ? " · est. volume" : "", h("em", { text: stamp(d) + oiOf(d), title: d.source_note || null }));
      const ys = y(spot), line = (x0, x1, yy, col, dash, lw = 1) => { g.strokeStyle = col; g.lineWidth = lw; g.setLineDash(dash); g.beginPath(); g.moveTo(x0, yy); g.lineTo(x1, yy); g.stroke(); g.setLineDash([]); };
      g.fillStyle = "rgba(232,236,244,.07)"; g.fillRect(0, ys - Math.min(20, gap * 0.36), w, Math.min(40, gap * 0.72));
      g.strokeStyle = "rgba(232,236,244,.3)"; g.setLineDash([1, 3]); g.beginPath(); g.moveTo(ax, 0); g.lineTo(ax, hh); g.stroke(); g.setLineDash([]);
      const M = greekMarks(d), tone = {}; if (M.wall != null) tone[M.wall] = COLORS.wall; if (M.cr && !tone[M.cr]) tone[M.cr] = COLORS.pos; if (M.ps && !tone[M.ps]) tone[M.ps] = COLORS.neg;
      g.font = `${10.5 * K}px ${MONO}`; g.textBaseline = "middle";
      net.forEach(([k, q], i) => { const yy = y(k); if (yy < -20 || yy > hh + 20) return; fadeBar(g, ax, yy, Math.sign(q) * Math.max(1.5, (Math.abs(q) / max) * len), tall, q > 0 ? COLORS.pos : COLORS.neg, tone[k], !!tone[k]); if (tone[k] || i % skip === 0) { g.fillStyle = tone[k] || "#c0c7d4"; g.textAlign = "left"; g.fillText(strike(k), 6, yy); } });
      const rows = [[M.cr, "CALL RESISTANCE", COLORS.pos], [M.ps, "PUT SUPPORT", COLORS.neg], [M.wall, M.wallName, COLORS.wall], [M.flip, M.flipName, COLORS.flip], [spot, "SPOT", "#e8ecf4"]].filter((r) => r[0] != null).map((r) => [...r, y(r[0])]).filter((r) => r[3] > 0 && r[3] < hh).sort((a, b) => a[3] - b[3]);
      const low = { left: -99, right: -99 }; g.font = `${9.5 * K}px ${MONO}`; g.textBaseline = "alphabetic";
      // Đường trước, chữ sau (có viền tối) để nhãn bị đẩy xuống không bị đường mức khác cắt ngang
      for (const [, name, col, yy] of rows) { const s = name === "SPOT", l = name === "PUT SUPPORT"; line(l || name !== "CALL RESISTANCE" ? lane : ax, l ? ax : w - 6, yy, col, s ? [2, 3] : [5, 4], s ? 1.4 : 1); }
      g.lineJoin = "round"; g.lineWidth = 3; g.strokeStyle = "#0a0b0f";
      for (const [q, name, col, yy] of rows) { const s = name === "SPOT", l = name === "PUT SUPPORT" || (name === M.wallName && q === M.ps), t = `${name} ${s || name === M.flipName ? nf(q) : strike(q)}`, at = l ? "left" : "right", ty = (low[at] = Math.max(yy - 4, low[at] + 11 * K)); g.textAlign = at; if (ty > yy - 3.5) { const tw = g.measureText(t).width; g.clearRect(l ? lane + 3 : w - 7 - tw - 3, ty - 9 * K, tw + 6, 12 * K); } g.strokeText(t, l ? lane + 6 : w - 7, ty); g.fillStyle = col; g.fillText(t, l ? lane + 6 : w - 7, ty); }
    };
    return { el: [read, fill], paint: paintIt };
  }
  function levelFrame() {
    const n = h("div", { class: "note" });
    let was;
    return { el: [h("div", { class: "fill" }, n)], paint() {
      const d = D.expo && expoFits() ? D.expo : null;
      if (d && was !== d) { was = d; n.replaceChildren(...levelTiles(d), h("p", { class: "from", text: stamp(d) + oiOf(d), title: d.source_note || null })); }
      else if (!d) { was = null; n.textContent = D.expo ? NOSNAP : fault.expo === NOPRIOR ? NOPRIOR : fault.expo ? `error: ${fault.expo}` : "Loading…"; }
    } };
  }
  // Khung Triggers: chỉ nêu dữ kiện tính được, không đưa khuyến nghị giao dịch
  function trigFrame() {
    const n = h("div", { class: "note" });
    let was = "";
    return { el: [h("div", { class: "fill", tabindex: 0 }, n)], paint() {
      // Trong Replay: giá, flip, GWAP và các lần bắn lấy tới giờ đang xem; ảnh chụp muộn hơn giờ đó thì để trống.
      const T = st.replay, x = D.expo && expoFits() ? D.expo : null, s = now("snap"), g = T == null || !D.gex ? null : gammaAt(D.gex, T);
      const a = g ? { ...D.gex, spot: bars.at(-1)?.[4], levels: { ...D.gex.levels, flip: g.flip, gwap: g.gwap } } : D.gex, t = T == null || !D.trig ? D.trig : firedBy(D.trig, iso(T), T);
      const sig = [a, t, s, x].map((q) => (q ? q.option_time || q.last_tick || 1 : 0)).join() + app.ticker + (fault.gex || "") + (fault.trig || "") + (T == null ? "" : [T, a?.spot, bars.length].join());
      if (sig === was) return;
      if (!(a || t)) { const bad = fault.gex || (fault.trig !== LATEST && fault.trig); if (bad) n.textContent = `error: ${bad}`; else if (fault.trig) n.textContent = "Loading…"; return; }
      was = sig;
      const spot = a?.spot, f = a?.levels.flip, above = f != null && spot >= f, k = f == null ? "#8c939f" : above ? C.call : C.put, m = s?.expected_range, bal = x ? x.balance[0] + x.balance[1] : null;
      const cell = (l, b, sub, col, d) => h("div", { class: "cell", title: d ? `Source: ${stamp(d)}` : null }, h("span", { text: l }), h("b", { text: b, style: col ? `--k:${col}` : null }), h("small", { text: sub }));
      n.replaceChildren(h("div", { class: "eyebrow" }, "Gamma regime", h("span", { text: !a ? "" : T == null ? `${a.source} ${a.option_time.slice(11, 16)} ET` : `${a.source} ${day(iso(T))} ${clock(T)} ET`, title: a ? `Source: ${stamp(a)}` : null })),
        h("div", { class: "call", style: `--k:${k}` }, h("b", { text: !a ? (fault.gex ? "No gamma data" : "Loading…") : g && !g.at ? "No finished column yet" : f == null ? "No flip near price" : above ? "Price above flip" : "Price below flip" }), h("span", { text: !a && fault.gex ? fault.gex : `flip ${nf(f)} · spot ${nf(spot)}` })),
        h("div", { class: "cells" }, cell("Spot vs flip", f == null ? "–" : `${spot >= f ? "+" : "−"}${nf(Math.abs(spot - f))}`, `${scope(a)}, since 09:30`, k, a), cell("Expected move", m ? `±${nf(m.move)}` : "–", m ? `${nf(m.lower)} / ${nf(m.upper)}` : D.snap && !s ? NOSNAP : fault.snap || "", C.ink, s), cell("Net gamma", x ? short(bal, true) : "–", x ? `per 1%, ${scope(x)}${T == null ? "" : x.oi_session ? `, 09:31, OI ${day(x.oi_session)}` : `, close ${day(x.session)}`}` : D.expo ? NOSNAP : "", bal > 0 ? C.call : C.put, x), cell("GWAP", nf(a?.levels.gwap), a && a.levels.gwap == null ? reason(a, "GWAP") : "0DTE, cumulative", null, a)),
        h("div", { class: "eyebrow" }, "Fired today", h("span", { text: !t ? "" : T != null ? `up to ${clock(T)} ET` : t.last_tick ? `checked ${t.last_tick.slice(11, 16)} ET` : "", title: t ? `Source: ${stamp(t)}` : null })), T != null && t && !t.events.length ? h("p", { class: "from", text: "Nothing had fired by this time." }) : t || !fault.trig ? fires(t, 12) : h("p", { class: "from", text: fault.trig }),
        ...(T == null ? [h("div", { class: "eyebrow" }, "Watching", h("span", { text: t ? `${new Set(t.rules.map((r) => r.id)).size} rules` : "" })), rules(t)] : [])); // trạng thái luật là của lúc này, không phải của giờ đang xem
    } };
  }

  desk.append(pane, side);
  const ro = new ResizeObserver(ask);
  ro.observe(zone);
  const second = setInterval(() => { if (!document.hidden && intraday()) ask(); }, 1000), quick = setInterval(() => { if (!document.hidden && !past()) loadBars(); }, 20000);
  app.tick = load;
  // Bảng nguồn và giờ (ô trạng thái trên cùng): một dòng cho mỗi loại số trên trang chart. Heat Tracker ở 4h, D, W không gọi số nên không có dòng.
  app.sources = () => { const X = (id) => st.set[id].greek.toUpperCase(); return [
    st.type === "tv" ? ["Candles", { source: "TradingView", at: "live, set by the embedded chart", source_note: "Vantage CFD quotes, not exchange trades. The frames on the right still use trtrade1." }] : ["Candles", D.from, err],
    HEAT_MIN[st.iv] ? [`Heat Tracker · ${X("heat")} ${st.iv}`, D.heat, fault.heat] : null, [`Exposure, Key Levels, net gamma · ${X("expo")}`, D.expo && { ...D.expo, source_note: D.expo.source_note && because(D.expo) }, fault.expo], [`EOD levels · ${X("eod")}`, D.eod, fault.eod],
    ["Gamma regime, GWAP", D.gex, fault.gex], ["Open interest, OI × IV, Volatility skew", D.lay, fault.lay], ["Expected range, Expected move", D.snap, fault.snap], ["Triggers", D.trig, fault.trig]].filter(Boolean); };
  // Đổi mã trong Replay giữ ngày và giờ đang xem (mẫu, quan-sat-mau.md). Mã mới không có phiên đó thì sang phiên kế, như chọn ngày nghỉ.
  app.onTicker = () => {
    const on = st.replay != null, t = app.ticker, asked = st.day;
    if (on) pause();
    empty(); days = []; marks = []; redo = []; picked = null; home(); build(); legend();
    if (!on) return load();
    loadDays().then(() => {
      if (t !== app.ticker || st.replay == null) return;
      const d = (asked && pickDay(days, asked)) || days.at(-1);
      if (d && d !== asked) { if (asked) tell(`${t} has no session on ${asked}, opened ${d}`); setDay(d); }
      clockface(); load();
    });
  };
  app.stop = () => { ro.disconnect(); clearInterval(second); clearInterval(quick); clearInterval(play); app.tick = null; };
  build(); legend(); load();
  document.fonts?.ready.then(ask);
  return [desk];
}

const side = { up: ", phía trên", down: ", phía dưới", call: ", call", put: ", put" };
function fires(t, n, older = false) {
  const list = t ? [...t.events, ...(older ? t.older : [])].slice(0, n) : [];
  return h("ul", { class: "fires" }, list.length ? list.map((e) => h("li", { style: `--k:${SEV[e.severity]}` }, h("time", { text: `${day(e.time.slice(0, 10))} ${e.time.slice(11, 16)} ET` }), e.message + (e.estimate ? " (estimate)" : ""))) : h("li", { style: "--k:#5f6672", text: "Nothing has fired in this session." }));
}
const rules = (t, full = false) => h("table", { class: "rules" }, h("tbody", {}, (t?.rules || []).map((r) => h("tr", {}, h("td", { text: r.name + (side[r.side] || "") }), full ? h("td", { text: r.verified ? "checked" : "not checked yet" }) : null, h("td", { text: r.status })))));

export function alerts(app) {
  const url = (t) => `/api/triggers?ticker=${t}`;
  return [h("div", { class: "stack" }, app.module("Fired", { height: 160, url, draw: (b, d) => b.replaceChildren(fires(d, 60, true)), note: (d) => h("span", { class: "sub", text: d.last_tick ? `last check ${d.last_tick.slice(11, 16)} ET` : "no check yet" }) }),
    app.module("Rules", { height: 400, symbol: false, url, draw: (b, d) => b.replaceChildren(rules(d, true)), note: (d) => h("span", { class: "sub", text: `${new Set(d.rules.map((r) => r.id)).size} rules · every 5 minutes` }) }))];
}
