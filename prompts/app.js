/* One prompt per screen. prompts.json lists them all; a long prompt's text is in t/ID.json, the short ones are in research.json.
   prompts/build.mjs makes all three. What is typed stays in this tab. */
(() => {
const $ = id => document.getElementById(id), feed = $("feed"), list = $("list");
const el = (t, p = {}, ...k) => { const e = Object.assign(document.createElement(t), p); e.append(...k.filter(x => x != null && x !== false)); return e; };
const get = f => fetch(f, { cache: "no-cache" }).then(r => { if (!r.ok) throw r; return r.json(); });
const once = (m => f => m[f] ??= get(f).catch(e => { delete m[f]; throw e; }))({});
const LOOK = { Core: "core", "Follow-up": "core", "Add-on": "addon", Reading: "make", "Research and stories": "make" };
const FIRST = { Core: "Core prompt", "Add-on": "Add-on for a core prompt", "Follow-up": "Follow-up", Reading: "Reading", "Research and stories": "Research and stories" };
const look = p => LOOK[p.group] || "look";
let all = [], byId = {}, terms, focus;

// the topic is shared by every research prompt
const topic = { en: "", zh: "", focus: "" };
try { Object.assign(topic, JSON.parse(sessionStorage.getItem("prompts:topic"))); } catch {}

const fill = (t, enc = x => x) => {
  const en = topic.en.trim() || topic.zh.trim(), zh = topic.zh.trim() || en;
  const v = { en: en || "[TOPIC]", zh: zh || "[中文主题]", focus: topic.focus.trim() || focus };
  return t.replace(/\{(en|zh|focus)\}/g, (_, k) => enc(v[k]));
};
// a long prompt with its fields filled in, exactly as the original page puts it together
function put(p, parts, val, extra) {
  const v = (p.fields || []).map((f, i) => f.raw ? val[i] || f.blank : (val[i] || "").trim() || f.blank);
  let s = parts;
  if (p.guard) {      // the markers around a pasted text must not occur in it
    let n = ""; while (v[0].includes(`<<<BEGIN SOURCE${n}>>>`) || v[0].includes(`<<<END SOURCE${n}>>>`)) n += "X";
    s = parts.map(x => typeof x === "string" ? x.replaceAll("SOURCE>>>", `SOURCE${n}>>>`) : x);
  }
  let t = s.map(x => x === -1 ? extra : typeof x === "number" ? v[x] : x).join("");
  if (p.prune) t = t.split("\n\n").filter((x, n, a) => x !== "" && a[n + 1] !== "").join("\n\n");
  return p.guard ? t : t.trim();
}
const paint = t => {
  t = t.replaceAll("**", "");      // on screen only
  const out = []; let i = 0;
  for (const m of t.matchAll(terms)) { out.push(t.slice(i, m.index), el("span", { className: m[1] ? "w" : m[2] ? "e" : "k", textContent: m[0] })); i = m.index + m[0].length; }
  return [...out, t.slice(i)];
};
function draw(box, text) {
  const out = document.createDocumentFragment(); let kin = null;
  for (const line of text.split("\n")) {
    if (!line || line === "---") continue;
    if (/^\| .* \|$/.test(line)) {
      if (/^\|[ -|]*\|$/.test(line)) continue;
      const head = kin?.tagName !== "TABLE"; if (head) out.append(kin = el("table"));
      kin.append(el("tr", {}, ...line.slice(2, -2).split(" | ").map(x => el(head ? "th" : "td", {}, ...paint(x))))); continue;
    }
    const li = /^- /.test(line) ? "ul" : /^\d+\. /.test(line) ? "ol" : "", bare = line.replace(/^(#+ |- |\d+\. )/, "");
    if (!li) { kin = null; out.append(el(/^#{1,2} /.test(line) ? "h3" : /^#/.test(line) ? "h4" : "p", {}, ...paint(bare))); continue; }
    if (kin?.tagName !== li.toUpperCase()) { out.append(kin = el(li)); if (li === "ol") kin.start = parseInt(line); }
    kin.append(el("li", {}, ...paint(bare)));
  }
  box.replaceChildren(out);
}
async function copy(b, text) {
  try { await navigator.clipboard.writeText(text); }
  catch {
    const a = el("textarea", { value: text }); b.after(a); a.select(); const ok = document.execCommand("copy"); a.remove();
    if (!ok) { b.textContent = "Couldn’t copy. Try again."; return; }
  }
  b.dataset.name ??= b.textContent; b.textContent = "Copied"; clearTimeout(b.t); b.t = setTimeout(() => b.textContent = b.dataset.name, 1600);
}
const area = (label, p) => { const t = el("textarea", { rows: 1, ...p }); return [el("label", {}, label, t), t]; };
const toggle = (name, panel) => { panel.hidden = true; const b = el("button", { type: "button", className: "sub", textContent: name, onclick: () => { panel.hidden = !panel.hidden; b.setAttribute("aria-expanded", !panel.hidden); grow(b); } }); b.setAttribute("aria-expanded", false); return b; };
// an opened panel may need more than one screen
const grow = x => { const c = x.closest(".card"); if (c.querySelector(".panel:not([hidden])")) c.classList.add("tall"); else c.classList.remove("tall"); c.classList.toggle("open", c.classList.contains("tall") || c.classList.contains("full")); fit(c); };
const fit = c => { const r = c.querySelector(".read"), t = c.querySelector(".text"); if (!t) return; const full = c.classList.contains("full"), clipped = !full && (t.scrollHeight > t.clientHeight + 4 || t.dataset.part); r.classList.toggle("cut", !!clipped); c.querySelector(".all").hidden = !clipped && !full; };

const topics = new Set();      // the topic boxes and texts on screen, kept in step
const LONG = 3500;
async function build(card) {
  if (card.dataset.done) return; card.dataset.done = 1;
  const p = byId[card.id], research = p.id[0] === "r";
  let parts, links = [];
  try { if (research) { const r = (await once("research.json"))[p.id]; parts = [r.text]; links = r.links; } else ({ parts } = await once(`t/${p.id}.json`)); }
  catch { delete card.dataset.done; card.replaceChildren(el("p", { textContent: "Couldn’t load this prompt." }), el("button", { type: "button", className: "sub", textContent: "Try again", onclick: () => build(card) })); return; }
  const val = [], extras = new Set(), text = el("div", { className: "text" }), read = el("div", { className: "read" });
  let addons = "";
  const now = () => research ? fill(parts[0]) : put(p, parts, val, addons);
  const show = () => {
    let t = now(); const full = card.classList.contains("full");
    delete text.dataset.part;
    if (!full && t.length > LONG) { t = t.slice(0, t.lastIndexOf("\n", LONG)); text.dataset.part = 1; }
    draw(text, t); fit(card);
  };
  const more = el("button", { type: "button", className: "sub all", hidden: true, textContent: "Read it all", onclick: () => {
    const full = card.classList.toggle("full"); card.classList.toggle("open", full || card.classList.contains("tall")); more.textContent = full ? "Show less" : "Read it all"; show(); if (!full) card.scrollIntoView(); } });
  read.append(text, more);
  const fields = el("div", { className: "fields" }), row = el("div", { className: "do" }), panels = [];
  row.append(el("button", { type: "button", className: "copy", textContent: "Copy prompt", onclick: e => copy(e.currentTarget, now()) }));

  if (research) {
    const boxes = {}, a = el("div", { className: "panel" });
    const put1 = (k, label, hint) => { const [l, t] = area(label, { value: topic[k], placeholder: hint }); boxes[k] = t;
      t.oninput = () => { topic[k] = t.value; try { sessionStorage.setItem("prompts:topic", JSON.stringify(topic)); } catch {} topics.forEach(f => f()); }; return l; };
    fields.append(el("div", { className: "pair" }, put1("en", "Topic", "Singapore port"), put1("zh", "In Chinese", "新加坡港")), put1("focus", "Finding to test", "Optional"));
    const sync = () => { for (const k in boxes) if (boxes[k].value !== topic[k]) boxes[k].value = topic[k];
      const ready = topic.en.trim() || topic.zh.trim();
      a.replaceChildren(...(ready ? links.map(([n, u]) => el("a", { href: fill(u, encodeURIComponent), target: "_blank", rel: "noopener noreferrer", textContent: fill(n) })) : [el("p", { textContent: "Type a topic first. Opening a search sends it to that site." })])); show(); };
    topics.add(sync); row.append(toggle(`${links.length} searches`, a)); panels.push(a); card.sync = sync;
  } else if (p.fields) {
    const rest = el("div", { className: "panel" });
    p.fields.forEach((f, i) => {
      let l, t;
      if (f.pick) { t = el("select", {}, ...f.pick.map(x => el("option", { textContent: x }))); l = el("label", {}, f.label, t); t.onchange = () => { val[i] = t.value; show(); }; }
      else { [l, t] = area(f.label, { rows: f.rows || 1, placeholder: f.hint || (/^\[/.test(f.blank) ? "" : f.blank) }); t.oninput = () => { val[i] = t.value; show(); }; }
      (i ? rest : fields).append(l);
    });
    if (p.fields.length > 1) { row.append(toggle(`${p.fields.length - 1} more fields`, rest)); panels.push(rest); }
  }
  if (parts.includes(-1)) {      // prompts 2 to 5 can be built into this one
    const a = el("div", { className: "panel" }), adds = all.filter(x => x.group === "Add-on");
    const read1 = async () => { const got = await Promise.all(adds.filter(x => extras.has(x.id)).map(x => once(`t/${x.id}.json`))); addons = got.map(x => x.parts.join("") + "\n\n").join(""); show(); };
    a.append(...adds.map(x => el("label", { className: "check" }, el("input", { type: "checkbox", onchange: async e => { const c = e.target; c.checked ? extras.add(x.id) : extras.delete(x.id); try { await read1(); } catch { extras.delete(x.id); c.checked = false; } } }), x.title)));
    row.append(toggle("Add checks", a)); panels.push(a);
  }
  if (p.follow) row.append(el("button", { type: "button", className: "sub", textContent: "Copy follow-up", title: "For the same story later, in a new chat", onclick: e => { const t = parts.join(""); copy(e.currentTarget, p.follow.before + t.slice(t.indexOf(p.follow.from))); } }));

  card.replaceChildren(el("div", { className: "lead" },
    el("p", { className: "meta" }, el("b", { textContent: FIRST[p.group] || p.group }), p.words ? ` · ${p.words.toLocaleString("en")} words` : ""),
    el("h2", { textContent: p.title }), p.about && el("p", { className: "about", textContent: p.about }), fields.childElementCount ? fields : null, row, ...panels), read);
  card.sync ? card.sync() : show();
}

let cur = "";
function where() {      // the bar says which prompt this is
  const c = document.elementFromPoint(innerWidth / 2, innerHeight / 2)?.closest(".card"); if (!c || c.id === cur) return;
  cur = c.id; const p = byId[cur], i = all.indexOf(p); $("bar").className = look(p); $("now").textContent = `${i + 1} of ${all.length}`; history.replaceState(null, "", "#" + cur);
}
const go = id => { const c = $(id); build(c); c.scrollIntoView(); };

let find = "", texts = null;
async function rows() {
  const q = find.trim().toLowerCase(), box = $("rows");
  if (q.length > 2 && !texts) {      // search inside the prompts too, once their texts are here
    texts = {}; Promise.all([once("research.json").then(r => { for (const k in r) texts[k] = r[k].text.toLowerCase(); }), ...all.filter(p => p.id[0] !== "r").map(p => once(`t/${p.id}.json`).then(d => { texts[p.id] = d.parts.join(" ").toLowerCase(); }))]).then(() => { if (list.open) rows(); }).catch(() => { texts = null; });
  }
  const groups = [...new Set(all.map(p => p.group))], named = groups.flatMap(g => all.filter(p => p.group === g)).filter(p => !q || `${p.title} ${p.group} ${p.about || ""}`.toLowerCase().includes(q)), inside = q.length > 2 ? all.filter(p => !named.includes(p) && texts?.[p.id]?.includes(q)) : [];
  const line = p => el("button", { type: "button", className: "go", onclick: () => { list.close(); go(p.id); } }, p.title, p.about ? el("span", { textContent: p.about }) : null);
  const out = []; let g = "";
  for (const p of named) { if (p.group !== g) out.push(el("h3", { className: look(p), textContent: g = p.group })); out.push(line(p)); }
  if (inside.length) out.push(el("h3", { textContent: `Mentioned in the text of ${inside.length} more` }), ...inside.map(line));
  box.replaceChildren(...(out.length ? out : [el("p", { textContent: "No prompt matches. Try another word." })]));
}
$("all").onclick = () => {
  const box = el("input", { type: "search", placeholder: "Search prompts", value: find, oninput: e => { find = e.target.value; rows(); } }); box.setAttribute("aria-label", "Search prompts");
  list.replaceChildren(el("div", { className: "tools" }, box, el("button", { type: "button", textContent: "Close", onclick: () => list.close() })),
    el("a", { href: "library/", textContent: "Open the original page, with its prompt builder" }), el("div", { id: "rows" }));
  rows(); list.showModal();
};
list.addEventListener("click", e => { if (e.target === list) list.close(); });

get("prompts.json").then(d => {
  all = d.prompts; byId = Object.fromEntries(all.map(p => [p.id, p])); terms = new RegExp(d.terms, "gi"); focus = d.focus;
  feed.append(...all.map(p => el("article", { className: "card " + look(p), id: p.id })));
  $("all").textContent = all.length + " prompts"; $("all").hidden = false; $("note").hidden = true;
  const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { seen.unobserve(e.target); build(e.target); } }), { rootMargin: "150% 0px" });
  for (const c of feed.children) seen.observe(c);
  const id = location.hash.slice(1); if (byId[id]) go(id);
  where(); addEventListener("scroll", where, { passive: true });
  addEventListener("resize", () => { for (const c of feed.children) if (c.dataset.done && c.children.length) fit(c); });
}).catch(() => { $("note").textContent = "Couldn’t load the prompts. Reload to try again."; });
})();
