import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# Example numbers (ours: MIT keeps v1i symbolic and only fixes m2 = 2 m1)
m1, m2, v1i = 1.0, 2.0, 6.0          # kg, kg, m/s
v2i = 0.0                             # the target starts at rest

p_before = m1 * v1i + m2 * v2i
K_before = 0.5 * m1 * v1i ** 2 + 0.5 * m2 * v2i ** 2

# Substitution route: v2f = (m1/m2)(v1i - v1f) put into energy gives
# (m1+m2) v1f^2 - 2 m1 v1i v1f + (m1-m2) v1i^2 = 0
A, B, C = m1 + m2, -2 * m1 * v1i, (m1 - m2) * v1i ** 2
disc = B * B - 4 * A * C
rootA = (-B + math.sqrt(disc)) / (2 * A)
rootB = (-B - math.sqrt(disc)) / (2 * A)
check(rootA, v1i, "one root of the quadratic is the 'no collision' answer v1f = v1i")
v1f = rootB
v2f = (m1 / m2) * (v1i - v1f)

# Check 1: MIT's symbolic result for m2 = 2 m1
check(v1f, -v1i / 3, "v1f = -v1i/3 (MIT)")
check(v2f, 2 * v1i / 3, "v2f = 2 v1i/3 (MIT)")
# Check 2: plug back into both conservation laws
p_after = m1 * v1f + m2 * v2f
K_after = 0.5 * m1 * v1f ** 2 + 0.5 * m2 * v2f ** 2
check(p_after, p_before, "momentum before = after")
check(K_after, K_before, "kinetic energy before = after")
# Check 3: general textbook formulas
gen1 = lambda a, b: (a - b) / (a + b) * v1i
gen2 = lambda a, b: 2 * a / (a + b) * v1i
check(v1f, gen1(m1, m2), "general formula v1f")
check(v2f, gen2(m1, m2), "general formula v2f")
# Check 4: relative velocity reverses
check(v2f - v1f, v1i - v2i, "relative speed of separation = speed of approach")

# Check 5: fully independent route -- numerically simulate the collision with a very stiff
# spring 'bumper' (a spring stores and gives back all its energy, so the collision is elastic).
def simulate(ma, mb, va, k=1e6, n_after=2000):
    xa, xb, ua, ub = -0.05, 0.0, va, 0.0
    dt = 0.02 * math.sqrt(min(ma, mb) / k)
    touched, steps_after = False, 0
    while True:
        gap = xb - xa                       # bumper touches when gap < 0
        F = k * (-gap) if gap < 0 else 0.0  # push apart
        if F > 0: touched = True
        ua -= F / ma * dt; ub += F / mb * dt   # semi-implicit (symplectic) Euler
        xa += ua * dt; xb += ub * dt
        if touched and gap > 0:
            steps_after += 1
            if steps_after > n_after: return ua, ub
sa, sb = simulate(m1, m2, v1i)
check(sa, v1f, "simulated v1f vs algebra", rel=1e-3)
check(sb, v2f, "simulated v2f vs algebra", rel=1e-3)

# What-if numbers
eq1, eq2 = gen1(m1, m1), gen2(m1, m1)                       # equal masses
hv1, hv2 = gen1(m1, 100 * m1), gen2(m1, 100 * m1)           # very heavy target
lv1, lv2 = gen1(m1, 0.01 * m1), gen2(m1, 0.01 * m1)         # very light target
sa_eq, sb_eq = simulate(m1, m1, v1i)
check(sa_eq + 1.0, eq1 + 1.0, "simulated equal-mass v1f ~ 0", rel=1e-3)
check(sb_eq, eq2, "simulated equal-mass v2f", rel=1e-3)
v_stick = p_before / (m1 + m2)                               # perfectly inelastic
K_stick = 0.5 * (m1 + m2) * v_stick ** 2
K_lost = K_before - K_stick
check(K_lost / K_before, m2 / (m1 + m2), "fraction of KE lost when sticking = m2/(m1+m2)")
# moving target (what-if in step 1): target already moving at +1 m/s, use centre-of-mass reflection
v2i_alt = 1.0
vcm_alt = (m1 * v1i + m2 * v2i_alt) / (m1 + m2)
v1f_alt, v2f_alt = 2 * vcm_alt - v1i, 2 * vcm_alt - v2i_alt
check(m1 * v1f_alt + m2 * v2f_alt, m1 * v1i + m2 * v2i_alt, "moving-target momentum")
check(m1 * v1f_alt ** 2 + m2 * v2f_alt ** 2, m1 * v1i ** 2 + m2 * v2i_alt ** 2, "moving-target energy")
# 3 kg target (what-if in step 2)
t3_1, t3_2 = gen1(m1, 3.0), gen2(m1, 3.0)
# quadratic for equal masses (what-if in step 5): 2 v^2 - 12 v + 0 = 0
A_eq, B_eq, C_eq = 2 * m1, -2 * m1 * v1i, 0.0
# Slip in step 5: writing v1i^2 - v1f^2 instead of (v1i - v1f)^2. Energy then reads
# m1 v1i^2 = m1 v1f^2 + (m1^2/m2)(v1i^2 - v1f^2), i.e. (m1 - m1^2/m2)(v1i^2 - v1f^2) = 0, so v1f = +-v1i.
slip_v1f = -v1i
check((m1 - m1 ** 2 / m2) * (v1i ** 2 - slip_v1f ** 2), 0.0, "slip equation has root -v1i")
slip_v2f = (m1 / m2) * (v1i - slip_v1f)
slip_p = m1 * slip_v1f + m2 * slip_v2f
slip_K = 0.5 * m1 * slip_v1f ** 2 + 0.5 * m2 * slip_v2f ** 2
check(slip_p, p_before, "slip answer still conserves momentum (it came from the momentum line)")
assert abs(slip_K - K_before) > 1.0, "slip answer must visibly break energy"

steps = [
 step("Draw the line and choose which way is positive",
  f"Two particles sit on one straight, frictionless track. Particle 1 ([[m₁ = {sig(m1)} kg|given]]) moves toward particle 2 ([[m₂ = {sig(m2)} kg|given]]), which is [[at rest|given]]. We call particle 1's direction of motion [[positive|law]]. Every velocity from now on is a signed number: a [[minus sign|warn]] will mean 'moving backwards'. That is how we will find out whether particle 1 bounces back.",
  r"\text{positive} = \text{direction of } \given{v_{1i}} = +" + sig(v1i) + r"\ \text{m/s}, \qquad \given{v_{2i}} = 0",
  what_if=[("If we chose the other direction as positive", f"v₁ᵢ would be written as {sig(-v1i)} m/s, and the answers would come out as {sig(-v1f)} m/s and {sig(-v2f)} m/s. Same motion, every sign flipped."),
           ("If the target were already rolling forward at 1 m/s", f"the final velocities would change to {sig(v1f_alt)} m/s and {sig(v2f_alt)} m/s (momentum and energy still balance). In this exercise it starts at rest, which makes the algebra shorter.")],
  measure=["Put the two gliders on an air track (it removes almost all friction) and lay a metre stick beside it.",
           "Film from above with a phone at 240 frames per second and track each glider frame by frame (free software such as Tracker does this).",
           "Use a motion sensor (ultrasonic rangefinder) at one end of the track: it reports position and signed velocity."],
  note="Assumptions: the motion stays on one line, the track gives no friction, and nothing outside the two particles pushes along the line."),

 step("Rule 1: total momentum cannot change",
  f"During the hit, particle 1 pushes particle 2 forward and particle 2 pushes particle 1 backward. Those two pushes are [[equal and opposite|law]] (Newton's third law) and last the same time, so whatever momentum one gains the other loses. No outside force acts along the track, so the [[total momentum|law]] (mass × velocity, added up) is the same after as before: {sig(m1)}×{sig(v1i)} + {sig(m2)}×0 = [[{sig(p_before)} kg·m/s|given]].",
  r"\law{m_1 v_{1i} + m_2 v_{2i} = m_1 \unknown{v_{1f}} + m_2 \unknown{v_{2f}}} \;\Rightarrow\; " + sig(p_before) + r" = " + sig(m1) + r"\,v_{1f} + " + sig(m2) + r"\,v_{2f}",
  what_if=[(f"If m₂ were 3 kg instead of {sig(m2)} kg", f"the equation would read {sig(p_before)} = 1·v₁f + 3·v₂f, and the final answer would become v₁f = {sig(t3_1)} m/s, v₂f = {sig(t3_2)} m/s."),
           ("If there were friction on the track", "momentum would leak away slowly before and after the hit. The rule still works across the very short moment of impact, because friction is far weaker than the impact force over that tiny time."),
           ("If we had one equation only", f"it has two unknowns, so infinitely many pairs (v₁f, v₂f) fit it, e.g. (0, {sig(p_before / m2)}), ({sig(v1f)}, {sig(v2f)}), ({sig(v1i)}, 0). We need a second rule to pick the right pair.")],
  measure=["Weigh each glider on a kitchen scale to get m₁ and m₂.",
           "Measure velocities before and after with two photogates (a light beam timer): a 10 cm card on the glider blocks the beam, speed = 0.10 m ÷ blocked time.",
           "Put a force sensor bumper on one glider and add up force × time during contact: that impulse equals the momentum change."]),

 step("Rule 2: 'elastic' means no kinetic energy is lost",
  f"The problem says the collision is [[elastic|given]]. That word means the bodies spring back perfectly, like hard steel balls: none of the motion energy turns into heat, sound or dents. So the total [[kinetic energy ½mv²|law]] is the same after as before. Before: ½×{sig(m1)}×{sig(v1i)}² = [[{sig(K_before)} J|given]].",
  r"\law{\tfrac12 m_1 v_{1i}^2 = \tfrac12 m_1 \unknown{v_{1f}}^2 + \tfrac12 m_2 \unknown{v_{2f}}^2} \;\Rightarrow\; " + sig(K_before) + r" = " + sig(0.5 * m1) + r"\,v_{1f}^2 + " + sig(0.5 * m2) + r"\,v_{2f}^2",
  what_if=[("If the gliders had clay on their bumpers (they stick together)", f"Rule 2 would be false. Only momentum would hold: both move at {sig(p_before)} ÷ {sig(m1 + m2)} = {sig(v_stick)} m/s, keeping just {sig(K_stick)} J of the {sig(K_before)} J. {sig(K_lost)} J turns into heat and deformation."),
           (f"If v₁ᵢ were doubled to {sig(2 * v1i)} m/s", f"the starting kinetic energy would be {sig(0.5 * m1 * (2 * v1i) ** 2)} J, four times as much, because speed is squared. Momentum only doubles.")],
  measure=["Compute ½mv² from the measured mass and photogate speeds before and after, and compare the totals.",
           "To judge a bumper material before using it, drop a ball made of it onto a hard floor: rebound height ÷ drop height is the fraction of energy that bounce kept (1 would be perfectly elastic). This tests the material, not your glider collision itself.",
           "Listen and touch: a loud clack or a warm bumper means some energy escaped as sound or heat, so the collision is not perfectly elastic."],
  note="Real collisions are never perfectly elastic. Magnetic or spring bumpers on an air track come close; measure the kinetic energy before and after to see how close your own setup gets."),

 step("Two equations, two unknowns: solve one for v₂f",
  f"The momentum equation is the simpler one (no squares), so we use it to express [[v₂f|unknown]] in terms of [[v₁f|unknown]]. Move m₁v₁f to the left and divide by m₂: v₂f = (m₁/m₂)(v₁ᵢ − v₁f). With our numbers that is [[v₂f = ({sig(v1i)} − v₁f) ÷ {sig(m2 / m1)}]]. Now we can replace v₂f in the energy equation, leaving only one unknown.",
  r"\hl{v_{2f} = \frac{m_1}{m_2}\,(v_{1i} - v_{1f})} = \frac{" + sig(v1i) + r" - v_{1f}}{" + sig(m2 / m1) + r"}",
  what_if=[("If we solved the energy equation for v₂f instead", "we would need a square root with a ± sign in front, and then have to drag that ± through the rest of the algebra. Starting from the straight-line equation avoids that."),
           ("If m₂ equalled m₁", f"the line would simply be v₂f = {sig(v1i)} − v₁f: whatever speed particle 1 loses, particle 2 gains exactly.")],
  measure=["Test the line with data: run several collisions, plot measured v₂f against measured v₁f; the points fall on a straight line with slope −m₁/m₂ = " + sig(-m1 / m2) + ".",
           "From video, measure the distance each glider covers in the same 0.5 s after the hit: the distances obey the same line (scaled by 0.5 s).",
           "Change the mass ratio with clip-on weights and check that the slope changes as predicted."]),

 step("Substitute: a quadratic equation appears",
  f"Put that expression for v₂f into the energy equation. Because v₂f gets squared, v₁f now appears both squared and alone, so we get a [[quadratic|law]] (an equation of the form Av² + Bv + C = 0). Collecting terms with our numbers: [[{sig(A)} v₁f² {sig(B)} v₁f {sig(C)} = 0]]. A quadratic has [[two solutions|warn]], and we will have to decide which one is physics.",
  r"(m_1+m_2)\,v_{1f}^2 - 2m_1 v_{1i}\,v_{1f} + (m_1-m_2)\,v_{1i}^2 = 0 \;\Rightarrow\; " + sig(A) + r"\,v_{1f}^2 " + sig(B) + r"\,v_{1f} " + sig(C) + r" = 0",
  what_if=[("If the masses were equal", f"the last term (m₁ − m₂)v₁ᵢ² would vanish, leaving {sig(A_eq)} v₁f² {sig(B_eq)} v₁f = 0, whose roots are {sig(v1i)} and 0: particle 1 either misses or stops dead."),
           ("If we wrote v₁ᵢ² − v₁f² instead of squaring the whole bracket (v₁ᵢ − v₁f)²", f"the cross term −2v₁ᵢv₁f would be missing and the roots would become ±{sig(v1i)} m/s. The wrong root v₁f = {sig(slip_v1f)} m/s gives v₂f = {sig(slip_v2f)} m/s: momentum still checks ({sig(slip_p)} kg·m/s, because v₂f came from the momentum line), but the kinetic energy would be {sig(slip_K)} J instead of {sig(K_before)} J. Always plug back into the [[energy|warn]] equation too.")],
  measure=["Not a physical quantity on its own: check the algebra by plugging any trial v₁f into both the quadratic and the original two equations; they agree only at the roots.",
           "Plot the left side as a function of v₁f in a spreadsheet: it crosses zero at the two roots.",
           "Measure v₁f with a photogate and check it makes the quadratic's left side close to zero."]),

 step("Two roots: throw away the one where nothing happened",
  f"The quadratic formula gives [[v₁f = {sig(rootA)} m/s|warn]] or [[v₁f = {sig(rootB)} m/s|unknown]]. The first root says particle 1 keeps its original speed, so v₂f = 0: that is the situation where the particles [[never touched]]. It satisfies both conservation laws trivially, because 'no collision' conserves everything. But particle 1 cannot pass through particle 2, so it is [[rejected|warn]]. The real answer is v₁f = {sig(v1f)} m/s: the [[minus sign means particle 1 bounces backwards]].",
  r"v_{1f} = \frac{" + sig(-B) + r"\pm\sqrt{" + sig(disc) + r"}}{" + sig(2 * A) + r"} \;\Rightarrow\; \cancel{" + sig(rootA) + r"}\ \text{or}\ \unknown{" + sig(rootB) + r"\ \text{m/s}}",
  what_if=[("If we had kept the first root", f"particle 1 would still be moving forward at {sig(v1i)} m/s while particle 2 sits still directly in its path, so a moment later it would have to pass straight through particle 2. That is impossible for solid bodies."),
           ("If m₂ were smaller than m₁ (say 0.5 kg)", f"the real root would be positive ({sig(gen1(m1, 0.5))} m/s): particle 1 keeps going forward but slower. A light target cannot turn a heavy projectile around.")],
  measure=["Watch the video: if particle 1 reverses, the measured v₁f is negative, which confirms the sign.",
           "A motion sensor's velocity graph shows v₁ jumping from +" + sig(v1i) + " to " + sig(v1f) + " m/s at the moment of impact.",
           "Mark where particle 1 is 1 s after the hit: about " + sig(abs(v1f)) + " m behind the collision point."]),

 step("Get v₂f and check everything",
  f"Put v₁f = {sig(v1f)} back into the momentum line: v₂f = ({sig(v1i)} − ({sig(v1f)})) ÷ {sig(m2 / m1)} = [[{sig(v2f)} m/s|unknown]]. Now check against the original rules. Momentum: {sig(m1)}×({sig(v1f)}) + {sig(m2)}×{sig(v2f)} = [[{sig(p_after)} kg·m/s]] ✓. Energy: ½×{sig(m1)}×({sig(v1f)})² + ½×{sig(m2)}×{sig(v2f)}² = [[{sig(K_after)} J]] ✓. A third test: the particles [[separate at the same speed they approached|law]], {sig(v2f)} − ({sig(v1f)}) = {sig(v2f - v1f)} m/s.",
  r"\unknown{v_{2f}} = " + sig(v2f) + r"\ \text{m/s}, \quad v_{2f}-v_{1f} = " + sig(v2f - v1f) + r" = v_{1i}-v_{2i}",
  what_if=[("If the answer had been v₂f = 3 m/s instead", f"momentum would be {sig(m1 * v1f + m2 * 3)} kg·m/s, not {sig(p_before)}: the check catches the error immediately."),
           ("If the collision lost a little energy (say 10%)", "the separation speed would be smaller than the approach speed. The ratio separation ÷ approach is called the coefficient of restitution; it is exactly 1 only for elastic collisions.")],
  measure=["Photogate on particle 2 after the hit: expect " + sig(v2f) + " m/s.",
           "Distance particle 2 travels in 0.5 s after the hit: expect " + sig(0.5 * v2f) + " m.",
           "Measure the gap between the particles 1 s after impact: expect " + sig(v2f - v1f) + " m, the same as the gap they closed in the last second before impact."],
  note="Independent check in the build: a computer simulation of two gliders with a stiff spring bumper (no algebra used) gives the same two final speeds to within 0.1%."),

 step("The general pattern, and how the masses change the outcome",
  f"Doing the same algebra with letters gives v₁f = (m₁ − m₂)/(m₁ + m₂)·v₁ᵢ and v₂f = 2m₁/(m₁ + m₂)·v₁ᵢ. With m₂ = 2m₁ these are [[−⅓ v₁ᵢ and ⅔ v₁ᵢ]], which is what we found. The [[mass ratio]] decides everything: the sign of (m₁ − m₂) decides whether particle 1 bounces back.",
  r"\unknown{v_{1f}} = \frac{m_1-m_2}{m_1+m_2}\,v_{1i},\qquad \unknown{v_{2f}} = \frac{2m_1}{m_1+m_2}\,v_{1i}",
  what_if=[("Equal masses (m₂ = m₁)", f"v₁f = {sig(eq1)} m/s and v₂f = {sig(eq2)} m/s: particle 1 stops dead and hands over all its motion, like a cue ball hitting a still ball head-on."),
           ("Very heavy target (m₂ = 100 m₁)", f"v₁f = {sig(hv1)} m/s, v₂f = {sig(hv2)} m/s: particle 1 bounces back at almost its full speed, like a ball off a wall."),
           ("Very light target (m₂ = 0.01 m₁)", f"v₁f = {sig(lv1)} m/s, v₂f = {sig(lv2)} m/s: the heavy particle barely slows, and the light one flies off at almost twice its speed.")],
  measure=["Repeat the air-track experiment with clip-on masses for m₂ = m₁, 2m₁, 4m₁ and plot v₁f ÷ v₁ᵢ against m₂ ÷ m₁.",
           "Newton's cradle: equal steel balls show the equal-mass case (one ball in, one ball out).",
           "Bounce a tennis ball off a wall and time its approach and rebound over the same distance (heavy-target case, minus some energy loss)."],
  note="These formulas hold only for elastic, head-on (1D) collisions with particle 2 initially at rest."),
]

exercise(
 "08-elastic-collision", 8, "An elastic collision on a line", "Collisions",
 "27.1 Worked Example: Elastic 1D Collision",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-9-collision-theory/27-1-worked-example-elastic-1d-collision/",
 "A particle slides along a frictionless straight track and hits a second particle, twice as heavy, that is sitting still. The bounce is perfectly elastic. Find how fast, and in which direction, each particle moves afterwards.",
 [("m₁", "mass of the moving particle", f"{sig(m1)} kg (our example)"),
  ("m₂", "mass of the target, twice m₁", f"{sig(m2)} kg"),
  ("v₁ᵢ", "speed of particle 1 before", f"{sig(v1i)} m/s (our example)"),
  ("v₂ᵢ", "speed of particle 2 before", "0 m/s")],
 steps,
 r"v_{1f} = -\tfrac13 v_{1i} = " + sig(v1f) + r"\ \text{m/s},\quad v_{2f} = \tfrac23 v_{1i} = " + sig(v2f) + r"\ \text{m/s}",
 f"MIT's solution finds v₁f = −⅓v₁ᵢ and v₂f = ⅔v₁ᵢ and discards the root v₁f = v₁ᵢ as the no-collision case; with our {sig(v1i)} m/s these are exactly our {sig(v1f)} m/s and {sig(v2f)} m/s, also confirmed by a spring-bumper simulation in the build.",
)
