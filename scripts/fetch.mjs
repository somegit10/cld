// Pulls Pinterest RSS feeds listed in feeds.txt, filters out noise, writes docs/pins.json.
// No dependencies; needs Node 18+.
import { readFile, writeFile } from 'node:fs/promises';

const root = new URL('..', import.meta.url);
// feeds.txt lines: "user/board | Topic"
const lines = (await readFile(new URL('feeds.txt', root), 'utf8'))
  .split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#'))
  .map(l => { const [src, cat] = l.split('|').map(x => x.trim()); return { src, cat: cat || 'Mixed' }; });
const feeds = lines.map(l => l.src);
const perSource = 30; // cap per feed so no single topic floods the wall
const f = JSON.parse(await readFile(new URL('filters.json', root), 'utf8'));
const outFile = new URL('docs/pins.json', root);

const decode = s => s
  .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"')
  .replace(/&#39;|&apos;/g, "'").replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n))
  .replace(/&amp;/g, '&');
const tag = (xml, t) => { const m = xml.match(new RegExp(`<${t}[^>]*>([\\s\\S]*?)</${t}>`)); return m ? decode(m[1]).trim() : ''; };
const strip = html => html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
// Ask for the larger rendition instead of the 236px thumbnail.
const bigger = src => src.replace(/i\.pinimg\.com\/\d+x(\d+)?\//, 'i.pinimg.com/736x/');

const safeDate = s => { const d = new Date(s); return isNaN(d) ? new Date().toISOString() : d.toISOString(); };

function urlFor(src) {
  if (/^https?:/.test(src)) return src;
  const [user, board] = src.replace(/^\/|\/$/g, '').split('/');
  return board ? `https://www.pinterest.com/${user}/${board}.rss` : `https://www.pinterest.com/${user}/feed.rss`;
}

function noisy(pin) {
  const text = `${pin.title} ${pin.text}`.toLowerCase();
  if (f.blockWords.some(w => text.includes(w.toLowerCase()))) return 'word';
  if (pin.out && f.blockDomains.some(d => pin.out.toLowerCase().includes(d))) return 'domain';
  if (f.requireWords.length && !f.requireWords.some(w => text.includes(w.toLowerCase()))) return 'require';
  if (pin.text.length < f.minDescriptionChars) return 'short';
  return '';
}

let old = [];
try { old = JSON.parse(await readFile(outFile, 'utf8')).pins || []; } catch {}

const seen = new Set();
const pins = [];
const stats = { fetched: 0, kept: 0, dropped: {}, bySource: {}, failed: [] };

for (const { src, cat } of lines) {
  let n = 0;
  try {
    const res = await fetch(urlFor(src), { headers: { 'user-agent': 'Mozilla/5.0 (Driftboard RSS reader)' } });
    if (!res.ok) { console.warn(`! ${src}: HTTP ${res.status}`); stats.failed.push(src); continue; }
    const xml = await res.text();
    for (const [item] of xml.matchAll(/<item>[\s\S]*?<\/item>/g)) {
      stats.fetched++;
      const desc = tag(item, 'description');
      const img = desc.match(/<img[^>]+src="([^"]+)"/)?.[1];
      const out = desc.match(/<a[^>]+href="([^"]+)"/)?.[1] || '';
      const pin = {
        id: tag(item, 'guid') || tag(item, 'link'),
        link: tag(item, 'link'),
        title: tag(item, 'title'),
        text: strip(desc).slice(0, 280),
        img: img ? bigger(img) : '',
        out: /pinterest\.com\/pin\//.test(out) ? '' : out,
        date: safeDate(tag(item, 'pubDate')),
        board: src,
        cat
      };
      const key = pin.img.split('/').pop() || pin.id;
      let why = !pin.img ? 'noimage' : seen.has(key) ? 'duplicate' : noisy(pin);
      if (why) { stats.dropped[why] = (stats.dropped[why] || 0) + 1; continue; }
      if (n >= perSource) { stats.dropped.cap = (stats.dropped.cap || 0) + 1; continue; }
      seen.add(key); pins.push(pin); n++;
    }
  } catch (e) { console.warn(`! ${src}: ${e.message}`); stats.failed.push(src); }
  stats.bySource[src] = n;
  if (!n && !stats.failed.includes(src)) stats.failed.push(src);
}

// Keep older pins too so the wall grows over time; newest first.
const catOf = Object.fromEntries(lines.map(l => [l.src, l.cat]));
for (const p of old) { if (!feeds.includes(p.board)) continue; p.cat = catOf[p.board]; const k = p.img.split('/').pop() || p.id; if (!seen.has(k) && !noisy(p)) { seen.add(k); pins.push(p); } }
pins.sort((a, b) => b.date.localeCompare(a.date));
const final = pins.slice(0, f.maxPins);
stats.kept = final.length;

await writeFile(outFile, JSON.stringify({ updated: new Date().toISOString(), sources: feeds, stats, pins: final }, null, 1));
console.log(JSON.stringify(stats, null, 1));
