"use strict";
/* FrenchTok: a swipeable feed of hand-picked French channels, for every level.
   Channels: scripts/french_channels.json. Catalog: videos.json, refreshed weekly by .github/workflows/french.yml. */

const DATA_URL = "videos.json";
const TIERS = { S: { w: 10 }, A: { w: 6 }, B: { w: 4 }, C: { w: 2 }, D: { w: 1 } };   // how often a channel comes up
const CEFR = ["", "A1", "A2", "B1", "B2", "C1", "C2"];
const FORMATS = { any: ["Everything", () => true], short: ["Shorts", v => v.short], full: ["Full videos", v => !v.short] };
const KINDS = { any: ["Everything", () => true], learn: ["Lessons", v => v.c.kind === "learn"], real: ["Real French", v => v.c.kind === "real"] };
const SPOKEN = { any: ["French or English", () => true], fr: ["French only", v => !v.c.en] };
const ACCENTS = { any: ["Any accent", () => true], qc: ["Québec", v => v.c.acc === "Québec"] };
const LENGTHS = {
  any: ["Any length", () => true], u3: ["Under 3 min", d => d > 0 && d < 180], u10: ["Under 10 min", d => d > 0 && d < 600],
  mid: ["10–30 min", d => d >= 600 && d < 1800], long: ["30+ min", d => d >= 1800],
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
const isTk = v => !!v && v.c.p === "tiktok";
const fold = t => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/œ/g, "oe").replace(/[’‘]/g, "'");
const levelText = (lo, hi) => lo === hi ? CEFR[lo] : `${CEFR[lo]}–${CEFR[hi]}`;
const tone = lo => lo <= 1 ? "C" : lo === 2 ? "D" : lo === 3 ? "A" : "S";      // colour by level: green, blue, orange, red
const store = {
  get(k, d) { try { const v = JSON.parse(localStorage.getItem("fr:" + k)); return v ?? d; } catch { return d; } },
  set(k, v) { try { localStorage.setItem("fr:" + k, JSON.stringify(v)); } catch {} },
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
const outLink = (v, t) => isTk(v) ? `${v.c.url}/video/${v.id}` : v.short ? `https://www.youtube.com/shorts/${v.id}` : `https://www.youtube.com/watch?v=${v.id}` + (t > 5 ? `&t=${Math.floor(t)}s` : "");
const siteOf = v => isTk(v) ? "TikTok" : "YouTube";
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
let hist = store.get("history", []); if (!Array.isArray(hist)) hist = [];
hist = hist.filter(x => Array.isArray(x) && typeof x[0] === "string");
const FILTERS = { fmt: ["Format", FORMATS], kind: ["Type", KINDS], spoken: ["Spoken in", SPOKEN], acc: ["Accent", ACCENTS], len: ["Length", LENGTHS] };
const filt = {};
{ const old = store.get("filter", {}) || {}; for (const [k, [, opts]] of Object.entries(FILTERS)) filt[k] = Object.hasOwn(opts, old[k]) ? old[k] : "any"; }
let level = +store.get("level", 0); if (!(level >= 1 && level <= 6)) level = 0;   // 0 = all levels; halves are allowed
const SUBS_MODES = ["words", "fr", "off"];                 // word by word, YouTube's own French subtitles, none
let subs = store.get("subs", "words"); if (!SUBS_MODES.includes(subs)) subs = subs === false ? "off" : "words";
const filtered = () => level || Object.keys(FILTERS).some(k => filt[k] !== "any");
const fits = v => (!level || (v.lo - .5 <= level && level <= v.hi + .5)) && FORMATS[filt.fmt][1](v) && KINDS[filt.kind][1](v) && SPOKEN[filt.spoken][1](v) && ACCENTS[filt.acc][1](v) && LENGTHS[filt.len][1](v.dur);
const RATES = [.5, .75, 1, 1.25, 1.5, 1.75, 2];
let autoNext = store.get("autoNext", true) !== false;
let plays = [1, 2, 3].includes(store.get("plays", 2)) ? store.get("plays", 2) : 2;   // times each video plays before the feed moves on
let played = 0;                  // full plays of the current video so far
let rate = RATES.includes(store.get("rate", 1)) ? store.get("rate", 1) : 1;
function toggleIn(set, key, name) {
  const on = !set.has(key); on ? set.add(key) : set.delete(key);
  store.set(name, [...set]); return on;
}

// ---------- catalog ----------
let CH = [], V = [], byId = new Map();
/* A level written in a lesson's title beats the channel's usual range. */
function levelOf(title, c) {
  if (c.kind === "learn") {
    const tags = (title.match(/\b[ABC][12]\b/g) || []).map(x => CEFR.indexOf(x));
    if (tags.length) return [Math.min(...tags), Math.max(...tags)];
    if (/beginner|débutant/i.test(title)) return /intermediate|intermédiaire/i.test(title) ? [1, 3] : [1, 2];
    if (/intermediate|intermédiaire/i.test(title)) return /advanced|avancé/i.test(title) ? [3, 5] : [3, 4];
    if (/advanced|avancé/i.test(title)) return [4, 6];
  }
  return c.lv;
}
function ingest(d) {
  if (!d || !Array.isArray(d.channels) || !Array.isArray(d.videos)) throw new Error("bad catalog");
  const lv = x => Array.isArray(x) && x[0] >= 1 && x[1] <= 6 && x[0] <= x[1] ? [Math.round(x[0]), Math.round(x[1])] : [1, 6];
  const chans = d.channels.map((c, i) => ({
    i, name: String(c.name || "Unknown"), url: /^https:\/\/www\.(youtube|tiktok)\.com\//.test(c.url) ? c.url : "", tier: TIERS[c.tier] ? c.tier : "D", p: c.p === "tiktok" ? "tiktok" : "youtube",
    lv: lv(c.lv), kind: c.kind === "real" ? "real" : "learn", acc: String(c.acc || ""), topic: String(c.topic || ""), en: !!c.en, blurb: String(c.blurb || ""), vids: [] }));
  const vids = [], ids = new Map();
  for (const r of d.videos) {
    const c = chans[r[4]];
    if (!c || !(c.p === "tiktok" ? /^\d{15,22}$/ : /^[\w-]{11}$/).test(r[0]) || ids.has(r[0])) continue;
    const v = { i: vids.length, id: r[0], title: String(r[1] || "Untitled"), dur: +r[2] || 0, views: +r[3] || 0, c, short: !!r[5] };
    [v.lo, v.hi] = levelOf(v.title, c);
    v.key = fold(v.title + " " + c.name + " " + c.topic);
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
/* The subtitle text comes from a private file you open yourself; it stays in this browser (IndexedDB) and is never
   part of the site. The English for each word is ours: words.json, built by scripts/french_words.py. */
const W = new Map();             // video id -> [[start, line], ...]
let GLOSS = {}, PHRASES = new Map(), SENSES = {}, NOUNS = new Set(), lines = null, lineAt = -1, wordEls = [];
const idb = () => new Promise((ok, no) => { const r = indexedDB.open("frenchtok", 1); r.onupgradeneeded = () => r.result.createObjectStore("kv"); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const kv = async (mode, fn) => { const d = await idb(); try { return await new Promise((ok, no) => { const t = d.transaction("kv", mode), q = fn(t.objectStore("kv")); t.oncomplete = () => ok(q.result); t.onerror = t.onabort = () => no(t.error); }); } finally { d.close(); } };
function takeSubs(o) {           // returns how many videos in the file are usable
  let n = 0;
  if (o && o.type === "frenchtok-subtitles" && o.subs && typeof o.subs === "object") for (const [id, x] of Object.entries(o.subs)) {
    const L = x && Array.isArray(x.L) ? x.L.filter(l => Array.isArray(l) && isFinite(l[0]) && typeof l[1] === "string" && l[1].trim()).map(l => [+l[0], l[1].slice(0, 2000), Array.isArray(l[2]) && l[2].every(Number.isFinite) ? l[2] : null]).sort((a, b) => a[0] - b[0]) : [];
    if (/^[\w-]{11}$/.test(id) && L.length) { W.set(id, L); n++; }
  }
  return n;
}
async function loadWords() {
  try { const g = await (await fetch("words.json?v=16")).json(); GLOSS = g.words; PHRASES = new Map(g.phrases.map(([a, b]) => [a, b])); SENSES = g.senses; NOUNS = new Set(g.nouns.split(" ")); } catch {}
  try { FrenchSay.load(await (await fetch("say.json?v=1")).json(), NOUNS); } catch {}
  try { const o = await kv("readonly", s => s.get("subs")); if (o) takeSubs(o); } catch {}
  const link = /^#\/unlock\/([\w-]{43})/.exec(location.hash);
  if (link) { history.replaceState(null, "", "#/words"); await useKey(link[1]); } else {
    const go = unlockSubs().catch(() => null);
    if (/^#\/(words|v\/)/.test(location.hash) || (store.get("key", "") && !known.size && subs === "words")) await Promise.race([go, new Promise(r => setTimeout(r, 12000))]);      // needed at once; anywhere else the feed starts first
    else go.then(n => { if (!n) return; delete feeds.words; lines = null; if (!feed) return; if (route().name === "words") return render(); slides.forEach((s, k) => dress(s, feed.items[k])); syncWords(); applySubs(); });
  }
}
/* Subtitles also arrive by themselves from subs/, locked with a public key (scripts/french_lock.py).
   Only a device that has opened the owner's unlock link holds the private half and can read them. */
const b64 = t => Uint8Array.from(atob(t.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0));
const keyIn = t => (/(?:unlock\/|^)([\w-]{43})\s*$/.exec(String(t).trim()) || [])[1] || "";
async function unlockSubs(code = store.get("key", "")) {      // null: no key here; false: wrong key; otherwise how many videos opened
  if (!code) return null;
  const idx = await (await fetch("subs/index.json", { cache: "no-cache" })).json(), curve = { name: "ECDH", namedCurve: "P-256" };
  let mine; try { mine = await crypto.subtle.importKey("jwk", { kty: "EC", crv: "P-256", x: idx.pub.x, y: idx.pub.y, d: code }, curve, false, ["deriveBits"]); } catch { return false; }
  let n = 0;
  for (const f of idx.files) {
    const b = new Uint8Array(await (await fetch("subs/" + f)).arrayBuffer());        // 65 bytes one-time key, 12 bytes nonce, then the locked gzip
    const theirs = await crypto.subtle.importKey("raw", b.slice(0, 65), curve, false, []), bits = await crypto.subtle.deriveBits({ name: "ECDH", public: theirs }, mine, 256);
    const hk = await crypto.subtle.importKey("raw", bits, "HKDF", false, ["deriveKey"]);
    const aes = await crypto.subtle.deriveKey({ name: "HKDF", hash: "SHA-256", salt: new Uint8Array(), info: new TextEncoder().encode("frenchtok") }, hk, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    let plain; try { plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b.slice(65, 77) }, aes, b.slice(77)); } catch { return false; }
    n += takeSubs(JSON.parse(await new Response(new Blob([plain]).stream().pipeThrough(new DecompressionStream("gzip"))).text()));
  }
  store.set("withwords", [...W.keys()]);
  return n;
}
async function useKey(text) {
  const code = keyIn(text); let n = false;
  if (code) try { n = await unlockSubs(code); } catch { return toast("Couldn’t reach the subtitles. Check your connection and try again."); }
  if (n === false) return toast("That unlock link doesn’t work");
  store.set("key", code); rebuildFeeds(); subs = "words"; store.set("subs", subs);
  toast(n ? `Unlocked: ${plural(n, "video")} with word-by-word subtitles` : "Unlocked. Subtitles will appear here once they’re added.");
}
const unlockButton = (cls = "cta") => h("button", { type: "button", class: cls, onclick: () => {
  const i = h("input", { type: "text", class: "paste", placeholder: "Paste your unlock link", "aria-label": "Unlock link", autocomplete: "off", autocapitalize: "off", spellcheck: "false" });
  openSheet("Unlock subtitles", i, h("p", { class: "row end" }, h("button", { type: "button", class: "cta", onclick: async () => { await useKey(i.value); if (store.get("key", "") === keyIn(i.value) && keyIn(i.value)) { sheet.close(); render(); } } }, "Unlock")));
  i.focus();
} }, "Paste unlock link");
async function openSubsFile(file) {
  let n = 0;
  try { n = takeSubs(JSON.parse(await file.text())); } catch {}
  if (!n) return toast("That isn’t a FrenchTok subtitle file");
  let kept = true;
  try { await kv("readwrite", s => s.put({ type: "frenchtok-subtitles", subs: Object.fromEntries([...W].map(([k, L]) => [k, { L }])) }, "subs")); } catch { kept = false; }
  rebuildFeeds(); subs = "words"; store.set("subs", subs);
  toast(kept ? `${plural(n, "video")} now have word-by-word subtitles` : "Loaded for now, but this browser didn’t keep the file");
  if (route().name === "words") render(); else location.hash = "#/words";
}
const fileButton = (label, cls = "cta") => h("button", { type: "button", class: cls, onclick: () => { const i = h("input", { type: "file", accept: ".json,application/json", hidden: true }); i.addEventListener("change", () => { if (i.files[0]) openSubsFile(i.files[0]); i.remove(); }); document.body.append(i); i.click(); } }, label);
const known = new Set(store.get("key", "") ? store.get("withwords", []) : []);
const hasWords = v => !!v && subs === "words" && W.has(v.id);

const SPLIT = /^(jusqu|lorsqu|puisqu|quoiqu|qu|[cdjlmnst])'(?=.)/i;
const bare = t => t.toLowerCase().replace(/[’‘`]/g, "'").replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}']+$/gu, "");
function tokens(line) {          // "l'école" becomes l' + école, "a-t-il" becomes a + il
  const out = []; let at = -1, linkT = false; const add = (w, k) => { out.push({ w, k, at, t: linkT }); linkT = false; };      // at: which spoken word this came from; t: a "t" is said before it ("a-t-il")
  for (let t of line.replace(/[’‘`]/g, "'").trim().split(/\s+/)) {
    at++;
    if (!bare(t)) { if (out.length && t) out[out.length - 1].w += " " + t; continue; }
    const whole = bare(t);
    if (!GLOSS[whole] && !PHRASES.has(whole)) {
      let m; while ((m = SPLIT.exec(t.replace(/^[^\p{L}\p{N}]+/u, ""))) && !GLOSS[bare(t)]) { t = t.replace(/^[^\p{L}\p{N}]+/u, ""); add(t.slice(0, m[0].length), m[0].toLowerCase()); t = t.slice(m[0].length); }
      const p = t.split("-");
      if (p.length > 1 && !GLOSS[bare(t)]) { p.forEach((x, i) => { if (!bare(x)) return; if (x === "t" && i && i < p.length - 1) { linkT = true; return; } add((i ? "-" : "") + x, bare(x)); }); continue; }
    }
    if (bare(t)) add(t, bare(t));
  }
  return out;
}
const number = k => /^\d+([.,]\d+)?$/.test(k) ? k.replace(",", ".") : null;
const many = all => all.split(", ").map(g => / \(/.test(g) ? g.replace(/^.*?(?= \()/, many) : /s$/.test(g) && !/ss$/.test(g) || /^(to |\()/.test(g) ? g : /[^aeiou]y$/.test(g) ? g.slice(0, -1) + "ies" : g + (/(s|x|z|ch|sh)$/.test(g) ? "es" : "s")).join(", ");
const FIRST_NAMES = /^-?(Pierre|Marine|Claire|Rose|Blanche|Florence|Constance|Olive|Prudence)$/;      // also ordinary words
function meaning(k) {
  if (GLOSS[k]) return GLOSS[k];
  if (PHRASES.has(k)) return PHRASES.get(k);
  if (number(k)) return number(k);
  const clock = /^(\d{1,2})h(\d{2})?$/.exec(k); if (clock) return `${clock[1]}:${clock[2] || "00"}`;
  if (/^\d+[eè](me)?$/.test(k)) return k.replace(/\D+/, "th");
  for (const [a, b] of [[/e?s$/, ""], [/s$/, ""], [/x$/, ""], [/ées?$/, "é"], [/euses?$/, "eux"], [/elles?$/, "el"], [/ives?$/, "if"], [/ennes?$/, "en"], [/aux$/, "al"], [/es?$/, ""]]) { const x = k.replace(a, b); if (x !== k && x.length > 2 && GLOSS[x]) return NOUNS.has(k) && x + "s" === k ? many(GLOSS[x]) : GLOSS[x]; }
  return "";
}
/* "thinks" under "je pense" should be "think": pense is both, and words.json has the he/she form. */
const plain = all => all.replace(/^(\w+)/, w => ({ has: "have", does: "do", goes: "go", is: "am", as: "as", was: "was" }[w] || (/[^s]s$/.test(w) ? w.replace(/ies$/, "y").replace(/(sh|ch|x|zz|ss|o)es$/, "$1").replace(/([^s])s$/, "$1") : w)));
/* What a word means next to others: the [senses] lines of scripts/french_words.txt. The first line that fits counts. */
const KIND = {
  S: /^(je|j'|tu|il|elle|on|nous|vous|ils|elles|ça|qui|c')$/, "#": /^\d/,
  D: /^(le|la|les|l'|une?|du|des|au|aux|ce|cet|cette|ces|[mts](on|a|es)|notre|nos|votre|vos|leurs?|chaque|quelques|plusieurs|aucune?)$/,
  X: /^(ai|as|a|avons|avez|ont|avais|avait|avaient|aura|aurait|avoir|ayant)$/, E: /^(est|c'est|sont|suis|es|sommes|êtes|était|étaient|étais|sera|serait|être|été)$/,
};
const pause = t => /[.,!?…;:]["»)]*$/.test(t.w);
function sense(T, i) {
  const fits = (want, t, stop) => !want || want.split(" ").some(o => o === "." ? !t || stop : t && (KIND[o] ? KIND[o].test(t.k) : o === "N" ? NOUNS.has(t.k) : o === "I" ? /^to /.test(meaning(t.k)) && /(er|ir|re)$/.test(t.k) : o === t.k));
  const p = T[i - 1], n = T[i + 1], cut = p && pause(p), end = pause(T[i]);
  return (SENSES[T[i].k] || []).find(([before, after]) => fits(before, cut ? null : p, cut) && fits(after, end ? null : n, end))?.[2];
}
/* The sounds of a phrase's words, joined; none at all when one of them is missing or not settled. */
const joinSay = a => a.every(x => x && !x.includes(" / ")) ? a.map(x => x.split("|")[0]).join(" ").replace(/‿ /g, "‿") : "";
function gloss(line, T = tokens(line), S = FrenchSay.sounds(T)) {           // longest known phrase first, then single words
  const out = [];
  for (let i = 0; i < T.length;) {
    let took = 0;
    for (let n = Math.min(5, T.length - i); n > 1 && !took; n--) {
      const key = T.slice(i, i + n).map(t => t.k).join(" ").replace(/' /g, "'"), en = PHRASES.get(key);
      if (en && !(key === "ça va" && /^to /.test(meaning(T[i + n]?.k || "")))) { out.push({ fr: T.slice(i, i + n).map(t => t.w).join(" ").replace(/' /g, "'").replace(/ -/g, "-"), key, all: en, at: T[i].at, say: joinSay(S.slice(i, i + n)) }); took = n; }
    }
    if (!took) {
      const t = T[i], prev = T[i - 1]?.k, next = T[i + 1]?.k || "", picked = sense(T, i); let all = meaning(t.k);
      // the small words that change meaning with their neighbours
      const verb = /^to /.test(meaning(next)) && /(er|ir|re)$/.test(next);       // "le faire", but not "le dîner": its first meaning is the noun
      if (/^(le|la|les|l')$/.test(t.k) && next && (verb || /^(je|tu|il|elle|on|nous|vous|ils|elles|ne|n'|qui|me|te|se|m'|t'|s')$/.test(prev || "") && !(/^(nous|vous)$/.test(prev) && /^(pour|avec|chez|sans|de|entre|à|selon)$/.test(T[i - 2]?.k || "")))) all = { le: "it, him", la: "it, her", les: "them", "l'": "it, him, her" }[t.k];
      else if (t.k === "nous" && prev === "nous" || t.k === "vous" && prev === "vous") all = t.k === "nous" ? "ourselves" : "yourselves";
      else if (t.k === "en" && /^(je|j'|tu|il|elle|on|nous|vous|ils|elles|n'|y|m'|t'|s'|l')$/.test(prev || "")) all = "of it, some";
      else if (/^(que|qu')$/.test(t.k) && !/^(ce|parce|autre|autres|même|mêmes|tel|telle|alors|afin|avant|pour|bien|si|dire|dit|dis|disent|pense|penses|penser|crois|croire|sait|sais|savoir|savait|savais|croit)$/.test(prev || "")) {      // "ne ... que" is "only", unless something else already closes the "ne"
        let j = i - 1; while (j >= 0 && i - j <= 4 && !pause(T[j]) && !/^(ne|n'|pas|plus|jamais|rien|personne|aucune?|guère|que|qu'|si|moins|mieux|aussi)$/.test(T[j].k)) j--;
        if (j >= 0 && i - j <= 4 && !pause(T[j]) && /^(ne|n')$/.test(T[j].k)) all = "only";
      }
      // words that are a noun after an article and something else elsewhere
      else if (t.k === "son" && /^(le|un|du|ce|au|mon|ton)$/.test(prev || "")) all = "sound";
      else if (t.k === "reste" && /^(le|du|au|un)$/.test(prev || "")) all = "rest";
      else if (t.k === "été" && /^(l'|cet|en|d'|un|chaque)$/.test(prev || "")) all = "summer";
      else if (t.k === "personne" && !/^(une|la|cette|chaque|autre|seule|même|première|par|quelle|tierce|grande|bonne|jeune|sa|ma|ta|de)$/.test(prev || "") && (/^(ne|n')$/.test(next) || [1, 2, 3].some(n => /^(ne|n')$/.test(T[i - n]?.k || "")))) all = "nobody";
      else if (t.k === "lui" && (/^(je|tu|il|elle|on|nous|vous|ils|elles|qui|ne)$/.test(prev || "") || verb || /^(ai|a|as|ont|avait|avais|avons|avez|ait|aurait)$/.test(next)) && !/^(c'est|que|avec|pour|à)$/.test(prev || "")) all = "to him, to her";
      else if (t.k === "leur" && /^(je|tu|il|elle|on|nous|vous|ils|elles|qui|ne)$/.test(prev || "")) all = "to them";
      else if (t.k === "plus" && [2, 3].some(n => /^(ne|n')$/.test(T[i - n]?.k || "")) && !/^(que|qu'|de|d')$/.test(next)) all = "no longer, more";
      else if (t.k === "même" && !/^(le|la|les|l'|un|une|du|de|d'|au|aux|ce|cet|cette|en|mon|ton|son)$/.test(prev || "")) all = t.w[0] === "-" ? "self" : "even, same";
      else if (t.k === "fait" && /^(ai|as|a|avons|avez|ont|avait|avais|avaient|aurait|été)$/.test(prev || "")) all = "done, made";
      else if (T[i - 1] && !pause(T[i - 1]) && FIRST_NAMES.test(t.w.replace(/[.,!?…;:]+$/, "")) && !/^(de|la|à|en|joyeux|une)$/.test(prev)) all = "(name)";
      else if (picked) all = picked;
      else if (/^(j'|je|tu)$/.test(prev || "") || /^(j'|je|tu)$/.test(T[i - 2]?.k || "") && /^(ne|n'|me|m'|te|t'|se|s'|le|la|les|l'|y|en|lui|leur)$/.test(prev)) all = plain(all);
      out.push({ fr: t.w, key: t.k, all, at: t.at, say: S[i] }); took = 1;
    }
    i += took;
  }
  return out;
}
/* Lines have a start time but words do not, so each word gets a share of its line by length. */
function timeline(v) {
  const L = W.get(v.id), out = [], toks = L.map(([, text]) => tokens(text)), S = FrenchSay.sounds(toks.flat()); let from = 0;
  L.forEach(([t, text, exact], i) => {
    const T = toks[i], ws = gloss(text, T, S.slice(from, from += T.length)); if (!ws.length) return;
    const end = i + 1 < L.length ? L[i + 1][0] : v.dur || t + 8, size = ws.map(w => w.fr.length + 2), sum = size.reduce((a, b) => a + b, 0);
    const span = Math.max(.6, Math.min(end - t, sum * .13)); let at = t;
    ws.forEach((w, j) => { w.t = exact?.[w.at] != null ? t + exact[w.at] / 10 : at; at += span * size[j] / sum; });
    for (let j = 0, max = 0; j < ws.length; j = max) {                        // a few words at a time, never a lone leftover
      const left = ws.length - j, wide = w => Math.max(w.fr.length, firstOf(w.all).length, sayOf(w).length) + 2, rows = Math.max(Math.ceil(left / 5), Math.ceil(ws.slice(j).reduce((a, w) => a + wide(w), 0) / 46)); max = j + Math.ceil(left / rows);
      out.push({ t: ws[j].t, ws: ws.slice(j, max) });
    }
  });
  return out;
}
const firstOf = all => all.split(/[,;](?![^(]*\))/)[0].trim();
const sayOf = w => w.say.split("|")[0];
function paintWords(t) {
  const box = $("#words");
  if (!hasWords(activeVid)) { if (!box.hidden) { box.hidden = true; box.replaceChildren(); } lines = null; return; }
  if (!lines || lines.id !== activeVid.id) { lines = timeline(activeVid); lines.id = activeVid.id; lineAt = -1; box.replaceChildren(); box.hidden = false; }
  let k = -1; while (k + 1 < lines.length && lines[k + 1].t <= t + .15) k++;
  if (k !== lineAt) {
    lineAt = k; wordEls = k < 0 ? [] : lines[k].ws.map(w => h("button", { type: "button", class: "w", "data-act": "word" }, h("b", { lang: "fr" }, w.fr), h("u", {}, sayOf(w) || "\u00a0"), h("i", {}, w.all ? firstOf(w.all) : "·")));
    wordEls.forEach((el, i) => { el.word = lines[k].ws[i]; }); box.replaceChildren(...wordEls);
  }
  if (k >= 0) { let j = -1; lines[k].ws.forEach((w, i) => { if (w.t <= t + .15) j = i; }); wordEls.forEach((el, i) => el.classList.toggle("on", i === j)); }
}
function wordSheet(w) {
  const was = want; if (want) toggle();
  const voice = "speechSynthesis" in window, say = () => { const u = new SpeechSynthesisUtterance(w.fr.replace(/[.,!?…]+$/, "")); u.lang = "fr-FR"; u.rate = .85; speechSynthesis.cancel(); speechSynthesis.speak(u); };
  const both = w.say.includes(" / "), link = /‿$/.test(w.say);
  openSheet(w.key,
    w.say ? h("p", { class: "say" }, "/" + w.say.replace(/‿$/, "").replace(/‿?\|/g, "/ or /").replace(/ \/ /g, "/ or /") + "/") : h("p", { class: "hint" }, "No pronunciation shown: we could not confirm this one."),
    both ? h("p", { class: "hint" }, "Both exist, and the subtitles don’t show which one was said here. Listen for it.") : link ? h("p", { class: "hint" }, `Its last letter is said together with the next word: ${sayOf(w)}`) : null,
    h("p", { class: "mean" }, w.all ? w.all : "No meaning for this one yet. It may be a name, or a word the automatic subtitles misheard."),
    h("p", { class: "row end" }, voice ? h("button", { type: "button", class: "cta ghost", onclick: say }, "Hear it") : null,
      h("button", { type: "button", class: "cta ghost", onclick: () => { sheet.close(); seekTo(w.t - .6); } }, "Replay from here"), h("button", { type: "button", class: "cta", onclick: () => sheet.close() }, "Continue")));
  sheet.addEventListener("close", () => { if (was && !want) toggle(); }, { once: true });
}

// ---------- choosing videos ----------
const pick = a => a[Math.floor(Math.random() * a.length)];
const seen = new Set();          // never repeat within a session
/* A channel by weight, then a short or a full video, then the more-viewed of two random ones.
   Very long videos come up less often unless you ask for them. */
function weightedGen(ok) {
  const bag = vs => ({ short: vs.filter(v => v.short), full: vs.filter(v => !v.short) });
  const pools = CH.filter(c => !hiddenCh.has(c.name)).map(c => ({ c, w: TIERS[c.tier].w, ...bag(c.vids.filter(v => ok(v) && fits(v) && !seen.has(v.id))) })).filter(p => p.short.length + p.full.length);
  let last = null;
  return n => {
    const out = [];
    while (out.length < n && pools.length) {
      let x = Math.random() * pools.reduce((s, p) => s + p.w, 0), k = 0;
      while (k < pools.length - 1 && (x -= pools[k].w) >= 0) k++;
      const p = pools[k];
      if (p.c === last && pools.length > 3) { last = null; continue; }      // rarely the same channel twice running
      const vs = !p.full.length || (p.short.length && Math.random() < .45) ? p.short : p.full;
      const a = pick(vs), b = pick(vs), v = a.views >= b.views ? a : b;
      if (v.dur > 1500 && filt.len === "any" && vs.length > 4 && Math.random() < .7) continue;
      const j = vs.indexOf(v); vs[j] = vs[vs.length - 1]; vs.pop();
      if (!p.short.length && !p.full.length) pools.splice(k, 1);
      if (seen.has(v.id)) continue;
      seen.add(v.id); out.push(v); last = p.c;
    }
    return out;
  };
}
/* With word-by-word on, videos that have it come first, then the rest. The list of them is remembered,
   so the first video can be one of them before the subtitle files have loaded. */
const inWords = v => W.has(v.id) || known.has(v.id);
function wordsFirst(ok) {
  if (subs !== "words" || !(W.size || known.size)) return weightedGen(ok);
  const first = weightedGen(v => ok(v) && inWords(v)); let rest = null;
  return n => { const out = rest ? [] : first(n); if (out.length < n) out.push(...(rest ||= weightedGen(ok))(n - out.length)); return out; };
}
const GENS = { foryou: () => wordsFirst(() => true), following: () => wordsFirst(v => follows.has(v.c.name)), shorts: () => wordsFirst(v => v.short), words: () => weightedGen(v => W.has(v.id)) };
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
  const vert = !!v && v.short;
  s.classList.toggle("vert", vert); s.classList.toggle("haswords", hasWords(v)); s.classList.toggle("tight", vert ? !!room.vtight : !!room.tight); s.classList.toggle("tiny", !vert && !!room.tiny);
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
  // upright videos: as tall as fits between the tabs and the text, centred with room for the buttons beside them
  let vh, vy;
  if (mode === "short") { vh = HH; vy = 0; } else { vy = mode === "wide" ? 64 : 56; vh = HH - vy - (mode === "wide" ? 176 : 172); }
  const vw = Math.min(vh * 9 / 16, W - 132), vt = vw * 16 / 9;
  set("--v", (W - vw) / 2 - (mode === "wide" ? 20 : 0), vy + Math.max(0, (vh - vt) / 2), vw, vt);
  st.setProperty("--mw", Math.max(vw, mode === "wide" ? 440 : 0) + "px");
  room.tight = mode === "short" ? HH < 420 : mode === "portrait" && HH - y - t < 356;
  room.tiny = mode === "portrait" && HH - y - t < 270;
  room.vtight = mode !== "wide" && HH < 560;
  slides.forEach((s, k) => dress(s, feed.items[k]));
  if (HH !== H || theater !== layout.t) { H = HH; layout.t = theater; if (feed) feedEl.scrollTo({ top: feed.active * H, behavior: "instant" }); }
}
new ResizeObserver(layout).observe(feedEl);
addEventListener("resize", layout);

function img(cls, v, wide) {
  if (isTk(v)) return h("div", { class: "tkposter " + cls }, cls === "bg" ? null : h("b", {}, "TikTok"));     // TikTok gives no lasting picture addresses
  const id = v.id, el = h("img", { class: cls, src: thumb(id), alt: "", decoding: "async", draggable: "false" });
  if (wide && !v.short) {                    // sharper still on big screens, when YouTube has one
    const big = new Image(); big.onload = () => { if (big.naturalWidth > 200) el.src = big.src; };
    big.src = `https://i.ytimg.com/vi/${id}/maxresdefault.jpg`;
  }
  return el;
}
const badge = (lo, hi) => h("span", { class: "badge t-" + tone(lo), title: "Approximate level" }, levelText(lo, hi));
const disc = c => h("span", { class: "disc t-" + tone(c.lv[0]), "aria-hidden": "true" }, initials(c.name));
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
  const c = v.c, stats = [c.topic, c.acc && c.acc !== "France" && c.acc !== "International" && !c.topic.includes(c.acc) ? c.acc : "", c.en ? "explained in English" : "", viewsText(v), v.dur ? fmtTime(v.dur) : ""].filter(Boolean).join(" · ");
  dress(s, v);
  const wide = document.body.dataset.layout === "wide";
  s.append(
    img("bg", v),
    h("div", { class: "frame" }, img("", v, wide), v.dur ? h("span", { class: "len" }, fmtTime(v.dur)) : null),
    h("div", { class: "meta" },
      h("div", { class: "who" }, h("a", { href: "#/c/" + c.i }, c.name), badge(v.lo, v.hi)),
      h("h2", {}, v.title), h("p", { class: "stats" }, stats),
      h("div", { class: "quick" }, h("button", { type: "button", "data-act": "again", "aria-label": "Back 5 seconds" }, "↺ 5 s"), h("button", { type: "button", "data-act": "easy" }, "Too easy"), h("button", { type: "button", "data-act": "hard" }, "Too hard")),
      c.blurb ? h("p", { class: "blurb" }, c.blurb) : null),
    h("div", { class: "rail" },
      h("div", { class: "avwrap" }, h("a", { class: "av", href: "#/c/" + c.i, "aria-label": c.name + " channel" }, disc(c)), followBtn(c)),
      act("like", "heart", "Like", likes.has(v.id)), act("save", "save", "Save", saves.has(v.id)),
      isTk(v) ? act("share", "share", "Share") : act("subs", "cc", "Subs", subs !== "off", "Subtitles"), act("theater", "full", "Full", null, "Full screen"), act("more", "more", "More")));
}
function endCard() {
  const box = (title, text, ...btns) => h("div", { class: "endcard" }, h("h2", {}, title), h("p", {}, text), h("div", { class: "row" }, btns.filter(Boolean)));
  const shuffle = h("button", { type: "button", class: "cta", "data-act": "surprise" }, "Surprise me");
  const filters = h("button", { type: "button", class: "cta ghost", "data-act": "filters" }, "Change filters");
  if (feed.kind === "words" && feed.items.length < 2 && (!W.size || !filtered())) return box("Word-by-word subtitles", W.size ? "None of the videos in your file are in the feed any more." : store.get("key", "") ? "This device is unlocked. Videos will appear here once subtitles are added." : "Each French word shows its English meaning underneath. Open your unlock link on this device, or paste it here, and the subtitles load by themselves.", store.get("key", "") ? null : unlockButton(), fileButton("Open subtitle file", "cta ghost"));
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
  document.title = v ? `${v.title} · FrenchTok` : "FrenchTok";
  if (v) { $("#stage").className = "t-" + tone(v.lo); playerEl.classList.toggle("vert", v.short); document.body.classList.toggle("vertnow", v.short); lines = null; syncWords(); paintTime(posOf(v), v.dur); enterVideo(v, jump ? 0 : 140); }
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
const ytCall = (fn, ...a) => { try { return ytReady ? yt[fn](...a) : undefined; } catch { return undefined; } };
const call = (fn, ...a) => isTk(activeVid) ? tkCall(fn, ...a) : ytCall(fn, ...a);

/* TikTok's own player, one frame per video. It takes and sends messages, but offers no speed control. */
let tk = null;
const tkPost = (type, value) => { try { tk.el.contentWindow.postMessage({ type, value, "x-tiktok-player": true }, "https://www.tiktok.com"); } catch {} };
function tkCall(fn, x) {
  if (!tk) return;
  switch (fn) {
    case "playVideo": tkPost("play"); break;
    case "pauseVideo": tkPost("pause"); break;
    case "seekTo": tk.t = x; tkPost("seekTo", x); break;
    case "mute": tkPost("mute"); break;
    case "unMute": tkPost("unMute"); break;
    case "getCurrentTime": return tk.t;
    case "getDuration": return tk.d;
    case "getPlayerState": return tk.s;
    case "getVolume": return 100;
  }
}
function tkStart(v) {
  tkStop(); ytCall("pauseVideo");
  const el = h("iframe", { id: "tk", src: `https://www.tiktok.com/player/v1/${v.id}?autoplay=1&controls=0&rel=0&loop=0&native_context_menu=0`, allow: "autoplay; fullscreen; encrypted-media", title: "TikTok video", referrerpolicy: "strict-origin-when-cross-origin" });
  tk = { el, id: v.id, t: 0, d: 0, s: -1, sound: false };
  $("#box").insertBefore(el, $("#shield")); playerEl.classList.add("tk");
}
function tkStop() { if (tk) { tk.el.remove(); tk = null; } playerEl.classList.remove("tk"); }
addEventListener("message", e => {
  if (!tk || e.origin !== "https://www.tiktok.com" || e.source !== tk.el.contentWindow || !activeVid || activeVid.id !== tk.id) return;
  const m = e.data; if (!m || !m["x-tiktok-player"]) return;
  if (m.type === "onPlayerReady") { progressAt = cmdAt = performance.now(); if (!want || suspended) tkPost("pause"); else tkPost("play"); }
  else if (m.type === "onCurrentTime" && m.value) {
    tk.t = +m.value.currentTime || 0; tk.d = +m.value.duration || 0;
    if (tk.s !== 1 && tk.t > 0 && tk.s !== 2 && tk.s !== 0) { tk.s = 1; onState(1); }
  }
  else if (m.type === "onStateChange") { tk.s = +m.value; onState(tk.s); }
  else if (m.type === "onPlayerError" || m.type === "onError") onError(0);
});

function loadApi() {
  window.onYouTubeIframeAPIReady = () => { if (activeVid && !isTk(activeVid) && !yt && !suspended) startPlayer(activeVid); };
  const s = h("script", { src: "../yt.js?v=1" });
  s.onerror = () => { ytFailed = true; if (!isTk(activeVid)) help("YouTube’s player couldn’t load. Check your connection or content blocker.", true); };
  document.head.append(s);
}
function startPlayer(v) {
  progressAt = cmdAt = performance.now();
  yt = new YT.Player("yt", {
    host: "https://www.youtube-nocookie.com", width: "100%", height: "100%", videoId: v.id,
    playerVars: { autoplay: 1, mute: 1, controls: 0, disablekb: 1, fs: 0, playsinline: 1, rel: 0, iv_load_policy: 3, hl: "fr", cc_lang_pref: "fr", cc_load_policy: subs !== "off" && !hasWords(v) ? 1 : 0, start: Math.floor(posOf(v)), origin: location.origin },
    events: {
      onReady() {
        ytReady = true; progressAt = cmdAt = performance.now();
        muted ? ytCall("mute") : ytCall("unMute");
        if (isTk(activeVid)) return ytCall("pauseVideo");
        if (activeVid && activeVid.id !== v.id) play(activeVid); else if (!want || suspended) call("pauseVideo"); else call("playVideo");
      },
      onStateChange: e => { if (!isTk(activeVid)) onState(e.data); },
      onAutoplayBlocked() { if (want && !isTk(activeVid)) help("Tap the video to start it."); },
      onError: e => { if (!isTk(activeVid)) onError(e.data); },
    },
  });
}
function play(v) {
  want = true; cmdAt = progressAt = performance.now(); progress = posOf(v); watched = 0;
  if (isTk(v)) return tkStart(v);
  tkStop();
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
  if (activeVid) remember(activeVid);
  want = false; live = false; played = 0; cmdAt = performance.now();
  playerEl.classList.remove("live"); $("#paused").hidden = true; unhelp(); endFast();
  call("pauseVideo"); tkStop();
}
function applySubs() {           // the subtitle switch lives in YouTube's player; TikTok clips carry their own
  if (isTk(activeVid) || !ytReady) return;
  if (subs !== "off" && !hasWords(activeVid)) { ytCall("loadModule", "captions"); ytCall("setOption", "captions", "track", { languageCode: "fr" }); }
  else { ytCall("setOption", "captions", "track", {}); ytCall("unloadModule", "captions"); }
}
function setSubs(mode) {
  subs = mode; store.set("subs", mode); applySubs(); lines = null; paintWords(progress);
  slides.forEach((s, k) => dress(s, feed.items[k])); syncWords();
  document.querySelectorAll("[data-act=subs]").forEach(b => b.setAttribute("aria-pressed", String(mode !== "off")));
  toast({ words: W.has(activeVid?.id) ? "Word-by-word subtitles" : "French subtitles, where the video has them", fr: "French subtitles, where the video has them", off: "Subtitles off" }[mode]);
}
function nextSubs() {            // word by word is only offered where it exists
  const here = W.has(activeVid?.id) ? SUBS_MODES : ["fr", "off"], now = here.length === 2 && subs === "words" ? "fr" : subs;
  const to = here[(here.indexOf(now) + 1) % here.length];
  setSubs(here.length === 2 && to === "fr" ? "words" : to);
}
const syncWords = () => document.body.classList.toggle("wordsnow", hasWords(activeVid));
function remember(v) {
  if (watched < 5) return;
  positions.set(v.id, progress);
  hist = [[v.id, Date.now(), Math.floor(progress)], ...hist.filter(x => x[0] !== v.id)].slice(0, 300);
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
    if (tk && !muted && !tk.sound) { tk.sound = true; unmuteAt = performance.now(); tkPost("unMute"); }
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
  const why = isTk(v) ? "TikTok couldn’t play this video." : code === 100 ? "This video is no longer on YouTube." : code === 101 || code === 150 ? "This video can’t be played outside YouTube." : "YouTube couldn’t play this video.";
  help(++errorRun > 4 ? `${siteOf(v)} keeps refusing videos on this connection. Try another network or turn off your VPN.` : why, true); progressAt = Infinity;
  if (errorRun <= 4 && (code === 100 || code === 101 || code === 150 || isTk(v))) errTimer = setTimeout(() => { if (activeVid === v && !suspended) step(1); }, 2600);
}
/* If playback stalls, YouTube may be showing something that needs a click (an ad's Skip button,
   a consent or sign-in check). Hand the frame over until the video moves again. */
function help(msg, link) {
  const b = $("#help"); b.replaceChildren(h("span", {}, msg));
  if (link && activeVid) b.append(h("a", { href: outLink(activeVid), target: "_blank", rel: "noopener" }, "Watch on " + siteOf(activeVid)));
  b.hidden = false; $("#soundpill").hidden = true;
  if ((yt || tk) && !link) playerEl.classList.add("open");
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
let tickAt = performance.now();
setInterval(() => {
  const now = performance.now(), dt = (now - tickAt) / 1000; tickAt = now;
  if (!activeVid || (!ytReady && !isTk(activeVid)) || suspended) return;
  const t = call("getCurrentTime"), d = call("getDuration") || activeVid.dur;
  if (live && isCurrent() && typeof t === "number") {
    if (t > progress + .05 || t < progress - 1) {
      if (call("getPlayerState") === 1) { watched += Math.min(dt, 1); if (playerEl.classList.contains("open")) { unhelp(); window.focus(); } }
      progress = t; progressAt = now;
    }
    paintTime(progress, d); paintWords(call("getCurrentTime") ?? progress);
  }
  if (want && !document.hidden && now - progressAt > 6000 && $("#help").hidden && !drag) help(`Waiting on ${siteOf(activeVid)}. If it shows a button or an ad, tap it.`);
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
  holdTimer = setTimeout(() => { if (want && live && !isTk(activeVid)) { fast = swallow = true; $("#fast").hidden = false; call("setPlaybackRate", 2); } }, 450);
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
    if (on) { await document.documentElement.requestFullscreen({ navigationUI: "hide" }); if (!activeVid.short) await screen.orientation.lock("landscape"); }
    else if (document.fullscreenElement) await document.exitFullscreen();
  } catch {}
}
document.addEventListener("fullscreenchange", () => { if (!document.fullscreenElement) theater(false); });
const levelName = l => Number.isInteger(l) ? CEFR[l] : `${CEFR[Math.floor(l)]}–${CEFR[Math.ceil(l)]}`;
function setLevel(l) { level = l; store.set("level", l); }
function nudge(v, d) {           // "Too easy" and "Too hard" move your level and refresh what comes next
  const from = level || (v.lo + v.hi) / 2;
  const to = clamp(Math.round((from + d * (level ? .5 : 1)) * 2) / 2, 1, 6);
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
  const set = (k, x) => { filt[k] = x; applyFilters(); filterSheet(); };
  openSheet("Choose what you see",
    h("h3", {}, "Your level" + (level && !Number.isInteger(level) ? `: ${levelName(level)}` : "")),
    h("div", { class: "chips" }, [0, 1, 2, 3, 4, 5, 6].map(l => chip(l ? CEFR[l] : "All levels", level === l, () => { setLevel(l); applyFilters(); filterSheet(); }))),
    h("p", { class: "hint" }, "A1 is a complete beginner, C2 is close to native."),
    Object.entries(FILTERS).flatMap(([k, [title, opts]]) => [h("h3", {}, title), h("div", { class: "chips" }, Object.entries(opts).map(([x, [label]]) => chip(label, filt[k] === x, () => set(k, x))))]),
    hiddenCh.size ? h("button", { type: "button", class: "opt", onclick: () => { hiddenCh.clear(); store.set("hidden", []); applyFilters(); filterSheet(); toast("All channels are back in your feed"); } }, `Bring back ${plural(hiddenCh.size, "hidden channel")}`) : null,
    h("p", { class: "row end" }, filtered() ? h("button", { type: "button", class: "cta ghost", onclick: () => { setLevel(0); for (const k in filt) filt[k] = "any"; applyFilters(); filterSheet(); } }, "Clear all") : null, h("button", { type: "button", class: "cta", onclick: () => sheet.close() }, "Done")));
}
function applyFilters() {
  store.set("filter", filt); paintDot(); rebuildFeeds();
  const r = route().name;
  if (GENS[r]) render(); else if (r !== "explore") location.hash = "#/";
}
function paintDot() { $("#fdot").hidden = !filtered(); }
function moreSheet(v) {
  const again = () => moreSheet(v);
  openSheet(v.title,
    h("h3", {}, "Speed"),
    isTk(v) ? h("p", { class: "hint" }, "TikTok videos always play at normal speed.") : h("div", { class: "chips" }, RATES.map(r => chip(r === 1 ? "Normal" : r + "×", rate === r, () => { rate = r; store.set("rate", r); call("setPlaybackRate", r); again(); }))),
    h("h3", {}, "Play each video"),
    h("div", { class: "chips" }, [[1, "Once"], [2, "Twice"], [3, "3 times"]].map(([n, label]) => chip(label, plays === n, () => { plays = n; store.set("plays", n); again(); }))),
    h("button", { type: "button", class: "opt", role: "switch", "aria-checked": String(autoNext), onclick: () => { autoNext = !autoNext; store.set("autoNext", autoNext); again(); } }, "Then go to the next video", h("em", {}, autoNext ? "On" : "Off")),
    h("button", { type: "button", class: "opt", onclick: () => { sheet.close(); setMark("save", v); } }, saves.has(v.id) ? "Remove from library" : "Save to library"),
    h("button", { type: "button", class: "opt", onclick: () => { sheet.close(); share(v); } }, "Share"),
    h("a", { class: "opt", href: outLink(v, progress), target: "_blank", rel: "noopener", onclick: () => { sheet.close(); if (want) toggle(); } }, "Open on " + siteOf(v)),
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
  return h("a", { class: "chan", href: "#/c/" + c.i }, disc(c), h("span", {}, h("b", {}, c.name), h("small", {}, [levelText(...c.lv), c.topic, c.p === "tiktok" ? "TikTok" : ""].filter(Boolean).join(" · "))));
}
function grid(list, label) {     // thumbnails, 48 at a time; tapping one opens the whole list as a feed
  const g = h("div", { class: "grid" }), more = h("div"), wrap = h("div", {}, g, more); let at = 0;
  const add = () => {
    list.slice(at, at + 48).forEach((v, j) => { const n = at + j; g.append(h("a", { class: "vid", href: "#/v/" + v.id, onclick: () => { pendingList = { list, at: n, label }; } },
      h("span", { class: "th" }, isTk(v) ? h("div", { class: "tkposter" }, h("b", {}, "TikTok")) : h("img", { src: thumb(v.id), alt: "", loading: "lazy", decoding: "async" }), h("span", { class: "badge t-" + tone(v.lo) }, levelText(v.lo, v.hi)), v.dur ? h("span", { class: "len" }, fmtTime(v.dur)) : null),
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
const SCI = /Science|Maths|Space|Engineering|Philosophy|Economics|Language|History|Geography/;
const GROUPS = [["Start here", c => c.kind === "learn" && c.lv[0] === 1], ["Building up", c => c.kind === "learn" && c.lv[0] > 1],
  ["Real French: ideas", c => c.kind === "real" && SCI.test(c.topic)], ["Real French: news and life", c => c.kind === "real" && !SCI.test(c.topic)]];
function pageExplore(q) {
  const input = h("input", { type: "search", placeholder: `Search ${V.length.toLocaleString("en-US")} videos`, "aria-label": "Search videos and channels", value: q, enterkeyhint: "search", autocomplete: "off" });
  const out = h("div"); let g, t;
  const draw = () => {
    if (g) { g.stop(); g = null; }
    const s = input.value.trim(), words = fold(s).split(/\s+/).filter(Boolean);
    history.replaceState(null, "", s ? "#/search?q=" + encodeURIComponent(s) : "#/explore"); if (shownHash != null) shownHash = location.hash;
    if (!words.length) return out.replaceChildren(...GROUPS.map(([title, ok]) => { const cs = CH.filter(ok); return cs.length ? h("section", {}, h("h2", { class: "sec" }, title, h("small", {}, plural(cs.length, "channel"))), h("div", { class: "chans" }, cs.map(chanRow))) : ""; }));
    const has = x => words.every(w => x.includes(w));
    const cs = CH.filter(c => has(fold(c.name + " " + c.topic))), vs = V.filter(v => has(v.key)).sort((a, b) => b.views - a.views);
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
    h("div", { class: "prof" }, disc(c), h("h1", {}, c.name), h("p", {}, badge(...c.lv), " " + [c.topic, c.acc === "International" ? "" : c.acc, c.en ? "explained in English" : "", plural(c.vids.length, "video")].filter(Boolean).join(" · ")),
      c.blurb ? h("p", { class: "about" }, c.blurb) : null,
      h("div", { class: "row" }, fol, h("button", { type: "button", class: "cta ghost", onclick: () => { if (!c.vids.length) return; pendingList = { list: shuffled(c.vids), at: 0, label: c.name }; location.hash = "#/v/" + pendingList.list[0].id; } }, "Shuffle"), hid, c.url ? h("a", { class: "cta ghost", href: c.url, target: "_blank", rel: "noopener" }, c.p === "tiktok" ? "TikTok" : "YouTube") : null)),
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
    const left = gone.length ? h("p", { class: "hint" }, `${plural(gone.length, "video")} here left the feed. Open on YouTube or TikTok, if still there: `, ...gone.flatMap((id, i) => [i ? ", " : "", h("a", { href: /^\d+$/.test(id) ? "https://www.tiktok.com/@/video/" + id : "https://www.youtube.com/watch?v=" + id, target: "_blank", rel: "noopener" }, "video " + (i + 1))])) : "";
    out.replaceChildren(g || (left ? "" : h("p", { class: "none" }, src[libTab][1])), left);
  };
  draw(); pageCleanup = () => g && g.stop();
  const fs = CH.filter(c => follows.has(c.name));
  const file = h("div", {}, h("h2", { class: "sec" }, "Word-by-word subtitles", h("small", {}, W.size ? plural(W.size, "video") : "")), h("p", { class: "hint" }, store.get("key", "") ? "This device is unlocked, so new subtitles load by themselves." : "Unlock this device and subtitles load by themselves."), h("p", { class: "row start" }, unlockButton("cta ghost"), fileButton("Open subtitle file", "cta ghost")));
  return [h("div", { class: "bar" }, h("h1", {}, "Library")), tabs, out, file, ...(fs.length ? [h("h2", { class: "sec" }, "Following"), h("div", { class: "chans" }, fs.map(chanRow))] : [])];
}
function pageAbout() {
  const a = (t, href) => h("a", { href, target: "_blank", rel: "noopener" }, t);
  const keys = [["↓  J  N", "Next video"], ["↑  K  P", "Previous video"], ["Space", "Pause or play"], ["←  →", "Back or forward 10 seconds"], ["0 – 9", "Jump to 0%–90%"], ["M", "Mute"], ["L", "Like"], ["S", "Save"], ["F or T", "Full screen"], ["R", "Fresh feed"], ["C", "Subtitles"], ["/", "Search"]];
  return [h("div", { class: "bar" }, h("h1", {}, "About")), h("div", { class: "prose" },
    h("p", {}, `FrenchTok is a feed for learning French by watching. It holds ${plural(V.length, "video")} from ${plural(CH.length, "channel")} chosen by hand on YouTube and TikTok, from complete beginner to near-native. New videos arrive every week.`),
    h("h2", { class: "sec" }, "Finding your level"),
    h("p", {}, "Leave it on all levels, or pick one with the button at the top left. While you watch, tap Too easy or Too hard and the next videos move with you. You learn most when you follow the story but still meet a few new words."),
    h("p", {}, "Levels are estimates. They come from the video’s title when it states one, and otherwise from what that channel is usually like."),
    h("h2", { class: "sec" }, "How videos are chosen"),
    h("p", {}, "Better channels come up more often. From each one, two videos are drawn and the more-watched one wins. Sleep-learning, giant phrase lists, promotions, live streams and grim news stories are filtered out by title, so a few may slip through."),
    h("h2", { class: "sec" }, "Subtitles and speed"),
    h("p", {}, "The Words tab shows videos where every French word has its sound and its English underneath. Tap a word to pause and see more meanings. The subtitles are locked: they load only on devices that have opened your unlock link. The highlight is approximate because some videos only have times for whole lines."),
    h("p", {}, "Under each French word, in gold, is how it sounds, in the International Phonetic Alphabet and the standard French of France. A sound is shown only when two dictionaries agree or it was checked by hand; words we could not confirm, mostly names and English words, have none. The mark ‿ means the last letter is said together with the next word. A slash, as in ply / plys, means both exist and the subtitles don’t show which was said. A speaker, above all from Québec, may say it differently, so trust your ear."),
    h("p", {}, "Sounds are built from ", a("Lexique 3.83", "http://www.lexique.org/"), ", the French ", a("Wiktionnaire", "https://fr.wiktionary.org/"), " and ", a("WikiPron", "https://github.com/CUNY-CL/wikipron"), ". The list in say.json is shared under ", a("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"), "."),
    h("p", {}, "Subs shows French subtitles on YouTube videos that have them. More offers speeds from 0.5× to 2× and how many times each video plays. TikTok clips have no speed control."),
    h("h2", { class: "sec" }, "On the video"),
    h("ul", {}, h("li", {}, "Swipe up or down to change video"), h("li", {}, "Tap to pause, double-tap to like"), h("li", {}, "Press and hold to play at 2×"), h("li", {}, "Drag the line at the bottom to move through the video")),
    h("h2", { class: "sec" }, "Keyboard"),
    h("dl", { class: "keys" }, keys.flatMap(([k, t]) => [h("dt", {}, h("kbd", {}, k)), h("dd", {}, t)])),
    h("h2", { class: "sec" }, "Your data"),
    h("p", {}, "Likes, saves, follows and history stay in this browser. There is no account and no tracking by this site. Videos play in YouTube’s and TikTok’s own players."))];
}

// ---------- routes ----------
function route() {
  const x = location.hash.replace(/^#\/?/, ""), [p, qs] = x.split("?"), [name, arg] = p.split("/");
  if (name === "c" && CH[+arg]) return { name: "channel", c: CH[+arg] };
  if (name === "v" && byId.has(arg)) return { name: "video", v: byId.get(arg) };
  if (name === "search" || name === "explore") return { name: "explore", q: new URLSearchParams(qs || "").get("q") || "" };
  if (["following", "shorts", "words", "library", "about"].includes(name)) return { name };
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
    document.title = (r.c ? r.c.name : { explore: "Explore", library: "Library", about: "About" }[r.name]) + " · FrenchTok";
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
      else { seen.add(r.v.id); f = feeds.list = makeFeed("list", wordsFirst(() => true), { label: "Shared video", mix: true, vid: r.v.id, items: [r.v] }); }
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
  document.title = `${v.title} · FrenchTok`; progressAt = cmdAt = performance.now();
  if (live) { if (want) call("playVideo"); } else enterVideo(v, 0);
}
function syncTabs() {
  const list = feed.kind === "list"; $("#tabs").hidden = list; $("#listhead").hidden = !list; $("#listname").textContent = feed.label || "";
  document.querySelectorAll("[data-tab]").forEach(a => a.dataset.tab === feed.kind ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  $("#top [data-act=filters]").hidden = list;
}
function syncNav(r) {
  document.querySelectorAll("#nav [data-nav]").forEach(a => a.dataset.nav === r.name || (a.dataset.nav === "foryou" && document.body.dataset.layout !== "wide" && ["following", "shorts", "words"].includes(r.name)) ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
}
function paintNavChans() {
  const mine = CH.filter(c => follows.has(c.name)), list = mine.length ? mine : CH.filter(c => c.tier === "S" && c.kind === "learn");
  $("#navchans").replaceChildren(h("p", {}, mine.length ? "Following" : "Good places to start"), ...list.map(c => h("a", { href: "#/c/" + c.i }, disc(c), h("span", {}, c.name))));
}
addEventListener("hashchange", async e => { const m = /^#\/unlock\/([\w-]{43})/.exec(location.hash); if (!m) return; e.stopImmediatePropagation(); history.replaceState(null, "", "#/words"); await useKey(m[1]); render(); }, true);
let navs = 0;                    // steps taken inside the site, so Back never leaves it
addEventListener("hashchange", () => { navs++; render(); });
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
  try { await Promise.all([loadCatalog(), loadWords()]); }
  catch { box.replaceChildren(h("p", {}, "The video list couldn’t be loaded. Check your connection and try again."), h("button", { type: "button", class: "cta", onclick: start }, "Try again")); return; }
  box.hidden = true; paintDot(); paintSound(); paintNavChans(); loadApi(); render();
}
start();
