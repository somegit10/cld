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
r_sum, r_prod = rootA + rootB, rootA * rootB
check(r_sum, -B / A, "sum of roots = -B/A")
check(r_prod, C / A, "product of roots = C/A")
check(disc, 576.0, "discriminant with our numbers")

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
# Each 'because' line explains the line before it (the first explains the claim).
W = [
 # 1. axis and sign
 [why("Why may we call particle 1's direction of motion 'positive'?",
      "Because a velocity on a line is a signed number whose sign only means something after we say which way counts as plus, and we are free to say it.",
      "We are free because the track itself has no built-in 'plus' end; nature does not label directions.",
      "So either end may be called positive, as long as we use the same choice for every quantity.",
      f"Picking particle 1's direction makes the one known velocity positive (+{sig(v1i)} m/s), which keeps the first equations free of minus signs.",
      "Any choice gives the same physical predictions, because the labels are ours and the motion is not.",
      root="def-coordinates"),
  why("Why will a minus sign on a final velocity mean 'moving backwards'?",
      "Because a negative velocity means the position is decreasing, i.e. the particle is moving toward the negative end, back the way particle 1 came from.",
      "Negative velocity means decreasing position because velocity is the rate at which position changes: if the position gets smaller each second, that rate is negative.",
      "Smaller positions lie toward the negative end because positions are measured along the positive direction we chose, growing that way.",
      "That positive direction is the way particle 1 was moving, so 'negative' means opposite to particle 1's original motion.",
      "So the sign of v₁f, which the algebra will hand us, tells us the direction without any extra guessing.",
      root="def-velocity"),
  why("Why can we treat the track as frictionless and the motion as one straight line?",
      "Because on an air track friction is tiny and a head-on hit pushes only along the track, so the only horizontal forces are the particles' pushes on each other.",
      "Friction is tiny because a thin cushion of air holds each glider off the rail, so there is almost no solid contact to rub.",
      "The push points along the track because the hit is head-on: the contact push acts along the line joining the centres, which lies along the track.",
      "A push along the track can only change motion along the track, so nothing moves off the line.",
      "Real tracks still have a little air drag and the hit is never perfectly centred, so this is an idealisation.",
      root="model")],
 # 2. momentum
 [why("Why are the two pushes during the hit equal in size and opposite in direction?",
      "Because they are the two sides of one interaction, each bumper pushing on the other, and Newton's third law says such paired forces are equal in size and opposite in direction.",
      "The pairing holds at every instant of the contact, even while the push grows and shrinks, because the law pairs the forces instant by instant, not just on average.",
      "If it failed, the pair of gliders, with nothing outside pushing along the track, could speed itself up: something no experiment has ever shown.",
      "For contact forces the pairing is very precise because both forces act at the same place at the same moment.",
      "At the deepest level this pairing goes with momentum conservation (next chains), which comes from a symmetry of space.",
      root="newton3"),
  why("Why does the momentum one particle gains equal the momentum the other loses?",
      "Because each particle's momentum change is the push on it × the time it acts, and the two pushes are equal and opposite at every instant and last exactly as long.",
      "Momentum change = push × time because Newton's second law says force = rate of change of momentum, so in each tiny time slice Δp = F × dt.",
      "They last exactly as long because each push exists only while the bodies touch: one contact, one interaction.",
      "So in every tiny slice the two changes are equal and opposite, and adding all the slices, the totals are too.",
      "Equal and opposite changes add to zero, so the sum m₁v₁ + m₂v₂ does not change.",
      root="newton3"),
  why("Why does no outside force spoil this along the track?",
      "Because only forces from outside the pair can change the pair's total momentum (the inside pair cancel, previous chain), and none act along the track.",
      "The outside forces are gravity (straight down) and the track's push (straight up).",
      "Vertical forces have no part along the horizontal track, so they cannot change horizontal momentum.",
      "We assumed no friction, so nothing outside pushes along the track.",
      "With zero net outside force along the track, the total momentum along the track stays fixed: momentum conservation for an isolated system.",
      root="momentum-conservation"),
  why(f"Why is the total momentum before the hit exactly {sig(p_before)} kg·m/s?",
      f"Because it is the sum of each body's mass × velocity: {sig(m1 * v1i)} + 0 = {sig(p_before)} kg·m/s.",
      f"Particle 1: {sig(m1)} kg × {sig(v1i)} m/s = {sig(m1 * v1i)} kg·m/s.",
      f"Particle 2 is at rest, so its velocity is 0 and {sig(m2)} kg × 0 = 0.",
      "The total is a plain sum of signed numbers because on a line all the momentum arrows lie along the same axis.",
      "Momentum is defined as mass × velocity, for each body separately.",
      root="def-momentum"),
  why("Why can't the momentum equation alone give the answer?",
      "Because it is one equation containing two unknowns, v₁f and v₂f.",
      "For any value of v₁f you choose, you can solve it for a matching v₂f.",
      "So there is a whole line of pairs (v₁f, v₂f) that satisfy it, infinitely many.",
      "To pin down two unknowns you need two independent pieces of information.",
      "Each independent piece cuts the possibilities down; two of them leave only a few points.",
      root="math")],
 # 3. energy
 [why("Why can we say the kinetic energy is the same after as before?",
      "Because the problem states the collision is 'elastic', and 'elastic' means, by definition, total kinetic energy after = total kinetic energy before.",
      "Physically that can happen because during the hit kinetic energy is stored briefly as squeeze (elastic) energy in the bumpers and handed back as they spring back to shape.",
      "Total energy is always conserved, so the only question is whether any of it ends up as heat, sound or vibration instead of coming back as motion.",
      "Real materials always keep a little that way (internal friction), so real collisions always lose some kinetic energy.",
      "So 'perfectly elastic' is an idealisation, very close for steel balls or magnetic bumpers, never exact.",
      root="model"),
  why("Why is kinetic energy ½mv², not m × v?",
      "Because kinetic energy is defined as the work needed to bring a mass from rest up to speed v, and that work comes out as ½mv².",
      "With a steady force F the acceleration is a = F/m and the distance needed to reach v is v²/(2a), so the work is F × v²/(2a) = ma × v²/(2a) = ½mv².",
      "The distance is v²/(2a) because the speed rises steadily from 0 to v, averaging v/2, over a time v/a: (v/2) × (v/a).",
      "The same ½mv² comes out for any pattern of force, because over each small push the work is m·v·dv, and those add up to ½mv².",
      "½mv² is kept as the definition precisely because it makes the work-energy theorem exact.",
      root="def-work-energy"),
  why(f"Why is the kinetic energy before the hit {sig(K_before)} J?",
      f"Because particle 1 has ½ × {sig(m1)} kg × ({sig(v1i)} m/s)² = {sig(0.5 * m1 * v1i ** 2)} J and particle 2 has none, and the two are simply added.",
      "Particle 2 has none because it is at rest: ½ × m₂ × 0² = 0.",
      "The amounts are simply added because energy has no direction.",
      "Because speed is squared, the sign of the velocity never matters for kinetic energy.",
      "Each amount is ½mv² by the definition of kinetic energy.",
      root="def-work-energy"),
  why("Why, in a real collision, does the 'lost' kinetic energy not simply vanish?",
      "Because total energy, counting every form, is always conserved: kinetic energy the gliders lose goes into dents, sound and warmth.",
      "Dents hold energy as deformed material, which mostly ends up warming it.",
      "Sound is air molecules moving back and forth, so it is still motion energy, just spread out.",
      "Warmth is the atoms of the bumpers jiggling faster: motion energy again, but disordered.",
      "Disordered energy cannot easily be gathered back into the gliders' motion, so for them it is 'lost', though it still exists.",
      root="energy-conservation")],
 # 4. solve the line for v2f
 [why("Why is v₂f = (m₁/m₂)(v₁ᵢ − v₁f)?",
      "Because it is the momentum equation rearranged to leave v₂f alone on one side.",
      "Start from m₁v₁ᵢ + m₂v₂ᵢ = m₁v₁f + m₂v₂f; with v₂ᵢ = 0 the m₂v₂ᵢ term drops out.",
      "Subtract m₁v₁f from both sides and pull out m₁: m₁(v₁ᵢ − v₁f) = m₂v₂f.",
      "Divide both sides by m₂ (allowed, because m₂ is not zero).",
      "Doing the same operation to both sides keeps an equation true, so the result is exact.",
      root="math"),
  why("Why do we solve the momentum equation and not the energy equation?",
      "Because the momentum equation is linear (the unknowns appear only to the first power), so solving it gives one clean answer with no branches.",
      "Solving a linear equation needs only adding, subtracting, multiplying and dividing.",
      "Each of those has exactly one answer, so no branches appear.",
      "The energy equation has v₂f², and undoing a square needs a square root, which has two signs (+ and −) that we would have to carry through every later line.",
      "Both routes reach the same final answer, but the linear route has fewer places to slip.",
      root="math"),
  why(f"Why does every 1 m/s that particle 1 loses give particle 2 exactly {sig(m1 / m2)} m/s?",
      f"Because particle 2 must gain exactly the momentum particle 1 loses, and a given momentum changes the speed of the {sig(m2)} kg particle only {sig(m1 / m2)} times as much as that of the {sig(m1)} kg one.",
      f"If particle 1 slows by 1 m/s it loses {sig(m1)} kg × 1 m/s = {sig(m1)} kg·m/s; particle 2 gains that, so its speed rises by {sig(m1)} ÷ {sig(m2)} = {sig(m1 / m2)} m/s.",
      "Speed change = momentum change ÷ mass because momentum is mass × velocity.",
      "One gains what the other loses because the total momentum must stay the same (step 2).",
      "The total stays the same because the pushes are equal and opposite and nothing outside pushes along the track.",
      root="momentum-conservation")],
 # 5. quadratic
 [why("Why does putting v₂f into the energy equation make a v₁f² term and a cross term?",
      "Because the energy equation contains v₂f², and v₂f is proportional to (v₁ᵢ − v₁f), so we must square that bracket.",
      "Squaring means multiplying the bracket by itself, every term by every term.",
      "That gives v₁ᵢ² − v₁ᵢv₁f − v₁fv₁ᵢ + v₁f² = v₁ᵢ² − 2v₁ᵢv₁f + v₁f².",
      "So v₁f now appears squared and also on its own (the cross term −2v₁ᵢv₁f).",
      "An equation whose highest power of the unknown is 2 is called a quadratic.",
      root="math"),
  why(f"Why are the numbers {sig(A)}, {sig(B)} and {sig(C)}?",
      "Because they are what is left after clearing fractions and collecting terms by power of v₁f.",
      "Multiply the energy equation by 2 to remove every ½, then by m₂/m₁ so that no fractions are left.",
      f"Collect the v₁f² terms: m₂ + m₁ = {sig(m2)} + {sig(m1)} = {sig(A)}.",
      f"Collect the v₁f terms: −2m₁v₁ᵢ = −2 × {sig(m1)} × {sig(v1i)} = {sig(B)}.",
      f"Collect the terms without v₁f: (m₁ − m₂)v₁ᵢ² = ({sig(m1 - m2)}) × {sig(v1i ** 2)} = {sig(C)}; moving everything to one side leaves Av² + Bv + C = 0.",
      root="math"),
  why("Why does a quadratic have (up to) two solutions?",
      "Because a quadratic Av² + Bv + C can be written as A(v − r₁)(v − r₂), where r₁ and r₂ are its roots, and such a product is zero only at v = r₁ or v = r₂.",
      "A product of numbers is zero only if at least one of the numbers is zero.",
      "So either v − r₁ = 0 or v − r₂ = 0, giving v = r₁ or v = r₂.",
      "There are only two brackets, so there cannot be a third solution.",
      f"Here B² − 4AC = {sig(disc)} is positive, which is the condition for two different real roots.",
      root="math"),
  why("Why is (v₁ᵢ − v₁f)² not the same as v₁ᵢ² − v₁f²?",
      "Because multiplying out (v₁ᵢ − v₁f) × (v₁ᵢ − v₁f) gives four products, two of which are −v₁ᵢv₁f.",
      "Those combine into the cross term −2v₁ᵢv₁f, which v₁ᵢ² − v₁f² does not have.",
      "(v₁ᵢ − v₁f)² means (v₁ᵢ − v₁f) × (v₁ᵢ − v₁f), the bracket times itself.",
      f"A quick number test with our values: ({sig(v1i)} − {sig(abs(v1f))})² = {sig((v1i - abs(v1f)) ** 2)}, but {sig(v1i)}² − {sig(abs(v1f))}² = {sig(v1i ** 2 - v1f ** 2)}.",
      f"Dropping the cross term changes the roots to ±{sig(v1i)} m/s and breaks energy conservation ({sig(slip_K)} J instead of {sig(K_before)} J).",
      root="math")],
 # 6. choose the root
 [why(f"Why does the quadratic formula give {sig(rootA)} and {sig(rootB)}?",
      f"Because v = (−B ± √(B² − 4AC)) ÷ 2A with our A, B, C gives ({sig(-B)} ± {sig(math.sqrt(disc))}) ÷ {sig(2 * A)} = {sig(rootA)} or {sig(rootB)}.",
      "The formula comes from rewriting Av² + Bv + C = 0 as a perfect square ('completing the square').",
      f"B² − 4AC = ({sig(B)})² − 4 × {sig(A)} × ({sig(C)}) = {sig(B * B)} + {sig(-4 * A * C)} = {sig(disc)}, and √{sig(disc)} = {sig(math.sqrt(disc))}.",
      "The ± gives two answers because both a number and its negative square to the same value.",
      f"Check: the roots add to −B/A = {sig(r_sum)} and multiply to C/A = {sig(r_prod)}, as any quadratic's roots must.",
      root="math"),
  why("Why does v₁f = v₁ᵢ satisfy both conservation laws?",
      "Because with v₁f = v₁ᵢ the momentum line gives v₂f = (m₁/m₂)(v₁ᵢ − v₁ᵢ) = 0, so both particles end with exactly the velocities they started with.",
      "Unchanged velocities give unchanged totals: momentum and kinetic energy are computed from the velocities alone.",
      "The two equations only compare totals before and after; they do not know whether a hit happened.",
      "So 'nothing happened' always passes both tests.",
      "It is the no-collision solution, not a maths error.",
      root="math"),
  why("Why do we throw away v₁f = v₁ᵢ?",
      "Because that root describes particle 1 passing straight through particle 2, which solid bodies cannot do.",
      f"Passing through, because if particle 1 kept +{sig(v1i)} m/s while particle 2 stayed at 0, the gap between them would keep shrinking past zero.",
      "Past zero, particle 1 would be on the far side of particle 2, the two having shared the same space for a while.",
      "Solid bodies cannot share space: as their surfaces get very close, a strong repulsive push appears, and that push is the collision that changes their velocities.",
      "The conservation laws do not contain this fact, so we must add it by hand; the push comes from the electrons of the two surfaces repelling each other.",
      root="contact-em"),
  why(f"Why does v₁f = {sig(v1f)} m/s mean particle 1 bounces back?",
      "Because a negative velocity means moving in the negative direction, and we chose particle 1's original direction as positive (step 1).",
      "A negative velocity means moving the negative way because velocity is the rate of change of position, and that rate is negative when the position is decreasing.",
      "Decreasing position means moving toward the negative end, back where particle 1 came from.",
      f"The size, {sig(abs(v1f))} m/s, is its speed: it covers {sig(abs(v1f))} m every second.",
      "So particle 1 reverses direction, as the heavier target pushes it back.",
      root="def-velocity")],
 # 7. v2f and checks
 [why(f"Why is v₂f = {sig(v2f)} m/s?",
      f"Because the momentum line from step 4, v₂f = (m₁/m₂)(v₁ᵢ − v₁f), gives {sig(m1 / m2)} × ({sig(v1i)} − ({sig(v1f)})) = {sig(v2f)} m/s.",
      f"v₁ᵢ − v₁f = {sig(v1i)} − ({sig(v1f)}) = {sig(v1i)} + {sig(abs(v1f))} = {sig(v1i - v1f)}, because subtracting a negative number adds its size.",
      f"Multiplying by m₁/m₂ = {sig(m1 / m2)}: {sig(v1i - v1f)} × {sig(m1 / m2)} = {sig(v2f)}.",
      "The bracket is in m/s and the mass ratio has no unit, so the answer is in m/s.",
      "Each step does the same thing to both sides of a true equation, so it stays true.",
      root="math"),
  why("Why is checking both conservation laws a real test and not a formality?",
      "Because each check recomputes a total from the final numbers alone, so an algebra slip, which would change v₁f, v₂f or both, would show up.",
      "The two equations together are satisfied only by the two roots we found; any other pair fails at least one of them.",
      "Momentum alone cannot catch every slip: in the slip example of step 5, the wrong answer still passed momentum, because v₂f was built from the momentum line.",
      "So we need both checks; passing both leaves only the real answer or the no-collision one we already rejected.",
      "That two equations pin down at most two solution pairs is the algebra of steps 5 and 6.",
      root="math"),
  why("Why do the particles separate at the same speed they approached?",
      "Because dividing the energy equation by the momentum equation leaves v₁ᵢ + v₁f = v₂f + v₂ᵢ, which rearranges to v₂f − v₁f = v₁ᵢ − v₂ᵢ.",
      "Momentum can be written m₁(v₁ᵢ − v₁f) = m₂(v₂f − v₂ᵢ), and energy (times 2) as m₁(v₁ᵢ² − v₁f²) = m₂(v₂f² − v₂ᵢ²).",
      "A difference of squares factors, x² − y² = (x − y)(x + y), so the energy line is the momentum line's two sides multiplied by (v₁ᵢ + v₁f) and (v₂f + v₂ᵢ) respectively.",
      "The division is allowed because v₁ᵢ − v₁f (and so also v₂f − v₂ᵢ) is not zero when a collision happens.",
      "So once both rules hold, equal approach and separation speeds follow by pure algebra.",
      root="math")],
 # 8. general pattern
 [why("Why is v₁f = (m₁ − m₂)/(m₁ + m₂) × v₁ᵢ in general?",
      "Because it is the second root of the letter version of the step-5 quadratic, (m₁ + m₂)v₁f² − 2m₁v₁ᵢv₁f + (m₁ − m₂)v₁ᵢ² = 0, whose first root is always v₁ᵢ.",
      "The second root is (C/A) ÷ v₁ᵢ, because the product of a quadratic's two roots is C/A.",
      "The product is C/A because multiplying out A(v − r₁)(v − r₂) gives the constant term A·r₁r₂, which must equal C.",
      "(C/A) ÷ v₁ᵢ = (m₁ − m₂)v₁ᵢ²/(m₁ + m₂) ÷ v₁ᵢ = (m₁ − m₂)/(m₁ + m₂) × v₁ᵢ.",
      f"With m₂ = 2m₁ it is (1 − 2)/(1 + 2) = −⅓ of v₁ᵢ, i.e. {sig(v1f)} m/s, matching our numbers.",
      root="math"),
  why("Why does particle 1 bounce back exactly when the target is heavier?",
      "Because the sign of v₁f is the sign of (m₁ − m₂), which is negative exactly when m₂ > m₁.",
      "The sign is that of (m₁ − m₂) because in v₁f = (m₁ − m₂)/(m₁ + m₂) × v₁ᵢ the bottom m₁ + m₂ is always positive.",
      "v₁ᵢ is positive by our choice of direction, so it does not change the sign either.",
      "Negative means particle 1 moves backwards (step 6).",
      "If m₂ = m₁ it is zero: particle 1 stops dead; if m₂ < m₁, positive: it keeps going forward, slower.",
      root="math"),
  why("Why does a very light target fly off at almost twice v₁ᵢ, but never more?",
      "Because v₂f = 2m₁/(m₁ + m₂) × v₁ᵢ, and that fraction approaches 2 as m₂ shrinks but stays below 2 while m₂ > 0.",
      "It approaches 2 because when m₂ is tiny, m₁ + m₂ is almost m₁, so 2m₁/(m₁ + m₂) is almost 2m₁/m₁ = 2.",
      "It stays below 2 because the bottom, m₁ + m₂, is bigger than m₁ whenever m₂ > 0.",
      f"With m₂ = 0.01 m₁ it is 2 ÷ 1.01, giving {sig(lv2)} m/s from {sig(v1i)} m/s.",
      "Dividing by a bigger number gives a smaller result: a rule of arithmetic.",
      root="math"),
  why("Why do these formulas hold only for elastic, head-on collisions?",
      "Because they were derived from two rules, momentum conservation along one line and no kinetic energy lost, and each is false outside that case.",
      "If some kinetic energy is lost, the energy equation is false and so are the formulas.",
      "If the hit is off-centre, the particles get sideways velocities too.",
      "Then each direction needs its own momentum equation, and there are more unknowns (four) than equations (three).",
      "Extra information, such as the angle one particle leaves at, is then needed to solve it.",
      root="model")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

WRONG_V2 = 3.0  # a deliberately wrong value for the what-if
check(m1 * v1f + m2 * WRONG_V2 != p_before, True, 'wrong v2f breaks momentum')
steps = [
 step_w("Draw the line and choose which way is positive",
  f"Two particles sit on one straight, frictionless track. Particle 1 ([[m₁ = {sig(m1)} kg|given]]) moves toward particle 2 ([[m₂ = {sig(m2)} kg|given]]), which is [[at rest|given]]. We call particle 1's direction of motion [[positive|law]]. Every velocity from now on is a signed number: a [[minus sign|warn]] will mean 'moving backwards'. That is how we will find out whether particle 1 bounces back.",
  r"\text{positive} = \text{direction of } \given{v_{1i}} = +" + sig(v1i) + r"\ \text{m/s}, \qquad \given{v_{2i}} = 0",
  what_if=[("If we chose the other direction as positive", f"v₁ᵢ would be written as {sig(-v1i)} m/s, and the answers would come out as {sig(-v1f)} m/s and {sig(-v2f)} m/s. Same motion, every sign flipped."),
           ("If the target were already rolling forward at 1 m/s", f"the final velocities would change to {sig(v1f_alt)} m/s and {sig(v2f_alt)} m/s (momentum and energy still balance). In this exercise it starts at rest, which makes the algebra shorter.")],
  measure=["Put the two gliders on an air track (it removes almost all friction) and lay a metre stick beside it.",
           "Film from above with a phone at 240 frames per second and track each glider frame by frame (free software such as Tracker does this).",
           "Use a motion sensor (ultrasonic rangefinder) at one end of the track: it reports position and signed velocity."],
  note="Assumptions: the motion stays on one line, the track gives no friction, and nothing outside the two particles pushes along the line."),

 step_w("Rule 1: total momentum cannot change",
  f"During the hit, particle 1 pushes particle 2 forward and particle 2 pushes particle 1 backward. Those two pushes are [[equal and opposite|law]] (Newton's third law) and last the same time, so whatever momentum one gains the other loses. No outside force acts along the track, so the [[total momentum|law]] (mass × velocity, added up) is the same after as before: {sig(m1)}×{sig(v1i)} + {sig(m2)}×0 = [[{sig(p_before)} kg·m/s|given]].",
  r"\law{m_1 v_{1i} + m_2 v_{2i} = m_1 \unknown{v_{1f}} + m_2 \unknown{v_{2f}}} \;\Rightarrow\; " + sig(p_before) + r" = " + sig(m1) + r"\,v_{1f} + " + sig(m2) + r"\,v_{2f}",
  what_if=[(f"If m₂ were 3 kg instead of {sig(m2)} kg", f"the equation would read {sig(p_before)} = {sig(m1)}·v₁f + {sig(3.0)}·v₂f, and the final answer would become v₁f = {sig(t3_1)} m/s, v₂f = {sig(t3_2)} m/s."),
           ("If there were friction on the track", "momentum would leak away slowly before and after the hit. The rule still works across the very short moment of impact, because friction is far weaker than the impact force over that tiny time."),
           ("If we had one equation only", f"it has two unknowns, so infinitely many pairs (v₁f, v₂f) fit it, e.g. (0, {sig(p_before / m2)}), ({sig(v1f)}, {sig(v2f)}), ({sig(v1i)}, 0). We need a second rule to pick the right pair.")],
  measure=["Weigh each glider on a kitchen scale to get m₁ and m₂.",
           "Measure velocities before and after with two photogates (a light beam timer): a 10 cm card on the glider blocks the beam, speed = 0.10 m ÷ blocked time.",
           "Put a force sensor bumper on one glider and add up force × time during contact: that impulse equals the momentum change."]),

 step_w("Rule 2: 'elastic' means no kinetic energy is lost",
  f"The problem says the collision is [[elastic|given]]. That word means the bodies spring back perfectly, like hard steel balls: none of the motion energy turns into heat, sound or dents. So the total [[kinetic energy ½mv²|law]] is the same after as before. Before: ½×{sig(m1)}×{sig(v1i)}² = [[{sig(K_before)} J|given]].",
  r"\law{\tfrac12 m_1 v_{1i}^2 = \tfrac12 m_1 \unknown{v_{1f}}^2 + \tfrac12 m_2 \unknown{v_{2f}}^2} \;\Rightarrow\; " + sig(K_before) + r" = " + sig(0.5 * m1) + r"\,v_{1f}^2 + " + sig(0.5 * m2) + r"\,v_{2f}^2",
  what_if=[("If the gliders had clay on their bumpers (they stick together)", f"Rule 2 would be false. Only momentum would hold: both move at {sig(p_before)} ÷ {sig(m1 + m2)} = {sig(v_stick)} m/s, keeping just {sig(K_stick)} J of the {sig(K_before)} J. {sig(K_lost)} J turns into heat and deformation."),
           (f"If v₁ᵢ were doubled to {sig(2 * v1i)} m/s", f"the starting kinetic energy would be {sig(0.5 * m1 * (2 * v1i) ** 2)} J, four times as much, because speed is squared. Momentum only doubles.")],
  measure=["Compute ½mv² from the measured mass and photogate speeds before and after, and compare the totals.",
           "To judge a bumper material before using it, drop a ball made of it onto a hard floor: rebound height ÷ drop height is the fraction of energy that bounce kept (1 would be perfectly elastic). This tests the material, not your glider collision itself.",
           "Listen and touch: a loud clack or a warm bumper means some energy escaped as sound or heat, so the collision is not perfectly elastic."],
  note="Real collisions are never perfectly elastic. Magnetic or spring bumpers on an air track come close; measure the kinetic energy before and after to see how close your own setup gets."),

 step_w("Two equations, two unknowns: solve one for v₂f",
  f"The momentum equation is the simpler one (no squares), so we use it to express [[v₂f|unknown]] in terms of [[v₁f|unknown]]. Move m₁v₁f to the left and divide by m₂: v₂f = (m₁/m₂)(v₁ᵢ − v₁f). With our numbers that is [[v₂f = ({sig(v1i)} − v₁f) ÷ {sig(m2 / m1)}]]. Now we can replace v₂f in the energy equation, leaving only one unknown.",
  r"\hl{v_{2f} = \frac{m_1}{m_2}\,(v_{1i} - v_{1f})} = \frac{" + sig(v1i) + r" - v_{1f}}{" + sig(m2 / m1) + r"}",
  what_if=[("If we solved the energy equation for v₂f instead", "we would need a square root with a ± sign in front, and then have to drag that ± through the rest of the algebra. Starting from the straight-line equation avoids that."),
           ("If m₂ equalled m₁", f"the line would simply be v₂f = {sig(v1i)} − v₁f: whatever speed particle 1 loses, particle 2 gains exactly.")],
  measure=["Test the line with data: run several collisions, plot measured v₂f against measured v₁f; the points fall on a straight line with slope −m₁/m₂ = " + sig(-m1 / m2) + ".",
           "From video, measure the distance each glider covers in the same 0.5 s after the hit: the distances obey the same line (scaled by 0.5 s).",
           "Change the mass ratio with clip-on weights and check that the slope changes as predicted."]),

 step_w("Substitute: a quadratic equation appears",
  f"Put that expression for v₂f into the energy equation. Because v₂f gets squared, v₁f now appears both squared and alone, so we get a [[quadratic|law]] (an equation of the form Av² + Bv + C = 0). Collecting terms with our numbers: [[{sig(A)} v₁f² {sig(B)} v₁f {sig(C)} = 0]]. A quadratic has [[two solutions|warn]], and we will have to decide which one is physics.",
  r"(m_1+m_2)\,v_{1f}^2 - 2m_1 v_{1i}\,v_{1f} + (m_1-m_2)\,v_{1i}^2 = 0 \;\Rightarrow\; " + sig(A) + r"\,v_{1f}^2 " + sig(B) + r"\,v_{1f} " + sig(C) + r" = 0",
  what_if=[("If the masses were equal", f"the last term (m₁ − m₂)v₁ᵢ² would vanish, leaving {sig(A_eq)} v₁f² {sig(B_eq)} v₁f = 0, whose roots are {sig(v1i)} and 0: particle 1 either misses or stops dead."),
           ("If we wrote v₁ᵢ² − v₁f² instead of squaring the whole bracket (v₁ᵢ − v₁f)²", f"the cross term −2v₁ᵢv₁f would be missing and the roots would become ±{sig(v1i)} m/s. The wrong root v₁f = {sig(slip_v1f)} m/s gives v₂f = {sig(slip_v2f)} m/s: momentum still checks ({sig(slip_p)} kg·m/s, because v₂f came from the momentum line), but the kinetic energy would be {sig(slip_K)} J instead of {sig(K_before)} J. Always plug back into the [[energy|warn]] equation too.")],
  measure=["Not a physical quantity on its own: check the algebra by plugging any trial v₁f into both the quadratic and the original two equations; they agree only at the roots.",
           "Plot the left side as a function of v₁f in a spreadsheet: it crosses zero at the two roots.",
           "Measure v₁f with a photogate and check it makes the quadratic's left side close to zero."]),

 step_w("Two roots: throw away the one where nothing happened",
  f"The quadratic formula gives [[v₁f = {sig(rootA)} m/s|warn]] or [[v₁f = {sig(rootB)} m/s|unknown]]. The first root says particle 1 keeps its original speed, so v₂f = 0: that is the situation where the particles [[never touched]]. It satisfies both conservation laws trivially, because 'no collision' conserves everything. But particle 1 cannot pass through particle 2, so it is [[rejected|warn]]. The real answer is v₁f = {sig(v1f)} m/s: the [[minus sign means particle 1 bounces backwards]].",
  r"v_{1f} = \frac{" + sig(-B) + r"\pm\sqrt{" + sig(disc) + r"}}{" + sig(2 * A) + r"} \;\Rightarrow\; \cancel{" + sig(rootA) + r"}\ \text{or}\ \unknown{" + sig(rootB) + r"\ \text{m/s}}",
  what_if=[("If we had kept the first root", f"particle 1 would still be moving forward at {sig(v1i)} m/s while particle 2 sits still directly in its path, so a moment later it would have to pass straight through particle 2. That is impossible for solid bodies."),
           ("If m₂ were smaller than m₁ (say 0.5 kg)", f"the real root would be positive ({sig(gen1(m1, 0.5))} m/s): particle 1 keeps going forward but slower. A light target cannot turn a heavy projectile around.")],
  measure=["Watch the video: if particle 1 reverses, the measured v₁f is negative, which confirms the sign.",
           "A motion sensor's velocity graph shows v₁ jumping from +" + sig(v1i) + " to " + sig(v1f) + " m/s at the moment of impact.",
           "Mark where particle 1 is 1 s after the hit: about " + sig(abs(v1f)) + " m behind the collision point."]),

 step_w("Get v₂f and check everything",
  f"Put v₁f = {sig(v1f)} back into the momentum line: v₂f = ({sig(v1i)} − ({sig(v1f)})) ÷ {sig(m2 / m1)} = [[{sig(v2f)} m/s|unknown]]. Now check against the original rules. Momentum: {sig(m1)}×({sig(v1f)}) + {sig(m2)}×{sig(v2f)} = [[{sig(p_after)} kg·m/s]] ✓. Energy: ½×{sig(m1)}×({sig(v1f)})² + ½×{sig(m2)}×{sig(v2f)}² = [[{sig(K_after)} J]] ✓. A third test: the particles [[separate at the same speed they approached|law]], {sig(v2f)} − ({sig(v1f)}) = {sig(v2f - v1f)} m/s.",
  r"\unknown{v_{2f}} = " + sig(v2f) + r"\ \text{m/s}, \quad v_{2f}-v_{1f} = " + sig(v2f - v1f) + r" = v_{1i}-v_{2i}",
  what_if=[(f"If the answer had been v₂f = {sig(WRONG_V2)} m/s instead", f"momentum would be {sig(m1 * v1f + m2 * WRONG_V2)} kg·m/s, not {sig(p_before)}: the check catches the error immediately."),
           ("If the collision lost a little energy (say 10%)", "the separation speed would be smaller than the approach speed. The ratio separation ÷ approach is called the coefficient of restitution; it is exactly 1 only for elastic collisions.")],
  measure=["Photogate on particle 2 after the hit: expect " + sig(v2f) + " m/s.",
           "Distance particle 2 travels in 0.5 s after the hit: expect " + sig(0.5 * v2f) + " m.",
           "Measure the gap between the particles 1 s after impact: expect " + sig(v2f - v1f) + " m, the same as the gap they closed in the last second before impact."],
  note="Independent check in the build: a computer simulation of two gliders with a stiff spring bumper (no algebra used) gives the same two final speeds to within 0.1%."),

 step_w("The general pattern, and how the masses change the outcome",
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
