import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Simple Harmonic Motion and Introduction to Problem Solving",
# problem 1 of the video: a mass hanging from an ideal spring, released from rest.
# MIT's video is symbolic; the numbers below are ours.
# ---------------------------------------------------------------------------
g = 9.81          # m/s^2
m = 0.200         # kg   (our example)
k = 20.0          # N/m  (our example)
y_i = -0.0400     # m    released 4 cm BELOW the resting position (our example); up is positive

d = m * g / k                      # resting stretch of the spring
w0 = math.sqrt(k / m)              # angular frequency, rad/s
T = 2 * math.pi / w0               # period, s
f = 1 / T                          # frequency, Hz
A = y_i                            # signed amplitude (phi = 0)
y = lambda t: A * math.cos(w0 * t)
vy = lambda t: -A * w0 * math.sin(w0 * t)

# forces at the release point
stretch_i = d - y_i
F_spring_i = k * stretch_i
W = m * g
F_net_i = F_spring_i - W
check(F_net_i, -k * y_i, "net force at release = -k y (gravity cancels)")
a_i = F_net_i / m
check(a_i, -w0 ** 2 * y_i, "acceleration at release = -w0^2 y")

v_max = abs(A) * w0
a_max = abs(A) * w0 ** 2
E_spring_form = 0.5 * k * A ** 2
E_kin_max = 0.5 * m * v_max ** 2
check(E_spring_form, E_kin_max, "energy: 1/2 k A^2 = 1/2 m vmax^2")

# --- Independent route: RK4 simulation of the RAW forces, position z measured from the
# spring's unstretched end (up positive). Spring force -k z, gravity -m g. Nothing about
# 'equilibrium' or 'omega' is used.
def simulate(z0, v0, tmax, n=200000):
    dt = tmax / n; z, v = z0, v0; zs = [z]; vs = [v]
    acc = lambda z: (-k * z - m * g) / m
    for _ in range(n):
        k1z, k1v = v, acc(z)
        k2z, k2v = v + 0.5 * dt * k1v, acc(z + 0.5 * dt * k1z)
        k3z, k3v = v + 0.5 * dt * k2v, acc(z + 0.5 * dt * k2z)
        k4z, k4v = v + dt * k3v, acc(z + dt * k3z)
        z += dt / 6 * (k1z + 2 * k2z + 2 * k3z + k4z)
        v += dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        zs.append(z); vs.append(v)
    return dt, zs, vs

# the experimenter pulls the mass 4 cm below where it hangs at rest; the rest point is found by experiment
# here as the point where the raw net force vanishes (bisection on -k z - m g), not from d = mg/k
lo, hi = -1.0, 1.0
for _ in range(200):
    mid = (lo + hi) / 2
    if -k * mid - m * g > 0: lo = mid   # net force up: the balance point is higher
    else: hi = mid
z_rest = (lo + hi) / 2
check(-z_rest, d, "rest stretch found numerically = mg/k", rel=1e-9)
dt, zs, vs = simulate(z_rest + y_i, 0.0, 3.0)
for tt in (0.1, 0.37, 1.0, 2.5):
    i = round(tt / dt)
    check(round(zs[i] - z_rest, 7), round(y(i * dt), 7), f"simulated y({tt}) vs A cos(w0 t)")
# period from the simulation: times where velocity changes from + to - (top of the swing)
tops = [i * dt for i in range(1, len(vs)) if vs[i - 1] > 0 >= vs[i]]
T_sim = tops[1] - tops[0]
check(round(T_sim, 4), round(T, 4), "period from simulation vs 2 pi sqrt(m/k)")
vmax_sim = max(abs(v) for v in vs)
check(round(vmax_sim, 6), round(v_max, 6), "max speed from simulation vs |A| w0")
check(E_spring_form, 0.5 * m * vmax_sim ** 2, "1/2 k A^2 vs simulated max kinetic energy", rel=1e-6)
amax_sim = max(abs((-k * z - m * g) / m) for z in zs)
check(amax_sim, a_max, "max acceleration from raw simulated forces vs |A| w0^2", rel=1e-6)
# energy in the raw simulation: spring 1/2 k z^2 + gravity m g z + kinetic, conserved
E0 = 0.5 * k * zs[0] ** 2 + m * g * zs[0] + 0.5 * m * vs[0] ** 2
Emid = 0.5 * k * zs[12345] ** 2 + m * g * zs[12345] + 0.5 * m * vs[12345] ** 2
check(round(E0, 9), round(Emid, 9), "total energy conserved in simulation")

# what-if numbers
y_up = -y_i
net_up = k * (d - y_up) - W
check(net_up, -k * y_up, "net force at +4 cm")
d_2k = m * g / (2 * k)
d_2m = 2 * m * g / k
g_moon = 1.62
d_moon = m * g_moon / k
w_4m = math.sqrt(k / (4 * m)); T_4m = 2 * math.pi / w_4m
w_4k = math.sqrt(4 * k / m)
a_i_4m = -w_4m ** 2 * y_i
v_push = 0.300                                # m/s upward push at release (what-if)
A_push = math.sqrt(y_i ** 2 + (v_push / w0) ** 2)
phi_push = math.atan2(-v_push / w0, y_i)      # y = A cos(w0 t + phi): A cos phi = y_i, -A w0 sin phi = v_push
check(A_push * math.cos(phi_push), y_i, "push what-if: y(0)")
check(-A_push * w0 * math.sin(phi_push), v_push, "push what-if: v(0)")
A2 = 2 * abs(y_i)
assert A2 < d, "doubled amplitude still keeps the spring stretched"
A_slack = 0.12
assert A_slack > d
v_max2 = A2 * w0; E2 = 0.5 * k * A2 ** 2
n10 = 10 * T

W_ = [
 # step 1: axis and origin
 [why("Why may we choose 'up' as the positive direction?",
      "Because the spring and the mass do the same thing whichever way we label the axis; only the signs we write down change.",
      "Only the signs change because flipping the axis flips the sign of every position, velocity, acceleration and force component at once.",
      "Every component flips together because a component just says how much of an arrow points along +y; reverse +y and every such number changes sign.",
      "So an equation like 'net force = mass × acceleration' stays true after the flip: both sides change sign together.",
      "The arrows themselves (the real pull of the spring, the real fall of the mass) exist before any axis is drawn; the axis is a label we add.",
      root="def-coordinates"),
  why("Why put y = 0 where the mass hangs at rest, instead of at the spring's unstretched end?",
      "Because measured from there, the net force turns out to be simply −k × y (step 3), with no leftover constant term to carry around.",
      "No constant is left over because the steady part of the spring's pull, k times the resting stretch, is exactly what holds the weight up, so those two cancel.",
      "They cancel exactly because at the resting position the mass stays still if left alone.",
      "A mass that stays still has zero acceleration, so the forces on it must add to zero there.",
      "That link, zero acceleration needs zero net force, is Newton's second law: net force = mass × acceleration.",
      root="newton2")],
 # step 2: forces
 [why("Why is the spring's stretch d − y?",
      "The resting stretch is d; when the mass sits a distance y above its resting point, the bottom of the spring is y higher, so the spring is y shorter.",
      "The bottom of the spring moves with the mass because the mass is attached to it (and the spring's top is fixed to the ceiling).",
      "A spring whose top is fixed gets longer exactly as much as its bottom end moves down, and shorter as much as it moves up.",
      "So stretch = d − y: a positive y (above rest) means less stretch, a negative y (below rest) means more.",
      "Writing it this way only uses the sign choice from step 1 (up positive) and the definition of stretch as length minus unstretched length.",
      root="def-coordinates"),
  why("Why is the spring's pull proportional to its stretch (F = k × stretch)?",
      "That is Hooke's law, which describes real springs well as long as they are stretched only a small fraction of their length.",
      "It works for small stretches because each coil of wire is twisted only a little, and for small twists the wire pushes back in proportion to the twist.",
      "Small deformations of any solid give a restoring force proportional to the deformation, because the atoms sit near the bottom of an energy 'valley', and any smooth valley looks like a parabola near its bottom.",
      "A parabola-shaped energy gives a force proportional to the displacement, because force is the slope of the energy and the slope of a parabola grows linearly.",
      "Hooke's law is therefore an approximation: it fails for large stretches (the spring deforms permanently) and when the coils touch.",
      root="model"),
  why("Why does gravity pull the mass down with mg?",
      "Because near Earth's surface every object, left free, falls with the same acceleration g ≈ 9.81 m/s².",
      "If it falls with acceleration g, Newton's second law says the force causing that fall must be mass × g.",
      f"So for our {sig(m)} kg mass the weight is {sig(m)} × {sig(g)} = {sig(W, 4)} N.",
      "It points down, which is −y in our choice, so it enters the equation with a minus sign.",
      "That all masses fall alike is a measured fact (the equivalence principle), tested to better than 1 part in 10¹⁴.",
      root="gravity-g")],
 # step 3: equilibrium
 [why(f"Why is the resting stretch d = mg/k = {sig(100 * d, 3)} cm?",
      "At rest the spring's upward pull k·d must exactly equal the weight mg.",
      "They must be equal because the mass stays still there, so the net force on it is zero.",
      "Zero net force for an object that stays still is Newton's second law with zero acceleration.",
      f"Solving k·d = mg for d gives d = mg/k = {sig(m)} × {sig(g)} ÷ {sig(k)} = {sig(d, 3)} m.",
      "Dividing both sides of an equation by the same non-zero number (k) keeps it true; that is just algebra.",
      root="newton2"),
  why("Why does the net force become simply −k·y, with gravity gone?",
      "Net force = k(d − y) − mg = (k·d − mg) − k·y.",
      "The bracket k·d − mg is zero, from the resting condition just found.",
      "So the weight is still there, but it is exactly balanced by the steady part of the spring's pull, at every position.",
      "What is left, −k·y, is only the extra spring pull caused by moving away from rest; the minus sign means it always points back toward y = 0.",
      "Expanding k(d − y) into k·d − k·y and regrouping terms is the distributive law of arithmetic.",
      root="math")],
 # step 4: Newton's law -> equation of motion
 [why("Why is the acceleration −(k/m)·y?",
      "Newton's second law says acceleration = net force ÷ mass.",
      "The net force is −k·y (step 3).",
      "Dividing by m gives −(k/m)·y.",
      "So the acceleration is proportional to how far the mass is from rest, and always points back toward rest.",
      "Newton's second law is the experimental law that connects force and motion; nothing in classical mechanics derives it.",
      root="newton2"),
  why(f"Why is k/m a 'rate squared', so that √(k/m) = {sig(w0)} per second makes sense?",
      "k is in N/m, and a newton is kg·m/s², so k is in kg/s².",
      "Dividing by m (kg) leaves 1/s², an inverse time squared.",
      "Its square root is therefore in 1/s, a rate: here radians per second.",
      "Units must work out this way because 'acceleration = (k/m) × distance' needs (k/m) × metres to be m/s².",
      "Both sides of a true equation must carry the same units, since a quantity's unit is part of what it is.",
      root="math")],
 # step 5: solution form
 [why("Why does y = A cos(ω₀t + φ) solve 'acceleration = −ω₀² y'?",
      "Differentiating cos(ω₀t + φ) once gives −ω₀ sin(ω₀t + φ); differentiating again gives −ω₀² cos(ω₀t + φ).",
      "So the second derivative (the acceleration) of A cos(ω₀t + φ) is −ω₀² times the function itself, exactly what the equation demands.",
      "Each differentiation brings out a factor ω₀ because of the chain rule: the inside of the cosine changes at rate ω₀.",
      "The two minus signs (cos → −sin → −cos) leave one overall minus because −sin differentiates to −cos.",
      "These derivative rules for sine and cosine are proved from the definition of a derivative as a limit.",
      root="math-calculus"),
  why("Why does the solution have exactly two free constants, A and φ?",
      "Because the equation fixes the acceleration at every moment, but not where the mass starts or how fast it starts.",
      "Knowing acceleration lets you update velocity, and velocity lets you update position, but each update needs a starting value.",
      "So two starting values (initial position and initial velocity) are needed, and two constants in the formula give room to match them.",
      "Once both are matched, the motion is fully determined: the equation then predicts every later moment.",
      "That 'force fixes acceleration, and position plus velocity then fix the future' is the content of Newton's second law.",
      root="newton2")],
 # step 6: initial conditions
 [why("Why is the phase φ = 0?",
      "Because the velocity, −Aω₀ sin φ at t = 0, must be zero, so sin φ = 0; φ = 0 is the choice that lets the sign of A say where the mass starts (φ = π would work too, with A's sign flipped).",
      "The velocity must be zero at t = 0 because the mass is 'released from rest': the hand held it still and then let go.",
      "Held still means its position was not changing at that moment.",
      "A position that is not changing has zero rate of change.",
      "The rate of change of position is, by definition, the velocity.",
      root="def-velocity"),
  why(f"Why is A equal to the release position, {sig(100 * y_i)} cm?",
      f"At t = 0 the formula (with φ = 0) gives y(0) = A cos 0, and y(0) must be where the mass was let go: {sig(100 * y_i)} cm, i.e. {sig(100 * abs(y_i))} cm below rest (negative because up is positive).",
      "A cos 0 is just A, because cos 0 = 1.",
      "cos 0 = 1 because the cosine of an angle is the horizontal coordinate of a point on a circle of radius 1, centred at the origin, that has turned through that angle from the +horizontal axis.",
      "At angle 0 the point has not turned at all, so it is still where it started, on the +horizontal axis at (1, 0).",
      "Its horizontal coordinate there is the radius, 1; this follows directly from the definitions of the circle and the cosine.",
      root="math")],
 # step 7: period
 [why(f"Why is the period 2π/ω₀ = {sig(T, 3)} s?",
      "The motion repeats when the angle ω₀t inside the cosine has grown by one full turn, 2π radians.",
      "That takes a time T with ω₀T = 2π, so T = 2π/ω₀.",
      f"With ω₀ = {sig(w0)} rad/s, T = 2π/{sig(w0)} = {sig(T, 3)} s.",
      "The cosine repeats every 2π because it is the horizontal coordinate of a point going round a unit circle, and one full turn brings the point back.",
      "The circumference of a unit circle is 2π, which is why a full turn is 2π radians: that is how the radian is defined.",
      root="math"),
  why("Why does the period not depend on how far you pull the mass down?",
      "Pulling twice as far doubles the restoring force at every matching point of the swing (force = −k·y).",
      "Double the force gives double the acceleration, so the mass reaches double the speed.",
      "Double the distance at double the speed takes the same time.",
      "This works because the force is exactly proportional to displacement: the equation is linear, so scaling a solution gives another solution.",
      "That linearity is Hooke's law, which is accurate only for small stretches; big swings of a real spring are slightly non-linear.",
      root="superposition"),
  why("Why does gravity (and so g) not appear in the period?",
      "Gravity is a constant force: the same mg at every height.",
      "A constant force only moves the point where the forces balance (the resting stretch d = mg/k), as step 3 showed.",
      "About that shifted point the net force is still −k·y, the same as for a spring lying on a frictionless table.",
      "The period depends only on how the net force changes with position (k) and on how hard the mass is to accelerate (m).",
      "So on the Moon, with g six times smaller, the mass hangs higher but bounces with the same period; this follows from Newton's second law applied to the net force.",
      root="newton2")],
 # step 8: checks
 [why(f"Why is the speed greatest, |A|ω₀ = {sig(v_max)} m/s, as the mass passes the resting point?",
      "Before it reaches rest position the net force points toward that position, along the motion, so the mass keeps speeding up.",
      "After it passes, the net force points back, against the motion, so it slows down.",
      "So the speed is largest exactly at the crossing, where the net force (−k·y) is zero.",
      f"From the formula, velocity = −Aω₀ sin(ω₀t), whose largest size is |A|ω₀ = {sig(abs(A))} × {sig(w0)} = {sig(v_max)} m/s.",
      "Speeding up when force is along the motion and slowing down when against it is Newton's second law.",
      root="newton2"),
  why("Why does ½·k·A² equal ½·m·v_max², even though gravity also stores energy?",
      "Total stored energy is spring energy ½k(stretch)² plus gravitational energy mg × height.",
      "Writing stretch = d − y and height = y, the terms with y alone cancel because k·d = mg, leaving ½k·y² plus a constant.",
      "So, measured from rest position, spring + gravity together act like a single spring storing ½k·y².",
      f"At the turning points all energy is stored (½kA² = {sig(E_spring_form, 3)} J); at the centre all of it is kinetic (½m·v_max² = {sig(E_kin_max, 3)} J).",
      "They must be equal because total energy is conserved when only gravity and an ideal spring do work.",
      root="energy-conservation")],
]
_W = iter(W_)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)

steps = [
 step_w("Pick an axis and put zero where the mass hangs at rest",
  f"A mass hangs from a spring and sits still. We call [[up|law]] positive and put [[y = 0|given]] at that resting point. Then we pull it down to [[y = {sig(100 * y_i)} cm|given]] and let go. Measuring from the resting point, not from the spring's unstretched end, will make gravity drop out of the equation.",
  r"\text{up} = +y, \qquad \given{y=0}\ \text{at rest}, \qquad \given{y(0) = " + sig(100 * y_i) + r"\ \text{cm}}",
  what_if=[("If we chose down as positive", f"the release point becomes +{sig(100 * abs(y_i))} cm and every sign flips, but the mass bounces exactly the same way and the period is unchanged."),
           ("If we measured y from the spring's unstretched end", f"the resting point would be at y = {sig(-100 * d, 3)} cm and the net force would read −k·y − mg instead of −k·y: correct, but with an extra constant to carry.")],
  measure=["Clamp a metre stick next to the spring and read where the bottom of the mass sits at rest; that mark is y = 0.",
           "An ultrasonic motion sensor on the floor under the mass reads its distance from the sensor many times a second; subtracting the resting reading gives y (up positive, since distance from the floor grows when the mass rises).",
           "Film the mass beside a ruler and track it frame by frame in video-analysis software (e.g. Tracker)."],
  note="Model: ideal massless spring, point mass, motion only up and down, no air drag."),

 step_w("List the forces at a general position y",
  f"Two forces act. The spring is stretched by [[d − y]], where d is the resting stretch, so it pulls [[up]] with k(d − y). Gravity pulls [[down]] with [[mg = {sig(W, 4)} N|given]]. At the release point the stretch is {sig(100 * stretch_i, 4)} cm, so the spring pulls {sig(F_spring_i, 4)} N up against {sig(W, 4)} N down: a net [[{sig(F_net_i, 3)} N upward]].",
  r"F_\text{net} = \law{k\,(d-y)} - \given{m g}",
  what_if=[(f"At y = +{sig(100 * y_up)} cm (above rest) instead", f"the stretch shrinks to {sig(100 * (d - y_up), 3)} cm, the spring pulls only {sig(k * (d - y_up), 4)} N, and the net force is {sig(net_up, 3)} N: same size, now downward."),
           (f"If the spring were twice as stiff (k = {sig(2 * k)} N/m)", f"the resting stretch would halve to {sig(100 * d_2k, 3)} cm, and each centimetre away from rest would give {sig(2 * k / 100)} N of net force instead of {sig(k / 100)} N.")],
  measure=["A force sensor (or spring scale) between the ceiling and the spring reads the spring's tension, the upward pull k(d − y); at rest it reads the weight.",
           "A kitchen scale gives the mass m: it actually senses the downward push (the weight) and divides by g to display kilograms.",
           "Measure k by hanging known masses and reading each extra stretch with a ruler: k = extra weight ÷ extra stretch."],
  note="Hooke's law F = k × stretch is good for small stretches. An ideal spring also obeys it when squeezed (negative stretch), but a close-wound spring whose coils already touch, or a rubber band, cannot push, so for those the mass must stay below the unstretched length (|y| < d)."),

 step_w("At rest the forces balance, and gravity drops out",
  f"At y = 0 nothing moves, so k·d = mg, giving [[d = mg/k = {sig(100 * d, 3)} cm|unknown]]. Put that into the net force: k(d − y) − mg = (k·d − mg) − k·y = [[−k·y|law]]. The weight has not vanished; it is cancelled by the steady part of the spring's pull. What is left always points [[back toward rest|warn]].",
  r"k\,d = m g \;\Rightarrow\; \unknown{d=\tfrac{mg}{k}} = " + sig(100 * d, 3) + r"\ \text{cm}, \qquad \hl{F_\text{net} = -k\,y}",
  what_if=[(f"If the mass were doubled to {sig(2 * m)} kg", f"the resting stretch doubles to {sig(100 * d_2m, 3)} cm, but 4 cm below the new rest point the net force is still {sig(-k * y_i, 3)} N up: −k·y does not care about the weight."),
           (f"On the Moon (g = {sig(g_moon)} m/s²)", f"the mass hangs with only {sig(100 * d_moon, 3)} cm of stretch, yet the net force at 4 cm below rest is again {sig(-k * y_i, 3)} N.")],
  measure=["Ruler: the distance from the spring's unstretched end to where it ends with the mass hanging at rest is d.",
           f"A force sensor above the spring reads {sig(W, 4)} N with the mass at rest (the tension equals the weight), and {sig(F_spring_i, 4)} N while you hold the mass at the release point."],
  note="The cancellation needs the weight to be the same at every height of the swing; over a few centimetres g changes by far less than one part in a million."),

 step_w("Newton's second law gives the equation of motion",
  f"Acceleration = net force ÷ mass, so [[a = −(k/m)·y]]. The constant k/m = {sig(k / m)} s⁻² is a rate squared, so we name it [[ω₀²|unknown]] with ω₀ = √(k/m) = [[{sig(w0)} rad/s|unknown]]. At the release point the acceleration is {sig(a_i, 3)} m/s², upward.",
  r"m\,\ddot y = -k\,y \;\Rightarrow\; \hl{\ddot y = -\omega_0^2\,y}, \quad \unknown{\omega_0=\sqrt{k/m}} = " + sig(w0) + r"\ \text{rad/s}",
  what_if=[(f"If the mass were 4 times bigger ({sig(4 * m)} kg)", f"ω₀ halves to {sig(w_4m)} rad/s, and at 4 cm below rest the acceleration is only {sig(a_i_4m, 3)} m/s²: the same force moves a heavier mass more slowly."),
           (f"If the spring were 4 times stiffer ({sig(4 * k)} N/m)", f"ω₀ doubles to {sig(w_4k)} rad/s, and the acceleration at the release point is {sig(4 * a_i, 3)} m/s².")],
  measure=["A phone accelerometer (e.g. the phyphox app, 'acceleration with g') taped to the mass with one axis vertical: it reads about +9.81 m/s² while hanging at rest, because it senses the push or pull of its support, not gravity itself; subtract that resting reading to get ÿ.",
           "An ultrasonic motion sensor records y(t); its software differentiates twice to plot acceleration, which should be −ω₀² times the position graph."],
  note="A phone taped to the mass adds its own mass (often 150–200 g, comparable to our 0.200 kg) and so lowers ω₀: count it as part of m, or use a heavier mass."),

 step_w("Guess a solution: a cosine",
  f"We need a function whose second derivative is −ω₀² times itself. A cosine does it: differentiating [[cos(ω₀t + φ)]] twice gives −ω₀² cos(ω₀t + φ). So [[y = A cos(ω₀t + φ)|unknown]] works for any amplitude A and phase φ. Two free constants match the two things we can choose: where the mass starts and how fast.",
  r"y = A\cos(\omega_0 t+\varphi) \;\Rightarrow\; \ddot y = -\omega_0^2 A\cos(\omega_0 t+\varphi) = -\omega_0^2\,y",
  what_if=[("If we tried y = A·e^(ω₀t) instead", "its second derivative is +ω₀²·y, the wrong sign: that describes a force pushing the mass away from rest, which runs away instead of oscillating."),
           ("If we tried A cos(2ω₀t)", "its second derivative is −4ω₀²·y, four times too big, so it fails: only the rate ω₀ = √(k/m) fits this spring and mass.")],
  measure=["The motion sensor's position graph looks like a cosine; fitting A cos(ω₀t + φ) to it in the sensor software returns A, ω₀ and φ.",
           "Video tracking (Tracker) gives y at each frame; plotting it against time shows the same smooth up-and-down curve."],
  note="We checked the cosine by substitution; a theorem about such equations says there are no other solutions, so this form covers every possible motion."),

 step_w("Use the starting conditions to fix A and φ",
  f"Released [[from rest|given]] means velocity −Aω₀ sin φ = 0 at t = 0, so [[φ = 0]]. Then y(0) = A cos 0 = A, so [[A = {sig(100 * y_i)} cm|unknown]]. The motion is y(t) = {sig(100 * y_i)} cm × cos({sig(w0)} t): it starts at the bottom and rises.",
  r"\dot y(0)=0 \Rightarrow \varphi=0,\quad y(0)=A \;\Rightarrow\; \hl{y(t) = y_\text{i}\cos\!\big(\sqrt{k/m}\;t\big)}",
  what_if=[(f"If released at +{sig(100 * abs(y_i))} cm (above rest) instead", f"A = +{sig(100 * abs(y_i))} cm and the motion is the mirror image: it starts at the top and falls."),
           (f"If instead you gave it an upward push of {sig(v_push)} m/s as you let go at {sig(100 * y_i)} cm", f"the amplitude grows to √(4² + ({sig(100 * v_push / w0)})²) = {sig(100 * A_push, 3)} cm and the phase becomes φ = {sig(phi_push, 3)} rad; the period stays the same.")],
  measure=["Ruler: read the release position before letting go.",
           "In the video, the first two frames after release show nearly the same position, confirming the starting speed is zero."],
  note="Assumes the hand lets go cleanly, without a push or a tug; any starting speed changes A and φ (second what-if) but not the period."),

 step_w("Read off the period and frequency",
  f"The cosine repeats when ω₀t grows by 2π, so [[T = 2π/ω₀ = 2π√(m/k) = {sig(T, 3)} s|unknown]], a frequency of [[{sig(f, 3)} Hz|unknown]]. Neither the amplitude nor [[g|warn]] appears: gravity only shifted the resting point.",
  r"\unknown{T = 2\pi\sqrt{\tfrac{m}{k}}} = " + sig(T, 3) + r"\ \text{s}, \qquad f = \tfrac{1}{T} = " + sig(f, 3) + r"\ \text{Hz}",
  what_if=[(f"If the mass were 4 times bigger ({sig(4 * m)} kg)", f"T doubles to {sig(T_4m, 3)} s, because T grows with √m."),
           (f"If you pulled it down {sig(100 * A2)} cm instead of {sig(100 * abs(y_i))} cm", f"T stays {sig(T, 3)} s: twice the distance, but twice the force and twice the speed."),
           ("On the Moon", f"T is still {sig(T, 3)} s; only the resting stretch changes.")],
  measure=[f"Stopwatch: time 10 full bounces (about {sig(n10, 3)} s) and divide by 10, which shrinks your reaction-time error tenfold.",
           "A photogate at the resting point blocks twice per cycle; the time between every second block is T.",
           "Phone accelerometer: the time between neighbouring peaks of its acceleration trace is T."]),

 step_w("Check: top speed and energy",
  f"Velocity is −Aω₀ sin(ω₀t), so the [[top speed is |A|ω₀ = {sig(v_max)} m/s|unknown]], reached each time the mass passes rest. Energy agrees: ½kA² = [[{sig(E_spring_form, 3)} J]] stored at the ends equals ½m·v_max² = {sig(E_kin_max, 3)} J at the centre. A computer simulation of the raw forces (spring from its unstretched length, plus gravity) reproduces y(t), the period and the top speed.",
  r"v_\text{max} = |A|\,\omega_0 = " + sig(v_max) + r"\ \text{m/s},\qquad \tfrac12 k A^2 = \tfrac12 m v_\text{max}^2 = " + sig(E_spring_form, 3) + r"\ \text{J}",
  what_if=[(f"If you pulled it down {sig(100 * A2)} cm", f"the top speed doubles to {sig(v_max2)} m/s and the energy quadruples to {sig(E2, 3)} J, because energy grows with A²."),
           (f"If you pulled it down {sig(100 * A_slack)} cm (more than the {sig(100 * d, 3)} cm resting stretch)", f"near the top the mass would rise {sig(100 * (A_slack - d), 3)} cm above the spring's unstretched length. An ideal spring would be squeezed and the cosine would still hold, but a rubber band or a close-wound spring would go slack there, the mass would briefly fly freely, and the cosine formula would stop being correct.")],
  measure=["A photogate at the resting point with a card of known width on the mass: speed = card width ÷ time the beam is blocked.",
           "The motion sensor's velocity graph peaks at |A|ω₀ each time the position graph crosses zero.",
           "The accelerometer reading, after subtracting the resting 9.81 m/s², should swing between about +" + sig(a_max) + " m/s² at the bottom turning point and −" + sig(a_max) + " m/s² at the top one."],
  note="Real springs lose a little energy each bounce (internal friction, air drag), so the amplitude slowly shrinks while the period stays almost the same. A spring with mass m_s behaves roughly as if m were larger by m_s/3."),
]

exercise(
 "12-mass-on-a-spring", 12, "A mass bouncing on a spring", "Simple harmonic motion",
 "RES.8-005 Fall 2012, Simple Harmonic Motion and Introduction to Problem Solving (problem 1)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/simple-harmonic-motion-and-introduction-to-problem-solving-1/",
 "A small mass hangs from a light spring of stiffness k and rests in equilibrium. It is pulled a distance away from that resting point and let go from rest. Find its position at every later time, and how long one full bounce takes.",
 [("m", "mass", f"{sig(m)} kg (our example)"),
  ("k", "spring constant", f"{sig(k)} N/m (our example)"),
  ("yᵢ", "release position, measured up from rest", f"{sig(100 * y_i)} cm (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"y(t) = y_\text{i}\cos\!\Big(\sqrt{\tfrac{k}{m}}\,t\Big),\quad T = 2\pi\sqrt{\tfrac{m}{k}} = " + sig(T, 3) + r"\ \text{s}",
 "MIT's video arrives at the same result: a cosine with amplitude equal to the release position, angular frequency √(k/m) and period 2π√(m/k). The numbers here are our own example, and the build checks the formula against a step-by-step simulation of the raw spring and gravity forces.",
 course="8.03", verified="official",
)
