# How exercises are written (read fully before adding one)

The app at `docs/physics/` plays each exercise as a full-screen, auto-advancing walkthrough for absolute beginners.
Each exercise is a Python script in `physics/src/exNN_name.py` that **computes** every number and writes
`docs/physics/data/NN-slug.json`. `python3 physics/build.py` runs all scripts (each asserts its own checks) and writes the index.

Reference exercise: `physics/src/ex01_braking_car.py`. Match its depth, tone and rigor.

## Non-negotiable rules
1. **Accuracy first.** Never hand-type a number the learner sees; compute it from the givens. Confirm every key result with
   `check()` through an *independent* route (numerical simulation, energy vs. forces, plugging the answer back into the
   original conditions, known limiting cases). If a check fails, find the physics error; never loosen tolerances to hide it.
2. **Source:** problems come from MIT OCW's intro sequence, all CC BY-NC-SA 4.0: 8.01 (8.01SC Fall 2016), 8.02 (8.02X
   Spring 2005, 8.02 Spring 2007) and 8.03 (8.03SC Fall 2016, RES.8-005 Fall 2012). Pass `course="8.01"|"8.02"|"8.03"` to
   `exercise()`. Items in QUEUE.md are tagged:
   - `[official]`: fetch MIT's solution (transcript PDF, solution PDF or exam solutions) and record its final answer. Yours must
     agree; pass `verified="official"`. If MIT's answer contains a slip, say so plainly and show why.
   - `[no-solution]`: MIT published none. Your derivation AND the independent reviewer's separate derivation must agree
     (compare final formulas and numbers); pass `verified="independent"`. Never call an answer MIT's when it is not.
   The `official` field states, in your own words, how the result compares with MIT's (or that it was derived independently).
3. **Copyright:** restate the problem in your own words; never copy sentences from MIT pages or transcripts. All explanation is original.
4. **Beginner, specific reasoning:** 6–9 steps. Each step says exactly *why* that move is made (sign choices, where each
   term comes from, what would go wrong otherwise). Reasoning matters more than interpretation.
5. For 8.02/8.03, ways to measure use real instruments correctly (multimeter, oscilloscope, Hall probe, compass, signal
   generator, microphone + spectrum app, photogate…). State what the instrument actually reads (e.g. a voltmeter reads the
   potential *difference* between its probes; an oscilloscope shows voltage vs time, so frequency comes from the period).
6. **Every step** has 2–3 `what_if` items (a specific change → its specific, computed consequence *for that step*) and
   2–3 `measure` items (concrete, real ways to measure or obtain that step's quantity). Nothing vague.
7. **Why-chains (5 whys) on every step.** For EVERY specific claim a step makes (each number, sign choice, equation,
   cancellation, direction, assumption) add a `why()` chain: the claim as a "Why …?" question, then at least 5 "because"
   lines (6–8 when it can honestly go deeper), each explaining why the PREVIOUS line is true, ending at a bedrock key from
   `ROOTS` in lib.py (definition, mathematics, law of nature, symmetry, measured fact, our model, or open question).
   At least 2 chains per step; `step()` and `why()` refuse fewer. Never invent depth: if unsure, stop at the honest root
   (`model`, `measurement`, `frontier`). Do not edit ROOTS wording; if a new root is truly needed, add one with careful,
   hedged wording and have the reviewer check it. Reviewers check that every because-line is true and really explains
   the line before it. Mechanism: see `W` / `step_w` in ex01.
8. **Never confidently wrong:** state assumptions and ranges of validity in the step's `note`.
9. Example numbers that are ours (not MIT's) are labelled "(our example)" in the givens.
10. Highlight markup: text `[[x]]`, `[[x|given]]`, `[[x|unknown]]`, `[[x|law]]`, `[[x|warn]]`; KaTeX `\hl{}`, `\given{}`, `\unknown{}`, `\law{}`. Math must be valid KaTeX.

## Adding an exercise (the hourly job does exactly this)
1. Follow the rotation rules at the top of `physics/QUEUE.md` to pick the course and item. Fetch the problem and, if tagged `[official]`, MIT's solution.
2. Write `physics/src/exNN_*.py` with the next number. Run `python3 physics/build.py`.
3. Independent verification: a *separate* reviewer that has not seen your reasoning re-derives the problem from the MIT
   statement, then checks every step, every what-if number and every measurement claim in the JSON. Fix every finding.
4. Record progress in `QUEUE.md` (exercise number per problem; tick the item when every problem in it is done), commit, push. If verification is not clean, do **not** publish;
   leave the item unticked with a note.
