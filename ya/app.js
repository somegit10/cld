"use strict";
/* YaTok: one word fills the screen for fifteen seconds, then the feed moves on. Entries: entries.json, made by scripts/ya/build.py.
   A full run shows every word once per example, so the same word comes back with its next example. Then it starts again. */
const SECONDS = 15;
const $ = s => document.querySelector(s), feedEl = $("#feed"), sheet = $("#sheet"), fill = $("#clock i");
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v; else if (k.startsWith("on")) el.addEventListener(k.slice(2), v); else el.setAttribute(k, v);
  }
  el.append(...kids.flat().filter(x => x != null)); return el;
}
function icon(name) {
  const ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), u = document.createElementNS(ns, "use");
  s.setAttribute("aria-hidden", "true"); u.setAttribute("href", "#i-" + name); s.append(u); return s;
}
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const ZH = "zh-Hans-CN", text = ts => ts.map(t => t[0]).join("");

let E = [], run = 0, kinds = [];         // entries, cards in one full run, categories
let cards = [], active = -1, H = 0, spent = 0, paused = false, touching = false;
const at = k => { const n = k % run, e = E[n % E.length], j = Math.floor(n / E.length) % e.examples.length; return { e, i: n % E.length, j, x: e.examples[j] }; };
const ground = e => "g" + kinds.indexOf(e.category) % 4;

// ---------- a card ----------
/* Word by word: pinyin, characters, meaning. Marks stay with the word they belong to, so none starts a line. */
function words(tokens, target) {
  const out = []; let before = "";
  for (const [w, say, en] of tokens) {
    if (!say && !en) { if (/^[“‘《（「『]+$/.test(w) || !out.length) before += w; else out[out.length - 1].w += w; continue; }
    out.push({ w: before + w, say, en, hit: target && w.includes(target) }); before = "";
  }
  return h("div", { class: "il" }, out.map(t => h("span", { class: t.hit ? "hit" : null }, h("u", {}, t.say), h("b", { lang: ZH }, t.w), h("i", {}, t.en))));
}
function card(k) {
  const { e, x } = at(k), old = e.traditional !== e.word ? e.traditional : "";
  return h("div", { class: "fit" },
    h("div", { class: "top" },
      h("p", { class: "kind" }, h("b", {}, e.category), " · " + e.register, old ? " · " : null, old ? h("span", { lang: "zh-Hant" }, "繁 " + old) : null),
      h("h1", { class: "head", "aria-label": `${e.word}, ${e.pinyin}` }, e.headTokens.map(([w, say, en]) => h("span", {}, h("u", {}, say), h("b", { lang: ZH }, w), h("i", {}, en)))),
      h("p", { class: "mean" }, e.meaningEn)),
    h("div", { class: "ex" }, words(x.tokens, e.word), h("p", {}, x.en)));
}
/* The largest example that fits, up to 104 px. Small text gives way only when the example would drop under 30 px. */
function fit(s) {
  const f = s.firstChild; if (!f) return;
  const set = (k, x) => { f.style.setProperty("--k", k); f.style.setProperty("--x", x); };
  const good = () => f.scrollHeight <= f.clientHeight + 1 && f.scrollWidth <= f.clientWidth + 1;
  for (const k of [1, .92, .84, .76]) {
    let lo = 20, hi = 104;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; set(k, m); if (good()) lo = m; else hi = m - 1; }
    set(k, lo); if (lo >= 30) return;
  }
}
function extend(k) {
  while (cards.length < k + 5) { const s = h("section", { class: "card " + ground(at(cards.length).e) }); cards.push(s); feedEl.append(s); }
  cards.forEach((s, j) => { if (Math.abs(j - k) <= 2) { if (!s.firstChild) { s.append(card(j)); fit(s); } } else if (s.firstChild) s.replaceChildren(); s.inert = j !== k; });
}

// ---------- moving on ----------
function setActive(k, jump) {
  extend(k);
  if (jump) feedEl.scrollTo({ top: k * H, behavior: "instant" });
  if (k !== active) hush();
  active = k; spent = 0;
  const { e, i } = at(k);
  $("#count").textContent = `${i + 1} / ${E.length}`; $("#count").setAttribute("aria-label", `Word ${i + 1} of ${E.length}. Show all words`);
  document.title = `${e.word} · YaTok`;
  try { localStorage.setItem("ya:at", k % run); } catch {}
}
function step(d) {
  const k = Math.max(0, active + d); extend(k);
  feedEl.scrollTo({ top: k * H, behavior: calm.matches ? "instant" : "smooth" });
}
feedEl.addEventListener("scroll", () => {
  if (!H || feedEl.clientHeight !== H) return;           // a resize scrolls too; the observer puts the feed back first
  const k = Math.round(feedEl.scrollTop / H); if (k !== active && k < cards.length) setActive(k);
}, { passive: true });
new ResizeObserver(() => {
  if (!E.length || !feedEl.clientHeight) return;
  H = feedEl.clientHeight; cards.forEach(fit); if (active >= 0) feedEl.scrollTo({ top: active * H, behavior: "instant" });
}).observe(feedEl);

let last = 0, moved = 0;
function tick(now) {
  const dt = Math.min(500, now - last); last = now;      // a hidden tab stops counting
  if (!paused && !touching && !sheet.open && !speaking) spent += dt / 1000;
  if (spent >= SECONDS && now - moved > 900) { spent = SECONDS; moved = now; step(1); }
  fill.style.transform = `scaleX(${Math.min(1, spent / SECONDS)})`;
  requestAnimationFrame(tick);
}
function setPaused(p) {
  paused = p; document.body.classList.toggle("held", p);
  $("#pause use").setAttribute("href", p ? "#i-play" : "#i-pause"); $("#pause span").textContent = p ? "Play" : "Pause"; awake();
}
/* Nobody touches the screen while it plays, so ask the phone not to go dark. */
let lockOn = null;
async function awake() {
  if (!E.length || !navigator.wakeLock || document.hidden) return;
  try { if (paused) { const l = lockOn; lockOn = null; await l?.release(); } else if (!lockOn || lockOn.released) lockOn = await navigator.wakeLock.request("screen"); } catch {}
}
document.addEventListener("visibilitychange", awake);

// ---------- sound: the device's own Chinese voice; the clock waits for it ----------
let speaking = 0;
function hush() { if (speaking) { speaking = 0; speechSynthesis.cancel(); } }
function say(...lines) {
  if (!("speechSynthesis" in window)) return;
  speechSynthesis.cancel(); const mine = speaking = performance.now(), end = () => { if (speaking === mine) speaking = 0; };
  lines.forEach((t, i) => { const u = new SpeechSynthesisUtterance(t); u.lang = "zh-CN"; u.rate = .85; u.onerror = end; if (i === lines.length - 1) u.onend = end; speechSynthesis.speak(u); });
  setTimeout(() => { if (speaking === mine && !speechSynthesis.speaking) speaking = 0; }, 1500);       // no Chinese voice here
}

// ---------- sheets ----------
function openSheet(cls, title, ...kids) {
  const x = h("button", { type: "button", "aria-label": "Close", onclick: e => { if (!cls || !e.detail || pointer !== "mouse") sheet.close(); } }, icon("close"));
  if (cls) { x.addEventListener("pointerenter", e => { if (e.pointerType === "mouse") { clearTimeout(restT); restT = setTimeout(() => sheet.close(), 180); } }); x.addEventListener("pointerleave", () => clearTimeout(restT)); }
  sheet.className = cls;
  sheet.replaceChildren(h("div", { class: "x" }, title, x), ...kids.flat());
  if (cls) sheet.dataset.hover = "1"; else delete sheet.dataset.hover;
  sheet.showModal(); sheet.scrollTop = 0;
}
sheet.addEventListener("click", e => { if (e.target === sheet) sheet.close(); });
sheet.addEventListener("close", hush);
function fullSheet() {
  const { e } = at(active);
  const part = (name, tokens, en, note) => h("section", {}, h("div", { class: "t" }, h("h3", {}, name), h("button", { type: "button", onclick: () => say(text(tokens)) }, icon("sound"), "Hear")),
    note ? h("p", {}, note) : null, words(tokens, e.word), h("p", {}, en));
  openSheet(ground(e), h("h2", { lang: ZH }, e.word, h("small", {}, e.pinyin)),
    part("Meaning", e.meaningCn, e.meaningEn), part("Origin", e.originCn, e.originEn, e.originSource), e.examples.map((x, i) => part("Example " + (i + 1), x.tokens, x.en)));
}
function listSheet() {
  const now = at(active).i;
  openSheet("", h("h2", {}, "All words"), E.map((e, i) => h("button", { type: "button", class: "go", "aria-current": i === now ? "true" : null, onclick: () => { sheet.close(); setActive(active - now + i, true); } },
    h("b", { lang: ZH }, e.word), h("span", {}, h("u", {}, e.pinyin), e.meaningEn))));
}

// ---------- controls ----------
const ACTS = { pause: () => setPaused(!paused), hear: () => { const { e, x } = at(active); say(e.word, text(x.tokens)); }, full: fullSheet, list: listSheet };
/* With a mouse, Pause and Full entry work by resting the pointer on them, and clicking them or the card does nothing. Touch and keys still press.
   A short wait keeps a pointer that only passes over from setting them off. */
const HOVER = ["pause", "full"], onHover = b => b && HOVER.includes(b.dataset.act);
let pointer = "", restT = 0, awayT = 0, mouse = "", closedAt = "";
const spot = e => e.clientX + "," + e.clientY;
addEventListener("pointerdown", e => pointer = e.pointerType, true);
for (const b of document.querySelectorAll("#bar [data-act]")) if (onHover(b)) {
  b.addEventListener("pointerenter", e => {
    if (e.pointerType !== "mouse" || !E.length || sheet.open || spot(e) === closedAt) return;      // closing the entry can put the button back under a still pointer
    clearTimeout(restT); restT = setTimeout(ACTS[b.dataset.act], 180);
  });
  b.addEventListener("pointerleave", () => clearTimeout(restT));
}
/* The full entry closes when the mouse rests on its cross, or has left it, and its button, for a moment. */
const within = (el, e) => { const r = el.getBoundingClientRect(); return e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom; };
const stay = () => { clearTimeout(awayT); awayT = 0; };
document.addEventListener("pointermove", e => {
  if (e.pointerType !== "mouse") return; mouse = spot(e);
  if (!sheet.open || !sheet.dataset.hover) return;
  if (within(sheet, e) || within($("#bar [data-act=full]"), e)) stay(); else if (!awayT) awayT = setTimeout(() => sheet.close(), 450);
});
document.documentElement.addEventListener("pointerleave", e => { if (e.pointerType === "mouse" && sheet.open && sheet.dataset.hover && !awayT) awayT = setTimeout(() => sheet.close(), 450); });      // out of the window
sheet.addEventListener("close", () => { stay(); clearTimeout(restT); closedAt = mouse; });
document.addEventListener("click", e => {
  if (!E.length || sheet.contains(e.target)) return;
  const b = e.target.closest("[data-act]"); if (e.detail && pointer === "mouse" && (!b || onHover(b))) return;
  if (b) ACTS[b.dataset.act](); else if (feedEl.contains(e.target)) ACTS.pause();
});
feedEl.addEventListener("pointerdown", () => touching = true);
for (const t of ["pointerup", "pointercancel"]) addEventListener(t, () => touching = false);
document.addEventListener("keydown", e => {
  if (!E.length || sheet.open || e.ctrlKey || e.metaKey || e.altKey) return;
  const d = { ArrowDown: 1, PageDown: 1, j: 1, ArrowUp: -1, PageUp: -1, k: -1 }[e.key];
  if (d) { e.preventDefault(); step(d); }
  else if (e.key === " " && !e.target.closest("button")) { e.preventDefault(); ACTS.pause(); }
});

(async () => {
  try {
    const r = await fetch("entries.json"); if (!r.ok) throw new Error("HTTP " + r.status);
    const list = (await r.json()).entries; if (!list.length) throw new Error("empty");
    try { await Promise.race([document.fonts.load('700 80px "Noto Serif SC"', list[0].word), new Promise(r => setTimeout(r, 1500))]); } catch {}
    E = list; kinds = [...new Set(E.map(e => e.category))]; run = E.length * Math.max(...E.map(e => e.examples.length));
    H = feedEl.clientHeight; let k = 0; try { k = +localStorage.getItem("ya:at") || 0; } catch {}
    setActive(k > 0 && k < run ? Math.floor(k) : 0, true); $("#note").textContent = ""; awake();
    document.fonts.addEventListener?.("loadingdone", () => cards.forEach(fit));
    last = performance.now(); requestAnimationFrame(tick);
  } catch { $("#note").textContent = "Couldn’t load the words. Reload to try again."; }
})();
