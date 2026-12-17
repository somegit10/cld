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
gain_per_m = F_along                       # J of work gravity does per metre slid
fric_per_m_big = mu_big * m * g * c        # J friction removes per metre with mu_k = 0.7
check(fric_per_m_big - gain_per_m, loss_per_m, "net loss per metre")

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
# Each 'because' line explains the line before it (the first explains the claim).
# (Named WHY, not W, because W already holds the block's weight in this script.)
WHY = [
 [why("Why can the block move only along the ramp?",
      "Because across the ramp it is blocked both ways: it cannot sink into the ramp and it does not lift off, so the only motion left is along the surface.",
      "It does not lift off because nothing pulls it away from a flat ramp: across the ramp, gravity's part presses it in, and the ramp can push but never pull.",
      "It cannot sink in because the ramp pushes back as soon as it is pressed, as hard as needed to stop it (short of breaking).",
      "The ramp pushes back because its surface is squashed very slightly, and its atoms resist being pushed closer together.",
      "That resistance comes from electric repulsion between atoms and the Pauli exclusion principle.",
      root="contact-em"),
  why("Why lay the x-axis along the slope, pointing down it?",
      "Because with x along the slope the block's motion is all along x, so the across-slope equation becomes a simple balance with zero acceleration.",
      "The motion is all along x because the block only moves along the surface (previous chain), so its velocity across the slope is always zero.",
      f"Pointing x down the slope also makes the motion and Δx = {sig(dx)} m positive, which means fewer minus signs to track.",
      "We are free to do this because axes are labels we choose; nature does not pick them.",
      "Any other choice would give the same physical answer, with more algebra.",
      root="def-coordinates"),
  why(f"Why is gravity's work still +{sig(Wg, 3)} J if x points up the slope?",
      f"Because flipping the axis flips the sign of both the force part and the displacement, and two negatives multiply to a positive: (−{sig(F_along, 3)} N) × (−{sig(dx)} m) = +{sig(Wg, 3)} J.",
      "Both flip because each is the part of an arrow along the same axis; reversing the axis reverses every part along it.",
      "This is no accident: work is defined from the force and displacement arrows themselves (force × distance × cosine of the angle between them), which needs no axis at all.",
      f"Here the angle between gravity's along-slope part and the motion is 0° whichever way the axis points, so the work is +{sig(Wg, 3)} J either way.",
      "Physically, whether gravity speeds the block up cannot depend on how we label the slope.",
      root="def-work-energy")],
 [why(f"Why is the weight mg = {sig(W, 3)} N?",
      f"Because the weight is m × g = {sig(m)} kg × {sig(g)} m/s² = {sig(W, 3)} N.",
      f"It is m × g because, if the ramp vanished, the block would fall with acceleration g = {sig(g)} m/s², and by Newton's second law the force that gives mass m that acceleration is m × g.",
      "The pull is the same while it rests on the ramp, because gravity depends on the mass and the place, not on what else touches the block.",
      "And the rule m × g works for every mass because every object near Earth's surface falls with the same g, whatever its mass.",
      f"g = {sig(g)} m/s² itself is measured, not derived; it varies by about half a percent over Earth's surface.",
      root="gravity-g"),
  why("Why is the angle between 'straight down' and 'into the ramp' equal to θ?",
      "Because 'into the ramp' is perpendicular to the ramp surface, 'straight down' is perpendicular to the horizontal, and the ramp surface is θ away from the horizontal.",
      f"The surface is θ = {sig(th_deg)}° from the horizontal because that is how the ramp angle is defined.",
      "Turning a line by θ turns the line perpendicular to it by θ as well, because the right angle between them is carried along unchanged.",
      "So the perpendicular of the ramp ('into the ramp') is turned θ away from the perpendicular of the horizontal ('straight down').",
      "Turning two lines together keeps the angle between them: a fact of geometry.",
      root="math"),
  why(f"Why is the down-slope part mg sin θ = {sig(F_along, 4)} N, and not mg cos θ?",
      "Because gravity makes angle 90° − θ with 'down the slope', and an arrow's part along a direction is its length × cos(angle), so the part is mg cos(90° − θ) = mg sin θ.",
      "The angle is 90° − θ because gravity makes θ with 'into the ramp' (previous chain), and 'into the ramp' is at 90° to 'down the slope'.",
      "cos(90° − θ) = sin θ because the two sharp angles of a right triangle add to 90°, so the side next to one angle is the side opposite the other.",
      "'Length × cos(angle)' because the arrow and its two parts make a right triangle, and cos is defined as (side next to the angle) ÷ (longest side).",
      f"Numbers: {sig(W, 3)} × sin {sig(th_deg)}° = {sig(W, 3)} × {sig(s, 3)} = {sig(F_along, 4)} N. Sanity check: at θ = 0, sin 0 = 0, so nothing pulls along a flat surface, as must be true.",
      root="math"),
  why(f"Why is the into-ramp part mg cos θ = {sig(F_perp, 4)} N?",
      "Because gravity makes angle θ with the into-ramp direction, and its part along that direction is mg × cos θ.",
      "The angle is θ because turning the ramp by θ turns its perpendicular by θ (the chain before last).",
      "'mg × cos θ' because cos is defined as (side next to the angle) ÷ (longest side) in the right triangle made by the arrow and its two parts.",
      f"Numbers: {sig(W, 3)} × {sig(c, 4)} = {sig(F_perp, 4)} N. Sanity check: at θ = 0, cos 0 = 1, so the whole weight presses into a flat surface, as on a table.",
      f"The two parts must rebuild the weight by Pythagoras, because they are at right angles: {sig(F_along, 4)}² + {sig(F_perp, 4)}² = {sig(W, 3)}².",
      root="math")],
 [why(f"Why is the normal force exactly mg cos θ = {sig(N, 4)} N here?",
      f"Because across the ramp the block does not accelerate, so the forces across the ramp must cancel: N − mg cos θ = 0, giving N = {sig(N, 4)} N.",
      "It does not accelerate across the ramp because, on a flat ramp, its velocity across the ramp is always zero, and a velocity that never changes has zero rate of change. (On a curved surface, or for a car on a banked curve, this fails and N differs.)",
      "The only forces across the ramp are N (outward) and gravity's part mg cos θ (inward); friction acts along the surface, so it has no part across it.",
      "Zero acceleration needs zero net force, by Newton's second law: net force = m × 0.",
      "We can use Newton's law one direction at a time because forces and accelerations are arrows, and two arrows are equal only if their parts in every direction are equal.",
      root="newton2"),
  why(f"Why is sliding friction μₖ × N = {sig(f, 4)} N?",
      f"Because the model we use says sliding friction = μₖ × N, with μₖ = {sig(mu)} for this pair of surfaces: {sig(mu)} × {sig(N, 4)} = {sig(f, 4)} N.",
      "We use that model because experiments show that sliding friction between dry surfaces is roughly proportional to how hard they are pressed together, and roughly independent of the visible contact area.",
      "A widely used explanation (Bowden and Tabor's): surfaces touch only at tiny bumps, so the true contact area is a small fraction of the visible area.",
      "In that picture, pressing harder flattens the bumps and brings more of them into contact, so the true contact area, and with it the friction, grows roughly in proportion to the load.",
      "This explanation is well supported but not complete (adhesion, surface films and wear also matter), and the proportionality is only approximate: an empirical rule, not a fundamental law.",
      root="friction-model"),
  why("Why does friction point up the slope?",
      "Because kinetic friction always opposes the sliding of one surface over the other, and the block slides down the slope relative to the ramp.",
      "It opposes sliding because the tiny contact points between the surfaces are dragged along by the sliding and resist being dragged, so they pull back on the block.",
      "They pull backward, never forward: a forward pull would speed the sliding up out of the atoms' random jiggling, and heat is never seen turning back into ordered motion like that.",
      "Exactly how the contact points resist (bonding, deforming, catching on each other) is complicated and still studied.",
      "So 'friction opposes sliding' is used as part of the friction model, checked by experiment.",
      root="friction-model")],
 [why("Why is work '(force part along the motion) × distance'?",
      "Because work is defined to measure how much a force changes an object's kinetic energy, and only the part of the force along the motion does that.",
      "Only the along part changes the speed, because a force part at right angles to the motion only bends the path: it changes the velocity's direction, not its size (and here it does nothing at all).",
      "In symbols: the rate of change of v² is 2 × (velocity · acceleration), and that dot product picks out only the acceleration along the velocity.",
      "It is multiplied by the distance because the kinetic-energy change builds up bit by bit along the path: over each small distance dx, (along part of force) × dx = change in ½mv².",
      "With this definition, the work-energy theorem follows directly from Newton's second law.",
      root="def-work-energy"),
  why(f"Why is gravity's work +{sig(Wg, 4)} J, equal to mg × vertical drop?",
      f"Because gravity's along-slope part, {sig(F_along, 4)} N, points the way the block moves, so its work is +{sig(F_along, 4)} × {sig(dx)} = +{sig(Wg, 4)} J, and mg sin θ × Δx = mg × (Δx sin θ), where Δx sin θ = {sig(drop, 3)} m is the vertical drop.",
      "Δx sin θ is the vertical drop because the slide, the drop and the horizontal run form a right triangle with the slide as the longest side and the drop opposite θ.",
      "So gravity's work depends only on how far down the block goes, not on the slope's angle or the path.",
      "That holds for any path because only the vertical part of each small displacement lines up with gravity's straight-down pull; horizontal parts get no work.",
      "And it adds up to mg × drop because gravity has the same size and direction everywhere near Earth's surface.",
      root="gravity-g"),
  why(f"Why is friction's work negative, −{sig(-Wf, 4)} J?",
      f"Because friction points up the slope while the block moves down, so its part along the motion is −{sig(f, 4)} N and its work is −{sig(f, 4)} × {sig(dx)} = −{sig(-Wf, 4)} J.",
      "It points opposite to the motion because kinetic friction opposes the sliding (step 3).",
      "Here 'opposes the sliding' means 'opposes the motion' because the ramp is fixed, so sliding relative to the ramp is the block's motion. (On a moving belt, friction can do positive work.)",
      "Negative work means friction takes kinetic energy away from the block; it ends up as heat (step 9).",
      "That friction opposes sliding is part of the friction model, checked by experiment.",
      root="friction-model"),
  why("Why does the normal force do zero work?",
      "Because N is at right angles to the motion, so its part along the motion is N × cos 90° = 0, and zero × any distance = 0.",
      "N is at right angles to the motion because the normal force is, by definition, the part of the contact force perpendicular to the surface, and the block moves along that surface.",
      "cos 90° = 0 because an arrow at right angles to a direction has no part (no shadow) along it.",
      "Physically, a push at right angles to the motion can neither speed the block up nor slow it down; it can only bend the path.",
      "Work counts only the along-motion part because it is defined to measure the change in kinetic energy.",
      root="def-work-energy")],
 [why("Why does the total work equal the change in kinetic energy?",
      "Because over each small piece of the slide the work done equals the change in ½mv² over that piece, and adding all the pieces gives total work = ½mv_f² − ½mvᵢ².",
      "Over a small piece dx, the work (net force) × dx equals m·a·dx, by Newton's second law along the motion.",
      "And m·a·dx = m·v·dv, because a = dv/dt and dx = v·dt, so a·dx = (dv/dt)·v·dt = v·dv.",
      "m·v·dv is exactly the small change in ½mv², because the rate of change of ½v² is v × (rate of change of v).",
      "So the work-energy theorem is Newton's second law added up along the path.",
      root="newton2"),
  why(f"Why is the starting kinetic energy {sig(Ki, 3)} J?",
      f"Because kinetic energy is ½mv²: ½ × {sig(m)} × {sig(vi)}² = {sig(Ki, 3)} J.",
      "The ½ and the square appear because kinetic energy is the work needed to bring the block from rest to speed v, and adding up m·v·dv as v grows from 0 gives ½mv².",
      "That is why doubling the speed takes four times the work: with the same force you push twice as long, and you cover four times the distance.",
      "Four times the distance, because the distance covered from rest at steady acceleration is ½at², and doubling t multiplies t² by 4.",
      "½mv² is defined this way so that the work-energy theorem holds exactly.",
      root="def-work-energy"),
  why(f"Why is the final kinetic energy {sig(Kf, 4)} J?",
      f"Because final kinetic energy = starting kinetic energy + total work = {sig(Ki, 3)} + {sig(Wtot, 4)} = {sig(Kf, 4)} J.",
      "That rearrangement holds because the work-energy theorem says total work = final − starting kinetic energy; adding the starting value to both sides keeps it true.",
      f"The total work is positive here because gravity's +{sig(Wg, 4)} J outweighs friction's −{sig(-Wf, 4)} J, so the block ends faster than it started.",
      "Gravity outweighs friction because its along-slope pull, mg sin θ, beats μₖ mg cos θ whenever μₖ < tan θ, which is true here.",
      "The work-energy theorem itself is Newton's second law added up along the path (previous chains).",
      root="newton2")],
 [why(f"Why is v_f = {sig(vf, 4)} m/s?",
      f"Because v_f² = 2 × (final kinetic energy) ÷ m = 2 × {sig(Kf, 4)} ÷ {sig(m)} = {sig(vf ** 2, 4)} m²/s², and the square root of that is {sig(vf, 4)} m/s.",
      "We multiply by 2 and divide by m to undo the ½m in ½mv²; doing the same to both sides keeps an equation true.",
      "We then take the square root because, for positive numbers, it undoes squaring.",
      "We keep the positive root because a speed is a size; the direction (down the slope) we already know.",
      "The energy equation cannot give the direction itself, because v² is the same for +v and −v.",
      root="math"),
  why("Why does the mass cancel out?",
      "Because every term in the work-energy equation contains exactly one factor of m, so dividing the whole equation by m removes it.",
      "Kinetic energy, ½mv², contains m by definition.",
      "Gravity's work, mg sin θ Δx, contains one m because weight is proportional to mass.",
      "Friction's work, μₖ mg cos θ Δx, contains one m because friction is proportional to N, and N = mg cos θ, again proportional to the weight.",
      "Weight is proportional to mass, with the same g for everything, because all objects fall with the same acceleration: a measured fact (the equivalence principle).",
      root="gravity-g"),
  why(f"Why does doubling the ramp length give {sig(v_long, 4)} m/s, not double the speed?",
      f"Because doubling Δx doubles what is added to v², not v itself: v_f² = vᵢ² + 2a × {sig(2 * dx)} = {sig(v_long ** 2, 4)} m²/s², so v_f = {sig(v_long, 4)} m/s.",
      "Δx adds to v² because each extra metre adds the same amount of work, and work changes ½mv², i.e. v², not v.",
      "Doubling the inside of a square root does not double the root, because √(2x) = √2 × √x, about 1.41 × √x; and here only part of v² (the 2aΔx part) doubles, so the gain is smaller still.",
      "√(2x) = √2 × √x because square roots of products multiply: √(ab) = √a × √b.",
      "That holds because (√a × √b)² = a × b, by the rules of multiplication.",
      root="math")],
 [why(f"Why is the acceleration constant at {sig(a, 4)} m/s²?",
      f"Because the net force along the slope, mg sin θ − μₖ mg cos θ = {sig(F_along, 4)} − {sig(f, 4)} = {sig(F_along - f, 4)} N, stays the same throughout the slide, and a = net force ÷ m = {sig(a, 4)} m/s².",
      "a = net force ÷ m by Newton's second law along the slope.",
      "The net force stays the same because m, g and θ do not change during the slide, and in our model μₖ does not either.",
      "μₖ not changing with speed is part of the friction model; real μₖ changes a little with speed and temperature.",
      "So the acceleration is exactly constant in the model and very nearly constant for a real block.",
      root="friction-model"),
  why("Why is v_f² = v_i² + 2aΔx when a is constant?",
      "Because Δx = (average speed) × (time), and with constant a, average speed = ½(vᵢ + v_f) and time = (v_f − vᵢ)/a, so Δx = (v_f² − vᵢ²)/(2a), which rearranges to v_f² = vᵢ² + 2aΔx.",
      "The average speed is halfway between start and end because with constant a the speed grows steadily, so it spends as long above the middle value as below it.",
      "The time is (v_f − vᵢ)/a because the speed rises by a each second, so it needs (v_f − vᵢ)/a seconds to go from vᵢ to v_f.",
      "(v_f + vᵢ)(v_f − vᵢ) = v_f² − vᵢ² because the two cross terms cancel when the brackets are multiplied out.",
      "These are steps of algebra, valid only because a is constant (otherwise the average speed is not halfway).",
      root="math"),
  why("Why must the force route and the work-energy route agree?",
      "Because both use the same law, Newton's second law, just organised differently.",
      "The work-energy theorem is Newton's second law added up along the path (step 5).",
      "So if the forces and the arithmetic are right, both routes must give the same number.",
      f"They do: {sig(vf, 4)} m/s both ways, and a separate step-by-step simulation agrees.",
      "A disagreement would point to an error in a force or in the algebra, not to new physics.",
      root="newton2"),
  why(f"Why does a raw phone accelerometer read {sig(acc_raw, 3)} m/s² along the slope, not a?",
      f"Because an accelerometer reads only the forces other than gravity, per kilogram, and along the slope that is friction alone: −f/m = −μₖ g cos θ = {sig(acc_raw, 3)} m/s², which equals a − g sin θ. (The sign your phone shows depends on its axis convention; check which way its axis points.)",
      "It reads only non-gravity forces because it is a tiny test mass on a spring inside the case: it measures how hard the spring must push the test mass to make it move with the case.",
      "Gravity alone needs no spring push: it gives the test mass and the case exactly the same acceleration, so in free fall the spring stays relaxed and the reading is zero.",
      "Along the slope, the only force on block-plus-phone other than gravity is friction (the ramp's normal push is across the slope), so friction per kilogram is what shows.",
      "Gravity gives the test mass and the case the same acceleration because gravity gives every mass the same acceleration, a measured fact.",
      root="gravity-g")],
 [why("Why does μₖ > tan θ make the acceleration negative?",
      "Because a = g(sin θ − μₖ cos θ) is negative exactly when μₖ cos θ > sin θ, i.e. when μₖ > tan θ.",
      "The two conditions are the same because dividing both sides by cos θ (positive for any ramp less steep than vertical) keeps the inequality, and sin θ ÷ cos θ = tan θ.",
      "a has this form because the net down-slope force is gravity's part mg sin θ minus friction μₖ mg cos θ, and a = net force ÷ m (step 7).",
      f"Here tan {sig(th_deg)}° = {sig(mu_crit, 3)}, so μₖ = {sig(mu_big)} is above it: a = −{sig(-a_big, 3)} m/s².",
      "A negative acceleration while moving in the positive (down-slope) direction means the block slows down.",
      root="math"),
  why(f"Why does the block stop after {sig(d_stop, 3)} m?",
      f"Because its {sig(Ki, 3)} J of kinetic energy is used up at {sig(loss_per_m, 3)} J per metre, which lasts {sig(Ki, 3)} ÷ {sig(loss_per_m, 3)} = {sig(d_stop, 3)} m, and zero kinetic energy means zero speed.",
      f"It loses {sig(loss_per_m, 3)} J per metre because, each metre, gravity does {sig(gain_per_m, 3)} J of work while friction removes {sig(fric_per_m_big, 3)} J.",
      "Each metre costs the same because both forces are constant in this model (friction does not depend on speed).",
      "The per-metre losses come straight out of the kinetic energy because, by the work-energy theorem, kinetic energy changes by exactly the net work.",
      "Zero kinetic energy means stopped because ½mv² = 0 only when v = 0.",
      root="def-work-energy"),
  why(f"Why does doubling the start speed give {sig(d_stop_v2, 3)} m, four times the distance?",
      "Because doubling v gives four times the kinetic energy, while the energy lost per metre stays the same, so it takes four times as many metres to use it up.",
      "Four times the energy because kinetic energy is ½mv², and doubling v multiplies v² by 4.",
      "The loss per metre stays the same because the forces do not depend on speed in this model.",
      "Friction not depending on speed is part of the Coulomb friction model.",
      "Real kinetic friction changes a little with speed, so the factor of four is very close but not exact for real surfaces.",
      root="friction-model"),
  why("Why might the block stay put once it stops?",
      "Because once it stops, static friction takes over, and it can hold the block if it is able to cancel gravity's down-slope pull.",
      "Kinetic friction no longer applies because nothing is sliding; static friction is what acts between surfaces at rest relative to each other.",
      "Static friction pushes only as hard as needed to prevent sliding, up to a maximum μₛ N.",
      f"To hold the block it must cancel mg sin θ = {sig(F_along, 4)} N, so the block stays if μₛ N ≥ mg sin θ, that is, if μₛ ≥ tan θ.",
      "We assume that holds; whether it does depends on the materials and must be measured.",
      root="friction-model")],
 [why(f"Why did gravity release {sig(Wg, 4)} J?",
      f"Because gravity's work is mg × vertical drop = {sig(W, 3)} × {sig(drop, 3)} = {sig(Wg, 4)} J, and the block dropped Δx sin θ = {sig(drop, 3)} m.",
      "That work is also the loss of gravitational potential energy, because potential energy is defined so that its loss equals gravity's work.",
      "Gravity's work depends only on the change in height because only the vertical part of the motion lines up with gravity's straight-down pull.",
      "And every metre of drop is worth the same mg, because the pull has the same size and direction everywhere nearby.",
      "That gravity gives the same constant g near Earth's surface is a measured fact.",
      root="gravity-g"),
  why(f"Why does friction's {sig(heat, 4)} J turn into heat?",
      f"Because friction's negative work removed {sig(heat, 4)} J of kinetic energy from the block, and that energy must go somewhere: rubbing turns it into thermal energy.",
      "Rubbing produces thermal energy because the contact points are dragged, bent and torn apart, which makes the atoms at the two surfaces jiggle faster.",
      "Faster random jiggling of atoms is what a higher temperature is: thermal energy.",
      "It ends up mostly as heat in the block and ramp (a little as sound and wear); how it splits between them this model does not say.",
      "The energy must go somewhere because energy is never destroyed, only changed in form.",
      root="energy-conservation"),
  why("Why must the energy books balance exactly?",
      "Because the work-energy theorem says: change in kinetic energy = gravity's work + friction's work.",
      "Gravity's work is the potential energy lost; minus friction's work is the heat made (fixed ramp).",
      f"So potential energy lost = kinetic energy gained + heat: {sig(Wg, 4)} = {sig(Kf - Ki, 4)} + {sig(heat, 4)} J.",
      "So every joule released is accounted for, once heat is counted.",
      "That this always works out is energy conservation, which holds because the laws of physics do not change with time.",
      root="energy-conservation")],
]
_W = iter(WHY)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Put the axis along the ramp",
  f"The block can only move [[along the ramp]], so we lay the [[x-axis along the slope|law]], pointing [[down the slope]] (the way it moves), and the other axis perpendicular to the ramp. With this choice the motion lives on one axis and the other axis has [[no motion at all]]. The ramp is tilted [[θ = {sig(th_deg)}°|given]] and the block slides [[Δx = {sig(dx)} m|given]].",
  r"\hat{x}: \text{down the slope}, \quad \hat{y}: \perp \text{ slope}, \qquad \given{\Delta x = x_f - x_i} = " + sig(dx) + r"\ \text{m}",
  what_if=[("If x pointed up the slope instead", f"Δx would be −{sig(dx)} m and gravity's along-slope force −{sig(F_along, 3)} N. Their product, the work, is still +{sig(Wg, 3)} J: the answer can't depend on our labels."),
           ("If we used horizontal and vertical axes", "the block's motion would have parts on both axes and the normal and friction forces would each split into two parts. It works but doubles the algebra.")],
  measure=["Tape measure laid along the ramp surface for Δx.",
           "Phone inclinometer app on the ramp for θ.",
           "Measure the ramp's rise H and length L: sin θ = H/L."]),

 step_w("Split gravity into 'along' and 'into' the ramp",
  f"Gravity pulls straight down with mg = {sig(m)} × {sig(g)} = [[{sig(W, 3)} N|given]]. The angle between 'straight down' and 'into the ramp' equals the ramp angle θ. So the part pulling [[down the slope is mg sin θ = {sig(F_along, 4)} N|law]] and the part pressing [[into the ramp is mg cos θ = {sig(F_perp, 4)} N]]. Sanity test: a flat ramp (θ = 0) must give no pull along it, and sin 0 = 0. ✓",
  r"F_{g,x} = m g\sin\theta = " + sig(F_along, 4) + r"\ \text{N}, \qquad F_{g,y} = -m g\cos\theta = -" + sig(F_perp, 4) + r"\ \text{N}",
  what_if=[("If θ were 45°", f"the two parts are equal: {sig(m * g * math.sin(math.radians(45)), 4)} N each."),
           ("If θ were 90° (a vertical wall)", f"the along-slope part is the whole weight, {sig(W, 3)} N: free fall. The into-ramp part is 0."),
           ("If we swapped sin and cos", f"we'd say {sig(F_perp, 4)} N pulls along a 30° ramp, which would mean a gentler ramp pulls harder as θ → 0. That fails the sanity test.")],
  measure=["Put the block on a low-friction cart, hold it still with a spring scale parallel to the slope, and subtract the reading for the empty cart: the difference is mg sin θ.",
           "Kitchen scale for m, then multiply by g and by sin θ from the inclinometer.",
           "A bathroom scale fixed on the ramp, with the block resting still on it, reads mg cos θ (scales read the push perpendicular to their surface)."]),

 step_w("Normal force and friction",
  f"Nothing moves perpendicular to the ramp, so forces in that direction [[balance|law]]: N = mg cos θ = [[{sig(N, 4)} N]]. Sliding friction is [[μₖ × N|law]], pointing [[up the slope|warn]] (always against the sliding). So f = {sig(mu)} × {sig(N, 4)} = [[{sig(f, 4)} N]].",
  r"N = m g\cos\theta = " + sig(N, 4) + r"\ \text{N}, \qquad f = \given{\mu_k} N = " + sig(f, 4) + r"\ \text{N}",
  what_if=[("If μₖ were 0 (ice)", "f = 0: nothing resists the slide."),
           ("If θ were 60°", f"N drops to {sig(m * g * math.cos(math.radians(60)), 4)} N, so friction drops to {sig(mu * m * g * math.cos(math.radians(60)), 4)} N. A steeper ramp presses less, so friction weakens."),
           ("If friction were drawn pointing down the slope", f"it would add {sig(f, 4)} N instead of subtracting it. The block is sliding down, so friction must point up.")],
  measure=["μₖ: tilt the ramp until the block, once nudged, slides at steady speed; then μₖ = tan of that angle.",
           "μₖ: drag the block across a flat table at steady speed with a spring scale; μₖ = scale reading ÷ weight.",
           "N: a force sensor under the ramp surface, or a scale under the block as in the previous step."],
  note="μₖ is treated as a constant, which is a good approximation for dry surfaces at modest speeds."),

 step_w("Work done by each force over the slide",
  f"Work = (force part along the motion) × distance. [[Gravity|given]]: +{sig(F_along, 4)} N × {sig(dx)} m = [[+{sig(Wg, 4)} J]] (it helps). [[Friction|warn]]: −{sig(f, 4)} N × {sig(dx)} m = [[−{sig(-Wf, 4)} J]] (it opposes, so negative). [[Normal force]]: 0, because it is perpendicular to the motion. Total: [[{sig(Wtot, 4)} J|unknown]].",
  r"W_\text{tot} = (m g\sin\theta - \mu_k m g\cos\theta)\,\Delta x = " + sig(Wg, 4) + r" - " + sig(-Wf, 4) + r" = \hl{" + sig(Wtot, 4) + r"\ \text{J}}",
  what_if=[(f"If the slide were {sig(2 * dx)} m", f"each work doubles: gravity +{sig(2 * Wg, 4)} J, friction −{sig(-2 * Wf, 4)} J, total {sig(2 * Wtot, 4)} J."),
           ("If friction's work were given a plus sign by mistake", f"the total would be {sig(Wg - Wf, 4)} J, and the final speed would come out {sig(math.sqrt(vi ** 2 + 2 * (Wg - Wf) / m), 3)} m/s instead of {sig(vf, 3)} m/s, faster than even a frictionless ramp ({sig(vf_nofric, 3)} m/s). Impossible."),
           ("If the normal force's work were included as N × Δx", f"we'd add {sig(N * dx, 4)} J that isn't there. N pushes sideways to the motion: it neither adds speed to the block nor takes any away.")],
  measure=[f"Gravity's work = mg × vertical drop: the block drops Δx sin θ = {sig(drop, 3)} m, measurable with a ruler held vertically.",
           "Friction's work: pull the block up the ramp at steady speed with a spring scale parallel to the slope; the reading minus mg sin θ is f, and −f × Δx is friction's work on the way down.",
           "Total work: measure the kinetic energy at start and end (next steps) and subtract."]),

 step_w("The work-energy theorem",
  f"The [[work-energy theorem|law]] says the total work equals the change in kinetic energy, ½mv². At the start ½ × {sig(m)} × {sig(vi)}² = [[{sig(Ki, 3)} J|given]]. So at the end it must be {sig(Ki, 3)} + {sig(Wtot, 4)} = [[{sig(Kf, 4)} J|unknown]]. This is MIT's general relation with our numbers.",
  r"\law{\tfrac12 m v_f^2 - \tfrac12 m v_i^2 = (m g\sin\theta - \mu_k m g\cos\theta)(x_f-x_i)}",
  what_if=[("If the mass were doubled", f"every term doubles: start {sig(2 * Ki, 3)} J, work {sig(2 * Wtot, 4)} J, end {sig(2 * Kf, 4)} J. Dividing out m leaves the same speeds."),
           ("If the block started from rest (vᵢ = 0)", f"the end kinetic energy would be just the work, {sig(Wtot, 4)} J."),
           ("If we forgot the starting kinetic energy", f"we'd use {sig(Wtot, 4)} J instead of {sig(Kf, 4)} J and get a final speed of {sig(math.sqrt(2 * Wtot / m), 3)} m/s, too low.")],
  measure=["Light gates at the top and bottom of the measured stretch give speeds; then ½mv².",
           "Video analysis (e.g. free apps that track an object frame by frame).",
           "Let the block hit a calibrated spring at the bottom: ½kx² of compression equals its kinetic energy (if friction is absent on that last bit)."]),

 step_w("Solve for the final speed",
  f"From ½ m v_f² = {sig(Kf, 4)} J: v_f² = 2 × {sig(Kf, 4)} / {sig(m)} = {sig(vf ** 2, 4)} m²/s², so [[v_f = {sig(vf, 4)} m/s|unknown]]. The [[mass cancels|law]] because every term in the theorem carries one factor of m.",
  r"\hl{\unknown{v_f} = \sqrt{v_i^2 + 2g(\sin\theta - \mu_k\cos\theta)\,\Delta x}} = " + sig(vf, 4) + r"\ \text{m/s}",
  what_if=[("If friction were removed", f"v_f = {sig(vf_nofric, 4)} m/s instead of {sig(vf, 4)} m/s."),
           (f"If θ were 45° or 20°", f"v_f = {sig(vf45, 4)} m/s or {sig(vf20, 4)} m/s."),
           (f"If the ramp were twice as long ({sig(2 * dx)} m)", f"v_f = {sig(v_long, 4)} m/s, not double: v² rises by the same amount (2aΔx) for every extra metre, and v is the square root of that.")],
  measure=["Light gate at the end of the 3 m stretch.",
           "Radar or Doppler sensor aimed up the ramp.",
           "Video: distance between two late frames ÷ time between them."]),

 step_w("Check with forces: same speed",
  f"Independent route: net force along the slope is {sig(F_along, 4)} − {sig(f, 4)} = {sig(F_along - f, 4)} N, so [[a = {sig(a, 4)} m/s²|law]] (constant). The constant-acceleration rule [[v_f² = v_i² + 2aΔx]] gives {sig(vi ** 2)} + 2 × {sig(a, 4)} × {sig(dx)} = {sig(vf ** 2, 4)} m²/s²: the [[same {sig(vf, 4)} m/s|given]]. The slide takes {sig(t_slide, 3)} s. A step-by-step computer simulation of F = ma agrees too.",
  r"a = g(\sin\theta - \mu_k\cos\theta) = " + sig(a, 4) + r"\ \text{m/s}^2, \quad v_f^2 = v_i^2 + 2a\Delta x = " + sig(vf ** 2, 4),
  what_if=[(f"If μₖ were exactly tan θ = {sig(mu_crit, 3)}", f"a = 0: the block slides at a steady {sig(vi)} m/s for as long as the ramp lasts."),
           ("If the mass were doubled", f"the net force doubles to {sig(2 * (F_along - f), 4)} N but a stays {sig(a, 4)} m/s²."),
           ("If we had used a = g sin θ (forgetting friction)", f"a = {sig(g * s, 3)} m/s², {sig(g * s / a, 3)} times too big.")],
  measure=[f"Phone taped to the block in a 'linear acceleration' (gravity-removed) sensor mode reads a. A raw accelerometer cannot feel gravity, so along the slope it reads a − g sin θ = {sig(acc_raw, 3)} m/s² (the sign shown depends on the phone's axis convention); add g sin θ = {sig(g * s, 3)} m/s² back to get a.",
           "Time the slide over Δx from rest: a = 2Δx / t².",
           "Video: plot speed against time; the slope of that straight line is a."]),

 step_w("When friction wins: the block stops",
  f"If [[μₖ > tan θ|warn]] (here tan {sig(th_deg)}° = {sig(mu_crit, 3)}), friction beats gravity's along-slope pull and the acceleration is negative. Take [[μₖ = {sig(mu_big)}|warn]]: a = −{sig(-a_big, 3)} m/s². Work-energy: the {sig(Ki, 3)} J of starting kinetic energy is used up at {sig(loss_per_m, 3)} J per metre, so it stops after [[{sig(d_stop, 3)} m|unknown]].",
  r"\mu_k > \tan\theta \;\Rightarrow\; d_\text{stop} = \frac{v_i^2}{2g(\mu_k\cos\theta - \sin\theta)} = " + sig(d_stop, 3) + r"\ \text{m}",
  what_if=[(f"If it started at {sig(2 * vi)} m/s", f"it would slide {sig(d_stop_v2, 3)} m: double speed, four times the distance."),
           (f"If μₖ = {sig(mu)} (our main case)", f"μₖ < tan θ, so the block never stops on its own: it keeps speeding up at {sig(a, 3)} m/s²."),
           (f"If the ramp angle were lowered to {angle_crit:.1f}° with μₖ = {sig(mu)}", "that is the angle whose tangent is μₖ: the block would slide at constant speed.")],
  measure=["Mark where the block stops and tape-measure back to the start point.",
           "Start speed from a light gate; stopping distance from a ruler; compare with the formula.",
           "Find μₖ first by the steady-slide angle method, then predict the stop."],
  note="After it stops, kinetic friction no longer applies. Whether it stays put depends on static friction: if μₛ ≥ tan θ it stays. We assume it does."),

 step_w("Where did the energy go?",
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
