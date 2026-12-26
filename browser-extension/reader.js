(() => {
  const siteKey = "paused:" + location.hostname;
  const attr = "data-zj-reader-face";
  const family = "ZJReader9491";
  const companion = "ZJReaderHan";
  const han = /[\u2e80-\u2fff\u322a\u328a\u3400-\u9fff\uf900-\ufaff\u{20000}-\u{323af}]/u;
  const skip = "script,style,noscript,template,code,pre,kbd,samp,textarea,input,select,option,svg,math,mjx-container,.katex,.MathJax,.MathJax_Display,.mathjax,.monaco-editor,.cm-editor,.CodeMirror,[role=textbox],[data-zj-ignore]";
  const sheet = new CSSStyleSheet();
  const faces = new Map();
  const pending = new Set();
  let enabled = true, paused = false, active = false, error = false;
  let font, loading, timer, revision = 0;
  let unifyHan = true, hanFace, hanLoading;
  const observer = new MutationObserver(changes => {
    for (const change of changes) {
      if (change.type === "childList") {
        if (change.removedNodes.length && change.target.nodeType === 1 &&
            change.target.hasAttribute(attr)) pending.add(change.target);
        for (const item of change.addedNodes) {
          if (item.nodeType === 1 || item.nodeType === 3) pending.add(item);
        }
      } else if (change.type !== "attributes" || change.attributeName !== "style" ||
                 change.target.style?.fontFamily || /(^|;)\s*font(-family)?\s*:/i.test(change.oldValue || "")) {
        pending.add(change.target);
      }
    }
    if (pending.size && !timer) timer = setTimeout(flush, 40);
  });

  // A single marker per text container. Never wrap nodes or rewrite site text/styles.
  function inspect(el) {
    if (!(el instanceof HTMLElement) || !el.isConnected) return;
    const hasHan = Array.prototype.some.call(el.childNodes, n => n.nodeType === 3 && han.test(n.data));
    if (!hasHan || el.isContentEditable || el.closest(skip)) {
      el.removeAttribute(attr);
      return;
    }
    const original = getComputedStyle(el).fontFamily;
    if (!original || /^(?:"?ZJReader9491"?\s*,)/i.test(original)) return;
    if (!faces.has(original)) {
      const index = faces.size;
      sheet.insertRule('[' + attr + '="' + index + '"] {font-family: "' + family +
        '", "' + companion + '", ' + original + ' !important}', index);
      faces.set(original, String(index));
    }
    const id = faces.get(original);
    if (el.getAttribute(attr) !== id) el.setAttribute(attr, id);
  }

  function flush() {
    timer = null;
    const nodes = new Set();
    for (const root of pending) {
      if (!root.isConnected) continue;
      let ancestor = root.parentElement;
      while (ancestor && !pending.has(ancestor)) ancestor = ancestor.parentElement;
      if (ancestor) continue;
      if (root.nodeType === 3) {
        if (han.test(root.data) || root.parentElement?.hasAttribute(attr)) nodes.add(root.parentElement);
        continue;
      }
      if (root.hasAttribute(attr)) nodes.add(root);
      for (const marked of root.querySelectorAll('[' + attr + ']')) nodes.add(marked);
      if (root.closest(skip)) continue;
      const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      for (let text; (text = walk.nextNode());) {
        if (han.test(text.data)) nodes.add(text.parentElement);
      }
    }
    pending.clear();
    if (!nodes.size) return;
    // Read the page's actual fallback stacks without inheriting our own rules.
    const reread = [...nodes].some(el => el?.closest("[" + attr + "]"));
    if (reread) sheet.disabled = true;
    try { nodes.forEach(inspect); }
    finally { if (reread) sheet.disabled = false; }
  }

  function stop() {
    observer.disconnect();
    clearTimeout(timer);
    timer = null;
    pending.clear();
    document.adoptedStyleSheets = document.adoptedStyleSheets.filter(s => s !== sheet);
    document.querySelectorAll('[' + attr + ']').forEach(el => el.removeAttribute(attr));
    if (font) document.fonts.delete(font);
    if (hanFace) document.fonts.delete(hanFace);
    active = false;
  }

  async function loadFont() {
    const response = await fetch(chrome.runtime.getURL("zaijian.woff"));
    if (!response.ok) throw Error("Cannot load bundled font");
    // Approved shapes always win, even when the local installation is older.
    return new FontFace(family, await response.arrayBuffer()).load();
  }

  async function syncHan() {
    if (!active || !unifyHan) {
      if (hanFace) document.fonts.delete(hanFace);
      return;
    }
    // Limit the companion face to Han, leaving Latin, digits and icons alone.
    hanLoading ??= new FontFace(companion,
      'local("ZaiJian Sans"), local("ZaiJianSans-Regular"), local("Source Han Sans SC Regular"), local("SourceHanSansSC-Regular")',
      {unicodeRange:"U+3400-4DBF,U+4E00-9FFF,U+F900-FAFF,U+20000-2FA1F,U+30000-323AF"}
    ).load().catch(() => null);
    hanFace = await hanLoading;
    if (active && unifyHan && hanFace) document.fonts.add(hanFace);
  }

  async function update() {
    const now = ++revision;
    error = false;
    if (!enabled || paused) {
      if (active) stop();
      return;
    }
    if (active) return syncHan();
    try {
      font = await (loading ??= loadFont());
      if (now !== revision) return;
      document.fonts.add(font);
      document.adoptedStyleSheets = [...document.adoptedStyleSheets, sheet];
      active = true;
      syncHan();
      observer.observe(document, {subtree:true, childList:true, characterData:true,
        attributes:true, attributeOldValue:true, attributeFilter:["class","style","contenteditable"]});
      if (document.documentElement) pending.add(document.documentElement);
      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", () => {
          if (active && now === revision) {
            pending.add(document.documentElement);
            if (!timer) timer = setTimeout(flush, 0);
          }
        }, {once:true});
      }
      flush();
    } catch (e) {
      loading = null;
      if (now !== revision) return;
      if (active) stop();
      error = true;
      console.warn("再简黑体加载失败", e);
    }
  }

  chrome.runtime.onMessage.addListener((msg, sender, respond) => {
    if (msg.type === "status") respond({active, error, host:location.hostname,
      unified: !!hanFace && document.fonts.has(hanFace), unavailable: hanFace === null});
  });
  chrome.storage.onChanged.addListener((changes, area) => {
    if (area !== "local" || !("enabled" in changes || siteKey in changes || "unifyHan" in changes)) return;
    if (changes.unifyHan) unifyHan = changes.unifyHan.newValue !== false;
    if (changes.enabled) enabled = changes.enabled.newValue !== false;
    if (changes[siteKey]) paused = !!changes[siteKey].newValue;
    update();
  });
  chrome.storage.local.get(["enabled",siteKey,"unifyHan"]).then(state => {
    if (revision) return;
    enabled = state.enabled !== false;
    unifyHan = state.unifyHan !== false;
    paused = !!state[siteKey];
    update();
  });
})();
