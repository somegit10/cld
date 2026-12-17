import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# ---------------- givens (MIT derives a symbolic relation; the concrete question and numbers are ours) ----------------
m, th_deg, mu, vi, dx, g = 2.0, 30.0, 0.25, 1.0, 3.0, 9.8
th = math.radians(th_deg)
s, c = math.sin(th), math.cos(th)

# ---------------- forces ----------------
W = m * g
F_along = m * g * s            # gravity's part down the slope
F_perp = m * g * c             # gravity's part into the slope
N = F_perp                     # no motion perpendicular to the slope
f = mu * N                     # kinetic friction, up the slope
check(N * N + F_along * F_along, W * W, "gravity's two parts rebuild mg (Pythagoras)")

# ---------------- work-energy route (official) ----------------
Wg = F_along * dx
Wf = -f * dx
Wn = 0.0
Wtot = Wg + Wf + Wn
Ki = 0.5 * m * vi ** 2
Kf = Ki + Wtot
vf = math.sqrt(2 * Kf / m)
drop = dx * s
check(Wg, m * g * drop, "gravity's work = m g × vertical drop")

# Check 1: forces -> constant acceleration -> kinematics
a = (F_along - f) / m
check(a, g * (s - mu * c), "a = g (sin - mu cos)")
check(vf ** 2, vi ** 2 + 2 * a * dx, "work-energy v_f^2 = kinematics v_f^2")
t_slide = (vf - vi) / a
check(vi * t_slide + 0.5 * a * t_slide ** 2, dx, "distance covered in t_slide is dx")

# Check 2: independent numerical time-stepping of F = ma with semi-implicit Euler, tiny steps
def simulate(mu_k, theta, v0, dist=None, dt=1e-6):
    x, v, t = 0.0, v0, 0.0
    while True:
        fr = mu_k * m * g * math.cos(theta) if v > 0 else 0.0   # friction opposes motion (down-slope motion only here)
        acc = (m * g * math.sin(theta) - fr) / m
        v_new = v + acc * dt
        x_new = x + 0.5 * (v + v_new) * dt
        t += dt
        if dist is not None and x_new >= dist:
            frac = (dist - x) / (x_new - x)
            return v + frac * (v_new - v), t
        if v_new <= 0:
            frac = v / (v - v_new)
            return x + frac * (x_new - x), t
        x, v = x_new, v_new
v_sim, t_sim = simulate(mu, th, vi, dist=dx)
check(v_sim, vf, "time-stepping simulation gives the same final speed", rel=1e-6)
check(t_sim, t_slide, "time-stepping simulation gives the same slide time", rel=1e-4)

# Check 3: energy bookkeeping -- drop in gravitational PE = gain in KE + heat from friction
heat = f * dx
check(m * g * drop, (Kf - Ki) + heat, "PE lost = KE gained + heat")

# ---------------- what-ifs ----------------
vf_nofric = math.sqrt(vi ** 2 + 2 * g * s * dx)
v_long = math.sqrt(vi ** 2 + 2 * a * 2 * dx)
def vf_at(theta_deg, mu_k=mu):
    tt = math.radians(theta_deg)
    return math.sqrt(vi ** 2 + 2 * g * (math.sin(tt) - mu_k * math.cos(tt)) * dx)
vf45 = vf_at(45)
mu_crit = math.tan(th)
# friction wins: mu_k > tan(theta)
mu_big = 0.7
a_big = g * (s - mu_big * c)
assert a_big < 0
d_stop = vi ** 2 / (2 * -a_big)
d_sim, _ = simulate(mu_big, th, vi)
check(d_sim, d_stop, "simulation stopping distance with mu_k = 0.7", rel=1e-5)
d_stop_v2 = (2 * vi) ** 2 / (2 * -a_big)
check(d_stop_v2, 4 * d_stop, "double start speed -> 4x stopping distance")
# kinetic energy at the start vs the friction-minus-gravity loss per metre
loss_per_m = mu_big * m * g * c - m * g * s
check(Ki / loss_per_m, d_stop, "work-energy stopping distance = forces stopping distance")
th20 = math.radians(20)
a20 = g * (math.sin(th20) - mu * math.cos(th20))
vf20 = math.sqrt(vi ** 2 + 2 * a20 * dx)
angle_crit = math.degrees(math.atan(mu))
heat_frac = heat / (m * g * drop) * 100
dT_steel = heat / (2 * 450)   # if all heat went into a 2 kg steel block, c = 450 J/(kg K)

# A raw phone accelerometer cannot feel gravity: along the slope it reads a - g sin(theta) (= -mu g cos(theta)), not a.
acc_raw = a - g * s
check(acc_raw, -mu * g * c, "raw accelerometer along slope = friction / m")
steps = [
 step("Put the axis along the ramp",
  f"The block can only move [[along the ramp]], so we lay the [[x-axis along the slope|law]], pointing [[down the slope]] (the way it moves), and the other axis perpendicular to the ramp. With this choice the motion lives on one axis and the other axis has [[no motion at all]]. The ramp is tilted [[θ = {sig(th_deg)}°|given]] and the block slides [[Δx = {sig(dx)} m|given]].",
  r"\hat{x}: \text{down the slope}, \quad \hat{y}: \perp \text{ slope}, \qquad \given{\Delta x = x_f - x_i} = " + sig(dx) + r"\ \text{m}",
  what_if=[("If x pointed up the slope instead", f"Δx would be −{sig(dx)} m and gravity's along-slope force −{sig(F_along, 3)} N. Their product, the work, is still +{sig(Wg, 3)} J: the answer can't depend on our labels."),
           ("If we used horizontal and vertical axes", "the block's motion would have parts on both axes and the normal and friction forces would each split into two parts. It works but doubles the algebra.")],
  measure=["Tape measure laid along the ramp surface for Δx.",
           "Phone inclinometer app on the ramp for θ.",
           "Measure the ramp's rise H and length L: sin θ = H/L."]),

 step("Split gravity into 'along' and 'into' the ramp",
  f"Gravity pulls straight down with mg = {sig(m)} × {sig(g)} = [[{sig(W, 3)} N|given]]. The angle between 'straight down' and 'into the ramp' equals the ramp angle θ. So the part pulling [[down the slope is mg sin θ = {sig(F_along, 4)} N|law]] and the part pressing [[into the ramp is mg cos θ = {sig(F_perp, 4)} N]]. Sanity test: a flat ramp (θ = 0) must give no pull along it, and sin 0 = 0. ✓",
  r"F_{g,x} = m g\sin\theta = " + sig(F_along, 4) + r"\ \text{N}, \qquad F_{g,y} = -m g\cos\theta = -" + sig(F_perp, 4) + r"\ \text{N}",
  what_if=[("If θ were 45°", f"the two parts are equal: {sig(m * g * math.sin(math.radians(45)), 4)} N each."),
           ("If θ were 90° (a vertical wall)", f"the along-slope part is the whole weight, {sig(W, 3)} N: free fall. The into-ramp part is 0."),
           ("If we swapped sin and cos", f"we'd say {sig(F_perp, 4)} N pulls along a 30° ramp, which would mean a gentler ramp pulls harder as θ → 0. That fails the sanity test.")],
  measure=["Put the block on a low-friction cart, hold it still with a spring scale parallel to the slope, and subtract the reading for the empty cart: the difference is mg sin θ.",
           "Kitchen scale for m, then multiply by g and by sin θ from the inclinometer.",
           "A bathroom scale fixed on the ramp, with the block resting still on it, reads mg cos θ (scales read the push perpendicular to their surface)."]),

 step("Normal force and friction",
  f"Nothing moves perpendicular to the ramp, so forces in that direction [[balance|law]]: N = mg cos θ = [[{sig(N, 4)} N]]. Sliding friction is [[μₖ × N|law]], pointing [[up the slope|warn]] (always against the sliding). So f = {sig(mu)} × {sig(N, 4)} = [[{sig(f, 4)} N]].",
  r"N = m g\cos\theta = " + sig(N, 4) + r"\ \text{N}, \qquad f = \given{\mu_k} N = " + sig(f, 4) + r"\ \text{N}",
  what_if=[("If μₖ were 0 (ice)", "f = 0: nothing resists the slide."),
           ("If θ were 60°", f"N drops to {sig(m * g * math.cos(math.radians(60)), 4)} N, so friction drops to {sig(mu * m * g * math.cos(math.radians(60)), 4)} N. A steeper ramp presses less, so friction weakens."),
           ("If friction were drawn pointing down the slope", f"it would add {sig(f, 4)} N instead of subtracting it. The block is sliding down, so friction must point up.")],
  measure=["μₖ: tilt the ramp until the block, once nudged, slides at steady speed; then μₖ = tan of that angle.",
           "μₖ: drag the block across a flat table at steady speed with a spring scale; μₖ = scale reading ÷ weight.",
           "N: a force sensor under the ramp surface, or a scale under the block as in the previous step."],
  note="μₖ is treated as a constant, which is a good approximation for dry surfaces at modest speeds."),

 step("Work done by each force over the slide",
  f"Work = (force part along the motion) × distance. [[Gravity|given]]: +{sig(F_along, 4)} N × {sig(dx)} m = [[+{sig(Wg, 4)} J]] (it helps). [[Friction|warn]]: −{sig(f, 4)} N × {sig(dx)} m = [[−{sig(-Wf, 4)} J]] (it opposes, so negative). [[Normal force]]: 0, because it is perpendicular to the motion. Total: [[{sig(Wtot, 4)} J|unknown]].",
  r"W_\text{tot} = (m g\sin\theta - \mu_k m g\cos\theta)\,\Delta x = " + sig(Wg, 4) + r" - " + sig(-Wf, 4) + r" = \hl{" + sig(Wtot, 4) + r"\ \text{J}}",
  what_if=[(f"If the slide were {sig(2 * dx)} m", f"each work doubles: gravity +{sig(2 * Wg, 4)} J, friction −{sig(-2 * Wf, 4)} J, total {sig(2 * Wtot, 4)} J."),
           ("If friction's work were given a plus sign by mistake", f"the total would be {sig(Wg - Wf, 4)} J, and the final speed would come out {sig(math.sqrt(vi ** 2 + 2 * (Wg - Wf) / m), 3)} m/s instead of {sig(vf, 3)} m/s, faster than even a frictionless ramp ({sig(vf_nofric, 3)} m/s). Impossible."),
           ("If the normal force's work were included as N × Δx", f"we'd add {sig(N * dx, 4)} J that isn't there. N pushes sideways to the motion: it neither adds speed to the block nor takes any away.")],
  measure=[f"Gravity's work = mg × vertical drop: the block drops Δx sin θ = {sig(drop, 3)} m, measurable with a ruler held vertically.",
           "Friction's work: pull the block up the ramp at steady speed with a spring scale parallel to the slope; the reading minus mg sin θ is f, and −f × Δx is friction's work on the way down.",
           "Total work: measure the kinetic energy at start and end (next steps) and subtract."]),

 step("The work-energy theorem",
  f"The [[work-energy theorem|law]] says the total work equals the change in kinetic energy, ½mv². At the start ½ × {sig(m)} × {sig(vi)}² = [[{sig(Ki, 3)} J|given]]. So at the end it must be {sig(Ki, 3)} + {sig(Wtot, 4)} = [[{sig(Kf, 4)} J|unknown]]. This is MIT's general relation with our numbers.",
  r"\law{\tfrac12 m v_f^2 - \tfrac12 m v_i^2 = (m g\sin\theta - \mu_k m g\cos\theta)(x_f-x_i)}",
  what_if=[("If the mass were doubled", f"every term doubles: start {sig(2 * Ki, 3)} J, work {sig(2 * Wtot, 4)} J, end {sig(2 * Kf, 4)} J. Dividing out m leaves the same speeds."),
           ("If the block started from rest (vᵢ = 0)", f"the end kinetic energy would be just the work, {sig(Wtot, 4)} J."),
           ("If we forgot the starting kinetic energy", f"we'd use {sig(Wtot, 4)} J instead of {sig(Kf, 4)} J and get a final speed of {sig(math.sqrt(2 * Wtot / m), 3)} m/s, too low.")],
  measure=["Light gates at the top and bottom of the measured stretch give speeds; then ½mv².",
           "Video analysis (e.g. free apps that track an object frame by frame).",
           "Let the block hit a calibrated spring at the bottom: ½kx² of compression equals its kinetic energy (if friction is absent on that last bit)."]),

 step("Solve for the final speed",
  f"From ½ m v_f² = {sig(Kf, 4)} J: v_f² = 2 × {sig(Kf, 4)} / {sig(m)} = {sig(vf ** 2, 4)} m²/s², so [[v_f = {sig(vf, 4)} m/s|unknown]]. The [[mass cancels|law]] because every term in the theorem carries one factor of m.",
  r"\hl{\unknown{v_f} = \sqrt{v_i^2 + 2g(\sin\theta - \mu_k\cos\theta)\,\Delta x}} = " + sig(vf, 4) + r"\ \text{m/s}",
  what_if=[("If friction were removed", f"v_f = {sig(vf_nofric, 4)} m/s instead of {sig(vf, 4)} m/s."),
           (f"If θ were 45° or 20°", f"v_f = {sig(vf45, 4)} m/s or {sig(vf20, 4)} m/s."),
           (f"If the ramp were twice as long ({sig(2 * dx)} m)", f"v_f = {sig(v_long, 4)} m/s, not double: v² rises by the same amount (2aΔx) for every extra metre, and v is the square root of that.")],
  measure=["Light gate at the end of the 3 m stretch.",
           "Radar or Doppler sensor aimed up the ramp.",
           "Video: distance between two late frames ÷ time between them."]),

 step("Check with forces: same speed",
  f"Independent route: net force along the slope is {sig(F_along, 4)} − {sig(f, 4)} = {sig(F_along - f, 4)} N, so [[a = {sig(a, 4)} m/s²|law]] (constant). The constant-acceleration rule [[v_f² = v_i² + 2aΔx]] gives {sig(vi ** 2)} + 2 × {sig(a, 4)} × {sig(dx)} = {sig(vf ** 2, 4)} m²/s²: the [[same {sig(vf, 4)} m/s|given]]. The slide takes {sig(t_slide, 3)} s. A step-by-step computer simulation of F = ma agrees too.",
  r"a = g(\sin\theta - \mu_k\cos\theta) = " + sig(a, 4) + r"\ \text{m/s}^2, \quad v_f^2 = v_i^2 + 2a\Delta x = " + sig(vf ** 2, 4),
  what_if=[(f"If μₖ were exactly tan θ = {sig(mu_crit, 3)}", f"a = 0: the block slides at a steady {sig(vi)} m/s for as long as the ramp lasts."),
           ("If the mass were doubled", f"the net force doubles to {sig(2 * (F_along - f), 4)} N but a stays {sig(a, 4)} m/s²."),
           ("If we had used a = g sin θ (forgetting friction)", f"a = {sig(g * s, 3)} m/s², {sig(g * s / a, 3)} times too big.")],
  measure=[f"Phone taped to the block in a 'linear acceleration' (gravity-removed) sensor mode reads a. A raw accelerometer cannot feel gravity, so along the slope it reads a − g sin θ = {sig(acc_raw, 3)} m/s²; add g sin θ = {sig(g * s, 3)} m/s² back to get a.",
           "Time the slide over Δx from rest: a = 2Δx / t².",
           "Video: plot speed against time; the slope of that straight line is a."]),

 step("When friction wins: the block stops",
  f"If [[μₖ > tan θ|warn]] (here tan {sig(th_deg)}° = {sig(mu_crit, 3)}), friction beats gravity's along-slope pull and the acceleration is negative. Take [[μₖ = {sig(mu_big)}|warn]]: a = −{sig(-a_big, 3)} m/s². Work-energy: the {sig(Ki, 3)} J of starting kinetic energy is used up at {sig(loss_per_m, 3)} J per metre, so it stops after [[{sig(d_stop, 3)} m|unknown]].",
  r"\mu_k > \tan\theta \;\Rightarrow\; d_\text{stop} = \frac{v_i^2}{2g(\mu_k\cos\theta - \sin\theta)} = " + sig(d_stop, 3) + r"\ \text{m}",
  what_if=[(f"If it started at {sig(2 * vi)} m/s", f"it would slide {sig(d_stop_v2, 3)} m: double speed, four times the distance."),
           (f"If μₖ = {sig(mu)} (our main case)", f"μₖ < tan θ, so the block never stops on its own: it keeps speeding up at {sig(a, 3)} m/s²."),
           (f"If the ramp angle were lowered to {angle_crit:.1f}° with μₖ = {sig(mu)}", "that is the angle whose tangent is μₖ: the block would slide at constant speed.")],
  measure=["Mark where the block stops and tape-measure back to the start point.",
           "Start speed from a light gate; stopping distance from a ruler; compare with the formula.",
           "Find μₖ first by the steady-slide angle method, then predict the stop."],
  note="After it stops, kinetic friction no longer applies. Whether it stays put depends on static friction: if μₛ ≥ tan θ it stays. We assume it does."),

 step("Where did the energy go?",
  f"Gravity released mg × drop = {sig(m)} × {sig(g)} × {sig(drop, 3)} = [[{sig(Wg, 4)} J|given]]. Of that, {sig(Kf - Ki, 4)} J became extra kinetic energy and [[{sig(heat, 4)} J|warn]] ({sig(heat_frac, 3)}%) became heat in the block and ramp through friction. The books balance exactly: {sig(Kf - Ki, 4)} + {sig(heat, 4)} = {sig(Wg, 4)} J.",
  r"m g\,\Delta h = \Delta K + f\,\Delta x: \quad " + sig(Wg, 4) + r" = " + sig(Kf - Ki, 4) + r" + " + sig(heat, 4) + r"\ \text{J}",
  what_if=[("If friction were zero", f"all {sig(Wg, 4)} J would become kinetic energy."),
           ("If all the heat went into a 2 kg steel block (specific heat 450 J/(kg·K))", f"it would warm by only {sig(dT_steel, 2)} °C: the energy is real but spread thin."),
           (f"If μₖ = tan θ", f"heat would equal gravity's {sig(Wg, 4)} J exactly, and the kinetic energy would not change.")],
  measure=["Thermal camera on the sliding surfaces right after many repeated slides: it shows the warming; turning that into joules needs the materials' heat capacities, so it is a rough check.",
           "Measure the drop height with a ruler for gravity's share.",
           "Compare kinetic energies from light gates with mg × drop: the shortfall is the friction heat."],
  note="Heat is shared between block and ramp in a way this model does not predict; only the total is known."),
]

exercise(
 "07-block-down-a-ramp", 7, "The block sliding down a ramp", "Work and kinetic energy",
 "21.6 Worked Example: Block Going Down a Ramp",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-7-kinetic-energy-and-work/21-6-worked-example-block-going-down-a-ramp/",
 "A block of mass m slides down a straight ramp tilted at angle θ, with kinetic friction coefficient μₖ between block and ramp. Using work and kinetic energy, relate its speed at one point to its speed further down. Then (our added question): if it is moving at vᵢ, how fast is it moving after sliding a further distance Δx?",
 [("m", "mass of the block", f"{sig(m)} kg (our example; it cancels)"),
  ("θ", "ramp angle", f"{sig(th_deg)}° (our example)"),
  ("μₖ", "kinetic friction coefficient", f"{sig(mu)} (our example)"),
  ("vᵢ", "starting speed", f"{sig(vi)} m/s (our example)"),
  ("Δx", "distance slid along the ramp", f"{sig(dx)} m (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"\tfrac12 m v_f^2 - \tfrac12 m v_i^2 = (mg\sin\theta - \mu_k mg\cos\theta)\Delta x \;\Rightarrow\; v_f = " + sig(vf, 4) + r"\ \text{m/s}",
 f"MIT derives the general relation ½mv_f² − ½mvᵢ² = (mg sin θ − μₖ mg cos θ)(x_f − xᵢ) from the work of gravity and friction, with the normal force doing no work; our {sig(vf, 3)} m/s is that relation with our example numbers, confirmed by Newton's second law and a time-stepping simulation.",
)
