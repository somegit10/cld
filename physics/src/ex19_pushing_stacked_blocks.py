import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# Example numbers (ours, not MIT's: the original is symbolic)
m1, m2 = 4.0, 2.0          # kg: lower block (pushed), upper block (m2 < m1 as in the problem)
mus, muk = 0.5, 0.2        # static friction between the blocks; kinetic friction between block 1 and the floor
g = 9.8                    # m/s^2
M = m1 + m2

W1, W2 = m1 * g, m2 * g                  # weights
N12 = W2                                 # block 1 pushes block 2 up (and block 2 pushes block 1 down) with this
Ng = (m1 + m2) * g                       # floor pushes block 1 up with this
fk = muk * Ng                            # floor's kinetic friction on block 1 (backwards)
fs_max = mus * N12                       # largest grip the blocks can give each other
a_max = fs_max / m2                      # block 2's largest acceleration (friction is its only horizontal force)
F_parts = (fk, fs_max, m1 * a_max)
F_max = sum(F_parts)                     # from block 1's x-equation at the limit
F_closed = (mus + muk) * (m1 + m2) * g   # simplified formula

# --- Check 1: the simplified formula equals the sum of the three pieces
check(F_max, F_closed, "F_max: block-by-block sum vs (mu_s + mu_k)(m1 + m2) g")
check(a_max, mus * g, "a_max = mu_s g")

# --- Check 2 (independent route): treat both blocks as one system. Internal forces cancel, so
# F - f_k = (m1 + m2) a. At F = F_max this must give exactly the acceleration block 2 can just keep up with.
a_whole = (F_closed - fk) / M
check(a_whole, a_max, "whole-system acceleration at F_max equals block 2's limit")
check(m2 * a_whole, fs_max, "friction needed by block 2 at F_max equals the maximum available")

# --- Check 3 (independent route): a time-stepping simulation of the two blocks as SEPARATE bodies.
# It never uses the whole-stack equation or the closed formula. Each time step: if the blocks move together,
# solve block 1's and block 2's own x-equations (a 2x2 linear system, by Cramer's rule) for the common a and the
# grip f the pair needs; if |f| <= mu_s N the blocks stick, otherwise they slide and the grip is kinetic
# (for the simulation we take the between-block kinetic coefficient equal to mu_s; it only matters after slipping).
def simulate(F, T=0.5, dt=1e-3, v0=1.0, m1=m1, m2=m2, mus=mus, muk=muk, g=g):
    """Return the largest |x1 - x2| reached in time T; 0 means the blocks never slipped."""
    N = m2 * g                                  # block 1 pushes block 2 up (block 2's y-equation)
    Nfloor = m1 * g + N                         # block 1's y-equation, with block 2's third-law push down
    v1 = v2 = v0                                # the stack is already sliding forward (floor friction kinetic)
    rel = 0.0
    worst = 0.0
    for _ in range(int(round(T / dt))):
        ffloor = muk * Nfloor                   # backward on block 1 while it slides forward
        if abs(v1 - v2) < 1e-12:
            # unknowns (a, f):  m1 a + f = F - ffloor   (block 1)
            #                   m2 a - f = 0            (block 2)
            det = m1 * (-1.0) - 1.0 * m2
            a = ((F - ffloor) * (-1.0) - 1.0 * 0.0) / det
            f = (m1 * 0.0 - m2 * (F - ffloor)) / det
            if abs(f) <= mus * N * (1 + 1e-12):
                a1 = a2 = a
            else:
                f = mus * N if f > 0 else -mus * N
                a2 = f / m2
                a1 = (F - f - ffloor) / m1
        else:
            f = mus * N if v1 > v2 else -mus * N   # kinetic grip opposes the sliding
            a2 = f / m2
            a1 = (F - f - ffloor) / m1
        v1n, v2n = v1 + a1 * dt, v2 + a2 * dt
        rel += (v1 - v2) * dt
        worst = max(worst, abs(rel))
        v1, v2 = v1n, v2n
    return worst

def sticks(F):
    return simulate(F) == 0.0

check(1.0 if sticks(0.999 * F_closed) else 0.0, 1.0, "simulation: just below F_max the blocks never slip")
check(1.0 if sticks(1.001 * F_closed) else 0.0, 0.0, "simulation: just above F_max block 2 slips")
lo, hi = muk * M * g, 200.0            # bisection on the simulation for the largest F that still sticks
for _ in range(60):
    mid = 0.5 * (lo + hi)
    lo, hi = (mid, hi) if sticks(mid) else (lo, mid)
check(lo, F_closed, "bisection on the two-body simulation finds the same F_max", rel=1e-9)

# --- Bookkeeping (not an independent route): vertical balance with Newton's 3rd law.
check(N12 - W2 + 1.0, 1.0, "block 2 vertical balance")
check(Ng - N12 - W1 + 1.0, 1.0, "block 1 vertical balance")

# What-if numbers
m2b = 2 * m2
N12_b = m2b * g; fs_b = mus * N12_b
F_30 = 30.0; a_30 = (F_30 - fk) / M; need_30 = m2 * a_30
F_50 = 50.0; a_50 = (F_50 - fk) / M; need_50 = m2 * a_50
F_100 = 100.0; a_100 = (F_100 - fk) / M; need_100 = m2 * a_100
assert sticks(F_30) and not sticks(F_50) and not sticks(F_100)
g_moon = 1.62
mus_hi = 0.8
muk_hi = 0.4
muk_ice = 0.05
F_nofloor = mus * M * g
F_double = (mus + muk) * (2 * M) * g
Ng_extra = (M + 1.0) * g
check(F_double, 2 * F_closed, "doubling both masses doubles F_max")

# Why-chains, one list per step, in step order.
W = [
 # Step 1: axes and the two separate objects
 [why("Why do we draw each block on its own instead of the stack as one thing?",
      "Because the question is whether block 2 can keep up, and that is decided by the friction between the blocks.",
      "To know whether that friction is big enough, we need an equation that contains it.",
      "A whole-stack equation does not contain it: the grip on block 2 and the drag on block 1 are both inside the system and add to zero.",
      "They add to zero because they are equal in size and opposite in direction.",
      "They are equal and opposite because they are the two halves of one interaction between the touching surfaces: Newton's third law.",
      root="newton3"),
  why("Why does it not matter that we chose right as positive?",
      "Because the size of the largest push, which is what the problem asks for, comes out the same with either choice.",
      "It comes out the same because flipping the axis flips the sign of every horizontal term (push, both frictions, acceleration) at once, so each equation is just the old one multiplied by −1 and stays true.",
      "Every term flips because a component only says how much of an arrow lies along +x, and reversing +x reverses each of those amounts.",
      "The arrows themselves (the real pushes and the real motion) do not change when we redraw the axis.",
      "They do not change because they are interactions between real objects, which happen whatever labels we draw on paper; an axis is only such a label.",
      root="def-coordinates")],
 # Step 2: block 2's forces
 [why("Why does the friction on the top block point forward, the same way as the push?",
      "Because block 2 speeds up forward together with block 1 (at the largest push the stack accelerates forward), so its acceleration points forward.",
      "A forward acceleration needs a net forward force on block 2.",
      "The only horizontal force block 2 has is friction from block 1 (see the third chain), so that friction must point forward.",
      "Seen from the surfaces: without grip, block 1 would slide forward out from under block 2; static friction opposes that would-be sliding, so on block 2 it points forward.",
      "Net force and acceleration must point the same way because F = ma is a vector equation and mass is a positive number: Newton's second law.",
      root="newton2"),
  why(f"Why is the normal force on block 2 exactly m₂g = {sig(N12)} N?",
      "Block 2 does not move up or down, so its vertical acceleration is zero.",
      "Zero acceleration means the vertical forces on it add to zero (Newton's second law with a = 0).",
      "The only vertical forces on it are gravity, m₂g downward, and block 1's push upward.",
      f"So block 1's upward push must equal m₂g = {sig(m2)} × {sig(g)} = {sig(N12)} N.",
      "Block 1's surface manages this because it squashes very slightly until the repulsion between the atoms of the two surfaces matches the weight; that repulsion is electromagnetic.",
      root="contact-em"),
  why("Why is friction the ONLY horizontal force on block 2?",
      "A force needs either contact or a field that reaches across space.",
      "The only field acting here is gravity, and near Earth it points straight down, so it has no horizontal part.",
      "The only object touching block 2 is block 1 (the hand pushes block 1, not block 2).",
      "A contact force from a surface splits into a part perpendicular to the surface (normal) and a part along it (friction).",
      "The contact surface is horizontal, so the perpendicular part is vertical and only the part along it, friction, is horizontal; we also ignore air drag at these small speeds.",
      root="model")],
 # Step 3: block 1's forces and third-law pairs
 [why("Why does block 2 push block 1 backward and down?",
      "Because block 1 pushes block 2 forward (friction) and up (normal force), as found in step 2.",
      "Those pushes come from one interaction between the touching surfaces, and an interaction acts on both objects, not just one.",
      "Newton's third law says how: block 2 pushes block 1 equally hard in the opposite directions, backward and down.",
      "For contact forces this holds because the total force is a sum of forces between atoms of the two surfaces, and each atom-on-atom force has an equal and opposite partner.",
      "Those partners balance because whatever momentum one surface gains from the other, the other loses: forces between the two blocks alone cannot change their total momentum.",
      root="newton3"),
  why(f"Why does the floor push up with (m₁ + m₂)g = {sig(Ng)} N, not just m₁g?",
      "Block 1 does not move up or down, so the vertical forces on it add to zero.",
      f"Pushing down on block 1 are its own weight, m₁g = {sig(W1)} N, and block 2 pressing on it with {sig(N12)} N (the third-law partner from step 2).",
      f"So the floor must push up with {sig(W1)} + {sig(N12)} = {sig(Ng)} N.",
      "Block 2 presses down with exactly m₂g because it is the partner of the upward push block 1 gives it, and that upward push equals m₂g (step 2).",
      "Partners are equal because of Newton's third law, so the floor ends up carrying the weight of the whole stack.",
      root="newton3")],
 # Step 4: floor friction
 [why(f"Why is the floor's friction μₖ(m₁ + m₂)g = {sig(fk)} N?",
      "Block 1 slides over the floor, so the floor's friction on it is kinetic (sliding) friction.",
      "For dry surfaces, sliding friction is close to a fixed fraction μₖ of how hard the surfaces are pressed together.",
      f"How hard they are pressed together is the normal force, {sig(Ng)} N, from step 3.",
      f"So f_k = {sig(muk)} × {sig(Ng)} = {sig(fk)} N.",
      "The 'fixed fraction' rule is not a fundamental law; it is a measured pattern that works well for many dry surfaces.",
      root="friction-model"),
  why("Why does the floor's friction point backward?",
      "Sliding friction always opposes the sliding of one surface over the other.",
      "Block 1 slides forward over the floor, so the friction on block 1 points backward.",
      "It opposes the sliding because the bumps and stuck-together patches of the two surfaces must be dragged past or torn apart, and that resists the motion.",
      "Tearing apart the stuck patches and dragging the bumps over each other takes force, because the atoms there attract and repel each other.",
      "Those forces between atoms are electromagnetic, together with the quantum rule that stops atoms being squeezed into each other.",
      root="contact-em")],
 # Step 5: same acceleration and the limit on block 2
 [why("Why must the two blocks have the same acceleration?",
      "'Not slipping' means block 2 stays at the same spot on block 1.",
      "Then the distance between them never changes, so their positions differ by a constant.",
      "If two positions differ by a constant, their rates of change (velocities) are equal at every moment.",
      "If two velocities are equal at every moment, their rates of change (accelerations) are equal too.",
      "Both moves use one fact: the rate of change of a difference is the difference of the rates, and a constant has zero rate of change.",
      root="math-calculus"),
  why(f"Why can block 2 never accelerate faster than μₛg = {sig(a_max)} m/s² while it grips?",
      "Because friction is block 2's only horizontal force, so its acceleration is friction ÷ m₂ (Newton's second law).",
      "So its acceleration is largest when the friction is largest.",
      f"Static friction can grow only up to μₛ × normal force = {sig(mus)} × {sig(N12)} = {sig(fs_max)} N, so the largest acceleration is {sig(fs_max)} ÷ {sig(m2)} = {sig(a_max)} m/s².",
      "In symbols the mass cancels, μₛm₂g ÷ m₂ = μₛg: a heavier top block gets more grip (bigger normal force) but needs all of it to accelerate its bigger mass.",
      "The grip has a cap at all because the tiny touching spots between the surfaces can only resist so much sideways force before they let go, and pressing harder makes more of them touch, so the cap grows roughly in proportion to the normal force.",
      "That proportional cap, 'μₛ × normal force', is a measured rule for dry surfaces, not a law of nature; μₛ has to be measured for each pair of materials.",
      root="friction-model"),
  why("Why is the friction between the blocks static, not kinetic?",
      "Static friction acts between surfaces that are not sliding over each other; kinetic friction acts while they slide.",
      "While the blocks move together, the surfaces between them do not slide relative to each other.",
      "So the grip between them is static: it can take any value from zero up to its maximum, whatever is needed to prevent sliding.",
      "At the largest push the grip is at its maximum; push any harder and the surfaces start to slide.",
      "The distinction matters because the two kinds of friction obey different rules (static is 'up to' a limit, kinetic has a fixed size), and both rules are empirical.",
      root="friction-model")],
 # Step 6: block 1's equation at the limit
 [why("Why does block 1's equation read F − f_s − f_k = m₁a?",
      "Newton's second law for block 1 says: sum of horizontal forces = m₁ × its acceleration.",
      "Pushing forward (+) is the hand's force F.",
      "Pulling backward (−) are block 2's friction f_s (the third-law partner of the grip on block 2) and the floor's friction f_k.",
      "The vertical forces (weight and the two normal forces) have no horizontal part, so they do not appear in the horizontal equation.",
      "Horizontal and vertical can be treated separately because forces and accelerations are vectors, and each component obeys F = ma on its own.",
      root="newton2"),
  why(f"Why are the three pieces {sig(fk)} N + {sig(fs_max)} N + {sig(m1 * a_max)} N?",
      f"{sig(fk)} N is the floor's friction (step 4): the hand must cancel it before anything accelerates.",
      f"{sig(fs_max)} N is the backward drag of block 2 at the grip limit (step 5), which block 1 feels by the third law.",
      f"{sig(m1 * a_max)} N is what is left to accelerate block 1's own mass: m₁ × a_max = {sig(m1)} × {sig(a_max)}.",
      "Rearranging F − f_s − f_k = m₁a gives F = f_k + f_s + m₁a, which is just adding these three.",
      "Rearranging is allowed because adding the same thing to both sides of an equation keeps it true.",
      root="math")],
 # Step 7: the clean formula
 [why("Why does everything collapse to (μₛ + μₖ)(m₁ + m₂)g?",
      "Substitute f_k = μₖ(m₁ + m₂)g, f_s = μₛm₂g and a = μₛg into F = f_k + f_s + m₁a.",
      "That gives μₖ(m₁ + m₂)g + μₛm₂g + μₛm₁g.",
      "The last two share the factor μₛg, so they combine into μₛ(m₁ + m₂)g.",
      "Both remaining terms share the factor (m₁ + m₂)g, so they combine into (μₛ + μₖ)(m₁ + m₂)g.",
      "Pulling out a common factor is the distributive law of multiplication, ab + ac = a(b + c).",
      root="math"),
  why("Why does the answer depend only on the TOTAL mass, not on how it is split between the blocks?",
      "Because at the limit F_max = f_k + (m₁ + m₂)a_max: the floor friction plus what it takes to accelerate the whole stack at the top block's limit.",
      "Both pieces contain only the total mass: f_k = μₖ(m₁ + m₂)g because the floor carries the whole stack, and a_max = μₛg does not depend on either mass.",
      "How the mass is split could only enter through the forces between the blocks, and those drop out when the two blocks' equations are added.",
      "They drop out because the grip on block 2 and the drag on block 1 are equal in size and opposite in direction.",
      "They are equal and opposite because they are the two halves of one interaction: Newton's third law.",
      root="newton3")],
 # Step 8: whole-system check, and why it is not enough alone
 [why("Why does treating both blocks as one system give F − f_k = (m₁ + m₂)a?",
      "Add block 1's equation (F − f_s − f_k = m₁a) to block 2's (f_s = m₂a).",
      "The f_s terms cancel, leaving F − f_k = (m₁ + m₂)a.",
      "They cancel because the grip on block 2 and the drag on block 1 are equal in size and opposite in direction.",
      "They are equal and opposite because they are the two halves of one interaction between the touching surfaces.",
      "The two halves of one contact interaction are always equal and opposite: Newton's third law.",
      root="newton3"),
  why("Why can the one-system equation not find F_max by itself?",
      "The one-system equation contains no f_s, because the friction between the blocks cancelled out of it.",
      "The limit on the push comes entirely from f_s reaching its maximum μₛm₂g.",
      "So the one-system equation is blind to whether the blocks grip or slip; it simply assumes they move together.",
      f"It would happily predict a = {sig(a_100)} m/s² for a {sig(F_100)} N push, which needs {sig(need_100)} N of grip, far beyond the {sig(fs_max)} N available.",
      "Only an equation for block 2 alone contains the grip, so only it can tell us the limit; whether real surfaces grip or slip is set by the measured friction rule.",
      root="friction-model")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Pick axes and split the stack into two objects",
  f"A lower block, [[m₁ = {sig(m1)} kg|given]], sits on the floor with a smaller block, [[m₂ = {sig(m2)} kg|given]], on top. A hand pushes only the [[lower block]] to the right with force F. We call right [[+x|law]] and up [[+y|law]]. We will look at [[each block on its own|warn]], because the question is about the grip between them.",
  r"+x = \text{direction of the push}, \qquad +y = \text{up}",
  what_if=[("If we chose left as +x", f"the push would be written −F and the accelerations would come out negative, but the largest push would still be {sig(F_closed, 4)} N in size."),
           ("If we only drew the stack as one object", "the friction between the blocks would cancel out of the equation, and we could not find when the top block starts to slide (step 8).")],
  measure=["Weigh each block on a kitchen scale: it reads the force needed to hold the block up, shown as a mass (force ÷ g).",
           "Compare each block with known masses on a pan balance: it measures mass directly, whatever the local g.",
           "Film from the side with a ruler in view; positions read from the video frames are distances along your chosen axis."]),

 step_w("Block 2: gravity, a push up, and a forward grip",
  f"Only two things act on the top block: Earth pulls it down with [[m₂g = {sig(W2)} N]], and block 1 touches it from below. Block 1 pushes it up with a normal force [[N = {sig(N12)} N]] (it doesn't move vertically), and drags it forward with [[static friction f_s|unknown]]. That friction is block 2's [[only horizontal force|warn]].",
  r"x:\ \unknown{f_s} = m_2 a_2 \qquad y:\ N - m_2 g = 0 \;\Rightarrow\; N = m_2 g = " + sig(N12) + r"\ \text{N}",
  what_if=[(f"If the top block were {sig(m2b)} kg instead of {sig(m2)} kg", f"the normal force would be {sig(N12_b)} N and the grip could reach {sig(fs_b)} N, twice as much, but it would also have twice the mass to accelerate."),
           ("If the surface between the blocks were perfectly slippery (μₛ = 0)", "block 2 would have no horizontal force at all; it would keep its velocity (stay put if it started at rest) while block 1 slid out from under it.")],
  measure=["Set block 2 on a level kitchen scale at rest: the scale reads how hard the block presses on it, its weight; resting on block 1 it presses just as hard, so block 1 must push up with that same force.",
           "Pull block 2 slowly sideways with a spring scale while block 1 is held still: the reading just before it slips is the maximum grip μₛN.",
           "Tilt block 1 with block 2 on it until block 2 starts to slide; the tangent of that angle is μₛ."]),

 step_w("Block 1: six forces, including the partners of block 2's",
  f"On the lower block act: the push [[F|given]] forward, its weight [[{sig(W1)} N]] down, the floor's upward push, the floor's friction backward, and block 2's reactions: [[down {sig(N12)} N]] and [[backward f_s|law]] (Newton's third law partners of step 2). Vertically nothing moves, so the floor pushes up with [[(m₁ + m₂)g = {sig(Ng)} N]].",
  r"y:\ N_g - m_1 g - \law{N} = 0 \;\Rightarrow\; N_g = (m_1+m_2)g = " + sig(Ng) + r"\ \text{N}",
  what_if=[("If we forgot block 2's downward push on block 1", f"we would get N_g = {sig(W1)} N instead of {sig(Ng)} N, and underestimate the floor's friction by {sig(100 * m2 / M, 3)}%."),
           ("If we put an extra 1 kg on top", f"the floor would push up with {sig(Ng_extra)} N, and the floor friction in step 4 would grow with it.")],
  measure=["Put the whole stack on a bathroom scale: it reads its own upward push on the stack, the total weight; while the stack slides, nothing moves vertically, so the floor pushes up just as hard.",
           "Put a force sensor between the hand and block 1: it reads F, the push on the lower block only.",
           "Slip a thin flat scale (or force-sensing pad) between the blocks: it reads how hard block 2 presses down on block 1, the third-law partner of the normal force on block 2."]),

 step_w("The floor's friction on block 1",
  f"Block 1 slides over the floor, so the floor's friction is [[kinetic|law]]: μₖ times the normal force. It points [[backward|warn]], against the sliding. With [[μₖ = {sig(muk)}|given]] it is [[f_k = {sig(fk)} N]].",
  r"\hl{f_k = \mu_k (m_1+m_2) g} = " + sig(muk) + r"\times" + sig(Ng) + "=" + sig(fk) + r"\ \text{N}",
  what_if=[(f"If the floor were rougher, μₖ = {sig(muk_hi)}", f"the floor friction would double to {sig(muk_hi * Ng)} N."),
           (f"If the floor were wet ice, μₖ ≈ {sig(muk_ice)}", f"the floor friction would drop to {sig(muk_ice * Ng)} N, almost nothing to overcome.")],
  measure=["Drag the stack at a steady speed with a spring scale: at steady speed the reading equals the floor's kinetic friction.",
           "Give the stack a shove and film it coasting; its slowing rate a gives μₖ = a ÷ g.",
           "Tilt a plank of floor material until the block slides down at a steady speed; then μₖ = tangent of the angle."],
  note="We assume the stack is already sliding; to start it from rest the push must first beat the floor's (usually larger) static friction."),

 step_w("Moving together sets a speed limit for the top block",
  f"Not slipping means both blocks have the [[same acceleration a|unknown]]. Block 2 gets all of it from friction, which can grow only to [[μₛN = {sig(fs_max)} N|law]]. So the top block's largest acceleration is [[a_max = μₛg = {sig(a_max)} m/s²|unknown]]. Its mass cancels.",
  r"a_1 = a_2 = a, \qquad f_s \le \mu_s m_2 g \;\Rightarrow\; \unknown{a_\text{max}} = \frac{\mu_s m_2 g}{m_2} = \mu_s g = " + sig(a_max) + r"\ \text{m/s}^2",
  what_if=[(f"If the blocks were stickier, μₛ = {sig(mus_hi)}", f"the top block could keep up with accelerations up to {sig(mus_hi * g)} m/s²."),
           ("If the whole experiment were on the Moon (g = 1.62 m/s²)", f"the grip would be weaker, and the limit would drop to {sig(mus * g_moon)} m/s²."),
           (f"If the top block were {sig(m2b)} kg", f"the limit would still be {sig(a_max)} m/s²: twice the grip, twice the mass.")],
  measure=["Tape a phone flat on block 1 and record its accelerometer while you slowly push harder: its horizontal reading at the moment block 2 starts to slip is a_max (the vertical axis also shows g, which you ignore).",
           "Film both blocks and track a mark on each: if the gap between the marks stays constant, they move together.",
           "Use an ultrasonic motion sensor: it reads distance against time, and the acceleration is how fast the slope of that graph (the speed) changes."]),

 step_w("Block 1's equation at the limit",
  f"For block 1: forward push minus the two backward frictions equals m₁a. At the limit, f_s = {sig(fs_max)} N and a = {sig(a_max)} m/s². So F must cover three things: the floor friction [[{sig(fk)} N]], block 2's backward drag [[{sig(fs_max)} N]], and accelerating block 1 itself, [[{sig(m1 * a_max)} N]].",
  r"F - f_s - f_k = m_1 a \;\Rightarrow\; F_\text{max} = f_k + \mu_s m_2 g + m_1 \mu_s g",
  what_if=[(f"If you push with {sig(F_30)} N", f"the blocks accelerate together at {sig(a_30)} m/s²; block 2 needs only {sig(need_30)} N of grip, less than the {sig(fs_max)} N available, so it holds."),
           (f"If you push with {sig(F_50)} N", f"moving together would need {sig(need_50)} N of grip on block 2, more than {sig(fs_max)} N, so the top block slips backward relative to block 1."),
           ("If we forgot block 2's backward drag on block 1", f"we would get {sig(fk + m1 * a_max)} N, too small by {sig(fs_max)} N.")],
  measure=["Pull block 1 with a spring scale and slowly increase the pull: the reading at the moment block 2 starts to slide is F_max.",
           "Use a force sensor and a motion sensor together: plot F against a and look for where the top block starts slipping.",
           "Mark block 2's position on block 1 with a pencil line; slipping shows up as the block leaving the line."]),

 step_w("The tidy answer",
  f"Putting the pieces together, the two μₛ terms combine into μₛ(m₁ + m₂)g, so every term has (m₁ + m₂)g in it. The largest push is [[F_max = (μₛ + μₖ)(m₁ + m₂)g = {sig(F_closed, 4)} N|unknown]]. It depends only on the [[total mass|law]].",
  r"\unknown{F_\text{max} = (\mu_s+\mu_k)(m_1+m_2)\,g} = (" + sig(mus) + "+" + sig(muk) + r")\times" + sig(M) + r"\times" + sig(g) + "=" + sig(F_closed, 4) + r"\ \text{N}",
  what_if=[("If both blocks were twice as heavy", f"F_max would double to {sig(F_double, 4)} N."),
           ("If the floor were frictionless (μₖ = 0)", f"F_max would be μₛ(m₁ + m₂)g = {sig(F_nofloor, 4)} N: just what it takes to give the whole stack the top block's limit acceleration."),
           ("If you swapped which block is heavier (m₁ = 2 kg, m₂ = 4 kg)", f"the answer would stay {sig((mus + muk) * (m2 + m1) * g, 4)} N, because only the total mass appears.")],
  measure=["Slowly increase the pull on a spring scale attached to block 1 and note the reading when block 2 first slips; compare with the formula.",
           "Repeat with different blocks of the same total mass: the slipping push should stay the same.",
           "Measure μₛ and μₖ separately (steps 2 and 4) and plug them in to predict F_max before testing."],
  note="Assumes dry-friction rules with constant μ, rigid blocks that do not tip, a level floor, a horizontal push and a stack already sliding forward. Real μ values often scatter by 10–20% from trial to trial, so measured F_max will scatter too."),

 step_w("Checking with the stack as one system",
  f"Treat both blocks as one object: the grip between them is [[internal|warn]] and cancels, leaving F − f_k = (m₁ + m₂)a. Putting in F_max gives a = [[{sig(a_whole)} m/s²]], exactly block 2's limit. But this equation alone [[cannot spot slipping|warn]]: it has no f_s in it.",
  r"F - f_k = (m_1+m_2)\,a \;\Rightarrow\; a = \frac{" + sig(F_closed, 4) + "-" + sig(fk) + "}{" + sig(M) + "} = " + sig(a_whole) + r"\ \text{m/s}^2",
  what_if=[(f"If you trusted only the whole-stack equation with a {sig(F_100)} N push", f"it predicts a = {sig(a_100)} m/s², but that would need {sig(need_100)} N of grip on block 2, while only {sig(fs_max)} N is available. In reality the top block slips."),
           (f"For a {sig(F_30)} N push", f"the whole-stack equation gives {sig(a_30)} m/s², and it is correct here, because the grip needed ({sig(need_30)} N) is within the limit.")],
  measure=["Measure the stack's acceleration with a phone accelerometer and compare with (F − f_k) ÷ (m₁ + m₂).",
           "Weigh the stack together on one scale to get m₁ + m₂ directly.",
           "Look at video of block 2: if it lags behind block 1, the one-system equation no longer applies."]),
]

exercise(
 "19-pushing-stacked-blocks", 19, "Pushing a stack of two blocks", "Newton's laws with friction (two bodies)",
 "PS.2.2 Worked Example: Pushing Stacked Blocks",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-2-newtons-laws/ps-2-2-worked-example-pushing-stacked-blocks/",
 "A block of mass m₂ rests on top of a heavier block of mass m₁, which slides on a floor. A horizontal push F acts on the lower block only. The grip between the blocks has static friction coefficient μₛ; the floor has kinetic friction coefficient μₖ with the lower block. What is the largest push for which the two blocks still move together, and why can't you find it by treating the stack as one object?",
 [("m₁", "mass of the lower (pushed) block", f"{sig(m1)} kg (our example)"),
  ("m₂", "mass of the upper block", f"{sig(m2)} kg (our example)"),
  ("μₛ", "static friction coefficient between the blocks", f"{sig(mus)} (our example)"),
  ("μₖ", "kinetic friction coefficient, floor and lower block", f"{sig(muk)} (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"F_\text{max} = (\mu_s+\mu_k)(m_1+m_2)\,g",
 "MIT's video solution adds the floor's kinetic friction μₖ(m₁ + m₂)g, the grip limit μₛm₂g and m₁ times the top block's limit acceleration μₛg; that sum equals our (μₛ + μₖ)(m₁ + m₂)g. The build also confirms it through the whole-stack equation and a stick/slip search.",
 course="8.01", verified="official",
)
