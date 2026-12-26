// Trang GitHub: ô nhập key, rồi giao diện của panel/. Mọi số do worker.js tính từ trtrade1 bằng key của người mở trang.
import { mount } from "./panel/main.js";

const NAME = "option-desk-key", $ = (id) => document.getElementById(id);
const form = $("door"), box = $("key"), keep = $("keep"), go = $("go"), say = $("say"), app = $("app");
const store = { get: () => { try { return localStorage.getItem(NAME) || ""; } catch { return ""; } }, set: (v) => { try { v ? localStorage.setItem(NAME, v) : localStorage.removeItem(NAME); } catch { /* trình duyệt chặn lưu thì mỗi lần mở lại nhập */ } } };
const wait = new Map(), root = new URL(".", import.meta.url).href, ver = new URL(import.meta.url).search; // ver: mã bản, build_pages.py gắn vào
let last = 0, trying = "";

// Worker mở từ blob để thừa kế CSP của trang: key không gửi được đi đâu ngoài các địa chỉ ghi trong index.html.
const worker = new Worker(URL.createObjectURL(new Blob([`importScripts(${JSON.stringify(root + "worker.js" + ver)})`], { type: "text/javascript" })));
worker.onmessage = ({ data }) => {
  if (data.text) return void (say.textContent = data.text);
  if (data.login != null) return enter(data.login);
  const done = wait.get(data.id);
  wait.delete(data.id);
  const [status, body] = JSON.parse(data.out);
  done({ ok: status === 200, status, json: async () => body });
};
worker.onerror = (e) => { console.error(e); enter("Không mở được bộ tính, tải lại trang."); };

const real = window.fetch.bind(window);
window.fetch = (input, init) => (String(input).startsWith("/api/") ? new Promise((done) => { wait.set(++last, done); worker.postMessage({ id: last, url: String(input) }); }) : real(input, init));

function open(key) {
  trying = key;
  go.disabled = box.disabled = true;
  say.className = ""; say.textContent = "Đang mở…";
  worker.postMessage({ key, root, ver });
}
function enter(error) {
  go.disabled = box.disabled = false;
  if (error) {
    say.className = "bad";
    say.textContent = /40[13]/.test(error) ? "trtrade1 không nhận key này. Kiểm tra lại rồi nhập lại." : error;
    form.hidden = false;
    return box.focus();
  }
  if (keep.checked) store.set(trying); else store.set("");
  box.value = trying = "";
  form.hidden = true;
  mount(app);
  const out = document.createElement("button");
  out.type = "button"; out.className = "tag"; out.textContent = "Đổi key"; out.title = "Xoá key khỏi trình duyệt này và nhập key khác";
  out.style.cssText = "display:flex;cursor:pointer;letter-spacing:1px";
  out.onclick = () => { store.set(""); location.reload(); };
  app.shadowRoot.querySelector(".tag").replaceWith(out);
}
form.onsubmit = (e) => { e.preventDefault(); const key = box.value.trim(); if (key) open(key); };
if (store.get()) open(store.get());
