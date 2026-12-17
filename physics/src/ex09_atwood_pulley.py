import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# Example numbers (ours: MIT's solution is symbolic)
m1, m2, g = 2.0, 3.0, 9.8          # kg, kg, m/s^2  (m2 > m1)
R, M = 0.10, 1.0                   # pulley radius (m) and mass (kg)
I = 0.5 * M * R ** 2               # uniform solid disk about its centre

def acc(ma, mb, II, RR=R):
    """a for block b moving down / block a moving up."""
    return (mb - ma) * g * RR ** 2 / (II + (ma + mb) * RR ** 2)

a = acc(m1, m2, I)
alpha = a / R
T2 = m2 * (g - a)
T1 = m1 * (g + a)

# Check 1: the four original equations are all satisfied
check(m2 * g - T2, m2 * a, "block 2: m2 g - T2 = m2 a")
check(T1 - m1 * g, m1 * a, "block 1: T1 - m1 g = m1 a")
check((T2 - T1) * R, I * alpha, "pulley: (T2 - T1) R = I alpha")
check(a, R * alpha, "no-slip: a = R alpha")
# Check 2: energy method over a distance d (no forces of tension needed)
d = 1.0
v_energy = math.sqrt(2 * (m2 - m1) * g * d / (m1 + m2 + I / R ** 2))
check(v_energy ** 2, 2 * a * d, "energy: v^2 from energy = 2 a d")
# Check 3: massless pulley limit
check(acc(m1, m2, 0.0), (m2 - m1) * g / (m1 + m2), "I = 0 gives (m2-m1)g/(m1+m2)")

# Check 4: independent numerical simulation. The string is modelled as two very stiff
# springs (one each side) wrapped on a pulley that can spin; no-slip and equal-acceleration
# are NOT assumed -- they have to emerge.
def simulate(T_end=1.0, k=2e6, damp=2e3, dt=5e-6):
    y1 = y2 = th = 0.0; u1 = u2 = w = 0.0   # y1 up, y2 down, th turns side 2 down
    e1 = m1 * g / k; e2 = m2 * g / k        # start with the strings already stretched a little
    th0 = 0.0
    t = 0.0; Tsum1 = Tsum2 = 0.0; n = 0
    while t < T_end:
        ext1 = R * th - y1 + e1; ext2 = y2 - R * th + e2
        T1s = max(0.0, k * ext1 + damp * (R * w - u1))
        T2s = max(0.0, k * ext2 + damp * (u2 - R * w))
        u1 += (T1s - m1 * g) / m1 * dt
        u2 += (m2 * g - T2s) / m2 * dt
        w += (T2s - T1s) * R / I * dt
        y1 += u1 * dt; y2 += u2 * dt; th += w * dt
        t += dt
        if t > 0.5 * T_end: Tsum1 += T1s; Tsum2 += T2s; n += 1
    return y1, y2, R * th, Tsum1 / n, Tsum2 / n
s1, s2, srim, sT1, sT2 = simulate()
check(s2, 0.5 * a * 1.0 ** 2, "simulated drop of block 2 in 1 s = a t^2/2", rel=2e-3)
check(s1, 0.5 * a * 1.0 ** 2, "simulated rise of block 1 in 1 s = a t^2/2", rel=2e-3)
check(srim, 0.5 * a * 1.0 ** 2, "simulated rim travel in 1 s (no slip emerges)", rel=2e-3)
check(sT1, T1, "simulated average T1", rel=2e-3)
check(sT2, T2, "simulated average T2", rel=2e-3)

# What-if numbers
a0 = acc(m1, m2, 0.0); T0 = 2 * m1 * m2 * g / (m1 + m2)          # massless pulley
check(m1 * (g + a0), T0, "massless pulley: equal tensions")
I_hoop = M * R ** 2; a_hoop = acc(m1, m2, I_hoop)
a_big = acc(m1, m2, 0.5 * M * (2 * R) ** 2, 2 * R)                 # same disk mass, double radius
check(a_big, a, "uniform disk: radius cancels")
a_m2_4 = acc(m1, 4.0, I)
a_swap = acc(m2, m1, I)                                             # labels swapped: a negative
check(a_swap, -a, "swapped masses reverse the motion")
a_heavy_pulley = acc(m1, m2, 0.5 * 10 * R ** 2)
T1_w0, T2_w0 = m1 * g, m2 * g                                      # if a were zero
alpha_R2 = a / (2 * R)
t1s = math.sqrt(2 * d / a); t1s0 = math.sqrt(2 * d / a0)
KE_blocks = 0.5 * (m1 + m2) * v_energy ** 2; KE_pulley = 0.5 * I * (v_energy / R) ** 2
check(KE_blocks + KE_pulley, (m2 - m1) * g * d, "energy bookkeeping")
v_hoop = math.sqrt(2 * a_hoop * d); v0 = math.sqrt(2 * a0 * d)
support = T1 + T2 + M * g
check((m1 + m2 + M) * g - support, (m2 - m1) * a, "ceiling force: weight minus support = net downward momentum change rate")

# Measuring I with a small hanging mass (step 4 'measure'): the string tension is m_h (g - a_h), NOT m_h g.
m_h = 0.050                                   # kg, small test mass (our example)
a_h = m_h * g * R ** 2 / (I + m_h * R ** 2)   # what you would measure (frictionless axle)
I_from_test = m_h * (g - a_h) * R ** 2 / a_h
check(I_from_test, I, "hanging-mass test recovers I when tension = m(g - a)")
I_naive = m_h * g * R ** 2 / a_h              # the slip: using m g as the tension
naive_err = 100 * (I_naive / I - 1)
# Radius doubling with the same disk mass: I x4, needed alpha = a/R x1/2, lever arm x2 -> tension difference unchanged
check(4 * 0.5 / 2, 1.0, "4 x 1/2 / 2 = 1")
# numerical sum of m r^2 over thin rings of a uniform disk -> 1/2 M R^2 (step 4 why-chain)
_n = 100000
I_rings = sum((M / (math.pi * R ** 2)) * 2 * math.pi * ((i + 0.5) * R / _n) * (R / _n) * ((i + 0.5) * R / _n) ** 2 for i in range(_n))
check(I_rings, I, "disk I by summing rings", rel=1e-6)
drive = (m2 - m1) * g; eff_mass = m1 + m2 + I / R ** 2
check(drive / eff_mass, a, "a = driving force / effective mass")

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
# Each 'because' line explains the line before it (the first explains the claim).
W = [
 # 1. directions
 [why("Why must block 1 rise exactly as far as block 2 sinks?",
      "Because the two hanging parts of the string must always add up to the same length, so whatever one part gains the other loses.",
      "They add up to a fixed length because the total string length is fixed and the part wrapped on the pulley does not change.",
      "The wrapped part does not change because the axle stays in place and, with both sides hanging straight down, the string always touches the same half of the rim.",
      "The total length is fixed because we take the string not to stretch.",
      "Real strings stretch a little under load; 'does not stretch' is an idealisation that is very good for a stiff cord.",
      root="model"),
  why("Why does 'same distance' mean 'same acceleration'?",
      "Because the two blocks have moved the same distance at every instant, not just at the end, so their velocities, and then their accelerations, are equal at every instant.",
      "Equal distances at all times give equal velocities because velocity is the rate of change of that distance.",
      "Equal velocities at all times give equal accelerations because acceleration is the rate of change of velocity.",
      "Two quantities that are equal at every instant change at equal rates.",
      "So one letter, a, describes both accelerations.",
      root="def-acceleration"),
  why("Why may we use 'down' as positive for one block and 'up' for the other?",
      "Because each block has its own equation, each equation only needs one consistent choice inside it, and the choice itself is ours.",
      "The choice is ours because a positive direction is a label; nature does not supply one.",
      "Choosing down for block 2 and up for block 1 makes both displacements positive together.",
      "Then the string's constraint reads a₁ = a₂ instead of a₁ = −a₂.",
      "The only rule is to keep using the same choice for every force on that block afterwards.",
      root="def-coordinates"),
  why("Why does a wrong guess about which block sinks cost nothing?",
      "Because if the real motion is opposite to our guess, the same equations simply give a negative a, which means 'the other way'.",
      "They give it because all our equations are linear in a (a appears only to the first power), and a linear equation has exactly one solution, whatever its sign.",
      "The equations do not depend on the guess because none of our forces depends on which way things move: the axle is taken as frictionless and the air is neglected. (A friction force, which flips with the motion, would break this.)",
      "A negative a means the acceleration points opposite to the positive direction we chose.",
      f"Check: with the masses swapped the formula gives a = {sig(a_swap)} m/s², the same size, reversed.",
      root="math")],
 # 2. block 2
 [why("Why are gravity and the string the only forces on block 2?",
      "Because a force needs either contact or a field reaching across space, and the only contact is the string (plus air) while the only field that matters is gravity.",
      "The only thing touching block 2 is the string (and the air around it).",
      "The only field strong enough to matter is Earth's gravity: the block has no net charge and no magnets act on it.",
      "Air drag and buoyancy also act, but at these speeds they are far smaller than the block's weight.",
      "So we leave the air out; that is a simplification we chose, and it would fail for a feather or at high speeds.",
      root="model"),
  why(f"Why does gravity pull block 2 with {sig(m2 * g)} N?",
      f"Because gravity's pull is m₂g = {sig(m2)} kg × {sig(g)} m/s² = {sig(m2 * g)} N.",
      "It is m × g because, dropped with nothing else acting, the block would speed up by g each second, and by Newton's second law the force giving mass m that acceleration is m × g.",
      "This works for every mass because heavier objects are pulled harder in exact proportion to their mass.",
      "So all objects near Earth fall with the same g.",
      f"g = {sig(g)} m/s² is a measured value; it varies slightly over Earth's surface.",
      root="gravity-g"),
  why("Why is the equation m₂g − T₂ = m₂a?",
      "Because Newton's second law says net force = mass × acceleration, and for block 2 the net force (down positive) is m₂g − T₂ while its acceleration is the shared a.",
      "The net force is all the forces added, each with its sign along our chosen axis.",
      "Gravity points down, so it counts +m₂g; the string pulls up, so it counts −T₂, because we chose down as positive for block 2.",
      "The acceleration is the shared a because the block moves with the string (step 1).",
      "Forces add as arrows because each produces its own acceleration and the accelerations add.",
      root="newton2"),
  why(f"Why must T₂ be less than {sig(m2 * g)} N?",
      "Because block 2 speeds up downward, so m₂g − T₂ = m₂a must be positive, which needs T₂ < m₂g.",
      "m₂a is positive because a > 0 in block 2's down-positive equation when it speeds up downward.",
      "If the string pulled exactly as hard as gravity, the net force would be zero.",
      "Zero net force means zero acceleration, so the block could not speed up.",
      "That is Newton's second law: acceleration = net force ÷ mass.",
      root="newton2")],
 # 3. block 1
 [why("Why is the equation T₁ − m₁g = m₁a?",
      "Because Newton's second law says net force = mass × acceleration, and for block 1 (up positive) the net force is T₁ − m₁g while its acceleration is the same a.",
      "The string pulls up, so +T₁; gravity pulls down, so −m₁g, because we chose up as positive for block 1.",
      f"Gravity on block 1 is {sig(m1)} kg × {sig(g)} m/s² = {sig(m1 * g)} N.",
      "Block 1's upward acceleration is the same a as block 2's downward one because the string does not stretch (step 1).",
      "Forces add as arrows because each produces its own acceleration and the accelerations add.",
      root="newton2"),
  why(f"Why must T₁ be more than {sig(m1 * g)} N?",
      "Because block 1 speeds up upward, so T₁ − m₁g = m₁a is positive, which needs T₁ > m₁g.",
      "m₁a is positive because a > 0 in block 1's up-positive equation.",
      "A string pulling exactly m₁g would give zero net force.",
      "Zero net force would only hold block 1 still or keep it moving steadily; speeding up needs a net force pointing up.",
      "That is Newton's second law: acceleration = net force ÷ mass.",
      root="newton2"),
  why("Why may the two sides of the string pull with different tensions?",
      "Because the pulley must be spun up, which needs unequal pulls, and the pulley's grip on the string is what lets the tension change across it.",
      "It needs unequal pulls because speeding up a spin needs a net torque (τ = Iα, with I > 0 since the pulley's mass sits away from its axle), and the only torques come from the two string pulls; equal pulls give zero net torque.",
      "The tension can change across the pulley because, along the rim, the pulley's grip (static friction) pushes along the string.",
      "Without such a push, tension could not change along the string: for a massless piece of string the forces must add to zero, or a finite force would give it infinite acceleration.",
      "All of this is Newton's second law, applied to the pulley and to each bit of string.",
      root="newton2")],
 # 4. torque on the pulley
 [why("Why does each string pull make a torque T × R?",
      "Because torque is force × lever arm, and the lever arm of each string pull is exactly R.",
      "The lever arm is the perpendicular distance from the axle to the line of the force.",
      "Each side of the string leaves the rim along a tangent, and a tangent to a circle is perpendicular to the radius at that point.",
      f"So the perpendicular distance from the axle to the string's line is exactly the radius, R = {sig(R)} m. T₂ turns the pulley toward block 2 (+) and T₁ the other way (−), so the net torque is (T₂ − T₁)R.",
      "Torque is defined this way so that rotation obeys τ = Iα.",
      root="def-torque-inertia"),
  why("Why does gravity on the pulley make no torque?",
      "Because the total pull of gravity acts as if at the pulley's centre of mass, which is on the axle, so its lever arm is zero.",
      "It acts as if at the centre of mass because in uniform gravity each piece's pull is proportional to its mass, and the torques of those pulls add up to the torque of the total weight placed at the centre of mass.",
      "For a uniform disk, the centre of mass is at the geometric centre, by symmetry.",
      "The axle passes through that centre.",
      "A force whose line passes through the axle has zero lever arm, and force × 0 = 0.",
      root="def-torque-inertia"),
  why("Why does the axle's push make no torque?",
      "Because a frictionless axle can push only straight through the centre, and a force through the centre has zero lever arm.",
      "It can push only through the centre because without friction a surface can only push perpendicular to itself, and perpendicular to a round axle means along a radius.",
      "A force through the centre has zero lever arm, so zero torque.",
      "A real axle has a little friction, which acts along the axle surface and does make a small torque.",
      "We leave it out; that choice makes the measured a slightly smaller than the prediction.",
      root="model"),
  why(f"Why is I = ½MR² = {sig(I)} kg·m² for a uniform disk?",
      "Because adding up mass × distance² over thin rings gives (2M/R²) × (sum of r³·dr from 0 to R) = (2M/R²)(R⁴/4) = ½MR².",
      "Each thin ring at radius r, width dr, has mass (2M/R²) r·dr and all of it sits at distance r, so it adds (2M/R²) r³·dr.",
      "Its mass is that, because its area is 2πr·dr and the mass per area is M/(πR²).",
      "We add mass × distance² because that is the definition of the moment of inertia.",
      f"The sum of r³·dr from 0 to R is R⁴/4 by integration. Numbers: ½ × {sig(M)} × {sig(R ** 2)} = {sig(I)} kg·m² (the build checks this by summing {_n} rings).",
      root="math-calculus"),
  why("Why is net torque = I × α?",
      "Because adding up, over every piece of the pulley, the torque that piece needs, dm·r²·α, gives (sum of dm·r²) × α = Iα.",
      "Each piece needs torque r × (force along its path) = r × dm·rα = dm·r²·α.",
      "The force along its path is dm × rα by Newton's second law, because the piece's speed along its circle grows by rα each second.",
      "Its speed along the circle is rω because an arc of angle θ at radius r has length rθ.",
      "Only outside torques survive the sum: forces between pieces come in equal and opposite pairs along the line joining them, so their torques cancel, and force parts pointing toward the axle have no lever arm.",
      root="newton2")],
 # 5. no slip
 [why("Why does the rim move exactly as far as the string?",
      "Because where the string touches the rim the two do not slide over each other, so the touching points move together.",
      "So each bit of string travels the same distance as the rim point it is touching.",
      "The string's travel is the blocks' travel, so rim travel = block travel.",
      "They do not slide because the string is pressed into the groove and static friction grips it.",
      "'Does not slip' is an assumption: it holds only when that grip is strong enough.",
      root="model"),
  why("Why is the rim's travel R × θ, and so a = Rα?",
      "Because an arc of angle θ (in radians) on a circle of radius R has length Rθ, and taking rates of change twice turns Rθ into Rω and then Rα.",
      "Arc = Rθ because an angle in radians is defined as arc length ÷ radius.",
      "This holds at every moment as the pulley turns.",
      "Taking the rate of change of both sides (R does not change) gives speed v = Rω; again, a = Rα.",
      "Equal quantities at every instant have equal rates of change.",
      root="math-calculus"),
  why("Why do four equations let us find all four unknowns?",
      "Because each independent equation lets us remove one unknown, so four of them reduce the problem to one linear equation in one unknown.",
      "We have four unknowns: a, α, T₁ and T₂.",
      "Each equation lets us express one unknown in terms of the others, and substituting it removes that unknown from the rest.",
      "After three such steps one linear equation with one unknown is left, and it has exactly one solution.",
      "Then we work backwards to get the other three.",
      root="math")],
 # 6. solve for a
 [why("Why do the tensions cancel when we add the equations?",
      "Because T₂ appears once with + and once with −, and so does T₁, in the sum (T₂ − T₁) + (m₂g − T₂) + (T₁ − m₁g).",
      "Those three left sides come from the pulley equation, rewritten with α = a/R as T₂ − T₁ = (I/R²)a, and the two block equations.",
      "So adding them leaves (m₂ − m₁)g = (I/R² + m₂ + m₁)a.",
      "The signs are opposite because each tension pulls one way on its block and the other way (as a torque) on the pulley.",
      "Adding true equations side by side gives a true equation, so nothing was lost.",
      root="math"),
  why("Why does (m₂ − m₁)g = (m₁ + m₂ + I/R²)a make physical sense?",
      "Because it is Newton's second law for the whole system: net driving force = (total effective mass) × a.",
      f"The left side is gravity's net pull: {sig(m2 * g)} N on block 2 minus {sig(m1 * g)} N on block 1 = {sig(drive)} N; block 1's weight counts against the motion because block 1 is being lifted.",
      "The right side lists what must be accelerated: both blocks (m₁ + m₂), and the pulley, which acts like an extra mass I/R².",
      f"The pulley acts like a mass I/R² = {sig(I / R ** 2)} kg because, to give the string acceleration a, it needs a tension difference T₂ − T₁ = Iα/R = (I/R²)a: exactly what an extra mass I/R² riding with the string would need.",
      f"That is less than the pulley's {sig(M)} kg because much of its mass is nearer the axle than the rim and moves slower than the string (for a uniform disk, I/R² = ½M).",
      root="newton2"),
  why(f"Why is a = {sig(a, 4)} m/s²?",
      f"Because a = driving force ÷ effective mass = {sig(drive)} ÷ {sig(eff_mass)} = {sig(a, 4)} m/s².",
      f"Driving force: (m₂ − m₁)g = {sig(m2 - m1)} × {sig(g)} = {sig(drive)} N.",
      f"Effective mass: m₁ + m₂ + I/R² = {sig(m1)} + {sig(m2)} + {sig(I / R ** 2)} = {sig(eff_mass)} kg.",
      "Multiplying top and bottom by R² gives MIT's form (m₂ − m₁)gR²/(I + (m₁ + m₂)R²); same number.",
      "Units: newtons ÷ kilograms = (kg·m/s²) ÷ kg = m/s², an acceleration, as it should be.",
      root="math"),
  why("Why can a never reach g, however heavy block 2 is?",
      "Because a = g × (m₂ − m₁)/(m₁ + m₂ + I/R²), and that fraction is always less than 1.",
      "It is less than 1 because the top, m₂ − m₁, is less than m₂, while the bottom is more than m₂.",
      "The top is less than m₂ and the bottom more than m₂ because m₁ > 0 (and I/R² ≥ 0).",
      "A smaller number divided by a bigger one is less than 1.",
      "Physically, the string always holds block 2 back a little.",
      root="math")],
 # 7. tensions
 [why(f"Why is T₂ = {sig(T2, 4)} N?",
      f"Because block 2's equation rearranges to T₂ = m₂(g − a) = {sig(m2)} × {sig(g - a, 4)} = {sig(T2, 4)} N.",
      "m₂g − T₂ = m₂a gives T₂ = m₂g − m₂a = m₂(g − a), by doing the same to both sides.",
      f"g − a = {sig(g)} − {sig(a, 4)} = {sig(g - a, 4)} m/s².",
      f"That is less than its weight, {sig(m2 * g)} N, as step 2 said it must be.",
      "The equation we rearranged is Newton's second law for block 2.",
      root="newton2"),
  why(f"Why is T₁ = {sig(T1, 4)} N?",
      f"Because block 1's equation rearranges to T₁ = m₁(g + a) = {sig(m1)} × {sig(g + a, 4)} = {sig(T1, 4)} N.",
      "T₁ − m₁g = m₁a gives T₁ = m₁g + m₁a = m₁(g + a), by doing the same to both sides.",
      f"g + a = {sig(g)} + {sig(a, 4)} = {sig(g + a, 4)} m/s².",
      f"That is more than its weight, {sig(m1 * g)} N, as step 3 said it must be.",
      "The equation we rearranged is Newton's second law for block 1.",
      root="newton2"),
  why(f"Why must T₂ − T₁ be exactly {sig(T2 - T1, 3)} N?",
      f"Because the pulley needs a net torque Iα = {sig(I * alpha, 3)} N·m to spin up, and the only torques are the two string pulls, each with lever arm R: (T₂ − T₁) × {sig(R)} m = {sig(I * alpha, 3)} N·m.",
      f"It spins up at α = a/R = {sig(alpha, 4)} rad/s² (no slip, step 5).",
      f"That needs a torque because I = {sig(I)} kg·m² is not zero, and torque = Iα.",
      f"Dividing by R: T₂ − T₁ = {sig(I * alpha / R, 3)} N.",
      "The block equations, solved separately, give the same difference: a check that all four equations agree.",
      root="newton2"),
  why(f"Why does the ceiling hold up less ({sig(support, 4)} N) than the total weight ({sig((m1 + m2 + M) * g, 4)} N)?",
      f"Because the whole hanging system gains downward momentum at (m₂ − m₁)a = {sig((m2 - m1) * a, 3)} kg·m/s each second, so the net outside force on it must point down by that much: weight − support = {sig((m2 - m1) * a, 3)} N.",
      "Net outside force = rate of change of the system's total momentum, by Newton's second law for the whole system.",
      "Block 2 gains downward momentum at m₂a per second; block 1 gains upward momentum at m₁a per second; the difference is the net.",
      "The pulley adds nothing: a body spinning about a fixed centre has zero total momentum, because opposite sides move in opposite directions.",
      "Inside forces (string tensions) cancel in the total because they come in equal and opposite pairs.",
      root="newton2")],
 # 8. energy check
 [why(f"Why does the system gain exactly (m₂ − m₁)gd = {sig((m2 - m1) * g * d)} J of motion energy?",
      f"Because gravity's net work is m₂gd − m₁gd = {sig((m2 - m1) * g * d)} J, and in our model nothing else adds or removes energy, so all of it must appear as kinetic energy.",
      f"Gravity's work is +m₂gd = {sig(m2 * g * d)} J on block 2 (pulled down, moves down) and −m₁gd = {sig(-m1 * g * d)} J on block 1 (pulled down, moves up).",
      "Nothing else removes energy because of our assumptions: the string is massless (holds no kinetic energy), does not stretch (stores no spring energy) and does not slip on the rim (no sliding friction to make heat), so it only passes work from one part to another.",
      "The axle does not move and is assumed frictionless, so it does no work, and air drag is neglected; a real axle would turn a little energy into heat.",
      "With no other way in or out, energy conservation says the net work by gravity equals the total kinetic energy gained.",
      root="energy-conservation"),
  why("Why is the spinning pulley's energy ½Iω²?",
      "Because adding up the kinetic energy ½·dm·(rω)² of every piece gives ½ × (sum of dm·r²) × ω² = ½Iω².",
      "Each piece, mass dm at distance r, moves at speed rω, so its kinetic energy is ½·dm·r²·ω².",
      "Every piece has the same ω, so ω² can be taken outside the sum.",
      "The sum of dm·r² is exactly what we defined as I in step 4.",
      "Each piece's energy is ½mv² by the definition of kinetic energy.",
      root="def-torque-inertia"),
  why("Why must v² = 2ad if the force method is right?",
      "Because the acceleration is constant, and starting from rest at constant a, d = v²/(2a).",
      "a is constant because all the forces are constant (weights, and tensions fixed by the equations).",
      "d = v²/(2a) because v = at and d = ½at²; putting t = v/a into the second gives d = ½a(v/a)².",
      "d = ½at² because the speed grows steadily from 0 to at, averaging ½at, over time t.",
      f"With our a: 2 × {sig(a, 4)} × {sig(d)} = {sig(2 * a * d, 4)} m²/s², the same as the energy method.",
      root="math-calculus"),
  why("Why does the agreement between the two methods give real confidence?",
      "Because the energy method never uses T₁, T₂ or the torque equation, so a slip in solving those four equations would not be repeated there.",
      "Yet both methods come from the same law, so if both are done correctly they must agree.",
      "They come from the same law because the work-energy idea is itself Newton's second law added up along the path.",
      "So disagreement would point to a slip, and agreement means this test found none.",
      "It cannot catch a wrong assumption shared by both (for example, ignoring axle friction).",
      root="newton2")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)
steps = [
 step_w("Choose a direction for each block so that one 'a' fits both",
  f"The heavier block [[m₂ = {sig(m2)} kg|given]] will sink and the lighter [[m₁ = {sig(m1)} kg|given]] will rise. The string does not stretch, so if block 2 goes down 1 cm, block 1 must go up 1 cm. To make that automatic we call [[down positive for block 2|law]] and [[up positive for block 1|law]]. Then both blocks have the [[same acceleration a|unknown]], one unknown instead of two.",
  r"\text{block 2: down} = +,\quad \text{block 1: up} = + \;\Rightarrow\; \unknown{a_1 = a_2 = a}",
  what_if=[("If we used 'up is positive' for both blocks", f"we would have a₁ = −a₂ and an extra minus sign in every equation. The final answer would read a₂ = {sig(-a)} m/s² (the minus just means 'downward'). Same physics, more chances to slip up."),
           (f"If the masses were the other way round (m₁ = {sig(m2)} kg, m₂ = {sig(m1)} kg)", f"the formula would give a = {sig(a_swap)} m/s². The minus sign tells us our guess was backwards: block 2 actually rises. A wrong guess costs nothing; the sign corrects it.")],
  measure=["Hang the setup, put a ruler beside each block, and film it: both blocks move the same distance in the same time.",
           "Tie a small flag to the string and mark its position on the pulley rim: rim and blocks all move the same distance.",
           "A rotary motion sensor on the pulley axle reports the string's travel directly."],
  note=f"Assumptions: the string is massless, does not stretch, and does not slip on the pulley; the axle has no friction; the pulley is a uniform disk of mass {sig(M)} kg (our example), so I = ½MR²."),

 step_w("Newton's second law for the sinking block",
  f"Two forces act on block 2: gravity [[m₂g = {sig(m2 * g)} N|given]] pulling down (our + direction) and the string tension [[T₂|unknown]] pulling up (−). Net force = mass × acceleration, so [[m₂g − T₂ = m₂a|law]]. Notice T₂ must be [[less than|warn]] {sig(m2 * g)} N, otherwise the block could not speed up downwards.",
  r"\law{m_2 g - \unknown{T_2} = m_2\,\unknown{a}} \qquad " + sig(m2 * g) + r" - T_2 = " + sig(m2) + r"\,a",
  what_if=[("If T₂ were exactly m₂g", f"the net force would be zero and block 2 would not accelerate at all: a = 0. That only happens if the masses balance."),
           ("If m₂ were 4 kg", f"gravity on it becomes {sig(4 * g)} N, and the final acceleration rises to {sig(a_m2_4)} m/s² (from {sig(a)} m/s²).")],
  measure=["Weigh block 2 on a kitchen scale and multiply by g = 9.8 m/s² to get m₂g.",
           "Splice a small spring scale (or a wireless force sensor) into the string just above block 2 to read T₂ while it moves.",
           f"Time block 2's fall over 1 m with a stopwatch: a = 2 × 1 m ÷ t². Expect about {sig(t1s)} s."]),

 step_w("Newton's second law for the rising block",
  f"Block 1 feels tension [[T₁|unknown]] pulling up (+) and gravity [[m₁g = {sig(m1 * g)} N|given]] pulling down (−). So [[T₁ − m₁g = m₁a|law]]. Here T₁ must be [[more than|warn]] {sig(m1 * g)} N, because block 1 is speeding up upwards. We write a separate tension T₁ for this side on purpose: with a heavy pulley the two sides [[need not pull equally|warn]].",
  r"\law{\unknown{T_1} - m_1 g = m_1\,\unknown{a}} \qquad T_1 - " + sig(m1 * g) + r" = " + sig(m1) + r"\,a",
  what_if=[("If the system were held still (a = 0)", f"T₁ would be just {sig(T1_w0)} N and T₂ {sig(T2_w0)} N; the tensions differ by {sig(T2_w0 - T1_w0)} N, and it is the hand (or friction) holding the pulley that balances that."),
           ("If we had assumed one tension T for both sides", f"the pulley equation would become (T − T)R = 0 = Iα, forcing α = 0 and so a = 0. But then block 2 needs T = {sig(m2 * g)} N and block 1 needs T = {sig(m1 * g)} N at the same time: a contradiction. A massive pulley could never start turning. That is why two tensions are needed.")],
  measure=["A force sensor in the string above block 1 reads T₁ directly.",
           "Weigh block 1 to get m₁g.",
           "Film block 1 against a ruler and fit position vs time to y = ½at² (starting from rest): the t² coefficient is a/2."]),

 step_w("Torque on the pulley: what makes it spin faster",
  f"Each string side pulls on the rim at distance [[R = {sig(R)} m|given]] from the axle, so it makes a torque (force × lever arm). T₂ tries to turn the pulley toward block 2 (+), T₁ the other way (−). Gravity on the pulley and the push of the axle act [[at the centre|warn]], so their lever arm is zero and they make no torque. Net torque = moment of inertia × angular acceleration: [[(T₂ − T₁)R = I α|law]], with [[I = ½MR² = {sig(I)} kg·m²|given]].",
  r"\law{(\unknown{T_2}-\unknown{T_1})\,R = I\,\unknown{\alpha}}, \qquad I = \tfrac12 M R^2 = " + sig(I) + r"\ \text{kg}\cdot\text{m}^2",
  what_if=[(f"If the pulley were a hoop of the same mass (I = MR² = {sig(I_hoop)} kg·m²)", f"it would resist spinning twice as much, and the acceleration would drop from {sig(a)} to {sig(a_hoop)} m/s²."),
           (f"If the disk pulley were twice as wide (R = {sig(2 * R)} m, same {sig(M)} kg mass)", f"I would be 4 times larger, but the needed α = a/R halves and the lever arm doubles: the tension difference (T₂ − T₁) = Iα/R is multiplied by 4 × ½ ÷ 2 = 1, so it does not change. So for a uniform disk the radius cancels and a stays {sig(a_big)} m/s²."),
           (f"If the pulley were 10 times heavier ({sig(10 * M)} kg disk)", f"a would fall to {sig(a_heavy_pulley)} m/s²: a lot of the falling block's pull now goes into spinning the pulley.")],
  measure=["Weigh the pulley and measure its radius with calipers, then use I = ½MR² (only valid if it really is a uniform solid disk).",
           f"Measure I directly: wrap a string round the pulley alone, hang a small known mass m (say {sig(m_h * 1000)} g), time its fall to get a, then I = m(g − a)R²/a. The string tension is m(g − a), not mg; using mg would overstate I by {sig(naive_err, 2)}% here. Axle friction makes this a slight overestimate.",
           "Read the torque from the strings: force sensors in both sides (step 7) give the net torque (T₂ − T₁)R; divide by α from a rotary sensor to get I."]),

 step_w("Link the spin to the blocks: the string does not slip",
  f"If the string does not slide on the rim, a point on the rim moves exactly as far as the string. Rim distance = R × angle, so rim speed = Rω and rim acceleration = Rα. That must equal the blocks' acceleration: [[a = Rα|law]]. This gives us our fourth equation, so now we have [[4 equations for 4 unknowns]] (a, α, T₁, T₂).",
  r"\law{\unknown{a} = R\,\unknown{\alpha}} \;\Rightarrow\; \alpha = \frac{a}{R}",
  what_if=[(f"If R were {sig(2 * R)} m with the same a", f"α would halve: {sig(alpha)} rad/s² becomes {sig(alpha_R2)} rad/s². A bigger wheel turns slower for the same string speed."),
           ("If the string slipped on the rim", "a = Rα would be false; we would need the kinetic friction force between string and pulley instead. Real pulleys use grooves or rough surfaces to prevent this.")],
  measure=["Put a piece of tape on the rim and count turns while block 2 falls 1 m: you should count 1 m ÷ (2π × " + sig(R) + " m) = " + sig(d / (2 * math.pi * R)) + " turns.",
           "A photogate looking through the pulley's spokes counts how fast it spins; compare with the block's speed ÷ R.",
           "Make a chalk mark across string and rim: if the marks stay lined up, there is no slip."]),

 step_w("Solve the four equations for a",
  f"Rewrite the pulley equation using α = a/R: T₂ − T₁ = (I/R²)a. Now [[add]] the three force equations (block 2, block 1, pulley): the tensions [[cancel|law]] because each appears once with + and once with −. What remains: (m₂ − m₁)g = (m₁ + m₂ + I/R²)a. So a = [[{sig(a, 4)} m/s²|unknown]].",
  r"\unknown{a} = \frac{(m_2-m_1)\,g\,R^2}{I + (m_1+m_2)R^2} = \frac{" + sig(m2 - m1) + r"\times" + sig(g) + r"\times" + sig(R ** 2) + r"}{" + sig(I) + r" + " + sig(m1 + m2) + r"\times" + sig(R ** 2) + r"} = " + sig(a, 4) + r"\ \text{m/s}^2",
  what_if=[("If the pulley had no mass (I = 0)", f"a = (m₂ − m₁)g/(m₁ + m₂) = {sig(a0, 4)} m/s². The real pulley slows things by {sig(100 * (1 - a / a0))}%."),
           ("If the masses were equal", "the top line (m₂ − m₁) is zero, so a = 0: nothing moves, whatever the pulley is like."),
           ("If m₂ were enormous compared with m₁ and the pulley", f"a would get closer and closer to g = {sig(g)} m/s² but never reach it.")],
  measure=[f"Time block 2 dropping 1 m from rest: a = 2 × 1 m ÷ t². Expect t = {sig(t1s)} s (it would be {sig(t1s0)} s with a massless pulley).",
           f"Phone accelerometer taped to block 2: its vertical reading drops from g = {sig(g)} m/s² at rest to g − a = {sig(g - a)} m/s² while falling; the drop is a.",
           "Ultrasonic motion sensor under block 2: the slope of its velocity graph is a."],
  note="The 'I/R²' term acts like extra mass the falling block has to drag along: here " + sig(I / R ** 2) + " kg."),

 step_w("Find the two tensions and see why they differ",
  f"Put a back into the block equations: [[T₂ = m₂(g − a) = {sig(T2, 4)} N|unknown]] and [[T₁ = m₁(g + a) = {sig(T1, 4)} N|unknown]]. The difference, {sig(T2 - T1, 3)} N, is exactly what is needed to give the pulley its angular acceleration: (T₂ − T₁) = Iα/R = {sig(I * alpha / R, 3)} N. [[Different tensions are what spin the pulley up|law]].",
  r"\unknown{T_2} = " + sig(T2, 4) + r"\ \text{N},\quad \unknown{T_1} = " + sig(T1, 4) + r"\ \text{N},\quad T_2 - T_1 = \frac{I a}{R^2} = " + sig(T2 - T1, 3) + r"\ \text{N}",
  what_if=[("If the pulley were massless", f"both tensions would be equal at {sig(T0, 4)} N."),
           ("If the pulley were a hoop instead of a disk", f"the difference would grow to {sig(I_hoop * a_hoop / R ** 2, 3)} N, because a hoop needs more torque to spin up."),
           ("If you hung the whole thing from a spring scale", f"the ceiling would feel T₁ + T₂ + Mg = {sig(support, 4)} N, less than the {sig((m1 + m2 + M) * g, 4)} N total weight, because the blocks are accelerating (one up, one down, unequal masses).")],
  measure=["Two force sensors, one in each side of the string, read T₁ and T₂ at the same time.",
           "Hang the pulley's axle from a hanging scale: it reads T₁ + T₂ + Mg.",
           "Compare string stretch on each side (for a slightly elastic cord): more stretch means more tension."]),

 step_w("Independent check with energy",
  f"Forget forces. Let block 2 fall [[d = {sig(d)} m|given]] from rest. Gravity's work: block 2 loses m₂gd = {sig(m2 * g * d)} J of height energy, block 1 gains m₁gd = {sig(m1 * g * d)} J. The net [[{sig((m2 - m1) * g * d)} J|law]] becomes motion: ½(m₁ + m₂)v² for the blocks plus ½Iω² for the pulley, with ω = v/R. Solving gives v = [[{sig(v_energy, 4)} m/s]], and indeed v² = 2ad = {sig(2 * a * d, 4)} m²/s². Both methods agree.",
  r"(m_2-m_1)g\,d = \tfrac12(m_1+m_2)v^2 + \tfrac12 I\left(\tfrac{v}{R}\right)^2 \;\Rightarrow\; v^2 = " + sig(v_energy ** 2, 4) + r" = 2ad\ \checkmark",
  what_if=[("Where the energy goes", f"blocks get {sig(KE_blocks, 4)} J, the spinning pulley {sig(KE_pulley, 4)} J ({sig(100 * KE_pulley / (KE_blocks + KE_pulley))}%)."),
           ("With a hoop pulley", f"the speed after 1 m would be {sig(v_hoop, 4)} m/s; with a massless pulley {sig(v0, 4)} m/s."),
           (f"If d were {sig(4 * d)} m", f"the speed would double to {sig(2 * v_energy, 4)} m/s, because v grows with √d.")],
  measure=["Photogate at 1 m below the start: the time a 2 cm card blocks the beam gives v = 0.02 m ÷ time.",
           "Measure the drop height with a tape measure and the final speed with a video: compare ½mv² totals with the height energy lost.",
           "Rotary motion sensor: read ω after the fall and check v = ωR."],
  note="Independent check in the build: a time-stepping simulation where the string is two stiff springs and no-slip is not assumed gives the same distances and tensions to within 0.2%. Real axles have some friction, which would make the measured a a little smaller."),
]

exercise(
 "09-atwood-machine-heavy-pulley", 9, "Atwood machine with a heavy pulley", "Rotation and torque",
 "31.4 Worked Example: Atwood Machine",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-10-rotational-motion/31-4-worked-example-atwood-machine/",
 "Two blocks of different mass hang from the two ends of a light string draped over a pulley that hangs from the ceiling. The pulley has real mass, so it takes effort to make it spin, and the string grips it without slipping. Find how fast the blocks accelerate.",
 [("m₁", "lighter block", f"{sig(m1)} kg (our example)"),
  ("m₂", "heavier block", f"{sig(m2)} kg (our example)"),
  ("R", "pulley radius", f"{sig(R)} m (our example)"),
  ("I", "pulley moment of inertia (uniform 1 kg disk, ½MR²)", f"{sig(I)} kg·m² (our example)"),
  ("g", "gravity", f"{sig(g)} m/s²")],
 steps,
 r"a = \frac{(m_2-m_1)\,g\,R^2}{I + (m_1+m_2)R^2} = " + sig(a, 4) + r"\ \text{m/s}^2",
 f"MIT's solution gets a = (m₂ − m₁)gR²/(I + (m₁ + m₂)R²) and notes that I = 0 gives the familiar (m₂ − m₁)g/(m₁ + m₂); our numbers ({sig(a, 4)} m/s²) come from that same formula and are confirmed by an energy calculation and a spring-string simulation in the build.",
)
