"use strict";
/* PgEnglish: one expression with its picture on every screen, and the Reddit tips in a second tab. The data is made by pgenglish/build.mjs. */
const SECONDS = 15, LEVELS = [8, 9, 10, 11], FOCUS = [72, 72, 62, 40, 30, 38, 62, 58, 32, 72, 76, 52, 30, 28, 36, 58];      // FOCUS: what to keep of a picture, in % from the left
const $ = s => document.querySelector(s), feedEl = $("#feed"), sheet = $("#sheet"), fill = $("#clock i"), redditEl = $("#reddit");
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v; else if (k.startsWith("on")) el.addEventListener(k.slice(2), v); else el.setAttribute(k, v === true ? "" : v);
  }
  el.append(...kids.flat().filter(x => x != null)); return el;
}
function icon(name) {
  const ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), u = document.createElementNS(ns, "use");
  s.setAttribute("aria-hidden", "true"); u.setAttribute("href", "#i-" + name); s.append(u); return s;
}
const load = (k, d) => { try { return JSON.parse(localStorage.getItem("pgenglish:" + k)) ?? d; } catch { return d; } };
const keep = (k, v) => { try { localStorage.setItem("pgenglish:" + k, JSON.stringify(v)); } catch { toast("This browser isn’t saving your progress."); } };
const get = async f => { const r = await fetch(f); if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); };
let toastT; const toast = t => { $("#toast").textContent = t; clearTimeout(toastT); toastT = setTimeout(() => $("#toast").textContent = "", 2600); };
const num = n => n.toLocaleString("en-CA"), calm = matchMedia("(prefers-reduced-motion: reduce)");

const START = { q: "", topic: "", kind: "", track: "", added: "", seed: 2387, mixed: false };
let D = null, photos = [], tab = "", set = { mode: "w", level: 11, recall: false, ...load("set", {}) }, filter = { ...START, ...load("filter", {}) };
const saved = new Set(load("saved", [])), done = new Set(load("done", []));
// a card: [0 writing, 1 speaking, 2 topic, 3 picture, 4 kind, 5 note, 6 links, 7 new]
const MODE = { w: ["Writing", "Write", 0], s: ["Speaking", "Say", 1] }, other = () => set.mode === "w" ? "s" : "w";
const textOf = (c, m = set.mode) => c[MODE[m][2]], taskOf = (c, l = set.level) => D.cases[c[2]][MODE[set.mode][0]][l];
const idOf = i => set.mode.toUpperCase() + String(i + 1).padStart(4, "0");

// ---------- which cards, in which order ----------
function rank(i, s) { let t = (Math.imul(i + 19, 2654435761) ^ Math.imul(s + 3, 1664525)) >>> 0; t = Math.imul(t ^ (t >>> 16), 2246822507) >>> 0; return (t ^ (t >>> 13)) >>> 0; }      // the original page's own order
let list = [], base = 0, els = [], active = -1, H = 0, spent = 0, playing = false, touching = false, shown = new Set();
function choose() {
  const f = filter, q = f.q.trim().toLowerCase();
  list = D.cards.map((_, i) => i).filter(i => {
    const c = D.cards[i];
    return (f.topic === "" || c[2] === +f.topic) && (f.kind === "" || c[4] === +f.kind) && (f.added === "" || c[7] === +f.added)
      && (!f.track || (f.track === "saved" ? saved.has(i) : f.track === "done" ? done.has(i) : !done.has(i)))
      && (!q || [c[0], c[1], D.topics[c[2]], D.hints[c[5]], "w" + String(i + 1).padStart(4, "0"), "s" + String(i + 1).padStart(4, "0")].join("\n").toLowerCase().includes(q));
  });
  const r = new Map(list.map(i => [i, rank(i, f.seed)])), first = i => f.mixed ? 0 : (D.cards[i][7] ? 0 : 2) + (D.cards[i][4] === 0 ? 0 : 1);
  list.sort((a, b) => first(a) - first(b) || r.get(a) - r.get(b));
}
function start(id) {      // build the feed again around one expression, or from the top
  choose(); const k = Math.max(0, list.indexOf(id));
  base = Math.max(0, k - 20); els = []; active = -1; feedEl.replaceChildren();
  $("#empty").hidden = !!list.length; $("#bar").hidden = !list.length;
  if (list.length) setActive(k, true); else { setPlaying(false); label(); }
}

// ---------- a card ----------
const scene = k => "card s" + D.cards[list[k]][3];
function card(k) {
  const i = list[k], c = D.cards[i], img = photos[c[3]], hidden = set.recall && !shown.has(i), pair = textOf(c, other());
  const pic = h("div", { class: "pic" }, img ? h("img", { src: img, alt: D.alts[c[3]] }) : null);
  if (img) pic.firstChild.style.objectPosition = FOCUS[c[3]] + "% 30%";
  return [pic, h("div", { class: "txt" }, h("div", { class: "fit" },
    h("p", { class: "kind" }, h("b", {}, D.topics[c[2]]), " · " + D.kinds[c[4]]),
    h("div", { class: "say" },
      hidden ? h("button", { type: "button", class: "show", onclick: () => { shown.add(i); redraw(); } }, "Show the expression") : h("h1", { class: "main" }, textOf(c)),
      h("button", { type: "button", class: "pair", onclick: () => setMode(other()) }, h("small", {}, MODE[other()][1]), h("span", {}, pair))),
    h("div", { class: "do" },
      h("div", { class: "lv", role: "group", "aria-label": "Target level" }, h("span", {}, "CLB"), LEVELS.map(l => h("button", { type: "button", "aria-label": "CLB " + l, "aria-pressed": String(l === set.level), onclick: () => setLevel(l) }, String(l)))),
      h("p", { class: "task" }, taskOf(c)))))];
}
/* The largest expression that fits, up to 68 px. Small text gives way only when the expression would drop under 25 px. */
function fit(s) {
  const f = s.querySelector(".fit"), m = f?.querySelector(".main"); if (!f) return;
  const put = (k, x) => { f.style.setProperty("--k", k); f.style.setProperty("--x", x); };
  const top = innerWidth >= 700 && innerHeight > 560 ? 68 : 44, good = () => f.scrollHeight <= f.clientHeight + 1 && (!m || m.scrollWidth <= m.clientWidth + 1);
  for (const k of [1, .93, .86, .8, .72]) {
    let lo = 18, hi = top;
    while (lo < hi) { const x = (lo + hi + 1) >> 1; put(k, x); if (good()) lo = x; else hi = x - 1; }
    put(k, lo); if (lo >= 25) return;
  }
}
const draw = (s, k) => { s.replaceChildren(...card(k)); fit(s); };
function redraw() {
  const at = document.activeElement, n = at && els[active - base]?.contains(at) ? [...els[active - base].querySelectorAll("button")].indexOf(at) : -1;
  els.forEach((s, j) => { if (s.firstChild) draw(s, base + j); }); marks(); label();
  if (n >= 0) els[active - base].querySelectorAll("button")[n]?.focus({ preventScroll: true });
}
function extend(k) {
  while (base + els.length < Math.min(list.length, k + 6)) { const s = h("section", { class: scene(base + els.length) }); els.push(s); feedEl.append(s); }
  els.forEach((s, j) => { const p = base + j; if (Math.abs(p - k) <= 2) { if (!s.firstChild) draw(s, p); } else if (s.firstChild) s.replaceChildren(); s.inert = p !== k; });
}
function grow() {         // swiping back past where the feed was opened
  if (!base || active - base > 3) return;
  const n = Math.min(20, base), more = Array.from({ length: n }, (_, j) => h("section", { class: scene(base - n + j) }));
  base -= n; els.unshift(...more); feedEl.prepend(...more); feedEl.scrollTo({ top: (active - base) * H, behavior: "instant" }); extend(active);
}

// ---------- moving on ----------
function label() { $("#count span").textContent = tab === "reddit" ? "Find" : list.length ? `${num(active + 1)} / ${num(list.length)}` : "0"; $("#count").setAttribute("aria-label", tab === "reddit" ? "Find a tip" : "Find and choose cards"); }
function marks() {
  const i = list[active], s = saved.has(i), b = $("#bar [data-act=save]");
  b.setAttribute("aria-pressed", s); b.querySelector("use").setAttribute("href", s ? "#i-saved" : "#i-save"); b.querySelector("span").textContent = s ? "Saved" : "Save";
  $("#bar [data-act=done]").setAttribute("aria-pressed", done.has(i));
}
function setActive(k, jump) {
  extend(k);
  if (jump) feedEl.scrollTo({ top: (k - base) * H, behavior: "instant" });
  if (k !== active) hush();
  active = k; spent = 0; marks(); label(); keep("at", list[k]);
}
function step(d) {
  const k = active + d; if (k < 0 || k >= list.length) { if (d > 0) setPlaying(false); return; }
  extend(k); feedEl.scrollTo({ top: (k - base) * H, behavior: calm.matches ? "instant" : "smooth" });
}
let restT;
feedEl.addEventListener("scroll", () => {
  if (!H || !list.length || feedEl.clientHeight !== H) return;      // a resize scrolls too; the observer puts the feed back first
  const k = base + Math.round(feedEl.scrollTop / H); if (k !== active && k < base + els.length) setActive(k);
  clearTimeout(restT); restT = setTimeout(() => { if (!touching) grow(); }, 160);
}, { passive: true });
new ResizeObserver(() => {
  if (!D || !feedEl.clientHeight) return;
  H = feedEl.clientHeight; els.forEach(fit); if (active >= 0) feedEl.scrollTo({ top: (active - base) * H, behavior: "instant" });
}).observe(feedEl);
let last = 0, moved = 0;
function tick(now) {
  const dt = Math.min(500, now - last); last = now;      // a hidden tab stops counting
  if (playing && !touching && !sheet.open && !speaking && tab === "english") spent += dt / 1000;
  if (playing && spent >= SECONDS && now - moved > 900) { spent = SECONDS; moved = now; step(1); }
  fill.style.transform = `scaleX(${playing ? Math.min(1, spent / SECONDS) : 0})`;
  requestAnimationFrame(tick);
}
let lockOn = null;
async function awake() {      // nobody touches the screen while it plays, so ask the phone not to go dark
  if (!navigator.wakeLock || document.hidden) return;
  try { if (!playing) { const l = lockOn; lockOn = null; await l?.release(); } else if (!lockOn || lockOn.released) lockOn = await navigator.wakeLock.request("screen"); } catch {}
}
document.addEventListener("visibilitychange", awake);
function setPlaying(p) {
  playing = p; spent = 0; const b = $("#bar [data-act=play]");
  b.setAttribute("aria-pressed", p); b.querySelector("use").setAttribute("href", p ? "#i-pause" : "#i-play"); b.querySelector("span").textContent = p ? "Pause" : "Play"; awake();
}
const setMode = m => { set.mode = m; keep("set", set); redraw(); }, setLevel = l => { set.level = l; keep("set", set); redraw(); };

// ---------- sound and copying ----------
let speaking = 0;
function hush() { if (speaking) { speaking = 0; speechSynthesis.cancel(); } }
function say(t) {
  if (!("speechSynthesis" in window)) return toast("This browser can’t read aloud.");
  speechSynthesis.cancel(); const mine = speaking = performance.now(), end = () => { if (speaking === mine) speaking = 0; };
  const u = new SpeechSynthesisUtterance(t); u.lang = "en-CA"; u.rate = .9; u.onend = u.onerror = end; speechSynthesis.speak(u);
  setTimeout(() => { if (speaking === mine && !speechSynthesis.speaking) speaking = 0; }, 1500);
}
const copy = t => navigator.clipboard.writeText(t).then(() => toast("Copied"), () => toast("Couldn’t copy. Select the text instead."));
const toggle = (s, k, name) => { if (!s.delete(k)) s.add(k); keep(name, [...s]); };

// ---------- sheets ----------
function openSheet(cls, title, ...kids) {
  sheet.className = cls;
  sheet.replaceChildren(h("div", { class: "x" }, h("h2", { id: "sheet-title" }, title), h("button", { type: "button", "aria-label": "Close", onclick: () => sheet.close() }, icon("close"))), ...kids.flat().filter(Boolean));
  if (!sheet.open) sheet.showModal(); sheet.scrollTop = 0;
}
sheet.addEventListener("click", e => { if (e.target === sheet) sheet.close(); });
let timer = 0; sheet.addEventListener("close", () => { hush(); clearInterval(timer); });
const links = xs => h("p", { class: "row" }, xs.map(([t, u]) => h("a", { href: u, target: "_blank", rel: "noopener noreferrer" }, t)));
function practise() {
  const i = list[active], c = D.cards[i], m = MODE[set.mode][0], st = D.standards[set.level];
  const words = h("span", { class: "soft" }, "0 words"), time = h("span", { class: "time", role: "timer" }, "1:00");
  const box = h("textarea", { placeholder: set.mode === "w" ? "Write your answer" : "Make notes, then say your answer aloud", "aria-label": "Your answer", oninput: () => words.textContent = (n => `${n} ${n === 1 ? "word" : "words"}`)(box.value.split(/\s+/).filter(Boolean).length) });
  const go = h("button", { type: "button", class: "btn", onclick: () => {
    clearInterval(timer); const end = Date.now() + 60000;
    timer = setInterval(() => { const n = Math.max(0, Math.ceil((end - Date.now()) / 1000)); time.textContent = `${Math.floor(n / 60)}:${String(n % 60).padStart(2, "0")}`; if (!n) { clearInterval(timer); toast("Time’s up"); } }, 200);
  } }, "Start one minute");
  openSheet("s" + c[3], textOf(c),
    h("section", {}, h("p", {}, h("b", {}, MODE[other()][1] + ": "), textOf(c, other())), h("p", {}, D.hints[c[5]]),
      h("div", { class: "row" }, h("button", { type: "button", class: "btn", onclick: () => say(textOf(c)) }, icon("hear"), "Hear"), h("button", { type: "button", class: "btn", onclick: () => copy(textOf(c)) }, "Copy"))),
    h("section", {}, h("h3", {}, `CLB ${set.level} ${m.toLowerCase()}`), h("p", {}, D.cases[c[2]].context), h("p", {}, h("b", {}, taskOf(c))), box, h("div", { class: "row" }, go, words, time)),
    h("section", {}, h("h3", {}, "A good answer: " + st.label.toLowerCase()), h("p", {}, st[m])),
    h("section", {}, h("h3", {}, "All four levels"), LEVELS.map(l => h("p", {}, h("b", {}, `CLB ${l}. `), taskOf(c, l), " ", h("span", { class: "soft" }, D.how[c[4]][l])))),
    h("section", {}, h("h3", {}, "Look it up"), links(D.links[c[6]]), h("p", { class: "soft" }, `${idOf(i)} · ${c[7] ? "New expansion" : "Original bank"}`)));
}
const pick = (name, value, options, change) => { const s = h("select", { onchange: () => change(s.value) }, options.map(([v, t]) => h("option", { value: v }, t))); s.value = value; return h("label", {}, name, s); };
function findSheet() {
  const here = list[active], n = h("span", { class: "soft", role: "status" });
  const tell = () => n.textContent = `${num(list.length)} ${list.length === 1 ? "card" : "cards"}`;
  const change = (k, v) => { filter[k] = v; keep("filter", filter); start(k === "q" ? undefined : here); tell(); };
  const turn = (text, on, f) => h("button", { type: "button", class: "btn", "aria-pressed": String(on), onclick: f }, text);
  const q = h("input", { type: "search", value: filter.q, placeholder: "resolve, housing, W0042", oninput: () => change("q", q.value) });
  const again = () => findSheet();
  openSheet("", "Find cards",
    h("section", {}, h("label", {}, "Search", q),
      pick("Topic", filter.topic, [["", "All 45 topics"], ...D.topics.map((t, i) => [i, t])], v => change("topic", v)),
      pick("Type", filter.kind, [["", "All types"], ...D.kinds.map((t, i) => [i, t])], v => change("kind", v)),
      h("div", { class: "two" }, pick("Progress", filter.track, [["", "All"], ["saved", "Saved"], ["done", "Mastered"], ["new", "Not mastered"]], v => change("track", v)),
        pick("Bank", filter.added, [["", "Both"], ["1", "New expansion"], ["0", "Original"]], v => change("added", v))),
      h("div", { class: "row" }, h("button", { type: "button", class: "btn", onclick: () => { Object.assign(filter, { mixed: true, seed: Math.floor(Math.random() * 2 ** 31) }); keep("filter", filter); start(); sheet.close(); } }, "Shuffle"),
        h("button", { type: "button", class: "btn", onclick: () => { filter = { ...START }; keep("filter", filter); start(here); again(); } }, "Reset"), n)),
    h("section", {}, h("h3", {}, "Large text on the card"), h("div", { class: "row" }, ["w", "s"].map(m => turn(MODE[m][0], set.mode === m, () => { if (list.length) setMode(m); else { set.mode = m; keep("set", set); } again(); })),
      turn("Hide until tapped", set.recall, () => { set.recall = !set.recall; shown.clear(); keep("set", set); if (list.length) redraw(); again(); }))),
    h("section", {}, h("h3", {}, "Reference"), h("div", { class: "row" }, [["Levels", "CLB 8 to 11, compared"], ["Tests", "Official test guide"], ["Sources", "Sources"]].map(([k, t]) => h("button", { type: "button", class: "btn", onclick: () => guide(k, t) }, t)))));
  tell();
}
/* The reference text comes from the owner's pages through build.mjs, which lets only plain tags and https links through. */
const reference = html => { const d = h("div", { class: "ref" }); d.innerHTML = html; return d; };
let G;
async function guide(name, title) { try { G ||= await get("guide.json"); openSheet("", title, reference(G.parts.find(p => p[0] === name)[1])); } catch { toast("Couldn’t load that. Try again."); } }

// ---------- the Reddit tab ----------
// a tip: [0 number, 1 title, 2 text, 3 category, 4 subcategory, 5 type, 6 for whom, 7 evidence, 8 subreddit, 9 link, 10 source note]
let R = null, rf = { q: "", cat: "", ev: "", who: "", track: "" }, page = "tips"; const rSaved = new Set(load("tips-saved", [])), rDone = new Set(load("tips-read", []));
function tipEl(t) {
  const mark = (s, name, k, on, off) => { const b = h("button", { type: "button", class: "btn", "aria-pressed": String(s.has(t[0])), onclick: () => { toggle(s, t[0], name); const y = s.has(t[0]); b.setAttribute("aria-pressed", y); b.lastChild.textContent = y ? on : off; if (k === "done") el.classList.toggle("read", y); } }, icon(k), h("span", {}, s.has(t[0]) ? on : off)); return b; };
  const el = h("article", { class: "tip" + (rDone.has(t[0]) ? " read" : ""), id: "tip-" + t[0] },
    h("p", { class: "meta" }, `#${t[0]} · `, h("b", { class: /Debate|Caveat/.test(t[7]) ? "warn" : null }, t[7]), ` · ${t[5]}`, t[6] === "All PGWP Applicants" || t[6] === t[5] ? null : ` · ${t[6]}`),
    h("h2", {}, t[1]), h("p", {}, t[2]), h("p", { class: "meta" }, h("a", { href: t[9], target: "_blank", rel: "noopener noreferrer" }, t[8]), " · " + t[10]),
    h("div", { class: "row" }, mark(rSaved, "tips-saved", "save", "Saved", "Save"), mark(rDone, "tips-read", "done", "Done", "Mark done")));
  return el;
}
function tips() {
  const q = rf.q.trim().toLowerCase(), no = /^#\d+$/.test(q) ? +q.slice(1) : 0;
  const found = R.tips.filter(t => (!rf.cat || t[3] === rf.cat) && (!rf.ev || t[7] === rf.ev) && (!rf.who || t[6] === rf.who) && (!rf.track || (rf.track === "saved" ? rSaved.has(t[0]) : rf.track === "done" ? rDone.has(t[0]) : !rDone.has(t[0]))) && (!q || (no ? t[0] === no : t.join("\n").toLowerCase().includes(q))));
  $("#found").textContent = `${found.length} ${found.length === 1 ? "tip" : "tips"}`; $("#tips").replaceChildren(...found.map(tipEl));
}
function reddit() {
  const turn = (k, t) => h("button", { type: "button", class: "btn", "aria-pressed": String(page === k), onclick: () => { page = k; reddit(); redditEl.scrollTop = 0; } }, t);
  const col = h("div", { class: "col" }, h("div", { class: "row" }, turn("tips", "200 tips"), turn("tables", "Scores, dates and fees")));
  redditEl.replaceChildren(col);
  if (page === "tables") { col.append(reference(R.tables)); return; }
  const values = i => [...new Set(R.tips.map(t => t[i]))].map(v => [v, `${v} (${R.tips.filter(t => t[i] === v).length})`]), ch = k => v => { rf[k] = v; tips(); };
  const q = h("input", { type: "search", id: "tip-q", value: rf.q, placeholder: "CELPIP, refusal, #42", oninput: () => ch("q")(q.value) });
  col.append(h("div", { id: "find" }, h("label", {}, "Search", q), pick("Category", rf.cat, [["", "All 8 categories"], ...values(3)], ch("cat")),
    h("div", { class: "two" }, pick("Evidence", rf.ev, [["", "All"], ...values(7)], ch("ev")), pick("For", rf.who, [["", "Everyone"], ...values(6)], ch("who"))),
    pick("Progress", rf.track, [["", "All"], ["saved", "Saved"], ["done", "Done"], ["new", "Not done"]], ch("track"))),
    h("p", { class: "soft", id: "found", role: "status" }), h("div", { id: "tips" }));
  tips();
}
redditEl.addEventListener("click", e => { const b = e.target.closest("[data-tip]"); if (!b) return; page = "tips"; rf = { q: "", cat: "", ev: "", who: "", track: "" }; reddit(); const t = $("#tip-" + b.dataset.tip); t?.scrollIntoView(); t?.querySelector("a").focus({ preventScroll: true }); });

// ---------- tabs and controls ----------
async function openTab(name) {
  tab = name; document.body.dataset.on = name; keep("tab", name); hush();
  for (const b of document.querySelectorAll("[data-tab]")) { const on = b.dataset.tab === name; b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; $("#" + b.dataset.tab).hidden = !on; }
  label();
  if (name === "reddit" && !R) try { redditEl.replaceChildren(h("p", { class: "col" }, "Loading.")); R = await get("reddit.json"); reddit(); } catch { R = null; redditEl.replaceChildren(h("p", { class: "col" }, "Couldn’t load the tips. Reload to try again.")); }
}
$("#tabs").addEventListener("click", e => { const b = e.target.closest("[data-tab]"); if (b && D) openTab(b.dataset.tab); });
$("#tabs").addEventListener("keydown", e => { if (!D || !/^Arrow(Left|Right)$/.test(e.key)) return; const n = tab === "english" ? "reddit" : "english"; openTab(n); $("#tab-" + n).focus(); });
$("#count").addEventListener("click", () => { if (!D) return; if (tab === "english") return findSheet(); if (!R) return; if (page !== "tips") { page = "tips"; reddit(); } redditEl.scrollTop = 0; $("#tip-q").focus(); });
const ACTS = {
  hear: () => say(textOf(D.cards[list[active]])), play: () => setPlaying(!playing), practise,
  save: () => { toggle(saved, list[active], "saved"); marks(); }, done: () => { toggle(done, list[active], "done"); marks(); },
};
$("#bar").addEventListener("click", e => { const b = e.target.closest("[data-act]"); if (b && active >= 0) ACTS[b.dataset.act](); });
$("#empty").append(h("p", {}, "No cards match these choices."), h("button", { type: "button", class: "btn", onclick: () => { filter = { ...START }; keep("filter", filter); start(); } }, "Show all cards"));
feedEl.addEventListener("pointerdown", () => touching = true);
for (const t of ["pointerup", "pointercancel"]) addEventListener(t, () => touching = false);
feedEl.addEventListener("touchstart", () => touching = true, { passive: true });
for (const t of ["touchend", "touchcancel"]) addEventListener(t, e => { if (!e.touches.length) touching = false; });
document.addEventListener("keydown", e => {
  if (!D || tab !== "english" || sheet.open || !list.length || e.ctrlKey || e.metaKey || e.altKey) return;
  const d = { ArrowDown: 1, PageDown: 1, j: 1, ArrowUp: -1, PageUp: -1, k: -1 }[e.key];
  if (d) { e.preventDefault(); step(d); } else if (e.key === " " && !e.target.closest("button")) { e.preventDefault(); ACTS.play(); }
});

(async () => {
  try {
    D = await get("cards.json"); try { await Promise.race([document.fonts.load('600 40px "Figtree"'), new Promise(r => setTimeout(r, 1500))]); } catch {}
    $("#english").hidden = false; H = feedEl.clientHeight; start(load("at"));
    await openTab(load("tab") === "reddit" ? "reddit" : "english"); $("#note").textContent = "";
    last = performance.now(); requestAnimationFrame(tick);
    get("photos.json").then(p => { photos = p.photos; redraw(); }).catch(() => toast("The pictures didn’t load. Reload to try again."));
  } catch { $("#note").textContent = "Couldn’t load the cards. Reload to try again."; }
})();
