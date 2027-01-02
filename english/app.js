"use strict";
/* EnglishTok: a swipeable feed of YouTube's most watched videos in English, plus pronunciation lessons, in American, British and Canadian English.
   Channels: scripts/english_channels.json. Catalog: videos.json, built by scripts/english.py. */

const DATA_URL = "videos.json";
const TIERS = { S: { w: 10 }, A: { w: 6 }, B: { w: 4 }, C: { w: 2 }, D: { w: 1 } };   // how often a channel comes up
const CEFR = ["", "A1", "A2", "B1", "B2", "C1", "C2"];
const MIN = 1;
const ACC = { US: { name: "American", tag: "US", lang: "en-US", at: 0, tone: "D" }, UK: { name: "British", tag: "UK", lang: "en-GB", at: 1, tone: "S" }, CA: { name: "Canadian", tag: "Canada", lang: "en-CA", at: 2, tone: "A" } };   // at: place in words.json
const ACCENTS = { any: ["All three", () => true], ...Object.fromEntries(Object.entries(ACC).map(([k, a]) => [k, [a.name, v => v.c.accent === k]])) };
const KINDS = { any: ["All", () => true], popular: ["Most watched", v => v.c.kind === "popular"], lesson: ["Lessons", v => v.c.kind === "lesson"], speech: ["Real speech", v => v.c.kind === "speech"] };
const FOCI = { any: ["Everything", () => true] };       // what a lesson is about; filled from the catalog
const TOPICS = { any: ["Everything", () => true], ...Object.fromEntries(["Science", "Engineering", "Math", "Top actors", "Podcasts"].map(t => [t, [t, v => v.c.topic === t && v.c.kind === "popular"]])) };   // what the feed still adds
const GROUPS = Object.entries({ popular: "most watched", lesson: "pronunciation lessons", speech: "real speech" }).flatMap(([kind, what]) => Object.entries(ACC).map(([a, x]) => [`${x.name}: ${what}`, c => c.kind === kind && c.accent === a]));
const KIND = { popular: "Most watched", lesson: "Lessons", speech: "Real speech" };
const SHARE = { popular: .5, lesson: .35, speech: .15 };   // how the mixed feed is made up
const LENGTHS = {
  any: ["Any length", () => true], u5: ["Under 5 min", d => d > 0 && d < 300],
  mid: ["5–15 min", d => d >= 300 && d < 900], long: ["15+ min", d => d >= 900],
};

// ---------- helpers ----------
const $ = s => document.querySelector(s);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  el.append(...kids.flat().filter(x => x != null && x !== false));
  return el;
}
function icon(name) {
  const ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), u = document.createElementNS(ns, "use");
  s.setAttribute("aria-hidden", "true"); u.setAttribute("href", "#i-" + name); s.append(u); return s;
}
const setIcon = (btn, name) => btn.querySelector("use").setAttribute("href", "#i-" + name);
const fold = t => t.toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "").replace(/[’‘]/g, "'");
const levelText = (lo, hi) => lo === hi ? CEFR[lo] : `${CEFR[lo]}–${CEFR[hi]}`;
const tone = c => ACC[c.accent].tone;      // colour by accent: blue American, red British, orange Canadian
const store = {
  get(k, d) { try { const v = JSON.parse(localStorage.getItem("en:" + k)); return v ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem("en:" + k, JSON.stringify(v)); } catch {} },
};
const fmtTime = s => {
  s = Math.max(0, Math.floor(s || 0));
  const p = n => String(n).padStart(2, "0"), H = Math.floor(s / 3600), M = Math.floor(s / 60) % 60;
  return H ? `${H}:${p(M)}:${p(s % 60)}` : `${M}:${p(s % 60)}`;
};
const short = (n, d) => String(+n.toFixed(d));
const fmtViews = n => n >= 1e9 ? short(n / 1e9, 1) + "B" : n >= 1e6 ? short(n / 1e6, n < 1e7 ? 1 : 0) + "M"
  : n >= 1e3 ? short(n / 1e3, n < 1e4 ? 1 : 0) + "K" : String(n);
const viewsText = v => v.views > 0 ? `${fmtViews(v.views)} ${v.views === 1 ? "view" : "views"}` : "";
const initials = name => (name.match(/[\p{L}\p{N}]+/gu) || ["?"]).slice(0, 2).map(w => w[0].toUpperCase()).join("");
const plural = (n, w) => `${n.toLocaleString("en-US")} ${w}${n === 1 ? "" : "s"}`;
const thumb = id => `https://i.ytimg.com/vi/${id}/hqdefault.jpg`;
const outLink = (v, t) => `https://www.youtube.com/watch?v=${v.id}` + (t > 5 ? `&t=${Math.floor(t)}s` : "");
const calm = matchMedia("(prefers-reduced-motion: reduce)");
let toastTimer;
function toast(msg) {
  const t = $("#toast"); t.textContent = msg; t.classList.add("on");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => t.classList.remove("on"), 2200);
}

// ---------- your lists, kept in this browser ----------
const strings = k => { const a = store.get(k, []); return Array.isArray(a) ? a.filter(x => typeof x === "string") : []; };
const likes = new Set(strings("likes")), saves = new Set(strings("saves")),
      follows = new Set(strings("follows")), hiddenCh = new Set(strings("hidden"));
let hist = store.get("history", []);   // [id, when, seconds in, finished]
 if (!Array.isArray(hist)) hist = [];
hist = hist.filter(x => Array.isArray(x) && typeof x[0] === "string");
const WORDS = { any: ["Any", () => true], words: ["Word by word", v => hasSubs(v)] };
const FILTERS = { accent: ["Accent", ACCENTS], kind: ["Kind of video", KINDS], topic: ["Topic", TOPICS], focus: ["Lessons about", FOCI], len: ["Length", LENGTHS], sub: ["Subtitles", WORDS] };
const filt = {}, readFilters = () => { const old = store.get("filter", {}) || {}; for (const [k, [, opts]] of Object.entries(FILTERS)) filt[k] = Object.hasOwn(opts, old[k]) ? old[k] : "any"; };
readFilters();
let level = +store.get("level", 0); if (!(level >= MIN && level <= 6)) level = 0;   // 0 = all levels; halves are allowed
const SUBS_MODES = ["words", "yt", "off"];                 // word by word, YouTube's own English subtitles, none
let subs = store.get("subs", "words"); if (!SUBS_MODES.includes(subs)) subs = "words";
const LOOKS = { say: ["all", "hard", "none"], cmp: ["odd", "all", "none"], ref: ["auto", "US", "UK", "CA"] };   // which words show their sound; which show how another accent says them; which accent that is
const look = Object.fromEntries(Object.entries(LOOKS).map(([k, o]) => { const x = store.get(k, o[0]); return [k, o.includes(x) ? x : o[0]]; }));
const filtered = () => level || Object.keys(FILTERS).some(k => filt[k] !== "any");
const fits = v => (!level || (v.lo - .5 <= level && level <= v.hi + .5)) && ACCENTS[filt.accent][1](v) && KINDS[filt.kind][1](v) && TOPICS[filt.topic][1](v) && (FOCI[filt.focus] || FOCI.any)[1](v) && LENGTHS[filt.len][1](v.dur) && WORDS[filt.sub][1](v);
const RATES = [.5, .75, 1, 1.25, 1.5, 1.75, 2];
let autoNext = store.get("autoNext", true) !== false;
let plays = [1, 2, 3].includes(store.get("plays", 1)) ? store.get("plays", 1) : 1;   // times each video plays before the feed moves on
let played = 0;                  // full plays of the current video so far
let rate = RATES.includes(store.get("rate", 1)) ? store.get("rate", 1) : 1;
function toggleIn(set, key, name) {
  const on = !set.has(key); on ? set.add(key) : set.delete(key);
  store.set(name, [...set]); return on;
}

// ---------- catalog ----------
let CH = [], V = [], byId = new Map();
function ingest(d) {
  if (!d || !Array.isArray(d.channels) || !Array.isArray(d.videos)) throw new Error("bad catalog");
  const lv = x => Array.isArray(x) && x[0] >= MIN && x[1] <= 6 && x[0] <= x[1] ? [Math.round(x[0]), Math.round(x[1])] : [MIN, 6];
  const chans = d.channels.map((c, i) => ({
    i, name: String(c.name || "Unknown"), url: /^https:\/\/www\.youtube\.com\//.test(c.url) ? c.url : "", tier: TIERS[c.tier] ? c.tier : "D",
    lv: lv(c.lv), accent: ACC[c.accent] ? c.accent : "US", kind: KIND[c.kind] ? c.kind : "lesson", topic: String(c.topic || ""), blurb: String(c.blurb || ""), vids: [] }));
  const vids = [], ids = new Map(), foci = (d.focus || []).map(String);
  foci.forEach((name, i) => { FOCI["f" + (i + 1)] = [name, v => v.focus === i + 1]; }); readFilters();
  for (const r of d.videos) {
    const c = chans[r[4]];
    if (!c || !/^[\w-]{11}$/.test(r[0]) || ids.has(r[0])) continue;
    const v = { i: vids.length, id: r[0], title: String(r[1] || "Untitled"), dur: +r[2] || 0, views: +r[3] || 0, c, q: clamp(+r[5] || 0, 0, 99), focus: +r[7] || 0, words: String(r[8] || "").split("\t").filter(Boolean).map(word) };
    [v.lo, v.hi] = lv(r[6]);
    v.key = fold([v.title, c.name, c.topic, ACC[c.accent].name, ACC[c.accent].tag, v.focus ? foci[v.focus - 1] : "", { popular: "most watched popular", lesson: "lesson", speech: "real speech" }[c.kind]].join(" "));
    ids.set(v.id, v); vids.push(v); c.vids.push(v);
  }
  if (!vids.length) throw new Error("empty catalog");
  CH = chans; V = vids; byId = ids;
}
async function loadCatalog() {
  const r = await fetch(DATA_URL);
  if (!r.ok) throw new Error("HTTP " + r.status);
  ingest(await r.json());
}

// ---------- word-by-word subtitles ----------
/* Subtitle text is stored locked in subs/ (scripts/english_subs.py): a device reads it only after opening the owner's unlock
   link. A video is [words, steps between their times in tenths of a second].
   A word is written as shown, then after "|" its key in words.json, with a digit where the sentence decides its sound.
   words.json has the American, British and Canadian sound of each word (Canadian empty when it is as in the US) and its
   rarity (0 common to 3 rare). Titles are stored the same way and need no unlocking. */
function word(t) { const [w, k] = t.split("|"); return { w, key: k || w }; }
let SUBS = null, KEY = null, GLOSS = {}, lines = null, lineAt = -1, wordEls = [];
const packs = new Map();         // pack number -> promise of { video id: lines }
const hasSubs = v => !!(v && KEY && SUBS && SUBS.at.has(v.id));
const hasWords = v => subs === "words" && hasSubs(v);
const b64 = t => Uint8Array.from(atob(t.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0));
const codeIn = t => (/(?:unlock\/|^)([\w-]{43})\s*$/.exec(String(t).trim()) || [])[1] || "";
const aes = raw => crypto.subtle.importKey("raw", raw, "AES-GCM", false, ["decrypt"]);
const open1 = async (key, b) => new Uint8Array(await crypto.subtle.decrypt({ name: "AES-GCM", iv: b.slice(0, 12) }, key, b.slice(12)));
async function openKey(code) {   // the ThaiTok link holds the key for all of them; a FrenchTok link opens a copy of it that was locked for that link
  const right = async raw => { const k = await aes(raw); return new TextDecoder().decode(await open1(k, b64(SUBS.check))) === "englishtok" ? k : null; };
  try { return await right(b64(code)); } catch {}
  try {
    const curve = { name: "ECDH", namedCurve: "P-256" }, w = SUBS.french, b = b64(w.box);
    const mine = await crypto.subtle.importKey("jwk", { kty: "EC", crv: "P-256", x: w.x, y: w.y, d: code }, curve, false, ["deriveBits"]);
    const theirs = await crypto.subtle.importKey("raw", b.slice(0, 65), curve, false, []);
    const hk = await crypto.subtle.importKey("raw", await crypto.subtle.deriveBits({ name: "ECDH", public: theirs }, mine, 256), "HKDF", false, ["deriveKey"]);
    const k = await crypto.subtle.deriveKey({ name: "HKDF", hash: "SHA-256", salt: new Uint8Array(), info: new TextEncoder().encode("thaitok") }, hk, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    return await right(await open1(k, b.slice(65)));
  } catch { return null; }
}
async function loadSubs() {
  try {
    const x = await (await fetch("subs/index.json", { cache: "no-cache" })).json();
    x.at = new Map(); x.files.forEach((f, i) => f[1].match(/.{11}/g).forEach(id => x.at.set(id, i))); SUBS = x;
  } catch { return; }
  const other = k => { try { return JSON.parse(localStorage.getItem(k)) || ""; } catch { return ""; } };     // a device unlocked for Thai or French is unlocked here too
  for (const code of [codeIn(location.hash), store.get("key", ""), other("th:key"), other("fr:key")]) if (code && (KEY = await openKey(code))) { store.set("key", code); break; }
  if (codeIn(location.hash)) { history.replaceState(null, "", "#/"); toast(KEY ? "Unlocked: word-by-word subtitles are on" : "That unlock link doesn’t work"); }
}
const loadGloss = () => fetch("words.json").then(r => r.json()).then(g => { GLOSS = g; repaintWords(); }).catch(() => {});
function linesOf(v) {
  const n = SUBS.at.get(v.id);
  if (!packs.has(n)) packs.set(n, (async () => {
    const r = await fetch("subs/" + SUBS.files[n][0]); if (!r.ok) throw new Error("HTTP " + r.status);
    const zip = await open1(KEY, new Uint8Array(await r.arrayBuffer()));
    return JSON.parse(await new Response(new Blob([zip]).stream().pipeThrough(new DecompressionStream("gzip"))).text());
  })().catch(() => { packs.delete(n); return {}; }));
  return packs.get(n).then(p => p[v.id] || []);
}
async function useCode(text) {
  const code = codeIn(text); let k = null;
  if (!SUBS) return toast("Couldn’t reach the subtitles. Check your connection and try again."), false;
  if (code) k = await openKey(code);
  if (!k) return toast("That unlock link doesn’t work"), false;
  KEY = k; store.set("key", code); subs = "words"; store.set("subs", subs); rebuildFeeds();
  toast(`Unlocked: ${plural(SUBS.at.size, "video")} with word-by-word subtitles`); return true;
}
function unlockSheet() {
  const i = h("input", { type: "text", class: "paste", placeholder: "Paste your unlock link", "aria-label": "Unlock link", autocomplete: "off", autocapitalize: "off", spellcheck: "false" });
  openSheet("Unlock word-by-word subtitles", h("p", { class: "hint" }, "What is said then appears word by word, with how each word sounds in the speaker’s accent. Your ThaiTok or FrenchTok link works here too, once on each device."), i,
    h("p", { class: "row end" }, h("button", { type: "button", class: "cta", onclick: async () => { if (await useCode(i.value)) { sheet.close(); setSubs("words", true); if (!page.hidden) render(); } } }, "Unlock")));
  i.focus();
}
/* A few words at a time: each caption line, cut into even pieces when it is long. */
function timeline(raw) {
  const out = [], steps = raw.length ? raw[1].split(" ") : []; let at = 0, n = 0;
  if (raw.length) for (const line of raw[0].split("\n")) {
    const ws = line.split("\t").map(x => ({ ...word(x), t: (at += +steps[n++]) / 10 })), size = ws.reduce((a, w) => a + w.w.length, 0);
    const parts = Math.max(1, Math.ceil(ws.length / 6), Math.ceil(size / 25)); let got = 0, row = [], k = 1;
    ws.forEach((w, i) => {
      row.push(w); got += w.w.length;
      if (i === ws.length - 1 || (k < parts && got >= size * k / parts)) { out.push({ t: row[0].t, end: w.t + 2.5, ws: row }); row = []; k++; }
    });
  }
  return out;
}
const sounds = k => GLOSS[k] || GLOSS[k.replace(/(?<=[a-z])1$/, "")] || ["", "", "", 0];
const sayIn = (g, a) => a === "CA" ? g[2] || g[0] : g[ACC[a].at];
const strong = w => w.key.replace(/(?<=[a-z])1$/, "");       // the key without the digit
const other = a => look.ref !== "auto" ? look.ref : a === "US" ? "UK" : "US";      // the accent a word is compared with
/* Two accents always write some sounds differently (no r in "car", o in "go"). This strips what follows such a rule, so
   that what is left differs only in words worth noticing: "schedule", "bath", "tomato", Canadian "about". */
const plainly = s => s.replace(/[ːˌ ]/g, "").replace(/ʔn̩/g, "tən").replace(/n̩/g, "ən").replace(/ɾ/g, "t").replace(/d/g, "t").replace(/əʊ/g, "oʊ").replace(/ɪə/g, "ɪ").replace(/eə/g, "ɛ").replace(/ʒəwə/g, "ʒʊə").replace(/ʊə/g, "ʊ").replace(/[ɝɜ]r?/g, "ɜ").replace(/ɚ/g, "ə")
  .replace(/r(?![aeiouæɑɒɔəɛɜɪʊʌ])/g, "").replace(/[ɑɒɔ]/g, "ɑ").replace(/e(?!ɪ)/g, "ɛ").replace(/j(?=u)/g, "").replace(/i/g, "ɪ").replace(/u/g, "ʊ").replace(/(?<!ˈ[^aeiouæɑɒɔəɛɜɪʊʌ]*)[əɪʌʊ](?!ʊ|ɪ)/g, "");
const differs = (a, b) => { const x = plainly(a), y = plainly(b); return x !== y && x.replace(/ˈ/g, "") !== y.replace(/ˈ/g, "") || (a.includes("ˈ") && b.includes("ˈ") && x !== y); };
function wordBtn(w, c) {
  const g = sounds(w.key), mine = sayIn(g, c.accent), ref = other(c.accent), theirs = ref === c.accent ? "" : sayIn(g, ref);
  const say = look.say === "all" || (look.say === "hard" && g[3] > 0) ? mine : "", cmp = look.cmp === "none" || !theirs || theirs === mine || (look.cmp === "odd" && !differs(mine, theirs)) ? "" : `${ref} ${theirs}`;
  const el = h("button", { type: "button", class: "w", "data-act": "word" }, look.say === "none" ? null : h("u", {}, say ? w.w : "\u00a0"), h("b", { class: say ? "snd" : "" }, say || w.w), cmp ? h("i", {}, cmp) : null);
  el.word = w; return el;
}
/* The title under the video: word by word while the video has no word-by-word subtitles, plain but still tappable once it does. */
function titleEl(v) {
  if (subs !== "words" || !v.words.length) return h("h2", {}, v.title);
  if (!hasWords(v)) return h("h2", { class: "tw", "aria-label": v.title }, v.words.map(w => wordBtn(w, v.c)));
  const out = []; let at = 0;
  for (const w of v.words) {
    const k = v.title.indexOf(w.w, at), b = h("button", { type: "button", "data-act": "word" }, w.w); if (k < 0) continue;
    b.word = w; out.push(v.title.slice(at, k), b); at = k + w.w.length;
  }
  return h("h2", {}, out, v.title.slice(at));
}
function repaintWords() {
  lines = null; syncWords(); paintWords(progress);
  slides.forEach((s, k) => { const v = feed.items[k], old = s.querySelector(".meta h2"); dress(s, v); if (v && old) old.replaceWith(titleEl(v)); });
}
function paintWords(t) {
  const box = $("#words");
  if (!hasWords(activeVid)) { if (!box.hidden) { box.hidden = true; box.replaceChildren(); } lines = null; return; }
  if (!lines || lines.id !== activeVid.id) {
    const v = activeVid; lines = []; lines.id = v.id; lineAt = -1; box.replaceChildren(); box.hidden = false;
    linesOf(v).then(raw => { if (activeVid !== v || !lines || lines.id !== v.id) return; lines = timeline(raw); lines.id = v.id; lineAt = -1; if (!raw.length) box.replaceChildren(h("span", { class: "wnote" }, "Subtitles didn’t load")); });
    return;
  }
  if (!lines.length) return;
  let lo = 0, hi = lines.length; while (lo < hi) { const m = lo + hi >> 1; if (lines[m].t <= t + .1) lo = m + 1; else hi = m; }
  let k = lo - 1; if (k >= 0 && t > lines[k].end) k = -1;
  if (k !== lineAt) {
    lineAt = k;
    wordEls = k < 0 ? [] : lines[k].ws.map(w => wordBtn(w, activeVid.c));
    box.replaceChildren(...wordEls);
  }
  if (k >= 0) { let j = 0; lines[k].ws.forEach((w, i) => { if (w.t <= t + .1) j = i; }); wordEls.forEach((el, i) => el.classList.toggle("on", i === j)); }
}
const WHY = { the: "Before a vowel sound", used: "In “used to”", read: "Past tense" };
function wordSheet(w) {
  const was = want; if (want) toggle();
  const g = sounds(w.key), voice = "speechSynthesis" in window, own = activeVid ? activeVid.c.accent : "US", base = strong(w), full = base !== w.key ? sounds(base) : null, text = w.w.replace(/^[^\p{L}\p{N}$£€]+|[^\p{L}\p{N}%]+$/gu, "");
  const speak = a => { const u = new SpeechSynthesisUtterance(text), l = ACC[a].lang, v = speechSynthesis.getVoices().find(x => x.lang.replace("_", "-") === l); u.lang = l; if (v) u.voice = v; u.rate = .8; speechSynthesis.cancel(); speechSynthesis.speak(u);
    if (!v && speechSynthesis.getVoices().length) toast(`This device has no ${ACC[a].name} voice, so another accent may answer`); };
  openSheet(text || w.w, g[0] ? h("div", { class: "accs" }, [own, ...Object.keys(ACC).filter(a => a !== own)].map(a => h("div", { class: "acc t-" + ACC[a].tone + (a === own ? " own" : "") }, h("span", { class: "badge" }, ACC[a].tag), h("span", { class: "say" }, `/${sayIn(g, a)}/`),
      voice ? h("button", { type: "button", class: "ico", "aria-label": `Hear it in ${ACC[a].name} English`, onclick: () => speak(a) }, icon("sound")) : null)))
      : h("p", { class: "mean" }, "No pronunciation for this one."),
    full && full[0] && sayIn(full, own) !== sayIn(g, own) ? h("p", { class: "hint" }, `${WHY[base] || (/[ˈ]/.test(g[0]) || g[3] > 0 || ["live", "lives", "close", "use"].includes(base) ? "In this meaning" : "Said lightly inside a sentence")}. Elsewhere it is /${sayIn(full, own)}/.`) : null,
    h("p", { class: "hint" }, "The buttons use your device’s own voices. Replay to hear the speaker."),
    h("p", { class: "row end" }, w.t == null ? null : h("button", { type: "button", class: "cta ghost", onclick: () => { sheet.close(); seekTo(w.t - .6); } }, "Replay from here"), h("button", { type: "button", class: "cta", onclick: () => sheet.close() }, "Continue")));
  sheet.addEventListener("close", () => { if (was && !want) toggle(); }, { once: true });
}
const syncWords = () => document.body.classList.toggle("wordsnow", hasWords(activeVid));

// ---------- choosing videos ----------
const pick = a => a[Math.floor(Math.random() * a.length)];
const seen = new Set();          // never repeat within a session
/* What you skip and what you finish slowly shift how often a channel comes up. Kept in this browser. */
const taste = (() => { const o = store.get("taste", {}), t = new Map(); if (o && typeof o === "object") for (const [k, x] of Object.entries(o)) if (x >= .25 && x <= 2.5) t.set(k, x); return t; })();
function learn(c, by) { taste.set(c.name, clamp((taste.get(c.name) || 1) * by, .25, 2.5)); store.set("taste", Object.fromEntries(taste)); }
const watchedLately = () => new Set(hist.filter(x => x[1] > Date.now() - 60 * 864e5 && x[3]).map(x => x[0]));   // finished in the last 60 days
/* A kind of video first, then an accent: equal shares, but for the most watched videos, where Britain and Canada have few channels,
   shares grow with the number of channels (its square root). Then a channel by weight and taste, then the best-scoring of three random videos from it. Never the same channel twice running. */
function weightedGen(ok) {
  const done = watchedLately();
  const pools = CH.filter(c => !hiddenCh.has(c.name)).map(c => ({ c, w: TIERS[c.tier].w * (taste.get(c.name) || 1), vs: c.vids.filter(v => ok(v) && fits(v) && !seen.has(v.id) && !done.has(v.id)) })).filter(p => p.vs.length);
  let last = null;
  const ready = is => subs === "words" && KEY && pools.some(p => is(p) && p.vs.some(hasSubs));
  return n => {
    const out = [];
    while (out.length < n && pools.length) {
      const kinds = Object.keys(SHARE).filter(k => pools.some(p => p.c.kind === k)); let y = Math.random() * kinds.reduce((a, k) => a + SHARE[k], 0), kind = kinds.find(k => (y -= SHARE[k]) < 0) || kinds[0];
      const mine = p => p.c.kind === kind, words = Math.random() < .8 && ready(mine), has = p => mine(p) && (!words || p.vs.some(hasSubs));        // mostly videos with word-by-word subtitles, once there are some
      const sum = {}, count = {}; pools.forEach(p => { if (has(p)) { const a = p.c.accent; sum[a] = (sum[a] || 0) + p.w; count[a] = (count[a] || 0) + 1; } });
      const ws = pools.map(p => !has(p) ? 0 : p.w / sum[p.c.accent] * (kind === "popular" ? Math.sqrt(count[p.c.accent]) : 1) * (last && pools.length > 3 ? (p.c === last ? .001 : 1) * (p.c.accent === last.accent ? .5 : 1) : 1)); let x = Math.random() * ws.reduce((a, b) => a + b, 0), k = 0;
      while (k < pools.length - 1 && (x -= ws[k]) >= 0) k++;
      const { c, vs } = pools[k], some = words ? vs.filter(hasSubs) : [], from = some.length ? some : vs;
      const v = [pick(from), pick(from), pick(from)].reduce((a, b) => b.q > a.q ? b : a);
      vs[vs.indexOf(v)] = vs[vs.length - 1]; vs.pop();
      if (!vs.length) pools.splice(k, 1);
      if (seen.has(v.id)) continue;
      seen.add(v.id); out.push(v); last = c;
    }
    return out;
  };
}
const GENS = { foryou: () => weightedGen(() => true), following: () => weightedGen(v => follows.has(v.c.name)) };
function listGen(list) { let at = 0; return n => list.slice(at, at += n); }
function shuffled(a) { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

// ---------- feed ----------
const feedEl = $("#feed"), playerEl = $("#player");
const feeds = {};                // feeds you can return to, each with its own place
let feed = null, slides = [], H = 1, activeVid = null;
const makeFeed = (kind, gen, extra) => ({ kind, gen, items: [], active: 0, done: false, ...extra });
function baseFeed(kind) {
  if (feeds[kind]) return feeds[kind];
  return feeds[kind] = makeFeed(kind, GENS[kind]());
}
function extend() {
  while (!feed.done && feed.items.length < feed.active + 8) {
    const more = feed.gen(10);
    if (more.length) feed.items.push(...more); else { feed.done = true; feed.items.push(null); }
  }
  while (slides.length < feed.items.length) {
    const s = h("section", { class: "slide" }); slides.push(s); feedEl.append(s);
  }
}
function showFeed(f) {
  leaveVideo();
  feed = f; slides.forEach(s => s.remove()); slides = []; activeVid = null;
  extend(); syncTabs(); layout();
  setActive(f.active, true);
}
function rebuildFeeds() { for (const k in GENS) delete feeds[k]; }

const room = {};
function dress(s, v) {           // how much space this slide has under and beside its video
  s.classList.toggle("haswords", hasWords(v)); s.classList.toggle("tight", !!room.tight); s.classList.toggle("tiny", !!room.tiny);
}
function layout() {
  const W0 = innerWidth, H0 = innerHeight, theater = document.body.classList.contains("theater");
  const mode = H0 < 480 && W0 > H0 ? "short" : W0 >= 900 ? "wide" : "portrait";
  if (document.body.dataset.layout !== mode) document.body.dataset.layout = mode;
  const W = feedEl.clientWidth, HH = feedEl.clientHeight;
  if (!W || !HH) return;
  let x = 0, y, w, t;
  if (mode === "wide") { w = Math.min(W - 230, (HH - 64 - 176) * 16 / 9); w = Math.max(w, 320); x = (W - w) / 2 - 20; y = 64; t = w * 9 / 16; y += Math.max(0, (HH - 64 - 176 - t) / 2); }
  else if (mode === "short") { w = Math.min(HH * 16 / 9, W - 76); t = w * 9 / 16; x = 0; y = (HH - t) / 2; }
  else { w = Math.min(W, (HH - 280) * 16 / 9); w = Math.max(w, Math.min(W, 260)); x = (W - w) / 2; t = w * 9 / 16; y = clamp((HH - t) * .36, 60, Math.max(60, HH - t - 358)); }
  const st = feedEl.style, set = (p, ...a) => a.forEach((n, i) => st.setProperty(p + "xywh"[i], n + "px"));
  set("--f", x, y, w, t);
  room.tight = mode === "short" ? HH < 420 : mode === "portrait" && HH - y - t < 356;
  room.tiny = mode === "portrait" && HH - y - t < 270;
  slides.forEach((s, k) => dress(s, feed.items[k]));
  if (HH !== H || theater !== layout.t) { H = HH; layout.t = theater; if (feed) feedEl.scrollTo({ top: feed.active * H, behavior: "instant" }); }
}
new ResizeObserver(layout).observe(feedEl);
addEventListener("resize", layout);

function img(cls, v, wide) {
  const id = v.id, el = h("img", { class: cls, src: thumb(id), alt: "", decoding: "async", draggable: "false" });
  if (wide) {                    // sharper still on big screens, when YouTube has one
    const big = new Image(); big.onload = () => { if (big.naturalWidth > 200) el.src = big.src; };
    big.src = `https://i.ytimg.com/vi/${id}/maxresdefault.jpg`;
  }
  return el;
}
const badge = (c, lo, hi) => h("span", { class: "badge t-" + tone(c), title: `${ACC[c.accent].name} English, approximate level` }, `${ACC[c.accent].tag} · ${levelText(lo, hi)}`);
const disc = c => h("span", { class: "disc t-" + tone(c), "aria-hidden": "true" }, initials(c.name));
function act(name, ic, label, on, aria) {
  return h("button", { type: "button", "data-act": name, "aria-pressed": on == null ? null : String(on), "aria-label": aria }, icon(ic), h("span", {}, label));
}
function followBtn(c) {
  const on = follows.has(c.name);
  return h("button", { type: "button", class: "follow", "data-act": "follow", "aria-pressed": String(on), "aria-label": (on ? "Unfollow " : "Follow ") + c.name }, on ? "✓" : "+");
}
function fillSlide(k) {
  const s = slides[k], v = feed.items[k];
  if (s.firstChild) return;
  if (!v) return s.append(endCard());
  const c = v.c, stats = [ACC[c.accent].name, c.kind === "lesson" ? (v.focus ? FOCI["f" + v.focus][0] : c.topic) : c.topic, viewsText(v), v.dur ? fmtTime(v.dur) : ""].filter(Boolean).join(" · ");
  dress(s, v);
  const wide = document.body.dataset.layout === "wide";
  s.append(
    img("bg", v),
    h("div", { class: "frame" }, img("", v, wide), v.dur ? h("span", { class: "len" }, fmtTime(v.dur)) : null),
    h("div", { class: "meta" },
      h("div", { class: "who" }, h("a", { href: "#/c/" + c.i }, c.name), badge(v.c, v.lo, v.hi)),
      titleEl(v), h("p", { class: "stats" }, stats),
      h("div", { class: "quick" }, h("button", { type: "button", "data-act": "again", "aria-label": "Back 5 seconds" }, "↺ 5 s"), h("button", { type: "button", "data-act": "easy" }, "Too easy"), h("button", { type: "button", "data-act": "hard" }, "Too hard")),
      c.blurb ? h("p", { class: "blurb" }, c.blurb) : null),
    h("div", { class: "rail" },
      h("div", { class: "avwrap" }, h("a", { class: "av", href: "#/c/" + c.i, "aria-label": c.name + " channel" }, disc(c)), followBtn(c)),
      act("like", "heart", "Like", likes.has(v.id)), act("save", "save", "Save", saves.has(v.id)),
      act("subs", "cc", "Subs", subs !== "off", "Subtitles"), act("theater", "full", "Full", null, "Full screen"), act("more", "more", "More")));
}
function endCard() {
  const box = (title, text, ...btns) => h("div", { class: "endcard" }, h("h2", {}, title), h("p", {}, text), h("div", { class: "row" }, btns));
  const shuffle = h("button", { type: "button", class: "cta", "data-act": "surprise" }, "Surprise me");
  const filters = h("button", { type: "button", class: "cta ghost", "data-act": "filters" }, "Change filters");
  if (feed.items.length > 1) return box("That’s the end of this feed", "You’ve reached the last video in it.", shuffle, GENS[feed.kind] ? filters : null);
  if (feed.kind === "following" && !follows.size) return box("Follow a channel to fill this feed", "Tap the + on any channel’s picture, or choose from the channel list.", h("a", { class: "cta", href: "#/explore" }, "Browse channels"));
  return box("No videos match", filtered() ? "Your filters leave nothing to show here." : "There’s nothing left to show here.", filtered() ? filters : shuffle);
}
function setActive(k, jump) {
  k = clamp(k, 0, feed.items.length - 1);
  if (jump) feedEl.scrollTo({ top: k * H, behavior: "instant" });
  if (!jump && k === feed.active) return;
  leaveVideo();
  feed.active = k; extend();
  slides.forEach((s, j) => { if (Math.abs(j - k) <= 2) fillSlide(j); else if (s.firstChild) s.replaceChildren(); s.inert = j !== k; });
  playerEl.style.setProperty("--i", k);
  const v = activeVid = feed.items[k];
  $("#scrub").hidden = !v;
  $("#box").classList.toggle("off", !v);    // nothing to play on the end card, so nothing may cover it
  if (!v) theater(false);
  document.title = v ? `${v.title} · EnglishTok` : "EnglishTok";
  if (v) { $("#stage").className = "t-" + tone(v.c); lines = null; syncWords(); paintWords(0); paintTime(posOf(v), v.dur); enterVideo(v, jump ? 0 : 140); }
}
feedEl.addEventListener("scroll", () => {
  if (!feed || !H) return;
  const k = clamp(Math.round(feedEl.scrollTop / H), 0, feed.items.length - 1);
  if (k !== feed.active && !layoutPending()) setActive(k);
}, { passive: true });
const layoutPending = () => feedEl.clientHeight !== H;   // a resize scrolls too; the observer re-seats the feed first
function step(d) {
  if (!feed) return;
  const k = clamp(feed.active + d, 0, feed.items.length - 1);
  if (k === feed.active) return;
  if (document.hidden) return setActive(k, true);     // background tabs do not animate scrolling
  feedEl.scrollTo({ top: k * H, behavior: calm.matches || document.body.classList.contains("theater") ? "instant" : "smooth" });
}

// one wheel flick = one video, for mice and trackpads alike
let wAcc = 0, wLast = 0, wLock = 0, wLocked = false, wPrev = 0;
feedEl.addEventListener("wheel", e => {
  if (e.ctrlKey) return;
  e.preventDefault();
  const now = e.timeStamp, d = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1), a = Math.abs(d);
  const tail = wLocked && a < wPrev && a < 80 && now - wLock < 1200;   // a stutter mid-flick is not a new flick
  if (now - wLast > 160 && !tail) { wAcc = 0; wLocked = false; }
  wLast = now;
  if (wLocked) {
    const again = now - wLock > 600 && (a > wPrev + 12 || (a >= 80 && now - wLock > 900));
    wPrev = a; if (!again) return; wLocked = false; wAcc = 0;
  }
  wPrev = a; wAcc += d;
  if (Math.abs(wAcc) >= 30) { step(Math.sign(wAcc)); wAcc = 0; wLocked = true; wLock = now; }
}, { passive: false });

// ---------- player: one YouTube player, reused for every video so sound permission carries over ----------
let yt = null, ytReady = false, ytFailed = false, want = false, muted = true, soundChosen = false;
let cmdAt = 0, loadTimer, progress = 0, progressAt = 0, live = false, drag = false, suspended = false, errorRun = 0, errTimer, unmuteAt = 0, watched = 0;
const positions = new Map(hist.map(x => [x[0], +x[2] || 0]));
function posOf(v) { const p = positions.get(v.id) || 0; return v.dur && p > v.dur - 15 ? 0 : p; }
const call = (fn, ...a) => { try { return ytReady ? yt[fn](...a) : undefined; } catch { return undefined; } };

function loadApi() {
  window.onYouTubeIframeAPIReady = () => { if (activeVid && !yt && !suspended) startPlayer(activeVid); };
  const s = h("script", { src: "../yt.js?v=1" });
  s.onerror = () => { ytFailed = true; help("YouTube’s player couldn’t load. Check your connection or content blocker.", true); };
  document.head.append(s);
}
function startPlayer(v) {
  progressAt = cmdAt = performance.now();
  yt = new YT.Player("yt", {
    host: "https://www.youtube-nocookie.com", width: "100%", height: "100%", videoId: v.id,
    playerVars: { autoplay: 1, mute: 1, controls: 0, disablekb: 1, fs: 0, playsinline: 1, rel: 0, iv_load_policy: 3, hl: "en", cc_lang_pref: "en", cc_load_policy: subs !== "off" && !hasWords(v) ? 1 : 0, start: Math.floor(posOf(v)), origin: location.origin },
    events: {
      onReady() {
        ytReady = true; progressAt = cmdAt = performance.now();
        muted ? call("mute") : call("unMute");
        if (activeVid && activeVid.id !== v.id) play(activeVid); else if (!want || suspended) call("pauseVideo"); else call("playVideo");
      },
      onStateChange: e => onState(e.data),
      onApiChange: applySubs,
      onAutoplayBlocked() { if (want) help("Tap the video to start it."); },
      onError: e => onError(e.data),
    },
  });
}
function play(v) {
  want = true; cmdAt = progressAt = performance.now(); progress = posOf(v); watched = 0;
  if (ytFailed) return help("YouTube’s player couldn’t load. Check your connection or content blocker.", true);
  if (!yt) { if (window.YT && YT.Player) startPlayer(v); return; }
  if (ytReady) call("loadVideoById", { videoId: v.id, startSeconds: Math.floor(posOf(v)) });
}
function enterVideo(v, wait) {
  want = true; clearTimeout(loadTimer);
  if (suspended) return;
  loadTimer = setTimeout(() => { if (activeVid === v && !suspended) play(v); }, wait);
  progressAt = performance.now();
}
function leaveVideo() {
  clearTimeout(loadTimer); clearTimeout(errTimer);
  if (activeVid) {
    remember(activeVid);
    if (live && feed && GENS[feed.kind]) {     // judged once per showing, and only in the mixed feeds
      const len = activeVid.dur || call("getDuration") || 60;
      if (!played && watched < Math.min(6, len * .2)) learn(activeVid.c, .9); else if (played || watched > Math.min(90, len * .6)) learn(activeVid.c, 1.12);
    }
  }
  want = false; live = false; played = 0; cmdAt = performance.now();
  playerEl.classList.remove("live"); $("#paused").hidden = true; unhelp(); endFast();
  call("pauseVideo");
}
function applySubs() {           // the subtitle switch lives in YouTube's player
  if (!ytReady) return;
  if (subs !== "off" && !hasWords(activeVid)) {
    call("loadModule", "captions");         // onApiChange calls this again once YouTube knows which languages the video has
    const all = call("getOption", "captions", "tracklist"), t = Array.isArray(all) && all.find(x => /^en/.test(x.languageCode));
    if (t) call("setOption", "captions", "track", { languageCode: t.languageCode });
  }
  else { call("setOption", "captions", "track", {}); call("unloadModule", "captions"); }
}
function setSubs(mode, quiet) {
  subs = mode; store.set("subs", mode); applySubs(); repaintWords();
  document.querySelectorAll("[data-act=subs]").forEach(b => b.setAttribute("aria-pressed", String(mode !== "off")));
  if (!quiet) toast({ words: hasSubs(activeVid) ? "Word-by-word subtitles" : "Word by word, with YouTube’s subtitles where the video has them", yt: "YouTube’s English subtitles, where the video has them", off: "Subtitles off" }[mode]);
}
function nextSubs() {            // word by word is only offered where it exists
  if (hasSubs(activeVid)) return setSubs(SUBS_MODES[(SUBS_MODES.indexOf(subs) + 1) % 3]);
  if (subs === "off" && SUBS && !KEY && SUBS.at.has(activeVid?.id)) { setSubs("words", true); return unlockSheet(); }
  setSubs(SUBS_MODES[(SUBS_MODES.indexOf(subs) + 1) % 3]);
}
function remember(v) {
  if (watched < 5 && !played) return;       // the count restarts when a video ends, so a finished one is kept too
  positions.set(v.id, progress);
  const old = hist.find(x => x[0] === v.id), done = played > 0 || (old && old[3]) || (v.dur > 0 && progress > v.dur * .8) ? 1 : 0;
  hist = [[v.id, Date.now(), Math.floor(progress), done], ...hist.filter(x => x[0] !== v.id)].slice(0, 2000);
  store.set("history", hist);
}
addEventListener("pagehide", () => activeVid && remember(activeVid));

const isCurrent = () => {        // ignore late events that belong to the previous video
  const u = call("getVideoUrl"), m = u && /[?&]v=([\w-]{11})/.exec(u);
  return !m || !activeVid || m[1] === activeVid.id;
};
function onState(s) {
  if (!activeVid || !isCurrent()) return;
  if (s === 1) {
    if (!want || suspended) return call("pauseVideo");
    if (!live) applySubs();
    live = true; errorRun = 0; playerEl.classList.add("live"); $("#paused").hidden = true;
    if (call("getPlaybackRate") !== rate && !fast) call("setPlaybackRate", rate);
    paintSound();
  } else if (s === 2 && want && !suspended && !document.hidden) {
    const now = performance.now();
    if (now - unmuteAt < 1500) help(`Tap the video once more for sound.`);    // iOS wants the tap inside YouTube's frame
    else if (now - cmdAt > 1500 && live) { want = false; $("#paused").hidden = false; }
  } else if (s === 0 && live) {
    positions.set(activeVid.id, 0); progress = 0; watched = 0; played++;
    if (autoNext && played >= plays && !document.querySelector("dialog[open]")) step(1);
    else { cmdAt = progressAt = performance.now(); call("seekTo", 0, true); call("playVideo"); }
  }
}
function onError(code) {
  if (!activeVid || !want) return;
  const v = activeVid; live = false; playerEl.classList.remove("live");
  const why = code === 100 ? "This video is no longer on YouTube." : code === 101 || code === 150 ? "This video can’t be played outside YouTube." : "YouTube couldn’t play this video.";
  help(++errorRun > 4 ? `YouTube keeps refusing videos on this connection. Try another network or turn off your VPN.` : why, true); progressAt = Infinity;
  if (errorRun <= 4 && (code === 100 || code === 101 || code === 150)) errTimer = setTimeout(() => { if (activeVid === v && !suspended) step(1); }, 2600);
}
/* If playback stalls, YouTube may be showing something that needs a click (an ad's Skip button,
   a consent or sign-in check). Hand the frame over until the video moves again. */
function help(msg, link) {
  const b = $("#help"); b.replaceChildren(h("span", {}, msg));
  if (link && activeVid) b.append(h("a", { href: outLink(activeVid), target: "_blank", rel: "noopener" }, "Watch on YouTube"));
  b.hidden = false; $("#soundpill").hidden = true;
  if (yt && !link) playerEl.classList.add("open");
}
function unhelp() { playerEl.classList.remove("open"); $("#help").hidden = true; paintSound(); }

function toggle() {
  if (!activeVid) return;
  cmdAt = progressAt = performance.now();
  want = !want; $("#paused").hidden = want;
  call(want ? "playVideo" : "pauseVideo");
}
function setMuted(m) {
  muted = m; soundChosen = true;
  if (m) call("mute"); else { unmuteAt = performance.now(); call("unMute"); if ((call("getVolume") ?? 100) < 5) call("setVolume", 100); if (want) call("playVideo"); }
  paintSound();
}
function paintSound() {
  $("#soundpill").hidden = !muted || soundChosen || !activeVid || !$("#help").hidden;
  const b = $("#mutebtn"); setIcon(b, muted ? "muted" : "sound"); b.setAttribute("aria-label", muted ? "Turn sound on" : "Mute");
}
function seekTo(t) {
  if (!activeVid) return;
  const d = call("getDuration") || activeVid.dur; if (!d) return;
  progress = clamp(t, 0, d - 1); progressAt = performance.now(); positions.set(activeVid.id, progress);
  call("seekTo", progress, true); paintTime(progress, d); wake();
}
function paintTime(t, d) {
  const s = $("#seek"), f = d ? clamp(t / d, 0, 1) : 0;
  if (!drag) s.value = Math.round(f * 1000);
  s.style.setProperty("--p", (drag ? s.value / 10 : f * 100) + "%");
  const text = `${fmtTime(drag ? s.value / 1000 * d : t)} / ${fmtTime(d)}`;
  $("#time").textContent = text; s.setAttribute("aria-valuetext", text);
}
let tickAt = performance.now(), adT = 0, adAt = -1e9;
setInterval(() => {
  const now = performance.now(), dt = (now - tickAt) / 1000; tickAt = now;
  if (!activeVid || !ytReady || suspended) return;
  const t = call("getCurrentTime"), d = call("getDuration") || activeVid.dur;
  // during an ad YouTube reports "not started" while its clock runs: hand the frame over so Skip works, and keep the ad's time out of yours
  const idle = call("getPlayerState") === -1;
  if (idle && t > adT) adAt = now;
  adT = t;
  if (idle && now - adAt < 1500) {
    if (want && !playerEl.classList.contains("open")) help("YouTube ad. Tap Skip when it appears.");
    progressAt = now; return;
  }
  if (live && !idle && isCurrent() && typeof t === "number") {
    if (t > progress + .05 || t < progress - 1) {
      if (call("getPlayerState") === 1) { watched += Math.min(dt, 1); if (playerEl.classList.contains("open")) { unhelp(); window.focus(); } }
      progress = t; progressAt = now;
    }
    paintTime(progress, d); paintWords(t);
  }
  if (want && !document.hidden && now - progressAt > 6000 && $("#help").hidden && !drag) help(`Waiting on YouTube. If it shows a button or an ad, tap it.`);
}, 150);
document.addEventListener("visibilitychange", () => {
  progressAt = performance.now();
  if (document.hidden) { if (activeVid) remember(activeVid); }
  else if (want && !suspended) { cmdAt = performance.now(); call("playVideo"); }
});
const seek = $("#seek");
seek.addEventListener("input", () => { drag = true; $("#scrub").classList.add("drag"); paintTime(progress, call("getDuration") || (activeVid ? activeVid.dur : 0)); });
const drop = () => { if (!drag) return; drag = false; $("#scrub").classList.remove("drag"); seekTo(seek.value / 1000 * (call("getDuration") || activeVid.dur)); seek.blur(); };
seek.addEventListener("change", drop);
seek.addEventListener("pointercancel", () => { drag = false; $("#scrub").classList.remove("drag"); });

// ---------- gestures: tap = pause, double tap = like, hold = 2x ----------
let tapTimer, holdTimer, fast = false, swallow = false, downAt = null;
function endFast() { clearTimeout(holdTimer); if (fast) { fast = false; $("#fast").hidden = true; call("setPlaybackRate", rate); } }
const onControl = t => t.closest("button,a,input,.blurb,.endcard,#help,#top,#scrub");
feedEl.addEventListener("pointerdown", e => {
  swallow = false; downAt = [e.clientX, e.clientY]; clearTimeout(holdTimer);
  if (e.button || onControl(e.target) || !activeVid) return;
  holdTimer = setTimeout(() => { if (want && live) { fast = swallow = true; $("#fast").hidden = false; call("setPlaybackRate", 2); } }, 450);
});
feedEl.addEventListener("pointermove", e => { if (downAt && !fast && Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 10) clearTimeout(holdTimer); });
for (const t of ["pointerup", "pointercancel", "pointerleave"]) feedEl.addEventListener(t, endFast);
feedEl.addEventListener("scroll", () => clearTimeout(holdTimer), { passive: true });
feedEl.addEventListener("contextmenu", e => { if (!onControl(e.target)) e.preventDefault(); });
feedEl.addEventListener("click", e => {
  if (onControl(e.target) || !activeVid) return;
  if (swallow) { swallow = false; return; }
  if (tapTimer) {
    clearTimeout(tapTimer); tapTimer = null;
    if (!likes.has(activeVid.id)) setMark("like");
    const b = h("div", { class: "burst" }, icon("heart")); b.style.left = e.clientX + "px"; b.style.top = e.clientY + "px";
    document.body.append(b); setTimeout(() => b.remove(), 800);
    return;
  }
  if (muted && !soundChosen && want) { setMuted(false); tapTimer = setTimeout(() => { tapTimer = null; }, 260); return; }
  tapTimer = setTimeout(() => { tapTimer = null; toggle(); }, 260);
});

// ---------- actions ----------
function setMark(kind, v = activeVid) {
  if (!v) return;
  const on = kind === "like" ? toggleIn(likes, v.id, "likes") : toggleIn(saves, v.id, "saves");
  const b = slides[feed.active]?.querySelector(`[data-act=${kind}]`); if (b) b.setAttribute("aria-pressed", String(on));
  if (on) learn(v.c, 1.15);
  if (kind === "save") toast(on ? "Saved to your library" : "Removed from your library");
}
function toggleFollow(c) {
  const on = toggleIn(follows, c.name, "follows");
  delete feeds.following;
  slides.forEach((s, k) => { const b = s.querySelector(".follow"); if (b && feed.items[k]?.c === c) b.replaceWith(followBtn(c)); });
  toast(on ? `Following ${c.name}` : `Unfollowed ${c.name}`); paintNavChans();
  return on;
}
async function share(v) {
  const url = location.origin + location.pathname + "#/v/" + v.id;
  if (navigator.share && matchMedia("(pointer:coarse)").matches) { try { await navigator.share({ title: v.title, url }); return; } catch (e) { if (e.name === "AbortError") return; } }
  try { await navigator.clipboard.writeText(url); toast("Link copied"); } catch { prompt("Copy this link:", url); }
}
let idleTimer;
function wake() { document.body.classList.remove("idle"); clearTimeout(idleTimer); if (document.body.classList.contains("theater")) idleTimer = setTimeout(() => document.body.classList.add("idle"), 2600); }
addEventListener("pointermove", wake); addEventListener("pointerdown", wake);
async function theater(on = !document.body.classList.contains("theater")) {
  if (on === document.body.classList.contains("theater") || (on && !activeVid)) return;
  document.body.classList.toggle("theater", on); layout(); wake();
  try {
    if (on) { await document.documentElement.requestFullscreen({ navigationUI: "hide" }); await screen.orientation.lock("landscape"); }
    else if (document.fullscreenElement) await document.exitFullscreen();
  } catch {}
}
document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) theater(false); });
const levelName = l => Number.isInteger(l) ? CEFR[l] : `${CEFR[Math.floor(l)]}–${CEFR[Math.ceil(l)]}`;
function setLevel(l) { level = l; store.set("level", l); }
function nudge(v, d) {           // "Too easy" and "Too hard" move your level and refresh what comes next
  const from = level || (v.lo + v.hi) / 2;
  const to = clamp(Math.round((from + d * (level ? .5 : 1)) * 2) / 2, MIN, 6);
  const same = level === to; setLevel(to); paintDot();
  if (GENS[feed.kind] || feed.mix) refreshUpcoming(); else rebuildFeeds();
  toast(same ? `You’re already at the ${d > 0 ? "highest" : "lowest"} level, ${levelName(to)}` : `${d > 0 ? "Moving up" : "Easing off"}: now showing about ${levelName(to)}`);
  step(1);
}
function surprise() {
  rebuildFeeds();
  if (route().name === "foryou") render(); else location.hash = "#/";
}
document.addEventListener("click", e => {
  const b = e.target.closest("[data-act]"); if (!b) return;
  const v = activeVid;
  switch (b.dataset.act) {
    case "like": case "save": setMark(b.dataset.act); break;
    case "share": if (v) share(v); break;
    case "more": if (v) moreSheet(v); break;
    case "follow": if (v) toggleFollow(v.c); break;
    case "theater": theater(); break;
    case "mute": setMuted(!muted); break;
    case "next": step(1); break;
    case "prev": step(-1); break;
    case "filters": filterSheet(); break;
    case "surprise": surprise(); break;
    case "back": navs ? history.back() : location.hash = "#/"; break;
    case "subs": nextSubs(); break;
    case "word": if (b.word) wordSheet(b.word); break;
    case "again": seekTo(progress - 5); break;
    case "easy": if (v) nudge(v, 1); break;
    case "hard": if (v) nudge(v, -1); break;
  }
});

// ---------- sheets ----------
const sheet = $("#sheet");
sheet.addEventListener("click", e => { if (e.target === sheet) sheet.close(); });
sheet.addEventListener("close", () => { sheet.replaceChildren(); feedEl.focus({ preventScroll: true }); });
function openSheet(title, ...body) {
  sheet.replaceChildren(h("header", {}, h("h2", {}, title), h("button", { type: "button", class: "ico", "aria-label": "Close", onclick: () => sheet.close() }, icon("close"))), ...body.flat().filter(Boolean));
  if (!sheet.open) sheet.showModal();
}
const chip = (label, on, fn, extra) => h("button", { type: "button", class: "chip", "aria-pressed": String(on), onclick: fn }, extra, label);
function filterSheet() {
  const set = (k, x) => { filt[k] = x; if (k === "kind" && x !== "any" && x !== "lesson") filt.focus = "any"; if (k === "focus" && x !== "any") { filt.kind = "lesson"; filt.topic = "any"; } if (k === "topic" && x !== "any") { filt.kind = "popular"; filt.focus = "any"; } if (k === "kind" && x !== "any" && x !== "popular") filt.topic = "any"; applyFilters(); filterSheet(); };
  openSheet("Choose what you see",
    h("h3", {}, "Your level" + (level && !Number.isInteger(level) ? `: ${levelName(level)}` : "")),
    h("div", { class: "chips" }, [0, 2, 3, 4, 5, 6].map(l => chip(l ? CEFR[l] : "All levels", level === l, () => { setLevel(l); applyFilters(); filterSheet(); }))),
    h("p", { class: "hint" }, "How hard the English is to follow, not how hard the sound is to make."),
    Object.entries(FILTERS).filter(([k]) => (k !== "sub" || SUBS) && (k !== "focus" || filt.kind === "any" || filt.kind === "lesson") && (k !== "topic" || filt.kind === "any" || filt.kind === "popular")).flatMap(([k, [title, opts]]) => [h("h3", {}, title), h("div", { class: "chips" }, Object.entries(opts).map(([x, [label]]) => chip(label, filt[k] === x, () => set(k, x))))]),
    taste.size ? h("button", { type: "button", class: "opt", onclick: () => { const wipe = () => { taste.clear(); store.set("taste", {}); }; wipe(); applyFilters(); wipe(); filterSheet(); toast("Forgotten. Every channel starts equal again"); } }, "Forget what the feed learned from my skips") : null,
    hiddenCh.size ? h("button", { type: "button", class: "opt", onclick: () => { hiddenCh.clear(); store.set("hidden", []); applyFilters(); filterSheet(); toast("All channels are back in your feed"); } }, `Bring back ${plural(hiddenCh.size, "hidden channel")}`) : null,
    h("p", { class: "row end" }, filtered() ? h("button", { type: "button", class: "cta ghost", onclick: () => { setLevel(0); for (const k in filt) filt[k] = "any"; applyFilters(); filterSheet(); } }, "Clear all") : null, h("button", { type: "button", class: "cta", onclick: () => sheet.close() }, "Done")));
}
function applyFilters() {
  store.set("filter", filt); paintDot(); rebuildFeeds();
  const r = route().name;
  if (GENS[r]) render(); else if (r !== "explore") location.hash = "#/";
}
function paintDot() { $("#fdot").hidden = !filtered(); }
const looks = (k, names, again) => h("div", { class: "chips" }, Object.entries(names).map(([x, label]) => chip(label, look[k] === x, () => { look[k] = x; store.set(k, x); repaintWords(); again(); })));
function moreSheet(v) {
  const again = () => moreSheet(v);
  openSheet(v.title,
    h("h3", {}, "Pronunciation shown on"), looks("say", { all: "Every word", hard: "Harder words", none: "No words" }, again),
    h("h3", {}, "Compare with another accent"), looks("cmp", { odd: "Where it stands out", all: "Wherever it differs", none: "Never" }, again),
    look.cmp === "none" ? null : h("h3", {}, "Which accent"), look.cmp === "none" ? null : looks("ref", { auto: "Automatic", US: "American", UK: "British", CA: "Canadian" }, again),
    h("h3", {}, "Speed"),
    h("div", { class: "chips" }, RATES.map(r => chip(r === 1 ? "Normal" : r + "×", rate === r, () => { rate = r; store.set("rate", r); call("setPlaybackRate", r); again(); }))),
    h("h3", {}, "Play each video"),
    h("div", { class: "chips" }, [[1, "Once"], [2, "Twice"], [3, "3 times"]].map(([n, label]) => chip(label, plays === n, () => { plays = n; store.set("plays", n); again(); }))),
    h("button", { type: "button", class: "opt", role: "switch", "aria-checked": String(autoNext), onclick: () => { autoNext = !autoNext; store.set("autoNext", autoNext); again(); } }, "Then go to the next video", h("em", {}, autoNext ? "On" : "Off")),
    h("button", { type: "button", class: "opt", onclick: () => { sheet.close(); setMark("save", v); } }, saves.has(v.id) ? "Remove from library" : "Save to library"),
    h("button", { type: "button", class: "opt", onclick: () => { sheet.close(); share(v); } }, "Share"),
    h("a", { class: "opt", href: outLink(v, progress), target: "_blank", rel: "noopener", onclick: () => { sheet.close(); if (want) toggle(); } }, "Open on YouTube"),
    h("a", { class: "opt", href: "#/c/" + v.c.i, onclick: () => sheet.close() }, `Go to ${v.c.name}`),
    h("button", { type: "button", class: "opt", onclick: () => {
      hiddenCh.add(v.c.name); store.set("hidden", [...hiddenCh]); sheet.close();
      if (GENS[feed.kind] || feed.mix) refreshUpcoming(); else rebuildFeeds();
      toast(`${v.c.name} is hidden from your feed`); step(1);
    } }, `Hide ${v.c.name} from my feed`));
}
function refreshUpcoming() {     // rebuild what comes after the current video
  const k = feed.active; feed.items.slice(k + 1).forEach(v => v && seen.delete(v.id));
  feed.items.length = k + 1; feed.done = false;
  slides.splice(k + 1).forEach(s => s.remove());
  feed.gen = (GENS[feed.kind] || GENS.foryou)();
  for (const k in GENS) if (feeds[k] !== feed) delete feeds[k];
  extend(); for (let j = k + 1; j <= k + 2 && j < slides.length; j++) { fillSlide(j); slides[j].inert = true; }
}

// ---------- pages ----------
const page = $("#page"), chanSort = new Map();
let restoreCount = 0, shownCount = 0;   // how much of a grid was open, so Back returns to the same spot
let pageCleanup = null, pendingList = null;
function chanRow(c) {
  return h("a", { class: "chan", href: "#/c/" + c.i }, disc(c), h("span", {}, h("b", {}, c.name), h("small", {}, [ACC[c.accent].tag, levelText(...c.lv), c.topic].filter(Boolean).join(" · "))));
}
function grid(list, label) {     // thumbnails, 48 at a time; tapping one opens the whole list as a feed
  const g = h("div", { class: "grid" }), more = h("div"), wrap = h("div", {}, g, more); let at = 0;
  const add = () => {
    list.slice(at, at + 48).forEach((v, j) => { const n = at + j; g.append(h("a", { class: "vid", href: "#/v/" + v.id, onclick: () => { pendingList = { list, at: n, label }; } },
      h("span", { class: "th" }, h("img", { src: thumb(v.id), alt: "", loading: "lazy", decoding: "async" }), badge(v.c, v.lo, v.hi), v.dur ? h("span", { class: "len" }, fmtTime(v.dur)) : null),
      h("span", { class: "ti" }, v.title), h("span", { class: "su" }, [v.c.name, viewsText(v)].filter(Boolean).join(" · ")))); });
    at += 48; shownCount = at; if (at >= list.length) io.disconnect();
  };
  const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) add(); }, { root: page, rootMargin: "900px" });
  do add(); while (at < restoreCount && at < list.length);
  if (at < list.length) io.observe(more);
  wrap.stop = () => io.disconnect();
  return wrap;
}
const backBtn = () => h("button", { type: "button", class: "ico", "data-act": "back", "aria-label": "Back" }, icon("back"));
function pageExplore(q) {
  const input = h("input", { type: "search", placeholder: `Search ${V.length.toLocaleString("en-US")} videos`, "aria-label": "Search videos and channels", value: q, enterkeyhint: "search", autocomplete: "off" });
  const out = h("div"); let g, t;
  const draw = () => {
    if (g) { g.stop(); g = null; }
    const s = input.value.trim(), words = fold(s).split(/\s+/).filter(Boolean);
    history.replaceState(null, "", s ? "#/search?q=" + encodeURIComponent(s) : "#/explore"); if (shownHash != null) shownHash = location.hash;
    if (!words.length) return out.replaceChildren(...GROUPS.map(([title, is]) => { const cs = CH.filter(is); return cs.length ? h("section", {}, h("h2", { class: "sec" }, title, h("small", {}, plural(cs.length, "channel"))), h("div", { class: "chans" }, cs.map(chanRow))) : ""; }));
    const has = x => words.every(w => x.includes(w));
    const cs = CH.filter(c => has(fold([c.name, c.topic, ACC[c.accent].name, ACC[c.accent].tag].join(" ")))), vs = V.filter(v => has(v.key)).sort((a, b) => b.views - a.views);
    if (!cs.length && !vs.length) return out.replaceChildren(h("p", { class: "none" }, `Nothing matches “${s}”. Try fewer or shorter words.`));
    if (vs.length) g = grid(vs, `“${s}”`);
    out.replaceChildren(...[cs.length && h("h2", { class: "sec" }, "Channels"), cs.length && h("div", { class: "chans" }, cs.map(chanRow)), vs.length && h("h2", { class: "sec" }, "Videos", h("small", {}, vs.length.toLocaleString("en-US"))), g].filter(Boolean));
  };
  input.addEventListener("input", () => { clearTimeout(t); t = setTimeout(draw, 140); });
  input.addEventListener("keydown", e => { if (e.key === "Enter") input.blur(); });
  draw();
  pageCleanup = () => { clearTimeout(t); if (g) g.stop(); };
  return [h("div", { class: "bar" }, input), out];
}
function pageChannel(c) {
  const sorts = { "Most viewed": (a, b) => b.views - a.views, "Shortest": (a, b) => (a.dur || 1e9) - (b.dur || 1e9), "Longest": (a, b) => b.dur - a.dur };
  let by = chanSort.get(c.i) || "Most viewed", g; const tools = h("div", { class: "chips" }), out = h("div");
  const list = () => c.vids.slice().sort(sorts[by]);
  const draw = () => {
    if (g) g.stop();
    tools.replaceChildren(...Object.keys(sorts).map(k => chip(k, by === k, () => { by = k; chanSort.set(c.i, k); draw(); })));
    g = grid(list(), c.name); out.replaceChildren(g);
  };
  const fol = h("button", { type: "button", class: "cta", onclick: () => { toggleFollow(c); lab(); } }), hid = h("button", { type: "button", class: "cta ghost", onclick: () => { toggleIn(hiddenCh, c.name, "hidden"); rebuildFeeds(); lab(); } });
  const lab = () => { const on = follows.has(c.name); fol.textContent = on ? "Following" : "Follow"; fol.className = on ? "cta ghost" : "cta"; fol.setAttribute("aria-pressed", String(on)); hid.textContent = hiddenCh.has(c.name) ? "Show in my feed" : "Hide from my feed"; };
  lab(); draw(); pageCleanup = () => g.stop();
  return [h("div", { class: "bar" }, backBtn()),
    h("div", { class: "prof" }, disc(c), h("h1", {}, c.name), h("p", {}, badge(c, ...c.lv), " " + [ACC[c.accent].name, KIND[c.kind], c.topic, plural(c.vids.length, "video")].filter(Boolean).join(" · ")),
      c.blurb ? h("p", { class: "about" }, c.blurb) : null,
      h("div", { class: "row" }, fol, h("button", { type: "button", class: "cta ghost", onclick: () => { if (!c.vids.length) return; pendingList = { list: shuffled(c.vids), at: 0, label: c.name }; location.hash = "#/v/" + pendingList.list[0].id; } }, "Shuffle"), hid, c.url ? h("a", { class: "cta ghost", href: c.url, target: "_blank", rel: "noopener" }, "YouTube") : null)),
    tools, out];
}
let libTab = "Saved";
function pageLibrary() {
  const src = { Saved: [() => [...saves].reverse(), "Tap Save on a video and it will wait for you here."], Liked: [() => [...likes].reverse(), "Double-tap a video to like it. Your likes collect here."], History: [() => hist.map(x => x[0]), "Videos you watch show up here."] };
  const tabs = h("div", { class: "chips" }), out = h("div"); let g;
  const draw = () => {
    if (g) { g.stop(); g = null; }
    const ids = src[libTab][0](), vs = ids.map(id => byId.get(id)).filter(Boolean), gone = libTab === "History" ? [] : ids.filter(id => !byId.has(id));
    tabs.replaceChildren(...Object.keys(src).map(k => chip(k, libTab === k, () => { libTab = k; draw(); })), libTab === "History" && vs.length ? h("button", { type: "button", class: "chip", onclick: () => { hist = []; positions.clear(); watched = 0; store.set("history", []); draw(); } }, "Clear history") : "");
    if (vs.length) g = grid(vs, libTab);
    // A refresh can drop a video from the feed. What you saved still gets a link.
    const left = gone.length ? h("p", { class: "hint" }, `${plural(gone.length, "video")} here left the feed. Open on YouTube, if still there: `, ...gone.flatMap((id, i) => [i ? ", " : "", h("a", { href: "https://www.youtube.com/watch?v=" + id, target: "_blank", rel: "noopener" }, "video " + (i + 1))])) : "";
    out.replaceChildren(g || (left ? "" : h("p", { class: "none" }, src[libTab][1])), left);
  };
  draw(); pageCleanup = () => g && g.stop();
  const fs = CH.filter(c => follows.has(c.name));
  return [h("div", { class: "bar" }, h("h1", {}, "Library"), h("a", { class: "aboutlink", href: "#/about" }, "About EnglishTok")), tabs, out, ...(SUBS ? [h("h2", { class: "sec" }, "Word-by-word subtitles", h("small", {}, KEY ? plural(SUBS.at.size, "video") : "")), h("p", { class: "hint" }, KEY ? "This device is unlocked. Subs on any video switches between word by word, YouTube’s English subtitles and none." : "They are locked. Paste your ThaiTok or FrenchTok unlock link once to turn them on here."), KEY ? null : h("p", { class: "row start" }, h("button", { type: "button", class: "cta ghost", onclick: unlockSheet }, "Paste unlock link"))].filter(Boolean) : []), ...(fs.length ? [h("h2", { class: "sec" }, "Following"), h("div", { class: "chans" }, fs.map(chanRow))] : [])];
}
function pageAbout() {
  const a = (t, href) => h("a", { href, target: "_blank", rel: "noopener" }, t);
  const keys = [["↓  J  N", "Next video"], ["↑  K  P", "Previous video"], ["Space", "Pause or play"], ["←  →", "Back or forward 10 seconds"], ["0 – 9", "Jump to 0%–90%"], ["M", "Mute"], ["L", "Like"], ["S", "Save"], ["F or T", "Full screen"], ["R", "Fresh feed"], ["C", "Subtitles"], ["/", "Search"]];
  return [h("div", { class: "bar" }, h("h1", {}, "About")), h("div", { class: "prose" },
    h("p", {}, `EnglishTok is a feed of English videos in three accents: American, British and Canadian. It holds ${plural(V.length, "video")} from ${plural(CH.length, "source")} chosen by hand on YouTube. ${V.filter(v => v.c.kind === "popular").length.toLocaleString("en-US")} of them are among the most watched videos on YouTube. The others are pronunciation lessons and real speech, that is, native speakers talking about something else. New videos are only added on science, engineering, math, the highest-paid actors and actresses, and the most successful podcasts.`),
    h("p", {}, "About half the feed is most watched videos. Use the filter button to see only those, to stay with one accent, or to work on one thing, such as vowels or linking."),
    h("h2", { class: "sec" }, "Word by word"),
    h("p", {}, "The big line is how each word sounds in the accent of the video, with the word itself above it. Below, in blue, is how another accent says it, where that stands out: American and British “schedule”, or Canadian “about”. Tap a word to see all three accents and hear them. Under More you can choose which words show this and which accent to compare with."),
    h("p", {}, "Small words change inside a sentence, so “to” shows as /tə/ before a word and “the” as /ði/ before a vowel. “Read” and “record” follow the sentence too."),
    h("p", {}, "This is how a word is normally said in that accent. It is not a transcript of what this speaker did, and speakers differ, above all from regions with a strong accent of their own. A program picks the sounds, so some will be wrong, mostly in names, and automatic subtitles mishear some words."),
    h("h2", { class: "sec" }, "Signs"),
    h("dl", { class: "keys" }, [["ˈ", "The next syllable is the stressed one"], ["ɾ", "A quick tap: American and Canadian “water”, “ready”"], ["ʔ", "A catch in the throat: “button”"], ["ʌʊ  ʌɪ", "The raised Canadian vowels in “about” and “write”"], ["ɒ", "British “cot”. In Canada “cot” and “caught” share it"], ["ː", "A long vowel, marked for British only"], ["ɚ  ɝ", "A vowel with r in it: American “better”, “bird”"]].flatMap(([k, t]) => [h("dt", {}, h("kbd", {}, k)), h("dd", {}, t)])),
    h("h2", { class: "sec" }, "Subtitles"),
    h("p", {}, "Titles are word by word on every video. What is said is word by word where subtitles have been prepared, and there each word lights up as it is spoken. That text is locked: it loads only on devices that have opened your unlock link. Elsewhere, YouTube’s own subtitles show if the video has them."),
    h("p", {}, "Pronunciations come from the ", a("CMU Pronouncing Dictionary", "https://github.com/cmusphinx/cmudict"), ", ", a("Britfone", "https://github.com/JoseLlarena/Britfone"), " and ", a("eSpeak NG", "https://github.com/espeak-ng/espeak-ng"), ", with common words written by hand. Canadian ones are worked out from the American. How common a word is comes from ", a("FrequencyWords", "https://github.com/hermitdave/FrequencyWords"), " (", a("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"), ")."),
    h("h2", { class: "sec" }, "How videos are chosen"),
    h("p", {}, "YouTube publishes no list of its most watched videos. These come from the most popular videos of large channels where English is spoken. How many views it takes depends on the topic: most often 5 million for science, 3 million for engineering and 1 million for math, and less for smaller channels with careful videos. The actors are the 20 highest-paid of 2025 and the podcasts the highest-paid of 2026, both as listed by Forbes. A few more podcasts are among the 50 most listened-to in the US, says Edison Research. Others are there because their episodes are watched the most on YouTube. Each podcast adds its most watched full-length episodes, up to 300. Podcasts about daily politics or news are left out. Each channel has a limit, so that a few do not fill the feed. Music, children’s songs, news, Shorts and videos over an hour, except podcasts, are left out. That is judged by title, so a few may slip through."),
    h("p", {}, "In the lessons and real speech, each channel keeps only its strongest videos, judged against its own others and not against bigger channels. From general English teachers only the videos titled as pronunciation are kept. Livestreams, exam cramming, later parts and grim stories are filtered out by title, so a few may slip through. Levels are estimates."),
    h("p", {}, "The feed then learns from you. Channels you skip come up less, channels you finish, like or save come up more, and a video you have finished stays away for 60 days. You can make it forget this under the filter button."),
    h("h2", { class: "sec" }, "On the video"),
    h("ul", {}, h("li", {}, "Swipe up or down to change video"), h("li", {}, "Tap to pause, double-tap to like"), h("li", {}, "Press and hold to play at 2×"), h("li", {}, "Drag the line at the bottom to move through the video")),
    h("h2", { class: "sec" }, "Keyboard"),
    h("dl", { class: "keys" }, keys.flatMap(([k, t]) => [h("dt", {}, h("kbd", {}, k)), h("dd", {}, t)])),
    h("h2", { class: "sec" }, "Your data"),
    h("p", {}, "Likes, saves, follows and history stay in this browser. So does what the feed learns about your taste. There is no account and no tracking by this site. Videos play in YouTube’s own player."))];
}

// ---------- routes ----------
function route() {
  const x = location.hash.replace(/^#\/?/, ""), [p, qs] = x.split("?"), [name, arg] = p.split("/");
  if (name === "c" && CH[+arg]) return { name: "channel", c: CH[+arg] };
  if (name === "v" && byId.has(arg)) return { name: "video", v: byId.get(arg) };
  if (name === "search" || name === "explore") return { name: "explore", q: new URLSearchParams(qs || "").get("q") || "" };
  if (["following", "library", "about"].includes(name)) return { name };
  return { name: "foryou" };
}
const pageScroll = new Map(); let shownHash = null;
function render() {
  const r = route(), pages = { explore: () => pageExplore(r.q), channel: () => pageChannel(r.c), library: pageLibrary, about: pageAbout };
  if (sheet.open && !GENS[r.name]) sheet.close();
  if (!page.hidden && shownHash != null) pageScroll.set(shownHash, [page.scrollTop, shownCount]);
  if (pageCleanup) { pageCleanup(); pageCleanup = null; }
  const build = pages[r.name];
  document.body.classList.toggle("paging", !!build);
  if (build) {
    theater(false); suspend(true);
    const [top, count] = pageScroll.get(location.hash) || [0, 0];
    restoreCount = count; shownCount = 0;
    page.replaceChildren(h("div", { class: "wrap" }, ...build())); restoreCount = 0; page.hidden = false; $("#stage").inert = true;
    shownHash = location.hash; page.scrollTop = top; page.focus({ preventScroll: true });
    document.title = (r.c ? r.c.name : { explore: "Explore", library: "Library", about: "About" }[r.name]) + " · EnglishTok";
  } else {
    page.hidden = true; page.replaceChildren(); $("#stage").inert = false; shownHash = null;
    if (r.name === "foryou" && location.hash.startsWith("#/v/")) toast("That video isn’t in this feed any more");
    let f;
    if (r.name === "video") {
      const p = pendingList; pendingList = null;
      if (p && p.list[p.at] === r.v) {
        const from = Math.max(0, p.at - 30);
        f = makeFeed("list", listGen(p.list.slice(p.at + 1)), { label: p.label, vid: r.v.id, items: p.list.slice(from, p.at + 1), active: p.at - from });
        feeds.list = f;
      } else if (feeds.list && feeds.list.vid === r.v.id) f = feeds.list;
      else { seen.add(r.v.id); f = feeds.list = makeFeed("list", weightedGen(() => true), { label: "Shared video", mix: true, vid: r.v.id, items: [r.v] }); }
    } else f = baseFeed(r.name);
    suspended = false;
    if (f === feed && slides.length) { syncTabs(); layout(); resume(); } else showFeed(f);
    if (!sheet.open) feedEl.focus({ preventScroll: true });
  }
  syncNav(r);
}
function suspend() { if (suspended) return; clearTimeout(loadTimer); clearTimeout(errTimer); suspended = true; if (activeVid) remember(activeVid); cmdAt = performance.now(); endFast(); call("pauseVideo"); }
function resume() {
  const v = activeVid; if (!v) return;
  document.title = `${v.title} · EnglishTok`; progressAt = cmdAt = performance.now();
  if (live) { if (want) call("playVideo"); } else enterVideo(v, 0);
}
function syncTabs() {
  const list = feed.kind === "list"; $("#tabs").hidden = list; $("#listhead").hidden = !list; $("#listname").textContent = feed.label || "";
  document.querySelectorAll("[data-tab]").forEach(a => a.dataset.tab === feed.kind ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  $("#top [data-act=filters]").hidden = list;
}
function syncNav(r) {
  document.querySelectorAll("#nav [data-nav]").forEach(a => a.dataset.nav === r.name || (a.dataset.nav === "foryou" && document.body.dataset.layout !== "wide" && r.name === "following") ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
}
function paintNavChans() {
  const mine = CH.filter(c => follows.has(c.name)), list = mine.length ? mine : Object.keys(ACC).flatMap(a => CH.filter(c => c.tier === "S" && c.accent === a && c.kind === "popular").concat(CH.filter(c => c.tier === "S" && c.accent === a && c.kind === "lesson")).slice(0, 4));
  $("#navchans").replaceChildren(h("p", {}, mine.length ? "Following" : "Good places to start"), ...list.map(c => h("a", { href: "#/c/" + c.i }, disc(c), h("span", {}, c.name))));
}
let navs = 0;                    // steps taken inside the site, so Back never leaves it
addEventListener("hashchange", async e => {
  if (/^#\/unlock\//.test(location.hash)) { const code = codeIn(location.hash); history.replaceState(null, "", "#/"); await useCode(code); }
  navs++; render();
});
// tapping For You while already there gives a fresh feed
$("#nav").addEventListener("click", e => { if (e.target.closest("[data-nav=foryou]") && V.length && route().name === "foryou") { e.preventDefault(); surprise(); } });

// ---------- keyboard ----------
addEventListener("keydown", e => {
  if (e.ctrlKey || e.metaKey || e.altKey || !V.length || sheet.open) return;
  const typing = e.target.matches("input:not([type=range]),textarea"), k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if (typing) return;
  if (k === "/") { e.preventDefault(); if (route().name !== "explore") { location.hash = "#/explore"; setTimeout(() => $("#page input")?.focus(), 60); } else $("#page input")?.focus(); return; }
  if (!page.hidden) { if (k === "Escape") navs ? history.back() : location.hash = "#/"; return; }
  if ((k === " " || k === "Enter") && e.target.closest("button,a")) return;
  const d = call("getDuration") || (activeVid ? activeVid.dur : 0);
  const run = { ArrowDown: () => step(1), j: () => step(1), n: () => step(1), PageDown: () => step(1), ArrowUp: () => step(-1), k: () => step(-1), p: () => step(-1), PageUp: () => step(-1),
    " ": toggle, ArrowLeft: () => seekTo(progress - 10), ArrowRight: () => seekTo(progress + 10), m: () => setMuted(!muted), l: () => setMark("like"), c: nextSubs, s: () => setMark("save"),
    f: () => theater(), t: () => theater(), r: surprise, Escape: () => theater(false) }[k] || (/^\d$/.test(k) ? () => seekTo(d * k / 10) : null);
  if (run) { e.preventDefault(); if (!e.repeat || k.startsWith("Arrow")) run(); }
});

// ---------- start ----------
async function start() {
  const box = $("#loading"); box.hidden = false; box.replaceChildren(h("p", {}, "Loading videos…"));
  try { await Promise.all([loadCatalog(), loadSubs()]); }
  catch { box.replaceChildren(h("p", {}, "The video list couldn’t be loaded. Check your connection and try again."), h("button", { type: "button", class: "cta", onclick: start }, "Try again")); return; }
  box.hidden = true; paintDot(); paintSound(); paintNavChans(); loadApi(); render(); loadGloss();
}
start();
