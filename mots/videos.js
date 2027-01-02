"use strict";
/* The Videos tab of MotTok: videos grouped by what the TEF asks for, with a subtitle for every word. Data: scripts/mots/video_build.py.
   videos.json lists the videos. v/ID.json (v/ID-FROM.json for a clip, which runs from v.from to v.to) holds the lines: [starts a sentence?, [seconds, French, sound, English], ...]. The video plays in YouTube's own player. */
const vfeed = document.querySelector("#videos"), SPEEDS = [1, .9, .75, .6], MODES = ["all", "fr", "off"];
/* what each group of videos trains, and what to take from it */
const TASKS = {
  official: ["Official workshops", "All", "How the test runs and what the examiners look for. Watch these before any other advice."],
  news: ["Tell a news story", "Writing A", "How the story opens (who, where, when), what the witnesses say, and how it ends."],
  call: ["Call for information", "Speaking A", "Polite questions, asking again when something is unclear, and reactions to bad news."],
  friend: ["Convince a friend", "Speaking B", "How one person insists and the other resists: a reason, an example, an answer to the objection."],
  debate: ["For or against", "Writing B", "How people give ground first and then answer: certes, d'accord, mais, par contre, au contraire."],
  mock: ["TEF role plays", "Speaking A and B", "The pace and the turn-taking. Don't learn the answers by heart."],
  report: ["Long reports", "Listening, reading", "Arguments, figures and examples on TEF topics."],
};
const keyOf = v => v.id + (v.from ? "-" + v.from : ""), placeOf = v => store.get("v:" + keyOf(v), 0) || v.from || 0;
let V = null, slides = [], on = -1, yt = null, lines = [], row = -1, word = -1, clock = 0, playing = false, begun = false;

const first = all => all.split(/[,;](?![^(]*\))/)[0].trim();
const long = v => { const m = Math.max(1, Math.round(v.sec / 60)); return m === 1 ? "1 minute" : `${m} minutes`; };
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
async function openVideos() {
  try { if (!V) { const r = await fetch("videos.json", { cache: "no-cache" }); if (!r.ok) throw new Error("HTTP " + r.status); V = await r.json(); } } catch { V = null; if (tab === "videos") { $("#note").textContent = ""; say("Couldn’t load the videos. Try again."); } return; }
  if (tab !== "videos") return;
  $("#note").textContent = "";
  if (!slides.length) { slides = V.map((v, k) => h("section", { class: "vid o", "aria-label": v.title })); vfeed.append(...slides); }
  const at = V.findIndex(v => keyOf(v) === store.get("video", "")); on = -1; goVideo(Math.max(0, at), true);
}
function stopVideo() {
  clearInterval(clock); clock = 0; playing = false;
  if (yt) { keep(); try { yt.destroy(); } catch {} yt = null; }
}
const keep = () => { const t = yt?.getCurrentTime?.() || 0; if (V[on] && t > (V[on].from || 0) + 3 && t < (V[on].to || 1e9)) store.set("v:" + keyOf(V[on]), Math.floor(t)); };

function slide(k) {
  const v = V[k], s = slides[k], at = placeOf(v) - (v.from || 0);
  s.replaceChildren(h("div", { class: "vin" },
    h("div", { class: "screen" }, h("button", { type: "button", class: "start", onclick: () => start() }, icon("play"), h("b", { lang: "fr" }, v.title), h("span", {}, at ? `Continue from ${mmss(at)}` : long(v)))),
    h("div", { class: "vside" },
      h("div", { class: "vhead" }, h("div", {}, h("h1", { lang: "fr" }, v.title), h("p", {}, `${TASKS[v.task][0]} · ${v.by}`)),
        h("div", { class: "vmore" }, h("button", { type: "button", class: "pill", onclick: () => textSheet() }, "Text"), h("button", { type: "button", class: "pill", onclick: () => practise() }, "Practise"))),
      h("div", { class: "sub", lang: "fr" }), h("div", { class: "tell" }),
      h("div", { class: "vbar" },
        h("button", { type: "button", class: "round", "aria-label": "Repeat this line, or go back one", onclick: () => line(-1) }, icon("prev")),
        h("button", { type: "button", class: "round play", "aria-label": "Play", onclick: () => toggle() }, icon("play")),
        h("button", { type: "button", class: "round", "aria-label": "Next line", onclick: () => line(1) }, icon("next")),
        h("button", { type: "button", class: "pill rate", "aria-label": "Speed", onclick: () => { store.set("speed", SPEEDS[(SPEEDS.indexOf(store.get("speed", 1)) + 1) % SPEEDS.length]); rate(); } }),
        h("button", { type: "button", class: "pill mode", onclick: () => { store.set("subs", MODES[(MODES.indexOf(store.get("subs", "all")) + 1) % 3]); mode(); } })))));
}
const rate = () => { const r = store.get("speed", 1); slides[on].querySelector(".rate").textContent = r + "×"; yt?.setPlaybackRate(r); };
const mode = () => { const m = store.get("subs", "all"); slides[on].querySelector(".mode").textContent = { all: "All lines", fr: "French only", off: "No subtitles" }[m]; slides[on].dataset.subs = m; };

async function goVideo(k, jump) {
  k = Math.max(0, Math.min(V.length - 1, k)); if (jump) vfeed.scrollTo({ top: k * vfeed.clientHeight, behavior: "instant" });
  if (k === on) return;
  stopVideo(); on = k; lines = []; row = word = -1; slides.forEach((s, j) => { if (Math.abs(j - k) <= 1) slide(j); else s.replaceChildren(); s.inert = j !== k; });
  const v = V[k], s = slides[k]; rate(); mode(); store.set("video", keyOf(v));
  $("#count").replaceChildren(icon("list"), `${k + 1} / ${V.length}`); document.title = `${v.title} · MotTok`;
  for (const j of [k - 1, k + 1]) if (slides[j]) { slides[j].querySelector(".rate").textContent = store.get("speed", 1) + "×"; }
  if (begun) start();
  try { const r = await fetch(`v/${keyOf(v)}.json`); if (!r.ok) throw new Error("HTTP " + r.status); const got = await r.json(); if (on !== k) return; lines = got; paint(placeOf(v)); }
  catch { if (on === k) s.querySelector(".sub").replaceChildren(h("p", { class: "en", lang: "en" }, "Couldn’t load the subtitles."), h("button", { type: "button", class: "pill", onclick: () => { on = -1; goVideo(k); } }, "Try again")); }
}
vfeed.addEventListener("scroll", () => { const H = vfeed.clientHeight; if (!H || !V || on < 0) return; const k = Math.round(vfeed.scrollTop / H); if (k !== on && Math.abs(vfeed.scrollTop - k * H) < H * .2) goVideo(k); }, { passive: true });
new ResizeObserver(() => { if (on >= 0 && vfeed.clientHeight) vfeed.scrollTo({ top: on * vfeed.clientHeight, behavior: "instant" }); if (row >= 0) fitSub(); }).observe(vfeed);

function broken(k) {
  if (on !== k) return; stopVideo();
  slides[k].querySelector(".screen").replaceChildren(h("div", { class: "start" }, h("p", {}, "The video didn’t load."), h("p", {}, h("button", { type: "button", class: "pill", onclick: () => { slide(k); rate(); mode(); paint(placeOf(V[k]), true); start(); } }, "Try again")), link("Watch it on YouTube", `https://www.youtube.com/watch?v=${V[k].id}`)));
}
function start(from) {
  if (yt) return;
  const k = on, v = V[k], at = from ?? placeOf(v), box = h("div", {}); begun = true; hush();
  slides[k].querySelector(".screen").replaceChildren(box);
  yt = new YT.Player(box, { videoId: v.id, width: "100%", height: "100%", playerVars: { autoplay: 1, playsinline: 1, rel: 0, cc_load_policy: 0, iv_load_policy: 3, hl: "fr", start: Math.floor(at) || 0 },
    events: {
      onReady: () => { if (on === k && yt) { yt.setPlaybackRate(store.get("speed", 1)); if (from != null) yt.seekTo(from, true); yt.playVideo(); } },
      onStateChange: e => { if (on !== k) return; state(e.data === 1); if (e.data === 0) store.set("v:" + keyOf(v), 0); },
      onError: () => broken(k) } });
}
document.querySelector("script[src*='yt.js']").addEventListener("error", () => { if (yt && on >= 0) broken(on); });
function state(p) {
  playing = p; const b = slides[on].querySelector(".play"); b.setAttribute("aria-label", p ? "Pause" : "Play"); b.replaceChildren(icon(p ? "pause" : "play"));
  clearInterval(clock); clock = 0; if (p) { slides[on].querySelector(".tell").replaceChildren(); if (row >= 0) fitSub(); clock = setInterval(tick, 60); } else keep();
}
let saved = 0;
function tick() {
  const t = yt?.getCurrentTime?.(), v = V[on]; if (t == null) return; paint(t);
  if (v.to && t >= v.to) { store.set("v:" + keyOf(v), 0); saved = v.from || 0; yt.pauseVideo(); yt.seekTo(saved, true); return; }
  if (Math.abs(t - saved) > 5) { saved = t; keep(); }
}
const toggle = () => { if (!yt) start(); else if (playing) yt.pauseVideo(); else { hush(); yt.playVideo(); } };
function seek(t) { paint(t, true); if (yt) { yt.seekTo(t, true); yt.playVideo(); } else start(t); }
/* back: to the start of this line, or to the one before when the line has just begun */
function line(d) { if (!lines.length) return; const now = yt?.getCurrentTime?.() ?? lines[Math.max(0, row)][1][0]; let k = Math.max(0, row); if (d > 0) k++; else if (now - lines[k][1][0] < 1.2 || !yt) k--; seek(Math.max(0, lines[Math.max(0, Math.min(lines.length - 1, k))][1][0] - .05)); }

/* the line being said, and in it the word being said */
function paint(t, again) {
  if (!lines.length) return;
  let a = 0, b = lines.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (lines[m][1][0] <= t + .15) a = m; else b = m - 1; }
  const box = slides[on].querySelector(".sub");
  if (a !== row || again || !box.firstChild) {
    row = a; word = -1;
    box.replaceChildren(...lines[a].slice(1).map(([, fr, ipa, en]) => h("button", { type: "button", onclick: () => tell(fr, ipa, en) }, h("b", {}, fr), h("span", { class: "ipa", lang: "fr-fonipa" }, ipa.split("|")[0]), h("i", { lang: "en" }, first(en)))));
    fitSub();
  }
  let w = -1; lines[a].slice(1).forEach((x, j) => { if (x[0] <= t + .06) w = j; });
  if (w !== word) { box.children[word]?.classList.remove("now"); box.children[w]?.classList.add("now"); word = w; }
}
const fitSub = () => { const box = slides[on].querySelector(".sub"); for (const z of [1, .9, .8, .7, .6]) { box.style.setProperty("--k", z); if (box.scrollHeight <= box.clientHeight) break; } };
function tell(fr, ipa, en) {
  if (playing) yt.pauseVideo();
  const t = fr.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}']+$/gu, "");
  slides[on].querySelector(".tell").replaceChildren(h("button", { type: "button", class: "round", "aria-label": `Hear ${t}`, onclick: () => speak(t) }, icon("sound")), h("p", {}, h("b", { lang: "fr" }, t), ipa ? h("span", { class: "ipa", lang: "fr-fonipa" }, ` /${ipa.split("|")[0]}/ `) : " ", en || "no meaning noted")); fitSub();
}
function videoKey(e) {
  if (e.target.closest?.("button,a") && (e.key === " " || e.key === "Enter")) return;
  const go = { " ": toggle, ArrowLeft: () => line(-1), ArrowRight: () => line(1), ArrowDown: () => goTo(1), PageDown: () => goTo(1), ArrowUp: () => goTo(-1), PageUp: () => goTo(-1) }[e.key];
  if (go) { e.preventDefault(); go(); }
}
const goTo = d => vfeed.scrollTo({ top: Math.max(0, Math.min(V.length - 1, on + d)) * vfeed.clientHeight, behavior: calm.matches ? "instant" : "smooth" });

// ---------- sheets ----------
function textSheet() {
  if (!lines.length) return; if (playing) yt.pauseVideo();
  const out = []; let at = null;
  lines.forEach((l, i) => { if (l[0] || !out.length) out.push({ t: l[1][0], i, s: "" }); const o = out[out.length - 1]; for (const [, fr] of l.slice(1)) o.s += (o.s && !/['’]$/.test(o.s) && !fr.startsWith("-") ? " " : "") + fr; if (i <= row) at = o; });
  const box = h("div", { class: "text" }, out.map(o => h("button", { type: "button", "aria-current": o === at ? "true" : null, onclick: () => { sheet.close(); seek(Math.max(0, o.t - .05)); } }, h("span", {}, mmss(Math.max(0, o.t - (V[on].from || 0)))), h("span", { lang: "fr" }, o.s))));
  openSheet(h("h2", { lang: "fr" }, V[on].title), h("p", { class: "en" }, "Tap a sentence to hear it in the video."), box); box.querySelector("[aria-current]")?.scrollIntoView({ block: "center" });
}
function practise() {
  const v = V[on], part = (t, ...x) => h("section", {}, h("h3", {}, t), ...x), T = TASKS[v.task]; if (playing) yt.pauseVideo();
  openSheet(h("h2", { lang: "fr" }, v.title), h("p", { class: "tag" }, `TEF sections: ${v.skills}`), [
    part("Listen for", h("p", { class: "en" }, T[2])),
    v.use && part("Phrases to reuse", h("div", { class: "list" }, v.use.map(([t, fr, en]) => h("button", { type: "button", class: "go", onclick: () => { sheet.close(); seek(Math.max(0, t - .3)); } }, h("b", { lang: "fr" }, fr), h("span", {}, en))))),
    v.speak && part("Speaking", h("p", { class: "fr", lang: "fr" }, v.speak)), v.write && part("Writing", h("p", { class: "fr", lang: "fr" }, v.write))],
    h("footer", {}, v.use ? h("p", {}, "Tap a phrase to hear it in the video.") : null, !v.speak && !v.write ? null : h("p", {}, "The speaking and writing subjects were written by Claude in the style of the exam. They are not official subjects.")));
}
function videoList() {
  if (!V) return; if (playing) yt.pauseVideo();
  const item = (v, k) => h("button", { type: "button", class: "go", "aria-current": k === on ? "true" : null, onclick: () => { sheet.close(); goVideo(k, true); } }, h("b", { lang: "fr" }, v.title), h("span", {}, `${v.topic}, ${Math.max(1, Math.round(v.sec / 60))} min`));
  const box = h("div", {}, Object.entries(TASKS).filter(([t]) => V.some(v => v.task === t)).map(([t, [name, part]]) => h("section", { class: "group" }, h("h3", {}, name, h("span", {}, part)), h("div", { class: "list" }, V.map((v, k) => v.task === t ? item(v, k) : null)))));
  openSheet(h("h2", {}, "Videos"), box,
    h("footer", {}, h("p", {}, "The videos belong to the channels named under them and play from YouTube. Where a video came with French subtitles, Claude compared them with YouTube’s automatic ones and corrected the mistakes. For the others, Claude corrected the automatic ones and added the punctuation. Claude can’t hear the videos, so a few words may still differ from what is said. Each word’s time comes from the automatic subtitles."), h("p", {}, "The sound under a word is missing where no dictionary had it, mostly names.")));
}
