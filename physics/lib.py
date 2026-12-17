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
    if s == "-0":
        s = "0"
    return s.replace("-", "\u2212")  # typographic minus, matching the text


def check(a, b, what, rel=1e-9):
    if not math.isclose(a, b, rel_tol=rel, abs_tol=1e-12):
        raise AssertionError(f"CHECK FAILED: {what}: {a} != {b}")

# ---------------------------------------------------------------------------
# Bedrock: where every why-chain must end. Wording here is vetted; do not loosen it.
# kind: law | definition | math | experiment | symmetry | model | frontier
ROOTS = {
 "def-velocity": ("definition", "Velocity is defined as the rate of change of position. A definition is not explained by anything deeper; it is a choice of what to measure, kept because it makes the laws of motion simple."),
 "def-acceleration": ("definition", "Acceleration is defined as the rate of change of velocity. Like any definition, it has no deeper cause; it is chosen because Newton's laws are stated in terms of it."),
 "def-force": ("definition", "In Newtonian mechanics a force is whatever changes an object's momentum. The definition gets its content from the force laws (gravity, springs, friction, electromagnetism) that say how big each force is."),
 "def-work-energy": ("definition", "Work (force × distance along the force) and kinetic energy (½mv²) are defined quantities. They were chosen because, with these definitions, the work-energy theorem follows directly from Newton's second law."),
 "def-momentum": ("definition", "Momentum is defined as mass × velocity. It is chosen because it is a quantity that stays constant in isolated systems (as are energy and angular momentum)."),
 "def-torque-inertia": ("definition", "Torque (force × lever arm) and moment of inertia (sum of mass × distance²) are defined quantities, chosen so that rotation about a fixed axis, or about the centre of mass, obeys a law, τ = Iα, with the same shape as F = ma."),
 "def-charge-field": ("definition", "The electric and magnetic fields are defined by the force they put on a test charge: F = q(E + v × B). The field idea is kept because fields carry energy and momentum, so they are physically real."),
 "def-coordinates": ("definition", "Coordinates (where zero is, which way is positive) are labels we attach to places. Choosing them is a definition, not a fact of nature; any choice gives the same physical predictions."),
 "space-symmetry": ("symmetry", "The laws of physics are the same at every place and in every direction. This is an observed fact, not something physics derives; through Noether's theorem it is also the reason momentum and angular momentum are conserved."),
 "math": ("math", "This is a fact of mathematics, proved by logic from definitions. It would be true in any universe; no experiment can overturn it."),
 "math-calculus": ("math", "Adding up infinitely many tiny pieces (an integral) and taking rates of change (a derivative) undo each other: the fundamental theorem of calculus. It is proved from the definition of a limit, so it is a mathematical truth, not a physical one."),
 "newton1": ("law", "Newton's first law, an object with no net force keeps its velocity, is an experimental law. Within classical mechanics nothing derives it; it defines which reference frames we may use (inertial frames). It holds to very high precision at everyday speeds."),
 "newton2": ("law", "Newton's second law, F = ma, is an experimental law. Classical mechanics does not derive it from anything deeper. It has been tested to great precision for everyday speeds and sizes, and it is replaced by relativity near light speed and by quantum mechanics at atomic scales."),
 "newton3": ("law", "Newton's third law, forces come in equal and opposite pairs, is an experimental law for contact and gravitational forces. At the deepest level it is a consequence of momentum conservation, which in turn comes from the fact that the laws of physics are the same everywhere in space. It can fail for magnetic forces between moving charges; there only total momentum, including the momentum carried by the fields, is conserved."),
 "gravity-g": ("experiment", "Near Earth's surface everything falls with the same acceleration, about 9.8 m/s², whatever its mass. This is a measured fact (it varies by about 0.5% between the equator and the poles). Why gravitational mass equals inertial mass is the equivalence principle: it is tested to better than 1 part in 10¹⁴, and general relativity builds on it, but no deeper reason for it is known."),
 "newton-gravity": ("law", "Newton's law of gravitation (F = Gm₁m₂/r²) is an experimental law, tested from tens of micrometres to the scale of the solar system; it has not been tested at atomic distances. General relativity refines it for strong gravity, high speeds and very precise measurements, describing gravity as the curving of spacetime by mass and energy; no tested quantum theory of gravity exists yet. Why mass curves spacetime, and why G has the value it has, has no accepted deeper explanation."),
 "energy-conservation": ("symmetry", "Energy is conserved because the laws of physics do not change with time (Noether's theorem, a mathematical result). That the laws do not change with time is itself an observed fact, checked by comparing light from distant galaxies with light from labs today."),
 "momentum-conservation": ("symmetry", "Momentum is conserved because the laws of physics are the same at every place (Noether's theorem). That the laws are the same everywhere is an observed fact, not something physics derives."),
 "angmom-conservation": ("symmetry", "Angular momentum is conserved because the laws of physics are the same in every direction (Noether's theorem). That space has no preferred direction is an observed fact."),
 "contact-em": ("law", "Normal forces, tension and friction all come from electromagnetic forces between the atoms of the two surfaces, together with the Pauli exclusion principle and, for materials like rubber or gases, the thermal jiggling of their molecules (the exclusion principle stops electrons being squeezed into the same state, and is itself a consequence of the spin-statistics theorem of relativistic quantum field theory). Electromagnetism and quantum mechanics are fundamental laws: physics does not explain why charge exists or why the electromagnetic force has the strength it has."),
 "friction-model": ("model", "\"Friction = μ × normal force\" is an empirical model (Amontons–Coulomb), not a fundamental law. It holds roughly for dry surfaces over a wide range of loads; μ has to be measured for each pair of materials and changes with temperature, speed and wear."),
 "model": ("model", "This is a simplifying assumption we chose so the problem can be solved exactly. Real objects differ; the step's note says how, and when the assumption breaks."),
 "measurement": ("experiment", "This is a measured fact about our world. Physics can describe it precisely but does not explain it from anything deeper; we know it because careful experiments keep finding it."),
 "coulomb": ("law", "Coulomb's law (force between charges ∝ q₁q₂/r²) is an experimental law, contained in Maxwell's equations. The 1/r² shape is tested to extreme precision; why charges exist and why their strength has the value it has are not explained by current physics."),
 "maxwell": ("law", "Maxwell's equations are the fundamental laws of classical electromagnetism. They are not derived from anything deeper in classical physics; they are confirmed by every electrical, magnetic and optical experiment at everyday scales, and are refined by quantum electrodynamics at the smallest scales."),
 "charge-conservation": ("symmetry", "Electric charge is conserved; in modern physics this follows from a symmetry of the equations (gauge symmetry). It has never been seen to fail in any experiment."),
 "superposition": ("law", "Superposition, adding the effects of several causes, works because the governing equations are linear (Maxwell's equations, the wave equation, a spring with small stretches). Linearity holds for classical electromagnetism in vacuum (quantum electrodynamics adds a tiny, usually unmeasurable nonlinearity) and is an approximation for springs and strings at small amplitudes."),
 "quantum": ("law", "Quantum mechanics is the fundamental theory of matter at atomic and smaller scales. It is not derived from anything deeper, and its predictions are confirmed to extraordinary precision. What its mathematics means physically (its interpretation), and how to combine it with gravity, are still open questions."),
 "frontier": ("frontier", "Here physics stops: there is no accepted deeper explanation. This is a genuine open question, not a gap in this explanation."),
}
MIN_BECAUSE = 5


def why(claim, *becauses, root):
    """A why-chain: the claim, then >= 5 'because' lines, each explaining the previous one, ending at a ROOTS key."""
    if root not in ROOTS:
        raise AssertionError(f"unknown root {root!r}")
    if len(becauses) < MIN_BECAUSE:
        raise AssertionError(f"why-chain for {claim!r} has {len(becauses)} becauses; need at least {MIN_BECAUSE}")
    kind, text = ROOTS[root]
    return {"claim": claim, "because": list(becauses), "root": {"key": root, "kind": kind, "text": text}}


def step(title, say, math="", what_if=(), measure=(), note="", secs=None, whys=()):
    """One reasoning step.

    say      : the big sentence(s) for this step (with [[highlights]])
    math     : KaTeX for the equation of this step (may be empty)
    what_if  : list of (change, consequence) pairs, specific to THIS step
    measure  : list of ways to measure / obtain the quantity in THIS step
    note     : small caveat line (assumptions, limits of the model)
    whys     : list of why() chains, one for EVERY specific claim the step makes (at least 2 per step)
    """
    if len(whys) < 2:
        raise AssertionError(f"step {title!r} needs at least 2 why-chains (one per specific claim)")
    words = len(say.split()) + sum(len(a.split()) + len(b.split()) for a, b in what_if) + sum(len(m.split()) for m in measure) + sum(len(w["claim"].split()) + sum(len(b.split()) for b in w["because"]) for w in whys)
    return {
        "title": title,
        "say": say,
        "math": math,
        "whatIf": [{"change": a, "effect": b} for a, b in what_if],
        "measure": list(measure),
        "note": note,
        "whys": list(whys),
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
