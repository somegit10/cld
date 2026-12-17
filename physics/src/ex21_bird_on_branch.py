import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Simple Harmonic Motion and Introduction to Problem Solving",
# problem 4 of the video: a bird lands on a branch, which bobs up and down; the bobbing slowly
# dies out. Five full oscillations take 10 s. Predict how far below its original position the
# branch ends up once everything is still.
# MIT's model: branch = massless spring k, bird = point mass m. Period T = 2 pi sqrt(m/k) (weak
# damping leaves it nearly unchanged); at rest mg = k l, so m/k = l/g and T = 2 pi sqrt(l/g),
# giving l = g T^2 / (4 pi^2) ~ 1 m. MIT gives no value for g and quotes "roughly one metre".
# Givens N = 5 and t_N = 10 s are MIT's; g = 9.8 m/s^2, the bird's mass and the damping are ours.
# Coordinates (ours): y measured DOWNWARD from where the branch tip rested before the bird landed.
# ---------------------------------------------------------------------------
g = 9.8            # m/s^2
N = 5              # oscillations counted (MIT)
tN = 10.0          # s for those N oscillations (MIT)
m = 0.30           # kg, a pigeon-sized bird (our example)
Qf = 10.0          # quality factor of the bobbing (our example: weak damping)

T = tN / N
w0 = 2 * math.pi / T
f0 = 1 / T
l = g * T ** 2 / (4 * math.pi ** 2)          # the answer
k = 4 * math.pi ** 2 * m / T ** 2            # stiffness implied for our example bird
gam = w0 / Qf                                 # b/m
wd = w0 * math.sqrt(1 - 1 / (4 * Qf ** 2))
Td = 2 * math.pi / wd

# --- Independent route 1: from the bird's mass and the branch's stiffness, sag = mg/k directly.
check(m * g / k, l, "sag from force balance mg/k equals g T^2/(4 pi^2)")
check(2 * math.pi * math.sqrt(m / k), T, "period from k and m")
check(l, g / math.pi ** 2, "for T = 2 s, l = g/pi^2")

# --- Independent route 2: RK4 simulation of m y'' = m g - k y - b y', started at y = 0, v = 0
# (the bird lands gently). No cosine, no 2 pi sqrt(m/k), no closed-form sag used.
def simulate(kk, mm, b, tmax, y0=0.0, v0=0.0, n=200000):
    dt = tmax / n; y, v = y0, v0; ys = [y]
    acc = lambda y, v: g - kk / mm * y - b / mm * v
    for _ in range(n):
        k1y, k1v = v, acc(y, v)
        k2y, k2v = v + 0.5 * dt * k1v, acc(y + 0.5 * dt * k1y, v + 0.5 * dt * k1v)
        k3y, k3v = v + 0.5 * dt * k2v, acc(y + 0.5 * dt * k2y, v + 0.5 * dt * k2v)
        k4y, k4v = v + dt * k3v, acc(y + dt * k3y, v + dt * k3v)
        y += dt / 6 * (k1y + 2 * k2y + 2 * k3y + k4y)
        v += dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        ys.append(y)
    return dt, ys

def crossings(dt, ys, level):
    out = []
    for j in range(1, len(ys)):
        a, b = ys[j - 1] - level, ys[j] - level
        if a < 0 <= b:
            out.append((j - 1 + (-a) / (b - a)) * dt)
    return out

# undamped: the sim's own centre (midpoint of highest and lowest point) and its period
dt, ys = simulate(k, m, 0.0, 6 * T)
ymax, ymin = max(ys), min(ys)
centre_sim = (ymax + ymin) / 2
check(round(centre_sim, 7), round(l, 7), "sim: undamped bobbing is centred on the sag l")
check(round(ymax, 7), round(2 * l, 7), "sim: gentle landing dips to 2 l")
cr = crossings(dt, ys, centre_sim)
check(round((cr[-1] - cr[0]) / (len(cr) - 1), 7), round(T, 7), "sim: period equals tN / N")

# damped (Q = 10): settles at l, period 2 pi / wd, first dip l (1 + exp(-gam pi / (2 wd)))
b = gam * m
dtd, yd = simulate(k, m, b, 80 * T, n=800000)
check(round(yd[-1], 6), round(l, 6), "sim: damped bird settles at the sag l")
crd = crossings(dtd, yd[: len(yd) // 8], l)
check(round((crd[3] - crd[0]) / 3, 6), round(Td, 6), "sim: damped period 2 pi / w_d")
dip_d = l * (1 + math.exp(-gam * math.pi / (2 * wd)))
check(round(max(yd), 6), round(dip_d, 6), "sim: first dip with Q = 10")

# --- Independent route 3: a simple pendulum of length l has the same period (small-angle sim)
def pendulum_period(L, th0=0.01, n=200000, tmax=4.0):
    dt_ = tmax / n; th, om = th0, 0.0; prev = th; out = []
    for j in range(n):
        f = lambda th: -g / L * math.sin(th)
        k1t, k1o = om, f(th)
        k2t, k2o = om + 0.5 * dt_ * k1o, f(th + 0.5 * dt_ * k1t)
        k3t, k3o = om + 0.5 * dt_ * k2o, f(th + 0.5 * dt_ * k2t)
        k4t, k4o = om + dt_ * k3o, f(th + dt_ * k3t)
        th += dt_ / 6 * (k1t + 2 * k2t + 2 * k3t + k4t); om += dt_ / 6 * (k1o + 2 * k2o + 2 * k3o + k4o)
        if prev > 0 >= th:
            out.append((j + prev / (prev - th)) * dt_)
        prev = th
    return out[1] - out[0]
check(round(pendulum_period(l), 4), round(T, 4), "pendulum of length l has period T (small swings)")

# --- numbers for what-ifs
l_timer = g * (10.2 / N) ** 2 / (4 * math.pi ** 2)            # stopwatch 0.2 s late over 5 oscillations
l_one = g * (T + 0.2) ** 2 / (4 * math.pi ** 2)              # same 0.2 s error timing one oscillation
pct = lambda a, b0: 100 * (a / b0 - 1)
T_2k = 2 * math.pi * math.sqrt(m / (2 * k))
T_2m = 2 * math.pi * math.sqrt(2 * m / k)
m_eff = 0.10 * m                                              # branch's effective moving mass (our example)
l_meff = g * T ** 2 / (4 * math.pi ** 2) * m / (m + m_eff)    # true sag if period includes branch inertia
check(l_meff, m * g / (4 * math.pi ** 2 * (m + m_eff) / T ** 2), "sag with branch inertia")
g_moon = 1.62
l_moon = m * g_moon / k
check(l_moon, g_moon * T ** 2 / (4 * math.pi ** 2), "Moon: same period, sag g_moon T^2/4pi^2")
l_2m = 2 * m * g / k
Q1 = 1.0
wd1 = w0 * math.sqrt(1 - 1 / (4 * Q1 ** 2))
Td1 = 2 * math.pi / wd1
l_naive_Q1 = g * Td1 ** 2 / (4 * math.pi ** 2)                 # wrongly using the damped period
l_naive_Q10 = g * Td ** 2 / (4 * math.pi ** 2)
amp_left_5 = math.exp(-gam / 2 * N * Td)                       # amplitude fraction left after 5 bobs, Q = 10
check(amp_left_5, math.exp(-math.pi * N / (Qf * math.sqrt(1 - 1 / (4 * Qf ** 2)))), "amplitude after 5 periods")
swing_ratio = math.exp(-gam / 2 * Td)                          # each swing / the one before, Q = 10
halve_factor = math.pi / math.log(2)                           # Q / (oscillations needed to halve the swing)
# independent: successive maxima of the damped simulation (measured from l)
peaks = [yd[j] - l for j in range(1, len(yd) // 8) if yd[j - 1] < yd[j] >= yd[j + 1]]
check(round(peaks[1] / peaks[0], 5), round(swing_ratio, 5), "sim: successive-swing ratio for Q = 10")
# rule of thumb "Q = 4.53 x (oscillations to halve)" neglects the 1/(4Q^2) frequency shift (0.13% for Q = 10)
check((peaks[1] / peaks[0]) ** (Qf / halve_factor), 0.5, "sim: swing halves after Q/4.53 oscillations", rel=2e-3)
l_T1 = g * 1.0 ** 2 / (4 * math.pi ** 2)
l_981 = 9.81 * T ** 2 / (4 * math.pi ** 2)
m_small = 0.03; k_small = 4 * math.pi ** 2 * m_small / T ** 2
check(m_small * g / k_small, l, "small bird, same period, same sag")
v_land = 1.0                                                  # m/s downward on landing (our example)
A_land = math.sqrt(l ** 2 + (v_land / w0) ** 2)
_, yl = simulate(k, m, 0.0, 2 * T, v0=v_land)
check(round(max(yl), 6), round(l + A_land, 6), "sim: landing at 1 m/s dips to l + A")
t_dip = T / 2

cm = lambda x: x * 100

# ---------------------------------------------------------------------------
W = [
 # step 1: the model
 [why("Why may we treat the branch as a spring?",
      "Because, for modest bends, the upward push of a bent branch on whatever weighs down its tip grows in proportion to how far the tip has been pushed down, which is exactly how an ideal spring behaves (Hooke's law).",
      "The push grows in proportion because bending stretches the wood fibres on the top of the branch and squeezes those underneath, each by an amount proportional to the bend.",
      "Each fibre resists with a force proportional to its own stretch or squeeze, as long as that stretch is a small fraction of its length (the elastic range of the wood).",
      "Small stretches give proportional forces because the atoms of the wood sit at the bottoms of energy wells made by their neighbours, and any smooth well looks like a parabola close to its bottom; a parabolic well pushes back in proportion to the displacement.",
      "Those energy wells exist because the electrons and nuclei of neighbouring atoms attract and repel each other electrically, in the arrangement that quantum mechanics allows.",
      root="quantum"),
  why("Why may we leave out the branch's own mass?",
      "Because leaving it out changes the period only a little, as long as the branch is light compared with the bird.",
      "It changes the period only a little because, for bobbing at the tip, a uniform branch clamped at one end acts like an extra mass of only about 24% of its own mass sitting at the tip (a standard result, 33/140, from comparing kinetic energies, Rayleigh's method).",
      "Only about a quarter counts because most of the branch moves more slowly than the tip, and a piece moving at a fraction f of the tip's speed carries only f² of the kinetic energy it would carry at the tip (kinetic energy is ½mv²).",
      "Most of the branch moves more slowly than the tip because the end at the trunk is held still, so the up-and-down motion grows from zero at the trunk to its largest at the tip.",
      "The trunk end is held still because the trunk is far stiffer and heavier than the branch, so the branch's tug barely moves it. All of this is a simplification we choose; the note and step 3's what-if say what it costs.",
      root="model"),
  why("Why measure y downward from where the branch tip rested before the bird landed?",
      "Because then y is exactly the extra sag the question asks about, and 'down' is the way the bird's weight pulls, so the answer comes out positive.",
      "Any other zero point or direction would give the same physical prediction; only the numbers written down would shift or flip sign.",
      "They would only shift or flip because moving the zero adds the same constant to every position, and reversing the direction multiplies every position, velocity and force component by −1 at once.",
      "Every equation we use (Newton's second law, the spring law) keeps its form under those changes, because both sides change in the same way.",
      "Both sides change in the same way because positions and forces are real things on the tree; an axis is only a label we attach to describe them.",
      root="def-coordinates")],
 # step 2: the period from the count
 [why(f"Why is one period {sig(tN)} s ÷ {N} = {sig(T)} s?",
      "Because the period is defined as the time for one full oscillation (down, up, and back to the same point moving the same way), and the five oscillations take equal times, so each takes a fifth of the total.",
      "They take equal times even though the bobs shrink, because a spring oscillator's period does not depend on how big the swing is.",
      "It does not depend on the size because the restoring force is proportional to the displacement: double every displacement and you double every force and every acceleration.",
      "With doubled accelerations the bird covers twice the distance at twice the speed at every instant, so it finishes each swing in the same time.",
      "That is a property of linear equations: if y(t) solves one, so does 2y(t), with exactly the same timing.",
      root="math"),
  why("Why time five oscillations instead of one?",
      "Because the error in starting and stopping a stopwatch by hand is about the same whether you time one oscillation or five, and dividing the total by 5 divides that error by 5 as well.",
      "The error is about the same because it comes from the two moments you press the button, not from the time in between.",
      "Each press is off by an amount that changes from press to press (so it does not cancel between start and stop), because your eye, brain and finger need a reaction time, typically a tenth to a quarter of a second, to notice the branch is at a turning point and act, and that time varies.",
      "That delay exists because nerve signals travel at tens of metres per second and the brain needs time to recognise what it sees and decide to act.",
      "Those speeds and processing times are measured facts about human bodies; they vary from person to person, which is why timing many cycles is the standard trick.",
      root="measurement")],
 # step 3: forces and equation
 [why("Why is the bird's weight mg?",
      "Because with only gravity acting the bird would fall with acceleration g, and by Newton's second law (F = ma) the force that gives mass m an acceleration g has size m × g.",
      f"The bird would fall with the same g as anything else (about {sig(g)} m/s², measured near Earth's surface) because Earth's pull on a body is proportional to the body's mass, and that same mass is what resists being accelerated, so the mass cancels in a = F/m.",
      "The pull is proportional to exactly the mass that resists acceleration because the two kinds of mass, 'gravitational' (what gravity pulls on) and 'inertial' (what resists acceleration), are found to be equal for every material tested.",
      "We know they are equal from experiments that compare how different materials fall, from drop tests to torsion balances and satellites, which agree to better than 1 part in 10¹⁴.",
      "Physics takes this equality (the equivalence principle) as a starting point rather than deriving it; no deeper reason for it is known.",
      root="gravity-g"),
  why("Why does the branch's force carry a minus sign, −ky?",
      "Because with y measured downward, a branch bent down (y > 0) pushes the bird up, which is the −y direction; and a branch lifted above its rest position (y < 0) pulls it down, the +y direction.",
      "It pushes back toward its rest shape because a bent branch stores elastic energy, and that stored energy is smallest at the shape it had before the bird landed.",
      "A force always points the way that lowers stored energy because a conservative force is minus the slope of its potential energy, F = −dU/dy; here U = ½ky², so F = −ky.",
      "F = −dU/dy because potential energy is defined so that its drop equals the work the force does: over a small move dy the force does work F·dy, so U changes by dU = −F·dy.",
      "Defining potential energy this way is chosen so that kinetic plus potential energy stays constant whenever only such forces act, which is what makes energy bookkeeping work.",
      root="def-work-energy"),
  why("Why does the net force set the acceleration through m·d²y/dt² = mg − ky?",
      "Because the bird's acceleration is the net force on it divided by its mass, and the net force is the sum of the forces acting: weight mg downward (+) and the branch's −ky (air drag is left out until step 6).",
      "We may add the two as plain signed numbers because both act along the same vertical line, and forces add as arrows.",
      "Forces add as arrows because each force on its own would give the bird its own acceleration (that force ÷ m), and the separate accelerations combine as arrows.",
      "Accelerations combine as arrows because acceleration is the rate of change of velocity, and velocity is the rate of change of position, which is itself an arrow.",
      "That each force acts independently and the total acceleration equals the total force divided by the mass is Newton's second law, an experimental law.",
      root="newton2")],
 # step 4: equilibrium
 [why("Why does the bird come to rest exactly where mg = kl?",
      "Because once the bird is still, the only forces left on it are its weight mg and the branch's push −kl, and these must cancel, since a still bird has zero acceleration and Newton's second law then demands zero net force.",
      "Only these two are left because the damping forces that slowed the bobbing (air drag and rubbing inside the bending wood, step 6) act only while things move, and at rest nothing moves.",
      "They act only while things move because they come from layers of air, and fibres inside the wood, sliding past one another; with no motion there is no sliding.",
      "Sliding produces a force because the molecules of one layer bump into and tug on those of the neighbouring layer, handing momentum from the faster layer to the slower one, which slows the faster one.",
      "Those bumps and tugs are electromagnetic forces between atoms, with quantum mechanics setting how close atoms can get.",
      root="contact-em"),
  why("Why does ky count only the extra bending caused by the bird, and not the branch's own weight?",
      "Because we put y = 0 where the branch already rested under its own weight before the bird landed; there the branch's push already exactly holds the branch itself up, and −ky is only the change in push caused by the extra bend.",
      "The part of the push that holds the branch up is unchanged by the bird because the total push splits into the push for the old bend plus the push for the extra bend.",
      "It splits like that because the push is proportional to the bend, and k × (old bend + extra bend) = k × old bend + k × extra bend.",
      "The push is proportional to the bend because each wood fibre's force is proportional to its own small stretch or squeeze, and the fibres' stretches are proportional to the bend (step 1).",
      "Each fibre's force is proportional to a small stretch because its atoms sit near the bottoms of smooth energy wells, which are parabolic close to the bottom; so this splitting (superposition) holds for small bends and only approximately for large ones.",
      root="superposition")],
 # step 5: SHM about equilibrium
 [why("Why does gravity drop out once we measure from the resting point (u = y − l)?",
      "Because substituting y = l + u into mg − ky gives mg − kl − ku, and mg − kl is exactly zero by the definition of l.",
      "Also d²y/dt² = d²u/dt², because y and u differ only by the constant l, so the equation becomes m·d²u/dt² = −ku.",
      "Constants vanish from rates of change because a derivative measures how a quantity changes, and a constant never changes.",
      "A constant never changes in the derivative's sense because its values at any two moments are equal, so the change between them is zero, and zero divided by the time between them is zero.",
      "The derivative is defined as exactly that ratio, change ÷ time, in the limit of a vanishing time interval; a ratio that is zero for every interval has the limit zero.",
      root="math"),
  why("Why does m·d²u/dt² = −ku give ω = √(k/m) and T = 2π√(m/k)?",
      "Because every motion allowed by this equation is u = A cos(ωt + φ) with ω² = k/m, and one full cycle of a cosine takes ωt to grow by 2π, so T = 2π/ω = 2π√(m/k).",
      "Every motion has that cosine form because the cosine solves the equation (when ω² = k/m) and its two free numbers, A and φ, can match any starting position and velocity; an equation of this kind has only one solution for each starting pair.",
      "The cosine solves the equation when ω² = k/m because its second derivative is −ω² times itself, which matches the equation's −(k/m)u.",
      "Its second derivative is −ω² times itself because d/dt cos(ωt + φ) = −ω sin(ωt + φ) and d/dt sin(ωt + φ) = ω cos(ωt + φ), each step bringing out a factor ω by the chain rule.",
      "Those derivative rules and the one-solution-per-start theorem are proved from the definition of the derivative: facts of mathematics.",
      root="math"),
  why("Why does a heavier bird on the same branch bob more slowly?",
      "Because at the same displacement the branch pushes with the same force ku, and a heavier bird gets a smaller acceleration from it.",
      "With less acceleration per metre of displacement, it takes longer to be swung back through the centre and out the other side.",
      "Acceleration per metre is k/m, and the swing time scales as 1/√(k/m) = √(m/k), so four times the mass gives twice the period.",
      "The square root appears because displacement grows like acceleration × time², so to cover the same distance with a quarter of the acceleration needs twice the time.",
      "Displacement grows like acceleration × time² because acceleration builds up speed in proportion to the time elapsed, and the distance is that growing speed added up over the time: the area of a triangle, ½ × t × (a·t) = ½at².",
      root="math-calculus")],
 # step 6: damping
 [why("Why does light damping hardly change the period?",
      f"Because the damped angular frequency is ω₀√(1 − 1/(4Q²)), and for Q = {sig(Qf)} the square root differs from 1 by only about {sig(100 * (1 - wd / w0), 2)}%.",
      "The change is tiny because the small number 1/Q enters squared.",
      "It enters squared because the damped frequency satisfies ω_d² = ω₀² − (b/2m)²: damping subtracts the square of b/2m from ω₀².",
      "That comes from the roots of ms² + bs + k = 0, which are s = −b/2m ± i√(k/m − b²/4m²); the imaginary part is the oscillation rate.",
      "That quadratic appears because trying u = e^{st} in m·u'' + b·u' + k·u = 0 turns every derivative into a factor s.",
      "The exponential works because it is the function whose rate of change is proportional to itself.",
      root="math-calculus"),
  why("Why do the bobs die away?",
      "Because each bob loses some of its motion energy to air drag on the bird and the leaves and to rubbing inside the bending wood.",
      "Energy is lost because those forces always push against the motion, so the work they do on the bird is negative, and negative work removes kinetic energy. (The energy is not destroyed: it ends up as heat, the random jiggling of air and wood molecules, and does not come back as organised bobbing.)",
      "They push against the motion because they come from molecules bumping into and rubbing past each other as the bird and branch move through the air and the wood fibres slide; each bump hands momentum from the faster-moving side to the slower one.",
      "Each bump slows the faster side because, in a collision, the two molecules push on each other equally and oppositely, so whatever momentum the slower side gains, the faster side loses.",
      "Those molecular pushes are electromagnetic forces between atoms, with quantum mechanics setting how close atoms can get.",
      root="contact-em")],
 # step 7: combine
 [why("Why does the sag equal gT²/(4π²)?",
      "Because squaring T = 2π√(l/g) gives T² = 4π²·l/g, and multiplying both sides by g/(4π²) leaves l on its own.",
      "T = 2π√(l/g) holds because the period formula contains m/k (step 5), and at rest m/k = l/g.",
      "m/k = l/g because mg = kl at rest (step 4), divided on both sides by the non-zero number k·g.",
      "mg = kl at rest because the bird then has no acceleration, so the forces on it balance.",
      "Zero acceleration needs zero net force by Newton's second law.",
      root="newton2"),
  why("Why is this the same as the length of a simple pendulum with the same period?",
      "Because both obey the same equation, acceleration = −(g/l) × displacement: for the bird the pull-back per metre is k/m, which equals g/l at rest (step 4), and for a pendulum of length l it is g/l. Same equation, same period, 2π√(l/g).",
      "The pendulum's pull-back per metre is g/l because, for small swings, the part of gravity along the arc is mg·sinθ ≈ mg·θ = mg·x/l (sinθ ≈ θ to within 1% up to about 14°), and dividing by m gives (g/l)·x.",
      "Only the part of gravity along the arc counts because the string's pull and the rest of gravity point along the string, at right angles to the bob's motion, so they cannot speed it up or slow it down.",
      "A force at right angles to the motion cannot change the speed because the work it does (force × distance moved along the force) is zero, and zero work means no change in kinetic energy.",
      "Work changing kinetic energy by exactly its own amount is the work-energy theorem, which follows from Newton's second law once work and kinetic energy are defined as force × distance and ½mv².",
      root="def-work-energy")],
 # step 8: mass cancels and the motion
 [why("Why does the answer not depend on the bird's mass?",
      "Because the measured period fixes the ratio m/k = T²/(4π²), and the sag l = g·(m/k) depends only on that same ratio.",
      "The sag depends on m/k because it is the bird's weight mg divided by the stiffness k.",
      "The same m appears in the weight and in the period because the mass gravity pulls on is the same number as the mass that resists acceleration.",
      "We know those two masses are equal from experiments comparing how different materials fall (drop tests, torsion balances, satellites), which agree to better than 1 part in 10¹⁴.",
      "Physics takes this equality, the equivalence principle, as a starting point; no deeper reason for it is known.",
      root="gravity-g"),
  why(f"Why does a gently landing bird first dip to about 2l = {sig(2 * l, 3)} m (without damping)?",
      "Because it starts at rest at y = 0, a distance l above the resting point, so it oscillates with amplitude l about that resting point and swings to l below it: y = 2l.",
      "The amplitude is l because a starting point with zero velocity is a turning point, and the turning points of this motion sit at the centre ± amplitude.",
      "The two turning points are the same distance from the centre because u = −l·cos(ωt) reaches −l and +l alternately.",
      "u = −l·cos(ωt) because it satisfies m·u'' = −ku (step 5), starts at u = −l, and has zero starting velocity.",
      "A solution matching the equation and both starting values is the only one, by the uniqueness theorem for such equations.",
      root="math-calculus"),
  why(f"Why does damping with Q = {sig(Qf)} cut the first dip to {sig(dip_d, 3)} m?",
      f"Because during the first half-swing (π/ω_d ≈ {sig(math.pi / wd, 3)} s) the swing about the resting point shrinks by the factor e^(−γπ/(2ω_d)) = {sig(dip_d / l - 1, 3)}, so the dip is l × (1 + {sig(dip_d / l - 1, 3)}) = {sig(dip_d, 3)} m.",
      "The swing shrinks by that exponential factor because, with drag proportional to speed, the motion is u = −l·e^(−γt/2)·(cos ω_d t + (γ/2ω_d)·sin ω_d t), with γ = b/m = ω₀/Q; its size decays as e^(−γt/2), and at ω_d t = π it equals l·e^(−γπ/(2ω_d)).",
      "That decaying cosine is the motion because trying u = e^(st) in m·u″ + b·u′ + k·u = 0 gives complex s whose real part, −b/2m, shrinks the swing and whose imaginary part, ω_d, makes it oscillate; the two constants are fixed by u = −l and zero velocity at the start.",
      "The real part is −b/2m because the roots of ms² + bs + k = 0 are s = −b/2m ± i√(k/m − b²/4m²), by the quadratic formula.",
      "Trying e^(st) turns the equation into that quadratic because the derivative of e^(st) is s·e^(st), so each derivative becomes a factor s.",
      root="math-calculus")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Model: a mass on a spring",
  "A bird lands on the tip of a thin branch, and the branch bobs up and down. We replace the real branch by a [[massless spring|law]] of stiffness k and the bird by a [[point mass m|given]]. We measure [[y downward|given]] from where the tip rested before the bird landed, so y = l at the end is the sag we want.",
  r"\text{bird: } \given{m}, \quad \text{branch: spring } \given{k}, \quad y \text{ downward}, \; \given{y(0) = 0}",
  what_if=[(f"If the branch's moving parts added {sig(100 * m_eff / m)}% to the bird's inertia",
            f"the measured period would really be 2π√((m + branch's effective mass)/k), while the sag is still mg/k. The true sag would then be {sig(l_meff, 3)} m, about {sig(abs(pct(l_meff, l)), 2)}% less than the simple model's {sig(l, 3)} m."),
           ("If we measured y upward instead", f"the bird would settle at y = −{sig(l, 3)} m. Same branch, same sag; only the sign on paper flips.")],
  measure=["Clamp a stick horizontally, hang known weights from its tip, and read the tip's drop on a ruler: if the drop doubles when the weight doubles, the spring model holds.",
           "Measure k directly: a spring balance pulling the tip down reads force in newtons; divide by the drop in metres.",
           "Weigh the bird on a kitchen scale (it reads the downward force and displays it as mass, force ÷ g)."],
  note="A branch is not an ideal spring: it twists and sways sideways too, and for bends as large as a metre the push may not grow exactly in proportion. MIT itself presents it only as a reasonable approximation."),

 step_w("Read the period off the count",
  f"[[{N} full oscillations|given]] take [[{sig(tN)} s|given]]. One oscillation is down, up and back to the same point moving the same way. Each takes the same time, so the period is [[T = {sig(T)} s|unknown]], and the frequency is {sig(f0)} Hz.",
  r"T = \frac{\given{" + sig(tN) + r"\ \text{s}}}{\given{" + str(N) + r"}} = \unknown{" + sig(T) + r"\ \text{s}}",
  what_if=[("If the stopwatch was stopped 0.2 s late over the 5 oscillations",
            f"T would read {sig(10.2 / N, 3)} s and the predicted sag would be {sig(l_timer, 3)} m, {sig(pct(l_timer, l), 2)}% too big."),
           ("If you timed one oscillation with the same 0.2 s error",
            f"T would read {sig(T + 0.2, 2)} s and the sag would come out {sig(l_one, 3)} m, {sig(pct(l_one, l), 2)}% too big. Counting many oscillations shrinks the error.")],
  measure=["A stopwatch: start at a turning point, count five returns to it, stop; divide by 5.",
           "Film with a phone at 30 frames per second and count the frames from one lowest point to the next lowest point (one full period, not half): each frame is 1/30 s.",
           "Tape a phone to the branch tip; its accelerometer app plots acceleration against time, and the time between peaks is the period (a spectrum view shows a peak at the frequency, 1/T). The phone's own mass (roughly 0.2 kg) bobs too, so this gives the period of bird plus phone, and gT²/(4π²) then predicts the sag under both together."],
  note="Counting assumes every bob takes the same time; that holds for a spring that obeys Hooke's law and weak damping."),

 step_w("Forces on the bird",
  f"Two forces act along the vertical: the bird's [[weight mg|law]] pulling down (+), and the branch's push [[−ky|law]], back toward the tip's old position. Newton's second law adds them.",
  r"m\,\frac{d^2y}{dt^2} = \law{mg} \;\law{-\,k\,y}",
  what_if=[("If the branch were twice as stiff (2k)", f"the push at every y would double, so the bird would be pulled back twice as hard; the period would drop to {sig(T_2k, 3)} s."),
           ("If we forgot the minus sign on ky", "the branch would push the bird further down the more it bent, and y would run away instead of bobbing. A restoring force must point back toward the rest position.")],
  measure=["A spring balance hooked to the tip reads the branch's push (in newtons) at each drop you hold it at.",
           f"Weight: a kitchen scale measures the downward push of the bird and displays it as a mass (push ÷ g); for our {sig(m)} kg bird it shows {sig(m * 1000)} g, and the weight is {sig(m)} × {sig(g)} = {sig(m * g, 3)} N.",
           "A phone accelerometer on the branch reads acceleration directly (subtract the steady g it shows at rest)."],
  note="Air drag is left out here; step 6 shows why it barely matters for the period."),

 step_w("Where does the bird end up?",
  f"Once everything is still, the acceleration is zero, so the forces balance: [[mg = kl|law]]. The tip has sunk by [[l = mg/k|unknown]]. We do not know k for the real branch, which is why we need the period. (For our {sig(m)} kg example bird, the branch that gives a {sig(T)} s period has k = {sig(k, 3)} N/m, so l = {sig(m)} × {sig(g)} ÷ {sig(k, 3)} = {sig(l, 3)} m.)",
  r"\law{mg = k\,l} \;\Rightarrow\; \unknown{l} = \frac{mg}{k}",
  what_if=[("If a bird twice as heavy sat on the same branch", f"the sag would double to {sig(l_2m, 3)} m (if the branch stayed springlike that far)."),
           ("On the Moon (g = 1.62 m/s²), same bird and branch", f"the sag would be only {sig(l_moon, 3)} m, because the weight is smaller while the stiffness is the same.")],
  measure=["Mark the tip's height against a vertical ruler or a wall before the bird lands and after it settles; the difference is l.",
           "Photograph the branch against a background grid before and after, and compare pixel heights with a known length in the picture.",
           "A laser rangefinder on the ground directly below the tip, aimed straight up, reads the distance to it; the change in reading is the sag (keep the spot on the tip, which also moves slightly sideways as the branch bends)."],
  note="This assumes the branch obeys Hooke's law over the whole sag, which may break for large bends. Real wood also creeps slowly under a steady load, so the measured sag can keep growing a little over minutes to hours."),

 step_w("The bobbing is a simple harmonic motion",
  f"Measure from the resting point: u = y − l. Gravity then [[drops out|law]], leaving m·u″ = −ku. Its solutions are cosines with [[ω = √(k/m)|law]], so the period is [[T = 2π√(m/k)|unknown]]. For our numbers ω = {sig(w0, 4)} rad/s.",
  r"m\,\ddot u = -k\,u \;\Rightarrow\; \omega_0 = \sqrt{\tfrac{k}{m}}, \quad \unknown{T = 2\pi\sqrt{\tfrac{m}{k}}}",
  what_if=[("If the bird's mass doubled on the same branch", f"T would grow by √2, from {sig(T)} s to {sig(T_2m, 3)} s."),
           ("If we had not shifted to u", "the equation would still have a constant mg term; the bobbing has the same period, but it is centred on y = l, not y = 0.")],
  measure=["Video the bird against a ruler and plot height against time: it traces a wave whose peak-to-peak time is T.",
           "A phone taped to the branch: its accelerometer's spectrum view shows a single peak at f = 1/T (for the bird plus the phone, whose mass adds to the bird's).",
           "Check the model: hang a known mass from the branch tip, measure k from the sag, compute 2π√(m/k), and compare with a stopwatch."],
  note="The cosine solution requires the spring to obey Hooke's law and the branch to be massless (step 1)."),

 step_w("Friction barely changes the period",
  f"Air and internal friction make the bobbing [[die away|warn]]. For weak damping (our example: Q = {sig(Qf)}), the period grows only by a factor 1/√(1 − 1/(4Q²)), from {sig(T)} s to [[{sig(Td, 5)} s]]. That is why MIT, which notes the period hardly depends on weak damping, uses the undamped formula.",
  r"\omega_d = \omega_0\sqrt{1-\tfrac{1}{4Q^2}} \;\Rightarrow\; T_d = " + sig(Td, 5) + r"\ \text{s} \approx T",
  what_if=[(f"If we used the damped period for Q = {sig(Qf)}", f"the sag would come out {sig(l_naive_Q10, 4)} m instead of {sig(l, 4)} m, only {sig(pct(l_naive_Q10, l), 2)}% off."),
           ("If damping were heavy (Q = 1)", f"the period would be {sig(Td1, 3)} s, and the same calculation would give {sig(l_naive_Q1, 3)} m, {sig(pct(l_naive_Q1, l), 2)}% too big. You would also barely see any bobs."),
           (f"How fast it dies for Q = {sig(Qf)}", f"after {N} bobs the swing is {sig(100 * amp_left_5, 2)}% of its starting size, small but still countable.")],
  measure=[f"Film the bobbing and measure how much each swing shrinks: if each swing is r times the one before, Q ≈ π ÷ ln(1/r). For Q = {sig(Qf)}, r = {sig(swing_ratio, 2)}.",
           f"Count how many oscillations it takes for the swing to halve; Q is about π ÷ ln 2 ≈ {sig(halve_factor, 3)} times that count (for Q = {sig(Qf)}, about {sig(Qf / halve_factor, 2)} oscillations).",
           f"A phone taped to the branch: its accelerometer's spectrum view shows a peak whose width ÷ centre frequency is about 1/Q (width measured at half the peak's height, in a power spectrum). For Q = {sig(Qf)} the width is only {sig(f0 / Qf, 2)} Hz, so the recording must last well over Q/f = {sig(Qf / f0, 2)} s for the app to resolve it."],
  note="The formula assumes drag proportional to speed; real air drag is not exactly that, but as long as damping is weak the period still changes very little."),

 step_w("Combine: the period tells us the sag",
  f"From step 4, m/k = l/g. Put that into T = 2π√(m/k): [[T = 2π√(l/g)|law]]. Solve for l: [[l = gT²/(4π²)|unknown]] = {sig(g)} × {sig(T)}² ÷ (4π²) = [[{sig(l, 3)} m|unknown]], about a metre.",
  r"T = 2\pi\sqrt{\tfrac{l}{g}} \;\Rightarrow\; \unknown{l = \frac{gT^2}{4\pi^2}} = \frac{" + sig(g) + r"\times " + sig(T) + r"^2}{4\pi^2} = \hl{" + sig(l, 3) + r"\ \text{m}}",
  what_if=[("If five oscillations had taken 5 s (T = 1 s)", f"the sag would be a quarter as big: {sig(l_T1, 3)} m. Sag grows as the square of the period."),
           ("With g = 9.81 m/s² instead of 9.8", f"l = {sig(l_981, 4)} m: the third digit barely moves."),
           ("Compare a pendulum", f"a pendulum {sig(l, 3)} m long also has a {sig(T)} s period; both have the same pull-back per metre, g/l.")],
  measure=["The prediction is checked by marking the tip's height before landing and after settling, with a ruler.",
           f"A pendulum test: hang a weight on a string {sig(l, 3)} m long and time it; one full swing, there and back, should also take {sig(T)} s.",
           "A camera or laser rangefinder, as in step 4, gives the actual sag to compare."],
  note="This holds only if the branch is springlike and light compared to the bird; MIT calls the result roughly one metre."),

 step_w("The bird's mass cancels; checking the motion",
  f"The answer has no m in it. A heavier bird sags more and bobs more slowly, in linked amounts. For our {sig(m)} kg bird the branch would have k = {sig(k, 3)} N/m. If the bird lands gently, without damping it first dips to [[2l = {sig(2 * l, 3)} m|warn]] after {sig(t_dip)} s; with Q = {sig(Qf)}, to {sig(dip_d, 3)} m. It then settles at [[{sig(l, 3)} m|unknown]].",
  r"k = \frac{4\pi^2 m}{T^2} = " + sig(k, 3) + r"\ \text{N/m}, \quad y_\text{max} = 2l = " + sig(2 * l, 3) + r"\ \text{m}",
  what_if=[(f"If the bird were a {sig(m_small)} kg finch with the same {sig(T)} s period", f"the branch would have k = {sig(k_small, 3)} N/m, and the sag would still be {sig(l, 3)} m."),
           (f"If the bird hit the branch moving down at {sig(v_land)} m/s", f"the swing about the resting point would be {sig(A_land, 3)} m, so the first dip reaches {sig(l + A_land, 3)} m."),
           ("If the same bird sat on a branch twice as stiff", f"the period would be {sig(T_2k, 3)} s, the sag would halve to {sig(l / 2, 3)} m, and the first gentle-landing dip would be {sig(l, 3)} m.")],
  measure=["Weigh the bird on a kitchen scale and measure the settled sag l with a ruler; then k = mg/l, and 2π√(m/k) can be compared with a stopwatch reading.",
           "Video the landing against a ruler and read off the deepest point of the first dip.",
           f"With no bird on it, pull the tip down 10 cm with a spring balance: it reads k × 0.1 m (for our example branch {sig(k * 0.1, 2)} N), giving k."],
  note="The 2l first dip assumes a gentle landing and an ideal spring; a real branch might bend beyond its springlike range."),
]

exercise(
 "21-bird-on-branch", 21, "How far does the branch sag under a bird?", "Simple harmonic motion: period to static sag",
 "RES.8-005 Fall 2012, Simple Harmonic Motion and Introduction to Problem Solving (problem 4)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/simple-harmonic-motion-and-introduction-to-problem-solving-1/",
 "A bird settles on the end of a branch, which bobs up and down and slowly stops. You count five complete bobs in ten seconds. Treating the branch as a spring and the bird as a point mass, predict how far below its original position the branch tip ends up once everything is still.",
 [("N", "oscillations counted", f"{N}"),
  ("t", "time for those oscillations", f"{sig(tN)} s"),
  ("g", "free-fall acceleration", f"{sig(g)} m/s² (our value)"),
  ("m", "bird's mass", f"{sig(m)} kg (our example; it cancels)"),
  ("Q", "quality factor of the damping", f"{sig(Qf)} (our example)")],
 steps,
 r"l = \frac{gT^2}{4\pi^2} = \frac{" + sig(g) + r"\times(" + sig(T) + r"\ \text{s})^2}{4\pi^2} \approx " + sig(l, 3) + r"\ \text{m}",
 f"MIT's video reaches the same result: treating the branch as a spring, T = 2π√(m/k) and, at rest, mg = kl, so T = 2π√(l/g). With T = 2 s, the sag is roughly 1 m. MIT does not state a value for g; with g = {sig(g)} m/s² we get {sig(l, 3)} m. The build checks this with a step-by-step simulation (undamped and damped) and a pendulum simulation.",
 course="8.03", verified="official",
)
