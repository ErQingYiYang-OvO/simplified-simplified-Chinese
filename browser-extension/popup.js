const enabled = document.querySelector("#enabled");
const site = document.querySelector("#site");
const unifyHan = document.querySelector("#unifyHan");
const statusLine = document.querySelector("#status");
const hostLabel = document.querySelector("#host");

async function init() {
  const [tab] = await chrome.tabs.query({active:true, currentWindow:true});
  const query = () => chrome.tabs.sendMessage(tab.id, {type:"status"}).catch(() => null);
  const current = await query();
  const host = current?.host || (/^https?:/.test(tab?.url) ? new URL(tab.url).hostname : "");
  const key = "paused:" + host;
  const prefs = await chrome.storage.local.get(["enabled",key,"unifyHan"]);
  unifyHan.checked = prefs.unifyHan !== false;
  enabled.checked = prefs.enabled !== false;
  enabled.disabled = false;
  hostLabel.textContent = host || "仅支持普通网页";
  hostLabel.title = host;
  let allowed = !prefs[key], seq = 0;
  async function showStatus(retry = 0) {
    const id = ++seq;
    unifyHan.disabled = !enabled.checked;
    site.disabled = !enabled.checked || !host;
    site.checked = !site.disabled && allowed;
    if (!enabled.checked) statusLine.textContent = "已在所有网站暂停";
    else if (!host) statusLine.textContent = "请在普通网页上试用，浏览器内部页面除外。";
    else if (!allowed) statusLine.textContent = "已在此网站暂停";
    else {
      const info = await query();
      if (id !== seq) return;
      if (!info || info.host !== host) statusLine.textContent = "请刷新网页。若仍未生效，请检查插件权限。";
      else if (info.error) statusLine.textContent = "字形加载失败，请刷新网页再试。";
      else if (info.active && unifyHan.checked && info.unavailable) statusLine.textContent = "未识别本机再简黑体或思源黑体，已沿用网页字体搭配再简字。";
      else if (info.active && (!unifyHan.checked || info.unified)) statusLine.textContent = unifyHan.checked ? "已启用 · 汉字字体已统一" : "已启用 · 仅替换字典收录字";
      else {
        statusLine.textContent = retry < 5 ? "正在加载字形…" : "请刷新网页再试。";
        if (retry < 5) setTimeout(() => { if (id === seq) showStatus(retry+1); }, 200);
      }
    }
  }
  enabled.onchange = async () => {
    await chrome.storage.local.set({enabled:enabled.checked});
    showStatus();
  };
  unifyHan.onchange = async () => {
    await chrome.storage.local.set({unifyHan:unifyHan.checked});
    showStatus();
  };
  site.onchange = async () => {
    allowed = site.checked;
    if (allowed) await chrome.storage.local.remove(key);
    else await chrome.storage.local.set({[key]:true});
    showStatus();
  };
  showStatus();
}
init().catch(() => {statusLine.textContent = "请重新打开插件面板。";});
