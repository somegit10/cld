"use strict";
/* The Table tab: every word of MotTok, one per row, with picture, pronunciation, meaning and examples. Loaded before app.js, which has the helpers.
   t/N.json holds the one example of each word without ten, {card id: [French, English]}. Only the rows near the screen exist; the rest is empty space of about the right height. */
const tableEl = document.querySelector("#table"), BLOCK = 10, ROWS = 2;      // rows made together, and examples shown in a row
let blocks = [], keys = null, watch = null, tbody = null, tcount = null, tfind = null, ttopic = null, topK = 0;

/* the French with its *word* marked; the [structures] of the cards are not shown here */
const sentence = ([a, b]) => h("button", { type: "button", class: "s", "aria-label": `Hear: ${plain(a)}`, onclick: () => speak(plain(a)) }, h("span", {}, h("span", { lang: "fr" }, marked(a.replace(/[[\]]/g, ""))), h("span", { class: "en" }, b)), icon("sound"));
function tableRow(k, list) {
  const e = E[k], box = h("button", { type: "button", "aria-label": `About the picture for ${e.w}`, onclick: () => allSheet(k, list || []) }), f = e.f;
  const row = h("div", { class: `row ${gender(e)}`, role: "row", "data-k": k },
    h("div", { class: "ca", role: "presentation" },
      h("div", { class: "tp", role: "cell" }, box, e.p.hint ? h("small", {}, "Suggests the idea") : null),
      h("div", { class: "tw", role: "cell" }, h("b", { lang: "fr" }, e.w), h("p", {}, e.pos), noFem(e) ? h("p", {}, noFem(e)) : null),
      h("div", { class: "ts", role: "cell" }, h("button", { type: "button", "aria-label": `Hear ${e.w}`, onclick: () => hearWord(k) }, h("span", { class: "ipa", lang: "fr-fonipa" }, `/\u2060${e.say}/`), icon("sound")),
        f?.w ? [h("small", {}, "Feminine: ", h("b", { lang: "fr" }, f.w)), h("button", { type: "button", "aria-label": `Hear the feminine, ${f.w}`, onclick: () => speak(f.w) }, h("span", { class: "ipa", lang: "fr-fonipa" }, `/\u2060${f.say}/`), icon("sound"))] : null, f?.n ? h("small", {}, f.n) : null)),
    h("div", { class: "cb", role: "presentation" },
      h("div", { class: "te", role: "cell" }, e.en),
      h("div", { class: "tx", role: "cell" }, list ? [...list.slice(0, ROWS).map(sentence), list.length > ROWS ? h("button", { type: "button", class: "pill", onclick: () => allSheet(k, list) }, `All ${list.length} examples`) : null]
        : [h("p", { class: "en" }, "Couldn’t load the examples."), h("button", { type: "button", class: "pill", onclick: async () => { const again = await examples(k); if (again) row.replaceWith(tableRow(k, again)); else say("Still no connection. Try again later."); } }, "Try again")])));
  group("p", k).then(src => box.replaceChildren(h("img", { src, alt: e.p.alt || "", draggable: "false" }))).catch(() => box.replaceChildren());
  return row;
}
const examples = k => (E[k].nx ? group("t", k).then(x => [x]) : group("c", k)).catch(() => null);
const topicName = e => e.t + (e.o ? " (other words)" : "");
async function fillBlock(b) {
  if (b.on) return; b.on = true;
  const lists = await Promise.all(b.ks.map(examples)); if (!b.on || !b.el.isConnected) return;
  const was = b.el.offsetHeight, above = b.el.getBoundingClientRect().bottom < tableEl.getBoundingClientRect().top + 1, top = tableEl.scrollTop;
  b.el.replaceChildren(...b.ks.flatMap((k, i) => [b.heads.has(k) ? h("h2", { class: "topic o" }, topicName(E[k])) : null, tableRow(k, lists[i])]).filter(Boolean)); b.el.style.height = ""; b.el.removeAttribute("aria-busy");
  /* keep what is on the screen in place when something above it changes height */
  if (above) { const grew = b.el.offsetHeight - was; if (grew && tableEl.scrollTop === top) tableEl.scrollTop = top + grew; }
}
function emptyBlock(b) {
  if (!b.on) return; b.on = false; if (!b.el.firstChild) return;
  b.el.style.height = b.el.offsetHeight + "px"; b.el.replaceChildren(); b.el.setAttribute("aria-busy", "true");
  /* the pictures are large: keep only those of the groups still in use */
  const near = new Set(blocks.filter(x => x.on).flatMap(x => x.ks.map(k => `p/${Math.floor(E[k].i / I.shard)}.json`)));
  for (const n of Object.keys(groups)) if (n.startsWith("p/") && !near.has(n)) delete groups[n];
}
function fillTable() {
  const q = flat(tfind.value.trim()), t = ttopic.value, ks = []; E.forEach((e, k) => { if ((!t || topicName(e) === t) && (!q || keys[k].includes(q))) ks.push(k); });
  watch?.disconnect(); blocks = []; let last = "";
  const tall = tbody.clientWidth >= 736 ? 190 : 300;
  for (let i = 0; i < ks.length; i += BLOCK) {
    const b = { ks: ks.slice(i, i + BLOCK), heads: new Set(), on: false, el: h("div", { class: "block", role: "rowgroup", "aria-busy": "true" }) };
    for (const k of b.ks) { const n = topicName(E[k]); if (n !== last) { b.heads.add(k); last = n; } }
    b.el.style.height = b.ks.length * tall + "px"; b.el.block = b; blocks.push(b);
  }
  tcount.textContent = `${ks.length.toLocaleString("en")} ${ks.length === 1 ? "word" : "words"}`;
  tbody.replaceChildren(...ks.length ? blocks.map(b => b.el) : [h("p", { class: "none" }, "No word matches.")]);
  watch = new IntersectionObserver(es => { for (const x of es) (x.isIntersecting ? fillBlock : emptyBlock)(x.target.block); }, { root: tableEl, rootMargin: "1200px 0px" });
  for (const b of blocks) watch.observe(b.el);
}
async function goRow(k) {
  const b = blocks.find(x => x.ks.includes(k)); if (!b) return;
  const head = tableEl.querySelector(".thead"), to = el => tableEl.scrollTop += el.getBoundingClientRect().top - head.getBoundingClientRect().bottom;
  to(b.el); await fillBlock(b); const r = b.el.querySelector(`[data-k="${k}"]`); if (r) { await Promise.all(blocks.slice(Math.max(0, blocks.indexOf(b) - 1), blocks.indexOf(b) + 2).map(fillBlock)); to(r); }
}
function closeTable() { watch?.disconnect(); blocks = []; tbody = null; tableEl.replaceChildren(); }
function openTable() {
  E = I.entries; cards = []; feedEl.replaceChildren(); active = -1; $("#note").textContent = ""; document.title = "Table · MotTok";
  keys ||= E.map(e => flat(`${e.w} ${e.f?.w || ""} ${e.en}`));
  let wait = 0; const again = () => { clearTimeout(wait); wait = setTimeout(() => { if (tab !== "table") return; fillTable(); tableEl.scrollTop = 0; }, 150); };
  tfind = h("input", { type: "search", placeholder: "Search", "aria-label": "Search the table, in French or English", autocomplete: "off", oninput: again });
  ttopic = h("select", { "aria-label": "Show one topic", onchange: again }, h("option", { value: "" }, "All topics"), [...new Set(E.map(topicName))].map(t => h("option", { value: t }, t)));
  tcount = h("span", { role: "status" }); tbody = h("div", { class: "tbody", role: "presentation" });
  const th = (c, ...t) => h("div", { class: c, role: "columnheader" }, ...t);
  tableEl.replaceChildren(h("div", { class: "tin", role: "table", "aria-label": "All words" },
    h("div", { class: "thead", role: "rowgroup" }, h("div", { class: "tools", role: "presentation" }, tfind, ttopic),
      h("div", { class: "heads", role: "row" }, th("slim", tcount), th("slim", "English and examples"), th("wide", "Picture"), th("wide", "French"), th("wide", "Pronunciation"), th("wide", "English"), th("wide", "Examples"))),
    tbody),
    h("footer", { class: "tin tend" }, h("p", {}, "The meanings and examples were written by Claude and checked with a grammar program, not by a teacher. Tap a picture to see where it comes from.")));
  fillTable(); const at = store.get("at:table", ""), k = E.findIndex(e => e.id === at); if (k > 0) goRow(k); else tableEl.scrollTop = 0;
}
let place = 0;
tableEl.addEventListener("scroll", () => { clearTimeout(place); place = setTimeout(() => {
  if (tab !== "table" || !tbody || tfind.value || ttopic.value) return;
  const y = tableEl.querySelector(".thead").getBoundingClientRect().bottom + 2, r = [...tbody.querySelectorAll(".row")].find(x => x.getBoundingClientRect().bottom > y); if (r) store.set("at:table", E[+r.dataset.k].id);
}, 250); }, { passive: true });
