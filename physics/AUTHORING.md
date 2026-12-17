# How exercises are written (read fully before adding one)

The app at `docs/physics/` plays each exercise as a full-screen, auto-advancing walkthrough for absolute beginners.
Each exercise is a Python script in `physics/src/exNN_name.py` that **computes** every number and writes
`docs/physics/data/NN-slug.json`. `python3 physics/build.py` runs all scripts (each asserts its own checks) and writes the index.

Reference exercise: `physics/src/ex01_braking_car.py`. Match its depth, tone and rigor.

## Non-negotiable rules
1. **Accuracy first.** Never hand-type a number the learner sees; compute it from the givens. Confirm every key result with
   `check()` through an *independent* route (numerical simulation, energy vs. forces, plugging the answer back into the
   original conditions, known limiting cases). If a check fails, find the physics error; never loosen tolerances to hide it.
2. **Source:** problems come from MIT OCW 8.01SC Classical Mechanics (Fall 2016), CC BY-NC-SA 4.0. Before writing, fetch the
   worked-example page *and* its transcript PDF and record MIT's final answer. Your answer must agree with it; the
   `official` field states how (in your own words). If MIT's spoken/written answer contains a slip, say so plainly and show why.
3. **Copyright:** restate the problem in your own words; never copy sentences from MIT pages or transcripts. All explanation is original.
4. **Beginner, specific reasoning:** 6–9 steps. Each step says exactly *why* that move is made (sign choices, where each
   term comes from, what would go wrong otherwise). Reasoning matters more than interpretation.
5. **Every step** has 2–3 `what_if` items (a specific change → its specific, computed consequence *for that step*) and
   2–3 `measure` items (concrete, real ways to measure or obtain that step's quantity). Nothing vague.
6. **Never confidently wrong:** state assumptions and ranges of validity in the step's `note`.
7. Example numbers that are ours (not MIT's) are labelled "(our example)" in the givens.
8. Highlight markup: text `[[x]]`, `[[x|given]]`, `[[x|unknown]]`, `[[x|law]]`, `[[x|warn]]`; KaTeX `\hl{}`, `\given{}`, `\unknown{}`, `\law{}`. Math must be valid KaTeX.

## Adding an exercise (the hourly job does exactly this)
1. Take the first unchecked item in `physics/QUEUE.md`. Fetch its page and transcript.
2. Write `physics/src/exNN_*.py` with the next number. Run `python3 physics/build.py`.
3. Independent verification: a *separate* reviewer that has not seen your reasoning re-derives the problem from the MIT
   statement, then checks every step, every what-if number and every measurement claim in the JSON. Fix every finding.
4. Tick the item in `QUEUE.md` (add the exercise number), commit, push. If verification is not clean, do **not** publish;
   leave the item unticked with a note.
