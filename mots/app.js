"use strict";
/* MotTok: French words, one per screen, with picture, sound, meaning and (for many) ten examples, in two tabs; a tab of videos with a subtitle for every word (videos.js), and a tab with every word in one table (table.js). Data: scripts/mots/build.py.
   index.json lists the words; c/N.json holds the examples, p/N.json the pictures and s/N.json the recordings of each group of 50, by card id. */
const $ = s => document.querySelector(s), feedEl = $("#feed"), sheet = $("#sheet"), FR = "fr-CA";
function h(tag, props, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v); else el.setAttribute(k, v);
  }
  el.append(...kids.flat().filter(x => x != null && x !== "")); return el;
}
function icon(name) {
  const ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), u = document.createElementNS(ns, "use");
  s.setAttribute("aria-hidden", "true"); u.setAttribute("href", "#i-" + name); s.append(u); return s;
}
const store = { get: (k, d) => { try { return JSON.parse(localStorage.getItem("mots:" + k)) ?? d; } catch { return d; } }, set: (k, v) => { try { localStorage.setItem("mots:" + k, JSON.stringify(v)); } catch {} } };
const calm = matchMedia("(prefers-reduced-motion: reduce)");

let I = null, E = [], cards = [], active = -1, H = 0, tab = "";          // E: the words of the open tab; i is a word's place in index.json
const shown = new Map();                                       // which example each word is on
const groups = {};
/* one group of 50 words; a failed load is forgotten, so that the next look tries again */
function group(kind, k) {
  const e = E[k], n = Math.floor(e.i / I.shard), name = `${kind}/${n}.json`;
  groups[name] ||= fetch(name).then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }).catch(x => { delete groups[name]; throw x; });
  return groups[name].then(d => {
    const got = d[e.id]; if (got) return got;
    /* The words were updated after this page was opened: start again with the new list, at the same word. Once a minute at most. */
    delete groups[name];
    if (kind !== "s" && Date.now() - (+sessionStorage.getItem("mots:moved") || 0) > 6e4) { sessionStorage.setItem("mots:moved", Date.now()); location.reload(); }
    throw new Error("updated");
  });
}

// ---------- French text: *the word* and [the structure] ----------
function marked(s) {
  const out = []; let run = "", star = false, box = false;
  const push = () => { if (run) out.push(star || box ? h(star ? "b" : "span", { class: box ? "st" : null }, run) : run); run = ""; };
  for (const c of s) { if (c === "*") { push(); star = !star; } else if (c === "[") { push(); box = true; } else if (c === "]") { push(); box = false; } else run += c; }
  push(); return out;
}
const plain = s => s.replace(/[*[\]]/g, "");
function structure([, , code, own]) {
  const g = I.grammar[code];
  return h("div", { class: "gr" }, h("p", { class: "name" }, h("span", { class: "st" }, g ? g[0] : own)), g ? h("p", { class: "why" }, own ? h("b", {}, own + ". ") : null, g[1]) : null);
}
const example = x => [x[2] || x[3] ? structure(x) : null, h("p", { class: "fr", lang: "fr" }, marked(x[0])), h("p", { class: "en" }, x[1])];

// ---------- a card ----------
const gender = e => /^noun[^;(]* m/.test(e.pos.replace(",", "")) ? "m" : /^noun/.test(e.pos) ? "f" : "o";
/* The feminine: a row with its own sound when there is a separate form, otherwise a few words after the part of speech. */
const noFem = e => { const f = e.f; return !f?.k ? null : f.k === "=" ? "Same in the feminine" : f.k === "-" ? "No feminine form" : f.k === "+" ? "Used for a woman too" : `For a female: ${e.w} femelle`; };
const femNote = e => e.f?.n ? h("span", { class: "fn" }, e.f.n) : null;
const fem = e => !e.f ? null : e.f.w ? h("div", { class: "fem" }, h("button", { type: "button", class: "f", "aria-label": `Hear the feminine, ${e.f.w}`, onclick: () => speak(e.f.w) }, h("span", {}, "Feminine"), h("b", { lang: "fr" }, e.f.w), h("span", { class: "ipa", lang: "fr-fonipa" }, `/${e.f.say}/`), icon("sound")), femNote(e)) : e.f.n ? h("div", { class: "fem" }, femNote(e)) : null;
function card(s, k) {
  const e = E[k], pic = h("div", { class: "pic" }), ex = h("div", { class: "ex" });
  s.replaceChildren(h("div", { class: "in" }, e.p ? pic : null,
    h("div", { class: "side" },
      h("div", { class: "top" },
        h("div", { class: "word" }, h("h1", { lang: "fr" }, e.w), h("button", { type: "button", class: "round", "aria-label": `Hear ${e.w}`, onclick: () => hearWord(k) }, icon("sound"))),
        h("p", { class: "say" }, e.say ? h("span", { lang: "fr-fonipa" }, `/${e.say}/`) : null, h("span", {}, e.pos), noFem(e) ? h("span", { class: "nf" }, noFem(e)) : null),
        fem(e),
        h("p", { class: "mean" }, e.en)),
      e.nx ? null : ex,
      e.nx ? h("div", { class: "bar" }, h("button", { type: "button", class: "pill", onclick: () => allSheet(k, []) }, "Credits")) : null)));
  if (e.nx) fit(s);
  if (e.p) group("p", k).then(src => { if (src && s.contains(pic)) pic.replaceChildren(h("img", { src, alt: e.p.alt || "", draggable: "false" }), e.p.hint ? h("span", {}, "Suggests the idea") : null); }).catch(() => {});
  if (!e.nx) group("c", k).then(list => { if (s.contains(ex)) turn(ex, k, list); }).catch(() => { ex.replaceChildren(h("p", { class: "en" }, "Couldn’t load the examples."), h("button", { type: "button", class: "pill", onclick: () => card(s, k) }, "Try again")); });
}
function turn(ex, k, list, d = 0) {
  const j = ((shown.get(k) || 0) + d + list.length) % list.length; shown.set(k, j);
  const go = n => () => { turn(ex, k, list, n); ex.querySelector(n < 0 ? "[data-go=prev]" : "[data-go=next]").focus({ preventScroll: true }); };
  ex.replaceChildren(h("div", { class: "one", "aria-live": d ? "polite" : null }, example(list[j])),
    h("div", { class: "bar" },
      h("button", { type: "button", class: "round", "data-go": "prev", "aria-label": "Previous example", onclick: go(-1) }, icon("prev")),
      h("span", { class: "num" }, `${j + 1} of ${list.length}`),
      h("button", { type: "button", class: "round", "data-go": "next", "aria-label": "Next example", onclick: go(1) }, icon("next")),
      h("button", { type: "button", class: "pill", onclick: () => speak(plain(list[j][0])) }, icon("sound"), "Hear"),
      h("button", { type: "button", class: "pill", onclick: () => allSheet(k, list) }, `All ${list.length}`)));
  fit(ex.closest(".card"));
}
/* Long examples get smaller text before anything is cut. */
function fit(s) {
  const f = s?.querySelector(".side"); if (!f) return;
  for (const [z, p] of s.classList.contains("nx") ? [[1, 58], [1, 48], [.92, 40], [.85, 32], [.78, 25], [.7, 20], [.6, 13]] : [[1, 34], [.92, 34], [.92, 25], [.85, 25], [.85, 17], [.78, 17], [.7, 17], [.62, 13], [.56, 12], [.48, 11.5]]) { s.style.setProperty("--z", z); s.style.setProperty("--p", p + "%"); if (f.scrollHeight <= f.clientHeight + 1) return; }
}

// ---------- moving ----------
const AT = { words: "at", other: "at:other" };
function setActive(k, jump) {
  k = Math.max(0, Math.min(E.length - 1, k)); if (jump) feedEl.scrollTo({ top: k * H, behavior: "instant" });
  if (k !== active) hush();
  const was = active; active = k;
  for (const j of new Set([was, k].flatMap(a => [-2, -1, 0, 1, 2].map(d => a + d)))) { const s = cards[j]; if (!s) continue; const near = Math.abs(j - k) <= 2; if (near && !s.firstChild) card(s, j); else if (!near && s.firstChild) s.replaceChildren(); s.inert = j !== k; }
  $("#guide").hidden = false; $("#count").replaceChildren(icon("list"), `${(k + 1).toLocaleString("en")} / ${E.length.toLocaleString("en")}`); document.title = `${E[k].w} · MotTok`; store.set(AT[tab], E[k].id);
}
const step = d => feedEl.scrollTo({ top: Math.max(0, Math.min(E.length - 1, active + d)) * H, behavior: calm.matches ? "instant" : "smooth" });
feedEl.addEventListener("scroll", () => { if (!H || feedEl.clientHeight !== H) return; const k = Math.round(feedEl.scrollTop / H); if (k !== active) setActive(k); }, { passive: true });
new ResizeObserver(() => { if (!E.length || !feedEl.clientHeight) return; H = feedEl.clientHeight; cards.forEach(fit); if (active >= 0) feedEl.scrollTo({ top: active * H, behavior: "instant" }); }).observe(feedEl);
/* swipe sideways for the next example */
let from = null;
feedEl.addEventListener("pointerdown", e => from = e.pointerType === "mouse" ? null : [e.clientX, e.clientY]);
feedEl.addEventListener("touchend", e => { const t = e.changedTouches[0]; if (!from) return; const x = t.clientX - from[0], y = t.clientY - from[1]; from = null; if (Math.abs(x) > 50 && Math.abs(x) > 2 * Math.abs(y)) cards[active].querySelector(x < 0 ? "[data-go=next]" : "[data-go=prev]")?.click(); }, { passive: true });

// ---------- sound: a person's recording of the word where there is one, otherwise the device's French voice ----------
let player = null;
function hush() { player?.pause(); player = null; if ("speechSynthesis" in window) speechSynthesis.cancel(); }
function voice() {
  const all = speechSynthesis.getVoices().filter(v => /^fr/i.test(v.lang)), want = store.get("accent", FR), good = v => /premium|enhanced|natural|google/i.test(v.name) ? 1 : 0;
  return all.sort((a, b) => (b.lang.replace("_", "-") === want) - (a.lang.replace("_", "-") === want) || good(b) - good(a))[0];
}
function speak(t) {
  hush(); if (!("speechSynthesis" in window)) return say("This browser has no voice for French.");
  const u = new SpeechSynthesisUtterance(t), v = voice(); if (v) u.voice = v; u.lang = v ? v.lang : store.get("accent", FR); u.rate = .9; speechSynthesis.speak(u);
}
async function hearWord(k) {
  const e = E[k]; hush();
  if (e.v) try { const src = await group("s", k); if (src) { player = new Audio(src); await player.play(); return; } } catch {}
  speak(e.w);
}
let noteT = 0;
function say(t) { const n = $("#note"); n.className = "toast"; n.textContent = t; clearTimeout(noteT); noteT = setTimeout(() => n.textContent = "", 4000); }

// ---------- sheets ----------
function openSheet(title, ...kids) {
  sheet.replaceChildren(h("div", { class: "x" }, title, h("button", { type: "button", "aria-label": "Close", onclick: () => sheet.close() }, icon("close"))), ...kids.flat().filter(Boolean));
  sheet.showModal(); sheet.scrollTop = 0;
}
sheet.addEventListener("click", e => { if (e.target === sheet) sheet.close(); });
sheet.addEventListener("close", hush);
const link = (t, url) => /^https:\/\//.test(url || "") ? h("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, t) : t;
function allSheet(k, list) {
  const e = E[k], by = [];
  if (e.p?.url) by.push(h("p", {}, "Photo: ", link(e.p.by || "source", e.p.url), `, ${e.p.lic}, from Wikimedia Commons. Made smaller here.`));
  else if (e.p) by.push(h("p", {}, "Picture: ", link(e.p.alt ? `“${e.p.alt}”` : "drawing", `https://arasaac.org/pictograms/en/${e.p.n}`), " by Sergio Palao for ARASAAC (arasaac.org), property of the Government of Aragon, CC BY-NC-SA. Made smaller here."));
  if (e.v) by.push(h("p", {}, "Voice: ", link(e.v.by || "source", e.v.url), e.v.lic ? `, ${e.v.lic}` : null));
  openSheet(h("h2", { lang: "fr", class: gender(e) }, e.w), h("p", { class: "mean" }, e.en), noFem(e) ? h("p", { class: "nf" }, noFem(e)) : null, fem(e),
    list.map(x => h("section", {}, example(x), h("button", { type: "button", class: "pill", onclick: () => speak(plain(x[0])) }, icon("sound"), "Hear"))),
    h("footer", {}, h("p", {}, list.length ? "The meanings and examples were written by Claude and checked with a grammar program, not by a teacher." : "The word, its meaning and its feminine were written by Claude and checked with a dictionary program, not by a teacher."), by));
}
const flat = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/’/g, "'").replace(/œ/g, "oe");
function listSheet() {
  const box = h("div", { class: "list" }), find = h("input", { type: "search", placeholder: "French or English", "aria-label": "Search the words", autocomplete: "off", oninput: () => fill() });
  const accent = h("select", { "aria-label": "Accent of the device voice", onchange: e => { store.set("accent", e.target.value); speak("Bonjour, ça va bien ?"); } }, [["fr-CA", "Canadian voice"], ["fr-FR", "French voice"]].map(([v, t]) => h("option", { value: v, selected: v === store.get("accent", FR) ? "" : null }, t)));
  const keys = E.map(e => flat(`${e.w} ${e.f?.w || ""} ${e.en}`));
  function fill() {
    const q = flat(find.value.trim()), rows = []; let theme = "";
    E.forEach((e, i) => {
      if (q && !keys[i].includes(q)) return;
      if (e.t !== theme) rows.push(h("h3", {}, theme = e.t));
      rows.push(h("button", { type: "button", class: "go", "aria-current": i === active ? "true" : null, onclick: () => { sheet.close(); setActive(i, true); } }, h("b", { lang: "fr", class: gender(e) }, e.w), h("span", {}, e.en)));
    });
    box.replaceChildren(...rows.length ? rows : [h("p", { class: "none" }, "No word in this tab matches.")]);
  }
  const themes = h("select", { "aria-label": "Go to a topic", onchange: e => { const i = E.findIndex(x => x.t === e.target.value); if (i >= 0) { sheet.close(); setActive(i, true); } } }, h("option", { value: "" }, "Topics"), [...new Set(E.map(e => e.t))].map(t => h("option", { value: t }, t)));
  fill(); openSheet(h("h2", {}, tab === "other" ? "Other words" : "TEF words"), h("div", { class: "tools" }, find, themes, accent), box);
  box.querySelector("[aria-current]")?.scrollIntoView({ block: "center" });
}
// ---------- the study guide: guide.json sorts the resources by exam part, by stage and into a week ----------
let guide = null;
async function guideSheet() {
  try { guide ||= await fetch("guide.json").then(r => { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }); } catch { return say("Couldn’t load the guide. Try again."); }
  const R = guide.resources, body = h("div", { class: "guide" }), word = s => s[0].toUpperCase() + s.slice(1);
  const show = id => { view("skills"); const el = body.querySelector(`#r-${id}`); el.scrollIntoView({ block: "center" }); el.focus({ preventScroll: true }); };
  const res = id => { const x = R[id]; return h("section", { id: "r-" + id, tabindex: "-1" },
    h("h4", {}, x.name, x.added ? h("i", {}, "Added") : null), h("p", { class: "tag" }, `${x.level} · ${x.cost}`),
    h("p", {}, x.does), h("p", { class: "en" }, x.use), x.note ? h("p", { class: "warn" }, x.note) : null,
    x.links.length ? h("p", { class: "links" }, x.links.map(([t, u]) => link(t, u))) : null); };
  const row = ([id, t]) => h("button", { type: "button", class: "go", onclick: () => show(id) }, h("b", {}, R[id].name), h("span", {}, word(t)));
  const marks = name => { const x = guide.exams[name]; return h("div", {}, h("table", {}, h("thead", {}, h("tr", {}, [`${name}: lowest score for NCLC`, "7", "8", "9"].map(t => h("th", { scope: "col" }, t)))),
    h("tbody", {}, x.rows.map(([s, a, b, c, how]) => h("tr", {}, h("th", { scope: "row" }, s, h("span", {}, how)), [a, b, c].map(v => h("td", {}, v)))))), h("p", { class: "en" }, x.note, " ", link("Official table", guide.source))); };
  const copy = text => { const pre = h("pre", { tabindex: "0", "aria-label": "Prompt" }, text); return [pre, h("button", { type: "button", class: "pill", onclick: async e => { const b = e.currentTarget; try { await navigator.clipboard.writeText(text); b.textContent = "Copied"; } catch { getSelection().selectAllChildren(pre); b.textContent = "Selected: copy it now"; } } }, "Copy the prompt")]; };
  const tef = () => { const T = guide.tef; return [h("p", { class: "en" }, T.why), T.parts.map(x => [h("h3", {}, x.name), h("p", { class: "tag" }, x.how), h("p", {}, x.what), h("ol", {}, x.steps.map(s => h("li", {}, s))),
      x.train ? h("p", { class: "en" }, "Train: ", x.train) : null, x.note ? h("p", { class: "warn" }, x.note) : null,
      x.say ? h("div", { class: "phrases" }, x.say.map(([f, e]) => h("button", { type: "button", "aria-label": `Hear: ${f}`, onclick: () => speak(f) }, h("span", {}, h("b", { lang: "fr" }, f), h("span", {}, e)), icon("sound")))) : null]),
    T.prompts.map(([t, why, text]) => [h("h3", {}, t), h("p", { class: "en" }, why), copy(text)]),
    h("h3", {}, "TEF or TCF"), h("p", { class: "en" }, T.compare.why), h("dl", {}, T.compare.rows.map(([s, a, b]) => [h("dt", {}, s), h("dd", {}, h("b", {}, "TEF "), a), h("dd", {}, h("b", {}, "TCF "), b)]).flat()), h("p", {}, T.compare.end), marks("TCF Canada")]; };
  /* **key words** and _French_ in the tips */
  const rich = s => s.split(/(\*\*.+?\*\*)/).map(x => x.startsWith("**") ? h("mark", {}, fr(x.slice(2, -2))) : fr(x)).flat(), fr = s => s.split(/(_[^_]+_)/).map(x => x[0] === "_" ? h("i", { lang: "fr" }, x.slice(1, -1)) : x);
  const fold = (name, open, ...kids) => h("details", { open: open ? "" : null }, h("summary", {}, h("h3", {}, name)), ...kids);
  const tips = () => { const T = guide.tips, got = store.get("marks", {}), done = new Set(store.get("checks", [])), count = h("p", { class: "tag", role: "status" });
    const level = s => { const v = +got[s], n = T.floors[s].findLastIndex(x => x <= v); if (!got[s]) return ""; if (!(v >= 0 && v <= 699)) return "0 to 699 only"; const next = T.floors[s][n + 1], now = n < 0 ? "Below NCLC 4" : `NCLC ${n + 4}`; return next ? `${now}, ${next - v} more for ${n + 5}` : now; };
    const marksIn = Object.keys(T.floors).map(s => { const o = h("output", {}, level(s)); return h("label", {}, h("span", {}, s), h("input", { type: "number", inputmode: "numeric", min: 0, max: 699, value: got[s], oninput: e => { got[s] = e.target.value; store.set("marks", got); o.textContent = level(s); } }), o); });
    const tally = () => { count.textContent = `${done.size} of ${T.checks.length} done`; }; tally();
    return [h("p", { class: "en" }, rich(T.why)), T.parts.map((p, i) => fold(p.name, !i, p.items.map(([k, a, b]) => k === "!" ? h("div", { class: "phrases" }, h("button", { type: "button", "aria-label": `Hear: ${a.replaceAll("**", "")}`, onclick: () => speak(a.replaceAll("**", "")) }, h("span", {}, h("span", { lang: "fr", class: "say1" }, rich(a)), h("span", {}, b)), icon("sound")))
      : k === "?" ? h("div", { class: "pair" }, h("b", {}, fr(a)), h("span", {}, rich(b))) : h("p", { class: "tip" }, rich(a), k === "+" ? h("i", { class: "ok" }, "Official") : null)))),
      fold("What is my NCLC?", false, h("p", { class: "en" }, "Type your scores out of 699. They stay on this device."), h("div", { class: "marks" }, marksIn), h("p", { class: "en" }, rich(T.floorNote))),
      fold("Checklist", false, count, T.checks.map((c, i) => h("label", { class: "check" }, h("input", { type: "checkbox", checked: done.has(i) ? "" : null, onchange: e => { e.target.checked ? done.add(i) : done.delete(i); store.set("checks", [...done]); tally(); } }), h("span", {}, rich(c)))))]; };
  const views = { tef: ["TEF", tef], tips: ["Key tips", tips], skills: ["By skill", () => guide.skills.map(([t, why, ids]) => [h("h3", {}, t), why ? h("p", { class: "en" }, why) : null, ids.map(res)])],
    stages: ["By stage", () => guide.stages.map(([t, why, l]) => [h("h3", {}, t), h("p", { class: "en" }, why), l.map(row)])],
    week: ["Weekly plan", () => [h("p", { class: "en" }, "A suggested routine for stage 2, about an hour a day. Change it to fit your week."), guide.week.map(([t, l]) => [h("h3", {}, t), l.map(row)])]] };
  views.cards = ["Make cards", () => { const c = guide.cards, note = h("p", { class: "en", role: "status" });
    const topic = h("select", { "aria-label": "Topic for the Anki file" }, [...new Set(E.map(e => e.t))].map(t => h("option", { value: t, selected: t === "Idioms and set phrases" ? "" : null }, t)));
    return [h("p", { class: "en" }, c.why), h("h3", {}, "Good cards"), h("ul", {}, c.rules.map(x => h("li", {}, x))),
      h("h3", {}, "Ready-made from MotTok"), h("p", { class: "en" }, "A file for Anki with each word or phrase of a topic, its meaning and, where the card has examples, one of them. Do steps 1 to 4 below first, then import it."), h("div", { class: "tools" }, topic, h("button", { type: "button", class: "pill", onclick: () => ankiFile(topic.value, note) }, "Download for Anki")), note,
      h("h3", {}, "Your own, with AI"), h("ol", {}, c.setup.map(x => h("li", {}, x))),
      copy(c.prompt)]; }];
  const tabs = h("div", { class: "tabs", role: "group", "aria-label": "Sort the guide" }, Object.entries(views).map(([k, [t]]) => h("button", { type: "button", class: "pill", "data-v": k, onclick: () => view(k) }, t)));
  function view(k) { store.set("guide", k); for (const b of tabs.children) b.setAttribute("aria-pressed", b.dataset.v === k); body.replaceChildren(...views[k][1]().flat(9).filter(Boolean)); }
  const first = store.get("guide", "tef"); view(views[first] ? first : "tef");
  openSheet(h("h2", {}, "TEF guide, NCLC 7 to 9"), marks("TEF Canada"), tabs, body,
    h("footer", {}, h("p", {}, `Prices and scores looked up on ${guide.checked}; a few sites could not be opened to check them. “Added” marks what wasn’t in your list. The order and the weekly plan are Claude’s suggestions, not an official programme.`)));
}
/* the words of one topic as a file for Anki; the columns fit the note type described in the guide */
const quoted = s => `"${s.replace(/"/g, '""')}"`;
async function ankiFile(topic, note) {
  note.textContent = "Preparing the file.";
  try {
    const rows = await Promise.all(E.map((e, k) => [e, k]).filter(([e]) => e.t === topic).map(async ([e, k]) => { const x = e.nx ? ["", ""] : (await group("c", k))[0]; return [e.w, e.en, plain(x[0]), x[1]].map(quoted).join(","); }));
    const url = URL.createObjectURL(new Blob([["#separator:Comma", "#html:false", "#notetype:Expressions", "#deck:NCLC expressions", "#columns:Expression,English,Example,Translation", ...rows].join("\n") + "\n"], { type: "text/csv" }));
    h("a", { href: url, download: `mottok-${flat(topic).replace(/[^a-z]+/g, "-")}.csv` }).click(); setTimeout(() => URL.revokeObjectURL(url), 60000);
    note.textContent = `${rows.length} cards in the file.`;
  } catch { note.textContent = "Couldn’t make the file. Try again."; }
}
$("#guide").addEventListener("click", guideSheet);
$("#count").addEventListener("click", () => tab === "videos" ? videoList() : listSheet());
document.addEventListener("keydown", e => {
  if (!E.length || sheet.open || e.ctrlKey || e.metaKey || e.altKey) return;
  if (tab === "videos") return videoKey(e);
  if (tab === "table") return;
  const d = { ArrowDown: 1, PageDown: 1, j: 1, ArrowUp: -1, PageUp: -1, k: -1 }[e.key];
  if (d) { e.preventDefault(); step(d); }
  else if (e.key === "ArrowRight" || e.key === "ArrowLeft") cards[active].querySelector(e.key === "ArrowRight" ? "[data-go=next]" : "[data-go=prev]")?.click();
  else if (e.key === " " && !e.target.closest("button")) { e.preventDefault(); hearWord(active); }
});

// ---------- the tabs ----------
const DECK = { words: e => !e.o, other: e => e.o };
async function openTab(t) {
  hush(); stopVideo(); store.set("tab", tab = t);
  for (const b of document.querySelectorAll("#tabs button")) b.setAttribute("aria-pressed", b.dataset.t === t);
  feedEl.hidden = t === "videos" || t === "table"; vfeed.hidden = t !== "videos"; tableEl.hidden = t !== "table"; $("#guide").hidden = $("#count").hidden = t === "table"; if (t !== "table") closeTable(); $("#count").setAttribute("aria-label", t === "videos" ? "All videos" : "All words");
  if (t === "videos") return openVideos();
  if (t === "table") return openTable();
  E = I.entries.filter(DECK[t]); shown.clear(); active = -1; $("#note").textContent = "";
  cards = E.map(e => { const s = h("section", { class: `card ${gender(e)}${e.nx ? " nx" : ""}` }); s.inert = true; return s; }); feedEl.replaceChildren(...cards); H = feedEl.clientHeight;
  const at = store.get(AT[t], ""); setActive(Math.max(0, E.findIndex(e => e.id === at)), true);
}
$("#tabs").addEventListener("click", e => { const t = e.target.closest("button")?.dataset.t; if (t && t !== tab) openTab(t); });

(async () => {
  try {
    const r = await fetch("index.json", { cache: "no-cache" }); if (!r.ok) throw new Error("HTTP " + r.status);
    I = await r.json(); if (!I.entries.length) throw new Error("empty"); I.entries.forEach((e, i) => e.i = i);
    E = I.entries.filter(DECK.words); $("#tabs").hidden = false; const t = store.get("tab", "words"); await openTab(t === "videos" || t === "table" || DECK[t] ? t : "words");
    document.fonts.ready.then(() => cards.forEach(fit)); if ("speechSynthesis" in window) speechSynthesis.getVoices();
  } catch (e) { console.error(e); $("#note").textContent = "Couldn’t load the words. Reload to try again."; }
})();
