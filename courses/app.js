/* Course library. index.json is the catalog and holds the key of the course files (c/*.bin); scripts/courses/ makes them all.
   Addresses: #/  #/COURSE  #/COURSE/p/PAGE  #/COURSE/r/ITEM. A course is one long page; its videos and files open beside it. */
(async () => {
const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)], app = $("#app");
const el = (t, p = {}, ...k) => { const e = document.createElement(t); for (const a in p) a in e && a !== "list" ? e[a] = p[a] : e.setAttribute(a, p[a]); e.append(...k.filter(x => x != null && x !== false)); return e; };
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const mem = { get(k) { try { return JSON.parse(localStorage.getItem("courses:" + k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem("courses:" + k, JSON.stringify(v)); } catch {} } };
const num = n => n.toLocaleString("en"), many = (n, a, b = a + "s") => num(n) + " " + (n === 1 ? a : b), get = f => fetch(f).then(r => { if (!r.ok) throw r; return r.json(); });
let DB; try { DB = await get("index.json"); } catch { app.innerHTML = '<p class="wait">Couldn’t load the courses. Reload to try again.</p>'; return; }
const F = ["school", "slug", "n", "x", "t", "deps", "lv", "tm", "y", "who", "top", "has", "items", "video", "file"];
const ALL = DB.courses.map(r => Object.fromEntries(F.map((k, i) => [k, r[i]]))), BY = new Map(ALL.map(c => [c.slug, c])), school = Object.fromEntries(DB.schools.map(s => [s.id, s]));
const byNum = new Intl.Collator("en", { numeric: true }).compare;
ALL.sort((a, b) => byNum(a.n, b.n) || b.y - a.y || byNum(a.t, b.t));
const has = (c, ...k) => k.some(x => c.has.includes(x)), full = c => has(c, "syllabus") && has(c, "video", "notes", "readings") && (has(c, "work", "exams") || c.video >= 15);
const when = c => [c.tm, c.y].filter(Boolean).join(" ") || "No date given", NAMES = { notes: "notes", readings: "readings", work: "assignments", solutions: "solutions", exams: "exams" };
const KINDS = { full: ["Full courses", full], video: ["With lecture videos", c => has(c, "video")], sol: ["With solutions", c => has(c, "solutions")], all: ["Everything", () => true] };
const LEVELS = ["Undergraduate", "Graduate", "High School", "Non-Credit"];

/* ---------- library */
const find = { dep: "", kind: "full", lv: "", school: "", ...mem.get("find"), q: "" }; if (!school[find.school]) find.school = ""; let about = null, libY = 0;
const depsOf = c => c.deps.length ? c.deps.map(d => c.school + ":" + d) : [c.school + ":"];
const depName = k => { const [s, d] = k.split(":"); return (DB.schools.length > 1 && !find.school ? school[s].name + " · " : "") + (d ? school[s].departments[d] || d : "Not tied to a department"); };
const plain = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
function hits(skipDep, skipSchool) {
  const words = plain(find.q).split(/\s+/).filter(Boolean), ok = KINDS[find.kind][1];
  return ALL.filter(c => {
    if (!ok(c) || !skipSchool && find.school && c.school !== find.school || find.lv && !c.lv.includes(find.lv) || !skipDep && find.dep && !depsOf(c).includes(find.dep)) return false;
    if (!words.length) return true;
    const t = c.hay ??= plain([c.n, c.x, c.t, c.who.join(" "), c.top.join(" "), c.y, c.tm].join(" ")), d = about ? about[c.slug] : "";
    return words.every(w => t.includes(w) || d.includes(w));
  });
}
const score = (c, q) => { const t = plain(c.t), n = c.n.toLowerCase(); return n === q ? 6 : n.startsWith(q) ? 5 : t === q ? 4 : t.startsWith(q) ? 3 : t.includes(q) ? 2 : q.split(/\s+/).every(w => t.includes(w)) ? 1 : 0; };
function library() {
  document.title = "Courses"; const last = mem.get("last"), lc = last && BY.get(last.slug);
  const q = el("input", { type: "search", id: "q", placeholder: "Search by subject, number or teacher", autocomplete: "off", value: find.q }); q.setAttribute("aria-label", "Search courses");
  const pick = (id, label, opts, v) => { const s = el("select", { id }, ...opts.map(([k, t]) => el("option", { value: k, textContent: t }))); s.setAttribute("aria-label", label); s.value = v; return s; };
  const kind = pick("kind", "Which courses", Object.entries(KINDS).map(([k, [t, f]]) => [k, `${t} (${num(ALL.filter(f).length)})`]), find.kind), lv = pick("lv", "Level", [["", "Any level"], ...LEVELS.map(l => [l, l])], find.lv);
  const dep = pick("dep", "Department", [["", "All departments"]], ""), deps = el("nav", { className: "deps", ariaLabel: "Departments" }), list = el("div"), sub = el("p", { className: "sub", role: "status" });
  const tabs = el("div", { className: "tabs" }); tabs.setAttribute("role", "group"); tabs.setAttribute("aria-label", "School");
  app.replaceChildren(el("div", { className: "lib" }, el("h1", { textContent: "Courses" }), sub, DB.schools.length > 1 && tabs,
    lc && el("a", { className: "last", href: `#/${lc.slug}${last.item ? "/r/" + last.item : ""}`, textContent: `Continue ${lc.n} ${lc.t}${last.name ? ": " + last.name : ""}` }),
    el("div", { className: "find" }, q, dep, kind, lv), el("div", { className: "two" }, deps, list)));
  const draw = () => {
    const each = hits(true, true), names = Object.entries(KINDS); if (DB.schools.length > 1) tabs.replaceChildren(...[["", "All schools", each.length], ...DB.schools.map(x => [x.id, x.name, each.filter(c => c.school === x.id).length])].map(([k, t, n]) => el("button", { type: "button", ariaPressed: String(k === find.school), onclick() { find.school = k; find.dep = ""; draw(); } }, t + " ", el("span", { textContent: num(n) }))));
    names.forEach(([, [t, f]], i) => kind.options[i].textContent = `${t} (${num(ALL.filter(c => (!find.school || c.school === find.school) && f(c)).length)})`);
    const inAny = hits(true), count = {}; for (const c of inAny) for (const d of depsOf(c)) count[d] = (count[d] || 0) + 1;
    const keys = Object.keys(count).sort((a, b) => DB.schools.indexOf(school[a.split(":")[0]]) - DB.schools.indexOf(school[b.split(":")[0]]) || !a.split(":")[1] - !b.split(":")[1] || depName(a).localeCompare(depName(b))); if (find.dep && !count[find.dep]) keys.push(find.dep);
    const rows = [["", "All departments", inAny.length], ...keys.map(k => [k, depName(k), count[k] || 0])];
    deps.replaceChildren(...rows.map(([k, t, n]) => el("button", { type: "button", ariaCurrent: String(k === find.dep), onclick() { find.dep = k; dep.value = k; draw(); scrollTo(0, 0); } }, t, el("span", { textContent: num(n) }))));
    dep.replaceChildren(...rows.map(([k, t, n]) => el("option", { value: k, textContent: `${t} (${num(n)})` }))); dep.value = find.dep;
    const got = hits(), text = plain(find.q).trim(); sub.textContent = many(got.length, "course") + (find.dep ? " in " + depName(find.dep) : find.school ? " from " + school[find.school].source : "");
    const row = c => `<a class="row" href="#/${esc(c.slug)}"><i>${esc(c.n)}</i><div><b>${esc(c.t)}</b><span>${esc([DB.schools.length > 1 && !find.school && school[c.school].name, when(c), c.lv.join(" and "), c.video && many(c.video, "lecture video"), Object.keys(NAMES).filter(k => c.has.includes(k)).map(k => NAMES[k]).join(", ")].filter(Boolean).join(" · "))}</span></div></a>`;
    const part = (t, cs) => `<section class="group" style="contain-intrinsic-size:auto ${cs.length * 68 + 60}px">${t ? `<h2>${esc(t)}</h2>` : ""}${cs.map(row).join("")}</section>`;
    list.innerHTML = !got.length ? '<p class="sub">No course matches. Try fewer words, or choose Everything.</p>' : text ? part("", got.map(c => [score(c, text), c]).sort((a, b) => b[0] - a[0]).map(x => x[1]))
      : (find.dep ? [find.dep] : keys).map(k => part(find.dep ? "" : depName(k), got.filter(c => (find.dep || depsOf(c)[0] === k) && depsOf(c).includes(k)))).join("");
    mem.set("find", { school: find.school, dep: find.dep, kind: find.kind, lv: find.lv });
  };
  let t; q.oninput = () => { clearTimeout(t); t = setTimeout(() => { find.q = q.value; if (find.q) find.dep = ""; draw(); }, 120); if (!about) { about = {}; get("about.json").then(a => { for (const k in a) a[k] = plain(a[k]); about = a; if (find.q && q.isConnected) draw(); }).catch(() => about = null); } };
  kind.onchange = () => { find.kind = kind.value; draw(); }; lv.onchange = () => { find.lv = lv.value; draw(); }; dep.onchange = () => { find.dep = dep.value; draw(); };
  draw(); scrollTo(0, libY);
}

/* ---------- one course */
const CC = { "by-nc-sa": "CC BY-NC-SA", "by-nc": "CC BY-NC", "by-sa": "CC BY-SA", by: "CC BY", zero: "Public domain (CC0)" };
const lic = u => { const m = /creativecommons\.org\/(?:licenses|publicdomain)\/([a-z-]+)\/([\d.]+)/.exec(u); return m ? CC[m[1]] + (m[1] === "zero" ? "" : " " + m[2]) : /All_rights/.test(u) ? "All rights reserved" : u; };
const slugify = t => t.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
let EX = null, WK = null, C = null, S = null, cur = null, lib = null, seen = new Set(), stop = () => {};
const at = f => /^https?:/.test(f) ? f : S.files + "/courses/" + C.slug + "/" + f.split("/").map(encodeURIComponent).join("/"), src = p => C.u ? C.u : S.home + "/courses/" + C.slug + "/" + (p ? p + "/" : "");
const type = r => r.y || r.a && !r.f ? "video" : /\.(pdf)$/i.test(r.f || "") ? "pdf" : /\.(png|jpe?g|gif|svg|webp)$/i.test(r.f || "") ? "image" : /\.(mp4|webm|m4v)$/i.test(r.f || "") ? "film" : /\.(mp3|wav|m4a|ogg)$/i.test(r.f || "") ? "sound"
  : /\.(txt|m|py|c|cc|cpp|h|java|tex|csv|dat|r|jl|js|css|xml|json|f|f90|sql|scm|sch|asm|s|v|vhd|bib|md|log|pl|sh|ipynb|sty|mod|do|tsv|inp|hs|ml|lsp|mat\.txt)$/i.test(r.f || "") ? "text" : "file";
async function unlock(folder, id) {
  const key = await crypto.subtle.importKey("raw", Uint8Array.from(DB.key.match(/../g), h => parseInt(h, 16)), "AES-GCM", false, ["decrypt"]);
  const r = await fetch(`${folder}/${id}.bin`, { cache: "no-cache" }); if (!r.ok) throw r; const b = await r.arrayBuffer();
  const z = await crypto.subtle.decrypt({ name: "AES-GCM", iv: b.slice(0, 12), additionalData: new TextEncoder().encode(id) }, key, b.slice(12));
  return new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream("gzip")));
}
const load = async c => (await unlock("c", c.file)).json();
const size = s => s > 1e6 ? (s / 1e6).toFixed(s > 1e7 ? 0 : 1) + " MB" : s > 0 ? Math.max(1, Math.round(s / 1e3)) + " KB" : "";
const groupOf = r => r.c?.[0] || (r.k === "Image" ? "Pictures" : r.k === "Video" ? "Videos" : "Other files");
/* Links in the source's text: data-r an item, data-p a page, data-c another course, data-f a file without a record, href the web. */
function wire(e) {
  for (const a of $$("a", e)) {
    const d = a.dataset;
    if (d.r != null) { a.href = `#/${C.slug}/r/${d.r}`; a.classList.toggle("seen", seen.has(d.r)); }
    else if (d.p != null) a.href = `#/${C.slug}/p/${d.p}`;
    else if (d.c != null) { const [s, ...p] = d.c.split("/"); a.href = `#/${s}${p.length ? (p[0] === "resources" ? "/r/" + p.slice(1).join("/") : "/p/" + p.join("/")) : ""}`; }
    else { if (d.f != null) a.href = at(d.f); if (!a.getAttribute("href")) continue; a.target = "_blank"; a.rel = "noopener"; a.classList.add("out");
      const y = /(?:youtube\.com\/watch\?(?:.*&)?v=|youtu\.be\/)([\w-]{11})/.exec(a.href); if (y) { d.y = y[1]; a.classList.remove("out"); } }
  }
  for (const i of $$("img[data-src]", e)) { i.loading = "lazy"; i.src = S.files + i.dataset.src; i.onerror = () => { i.onerror = null; i.src = S.home + i.dataset.src; }; }
  for (const i of $$("img[data-o]", e)) { i.style.aspectRatio = i.getAttribute("width") + "/" + i.getAttribute("height"); near.observe(i); }      // our own copy, unlocked when it comes near the screen
  for (const t of $$("table", e)) { const w = el("div", { className: "tw" }); t.replaceWith(w); w.append(t); }
  if (/\\\(|\\\[|\$\$/.test(e.textContent)) maths(e);
  return e;
}
const near = new IntersectionObserver(es => { for (const x of es) if (x.isIntersecting) { near.unobserve(x.target); picture(x.target); } }, { rootMargin: "900px 0px" }), urls = [];
async function picture(i) { try { const u = URL.createObjectURL(new Blob([await (await unlock("f", i.dataset.o)).arrayBuffer()], { type: "image/webp" })); if (!i.isConnected) return URL.revokeObjectURL(u); urls.push(u); i.src = u; } catch { if (i.dataset.u) i.src = i.dataset.u; } }
let katex; async function maths(e) {
  katex ??= new Promise((ok, no) => { document.head.append(el("link", { rel: "stylesheet", href: "katex/katex.min.css" }), el("script", { src: "katex/katex.min.js", onload: () => ok(window.katex), onerror: no })); });
  let k; try { k = await katex; } catch { return; }
  const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), ns = []; while (w.nextNode()) if (/\\\(|\\\[|\$\$/.test(w.currentNode.data) && !w.currentNode.parentElement.closest("pre,code,.katex")) ns.push(w.currentNode);
  for (const n of ns) { const parts = n.data.split(/(\\\([\s\S]+?\\\)|\\\[[\s\S]+?\\\]|\$\$[\s\S]+?\$\$)/); if (parts.length < 2) continue;
    n.replaceWith(...parts.map((p, i) => { if (i % 2 === 0) return p; const s = el("span"); try { k.render(p.slice(2, -2), s, { displayMode: p[1] !== "(", throwOnError: false, trust: false }); } catch { s.textContent = p; } return s; })); }
}
async function course(c) {
  stop(); for (const u of urls.splice(0)) URL.revokeObjectURL(u); app.innerHTML = '<p class="wait" role="status">Loading.</p>'; cur = null;  inside = 0;
  let d; try { [d, EX, WK] = await Promise.all([load(c), EX || get("x/index.json").catch(() => null), WK || get("w/index.json").catch(() => ({}))]); } catch { app.innerHTML = '<p class="wait">Couldn’t load this course. <a href="#/">Back to the courses</a></p>'; C = null; return false; }
  if (route()[0] !== c.slug) return false;
  C = d; S = school[c.school]; seen = new Set(mem.get("seen:" + C.slug) || []); C.ids = Object.keys(C.r); document.title = `${C.n} ${C.t}`;
  const groups = {}; for (const id of C.ids) (groups[groupOf(C.r[id])] ??= []).push(id);
  const use = EX?.use[C.slug] || {};
  const onPage = new Set(), body = C.p.map(p => { for (const m of (p.h || "").matchAll(/data-r="([^"]*)"/g)) onPage.add(m[1]); if (p.r) onPage.add(p.r); return p; }).filter(p => p.h != null)
    .map(p => `<section id="${esc(p.k)}"><h2>${esc(p.t)}</h2>${p.h || (C.p[C.p.indexOf(p) + 1]?.d > p.d ? "" : `<p class="meta">This page is empty at ${esc(C.by || S.source)} too.</p>`)}</section>`).join("");
  const G = Object.keys(groups).sort((a, b) => /^(Other files|Pictures)$/.test(a) - /^(Other files|Pictures)$/.test(b) || a.localeCompare(b));
  const everything = G.map(g => { const ids = groups[g], loose = ids.filter(i => !onPage.has(i)).length;
    return `<details id="*${slugify(g)}"${loose ? " open" : ""}><summary>${esc(g)} <span>${num(ids.length)}</span></summary>${ids.map(i => { const r = C.r[i]; return `<div class="item"><a data-r="${esc(i)}">${esc(r.t)}</a>${type(r) === "file" ? ` <span class="credit">${esc((/\.\w+$/.exec(r.f || "") || [""])[0].slice(1).toUpperCase())} ${size(r.s)}</span>` : ""}${r.d ? `<div>${r.d}</div>` : ""}</div>`; }).join("")}</details>`; }).join("");
  const lack = [!c.has.includes("syllabus") && "a syllabus page", !has(c, "video", "notes", "readings") && "lectures, notes or readings", !has(c, "work", "exams") && "assignments or exams"].filter(Boolean);
  const text = el("article", { className: "text" }); text.innerHTML = `<h1>${esc(C.t)}</h1><p class="meta">${esc([C.n, C.x && "also " + C.x, when(c), C.lv.join(" and "), S.name].filter(Boolean).join(" · "))}</p>${C.who.length ? `<p class="meta">Taught by ${esc(C.who.join(", "))}</p>` : ""}<div>${C.d}</div>${lack.length ? `<p class="meta">${esc(C.by || S.source)} doesn’t include ${esc(lack.join(" or "))} for this course.</p>` : ""}${body}`
    + (C.ids.length ? `<section id="*all"><h2>All materials</h2><p class="meta">${many(C.ids.length, "video or file", "videos and files")}${C.ls.length ? `, with ${S.name}’s own descriptions where it gives them` : ""}.</p>${everything}</section>` : "")
    + `<section><p class="credit">Course by ${esc(C.who.join(", ") || S.name)}, from <a href="${esc(src())}">${esc(C.by || S.source)}</a>. ${C.ls.length ? `Licence: ${C.ls.map(u => `<a href="${esc(u)}">${esc(lic(u))}</a>`).join(", ")}, except where an item says otherwise. ${esc(C.note || "")} The layout is changed; the text is ${S.name}’s.` : `${C.cc ? `Its text is open under <a href="${esc(C.cc)}">${esc(lic(C.cc))}</a>, but it is not copied yet: this page links to it.` : "It has no open licence, so this page only links to it."} ${esc(C.note || "")}`}</p></section>`;
  wire(text); solved(text);
  const toc = el("nav", { className: "toc", ariaLabel: "In this course" }); toc.innerHTML = `<a data-p="">About</a>` + C.p.map(p => `<a style="padding-left:${10 + p.d * 14}px" ${p.u ? p.c ? `data-c="${esc(p.c)}"` : `href="${esc(p.u)}"` : p.r ? `data-r="${esc(p.r)}"` : `data-p="${esc(p.k)}"`}>${esc(p.t)}</a>`).join("") + (C.ids.length ? '<a data-p="*all">All materials</a>' : ""); wire(toc);
  const menu = el("button", { id: "menu", type: "button", textContent: "Contents", onclick() { toc.classList.toggle("show"); } });
  toc.addEventListener("click", () => toc.classList.remove("show"));
  const main = el("div", { className: "course" }, toc, text, el("aside", { className: "view", ariaLabel: "Open item" }));
  app.replaceChildren(el("header", { className: "bar" }, el("a", { href: "#/", textContent: "Courses" }), el("b", { textContent: `${C.n} ${C.t}` }), menu), main); examples(text);
  for (const q of $$(".quiz", text)) q.addEventListener("click", e => { const l = e.target.closest(".opts label"); if (l) l.className = "ok" in l.dataset ? "yes" : "no"; });
  const secs = $$("section[id]", text), marks = new Map($$("a[data-p]", toc).map(a => [a.dataset.p, a])); let tick = 0;
  const spy = () => { tick = 0; let k = ""; for (const s of secs) if (s.getBoundingClientRect().top < 120) k = s.id; else break; $(".at", toc)?.classList.remove("at"); const a = marks.get(k) || toc.firstChild; a.classList.add("at"); if (toc.offsetParent && (a.offsetTop < toc.scrollTop || a.offsetTop > toc.scrollTop + toc.clientHeight - 60)) toc.scrollTop = a.offsetTop - 120; };
  const on = () => { tick ||= requestAnimationFrame(spy); }; addEventListener("scroll", on, { passive: true }); stop = () => { removeEventListener("scroll", on); close(); }; spy();
  mem.set("last", { slug: C.slug }); return true;
}

/* ---------- the open item */
let done = []; const close = () => { for (const f of done.splice(0)) f(); };
function shut() { close(); cur = null; inside = 0; const m = $(".course"); if (!m) return; hold(() => m.classList.remove("open")); $(".view").replaceChildren(); for (const a of $$("a.now")) a.classList.remove("now"); }
/* The text column changes width when an item opens or closes, so keep what the reader was looking at in place. */
function hold(f) { const y = innerHeight / 3, n = $$(".text>*,.text section>*,.text tr,.text li,.text .item").filter(e => { const b = e.getBoundingClientRect(); return b.bottom > y; })[0], t = n?.getBoundingClientRect().top; f(); if (n) scrollBy(0, n.getBoundingClientRect().top - t); }
function open(id, r = C.r[id]) {
  const box = $(".view"), m = $(".course"), from = $(`.text a[data-r="${CSS.escape(id)}"]`); close(); cur = id;
  if (!m.classList.contains("open")) hold(() => m.classList.add("open"));
  const ids = C.ids, i = ids.indexOf(id), step = d => { const n = ids[i + d]; if (n) location.replace(`#/${C.slug}/r/${n}`); }, k = type(r), nav = (t, l, f, off) => el("button", { type: "button", textContent: t, ariaLabel: l, title: l, onclick: f, disabled: off });
  const about = el("div", { className: "about" }); about.innerHTML = [!from?.closest("section")?.textContent.includes(el("p", { innerHTML: r.d || "" }).textContent.trim()) && r.d, r.cap && !String(r.d).includes(esc(r.cap)) && esc(r.cap), r.cr && esc(r.cr), r.l && esc(lic(r.l))].filter(Boolean).map(x => /^<p/.test(x) ? x : `<p>${x}</p>`).join(""); wire(about);
  const acts = el("div", { className: "acts" }), stage = el("div", { className: "stage", tabIndex: 0 });
  const link = (t, u) => acts.append(el("a", { href: u, target: "_blank", rel: "noopener", className: "out", textContent: t }));
  box.replaceChildren(el("div", { className: "head" }, el("h2", { textContent: r.t }), el("div", { className: "nav" }, nav("‹", "Previous item", () => step(-1), i < 1), nav("›", "Next item", () => step(1), i < 0 || i === ids.length - 1), nav("×", "Close", back)), about, acts), stage);
  const put = p => { const old = $("iframe,video,audio", stage); if (old) old.replaceWith(p); else { close(); stage.replaceChildren(p); } };      // the transcript may have taken the player's place
  const say = (t, ...k) => stage.append(el("p", { className: "say" }, t, ...k)), f = r.f && at(r.f);
  if (r.wk) unlock("w", r.wk).then(async x => { const d = el("div", { className: "work", innerHTML: await x.text() }); const own = $$('a[href^="#"]', d).map(a => [a, a.getAttribute("href").slice(1)]); wire(d);
    for (const [a, k] of own) { a.target = ""; a.classList.remove("out"); a.onclick = e => { e.preventDefault(); e.stopPropagation(); $("#" + CSS.escape(k), d)?.scrollIntoView(); }; }      // a link to a word explained elsewhere in the same solution
    if (cur === id) stage.append(d); }).catch(() => say("Couldn’t load this solution. Open it again to retry."));
  else if (r.y) {
    const time = s => String(s || "").split(":").reduce((a, b) => a * 60 + (+b || 0), 0), q = new URLSearchParams({ rel: 0, enablejsapi: 1, playsinline: 1 }); if (r.list) q.set("list", r.list); if (r.st) q.set("start", time(r.st)); if (r.et) q.set("end", time(r.et));
    const v = el("iframe", { src: `https://www.youtube-nocookie.com/embed/${r.y}?${q}`, allow: "autoplay; encrypted-media; fullscreen; picture-in-picture", title: r.t, referrerPolicy: "strict-origin-when-cross-origin" }); stage.append(v);
    if (r.a && /^https?:.*\.(mp4|m4v)$/i.test(r.a)) acts.append(el("button", { type: "button", textContent: /archive\.org/.test(r.a) ? "Play the Internet Archive copy instead" : "Play the video file instead", onclick() { this.remove(); put(el("video", { src: r.a.replace(/^http:/, "https:"), controls: true, autoplay: true })); } }));
    if (r.au) acts.append(el("button", { type: "button", textContent: "Listen to the audio instead", onclick() { this.hidden = true; put(el("audio", { src: r.au, controls: true, autoplay: true })); } }));
    if (r.cc) words(stage, r, id); else if (r.w || r.ch) script(stage, r);
  } else if (r.au) { stage.append(el("audio", { src: r.au, controls: true })); script(stage, r);
  } else if (r.a && k === "video") { if (/\.(mp4|m4v|webm|mp3)$/i.test(r.a)) stage.append(el("video", { src: r.a.replace(/^http:/, "https:"), controls: true })); else say("This video can only be watched where it is kept. ", el("a", { href: r.a, target: "_blank", rel: "noopener", className: "out", textContent: "Open the video" })); if (r.cc) words(stage, r, id); }
  else if (k === "pdf") { if (r.o || !/^https?:/.test(r.f)) pdf(stage, f, id, r.o); else stage.append(el("iframe", { src: f, title: r.t, className: "whole" })); }      // a site that does not let us read its file can still show it
  else if (k === "image") { const i = el("img", { alt: r.t }); if (r.o) { i.dataset.o = r.o; i.dataset.u = f; } else i.src = f; stage.append(i); if (r.o) picture(i); }
  else if (k === "film") { const v = el("video", { controls: true, playsInline: true }); stage.append(v); if (!r.o) v.src = f; else unlock("f", r.o).then(async x => { const u = URL.createObjectURL(new Blob([await x.arrayBuffer()], { type: "video/mp4" })); if (!v.isConnected) return URL.revokeObjectURL(u); v.src = u; done.push(() => URL.revokeObjectURL(u)); }).catch(() => { v.src = f; }); }
  else if (k === "sound") stage.append(el("audio", { src: f, controls: true }));
  else if (k === "text") code(stage, f, id, r.o);
  else if (f && r.o) say(`This kind of file (${(/\.(\w+)$/.exec(r.f) || [, "unknown"])[1].toUpperCase()}${r.s ? ", " + size(r.s) : ""}) can’t be shown on a page. `, el("button", { type: "button", textContent: "Download it", async onclick() { const u = URL.createObjectURL(await (await unlock("f", r.o)).blob()); el("a", { href: u, download: decodeURIComponent(f.split("/").pop()) }).click(); setTimeout(() => URL.revokeObjectURL(u), 6e4); } }));
  else if (f) say(`This kind of file (${(/\.(\w+)$/.exec(r.f) || [, "unknown"])[1].toUpperCase()}${r.s ? ", " + size(r.s) : ""}) can’t be shown on a page. `, el("a", { href: f, textContent: "Download it" }));
  else if (r.gone) say(`${S.name} still lists this file (${decodeURIComponent(r.gone.replace(/^[0-9a-f]{32}_/, ""))}), but has removed it from its public storage.`);
  else say(`${S.name} lists this item without a file.`);
  if (r.tr) acts.append(el("button", { type: "button", textContent: "Transcript as PDF", onclick() { close(); stage.replaceChildren(); pdf(stage, at(r.tr), id); } }));
  if (f && k !== "file") acts.append(el("a", { href: f, target: "_blank", rel: "noopener", textContent: "Original file", className: "out" }));
  if (i >= 0) link(`On ${C.by || S.source}`, r.u || src("resources/" + id));
  for (const a of $$("a.now")) a.classList.remove("now"); for (const a of $$(`a[data-r="${CSS.escape(id)}"]`)) a.classList.add("now", "seen");
  if (i >= 0) { seen.add(id); mem.set("seen:" + C.slug, [...seen]); mem.set("last", { slug: C.slug, item: id, name: r.t }); }
  if (from) { const b = from.getBoundingClientRect(); if (b.top < 60 || b.bottom > innerHeight - 20) from.scrollIntoView({ block: "center" }); }
}
/* Worked solutions (worked/ in the repository): a link right after each original link. WK: {course: {item, "page." + page key, or outside address: [file, title]}}. */
function solved(text) {
  const use = WK[C.slug] || {}, link = i => el("a", { className: "wk", href: `#/${C.slug}/w/${encodeURIComponent(i)}`, textContent: "Worked solution" });
  for (const a of $$("a[data-r], a.out", text)) { const i = a.dataset.r ?? a.href; if (use[i]) a.after(" ", link(i)); }
  for (const s of $$("section[id]", text)) if (use["page." + s.id]) $("h2", s).after(el("p", {}, link("page." + s.id)));
}
/* Real-world examples (examples/ in the repository). They stand right under the line that names the idea: in the lecture notes, which such a page
   shows in full, and in the words of a video. EX.use: {course: {page: {item: [[words to stand under, idea], ...]}}}; the item "" is the page's own text. */
const KIND = { d: "Documented", w: "Worked example with inputs we chose", h: "Hypothetical" }, bare = s => s.normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
async function under(i) {
  const d = await get(`x/${EX.ideas[i][1]}.json`), list = a => `<ul>${a.map(x => `<li>${esc(x)}</li>`).join("")}</ul>`, links = a => a.map(([t, u]) => `<p><a href="${esc(u)}">${esc(t)}</a></p>`).join("");
  const e = el("div", { className: "under", role: "group", ariaLabel: "Real-world examples: " + d.t }); e.innerHTML = d.ex.map(e => `<details><summary><b>${esc(e.t)}.</b> ${esc(e.one)}${e.k === "d" ? "" : ` <i>${e.k === "w" ? "Worked example." : "Hypothetical."}</i>`}</summary><div><p>${KIND[e.k]}. ${esc(e.q[0].toUpperCase() + e.q.slice(1))}.</p>
<p>${esc(e.why)}</p><h5>${e.k === "d" ? "Reported" : "Given"}</h5>${list(e.r)}<h5>Calculated from that</h5>${list(e.c)}<h5>Where it stops working</h5><p>${esc(e.lim)}</p>${e.src.length ? `<h5>${e.src.length > 1 ? "Sources" : "Source"}</h5>${links(e.src)}` : ""}</div></details>`).join("")
    + `<details class="mis"><summary>Common mistakes about ${esc(d.t[0].toLowerCase() + d.t.slice(1))}</summary><div>${d.bad.map(([a, b]) => `<h5>${esc(a)}</h5><p>${esc(b)}</p>`).join("")}${d.badsrc?.length ? "<h5>Source</h5>" + links(d.badsrc) : ""}${d.few ? `<p>${esc(d.few)}</p>` : ""}</div></details>`;
  return wire(e);
}
const later = new IntersectionObserver(es => { for (const x of es) if (x.isIntersecting) { later.unobserve(x.target); notes(x.target); } }, { rootMargin: "900px 0px" });
/* Finds the examples of a page and makes room for its lecture notes, each under the video it belongs to. */
function examples(text) {
  for (const [page, use] of Object.entries(EX?.use[C.slug] || {})) {
    const sec = document.getElementById(page); if (!sec) continue; let last;
    for (const a of $$("a[data-r]", sec)) { const id = a.dataset.r, own = [...(C.r[id]?.d || "").matchAll(/data-r="([^"]*)"/g)].map(m => m[1]).filter(i => type(C.r[i] || {}) === "pdf");
      for (const i of type(C.r[id] || {}) === "pdf" ? use[id] ? [id] : [] : own) { const n = el("div", { className: "note", "data-n": i }); n.use = use[i] || []; const at = a.closest("p,li,td") || a; at.tagName === "P" ? at.after(n) : at.append(n); later.observe(n); last = n; } }
    if (last) last.after(el("p", { className: "credit", textContent: `The examples under the notes were written by Claude, not by ${S.name}. Open a line for its calculation, limits and source.` }));
    for (const [words, i] of use[""] || []) { const b = $$("p,li", sec).find(x => !x.closest(".note") && bare(x.textContent).includes(bare(words))); if (b) under(i).then(e => b.after(e)).catch(() => {}); }
  }
}
/* One PDF of notes as part of the page: cut into strips between its lines, so that examples can stand under the line they belong to. */
async function notes(box) {
  const id = box.dataset.n, r = C.r[id], u = r.f && at(r.f), out = []; let task; try {
    const P = await pdfjs(); task = P.getDocument({ ...(r.o ? { data: await (await unlock("f", r.o)).arrayBuffer() } : { url: u }), ...PDFSET() }); const doc = await task.promise, todo = box.use.map(([w, i]) => ({ w: bare(w), i })), Z = 1.6, D = Z * Math.min(devicePixelRatio > 1 ? 2 : 1.5, 2), pages = [];
    for (let n = 1; n <= doc.numPages; n++) {
      const g = await doc.getPage(n), items = (await g.getTextContent()).items.filter(x => x.str?.trim()), all = items.map(x => x.str).join(" ").trim(); if (all.length < 400 && /ocw\.mit\.edu\/terms/.test(all)) continue;      // MIT’s closing page
      const vp = g.getViewport({ scale: D }), cv = el("canvas", { width: vp.width, height: vp.height }), k = cv.getContext("2d", { willReadFrequently: true }); await g.render({ canvasContext: k, viewport: vp }).promise;
      const foot = items.at(-1); if (/^\d+$/.test(foot?.str.trim()) && vp.convertToViewportPoint(0, foot.transform[5])[1] > vp.height * .8) { const y = vp.convertToViewportPoint(0, foot.transform[5])[1]; k.fillStyle = "#fff"; k.fillRect(0, y - 14 * D, vp.width, 18 * D); }
      const px = new Uint32Array(k.getImageData(0, 0, cv.width, cv.height).data.buffer), ink = new Int32Array(cv.height); let x0 = cv.width, x1 = 0;
      for (let y = 0, j = 0; y < cv.height; y++) for (let x = 0; x < cv.width; x++, j++) if ((px[j] & 0xffffff) !== 0xffffff) { ink[y]++; if (x < x0) x0 = x; if (x > x1) x1 = x; }
      const rows = [...ink.keys()].filter(y => ink[y]); if (!rows.length) continue;
      let s = ""; const own = []; items.forEach((x, i) => { const b = bare(x.str); s += b; for (let c = 0; c < b.length; c++) own.push(i); });
      const cuts = []; for (const t of todo) { if (t.done) continue; const f = s.indexOf(t.w); if (f < 0) continue; t.done = 1; const it = items[own[f + t.w.length - 1]], y0 = Math.round(vp.convertToViewportPoint(0, it.transform[5])[1]); let best = y0; for (let y = y0; y < Math.min(cv.height, y0 + 16 * D); y++) { if (!ink[y]) { best = y; break; } if (ink[y] < ink[best]) best = y; } cuts.push([best, t.i]); }
      pages.push({ cv, x0, x1, a: rows[0], b: rows.at(-1) + 1, cuts: cuts.sort((p, q) => p[0] - q[0]), all });
    }
    const L = Math.min(...pages.map(p => p.x0)), W = Math.max(...pages.map(p => p.x1)) - L + 1, gap = 5 * D;
    for (const p of pages) { let y = p.a; for (const [c, i] of [...p.cuts, [p.b, null]]) { const h = Math.min(c, p.b) - y; if (h > 2) { const s = el("canvas", { width: W, height: h + gap, role: "img", ariaLabel: p.all }); if (y > p.a) s.setAttribute("aria-hidden", "true"); const k = s.getContext("2d"); k.fillStyle = "#fff"; k.fillRect(0, 0, W, h + gap); k.drawImage(p.cv, L, y, W, h, 0, 0, W, h); s.style.width = W / D * Z + "px"; out.push(s); } y = Math.max(y, c); if (i) out.push(await under(i)); } }
    for (const t of todo) if (!t.done) out.push(await under(t.i));
  } catch (e) { console.warn(e); out.splice(0, 1e9, el("p", { className: "meta" }, "Couldn’t show these notes here. ", el("a", { href: `#/${C.slug}/r/${id}`, "data-r": id, textContent: "Open them" }))); for (const [, i] of box.use) out.push(await under(i).catch(() => "")); } finally { task?.destroy(); }
  if (!box.isConnected) return; const above = box.getBoundingClientRect().bottom <= 60, h = document.body.offsetHeight; box.replaceChildren(...out); if (above) scrollBy(0, document.body.offsetHeight - h);
}
async function code(stage, u, id, own) {
  let t; try { const r = own ? await unlock("f", own) : await fetch(u); if (!r.ok) throw r; t = await r.text(); } catch { if (cur === id) stage.append(el("p", { className: "say", textContent: "Couldn’t load this file. Try Original file above." })); return; }
  if (cur !== id) return;
  if (/\.ipynb$/i.test(u)) try { t = JSON.parse(t).cells.map(c => [].concat(c.source).join("") + (c.outputs || []).map(o => "\n→ " + [].concat(o.text || o.data?.["text/plain"] || "").join("")).join("")).join("\n\n— — —\n\n"); } catch {}
  stage.append(el("pre", { textContent: t.slice(0, 2e6) }));
}
/* The words of a video, from its caption file. Click a line to jump there. */
async function words(stage, r, id) {
  let t; try { const x = await fetch(at(r.cc)); if (!x.ok) throw x; t = await x.text(); } catch { return; } if (cur !== id) return;
  const box = el("div", { className: "words" }), sec = s => s.replace(",", ".").split(":").reduce((a, b) => a * 60 + parseFloat(b), 0); let line = "", from = 0, last = "";
  const put = () => { if (line) box.append(el("span", { textContent: line.trim() + " ", "data-t": from })); line = ""; };
  for (const b of t.replace(/\r/g, "").split(/\n{2,}/)) { const m = /((?:\d+:)?\d+:\d+[.,]\d+)\s*-->[^\n]*\n([\s\S]+)/.exec(b); if (!m) continue; const s = new DOMParser().parseFromString(m[2], "text/html").body.textContent.replace(/\s+/g, " ").trim(); if (!s || s === last) continue; last = s; if (!line) from = sec(m[1]); line += s + " "; if (/[.?!]["”)]?$/.test(s) || line.length > 260) put(); } put();
  jump(box, stage); if (box.childNodes.length) stage.append(box);
  const spans = [...box.children]; let all = ""; const own = []; for (const x of spans) { const b = bare(x.textContent); all += b; for (let c = 0; c < b.length; c++) own.push(x); }
  for (const use of Object.values(EX?.use[C.slug] || {})) for (const [w, i] of use[id] || []) { const f = all.indexOf(bare(w)); if (f >= 0) under(i).then(e => own[f + bare(w).length - 1].after(e)).catch(() => {}); }
}
function jump(box, stage) { box.onclick = e => { const s = e.target.closest("[data-t]")?.dataset.t; if (s == null || String(getSelection())) return; const v = $("video,audio", stage), y = $("iframe", stage); if (v) { v.currentTime = +s; v.play(); } else for (const [func, args] of [["seekTo", [+s, true]], ["playVideo", []]]) y?.contentWindow.postMessage(JSON.stringify({ event: "command", func, args }), "*"); }; }
/* A transcript that comes as text, with the chapter times in its headings. */
function script(stage, r) {
  const box = el("div", { className: "words script" }); box.innerHTML = r.w || ""; let n = 0;
  for (const h of $$("h2,h3,h4", box)) { const m = /\s*\[(\d+):(\d+):(\d+)\]\s*$/.exec(h.textContent); if (m) { h.textContent = h.textContent.slice(0, m.index); h.dataset.t = m[1] * 3600 + m[2] * 60 + +m[3]; h.title = "Go to this part"; n++; } }
  if (!n && r.ch) box.prepend(...r.ch.map(([t, x]) => el("h3", { textContent: x, "data-t": t, title: "Go to this part" })));
  wire(box); jump(box, stage); if (box.childNodes.length) stage.append(box);
}
let PDF; const pdfjs = () => PDF ??= import("./pdf/pdf.min.mjs").then(p => { p.GlobalWorkerOptions.workerSrc = new URL("pdf/pdf.worker.min.mjs", document.baseURI).href; return p; });
const PDFSET = () => ({ isEvalSupported: false, standardFontDataUrl: new URL("pdf/fonts/", document.baseURI).href, cMapUrl: S.files + "/pdfjs/web/cmaps/", cMapPacked: true });
async function pdf(stage, u, id, own) {
  const wait = el("p", { className: "say", role: "status", textContent: "Loading." }); stage.append(wait); const here = () => cur === id && stage.isConnected && wait.dataset.off == null; let task, watch; done.push(() => { wait.dataset.off = 1; watch?.disconnect(); task?.destroy(); });
  try {
    const P = await pdfjs(); if (!here()) return;
    task = P.getDocument({ ...(own ? { data: await (await unlock("f", own)).arrayBuffer() } : { url: u }), ...PDFSET() }); const doc = await task.promise, first = await doc.getPage(1); if (!here()) return;
    wait.remove(); const v1 = first.getViewport({ scale: 1 }), pages = [], width = () => Math.min(stage.clientWidth, 1000);
    const paint = async p => { if (p.busy) return; p.busy = 1; try {
      const g = await doc.getPage(p.n), b = g.getViewport({ scale: 1 }), w = width(), scale = w / b.width, vp = g.getViewport({ scale }), dpr = Math.min(devicePixelRatio || 1, 2.5), big = Math.min(dpr, Math.sqrt(16e6 / (vp.width * vp.height)));
      p.e.style.width = w + "px"; p.e.style.aspectRatio = `${b.width}/${b.height}`; const cv = el("canvas", { width: vp.width * big, height: vp.height * big }); await g.render({ canvasContext: cv.getContext("2d"), viewport: g.getViewport({ scale: scale * big }) }).promise; if (!here() || !p.near) return;
      const tl = el("div", { className: "tl" }); tl.style.setProperty("--scale-factor", scale); p.e.replaceChildren(cv, tl); await new P.TextLayer({ textContentSource: g.streamTextContent(), container: tl, viewport: vp }).render();
      for (const a of await g.getAnnotations()) if (a.subtype === "Link" && a.url) { const [x1, y1, x2, y2] = vp.convertToViewportRectangle(a.rect), l = el("a", { href: a.url, target: "_blank", rel: "noopener", title: a.url, ariaLabel: a.url }); Object.assign(l.style, { left: Math.min(x1, x2) / vp.width * 100 + "%", top: Math.min(y1, y2) / vp.height * 100 + "%", width: Math.abs(x2 - x1) / vp.width * 100 + "%", height: Math.abs(y2 - y1) / vp.height * 100 + "%" }); p.e.append(l); }
      p.drawn = 1; } catch (e) { if (here()) console.warn(e); } finally { p.busy = 0; if (!p.near) p.e.replaceChildren(); } };
    watch = new IntersectionObserver(es => { for (const x of es) { const p = pages[x.target.dataset.i]; p.near = x.isIntersecting; if (p.near) paint(p); else if (!p.busy) { p.e.replaceChildren(); p.drawn = 0; } } }, { root: stage, rootMargin: "120% 0px" });
    for (let n = 1; n <= doc.numPages; n++) { const e = el("div", { className: "pg", "data-i": n - 1 }); e.style.width = width() + "px"; e.style.aspectRatio = `${v1.width}/${v1.height}`; pages.push({ n, e }); stage.append(e); watch.observe(e); }
    let w0 = width(), t; const ro = new ResizeObserver(() => { clearTimeout(t); t = setTimeout(() => { if (width() === w0 || !here()) return; w0 = width(); for (const p of pages) { p.e.style.width = w0 + "px"; if (p.near) paint(p); } }, 200); }); ro.observe(stage); done.push(() => ro.disconnect());
  } catch (e) { if (!here()) return; console.warn(e); wait.remove(); stage.append(el("p", { className: "say" }, "Couldn’t show this PDF here. ", el("a", { href: u, target: "_blank", rel: "noopener", className: "out", textContent: "Open the file" }))); }
}

/* ---------- addresses */
let inside = 0; const route = () => { const m = /^#\/([^/]+)(?:\/(p|r|w)\/(.*))?$/.exec(location.hash); const d = s => { try { return decodeURIComponent(s); } catch { return s; } }; return m ? [m[1], m[2] || "", d(m[3] || "")] : []; };
function back() { if (inside) history.back(); else { history.replaceState(null, "", `#/${C.slug}`); go(); } }
let turn = 0; async function go() {
  const [slug, what, id] = route(), c = slug && BY.get(slug), my = ++turn; if (!c) { if (C) { stop(); C = null; stop = () => {}; } library(); return; }
  if (!C) libY = scrollY;
  if (C?.slug !== slug) { if (!await course(c) || my !== turn) return; scrollTo(0, 0); }
  if (what === "r" && C.r[id]) { if (cur !== id) open(id); return; }
  if (what === "w" && WK[slug]?.[id]) { const [f, t] = WK[slug][id]; if (cur !== "w:" + id) open("w:" + id, { t: "Worked solution: " + t, wk: f, d: "Written by an AI, not by the school. The question is the school’s." }); return; }
  if (what === "r") return void showPage("*all");
  if (cur != null) { const y = scrollY; shut(); if (!what) return; }
  if (what === "p") showPage(id);
}
function showPage(k) { const e = k ? document.getElementById(k) || document.getElementById(k.split("#")[0]) || (k[0] === "*" ? document.getElementById("*all") : null) : null; if (k && !e && !k.startsWith("*")) return; if (e?.tagName === "DETAILS") e.open = true; e ? e.scrollIntoView() : scrollTo(0, 0); if (e) requestAnimationFrame(() => e.scrollIntoView()); }
addEventListener("click", e => {
  const a = e.target.closest?.("a"); if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
  if (a.dataset.y && C) { e.preventDefault(); open("yt:" + a.dataset.y, { t: a.textContent.trim() || "Video", y: a.dataset.y }); return; }
  if (a.dataset.r != null && C) { e.preventDefault(); if (cur != null) location.replace(a.href); else { inside = 1; location.hash = new URL(a.href).hash; } return; }
  if (a.classList.contains("wk") && C) { e.preventDefault(); if (cur != null) location.replace(a.href); else { inside = 1; location.hash = new URL(a.href).hash; } return; }
  if (a.dataset.p != null && a.hash === location.hash) { e.preventDefault(); showPage(a.dataset.p); }
  else if (a.dataset.p != null && C && cur != null) { e.preventDefault(); if (innerWidth <= 820) return void (location.hash = a.hash); showPage(a.dataset.p); }      // read on beside the open item
});
addEventListener("keydown", e => { if (/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName) || e.metaKey || e.ctrlKey || e.altKey || cur == null) return; const b = $$(".view .nav button"); if (e.key === "Escape") back(); else if (e.key === "ArrowLeft" && !b[0].disabled) b[0].click(); else if (e.key === "ArrowRight" && !b[1].disabled) b[1].click(); });
history.scrollRestoration = "manual"; addEventListener("hashchange", go); go();
})();
