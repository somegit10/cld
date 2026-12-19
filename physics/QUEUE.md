# Exercise queue: MIT 8.01, 8.02, 8.03

How to use (the hourly job follows this):
- Rotate courses: look at the course of the newest exercise in docs/physics/data/index.json and take the next course in the
  cycle 8.01 → 8.02 → 8.03 → 8.01. Within that course's section take the first item that is not done.
- An item is one problem page or one PDF. A PDF with several problems is worked one problem per run: record progress on the
  item's line as `done: p1 #14, p2 #17` and tick the item only when every problem in it is done (or skipped with a reason).
- `[official]` = MIT published a solution: fetch it, and your answer must match it (verified="official").
  `[no-solution]` = MIT published none: you and an independent reviewer must each derive the answer separately and agree
  (verified="independent"). Never present an answer as MIT's when it is not.
- If an item is unusable (lab-only, needs a figure you cannot see well enough to be certain, purely conceptual), write
  `skipped: <reason>` on its line and move on.

## Done
- [x] #1 week-1-kinematics/ps-1-3-worked-example-braking-car/
- [x] #2 week-1-kinematics/ps-1-2-shooting-the-apple/
- [x] #3 week-1-kinematics/ps-1-5-worked-example-pedestrian-and-bike-at-intersection/
- [x] #4 week-2-newtons-laws/ps-2-1-worked-example-sliding-block/
- [x] #5 week-3-circular-motion/11-2-worked-example-car-on-a-banked-turn/
- [x] #6 week-5-momentum-and-impulse/15-3-worked-example-bouncing-ball/
- [x] #7 week-7-kinetic-energy-and-work/21-6-worked-example-block-going-down-a-ramp/
- [x] #8 week-9-collision-theory/27-1-worked-example-elastic-1d-collision/
- [x] #9 week-10-rotational-motion/31-4-worked-example-atwood-machine/
- [x] #10 week-12-rotations-and-translation-rolling/36-2-worked-example-wheel-rolling-without-slipping-down-inclined-plane-torque-method/
- [x] #13 week-1-kinematics/1-7-worked-example-derivatives-in-kinematics/
- [x] #16 week-1-kinematics/2-3-worked-example-acceleration-from-position/
- [x] #19 week-2-newtons-laws/ps-2-2-worked-example-pushing-stacked-blocks/
- [x] #22 week-2-newtons-laws/5-2-worked-example-gravity-superposition/
- [x] #25 week-3-circular-motion/ps-3-1-worked-example-orbital-circular-motion/ | parts (a), (b) match MIT transcripts; part (c) transcript unreachable, derived independently and confirmed by reviewer
- [x] #28 week-2-newtons-laws/ps-2-3-window-washer-problem/ | rope B force matches MIT's solution transcript (the .srt file, found by web search); MIT's videos do not state rope A's value, derived and confirmed by reviewer
- [x] #31 week-4-drag-forces-constraints-and-continuous-systems/12-5-worked-example-2-blocks-and-2-pulleys/ | string constraint, force equations and T_A = T_B = 2T match MIT's transcript; MIT stops before the closed forms, derived and confirmed by reviewer
- [x] #34 week-5-momentum-and-impulse/17-5-worked-example-center-of-mass-of-a-uniform-rod/ | checked against MIT's written solution in the course textbook (Chapter 10, Example 10.3, uniform and x² rods), confirmed by reviewer; the video transcript was not reachable, so not compared

## 8.01 Classical Mechanics (8.01SC Fall 2016)
Base for short paths: https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/
### Worked examples [official: answer is in the linked transcript PDF]
- [ ] week-3-circular-motion/10-3-worked-example-angular-position-from-angular-acceleration/ | skipped: problem statement read, but MIT's transcript PDF (the official answer) could not be fetched (run of 2026-12-17); retry when the transcript is reachable | retried 2026-12-18: PDF still not fetchable; a web search for the .srt transcript did not turn it up | retried 2026-12-19: PDF fetch needs a permission nobody is present to grant
- [ ] week-5-momentum-and-impulse/17-2-worked-example-center-of-mass-of-3-objects/ | skipped: the page has no problem statement (it is only in the video and its transcript PDF), and the PDF fetch needs a permission nobody was present to grant (2026-12-19); retry when the transcript is reachable
- [ ] week-6-continuous-mass-transfer/ps-6-1-rocket-sled-problem/
- [ ] week-6-continuous-mass-transfer/ps-6-2-snowplow-problem/
- [ ] week-7-kinetic-energy-and-work/ps-7-1-worked-example-collision-and-sliding-on-a-rough-surface/
- [ ] week-8-potential-energy-and-energy-conservation/24-3-worked-example-block-sliding-down-circular-slope/
- [ ] week-9-collision-theory/27-4-worked-example-elastic-1d-collision-again/
- [ ] week-9-collision-theory/27-5-worked-example-gravitational-slingshot/
- [ ] week-9-collision-theory/dd-2-4-worked-example-1d-elastic-collision-in-cm/
- [ ] week-10-rotational-motion/31-3-worked-example-find-the-moment-of-inertia-of-a-disc-from-a-falling-mass/
- [ ] week-10-rotational-motion/31-7-worked-example-two-blocks-and-a-pulley-using-energy/
- [ ] week-10-rotational-motion/ps-10-1-blocks-and-massive-pulley/
- [ ] week-11-angular-momentum/32-3-worked-example-angular-momentum-about-different-points/
- [ ] week-11-angular-momentum/33-1-worked-example-angular-momentum-of-2-rotating-point-particles/
- [ ] week-11-angular-momentum/34-5-worked-example-particle-hits-pivoted-ring/
- [ ] week-12-rotations-and-translation-rolling/36-4-worked-example-yoyo-pulled-along-the-ground/
- [ ] week-12-rotations-and-translation-rolling/37-2-worked-example-wheel-rolling-without-slipping-down-inclined-plane/
### Problem sets [no-solution]: problem pages list the problems; the PDF link is on each page
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-1-kinematics/problem-set-1/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-2-newtons-laws/problem-set-2/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-3-circular-motion/problem-set-3/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-4-drag-forces-constraints-and-continuous-systems/problem-set-4/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-5-momentum-and-impulse/problem-set-5/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-6-continuous-mass-transfer/problem-set-6/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-7-kinetic-energy-and-work/problem-set-7/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-8-potential-energy-and-energy-conservation/problem-set-8/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-9-collision-theory/problem-set-9/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-10-rotational-motion/problem-set-10/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-11-angular-momentum/problem-set-11/
- [ ] https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-12-rotations-and-translation-rolling/problem-set-12/

## 8.02 Electricity and Magnetism
### 8.02X Spring 2005 problem sets [official]: solutions linked
- [x] pset 1: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/640bb7647f2a69ce330278b2ce565a76_802x_05_pset1.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/d47520bd2812b4983c2e33a82f48f686_802x_05_sol1.pdf | done: p1 #11, p2 #14, p3 #17, p4 (Y&F 21.9) #20, p5 (Y&F 21.25) #23, p6 (Y&F 21.31) #26 | all 6 problems done
- [ ] pset 2: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/6f2ae0f49725bc048955254e222f4928_802x_05_pset2.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/b7209e2881941bd69adc500dd42c192a_802x_05_sol2.pdf | 6 problems | p1, p2 skipped: purely conceptual field-line sketches | done: p3 #29, p4 (Y&F 22.65) #32, p5 (Y&F 23.39) #35 | next: p6 (Y&F 23.61); textbook statements are not in the PDF, use the solution PDF (if the OCW link needs a permission, the same solution is at http://web.mit.edu/8.02X/www/probsets/802x-2005-sol2.pdf, found by web search)
- [ ] pset 3: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/8a13de05815f1c05a185dbee87cb728a_802x_05_pset3.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/e56e2e849a639d05d893f953a3d83486_802x_05_sol3.pdf
- [ ] pset 4: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/b7774934814ee5fc6d7116048c58af64_802x_05_pset4.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/9c8fe8ddc8431609fc31dff0f79129d6_802x_05_sol4.pdf
- [ ] pset 5: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/b107b3e4185a1a1cb48805e078b7ae03_802x_05_pset5.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/7180d7da060a406b1aef4c2306d3dc69_802x_05_sol5.pdf
- [ ] pset 6: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/3b60228b857b39990fe16928d00d06af_802x_05_pset6.pdf [no-solution]
- [ ] pset 7: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/cb4116b2aea27d72a7ee3cc5b5d29ad8_802x_05_pset7.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/4f276aeb61f4fdb41c1f99dff6641c0f_802x_05_sol7.pdf
- [ ] pset 8: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/8afa6c1f3b228ca70c305b030636108d_802x_05_pset8.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/200833bb1c8525d8471bebf919ae6a9b_802x_05_sol8.pdf
- [ ] pset 9: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/8c47b95451a1dca235379aba46f7199e_802x_05_pset9.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/6fce863ee455a39e4872178c63c7ab51_802x_05_sol9.pdf
- [ ] pset 10: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/689034cbb1e60816757b17dfcae9909b_802x_05_pset10.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/491f3cc63f990f915f39a21fd9c51a59_802x_05_sol10.pdf
- [ ] pset 11: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/95030e0a837c3abeb9487b93f605ccd8_802x_05_pset11.pdf | solution: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/bd5e0867a2e6734c45a77bcfbf9d0e68_802x_05_sol11.pdf
- [ ] pset 12: https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/9584403c29b40e7e3d26b30f4a99e57c_802x_05_pset12.pdf [no-solution]
### 8.02 Spring 2007 group problems [no-solution unless the PDF itself contains one]
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w01d2_2/ (line of charge)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w01d2_3/ (uniformly charged disk)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w02d1_1/ (superposition)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w02d1_2/ (E from V)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w03d2_1/ (charge slab)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w04d1_1/ (spherical shells)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w04d2_1/ (partially filled capacitor)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w05d1_1/ (B field from coil of radius R)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w06d1_1/ (non-uniform cylindrical wire)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w06d1_2/ (current sheet)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w07d1_1/ (current loop)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w07d2_1/ (circuit)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w09d1_1/ (changing area)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w09d1_2/ (generator)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w09d2_1/ (solenoid)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w10d1_1/ (coaxial cable)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w10d1_2/ (circuits)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w13d1_2/ (plane waves)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w13d2_1/ (inductor)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w13d2_2/ (capacitor)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/ic_w14d1_2/ (energy in wave)
### 8.02 Spring 2007 problem-solving sessions [no-solution unless the PDF itself contains one]
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving02/ (continuous charge distributions)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving03/ (Gauss's law)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving04/ (capacitors)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving05/ (Ampère's law)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving06/ (force and torque on a current loop)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving07/ (mutual inductance and inductors)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving08/ (RC and RL circuits)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving09/ (driven LRC circuits)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving10/ (EM radiation)
- [ ] https://www.ocw.mit.edu/courses/8-02-physics-ii-electricity-and-magnetism-spring-2007/resources/solving11/ (interference)

## 8.03 Vibrations and Waves
### RES.8-005 problem-solving help videos [official: worked in the video; use the transcript PDF linked on the page]
- [x] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/simple-harmonic-motion-and-introduction-to-problem-solving-1/ | 4 problems in the transcript (spring, rod pendulum, LC circuit, bird on branch) | done: p1 #12, p2 #15, p3 #18, p4 #21
- [x] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/harmonic-oscillators-with-damping-1/ | 1 problem in the transcript (damped pivoted rod) | done: p1 #24
- [x] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/harmonic-oscillators-with-damping-1/problems/ | [official: answers inline under View/Hide Answer] 2 extra problems: p1 damped oscillator read off a graph (needs the figure), p2 RLC circuit discharge (underdamped condition, Q(t), I(t), R for 1/e energy in 10 cycles) | p1 skipped: needs the displacement-vs-time figure, whose values cannot be read from the page text | done: p2 #27 | all problems done or skipped
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/driven-harmonic-oscillators-1/ | 3 problems in the transcript (RLC circuit switched onto an AC source, pendulum with moving top, seismograph) | done: p1 #30 (MIT leaves the two transient constants unsolved; ours derived and confirmed by reviewer), p2 #33 (same: MIT leaves the two constants unsolved) | next: p3 (seismograph: in the transcript mostly a closing comment, no full derivation; check whether it is enough for an exercise, else skip)
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/driven-harmonic-oscillators-1/problems/ | [official: answers inline] 2 extra problems: p1 driven torsional oscillator, p2 driven circuit switched on at resonance (check its figure for how R is connected)
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/coupled-oscillators-without-damping-1/
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/traveling-waves-without-damping-1/
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/standing-waves-part-i-1/
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/standing-waves-part-ii-1/
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/electromagnetic-waves-in-a-vacuum-1/
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/accelerated-charges-radiating-electromagnetic-waves-1/
- [ ] https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/interference-of-electromagnetic-waves-1/
### 8.03SC Fall 2016 practice exams [official: the matching *_solutions resource has the solutions]
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practiceexam1/ | solution: https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practiceexam1_solutions/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practiceexam2/ | solution: https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practiceexam2_solutions/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practicefinalexam1/ | solution: https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practicefinalexam1_solutions/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practicefinalexam2/ | solution: https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practicefinalexam2_solutions/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practicefinalexam3/ | solution: https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_practicefinalexam3_solutions/
### 8.03SC Fall 2016 problem sets [no-solution]
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset1/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset2/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset3/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset4/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset5/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset6/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset7/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset8/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset9/
- [ ] https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/resources/mit8_03scf16_problemset10/
