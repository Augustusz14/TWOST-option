// Gắn vào bản sao Option Terminal: một nút ở góc phải dưới, bấm thì mở Option Desk phủ lên trang.
import { mount } from "./main.js";

const host = document.createElement("div");
host.id = "vol-addon";
const root = host.attachShadow({ mode: "open" });
root.innerHTML = `<style>
  button{font:600 13px system-ui,"Segoe UI",sans-serif;color:#efefef;background:#262626;border:1px solid #4a4a4a;border-radius:8px;padding:9px 14px;cursor:pointer}
  button:hover{background:#333}button:focus-visible{outline:2px solid #338ced;outline-offset:2px}
  #open{position:fixed;right:16px;bottom:16px;z-index:2147483646}
  dialog{width:100vw;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:0;background:#000;overflow:auto}
  #close{position:fixed;right:24px;bottom:16px;z-index:1}
</style><button id="open" type="button">Option Desk</button>
<dialog aria-label="Option Desk"><div id="body"></div><button id="close" type="button">Đóng</button></dialog>`;
document.body.append(host);

const box = root.querySelector("dialog");
let ready = false;
root.getElementById("open").onclick = () => {
  box.showModal();
  if (!ready) { ready = true; mount(root.getElementById("body"), { route: false }); }
};
root.getElementById("close").onclick = () => box.close();
