/* A feed of complete guides, newest first. guides.json is the list; each guide's text is in g/ID.json and loads as you get near it. */
(() => {
const $ = id => document.getElementById(id), feed = $("feed"), list = $("list");
const el = (t, p = {}, ...k) => { const e = Object.assign(document.createElement(t), p); e.append(...k.filter(x => x != null && x !== false)); return e; };
const KIND = { strategy: "Strategy", bottleneck: "Bottleneck", task: "Task" };
const get = f => fetch(f, { cache: "no-cache" }).then(r => { if (!r.ok) throw r; return r.json(); });
const saved = id => { try { return JSON.parse(localStorage.getItem("ins:" + id)) || []; } catch { return []; } };
const save = (id, v) => { try { v.length ? localStorage.setItem("ins:" + id, JSON.stringify(v)) : localStorage.removeItem("ins:" + id); } catch {} };
const day = t => new Date(t).toLocaleString("en", { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" });
let guides = [], order = [], next = 0, busy = false, run = 0;

// "[2]" in a text becomes a small link to the guide's second source
const rich = (t, g) => t.split(/\s*(\[\d+\])/).map(x => { const n = /^\[(\d+)\]$/.exec(x); if (!n) return x;
  const [name, url] = g.src[n[1] - 1]; return el("sup", {}, el("a", { href: url, target: "_blank", rel: "noopener", textContent: n[1], title: name, ariaLabel: "Source: " + name })); });
const ul = (a, g, cls = "") => el("ul", { className: cls }, ...a.map(x => el("li", {}, ...rich(x, g))));
const ps = (a, g) => (a || []).map(x => el("p", {}, ...rich(x, g)));
const table = (c, r) => r && el("table", {}, el("thead", {}, el("tr", {}, ...c.map(x => el("th", { scope: "col", textContent: x })))), el("tbody", {}, ...r.map(x => el("tr", {}, ...x.map(y => el("td", { textContent: y }))))));

function draw(g) {
  const done = new Set(saved(g.id)), m = g.model, art = el("article", { className: "guide " + g.kind, id: g.id });
  const steps = g.steps.map((s, i) => {
    const n = el("button", { type: "button", className: "n" }), li = el("li", { className: "step" });
    const show = () => { const on = done.has(i); li.classList.toggle("done", on); n.textContent = on ? "✓" : i + 1; n.setAttribute("aria-pressed", on); n.setAttribute("aria-label", `Step ${i + 1} done`); };
    n.onclick = () => { done.has(i) ? done.delete(i) : done.add(i); save(g.id, [...done]); show(); where(); };
    const more = [["Right when: ", s.check], ["Faster: ", s.fast], ["If it goes wrong: ", s.stuck]].filter(x => x[1]).map(([b, t]) => el("p", {}, el("b", { textContent: b }), ...rich(t, g)));
    li.append(n, el("div", {}, el("h3", {}, ...rich(s.do, g)), ul(s.how, g, "how"), el("div", { className: "more" }, ...more))); show(); return li; });
  art.append(el("div", { className: "in" },
    el("div", { className: "lead" },
      el("p", { className: "meta" }, el("b", { textContent: KIND[g.kind] }), ` · ${g.time}`),
      el("h2", { textContent: g.title }), el("p", {}, ...rich(g.goal, g)), el("p", { className: "rule" }, ...rich(g.rule, g)),
      el("div", {}, el("h3", { textContent: "Use it when" }), ul(g.when, g)), el("div", {}, el("h3", { textContent: "Don’t use it when" }), ul(g.not, g)), el("div", {}, el("h3", { textContent: "Have ready" }), ul(g.prepare, g))),
    el("div", { className: "body" },
      el("ol", { className: "steps" }, ...steps),
      el("section", {}, el("h3", { textContent: m.name }), el("p", { className: "label", textContent: m.label }), ...ps(m.text, g), table(m.cols, m.rows), ...ps(m.after, g), table(m.cols2, m.rows2), ...ps(m.after2, g)),
      el("section", {}, el("h3", { textContent: "Why it works" }), ...ps(g.why, g)),
      el("section", {}, el("h3", { textContent: "How it usually fails" }), el("ul", { className: "fails" }, ...g.fails.map(([a, b]) => el("li", {}, el("b", { textContent: a }), ...rich(b, g))))),
      el("section", { className: "src" }, el("h3", { textContent: "Limits and sources" }), el("p", {}, ...rich(g.limits, g)),
        el("ol", {}, ...g.src.map(([n, u], i) => el("li", {}, `${i + 1}. `, el("a", { href: u, target: "_blank", rel: "noopener", textContent: n })))), el("p", { textContent: `Written by Claude, ${day(g.at)}. The sources were opened and the sums rerun.` })))));
  return art;
}
async function more() {
  if (busy || next >= order.length) return;
  busy = true; const mine = run, id = order[next];
  try { const g = await get(`g/${id}.json`); if (mine !== run) return; next++; feed.append(draw(g)); $("note").hidden = true; where(); }
  catch { if (mine === run && !feed.children.length) { $("note").hidden = false; $("note").textContent = "Couldn’t load this guide. Reload to try again."; } return; }
  finally { if (mine === run) busy = false; }
  near();
}
const near = () => { if (document.documentElement.scrollHeight - scrollY - innerHeight < innerHeight * 2) more(); };
function start(id) {      // the chosen guide first, then the rest, newest first
  run++; busy = false; next = 0; feed.textContent = ""; scrollTo(0, 0);
  order = guides.map(g => g.id); if (id) order = [id, ...order.filter(x => x !== id)];
  more();
}
let cur = "";
function where() {        // the bar names the guide you are in and how far you are
  const y = innerHeight / 3, a = [...feed.children].findLast(x => x.getBoundingClientRect().top <= y) || feed.children[0]; if (!a) return;
  const g = guides.find(x => x.id === a.id), n = saved(a.id).length, past = a.querySelector("h2").getBoundingClientRect().bottom < 60;
  $("bar").className = g.kind; $("now").textContent = past ? g.title : n ? `${n} of ${g.steps} steps done` : "Instructions";
  if (cur !== a.id) { cur = a.id; history.replaceState(null, "", "#" + cur); }
}
let tick = 0; addEventListener("scroll", () => { if (!tick) tick = requestAnimationFrame(() => { tick = 0; where(); near(); }); }, { passive: true });
addEventListener("resize", () => { where(); near(); });
addEventListener("hashchange", () => { const id = location.hash.slice(1); if (id !== cur && guides.some(g => g.id === id)) start(id); });

let kind = "", find = "";
function rows() {
  const w = find.toLowerCase().split(/\s+/).filter(Boolean), hit = guides.filter(g => (!kind || g.kind === kind) && w.every(x => (g.title + " " + g.goal + " " + KIND[g.kind]).toLowerCase().includes(x)));
  $("rows").replaceChildren(...hit.map(g => { const n = saved(g.id).length;
    return el("button", { type: "button", className: "go " + g.kind, onclick: () => { list.close(); start(g.id); } }, el("b", { textContent: g.title }), el("span", {}, el("i", { textContent: KIND[g.kind] }), ` · ${n ? `${n} of ${g.steps} steps done` : g.steps + " steps"} · ${day(g.at)}`)); }),
    ...(hit.length ? [] : [el("p", { id: "none", textContent: "No guide matches. Try another word." })]));
}
$("all").onclick = () => {
  const box = el("input", { type: "search", placeholder: "Search guides", value: find, oninput: e => { find = e.target.value; rows(); } }); box.setAttribute("aria-label", "Search guides");
  const kinds = [["", "All"], ["strategy", "Strategy"], ["bottleneck", "Bottlenecks"], ["task", "Tasks"]].map(([k, t]) => { const b = el("button", { type: "button", textContent: t, onclick: () => { kind = k; kinds.forEach(x => x.setAttribute("aria-pressed", x === b)); rows(); } }); b.setAttribute("aria-pressed", k === kind); return b; });
  list.replaceChildren(el("div", { className: "tools" }, box, el("button", { type: "button", textContent: "Close", onclick: () => list.close() }), el("div", { className: "kinds" }, ...kinds)), el("div", { id: "rows" }));
  rows(); list.showModal();
};
list.addEventListener("click", e => { if (e.target === list) list.close(); });
get("guides.json").then(d => {
  guides = d.guides; $("all").textContent = guides.length === 1 ? "1 guide" : guides.length + " guides"; $("all").hidden = $("play").hidden = false;
  const id = location.hash.slice(1); start(guides.some(g => g.id === id) ? id : "");
}).catch(() => { $("note").textContent = "Couldn’t load the guides. Reload to try again."; });
})();
