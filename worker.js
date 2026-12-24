// Luồng tính: nạp Pyodide, đặt mã server/ vào, trả lời các địa chỉ /api/... Key chỉ nằm trong bộ nhớ của luồng này và chỉ gửi tới trtrade1.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/", HOME = "/home/pyodide/option";
const RANK = [["/api/bars", 0], ["/api/gex/exposure", 1], ["/api/gex/heat", 2]];
const jobs = [];
let py, desk, busy = false, turn = 0, saving = 0;

const tell = (text) => postMessage({ text });
// Gọi đồng bộ được vì đây là worker, trang không bị đứng.
function send(url, key) {
  const x = new XMLHttpRequest();
  x.open("GET", url, false);
  x.timeout = 25000;
  x.setRequestHeader("X-API-Key", key);
  x.send();
  return [x.status, x.responseText];
}

// Một file rớt giữa chừng là hỏng cả lần mở: tải trọn từng file rồi mới giao. Hỏng thì thử lại, lần hai bỏ bản lưu của trình duyệt, lần ba sang máy chủ dự phòng của jsDelivr.
const real = self.fetch.bind(self);
let broken; // báo cho boot() biết một file hỏng hẳn: Pyodide có lúc nuốt lỗi rồi đứng im
self.fetch = async (input, init) => {
  const url = String(input.url || input), { host, pathname } = new URL(url), name = pathname.split("/").pop();
  let why;
  for (const [i, at] of [url, url, url.replace("//cdn.jsdelivr.net/", "//fastly.jsdelivr.net/")].entries()) {
    if (i) { tell(`Tải ${name} bị rớt, đang thử lại lần ${i}…`); await new Promise((r) => setTimeout(r, 1000)); }
    try {
      const r = await real(at, { ...init, cache: i ? "reload" : "default" });
      if (r.ok) return new Response(await r.blob(), { headers: { "Content-Type": r.headers.get("Content-Type") || "" } });
      why = `lỗi ${r.status}`;
    } catch (e) { why = e.message; }
  }
  const lost = new Error(`không tải được ${name} từ ${host} (${why}). Tắt tiện ích chặn quảng cáo hoặc VPN cho trang này rồi bấm Mở lại.`);
  broken?.(lost);
  throw lost;
};
const sync = (load) => new Promise((ok) => py.FS.syncfs(load, (e) => { if (e) console.warn(e); ok(); }));

// Lưu các phiên cũ vừa tải, cách nhau ít nhất `gap` mili giây.
async function save(gap) { if (Date.now() - saving > gap) { await sync(false); saving = Date.now(); } }

async function boot(root, ver = "") {
  tell("Đang tải bộ tính, lần đầu khoảng 15 MB…");
  importScripts(PYODIDE + "pyodide.js");
  const lost = new Promise((_, no) => { broken = no; });
  const [p, files] = await Promise.race([lost, Promise.all([loadPyodide({ indexURL: PYODIDE, packages: ["numpy", "tzdata"] }), fetch(root + "files.json" + ver).then((r) => r.json())])]);
  py = p;
  tell("Đang mở bộ tính…");
  for (const [name, text] of Object.entries(files)) {
    const path = `${HOME}/${name}`;
    py.FS.mkdirTree(path.slice(0, path.lastIndexOf("/")));
    py.FS.writeFile(path, text);
  }
  // Phiên đã xong không đổi nữa: giữ trong trình duyệt để lần sau khỏi tải lại, và để lịch sử dài hơn 10 phiên của nguồn.
  py.FS.mkdirTree(`${HOME}/data`);
  try { py.FS.mount(py.FS.filesystems.IDBFS, {}, `${HOME}/data`); await sync(true); } catch (e) { console.warn(e); }
  py.runPython(`import sys; sys.path.insert(0, "${HOME}")`);
  desk = py.pyimport("desk");
  desk.install((url, key) => py.toPy(send(url, key)));
}

async function pump() {
  if (busy) return;
  busy = true;
  for (;;) {
    const j = jobs.sort((a, b) => a.rank - b.rank || a.turn - b.turn)[0];
    if (j) {
      let out;
      try { out = desk.call(j.url); } catch (e) { console.error(e); out = JSON.stringify([500, { error: "Bộ tính gặp lỗi, tải lại trang" }]); }
      if (out == null) j.turn = ++turn;
      else { jobs.splice(jobs.indexOf(j), 1); postMessage({ id: j.id, out }); }
    } else if (!desk.idle()) break;
    await save(30000);
    await new Promise((r) => setTimeout(r)); // nhận yêu cầu mới giữa hai nhịp
  }
  await save(5000);
  busy = false;
  if (jobs.length) pump(); // yêu cầu tới trong lúc lưu
}

let ready;
onmessage = async ({ data }) => {
  if (data.key) {
    try {
      await (ready ||= boot(data.root, data.ver));
      tell("Đang kiểm tra key…");
      postMessage({ login: desk.login(data.key) });
    } catch (e) { console.error(e); ready = null; postMessage({ login: `Không mở được bộ tính: ${e.message}` }); }
    return;
  }
  jobs.push({ id: data.id, url: data.url, turn: ++turn, rank: RANK.find(([p]) => data.url.startsWith(p))?.[1] ?? 3 });
  pump();
};
