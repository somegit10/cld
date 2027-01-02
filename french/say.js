"use strict";
/* How each French word sounds where it stands. The list of words is say.json, built by scripts/french_say.py from three
   dictionaries: a word is in it only when at least two sources agree, or when it was checked by hand. This file decides what a list
   cannot: words with two sounds (plus, tous, est), linked sounds (les‿amis), and numbers. No sound is better than a wrong one. */
const FrenchSay = (() => {
  let WORDS = {}, FORMS = new Set(), NOUNS = new Set();
  const load = (d, nouns) => { WORDS = d.words; FORMS = new Set(d.adj.split(" ")); NOUNS = nouns || NOUNS; };
  const re = s => new RegExp("^(?:" + s + ")$"), has = (r, a) => !!a && r.test(a.k);
  const SHORT = { "c'": "s", "d'": "d", "j'": "ʒ", "l'": "l", "m'": "m", "n'": "n", "s'": "s", "t'": "t", "qu'": "k", "jusqu'": "ʒysk", "lorsqu'": "lɔʁsk", "puisqu'": "pɥisk", "quoiqu'": "kwak" };
  const LONE = { c: "s", d: "d", j: "ʒ", l: "l", m: "m", n: "n", s: "s", t: "t", qu: "k" };             // "c est", with the apostrophe lost
  const SUBJ = re("je|j'|tu|il|elle|on|nous|vous|ils|elles|ça|c'|ce"), THEY = re("ils|elles"), CLITIC = re("ne|n'|me|m'|te|t'|se|s'|le|la|les|l'|y|en|lui|leur|nous|vous");
  const DET = re("le|la|les|l'|un|une|du|des|au|aux|ce|cet|cette|ces|mon|ton|son|ma|ta|sa|mes|tes|ses|notre|nos|votre|vos|leurs?|chaque|quelques|plusieurs|quel|quels|quelle|quelles|aucun|aucune");
  const PLURAL = re("les|des|ces|mes|tes|ses|nos|vos|leurs|aux|quelques|plusieurs|deux|trois|quatre|cinq|certains");
  const FUNC = re("et|ou|où|à|a|au|aux|est|en|avec|après|aussi|ainsi|alors|avant|on|il|elle|ils|elles|un|une|y|entre|environ|encore|ici|étaient|était|ont|avait|avaient|sont|sera|seront|de|du|des|d'|pour|par|sur|dans|que|qu'|qui|mais|donc|car|ni|si|le|la|les|l'|ce|c'|je|j'|tu|nous|vous|ne|n'|se|s'|pas|plus|sans|sous|vers|chez|comme|quand|parce|puis|oui|non|or|fois|eh|euh|ah|oh|hein|ok|bon|ben|voilà|virgule");
  const EH = re("e+uh?|ah|oh|eh|hé|hein|ouf|aïe|ok|okay|oui|ouais|onze|onzième|onzièmes|huit|huitième|un|une|ouistitis?|week-ends?|yaourts?|yogourts?|ya|ye.*|yo.*|yu.*|[b-xz]");
  const VOWEL = /^[aàâäeéèêëiîïoôöuùûüœæ]/, QUIET_H = /^h(ab[ei]|abit|allucin|ameçon|armoni|aleine|ebdo|ect|ellén|émi|émo|émat|épat|erb|ér[ée]|érit|érol|ermé|ésit|étér|eur(?!t)|ier|ippo|irondel|ispan|istoi|istor|iver|olo(?!f)|omme|omo|omi|ommage|onnê|onneur|onor|ôpit|ospi|ôte|ôti|osti|ôtel|orizon|orlog|ormon|oro|orr|ortic|uil|uiss|uît|uma|umo|umi|umb|umeur|ydr|ygi|ym|yp|ys|yène|éli(?!u?m?$)|élic|élium|éroïne|éroïque|éroïsme|onoraire|oraire|abile|éberg)/;
  /* does this word start with a vowel that takes a linked consonant? */
  const open = a => !!a && !a.num && !a.foreign && (a.k === "y" || a.k === "yeux" || !EH.test(a.k) && (VOWEL.test(a.k) || QUIET_H.test(a.k) && !/^(héros|hiérarch|hors)/.test(a.k)));
  const nounLike = a => !!a && !FUNC.test(a.k) && !SUBJ.test(a.k), noun = a => nounLike(a) && (NOUNS.has(a.k) || NOUNS.has(a.k.replace(/[sx]$/, "")) || /^(ans|années?|heures?|euros?|autres?|hommes?|enfants?|amis?|yeux|élèves?|images?|histoires?|idées?|animaux|états?|étudiants?|exemples?|endroits?|objets?|œufs|oiseaux|effets?|éléments?|épisodes?|espèces?|études?|informations?|articles?|âges?|usages?|habitants?|hôtels?)$/.test(a.k)), quality = a => nounLike(a) && FORMS.has(a.k) && !/^(aujourd'hui|hier|ici|alors|ainsi|aussi|encore|enfin|ensuite|assez|autant|autour|ailleurs|ensemble|demain|bon|bien|peu|comment|oui|non|même|maintenant|juste|tout|tous|toute|toutes|là|déjà|pourtant|cependant|plutôt|quoi|là-bas|là-dessus)$/.test(a.k);

  // ---- numbers, written out as the words a speaker says ----
  const ONES = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize".split(" "), TENS = { 2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante" };
  function spell(n) {
    if (n < 17) return [ONES[n]];
    if (n < 20) return ["dix", ONES[n - 10]];
    if (n < 100) {
      const t = Math.floor(n / 10), u = n % 10;
      if (t === 8 || t === 9) { const r = n - 80; return ["quatre", "vingt", ...(r ? spell(r) : [])]; }
      if (t === 7) return ["soixante", ...(n === 71 ? ["et"] : []), ...spell(n - 60)];
      return [TENS[t], ...(u === 1 ? ["et"] : []), ...(u ? [ONES[u]] : [])];
    }
    if (n < 1000) { const h = Math.floor(n / 100), r = n % 100; return [...(h > 1 ? [ONES[h]] : []), "cent", ...(r ? spell(r) : [])]; }
    if (n < 1e6) { const t = Math.floor(n / 1000), r = n % 1000; return [...(t > 1 ? spell(t) : []), "mille", ...(r ? spell(r) : [])]; }
    if (n < 1e9) { const m = Math.floor(n / 1e6), r = n % 1e6; return [...spell(m), "million", ...(r ? spell(r) : [])]; }
    return null;
  }
  const HE = re("ans?|jours?|mois|euros?|millions?|milliards?|kilos?|mètres?|km|kilomètres?|litres?|grammes?|degrés?|dollars?|pour|pourcents?|siècles?|points?|centimètres?|cm|kg|m|décembre|janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre");
  const SHE = re("heures?|minutes?|secondes?|semaines?|années?|fois|personnes?|choses?|journées?|tonnes?");
  const ORDER = { un: "unième", cinq: "cinquième", neuf: "neuvième", quatre: "quatrième", mille: "millième", trente: "trentième", quarante: "quarantième", cinquante: "cinquantième", soixante: "soixantième", onze: "onzième", douze: "douzième", treize: "treizième", quatorze: "quatorzième", quinze: "quinzième", seize: "seizième" };
  /* The written-out words of one token with digits in it, or null when what is said is not certain. */
  function digits(k, w, next, prev) {
    let m; const after = [];
    if (/%/.test(w)) after.push("pour", "cent"); else if (/€/.test(w)) after.push("euros"); else if (/\$/.test(w)) after.push("dollars"); else if (/[°+×=/]/.test(w)) return null;
    const last = (list, n) => {                                                  // "un" or "une" depends on what is counted
      if (!list || n % 10 !== 1 || n % 100 === 11 || n % 100 === 71 || n % 100 === 91) return list;
      if (after.length || !next || HE.test(next) || n > 1000 && !SHE.test(next) || !NOUNS.has(next) && !NOUNS.has(next.replace(/s$/, "")) && FUNC.test(next)) return list;
      return SHE.test(next) ? [...list.slice(0, -1), "une"] : null;
    };
    if ((m = /^(\d{1,2})h(\d{2})?$/.exec(k))) { const x = spell(+m[1]); if (+m[1] > 24) return null; if (x.at(-1) === "un") x.splice(-1, 1, "une"); return [...x, "heures", ...(m[2] && +m[2] ? spell(+m[2]) : [])]; }
    if (k === "1er") return ["premier"]; if (/^1(ère|re|ere)$/.test(k)) return ["première"];
    if ((m = /^(\d+)(e|è|ème|eme|ième)$/.exec(k)) && +m[1] > 1 && m[1][0] !== "0") { const x = spell(+m[1]); if (!x) return null; const l = x.pop(); if (l === "vingt" && +m[1] === 80) return [...x, "vingtième"]; return [...x, ORDER[l] || l + "ième"]; }
    if (k === "co2") return ["c", "o", "deux"];
    if ((m = /^(\d)d$/.exec(k))) return [ONES[+m[1]], "d"];
    if ((m = /^([abc])([12])$/.exec(k))) return [m[1], ONES[+m[2]]];
    if ((m = /^(\d+)[.,](\d{1,2})$/.exec(k)) && m[1].length < 7) { if (m[2][0] === "0" && m[2].length > 1 || /[€$]/.test(w)) return null; const a = spell(+m[1]), b = spell(+m[2]); return b.at(-1) === "un" && !after.length ? null : [...a, "virgule", ...b, ...after]; }
    const plain = /^\d{1,3}([.,]\d{3})+$/.test(k) ? k.replace(/[.,]/g, "") : k;
    if (!/^\d+$/.test(plain) || plain.length > 1 && plain[0] === "0" || plain.length > 9) return null;
    if (/^['’]/.test(w) || prev === "+" ) return null;
    const x = last(spell(+plain), +plain); return x && [...x, ...after];
  }

  // ---- English lines inside lessons: French sounds under English words would be wrong ----
  const ENGLISH = re("the|you|of|is|are|it|its|it's|my|your|with|this|that|that's|what|we|he|she|his|her|was|were|been|have|from|how|why|who|when|where|which|will|would|can|could|should|and|they|them|their|there|don't|i'm|let's|about|because|you're|going|want|know|does|did|has|had|than|then|these|those|very|much|many|our|out|up|if|like|just|see|get|make|not|so|for|be|but|by|at");
  const ALSO = re("a|an|as|at|on|me|i|or|do|no|go|so|in|to|by|be|for|but|us|am|if|son|pain|comment|come|sale|main|plus|part|place|table|train|important|more|one|he|son|men|sort|fort|french|please|look|time|car|chat|dire|pour|date|mine|once|page|double|vision|question|simple|action|version|nature|image|music|language|people|different|sentence|double|note|test|parent|surprise|six|phone|pays|fin|court|tour|front|sent|dent|pet|pot|rose|tape|tire|coin|bout|ours|legs|gross|chair|chance|change|figure|rare|face|six");

  /* T: the tokens of a video, {w: as written, k: lower case, t: a spoken t stood before it}. Returns one text per token, "" when unsure.
     "a|b" means both are right and the first is usual; "a / b" means the subtitles don't say which one it was. */
  function sounds(T) {
    const A = [];                                                                // the smallest spoken pieces
    T.forEach((t, i) => {
      const add = (k, more) => A.push({ k, i, w: t.w, dash: false, ...more }), first = A.length, next = T[i + 1]?.k || "";
      if (/\d/.test(t.k)) {
        const p = T[i - 1], thousand = /^\d{3}$/.test(t.k) && p && /^\d{1,3}$/.test(p.k) && /^\W*\d+$/.test(p.w), more = /^\d{3}$/.test(next) && /^\W*\d+$/.test(t.w);
        let x;
        if (thousand && /^\d{3}$/.test(T[i - 2]?.k || "") || more && (thousand || /^\d{3}$/.test(T[i + 2]?.k || ""))) x = null;       // "3 000 000"
        else if (more && /^[1-9]\d{0,2}$/.test(t.k)) x = +t.k === 1 ? [] : spell(+t.k);
        else if (thousand) x = ["mille", ...(+t.k ? spell(+t.k) : []), ...(/%/.test(t.w) ? ["pour", "cent"] : /€/.test(t.w) ? ["euros"] : [])];
        else x = digits(t.k, t.w, next, p?.k);
        if (!x || !x.length) add(t.k, { none: true }); else x.forEach((k, j) => add(k, { num: true, sep: j > 0, inner: j > 0 }));
      } else if (WORDS[t.k] != null || SHORT[t.k] || t.k === "aujourd'hui") add(t.k, { dash: t.w[0] === "-", t: t.t });
      else {
        let k = t.k, m, glue = false;
        while ((m = /^(jusqu|lorsqu|puisqu|quoiqu|qu|[cdjlmnst])'(?=.)/.exec(k))) { add(m[0], { inner: glue }); k = k.slice(m[0].length); glue = true; }
        if (WORDS[k] != null || !/-/.test(k)) add(k, { inner: glue, dash: t.w[0] === "-", t: t.t });
        else { let sep = false; k.split("-").forEach((x, j, all) => { if (!x) return; if (x === "t" && j && j < all.length - 1) { sep = true; return; } add(x, { inner: glue || j > 0, dash: j > 0, t: sep }); sep = false; }); }
      }
      A[A.length - 1].end = /[.,!?…;:]["»)\]]*$/.test(t.w); A[first].start = true;
      if (/^[("«[]/.test(t.w) && first) A[first - 1].end = true;
    });
    const strong = A.map(a => ENGLISH.test(a.k) && !/^(but|if|at|so|for|be|by|not|our)$/.test(a.k));
    A.forEach((a, i) => {
      let n = 0; for (const j of [i - 2, i - 1, i + 1, i + 2]) if (strong[j]) n++;
      a.foreign = strong[i] || n > 1 || n > 0 && ALSO.test(a.k);
    });
    A.forEach((a, i) => { a.s = a.none || a.foreign ? "" : one(A, i); });
    const out = T.map(() => null);
    A.forEach(a => {
      if (out[a.i] === "") return;
      if (!a.s) { out[a.i] = ""; return; }
      const had = out[a.i], join = had == null ? "" : a.sep ? (/‿$/.test(had) ? "" : " ") : "";
      if (had != null && /[|/]/.test(had + a.s)) { const f = x => x.split(/\|| \/ /)[0]; if (/ \//.test(had + a.s)) { out[a.i] = ""; return; } out[a.i] = f(had).replace(a.sep ? /$^/ : /‿$/, "") + join + f(a.s); return; }
      out[a.i] = had == null ? a.s : (a.sep ? had : had.replace(/‿$/, "")) + join + a.s;
    });
    return out.map(x => x || "");
  }
  /* What stands before the verb "as", "vis", "sens"… when small words come between: "je ne le sens". */
  const subject = (A, i) => { let j = i - 1; while (j >= 0 && !A[j].end && CLITIC.test(A[j].k) && !(SUBJ.test(A[j].k) && !(A[j - 1] && !A[j - 1].end && SUBJ.test(A[j - 1].k)))) j--; return j >= 0 && !A[j].end ? A[j].k : ""; };

  function one(A, i) {
    const a = A[i], k = a.k, p = i && !A[i - 1].end ? A[i - 1] : null, n = !a.end && A[i + 1] ? A[i + 1] : null, pp = p && A[i - 2] && !A[i - 2].end ? A[i - 2] : null, vowel = open(n);
    let s = SHORT[k];
    if (s) return s;
    s = two(A, i, a, k, p, n, pp, vowel);
    if (s == null) { if (LONE[k] && n && open(n) && !n.dash && !a.num) return LONE[k]; s = WORDS[k] || ""; }
    if (!s) return "";
    if (a.t && a.dash) s = "t" + s;
    return s.includes("‿") || !n ? s : linked(A, i, a, k, p, n, pp, vowel, s);
  }
  /* Words with more than one sound. Returns nothing for all others. */
  function two(A, i, a, k, p, n, pp, vowel) {
    const end = !n, who = () => subject(A, i);
    switch (k) {
      case "est":
        if (has(re("d'|nord|sud"), p) && (p.k === "d'" || a.dash)) return "ɛst";
        if (has(/^l'$/, p)) return has(re("à|de|dans|vers|par|et|pour|entre|plus|sur"), pp) || has(re("de|du|des|d'"), n) && !pp ? "ɛst" : pp && (SUBJ.test(pp.k) || /^(ne|qui|que)$/.test(pp.k)) ? "ɛ" : "ɛst / ɛ";
        return "ɛ";
      case "ce": return a.dash && has(/^est$/, p) || has(/^est$/, p) && has(re("que|qu'|qui"), n) ? "s" : "sə";
      case "y": return has(re("génération|chromosomes?|axe|lettre|x"), p) ? "iɡʁɛk" : "i";
      case "fait": return has(/^en$/, p) && !has(re("je|j'|il|elle|on|a|ont|ai|avait|qui|ça|tu|s'|l'"), pp) ? "fɛt" : has(re("le|un|au|du|ce|de"), p) ? "fɛ|fɛt" : "fɛ";
      case "plus": return plus(A, i, p, n, pp, vowel);
      case "tous": {
        if (has(re("à|nous|vous|eux|elles|presque|sont|êtes|sommes|étaient|ont|avons|avez"), p) && !(n && (DET.test(n.k) || noun(n) && n.k !== "ensemble"))) return "tus";
        if (!n) return "tus"; if (n.num || has(re("deux|trois|quatre|cinq|six|dix"), n)) return "tu|tus";
        if (has(re("les|ces|mes|tes|ses|nos|vos|leurs|ceux|types?|genres?|niveaux|azimuts|pays|côtés?|âges?"), n)) return n.k === "âges" ? "tuz‿" : "tu";
        if (n.k !== "ensemble" && noun(n)) return p && has(re("de|à|en|pour|dans|sur"), p) ? (open(n) ? "tuz‿" : "tu") : "tus / tu";
        return "tus";
      }
      case "fils": return has(re("électriques?|barbelés?|conducteurs?|dentaires?"), n) || has(re("coups?"), p) ? "fil" : has(re("de|d'"), n) && has(re("fer|cuivre|laine|coton|soie|nylon|or"), A[i + 2]) ? "fil" : has(re("les|des|ces|deux|trois|aux"), p) ? "fis / fil" : "fis";
      case "sens": return has(re("je|j'|tu|me|m'|te|t'"), p) || /^(je|j'|tu)$/.test(who()) || n && n.dash ? "sɑ̃" : "sɑ̃s";
      case "as": return has(re("un|une|les|des|quatre|quel|cet"), p) || has(/^l'$/, p) && !has(/^(tu|t')$/, pp) && pp ? "as" : has(re("tu|t'|n'|l'|m'|en|y|qu'|que|où|les|nous|quand|qui|si|ne|comme"), p) || n && n.dash ? "a" : "a / as";
      case "os": return has(PLURAL, p) || has(re("d'"), p) ? "o" : "ɔs";
      case "vis": return /^(je|j'|tu)$/.test(who()) || a.w[0] === "-" || n && n.dash ? "vi" : has(re("une?|la|les|des|cette|ces|pas"), p) ? "vis" : has(/^y$/, p) ? "vi" : "";
      case "lis": return has(re("de|du|des"), p) || has(/^le$/, p) && !pp ? "li / lis" : "li";
      case "fier": return has(re("se|me|te|s'|m'|t'|nous|vous"), p) ? "fje" : "fjɛʁ";
      case "jet": return has(re("de|d'"), n) || has(/^d'|de$/, p) ? "ʒɛ" : "dʒɛt / ʒɛ";
      case "reporter": return has(DET, p) || has(re("grand|petit|jeune"), p) ? "ʁəpɔʁtɛʁ" : "ʁəpɔʁte";
      case "supporter": return has(re("un|du|ce|chaque|son|mon"), p) ? "sypɔʁtɛʁ|sypɔʁtœʁ" : "sypɔʁte";
      case "poster": return has(re("un|du|ce|mon|son"), p) ? "pɔstɛʁ" : "pɔste";
      case "flipper": return has(re("un|du|au|le"), p) && !SUBJ.test(pp?.k || "") ? "flipœʁ" : "flipe";
      case "scanner": return has(re("un|du|au|ce"), p) ? "skanɛʁ" : "skane";
      case "portions": case "relations": case "intentions": case "exceptions": case "éditions": case "contractions": case "inventions": case "collections": case "rations": case "objections": case "inspections": case "options": case "notions": case "actions": case "affections": case "mentions": case "adoptions": case "désertions": case "infections": case "injections": case "sécrétions": {
        const base = { portions: "pɔʁ", relations: "ʁəla", intentions: "ɛ̃tɑ̃", exceptions: "ɛksɛp", éditions: "edi", contractions: "kɔ̃tʁak", inventions: "ɛ̃vɑ̃", collections: "kɔlɛk", rations: "ʁa", objections: "ɔbʒɛk", inspections: "ɛ̃spɛk", options: "ɔp", notions: "nɔ", actions: "ak", affections: "afɛk", mentions: "mɑ̃", adoptions: "adɔp", désertions: "dezɛʁ", infections: "ɛ̃fɛk", injections: "ɛ̃ʒɛk", sécrétions: "sekʁe" }[k];
        return /^nous$/.test(who()) && !DET.test(p?.k || "") ? "" : base + "sjɔ̃"; }
      case "six": case "dix": {
        const v = k === "six" ? "si" : "di";
        if (k === "dix" && has(/^(huit|neuf|sept)(ième)?$|^neuvième$/, n) && (a.num || n.dash)) return n.k.startsWith("sept") ? "di" : "diz";
        if (n && !n.num && (vowel && nounLike(n))) return v + "z‿";
        if (n && !n.dash && (n.num && /^(mille|cent|millions?|vingt|heures|euros|dollars)$/.test(n.k) || /^(mille|cents?|millions?|milliards?)$/.test(n.k))) return v + (/^(heures|euros)$/.test(n.k) ? "z‿" : "");
        return n && !n.num && !n.dash && nounLike(n) && !p?.dash ? (NOUNS.has(n.k) || NOUNS.has(n.k.replace(/[sx]$/, "")) ? v : v + "s / " + v) : v + "s"; }
      case "huit": return n && !n.dash && (n.num && !/^(heures|euros|pour|virgule)$/.test(n.k) || /^(mille|cents?|millions?|milliards?)$/.test(n.k) || !n.num && nounLike(n) && !vowel && !p?.dash) ? "ɥi" : "ɥit";
      case "quatre": return a.num && has(/^vingt/, n) ? "katʁə" : null;
      case "cents": return vowel && nounLike(n) ? "sɑ̃z‿" : "sɑ̃";
      case "neuf": return n && /^(heures?|ans)$/.test(n.k) ? "nœv‿" : "nœf";
      case "vingt": {
        const eighty = has(/^quatre$/, p) && (a.num || a.dash);
        if (eighty) return n && /^(ans|heures|euros|hommes|élèves|années|habitants)$/.test(n.k) ? "vɛ̃z‿" : "vɛ̃";
        if (n && (n.num || n.dash) && /^(et|deux|trois|quatre|cinq|six|sept|huit|neuf)$/.test(n.k)) return n.k === "et" ? "vɛ̃t‿" : "vɛ̃t";
        return n && (n.num && /^(heures|euros)$/.test(n.k) || vowel && nounLike(n)) || has(/^et$/, n) && has(/^une?$/, A[i + 2]) ? "vɛ̃t‿" : "vɛ̃"; }
      case "cent": {
        const many = a.num && p && p.num && a.inner && p.k !== "mille" && p.k !== "pour", v = n && (vowel && nounLike(n) || n.num && /^(heures|euros)$/.test(n.k)) && !has(/^pour$/, p);
        return "sɑ̃" + (v ? (many ? "z‿" : "t‿") : ""); }
      case "président": case "content": case "équivalent": case "évident": case "excellent": case "violent": case "talent": case "parent": case "urgent": case "résident": case "négligent": case "insolent": case "affluent": case "couvent": case "émergent": case "convergent": case "divergent": case "influent": case "expédient": case "ferment": case "détergent": case "grandiloquent": {
        const [verb, other] = { président: ["pʁezid", "pʁezidɑ̃"], content: ["kɔ̃t", "kɔ̃tɑ̃"], équivalent: ["ekival", "ekivalɑ̃"], évident: ["evid", "evidɑ̃"], excellent: ["ɛksɛl", "ɛksɛlɑ̃"], violent: ["vjɔl", "vjɔlɑ̃"], talent: ["tal", "talɑ̃"], parent: ["paʁ", "paʁɑ̃"], urgent: ["yʁʒ", "yʁʒɑ̃"], résident: ["ʁezid", "ʁezidɑ̃"], négligent: ["neɡliʒ", "neɡliʒɑ̃"], insolent: ["ɛ̃sɔl", "ɛ̃sɔlɑ̃"], affluent: ["afly", "aflyɑ̃"], couvent: ["kuv", "kuvɑ̃"], émergent: ["emɛʁʒ", "emɛʁʒɑ̃"], convergent: ["kɔ̃vɛʁʒ", "kɔ̃vɛʁʒɑ̃"], divergent: ["divɛʁʒ", "divɛʁʒɑ̃"], influent: ["ɛ̃fly", "ɛ̃flyɑ̃"], expédient: ["ɛkspedi", "ɛkspedjɑ̃"], ferment: ["fɛʁm", "fɛʁmɑ̃"], détergent: ["detɛʁʒ", "detɛʁʒɑ̃"], grandiloquent: ["", "ɡʁɑ̃dilɔkɑ̃"] }[k];
        if (/^(ils|elles)$/.test(who())) return verb;
        if (has(re("un|le|du|ce|l'|au|très|plus|est|c'est|suis|es|était|son|mon|notre|assez|trop|si|bien|aussi|cet|d'|peu"), p)) return other;
        return /^(émergent|convergent|divergent|influent|affluent|ferment|couvent)$/.test(k) || /^(équivalent|résident)$/.test(k) && /s$/.test(p?.k || "") && !/^(très|plus|moins|suis|es|mais|pas|dans|toujours|jamais|vous|nous)$/.test(p.k) ? verb + " / " + other : other; }
    }
  }
  function plus(A, i, p, n, pp, vowel) {
    const z = open(n) ? "plyz‿" : "ply";
    if (has(re("non"), p)) return "ply";
    for (let j = i - 1, m = 0; j >= 0 && m < 6 && !A[j].end; j--, m++) if (/^(ne|n')$/.test(A[j].k)) { const pas = A.slice(j, i).some(x => x.k === "pas"); return !pas ? "ply" : quality(n) ? z : has(re("que|qu'|de|d'"), n) ? "ply|plys" : "plys / ply"; }
    if (has(re("peux|peut"), p) && has(/^en$/, pp)) return "ply";
    if (has(/^pas$/, p)) return quality(n) ? z : "ply|plys";
    if (has(/^en$/, n) && has(/^plus$/, A[i + 2]) && has(/^de$/, p)) return "plyz‿";
    if (has(/^ou$/, n) && has(/^moins$/, A[i + 2])) return "plyz‿";
    if (has(re("tard|tôt|loin|jamais|rien|personne|aucune?|souvent|vite|près|bas|haut|mal"), n)) return z;
    if (n && (n.num || p?.num)) return "plys"; if (has(/^égal/, n)) return "plys";
    if (has(/^en$/, p)) return quality(n) && has(/^plus$/, pp) ? z : has(/^plus$/, pp) ? "plys|ply" : has(re("je|j'|tu|il|elle|on|nous|vous|ils|elles|y|n'|peux|peut|a|ai"), pp) ? "ply / plys" : "plys";
    if (has(/^au$/, p)) return quality(n) ? z : "plys";
    if (has(re("bac|signe"), p)) return "plys";
    if (quality(n)) return z;
    if (!n) return has(re("de|le|bien|beaucoup|encore|peu|fois|toujours|la|les"), p) ? "plys|ply" : "ply / plys";
    if (has(re("que|qu'|de|d'|du|des"), n)) return "ply / plys";
    if (has(re("je|j'|tu|il|elle|on|nous|vous|ils|elles|le|la|les|l'|un|une"), n) && !p) return SUBJ.test(n.k) || n.k === "le" || n.k === "la" || n.k === "les" ? z : "ply / plys";
    return "ply / plys";
  }
  const Z = re("les|des|ces|mes|tes|ses|nos|vos|leurs|aux|deux|trois|quels|quelles|quelques|plusieurs|certains|certaines"), PRON = re("nous|vous|ils|elles"), VERBISH = a => !/^(et|ou|où|aussi|ainsi|alors|avant|avec|après|à|au|aux|ils?|elles?|on|une?|entre|environ|encore|ici|hier|aujourd'hui|autre|en-.*|or|afin|enfin|ensuite|ensemble|également|évidemment|effectivement|exactement|est-ce|autant|assez|hommes?|humains?|amis?|êtres?|histoire|hein)$/.test(a.k);
  /* The linked consonants a careful speaker always says. Optional ones ("pas encore") are left out. */
  function linked(A, i, a, k, p, n, pp, vowel, s) {
    const add = (c, base = s) => base.split("|").map(x => x + c + "‿").join("|");
    if (n.dash && !n.t) {                                                        // est-il, prend-on, allez-y
      if (/^(il|elle|on|ils|elles)$/.test(n.k) && /[td]$/.test(k) && !/[td]$/.test(s)) return add("t");
      if (/^(y|en)$/.test(n.k) && /[szx]$/.test(k) && !/[sz]$/.test(s)) return add("z");
      if (!(/^(uni|unis|orient)$/.test(n.k))) return s;
    }
    if (!vowel || n.dash) { if (k === "deux" || k === "trois") { if (a.num && /^(heures|euros)$/.test(n.k)) return add("z"); } if (k === "un" && a.num) return s; if (!(a.num && n.num && /^(heures|euros)$/.test(n.k))) return s; if (k === "un" && n.k === "euros") return add("n"); return s; }
    if (k === "y" || k === "les" && a.dash) return s;
    if (/^(vas|allons|allez)$/.test(k) && n.k === "y") return add("z");
    if (k === "quelques") return nounLike(n) ? "kɛlkəz‿" : s;
    if (Z.test(k)) return (nounLike(n) || n.k === "un" ) && !(k === "certains" || k === "certaines" ? !noun(n) : false) && !(a.dash) ? add("z") : s;
    if (PRON.test(k)) { if (a.dash || has(re("chez|avec|pour|entre|sans|de|à|par|sur|que|d'"), p) && !/^(a|avons|avez|ont|avaient|allons|allez|êtes|étiez|étions|aider|en|y|aurez|aurons|auront|étaient|aviez|avions)$/.test(n.k) || !VERBISH(n) || has(/^(nous|vous)$/, p) && !/^(a|avons|avez|en|y|êtes|allez|allons|aider)$/.test(n.k)) return s; return add("z"); }
    if (k === "on") return a.dash || !VERBISH(n) ? s : add("n");
    if (k === "en") return a.dash || /^(et|ou|où|est|on|il|elle|à)$/.test(n.k) ? s : add("n");
    if (k === "un") return !a.dash && !a.num && nounLike(n) && !has(re("l'|quelqu'|chacun"), p) ? add("n") : a.num && nounLike(n) ? add("n") : s;
    if (/^(mon|ton|son|aucun)$/.test(k)) return nounLike(n) && !(k !== "aucun" && has(re("le|un|du|au|ce|de|ce|bon"), p) && !(p.k === "de" && noun(n))) ? add("n") : s;
    if (/^(dans|sans|sous|chez|très)$/.test(k)) return /^(et|ou|où|est|à)$/.test(n.k) ? s : add("z");
    if (k === "quand") return /^(il|elle|on|ils|elles|un|une|est)$/.test(n.k) ? add("t") : s;
    if (k === "comment") return n.k === "allez" ? add("t") : s;
    if (k === "tout") return /^(à|un|autre|entier|en|au|aussi)$/.test(n.k) && !(n.k === "à" && !/^(fait|coup|l'|moi)$/.test(A[i + 2]?.k || "")) && !(n.k === "un" && false) ? add("t") : s;
    if (/^(petit|jeunes|grand|bon|premier|dernier|gros|mauvais|ancien|prochain|certain|petits|grands|gros|premiers|derniers|bons|petites|grandes|bonnes|premières|dernières|autres|nouveaux|nouvelles|beaux|belles|anciens|anciennes|mauvaises)$/.test(k)) {
      if (!noun(n) || !(has(DET, p) || has(re("de|d'|deux|trois|quatre|en|autre|autres|très"), p) || k === "bon" && /^(appétit|anniversaire|après-midi)$/.test(n.k))) return s;
      if (/^(ancien|certain|prochain)$/.test(k)) return s;
      if (/(s|x)$/.test(k)) return add("z"); if (k === "grand" || k === "petit") return add("t");
      return k === "bon" ? "bɔn‿" : k.replace(/.*/, { premier: "pʁəmjɛʁ‿", dernier: "dɛʁnjɛʁ‿" }[k] || s);
    }
    return s;
  }
  return { load, sounds, spell };
})();
if (typeof module !== "undefined") module.exports = FrenchSay;
