import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Simple Harmonic Motion and Introduction to Problem Solving",
# problem 2 of the video: a uniform rod hanging from a pivot at one end, given a sharp tap
# while vertical. MIT's video is symbolic; the numbers below are ours.
# MIT's result: theta(t) = (thetadot0/w0) sin(w0 t), w0 = sqrt(3g/2l), T = 2 pi sqrt(2l/3g).
# ---------------------------------------------------------------------------
g = 9.81          # m/s^2
l = 1.00          # m     a metre stick (our example)
m = 0.150         # kg    (our example)
wd0 = 0.500       # rad/s angular velocity just after the tap, anticlockwise (our example)

deg = 180 / math.pi
r_cm = l / 2
I = m * l ** 2 / 3
w0 = math.sqrt(3 * g / (2 * l))
T = 2 * math.pi / w0
f = 1 / T
A = wd0 / w0                       # amplitude, rad (theta = A sin(w0 t))
theta = lambda t: A * math.sin(w0 * t)
thetadot = lambda t: A * w0 * math.cos(w0 * t)
torque = lambda th: -m * g * r_cm * math.sin(th)

# --- Independent route 1: build I and the gravity torque by chopping the rod into N slices,
# without using l/2 or 1/3 anywhere.
N = 200000
dm = m / N
rs = [(i + 0.5) * l / N for i in range(N)]
I_sum = sum(dm * r * r for r in rs)
check(I_sum, I, "I from slices vs m l^2/3", rel=1e-8)
r_cm_sum = sum(dm * r for r in rs) / m
check(r_cm_sum, r_cm, "centre of mass from slices vs l/2", rel=1e-9)
for th in (0.05, A, 0.7, 2.0):
    tau_sum = sum(-dm * g * r * math.sin(th) for r in rs)
    check(tau_sum, torque(th), f"torque from slices at {th} rad", rel=1e-9)
coef = (m * g * r_cm_sum) / I_sum     # theta'' = -coef sin(theta), built from the sliced rod
check(coef, w0 ** 2, "sliced-rod coefficient vs 3g/2l", rel=1e-8)

# --- Independent route 2: RK4 simulation.
def simulate(th0, om0, tmax, lin=False, n=100000):
    dt = tmax / n; th, om = th0, om0; ths = [th]; oms = [om]
    acc = (lambda x: -coef * x) if lin else (lambda x: -coef * math.sin(x))
    for _ in range(n):
        k1t, k1o = om, acc(th)
        k2t, k2o = om + 0.5 * dt * k1o, acc(th + 0.5 * dt * k1t)
        k3t, k3o = om + 0.5 * dt * k2o, acc(th + 0.5 * dt * k2t)
        k4t, k4o = om + dt * k3o, acc(th + dt * k3t)
        th += dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        om += dt / 6 * (k1o + 2 * k2o + 2 * k3o + k4o)
        ths.append(th); oms.append(om)
    return dt, ths, oms

def crossings(dt, ths):
    """times where theta goes from - to + (upward zero crossings), linearly interpolated"""
    out = []
    for i in range(1, len(ths)):
        if ths[i - 1] < 0 <= ths[i]:
            out.append((i - 1 + ths[i - 1] / (ths[i - 1] - ths[i])) * dt)
    return out

# linearised equation: must reproduce A sin(w0 t) and T exactly
dt, ths, oms = simulate(0.0, wd0, 4.0, lin=True)
for tt in (0.1, 0.5, 1.3, 3.7):
    i = round(tt / dt)
    check(round(ths[i], 8), round(theta(i * dt), 8), f"linear sim theta({tt}) vs formula")
c = crossings(dt, ths)
check(round(c[1] - c[0], 6), round(T, 6), "linear sim period vs 2 pi sqrt(2l/3g)")

# full (sin) equation: amplitude from energy, period slightly longer
dtn, thn, omn = simulate(0.0, wd0, 4.0, lin=False)
A_sim = max(thn)
cos_max = 1 - I * wd0 ** 2 / (m * g * l)          # energy: 1/2 I wd0^2 = m g (l/2)(1 - cos thmax)
A_energy = math.acos(cos_max)
check(A_sim, A_energy, "nonlinear sim turning angle vs energy conservation", rel=1e-6)
cn = crossings(dtn, thn)
T_nl = cn[1] - cn[0]
T_series = T * (1 + A_energy ** 2 / 16 + 11 * A_energy ** 4 / 3072)
check(T_nl, T_series, "nonlinear period vs series", rel=2e-6)
T_nl_pct = 100 * (T_nl / T - 1)
A_lin_err_pct = 100 * (A_energy / A - 1)
sin_err_pct = 100 * (A - math.sin(A)) / A
assert T_nl_pct < 0.2 and A_lin_err_pct < 0.2

# energy at the turning point: kinetic energy after the tap
KE0 = 0.5 * I * wd0 ** 2
rise_cm = r_cm * (1 - math.cos(A_energy))
check(KE0, m * g * r_cm * (1 - math.cos(A_sim)), "energy: KE after tap = m g (rise of centre at the SIMULATED turning angle)", rel=1e-5)

# spin-over threshold: centre must rise by l (from -l/2 to +l/2)
wd_over = math.sqrt(2 * m * g * l / I)
check(wd_over, math.sqrt(6 * g / l), "spin-over threshold = sqrt(6g/l)")
_, tha, _ = simulate(0.0, 1.01 * wd_over, 3.0, n=60000)
_, thb, _ = simulate(0.0, 0.99 * wd_over, 3.0, n=60000)
assert max(tha) > math.pi and max(thb) < math.pi, "spin-over threshold check"

# tap: struck at the bottom end, distance l from the pivot: J l = I wd0
J = I * wd0 / l

# numbers used in the what-ifs
tau_A = torque(A)
alpha_A = tau_A / I
tau_10 = torque(math.radians(10))
tau_90 = torque(math.pi / 2)
clip = 0.050; r_clip_cm = (m * r_cm + clip * l) / (m + clip)
I_point = m * l ** 2
I_centre = m * l ** 2 / 12
wdth = 0.025; I_width_frac = (m * wdth ** 2 / 12) / I
coef_half = 3 * g / (2 * 0.5)
A30 = math.radians(30); sin30_err = 100 * (A30 - math.sin(A30)) / A30
A2 = 2 * wd0 / w0; sin2_err = 100 * (A2 - math.sin(A2)) / A2
T_simple = 2 * math.pi * math.sqrt(l / g)
T_quarter = 2 * math.pi * math.sqrt(2 * 0.25 / (3 * g))
g_moon = 1.62; T_moon = 2 * math.pi * math.sqrt(2 * l / (3 * g_moon))
L_eq = 2 * l / 3
check(2 * math.pi * math.sqrt(L_eq / g), T, "equivalent simple pendulum 2l/3")
n10 = 10 * T
scale_horiz = m * g * r_cm / l        # spring scale at the free end holding the rod horizontal

W = [
 # step 1: picture and angle
 [why("Why measure the angle from the hanging-straight-down position?",
      "Because that is the position where the rod hangs at rest (the only stable resting position; balanced straight up it would topple at the slightest nudge), so 'swinging' means moving away from it and back.",
      "The rod can hang still there because its weight, acting at its middle, then pulls along a vertical line that passes straight through the pivot.",
      "A pull along a line through the pivot cannot turn the rod, because its lever arm (the perpendicular distance from the pivot to the force's line) is zero.",
      "A zero lever arm means zero turning effect because turning effect, torque, is force × lever arm.",
      "Torque is defined that way because, with that definition, rotation about a fixed axis obeys a simple law, τ = Iα.",
      root="def-torque-inertia"),
  why("Why may we call anticlockwise positive?",
      "Because the rod swings exactly the same whichever turning sense we call positive; only the signs we write down change.",
      "The predicted motion is unchanged because the law we use, τ = Iα, keeps exactly the same form after the flip: both sides change sign together.",
      "Both sides change sign together because τ and α each change sign when the + sense is reversed, while I (a sum of mass × distance², with no direction) stays positive.",
      "τ and α change sign because each is a 'how much turning in the + sense' number: θ, θ̇ and θ̈ are all counted from the chosen + sense, and so is the torque.",
      "Those numbers are counted from a chosen sense because picking a + sense of rotation is attaching a label to the real rotation, like choosing which way an x-axis points; the real rod moves the same before we choose.",
      root="def-coordinates")],
 # step 2: forces
 [why(f"Why can the whole weight be treated as acting at the middle, l/2 = {sig(100 * r_cm)} cm from the pivot?",
      "Because the turning effects of gravity on all the little pieces of the rod add up to exactly the turning effect of the full weight mg placed at the centre of mass.",
      "They add up that way because each piece's torque is (its mass × g) × (its distance r from the pivot) × sin θ, and g sin θ is a common factor of every term, so the sum is g sin θ × Σ(mass × r).",
      "g sin θ is a common factor because every piece feels the same g (over a metre, g changes by less than one part in a million) and every piece of a straight rod is tilted by the same θ.",
      "Σ(mass × r) equals m × (average distance of the mass from the pivot), and that average distance is, by definition, where the centre of mass is.",
      "For a uniform rod that average is l/2, because equal amounts of mass sit at every distance from 0 to l, and the average of evenly spread values between 0 and l is the midpoint.",
      root="math"),
  why("Why does the nail's push on the rod not appear in the rotation equation?",
      "Because its torque about the pivot is zero.",
      "Its torque is zero because it acts at the pivot itself, so the lever arm (perpendicular distance from the pivot to the force's line) is zero.",
      "A zero lever arm gives zero torque because the size of a torque is force × lever arm, whatever the size or direction of the force.",
      "The size of a torque is force × lever arm because torque is defined as r × F, and |r × F| = |F| × (|r| sin angle), where |r| sin angle is exactly the perpendicular distance.",
      "Torque is defined as r × F (not as the force alone) because with that definition rotation about a fixed axis obeys the simple law τ = Iα; so a force with zero torque about the pivot drops out of that law, which is why we take torques about the pivot.",
      root="def-torque-inertia")],
 # step 3: torque
 [why("Why is the size of gravity's torque mg·(l/2)·sin θ?",
      "Torque = force × lever arm, the force is the weight mg, and the lever arm is the perpendicular distance from the pivot to the vertical line through the centre.",
      "The perpendicular distance from the pivot to a vertical line is a horizontal distance, because a line perpendicular to a vertical line is horizontal.",
      "That horizontal distance is the centre's sideways offset from below the pivot, (l/2) sin θ.",
      "The offset is (l/2) sin θ because the pivot, the centre and the point straight below the pivot at the centre's height form a right triangle whose slanted side is the half-rod of length l/2, at angle θ to the vertical.",
      "In a right triangle the side opposite an angle equals hypotenuse × sine of that angle; that is the definition of the sine.",
      root="math"),
  why("Why the minus sign in τ = −mg(l/2) sin θ?",
      "The minus sign makes the torque's sign always opposite to θ's (sin θ has the same sign as θ between −180° and 180°), so gravity always turns the rod back toward the vertical.",
      "Gravity really does always turn it back, because the weight pulls straight down on the centre, which sits off to one side of the pivot whenever θ ≠ 0.",
      "A downward pull on a point off to one side of a pivot turns that point downward around the pivot, toward the spot directly beneath the pivot.",
      "It turns that way because the torque's direction is that of r × F: with r pointing down-and-right (a hanging rod swung anticlockwise moves its lower part to the right) and F straight down, r × F points into the page, which is clockwise, the negative sense.",
      "The direction of a torque is set by the right-hand rule applied to r × F, which is part of the definition of torque.",
      root="def-torque-inertia")],
 # step 4: moment of inertia
 [why(f"Why is the rod's moment of inertia about its end ⅓ml² = {sig(I, 3)} kg·m²?",
      "The moment of inertia is the sum of (mass × distance²) over all the pieces of the rod.",
      "Cutting the rod into thin slices of length dr, each slice has mass (m/l)·dr, because the rod is uniform: its mass is spread evenly, m/l per metre.",
      "So the sum becomes the integral of (m/l)·r² dr from r = 0 to r = l, which is (m/l) × l³/3 = ml²/3.",
      "The integral of r² from 0 to l is l³/3 because the rate of change of r³/3 is r², and adding up a rate of change over a stretch gives the total change over that stretch.",
      "That 'adding up a rate gives the total change' is the fundamental theorem of calculus.",
      root="math-calculus"),
  why("Why does mass far from the pivot count with distance squared, not just distance?",
      "Because one factor of r comes from how fast that piece has to move, and another from its lever arm.",
      "The first factor: a piece at distance r moves around a circle with speed r × (angular velocity), so to give the rod an angular acceleration α the piece needs a linear acceleration r·α.",
      "The second factor: to give a piece of mass dm that acceleration takes a push dm·r·α along its circle, and a push applied at distance r costs a torque r × (dm·r·α) = dm·r²·α.",
      "The push needed is dm × (acceleration) because force = mass × acceleration.",
      "That is Newton's second law, the experimental law connecting force and motion.",
      root="newton2")],
 # step 5: tau = I alpha
 [why("Why may we use τ = Iα for the swinging rod?",
      "Because the rod is rigid and turns about a fixed pivot, so every piece moves on a circle with the same angular acceleration α, and adding up 'torque = dm·r²·α' (step 4) over all pieces gives total torque = Iα.",
      "In that total, only the external torques (gravity, the nail) survive, because the torques of the forces the pieces exert on each other cancel in pairs.",
      "A pair cancels because the two forces are equal, opposite and act along the same line, so they have the same lever arm about the pivot and opposite turning senses: their torques add to zero.",
      "The two forces are equal, opposite and along the line joining the pieces because the pieces push and pull on each other through the bonds between their atoms, and such pairs obey Newton's third law (in its 'along the joining line' form).",
      "Newton's third law applies here because these are contact (electromagnetic) forces between nearly stationary neighbouring atoms, the situation in which the third law has been tested and holds.",
      root="newton3"),
  why("Why does the rod's mass cancel out of the equation of motion?",
      "Because both the torque, mg(l/2) sin θ, and the moment of inertia, ⅓ml², are proportional to m, so dividing one by the other removes m.",
      "Both are proportional to m because, piece by piece, the weight of a slice and its resistance to being accelerated are both proportional to the slice's mass.",
      "The weight of a slice is proportional to its mass because every slice, left free, would fall with the same acceleration g.",
      "If everything falls with the same g, then by F = ma the pull of gravity on each slice must be its mass times g.",
      "That all masses fall with the same acceleration is a measured fact, the equivalence principle.",
      root="gravity-g")],
 # step 6: small angle
 [why(f"Why is replacing sin θ by θ only {sig(sin_err_pct, 2)}% off at our largest angle, {sig(A * deg, 3)}°?",
      "Because for an angle θ in radians, sin θ falls short of θ by about θ³/6, a fraction θ²/6 of θ, and at θ = " + sig(A, 3) + " rad that fraction is about " + sig(100 * A ** 2 / 6, 2) + "%.",
      "The shortfall is about θ³/6 because the Taylor series of the sine is θ − θ³/6 + θ⁵/120 − …, and for small θ each later term is far smaller than the one before.",
      "The series has those coefficients because the coefficients of a Taylor series come from the function's derivatives at 0, and the derivatives of sin at 0 are 0, 1, 0, −1, 0, 1, … in turn.",
      "The first derivative of sin at 0 is exactly 1 only when angles are in radians, because a radian is defined as arc length ÷ radius, and on a circle of radius 1 the arc for angle θ has length θ while sin θ is the height of its end above the axis, and for a tiny angle that arc and that height become the same length.",
      "That the derivatives at a point fix the series (for well-behaved functions like the sine) is Taylor's theorem, proved from the definition of the derivative.",
      root="math-calculus"),
  why("Why is θ̈ = −ω₀²θ solved by sines and cosines?",
      "Because differentiating sin(ω₀t) twice gives −ω₀² sin(ω₀t), and the same holds for cos(ω₀t): the second derivative is −ω₀² times the function itself, exactly what the equation demands.",
      "Each differentiation brings out a factor ω₀ because of the chain rule: the inside of the sine changes at rate ω₀.",
      "Two differentiations leave one overall minus sign because sin → cos → −sin.",
      "Those derivative rules for sine and cosine follow from the limit definition of the derivative together with sin x / x → 1 as x → 0 (in radians).",
      "These are results of calculus, proved from the definition of a limit.",
      root="math-calculus")],
 # step 7: initial conditions
 [why("Why is θ(0) = 0, even though the tap sets the rod moving?",
      "Because at the instant the tap ends the rod is still hanging vertically: the tap changes its angular velocity, not its angle.",
      "The tap can change the angular velocity almost instantly but not the angle, because a large torque acting briefly gives a finite change of angular velocity (torque × time = I × change of θ̇), whereas the angle can change only through the angular velocity, which stays at most θ̇₀ throughout.",
      f"The angle can change only through the angular velocity because the total change of angle is the sum of θ̇ × (tiny time) over the interval; at most {sig(wd0)} rad/s for, say, a millisecond gives at most {sig(wd0 * 1e-3 * deg, 2)}°.",
      "That sum gives the change of angle because angular velocity is defined as the rate of change of angle, and adding up a rate of change over an interval gives the total change (the fundamental theorem of calculus).",
      "Angular velocity being 'the rate of change of angle' is a definition: the rotational version of velocity as the rate of change of position.",
      root="def-velocity"),
  why(f"Why is the amplitude θ̇₀/ω₀ = {sig(A, 3)} rad = {sig(A * deg, 3)}°?",
      f"Because the solution A sin(ω₀t) has angular velocity Aω₀ at t = 0, and that must equal θ̇₀, the angular velocity the tap gave; so A = θ̇₀/ω₀ = {sig(wd0)} ÷ {sig(w0, 4)} = {sig(A, 3)} rad, and with 1 rad = 180/π ≈ {sig(deg, 4)}° that is {sig(A * deg, 3)}°.",
      "Its angular velocity at t = 0 is Aω₀ because its angular velocity at any time is Aω₀ cos(ω₀t), and cos 0 = 1.",
      "Its angular velocity is Aω₀ cos(ω₀t) because angular velocity is the rate of change of the angle, and the rate of change of A sin(ω₀t) is Aω₀ cos(ω₀t).",
      "That derivative carries the factor ω₀ because of the chain rule: the angle inside the sine grows at rate ω₀, and the sine changes at rate cos(that angle) per unit of angle.",
      "The chain rule and the derivative of the sine (which needs sin x / x → 1 for x in radians) are proved from the definition of the derivative.",
      root="math-calculus")],
 # step 8: period and checks
 [why(f"Why is the period 2π/ω₀ = 2π√(2l/3g) = {sig(T, 3)} s?",
      f"Because the motion repeats once ω₀t has grown by 2π, which takes ω₀T = 2π, so T = 2π/ω₀; with ω₀ = √(3g/2l) = {sig(w0, 4)} rad/s this is 2π√(2l/3g) = {sig(T, 3)} s.",
      "The motion repeats once ω₀t has grown by 2π because θ(t) is a sine of ω₀t, and the sine of an angle repeats every 2π radians.",
      "The sine repeats every 2π because it is the vertical coordinate of a point going round a circle of radius 1, and one full turn brings the point back to where it started.",
      "One full turn is 2π radians because the radian measures angle as arc length on a circle of radius 1, and the whole way round that circle is 2π.",
      "The circumference of a circle of radius 1 is 2π because π is defined as circumference ÷ diameter, and the diameter is 2.",
      root="math"),
  why(f"Why does the rod swing faster than a simple pendulum 1 m long ({sig(T_simple, 3)} s)?",
      "Because ω₀² is (gravity's torque per radian of tilt) ÷ (moment of inertia) (steps 5–6), and for the rod that ratio is 3/2 of the 1 m simple pendulum's, so ω₀ is √1.5 times larger and the period is 1/√1.5 = " + sig(1 / math.sqrt(1.5), 3) + " times as long.",
      "The ratio is 3/2 because, compared with all the mass at the far end, the torque falls to ½ (the weight acts at l/2 instead of l) but the moment of inertia falls to ⅓ (⅓ml² instead of ml²).",
      "Inertia falls more than torque because each piece's share of the inertia grows with its distance² while its share of the torque grows only with its distance, so pieces near the pivot add relatively more torque than inertia.",
      "A piece's torque grows only with distance because its weight is the same wherever it sits and only its lever arm grows; its inertia grows with distance² because, at a given turning rate, it must also move (and be accelerated) proportionally faster (step 4).",
      "A piece that must be accelerated more needs a proportionally bigger push because force = mass × acceleration, Newton's second law.",
      root="newton2"),
  why(f"Why does energy conservation give almost the same turning angle, {sig(A_energy * deg, 3)}°?",
      f"Because the kinetic energy given by the tap, ½Iθ̇₀² = {sig(1000 * KE0, 3)} mJ, must all be stored as height of the centre at the turning point, mg(l/2)(1 − cos θ_max); solving gives θ_max = {sig(A_energy * deg, 4)}°, only {sig(A_lin_err_pct, 2)}% more than the small-angle {sig(A * deg, 4)}° (the exact restoring torque, ∝ sin θ, is slightly weaker than the approximate one, ∝ θ, so the rod swings a little further).",
      f"It is all stored as height because at the turning point the rod is momentarily still, so its kinetic energy is zero; the centre, moving on a circle of radius l/2, has then risen (l/2)(1 − cos θ_max) = {sig(1000 * rise_cm, 3)} mm.",
      "None of it goes anywhere else because the only force that does work is gravity: the nail's force acts at a point that does not move.",
      "A force acting at a point that does not move does no work because work is force × distance moved along the force, and that distance is zero.",
      "With no work done except by gravity, kinetic plus gravitational potential energy stays constant: our model has no friction or drag, and total energy is conserved.",
      root="energy-conservation")],
]
_W = iter(W)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)

steps = [
 step_w("Picture the rod and choose how to measure its angle",
  f"A uniform rod, length [[l = {sig(l)} m|given]], hangs straight down from a nail through one end. We describe it by one number, the angle [[θ|unknown]] between the rod and the vertical, with [[anticlockwise positive|law]]. At t = 0 it hangs straight (θ = 0) and a quick tap sets it turning at [[θ̇₀ = {sig(wd0)} rad/s|given]].",
  r"\theta = 0 \text{ hanging straight down}, \qquad \text{anticlockwise} = +, \qquad \given{\theta(0)=0,\ \dot\theta(0) = " + sig(wd0) + r"\ \text{rad/s}}",
  what_if=[("If we chose clockwise as positive", f"the tap gives θ̇₀ = {sig(-wd0)} rad/s and every angle flips sign, but the rod swings exactly the same and the period is unchanged."),
           ("If we measured θ from the horizontal instead", "hanging straight would be θ = −90°, and gravity's torque would be written with cos θ instead of sin θ: correct, but the 'small angle' trick in step 6 would no longer apply directly.")],
  measure=["Clamp a protractor behind the nail and read the rod's angle against it, or film it and read angles from the video frames.",
           "A phone gyroscope (e.g. the phyphox app) taped to the rod reads angular velocity in rad/s about each of its axes; the axis parallel to the nail (perpendicular to the plane of the swing) gives θ̇ directly, and integrating it gives θ.",
           "Video-analysis software (e.g. Tracker): mark the pivot and the rod's free end in each frame and it computes the angle from the vertical."],
  note="Model: a rigid, uniform, thin rod turning freely about a fixed horizontal axis at one end; no friction at the nail and no air drag."),

 step_w("List the forces and where they act",
  f"Only two things touch or pull the rod. [[Gravity|law]] pulls every piece down; added up, it acts like the full weight [[mg = {sig(m * g, 3)} N|given]] at the rod's middle, [[l/2 = {sig(100 * r_cm)} cm|given]] from the pivot. The [[nail|warn]] pushes on the rod at the pivot itself. We will take turning effects about the pivot, so the nail's unknown push drops out.",
  r"\vec F_\text{grav} = m\vec g \ \text{at}\ \given{r_\text{cm} = \tfrac{l}{2}}, \qquad \vec F_\text{nail}\ \text{at the pivot}\ (r = 0)",
  what_if=[("If the nail went through the rod's middle instead", "gravity's line would pass through the pivot at every angle, so it would never turn the rod back: after a tap the (frictionless) rod would keep spinning at constant speed instead of swinging."),
           (f"If a {sig(1000 * clip)} g clip were fixed to the free end", f"the combined centre of mass would move down to {sig(100 * r_clip_cm, 3)} cm from the pivot, so gravity would have a longer lever arm.")],
  measure=["Balance the rod on one finger: the balance point is the centre of mass; a ruler then gives its distance from the nail hole.",
           "A kitchen scale gives m: it senses the downward push of the rod (its weight) and divides by g to display kilograms.",
           f"Hold the rod horizontal by a spring scale hooked at its free end, with the nail as the other support: the scale reads {sig(scale_horiz, 3)} N = mg/2, which confirms the weight acts at the middle (torque balance about the nail)."],
  note="Treating the weight as acting at the centre of mass is exact here because g is uniform over the rod. A real metre stick is not perfectly uniform; the balance-point test shows how far off its centre is."),

 step_w("Gravity's torque, with the right sign",
  f"The lever arm of the weight is the [[sideways offset of the middle|law]], (l/2) sin θ. Gravity always turns the rod [[back toward vertical|warn]], so when θ is positive the torque is negative: τ = −mg(l/2) sin θ. At the largest angle reached here, {sig(A * deg, 3)}°, that is [[{sig(tau_A, 3)} N·m]].",
  r"\law{\tau = -\,m g\,\tfrac{l}{2}\,\sin\theta}",
  what_if=[("At θ = 10°", f"τ = {sig(tau_10, 3)} N·m; at θ = 90° (rod horizontal) it reaches its largest size, {sig(abs(tau_90), 3)} N·m (clockwise), because the lever arm is then the full l/2."),
           ("If the minus sign were dropped", "gravity would push the rod further away from vertical the more it tilted; the 'solution' would grow exponentially instead of swinging, which no real hanging rod does.")],
  measure=["A torque can be read with a spring scale: hold the rod at angle θ with the scale pulling at right angles to the rod at its free end; scale reading × l is the size of gravity's torque.",
           "Protractor plus ruler: measure θ and the horizontal offset of the balance point from below the nail; weight × offset is the torque."],
  note="sin θ (not θ) is exact here; the approximation comes later, in step 6."),

 step_w("How hard is the rod to turn? Its moment of inertia",
  f"Turning resistance depends on how far each piece is from the pivot, [[squared|law]]. Adding (mass × distance²) along a uniform rod from its end gives [[I = ⅓ml² = {sig(I, 3)} kg·m²|unknown]]. A computer sum over {N:,} thin slices gives the same value.",
  r"\unknown{I} = \int_0^{l} \tfrac{m}{l}\,r^2\,dr = \tfrac13 m l^2 = " + sig(I, 3) + r"\ \text{kg}\cdot\text{m}^2",
  what_if=[("If all the mass were at the free end (a 'simple pendulum')", f"I would be ml² = {sig(I_point, 3)} kg·m², three times larger."),
           ("If the pivot were at the middle", f"I would be ml²/12 = {sig(I_centre, 3)} kg·m², four times smaller, since no piece is more than l/2 from the axis."),
           (f"Allowing for the stick's {sig(100 * wdth)} cm width", f"adds only m·w²/12, a fraction {sig(I_width_frac, 2)} of I: the thin-rod formula is excellent for a metre stick.")],
  measure=["Weigh the rod (kitchen scale) and measure its length with a tape; then compute ⅓ml².",
           "Time small swings and work backwards: I = m·g·d·T²/(4π²), with d the measured distance from the nail to the balance point; using the measured d (not l/2) means this does not assume the rod is uniform."],
  note="⅓ml² assumes the mass is spread evenly; a stick with heavy end caps has a larger I."),

 step_w("Newton's law for rotation gives the equation of motion",
  f"Torque = moment of inertia × angular acceleration. Putting in steps 3 and 4: −mg(l/2) sin θ = ⅓ml²·θ̈. The [[mass cancels|law]] and we get θ̈ = −(3g/2l) sin θ, with 3g/2l = [[{sig(w0 ** 2, 4)} s⁻²]]. At {sig(A * deg, 3)}° the angular acceleration is {sig(alpha_A, 3)} rad/s².",
  r"-m g\tfrac{l}{2}\sin\theta = \tfrac13 m l^2\,\ddot\theta \;\Rightarrow\; \hl{\ddot\theta = -\tfrac{3g}{2l}\,\sin\theta}",
  what_if=[(f"If the rod were twice as heavy ({sig(2 * m)} kg)", f"nothing changes: θ̈ = −{sig(w0 ** 2, 4)} sin θ s⁻², because torque and inertia both double."),
           ("If the rod were half as long (0.5 m)", f"the coefficient doubles to {sig(coef_half, 4)} s⁻²: shorter rods swing faster.")],
  measure=["The phone gyroscope's θ̇ trace, differentiated in the app (or as slope of the graph), gives θ̈; plot it against θ from video to see the straight line of slope −3g/2l at small angles.",
           "Release the rod from rest at a known angle and film it: the first few frames show the angle changing by about ½θ̈t², which gives θ̈."],
  note="This equation is exact for the model (rigid uniform rod, frictionless pivot) but it is nonlinear because of sin θ; it has no answer in elementary functions."),

 step_w("Small swings: replace sin θ by θ",
  f"For small angles in [[radians|warn]], sin θ ≈ θ. At our biggest angle, {sig(A * deg, 3)}°, sin θ is only [[{sig(sin_err_pct, 2)}% smaller than θ]]. The equation becomes θ̈ = −ω₀²θ, the same shape as the mass on a spring, with [[ω₀ = √(3g/2l) = {sig(w0, 4)} rad/s|unknown]].",
  r"\sin\theta\approx\theta \;\Rightarrow\; \hl{\ddot\theta = -\omega_0^2\,\theta}, \qquad \unknown{\omega_0 = \sqrt{\tfrac{3g}{2l}}} = " + sig(w0, 4) + r"\ \text{rad/s}",
  what_if=[("If the rod swung out to 30°", f"sin θ would be {sig(sin30_err, 2)}% smaller than θ, and the small-angle result would start to drift noticeably from the real motion."),
           (f"If the tap were twice as strong ({sig(2 * wd0)} rad/s)", f"the swing reaches about {sig(A2 * deg, 3)}°, where sin θ is {sig(sin2_err, 2)}% smaller than θ: still a good approximation.")],
  measure=["Compare: the computer simulation of the full sin θ equation (run in the build) reaches its turning point only " + sig(A_lin_err_pct, 2) + "% further out than the small-angle formula predicts.",
           f"Calculator in radian mode: sin({A:.4f}) = {math.sin(A):.4f}, versus θ = {A:.4f}."],
  note=f"The approximation only works with θ in radians; in degrees sin θ ≈ θ is badly wrong (sin {A * deg:.2f}° ≈ {math.sin(A):.3f}, not {A * deg:.2f}). It is good to about 1% up to roughly {math.degrees(math.sqrt(0.06)):.0f}° (where θ²/6 = 1%), and is {sig(sin_err_pct, 2)}% off here."),

 step_w("Fit the solution to the tap",
  f"The general solution is θ = A cos(ω₀t + φ). [[Still vertical at t = 0|given]] means A cos φ = 0, so φ = ±π/2. Taking φ = −π/2 turns cos(ω₀t − π/2) into sin(ω₀t) (φ = +π/2 gives the same curve with a negative A); matching the starting angular speed θ̇₀ then gives the amplitude [[A = θ̇₀/ω₀ = {sig(A, 4)} rad = {sig(A * deg, 3)}°|unknown]]. So θ(t) = {sig(A, 4)} rad × sin({sig(w0, 4)} t).",
  r"\theta(0)=0 \Rightarrow \varphi=-\tfrac{\pi}{2},\quad \dot\theta(0)=\dot\theta_0 \;\Rightarrow\; \hl{\theta(t) = \frac{\dot\theta_0}{\omega_0}\,\sin(\omega_0 t)}",
  what_if=[(f"If the tap were twice as strong ({sig(2 * wd0)} rad/s)", f"the amplitude doubles to {sig(A2 * deg, 3)}° and the timing stays the same."),
           ("If instead you pulled the rod aside to 5° and let go from rest", "the sine becomes a cosine: θ = 5° × cos(ω₀t), starting at the edge of the swing instead of the middle, with the same ω₀."),
           (f"If the tap were hit at the bottom end", f"it must deliver an impulse J = Iθ̇₀/l = {sig(J, 3)} N·s to give {sig(wd0)} rad/s; hit at the middle it would need twice that.")],
  measure=["Video: the largest angle in the frames is the amplitude A; the time from the tap to that frame should be a quarter period.",
           "The phone gyroscope's θ̇ peak right after the tap is θ̇₀ (the phone's own mass must be counted in I).",
           "A force sensor on a small hammer records force vs time during the tap; the area under that curve is the impulse J, and θ̇₀ = J·(distance from pivot)/I."],
  note="Assumes the tap is short compared with the period and hits perpendicular to the rod. A slanted blow gives a smaller θ̇₀ for the same impulse (only the part perpendicular to the rod turns it); a long push also moves the rod while it acts, so θ(0) would no longer be 0."),

 step_w("Read off the period, and check it two other ways",
  f"The sine repeats when ω₀t grows by 2π, so [[T = 2π√(2l/3g) = {sig(T, 3)} s|unknown]] ({sig(f, 3)} Hz). That is a simple pendulum {sig(100 * L_eq, 3)} cm long, and [[faster than a 1 m simple pendulum|warn]] ({sig(T_simple, 3)} s). A computer simulation of the full sin θ equation gives a period only {sig(T_nl_pct, 2)}% longer, and energy conservation confirms the {sig(A_energy * deg, 3)}° turning angle.",
  r"\unknown{T = 2\pi\sqrt{\tfrac{2l}{3g}}} = " + sig(T, 3) + r"\ \text{s}, \qquad \tfrac12 I\dot\theta_0^2 = m g\tfrac{l}{2}(1-\cos\theta_\text{max})",
  what_if=[("If the rod were 25 cm long", f"T = {sig(T_quarter, 3)} s: half the period for a quarter of the length, because T grows with √l."),
           (f"On the Moon (g = {sig(g_moon)} m/s²)", f"T = {sig(T_moon, 3)} s: weaker gravity gives a weaker restoring torque, while the inertia is unchanged."),
           (f"If the tap gave more than √(6g/l) = {sig(wd_over, 3)} rad/s", "the centre would rise past the top of its circle and the rod would go right over the nail; without friction it would then keep turning round and round. The build's simulation confirms the rod swings back just below this speed and goes over just above it.")],
  measure=[f"Stopwatch: time 10 full swings (about {sig(n10, 3)} s) and divide by 10, which shrinks your reaction-time error tenfold.",
           "A photogate below the nail, where the rod's free end passes, is blocked twice per cycle; the time between every second block is T.",
           "Phone gyroscope: the time between neighbouring positive peaks of its θ̇ trace is T (a positive peak and the next negative one are only T/2 apart) (count the phone's mass, or use a heavier stick)."],
  note="Real pivots have friction and the air drags on the stick, so the swing slowly dies away; the period changes very little. A phone or clip on the stick changes both the centre of mass and I, and so changes T."),
]

exercise(
 "15-rod-pendulum-tap", 15, "A hanging rod given a tap", "Physical pendulum (small oscillations)",
 "RES.8-005 Fall 2012, Simple Harmonic Motion and Introduction to Problem Solving (problem 2)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/simple-harmonic-motion-and-introduction-to-problem-solving-1/",
 "A uniform rod of mass m and length l hangs straight down from a pivot through one end. While it hangs still, a quick tap sets it turning with angular velocity θ̇₀. Does it spin or swing? Find its angle at every later time for small swings, and how long one full swing takes.",
 [("l", "rod length", f"{sig(l)} m (our example: a metre stick)"),
  ("m", "rod mass", f"{sig(m)} kg (our example)"),
  ("θ̇₀", "angular velocity just after the tap", f"{sig(wd0)} rad/s (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"\theta(t) = \frac{\dot\theta_0}{\omega_0}\sin(\omega_0 t),\quad \omega_0=\sqrt{\tfrac{3g}{2l}},\quad T = 2\pi\sqrt{\tfrac{2l}{3g}} = " + sig(T, 3) + r"\ \text{s}",
 "MIT's video reaches the same result: for small swings the angle is (θ̇₀/ω₀) sin(ω₀t) with ω₀ = √(3g/2l), so the period is 2π√(2l/3g). The numbers are our own example; the build rebuilds the moment of inertia and torque from thin slices, simulates the full sin θ equation, and checks the turning angle by energy conservation.",
 course="8.03", verified="official",
)
