"""Shared helpers for building exercise JSON.

Rules every exercise script follows:
- Every number shown to the learner is computed here, never typed by hand.
- `check()` asserts that two independent routes to a result agree; the build fails if not.
- Text markup: [[word]] = main highlight, [[word|given]] / [[word|unknown]] / [[word|law]] / [[word|warn]]
  pick a highlight colour. In math (KaTeX) use \\hl{...}, \\given{...}, \\unknown{...}, \\law{...}.
"""
import json, math, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs" / "physics" / "data"


def sig(x, n=3):
    """Format x to n significant figures, no scientific notation for everyday sizes."""
    if x == 0:
        return "0"
    d = n - int(math.floor(math.log10(abs(x)))) - 1
    v = round(x, d)
    s = f"{v:.{max(d, 0)}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def check(a, b, what, rel=1e-9):
    if not math.isclose(a, b, rel_tol=rel, abs_tol=1e-12):
        raise AssertionError(f"CHECK FAILED: {what}: {a} != {b}")


def step(title, say, math="", what_if=(), measure=(), note="", secs=None):
    """One reasoning step.

    say      : the big sentence(s) for this step (with [[highlights]])
    math     : KaTeX for the equation of this step (may be empty)
    what_if  : list of (change, consequence) pairs, specific to THIS step
    measure  : list of ways to measure / obtain the quantity in THIS step
    note     : small caveat line (assumptions, limits of the model)
    """
    words = len(say.split()) + sum(len(a.split()) + len(b.split()) for a, b in what_if) + sum(len(m.split()) for m in measure)
    return {
        "title": title,
        "say": say,
        "math": math,
        "whatIf": [{"change": a, "effect": b} for a, b in what_if],
        "measure": list(measure),
        "note": note,
        # auto-advance time: enough to read at a beginner's pace (~2.2 words/s) plus animation time
        "secs": secs or max(10, round(words / 2.2) + 4),
    }


COURSES = {
    "8.01": {"name": "8.01 Classical Mechanics",
             "credit": "MIT OpenCourseWare, 8.01SC Classical Mechanics (Fall 2016), CC BY-NC-SA 4.0."},
    "8.02": {"name": "8.02 Electricity and Magnetism",
             "credit": "MIT OpenCourseWare, 8.02X Electricity & Magnetism (Spring 2005) / 8.02 Physics II (Spring 2007), CC BY-NC-SA 4.0."},
    "8.03": {"name": "8.03 Vibrations and Waves",
             "credit": "MIT OpenCourseWare, 8.03SC Vibrations and Waves (Fall 2016) / RES.8-005 Vibrations and Waves Problem Solving (Fall 2012), CC BY-NC-SA 4.0."},
}
VERIFIED = {
    "official": "Matches MIT's official solution.",
    "independent": "MIT published no solution for this problem; two independent derivations agree.",
}


def exercise(slug, number, title, topic, source_title, source_url, problem, givens, steps, answer, official,
             course="8.01", verified="official"):
    """Write one exercise file.

    problem  : the task restated in our own words
    givens   : list of (symbol, meaning, example value with unit)
    answer   : final result, KaTeX
    official : how our result compares with the MIT OCW worked solution
    course   : "8.01", "8.02" or "8.03"
    verified : "official" (MIT solution exists and matches) or "independent" (no MIT solution; two derivations agree)
    """
    data = {
        "slug": slug,
        "number": number,
        "title": title,
        "topic": topic,
        "course": course,
        "verified": VERIFIED[verified],
        "source": {"title": source_title, "url": source_url,
                   "credit": COURSES[course]["credit"] + " Problem restated; explanations are original."},
        "problem": problem,
        "givens": [{"sym": s, "meaning": m, "value": v} for s, m, v in givens],
        "steps": steps,
        "answer": answer,
        "official": official,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{slug}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    print(f"wrote {slug}: {len(steps)} steps")
    return data
