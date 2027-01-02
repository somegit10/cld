(async () => {
  const $ = s => document.querySelector(s), app = $("#app"), find = $("#find"), jump = $("#jump"), count = $("#count"), box = $("#source");
  let d;
  try { const r = await fetch("content.json"); if (!r.ok) throw r; d = await r.json(); } catch { app.firstElementChild.textContent = "Couldn’t load. Check the connection and reload."; return; }
  app.innerHTML = d.html;
  for (const a of app.querySelectorAll('a[href^="http"]')) { a.target = "_blank"; a.rel = "noopener noreferrer"; }
  jump.append(new Option("Jump to", ""), ...d.jump.map(([id, t, level]) => new Option((level > 2 ? "\u2003" : "") + t, id)));
  jump.addEventListener("change", () => { const to = document.getElementById(jump.value); jump.value = ""; if (!to) return; if (find.value) { find.value = ""; search(); } to.scrollIntoView(); });

  // Search hides what doesn't match, then the headings and tables with nothing left under them.
  const plain = s => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[–—]/g, "-").toLowerCase();
  const items = [...app.querySelectorAll(".from, .t > p, .t > ol > li, .refs li, .dir tbody tr, figure, .more li")].map(e => [e, plain(e.textContent)]);
  const groups = [...app.querySelectorAll(".dir, .more ul, .refs, .t > ol")], heads = [...app.querySelectorAll("h1, h2, h3")];
  function search() {
    const words = plain(find.value).split(/\s+/).filter(Boolean); let n = 0;
    for (const [e, t] of items) { const yes = words.every(w => t.includes(w)); e.hidden = !yes; n += yes; }
    for (const g of groups) g.hidden = words.length > 0 && !g.querySelector(g.matches(".dir") ? "tbody tr:not([hidden])" : "li:not([hidden])");
    const flow = [...app.querySelectorAll("h1, h2, h3, .from, .t > p, figure, .dir, .more ul, .refs, .t > ol")];
    heads.forEach(h => { const lv = +h.tagName[1]; let seen = false; for (let i = flow.indexOf(h) + 1; i < flow.length && !seen; i++) { const x = flow[i]; if (/^H\d$/.test(x.tagName)) { if (+x.tagName[1] <= lv) break; } else seen = !x.hidden; } h.hidden = words.length > 0 && !seen; });
    count.textContent = words.length ? n ? n + " found" : "Nothing found" : "";
  }
  let wait; find.addEventListener("input", () => { clearTimeout(wait); wait = setTimeout(() => { search(); scrollTo(0, 0); }, 120); });

  const shut = () => { box.hidden = true; };
  app.addEventListener("click", e => {
    const a = e.target.closest("sup a"), b = e.target.closest(".pick button");
    if (a) { e.preventDefault(); const li = document.getElementById(a.hash.slice(1)); box.firstElementChild.replaceChildren(...[...li.childNodes].map(x => x.cloneNode(true))); box.hidden = false; }
    if (b) { for (const x of b.parentNode.querySelectorAll("button")) x.setAttribute("aria-pressed", x === b); for (const tr of b.closest("figure").querySelectorAll("tbody tr")) tr.hidden = !!b.dataset.domain && tr.dataset.domain !== b.dataset.domain; }
  });
  box.querySelector("button").addEventListener("click", shut);
  addEventListener("keydown", e => { if (e.key === "Escape") shut(); });
})();
