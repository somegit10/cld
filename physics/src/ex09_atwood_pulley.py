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
steps = [
 step("Choose a direction for each block so that one 'a' fits both",
  f"The heavier block [[m₂ = {sig(m2)} kg|given]] will sink and the lighter [[m₁ = {sig(m1)} kg|given]] will rise. The string does not stretch, so if block 2 goes down 1 cm, block 1 must go up 1 cm. To make that automatic we call [[down positive for block 2|law]] and [[up positive for block 1|law]]. Then both blocks have the [[same acceleration a|unknown]], one unknown instead of two.",
  r"\text{block 2: down} = +,\quad \text{block 1: up} = + \;\Rightarrow\; \unknown{a_1 = a_2 = a}",
  what_if=[("If we used 'up is positive' for both blocks", f"we would have a₁ = −a₂ and an extra minus sign in every equation. The final answer would read a₂ = {sig(-a)} m/s² (the minus just means 'downward'). Same physics, more chances to slip up."),
           (f"If the masses were the other way round (m₁ = {sig(m2)} kg, m₂ = {sig(m1)} kg)", f"the formula would give a = {sig(a_swap)} m/s². The minus sign tells us our guess was backwards: block 2 actually rises. A wrong guess costs nothing; the sign corrects it.")],
  measure=["Hang the setup, put a ruler beside each block, and film it: both blocks move the same distance in the same time.",
           "Tie a small flag to the string and mark its position on the pulley rim: rim and blocks all move the same distance.",
           "A rotary motion sensor on the pulley axle reports the string's travel directly."],
  note=f"Assumptions: the string is massless, does not stretch, and does not slip on the pulley; the axle has no friction; the pulley is a uniform disk of mass {sig(M)} kg (our example), so I = ½MR²."),

 step("Newton's second law for the sinking block",
  f"Two forces act on block 2: gravity [[m₂g = {sig(m2 * g)} N|given]] pulling down (our + direction) and the string tension [[T₂|unknown]] pulling up (−). Net force = mass × acceleration, so [[m₂g − T₂ = m₂a|law]]. Notice T₂ must be [[less than|warn]] {sig(m2 * g)} N, otherwise the block could not speed up downwards.",
  r"\law{m_2 g - \unknown{T_2} = m_2\,\unknown{a}} \qquad " + sig(m2 * g) + r" - T_2 = " + sig(m2) + r"\,a",
  what_if=[("If T₂ were exactly m₂g", f"the net force would be zero and block 2 would not accelerate at all: a = 0. That only happens if the masses balance."),
           ("If m₂ were 4 kg", f"gravity on it becomes {sig(4 * g)} N, and the final acceleration rises to {sig(a_m2_4)} m/s² (from {sig(a)} m/s²).")],
  measure=["Weigh block 2 on a kitchen scale and multiply by g = 9.8 m/s² to get m₂g.",
           "Splice a small spring scale (or a wireless force sensor) into the string just above block 2 to read T₂ while it moves.",
           f"Time block 2's fall over 1 m with a stopwatch: a = 2 × 1 m ÷ t². Expect about {sig(t1s)} s."]),

 step("Newton's second law for the rising block",
  f"Block 1 feels tension [[T₁|unknown]] pulling up (+) and gravity [[m₁g = {sig(m1 * g)} N|given]] pulling down (−). So [[T₁ − m₁g = m₁a|law]]. Here T₁ must be [[more than|warn]] {sig(m1 * g)} N, because block 1 is speeding up upwards. We write a separate tension T₁ for this side on purpose: with a heavy pulley the two sides [[need not pull equally|warn]].",
  r"\law{\unknown{T_1} - m_1 g = m_1\,\unknown{a}} \qquad T_1 - " + sig(m1 * g) + r" = " + sig(m1) + r"\,a",
  what_if=[("If the system were held still (a = 0)", f"T₁ would be just {sig(T1_w0)} N and T₂ {sig(T2_w0)} N; the tensions differ by {sig(T2_w0 - T1_w0)} N, and it is the hand (or friction) holding the pulley that balances that."),
           ("If we had assumed one tension T for both sides", f"the pulley equation would become (T − T)R = 0 = Iα, forcing α = 0 and so a = 0. But then block 2 needs T = {sig(m2 * g)} N and block 1 needs T = {sig(m1 * g)} N at the same time: a contradiction. A massive pulley could never start turning. That is why two tensions are needed.")],
  measure=["A force sensor in the string above block 1 reads T₁ directly.",
           "Weigh block 1 to get m₁g.",
           "Film block 1 against a ruler and fit position vs time to y = ½at² (starting from rest): the t² coefficient is a/2."]),

 step("Torque on the pulley: what makes it spin faster",
  f"Each string side pulls on the rim at distance [[R = {sig(R)} m|given]] from the axle, so it makes a torque (force × lever arm). T₂ tries to turn the pulley toward block 2 (+), T₁ the other way (−). Gravity on the pulley and the push of the axle act [[at the centre|warn]], so their lever arm is zero and they make no torque. Net torque = moment of inertia × angular acceleration: [[(T₂ − T₁)R = I α|law]], with [[I = ½MR² = {sig(I)} kg·m²|given]].",
  r"\law{(\unknown{T_2}-\unknown{T_1})\,R = I\,\unknown{\alpha}}, \qquad I = \tfrac12 M R^2 = " + sig(I) + r"\ \text{kg}\cdot\text{m}^2",
  what_if=[(f"If the pulley were a hoop of the same mass (I = MR² = {sig(I_hoop)} kg·m²)", f"it would resist spinning twice as much, and the acceleration would drop from {sig(a)} to {sig(a_hoop)} m/s²."),
           (f"If the disk pulley were twice as wide (R = {sig(2 * R)} m, same {sig(M)} kg mass)", f"I would be 4 times larger, but the needed α = a/R halves and the lever arm doubles: the tension difference (T₂ − T₁) = Iα/R is multiplied by 4 × ½ ÷ 2 = 1, so it does not change. So for a uniform disk the radius cancels and a stays {sig(a_big)} m/s²."),
           (f"If the pulley were 10 times heavier ({sig(10 * M)} kg disk)", f"a would fall to {sig(a_heavy_pulley)} m/s²: a lot of the falling block's pull now goes into spinning the pulley.")],
  measure=["Weigh the pulley and measure its radius with calipers, then use I = ½MR² (only valid if it really is a uniform solid disk).",
           f"Measure I directly: wrap a string round the pulley alone, hang a small known mass m (say {sig(m_h * 1000)} g), time its fall to get a, then I = m(g − a)R²/a. The string tension is m(g − a), not mg; using mg would overstate I by {sig(naive_err, 2)}% here. Axle friction makes this a slight overestimate.",
           "Read the torque from the strings: force sensors in both sides (step 7) give the net torque (T₂ − T₁)R; divide by α from a rotary sensor to get I."]),

 step("Link the spin to the blocks: the string does not slip",
  f"If the string does not slide on the rim, a point on the rim moves exactly as far as the string. Rim distance = R × angle, so rim speed = Rω and rim acceleration = Rα. That must equal the blocks' acceleration: [[a = Rα|law]]. This gives us our fourth equation, so now we have [[4 equations for 4 unknowns]] (a, α, T₁, T₂).",
  r"\law{\unknown{a} = R\,\unknown{\alpha}} \;\Rightarrow\; \alpha = \frac{a}{R}",
  what_if=[(f"If R were {sig(2 * R)} m with the same a", f"α would halve: {sig(alpha)} rad/s² becomes {sig(alpha_R2)} rad/s². A bigger wheel turns slower for the same string speed."),
           ("If the string slipped on the rim", "a = Rα would be false; we would need the kinetic friction force between string and pulley instead. Real pulleys use grooves or rough surfaces to prevent this.")],
  measure=["Put a piece of tape on the rim and count turns while block 2 falls 1 m: you should count 1 m ÷ (2π × " + sig(R) + " m) = " + sig(d / (2 * math.pi * R)) + " turns.",
           "A photogate looking through the pulley's spokes counts how fast it spins; compare with the block's speed ÷ R.",
           "Make a chalk mark across string and rim: if the marks stay lined up, there is no slip."]),

 step("Solve the four equations for a",
  f"Rewrite the pulley equation using α = a/R: T₂ − T₁ = (I/R²)a. Now [[add]] the three force equations (block 2, block 1, pulley): the tensions [[cancel|law]] because each appears once with + and once with −. What remains: (m₂ − m₁)g = (m₁ + m₂ + I/R²)a. So a = [[{sig(a, 4)} m/s²|unknown]].",
  r"\unknown{a} = \frac{(m_2-m_1)\,g\,R^2}{I + (m_1+m_2)R^2} = \frac{" + sig(m2 - m1) + r"\times" + sig(g) + r"\times" + sig(R ** 2) + r"}{" + sig(I) + r" + " + sig(m1 + m2) + r"\times" + sig(R ** 2) + r"} = " + sig(a, 4) + r"\ \text{m/s}^2",
  what_if=[("If the pulley had no mass (I = 0)", f"a = (m₂ − m₁)g/(m₁ + m₂) = {sig(a0, 4)} m/s². The real pulley slows things by {sig(100 * (1 - a / a0))}%."),
           ("If the masses were equal", "the top line (m₂ − m₁) is zero, so a = 0: nothing moves, whatever the pulley is like."),
           ("If m₂ were enormous compared with m₁ and the pulley", f"a would get closer and closer to g = {sig(g)} m/s² but never reach it.")],
  measure=[f"Time block 2 dropping 1 m from rest: a = 2 × 1 m ÷ t². Expect t = {sig(t1s)} s (it would be {sig(t1s0)} s with a massless pulley).",
           f"Phone accelerometer taped to block 2: its vertical reading drops from g = {sig(g)} m/s² at rest to g − a = {sig(g - a)} m/s² while falling; the drop is a.",
           "Ultrasonic motion sensor under block 2: the slope of its velocity graph is a."],
  note="The 'I/R²' term acts like extra mass the falling block has to drag along: here " + sig(I / R ** 2) + " kg."),

 step("Find the two tensions and see why they differ",
  f"Put a back into the block equations: [[T₂ = m₂(g − a) = {sig(T2, 4)} N|unknown]] and [[T₁ = m₁(g + a) = {sig(T1, 4)} N|unknown]]. The difference, {sig(T2 - T1, 3)} N, is exactly what is needed to give the pulley its angular acceleration: (T₂ − T₁) = Iα/R = {sig(I * alpha / R, 3)} N. [[Different tensions are what spin the pulley up|law]].",
  r"\unknown{T_2} = " + sig(T2, 4) + r"\ \text{N},\quad \unknown{T_1} = " + sig(T1, 4) + r"\ \text{N},\quad T_2 - T_1 = \frac{I a}{R^2} = " + sig(T2 - T1, 3) + r"\ \text{N}",
  what_if=[("If the pulley were massless", f"both tensions would be equal at {sig(T0, 4)} N."),
           ("If the pulley were a hoop instead of a disk", f"the difference would grow to {sig(I_hoop * a_hoop / R ** 2, 3)} N, because a hoop needs more torque to spin up."),
           ("If you hung the whole thing from a spring scale", f"the ceiling would feel T₁ + T₂ + Mg = {sig(support, 4)} N, less than the {sig((m1 + m2 + M) * g, 4)} N total weight, because the blocks are accelerating (one up, one down, unequal masses).")],
  measure=["Two force sensors, one in each side of the string, read T₁ and T₂ at the same time.",
           "Hang the pulley's axle from a hanging scale: it reads T₁ + T₂ + Mg.",
           "Compare string stretch on each side (for a slightly elastic cord): more stretch means more tension."]),

 step("Independent check with energy",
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
