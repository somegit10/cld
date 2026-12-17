import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# ---------------- givens (MIT's problem is symbolic; these numbers are ours) ----------------
m, hi, hf, T, g = 0.057, 1.0, 0.6, 0.005, 9.8     # kg, m, m, s, m/s^2

# ---------------- official route ----------------
v_before = -math.sqrt(2 * g * hi)     # positive = up; falling, so negative
v_after = +math.sqrt(2 * g * hf)
dp = m * v_after - m * v_before
coll = dp / T                          # the collision term
W = m * g
N_ave = coll + W
frac_g = W / N_ave * 100

# Check 1: free-fall speeds by numerical time-stepping (velocity Verlet with tiny steps, crossing interpolated)
def fall_speed(h, dt=1e-6):
    y, vy = h, 0.0
    while True:
        y_new = y + vy * dt - 0.5 * g * dt * dt
        v_new = vy - g * dt
        if y_new <= 0:
            f = y / (y - y_new)
            return vy + f * (v_new - vy)
        y, vy = y_new, v_new
check(fall_speed(hi), v_before, "falling speed from simulation vs sqrt(2 g h_i)", rel=1e-6)
# Rise: launch upward at v_after and find the top height by stepping
def top_height(v0, dt=1e-6):
    y, vy = 0.0, v0
    while vy > 0:
        y += vy * dt - 0.5 * g * dt * dt; vy -= g * dt
    return y  # first step past the top; error ~ g*dt^2
check(top_height(v_after), hf, "rise from v_after reaches h_f (simulation)", rel=1e-5)

# Check 2: a realistic, NOT constant, contact force (half-sine pulse) with the same average must produce the same bounce
def contact(Nave, n=200000):
    peak = Nave * math.pi / 2          # half-sine with the same area = Nave * T
    vy, dt = v_before, T / n
    for i in range(n):
        tt = (i + 0.5) * dt
        Nt = peak * math.sin(math.pi * tt / T)
        vy += (Nt - W) / m * dt
    return vy
check(contact(N_ave), v_after, "half-sine force pulse with average N_ave turns v_before into v_after", rel=1e-6)

# Check 3: whole-trip impulse. From release (at rest) to the top of the bounce (at rest) the momentum change is 0,
# so total impulse is 0: N_ave*T = m g (t_fall + T + t_rise)
t_fall, t_rise = math.sqrt(2 * hi / g), math.sqrt(2 * hf / g)
N_trip = m * g * (t_fall + T + t_rise) / T
check(N_trip, N_ave, "whole-trip impulse gives the same N_ave")

# ---------------- what-if numbers ----------------
v_perfect = math.sqrt(2 * g * hi)
N_perfect = m * (2 * v_perfect) / T + W
N_stick = m * v_perfect / T + W
N_2T = dp / (2 * T) + W
N_wrong_sign = m * (v_after - v_perfect) / T + W   # signed: comes out negative
assert N_wrong_sign < 0
err_no_g = W / N_ave * 100                 # % low if gravity ignored
check(err_no_g, (N_ave - coll) / N_ave * 100, "% error from ignoring gravity")
T_soft = 0.5                               # landing on a cushion (our example)
N_soft = dp / T_soft + W
frac_soft = W / N_soft * 100
v_2h = -math.sqrt(2 * g * 2 * hi)
v_moon = -math.sqrt(2 * 1.62 * hi)
bounce_ratio = abs(v_after / v_before)     # coefficient of restitution
dp_perfect = 2 * m * v_perfect
dp_stick = m * v_perfect
KE_loss = 0.5 * m * (v_before ** 2 - v_after ** 2)
check(KE_loss, m * g * (hi - hf), "energy lost equals m g (h_i - h_f)")
times_weight = N_ave / W
flight_after = 2 * v_after / g             # time between this bounce and the next landing
KE_in, KE_out = 0.5 * m * v_before ** 2, 0.5 * m * v_after ** 2
check(KE_in, m * g * hi, "KE before impact = m g h_i")
t_grav_only = dp / W                       # time gravity alone would need to give the same momentum change
check(t_grav_only / T + 1, times_weight, "N_ave / mg = (dp / mg) / T + 1")
peak_half_sine = N_ave * math.pi / 2

from lib import why
# --- air-drag estimate used in the step-2 why-chain (typical tennis-ball values; assumed, not MIT's) ---
rho_air, Cd, d_ball = 1.2, 0.55, 0.067            # kg/m^3, drag coefficient, m
A_ball = math.pi * (d_ball / 2) ** 2
k_drag = 0.5 * rho_air * Cd * A_ball                # drag = k_drag * v^2
v_term = math.sqrt(W / k_drag)                      # terminal speed
drag_bottom = k_drag * v_perfect ** 2               # upper bound: drag at the no-drag impact speed
drag_frac = drag_bottom / W * 100
v_drag = v_term * math.sqrt(1 - math.exp(-2 * g * hi / v_term ** 2))   # exact for quadratic drag from rest
def fall_speed_drag(h, dt=1e-6):
    y, vv = h, 0.0
    while y > 0:
        vv += (g - k_drag * vv * vv / m) * dt; y -= vv * dt
    return vv
check(fall_speed_drag(hi), v_drag, "quadratic-drag impact speed: formula vs time-stepping", rel=1e-4)
check(drag_frac / 100, (v_perfect / v_term) ** 2, "drag/weight at the bottom = (v/v_terminal)^2")
speed_short = (1 - v_drag / v_perfect) * 100
k_spring = m * (math.pi / T) ** 2                   # spring constant for which half an oscillation lasts T
check(math.pi * math.sqrt(m / k_spring), T, "half-period of the implied spring = T")

# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
# Each 'because' line explains the line before it (the first explains the claim).
# (Named WHY, not W, because W already holds the ball's weight in this script.)
WHY = [
 [why("Why split the motion into fall, contact and rise?",
      "Because the simple free-fall rules (like v² = 2gh) hold only while the acceleration stays constant, and it is constant during the fall and the rise but not during the contact.",
      "Those rules are derived by assuming one fixed acceleration at every instant, so they give wrong answers whenever the acceleration changes.",
      f"During the fall and the rise the only force we keep is gravity (air is neglected), and gravity on the ball is constant, so the acceleration is a constant g = {sig(g)} m/s² downward.",
      "During contact the table adds a push that is huge and changes from instant to instant, so the net force, and with it the acceleration, keeps changing.",
      "The acceleration follows the forces because, at each instant, acceleration = net force ÷ mass.",
      root="newton2"),
  why("Why must we pick a positive direction, and why may it be 'up'?",
      "Because a velocity is an arrow, and on a vertical line it can point up or down.",
      "To write it as a single number we need a sign that says which way.",
      "Here this really matters: the ball's velocity reverses during the bounce, so its sign really does flip.",
      "If we lost track of signs, we would subtract speeds that should add, and get the wrong momentum change.",
      "Which direction gets '+' is not set by nature; any choice works if we keep it to the end, so 'up' is allowed.",
      root="def-coordinates"),
  why("Why does choosing down as positive give the same size of force?",
      f"Because flipping the positive direction flips the sign of every velocity, momentum and force component at once, which leaves every equation true, so it describes the same force, {sig(N_ave, 4)} N pointing up, just written as −{sig(N_ave, 4)} N.",
      "Every term in the equations we use, such as (N − mg) × T = m·v_after − m·v_before, contains exactly one such signed component, so all the terms change sign together.",
      "Multiplying every term of a true equation by −1 gives another true equation, so the solution keeps its size and only its sign label flips.",
      "Formulas that use only sizes, like v² = 2gh with the size g, do not change at all.",
      "This had to happen: the ball cannot know which way we drew our arrow, because the positive direction is a label we attach, not something in nature.",
      root="def-coordinates")],
 [why("Why is v² = 2gh for the fall?",
      "Because the kinetic energy gained, ½mv², equals the work gravity does, mgh; cancelling m and doubling gives v² = 2gh. (The ball starts at rest, so all of its kinetic energy is gained during the fall.)",
      "Gravity's work is mgh because work is force × distance moved along the force, and gravity's constant pull mg points along the downward motion for the whole drop h.",
      "Work done equals kinetic energy gained by the work-energy theorem, which we can use because gravity is the only force we keep (air neglected).",
      "That theorem is Newton's second law added up along the path: over each small stretch dx, F·dx = m·a·dx = m·v·dv, which is the small change in ½mv².",
      "a·dx = v·dv because a = dv/dt and dx = v·dt, so a·dx = (dv/dt)·v·dt = v·dv.",
      "Work and kinetic energy are defined as F·dx and ½mv² exactly so that this identity holds.",
      root="def-work-energy"),
  why(f"Why is v_before = −{sig(abs(v_before), 4)} m/s, with a minus sign?",
      f"Because its size is √(2ghᵢ) = {sig(abs(v_before), 4)} m/s, its direction is down, and with up positive a downward velocity carries a minus sign.",
      f"The size: 2 × {sig(g)} × {sig(hi)} = {sig(2 * g * hi, 4)} m²/s², whose square root is {sig(abs(v_before), 4)} m/s.",
      "The formula gives only a size because v² is the same for +v and −v: squaring erases the sign, so the direction must come from the picture.",
      "The picture: just before impact the ball is falling, i.e. moving down.",
      "Down is negative because in step 1 we chose up as positive, a labelling choice we keep to the end.",
      root="def-coordinates"),
  why("Why can we ignore air resistance during the fall?",
      f"Because with drag included the impact speed would be only about {sig(speed_short, 1)}% below √(2gh) = {sig(v_perfect, 4)} m/s: {sig(v_drag, 3)} m/s instead (an estimate with typical tennis-ball values, computed in the build).",
      f"The speed is barely reduced because drag stays small compared with the weight all the way down: about {sig(drag_frac, 2)}% of the weight at the bottom, and less earlier, when the ball is slower.",
      f"Drag is that small because, for a ball like this, drag ≈ ½ρC_dAv²; with air density {sig(rho_air)} kg/m³, C_d ≈ {sig(Cd)} and a {sig(d_ball * 100)} cm diameter it is about {sig(drag_bottom, 2)} N at {sig(v_perfect, 3)} m/s, against a weight of {sig(W, 3)} N.",
      f"Put another way: drag would equal the weight only at about {sig(v_term, 2)} m/s (the terminal speed), and since drag grows as speed², at {sig(v_perfect, 3)} m/s it is ({sig(v_perfect, 3)} ÷ {sig(v_term, 2)})² of the weight.",
      "The ½ρC_dAv² rule and the value of C_d are themselves approximate fits to experiments, so leaving drag out is a modelling choice, justified here only by this estimate.",
      root="model")],
 [why("Why does the same rule, run backwards, give the speed after the bounce?",
      "Because after leaving the table only gravity acts again, and on the way up it removes exactly mg·h_f of kinetic energy, leaving none at the top; so ½m·v_after² = mg·h_f, i.e. v_after = √(2g·h_f).",
      f"It removes mg·h_f because the ball rises h_f = {sig(hf)} m while gravity points down, so gravity's work is negative, −mg·h_f, and negative work takes kinetic energy away (work-energy theorem).",
      "None is left at the top because the highest point is where the velocity passes from up to down, so it is zero there, and so is the kinetic energy (the motion is purely vertical).",
      "The velocity must pass through zero because it changes smoothly under the finite pull of gravity: it cannot jump from up to down without passing 0.",
      "The work-energy theorem used here is Newton's second law added up along the path, with work and kinetic energy defined to make that true.",
      root="def-work-energy"),
  why(f"Why is v_after = +{sig(v_after, 4)} m/s?",
      f"Because its size is √(2g·h_f) = {sig(v_after, 4)} m/s and it points up, which we called positive.",
      f"The size: 2 × {sig(g)} × {sig(hf)} = {sig(2 * g * hf, 4)} m²/s², whose square root is {sig(v_after, 4)} m/s.",
      "The direction is up because just after the bounce the ball moves away from the table; the formula cannot tell us this, since squaring erases signs.",
      "Up gets '+' because of the step-1 choice.",
      "The sign is a label we chose; only the size is fixed by the physics.",
      root="def-coordinates"),
  why(f"Why is the ball slower after the bounce, and where did the {sig(KE_loss * 1000, 3)} mJ go?",
      f"Because part of the kinetic energy it arrived with did not come back as motion: {sig(KE_in * 1000, 4)} mJ before, {sig(KE_out * 1000, 4)} mJ after, a difference of {sig(KE_loss * 1000, 3)} mJ, which equals mg(hᵢ − h_f), the height not regained.",
      "It did not come back because the squash is not perfectly springy: the rubber and the air inside the ball do not return all the energy stored in squashing them.",
      "Rubber has internal friction: its long molecules rub and slip past each other as it bends, turning part of the deformation energy into random molecular motion (heat); some energy also leaves as sound and as vibrations of ball and table.",
      "The energy must have gone somewhere, because energy is never destroyed, only changed in form.",
      "Most of it ends up as heat (the vibrations also die out as heat), but the exact split depends on the ball and table and is hard to measure, so we do not claim one.",
      root="energy-conservation")],
 [why("Why track momentum (m × v) rather than speed or energy?",
      "Because what we know about the contact is its duration T, and a change of momentum is tied directly to force × time, while a change of kinetic energy is tied to force × distance (the squash depth, which we do not know).",
      "Momentum change equals force × time because Newton's second law can be written as: net force = rate of change of momentum, so over a time T, (average net force) × T = Δp.",
      "Energy could not replace it here anyway: the bounce loses energy (step 3) by an amount that depends on unknown details of the squash.",
      "Newton's second law takes the form 'net force = rate of change of m × v' because, for a ball whose mass does not change, the rate of change of mv is m × (rate of change of v) = ma.",
      "Momentum is defined as m × v precisely so that this law, and momentum conservation, take a simple form.",
      root="def-momentum"),
  why("Why is the change 'after minus before'?",
      "Because 'change' means how much a quantity went up by: its final value minus its initial value.",
      "If you had 3 and end with 5, the change is 5 − 3 = +2, the amount you had to add.",
      "The same rule holds for signed quantities like velocity: they are just numbers that can be negative.",
      "So Δp = m·v_after − m·v_before.",
      "Doing it the other way round would give the change from after back to before, which has the opposite sign.",
      root="math"),
  why("Why does subtracting the negative v_before add the two speeds?",
      f"Because v_before is negative (−{sig(abs(v_before), 4)} m/s), and subtracting a negative number adds its size: a − (−b) = a + b.",
      "Subtracting a negative adds because a − c asks 'how much must be added to c to reach a?', and to get from −b up to a you must climb b to reach 0 and then a more.",
      f"Physically, the table must first remove the ball's downward momentum: {sig(m)} × {sig(abs(v_before), 4)} = {sig(m * abs(v_before), 4)} kg·m/s of upward change.",
      f"Then it must create upward momentum: {sig(m)} × {sig(v_after, 4)} = {sig(m * v_after, 4)} kg·m/s more.",
      f"Both changes point up, so they add: {sig(dp, 4)} kg·m/s upward.",
      root="math")],
 [why("Why do only the table's push and gravity act during contact?",
      "Because gravity acts on the ball all the time, the only thing touching it is the table (and the air), and the other possible forces are negligible or absent.",
      "The table could also push sideways (friction), but the ball moves straight down with no spin, so there is no sideways sliding for friction to resist.",
      f"The air's forces (drag, buoyancy) are a few percent of the ball's weight at most, tiny next to a table push of about {sig(times_weight, 3)} times the weight.",
      "So we keep two forces and drop the rest.",
      "Dropping the small forces and the sideways motion is a modelling choice.",
      root="model"),
  why("Why does N start at zero, rise to a peak and fall back to zero?",
      "Because the table pushes only as much as ball and table are squashed against each other, and the squash grows from zero at first touch to a maximum and back to zero at lift-off.",
      "The push depends on the squash because a squashed ball acts roughly like a spring: the more it is deformed, the harder it pushes back.",
      "The squash grows while the ball's centre is still moving down, is largest when the centre stops, and shrinks as the ball re-expands; so the push is largest around that moment (not exactly at it, because rubber's internal friction also makes the push depend on how fast it is being squashed).",
      "The ball pushes back when squashed because the compressed air inside presses harder on the wall and the bent rubber wall resists; rubber springs back mainly because its long, jiggling molecules are pulled out of their most likely tangled shapes.",
      "At the bottom, both effects come from molecules colliding and repelling at close range as they jiggle: electrical repulsion between atoms.",
      root="contact-em"),
  why("Why is the net upward force N(t) − mg?",
      "Because forces on the same object add as arrows, N points up (+N) and gravity points down (−mg).",
      "Along one line, adding arrows means adding signed numbers: N + (−mg) = N − mg.",
      "N counts as + and gravity as − because we chose up as positive in step 1.",
      "Forces add as arrows because each force produces its own acceleration, and the accelerations add.",
      "That is how Newton's second law works with several forces, checked by experiment.",
      root="newton2")],
 [why("Why does the area under the net-force graph equal Δp?",
      "Because each thin strip of area under the graph, (net force) × dt, equals the momentum change in that tiny time dt, and the whole area is the sum of the strips, just as the total Δp is the sum of the tiny changes.",
      "A strip equals the tiny momentum change because Newton's second law says net force = rate of change of momentum (for a ball whose mass does not change), so in a time dt the momentum changes by (net force) × dt.",
      "A strip's area is (net force) × dt because it is a thin rectangle of height F and width dt.",
      "Adding the strips gives the area exactly, not approximately, in the limit of ever thinner strips: that limit is the integral.",
      "So this 'impulse law' is nothing new: it is Newton's second law added up over time.",
      root="newton2"),
  why("Why define the average force as the height of a rectangle with the same area?",
      "Because only the area under N(t) affects the bounce, not its shape, so a single number, the height of a same-area rectangle of width T, carries everything we need.",
      "Only the area matters because Δp equals the area under the net-force graph (previous chain).",
      "We need such a shortcut because the real N(t) is a curved hump whose exact shape we do not know.",
      "That height is unique, area ÷ T, and it is exactly the usual meaning of a time-average: N_ave = (1/T) × (area under N(t)).",
      f"Check: any hump with that area gives the same bounce; the build runs a half-sine hump peaking at {sig(peak_half_sine, 4)} N and gets exactly v_after.",
      root="math"),
  why("Why is the net-force area (N_ave − mg) × T?",
      "Because the area under N(t) − mg is the area under N(t) minus the area under mg, which is N_ave × T − mg × T.",
      "The area under a difference of two graphs is the difference of their areas, because each thin strip of the difference is the difference of the two strips.",
      "The area under N(t) is N_ave × T by the definition of N_ave (previous chain).",
      f"mg = {sig(W, 3)} N is constant, so the area under it is a plain rectangle, mg × T.",
      "That integrals of a difference subtract is a rule of calculus.",
      root="math-calculus"),
  why(f"Why is T = {sig(T * 1000)} ms, and why must it be measured?",
      f"Because MIT's problem gives T only as a symbol; {sig(T * 1000)} ms is our example, chosen to be like real tennis balls on hard surfaces, which stay in contact for a few milliseconds.",
      "Real contact times are set mainly by the ball's mass and stiffness (and a little by the impact speed), because a squashed ball acts roughly like a spring and the contact lasts about half of one spring oscillation.",
      "Half an oscillation, because the ball goes from zero squash, through maximum squash, and back to zero squash: half of a full back-and-forth cycle.",
      f"For an ideal spring that half-cycle lasts π√(m/k): a stiffer spring (bigger k) turns the ball round sooner, a heavier ball later. Our {sig(T * 1000)} ms corresponds to k ≈ {sig(k_spring / 1000, 2)} kN/m.",
      "A real ball is only roughly a spring (its stiffness grows with squash, and rubber loses energy), and its stiffness depends on the rubber and the air pressure inside, so T cannot be predicted exactly from simple data and must be measured.",
      root="measurement")],
 [why("Why do we add mg, rather than subtract it, to get N_ave?",
      "Because the table must do two jobs at once: supply the momentum change, Δp / T on average, and also hold the ball up against gravity, mg; the two add.",
      "It has to cancel gravity because gravity keeps pulling down during the contact, and only the net force, N − mg, changes the ball's momentum.",
      "The net force is N − mg because forces on one object add as arrows; with up positive that is N + (−mg).",
      "In symbols: (N_ave − mg) × T = Δp; dividing by T and adding mg to both sides gives N_ave = Δp / T + mg.",
      "Net force × time = Δp is Newton's second law added up over the contact.",
      root="newton2"),
  why(f"Why is the push about {sig(times_weight, 3)} times the ball's weight?",
      f"Because N_ave ÷ mg = (Δp/T) ÷ mg + 1 = {sig(t_grav_only / T, 3)} + 1 = {sig(times_weight, 3)}.",
      f"The big part, (Δp/T) ÷ mg, is large because the table makes the momentum change that gravity alone would need {sig(t_grav_only, 3)} s to make, in just {sig(T)} s: {sig(t_grav_only / T, 3)} times faster.",
      "Faster means proportionally more force, because force × time = Δp: for a fixed Δp, the force is inversely proportional to the time.",
      "The extra '+ 1' is the one weight the table must also supply just to cancel gravity (previous chain).",
      "Force × time = Δp is Newton's second law added up over time.",
      root="newton2"),
  why("Why is the peak force bigger than the average?",
      "Because the force is below its average near the start and end of the contact, and a quantity that is below its average for part of the time must be above it at some other time.",
      "It must be above somewhere because the average is the level where the areas balance: N_ave × T equals the total area, so the parts of N(t) − N_ave must add to zero.",
      "The 'below' parts add negative area, so some 'above' parts with positive area are needed to bring the sum back to zero.",
      "The force is below average near the ends because it is zero at the instants of first touch and lift-off (nothing is squashed then), while the average is positive.",
      f"How much bigger depends on the shape: for a half-sine hump the peak is π/2 times the average, {sig(peak_half_sine, 4)} N.",
      root="math")],
 [why(f"Why does ignoring gravity make the answer {sig(err_no_g, 2)}% too low?",
      f"Because ignoring gravity leaves out exactly mg = {sig(W, 3)} N, and that is {sig(err_no_g, 2)}% of the correct answer, {sig(N_ave, 4)} N.",
      f"Exactly mg is missing because the correct push is Δp/T + mg = {sig(N_ave, 4)} N, while ignoring gravity gives just Δp/T = {sig(coll, 4)} N.",
      "The correct push contains + mg because the table must also cancel gravity during the contact (step 7).",
      f"'Percent too low' means (missing amount) ÷ (correct value): {sig(W, 3)} ÷ {sig(N_ave, 4)} = {sig(err_no_g, 2)}%.",
      "So the error is exactly gravity's share of the total push, whatever the numbers.",
      root="math"),
  why("Why does gravity matter more when the contact lasts longer?",
      f"Because gravity's share is mg ÷ (Δp/T + mg), and only Δp/T depends on T: it shrinks as T grows, so the share grows. At T = {sig(T_soft)} s, Δp/T is {sig(dp / T_soft, 3)} N and mg is {sig(W, 3)} N, so gravity is {sig(frac_soft, 2)}% of the push.",
      "Δp/T shrinks because it is the force needed to make the same momentum change in time T; spreading the same Δp over more time needs less force (force × time = Δp).",
      "mg does not shrink because the ball's weight does not depend on how long it touches the table, or on what it touches.",
      "Weight depends only on the ball's mass and on g, the acceleration gravity gives every object near Earth's surface.",
      f"g = {sig(g)} m/s² is a measured property of Earth's gravity near its surface.",
      root="gravity-g")],
 [why("Why is the total momentum change over the whole trip zero?",
      "Because the total change equals final momentum minus initial momentum, and both are zero.",
      "The start is zero because the ball is released from rest.",
      "The end is zero because at the top of the bounce the ball is momentarily at rest: its velocity changes smoothly from up to down, so it passes through zero there.",
      "Total change = final − initial no matter what happens in between, because when all the small changes are added, each in-between value is added once and subtracted once, so only the start and the end survive.",
      "That cancellation is pure arithmetic (a 'telescoping' sum).",
      root="math"),
  why("Why must the table's impulse balance gravity's over the whole trip?",
      "Because the total impulse of all forces over the trip equals the total momentum change, which is zero, so the upward and downward impulses must cancel.",
      "Total impulse = total Δp because over each tiny time, (net force) × dt = change in momentum (step 6), and these add up over the whole trip.",
      f"Gravity's impulse is mg × (total time), downward, because gravity acts throughout: fall ({sig(t_fall, 4)} s) + contact ({sig(T)} s) + rise ({sig(t_rise, 4)} s).",
      "The table's impulse is N_ave × T, upward, because it acts only during contact; so N_ave × T = mg × (t_fall + T + t_rise).",
      "No other impulses appear because we neglect air resistance, the same modelling choice as before.",
      root="newton2"),
  why(f"Why does the fall take √(2hᵢ/g) = {sig(t_fall, 4)} s, and the rise {sig(t_rise, 4)} s?",
      f"Because, starting from rest with constant acceleration g, a body covers ½gt² in time t; setting ½gt² = hᵢ gives t = √(2hᵢ/g) = {sig(t_fall, 4)} s, and with h_f, {sig(t_rise, 4)} s.",
      "The distance is ½gt² because the speed grows steadily from 0 to gt, so its average over that time is ½gt, and distance = average speed × time.",
      "The rise uses the same formula because it is the fall run in reverse: slowing from v to 0 under constant g takes as long, and covers as much height, as speeding from 0 to v.",
      "The speed grows steadily (v = gt) because the acceleration is constant: the same g every second.",
      "It is constant because near Earth's surface gravity gives every object the same acceleration g (and we neglect air).",
      root="gravity-g")],
]
_W = iter(WHY)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Split the story into three parts and pick 'up' as positive",
  f"The ball [[falls|given]] from {sig(hi)} m, is [[squashed against the table|warn]] for a very short time T, then [[rises|given]] to {sig(hf)} m. We handle each part separately. Velocities change direction during the bounce, so signs matter: we call [[up positive|law]] and keep that choice to the end. Anything moving down gets a minus sign.",
  r"\text{positive} = \uparrow, \qquad \text{fall} \to \text{contact (time } \given{T}) \to \text{rise}",
  what_if=[("If we chose down as positive", f"v_before would be +{sig(abs(v_before), 4)} m/s and v_after −{sig(v_after, 4)} m/s. The force's size comes out the same, {sig(N_ave, 4)} N; only its sign label flips."),
           ("If we skipped splitting and tried one formula for the whole motion", "we'd mix two kinds of motion: free fall (only gravity acts) and contact (a huge, changing table force). Splitting lets us use simple free-fall rules where they apply.")],
  measure=["Film the drop beside a metre stick, with the phone camera at mid-height to avoid a viewing-angle error.",
           "A motion sensor (ultrasonic ranger) above the ball records its height many times a second.",
           "Mark the drop height with tape on a wall."]),

 step_w("Speed just before hitting: from the drop height",
  f"During the fall only gravity acts, so the ball gains speed steadily. The free-fall rule [[v² = 2 g h|law]] (from energy: mgh of height becomes ½mv² of motion) gives speed √(2 × {sig(g)} × {sig(hi)}) = {sig(abs(v_before), 4)} m/s. It is moving [[down|warn]], so with up positive: [[v_before = −{sig(abs(v_before), 4)} m/s|unknown]].",
  r"\unknown{v_\text{before}} = -\sqrt{2 g \given{h_i}} = " + sig(v_before, 4) + r"\ \text{m/s}",
  what_if=[(f"If dropped from {sig(2 * hi)} m (double)", f"speed grows by √2 to {sig(abs(v_2h), 4)} m/s, not double, because height is inside a square root."),
           ("If dropped on the Moon (g = 1.62 m/s²)", f"it would hit at only {sig(abs(v_moon), 3)} m/s."),
           ("If air resistance mattered (light, large ball like a balloon)", "the real speed would be lower than √(2gh); for a tennis ball from 1 m the difference is small, a few percent at most.")],
  measure=["High-speed video: distance moved between the last two frames ÷ time between frames.",
           f"Time the fall from release to impact (slow-motion video, or a sound-triggered stopwatch app started by the click of a release clamp and stopped by the impact): v = g × fall time (here {sig(t_fall, 3)} s).",
           "Two light gates a few centimetres apart just above the table: gap ÷ time between them."],
  note="Assumes air resistance is negligible over a 1 m drop. Released from rest, as MIT states."),

 step_w("Speed just after leaving: work backwards from the bounce height",
  f"After the bounce only gravity acts again, so the same rule works in reverse: to reach {sig(hf)} m it must have left with speed √(2 × {sig(g)} × {sig(hf)}) = {sig(v_after, 4)} m/s. It moves [[up|given]], so [[v_after = +{sig(v_after, 4)} m/s|unknown]]. It is smaller than the incoming speed: the ball lost {sig(KE_loss * 1000, 3)} mJ to heat and sound.",
  r"\unknown{v_\text{after}} = +\sqrt{2 g \given{h_f}} = +" + sig(v_after, 4) + r"\ \text{m/s}",
  what_if=[(f"If the bounce were perfect (h_f = {sig(hi)} m)", f"v_after = +{sig(v_perfect, 4)} m/s, the same size as before, just reversed."),
           ("If the ball stuck to the table (h_f = 0, like putty)", "v_after = 0."),
           (f"If h_f were {sig(hf / 2)} m", f"v_after = {sig(math.sqrt(2 * g * hf / 2), 4)} m/s: half the height gives 1/√2 of the speed.")],
  measure=["Film the rise and read the peak height off a metre stick behind the ball.",
           f"Record the sound of two bounces with a phone: the gap is the flight time t = 2v/g (here {sig(flight_after, 3)} s), so v = g t / 2.",
           f"Bounce ratio: v_after ÷ |v_before| = √(h_f/h_i) = {sig(bounce_ratio, 3)}. Sports rules test balls this way by drop-and-rebound height."]),

 step_w("Change in momentum: a minus minus becomes a plus",
  f"Momentum is mass × velocity. The change is (after) − (before) = m v_after − m v_before = {sig(m)} × ({sig(v_after, 4)} − (−{sig(abs(v_before), 4)})). Subtracting a [[negative|warn]] number adds its size: the ball must first be [[stopped]] ({sig(abs(v_before), 4)} m/s) and then [[thrown back up]] ({sig(v_after, 4)} m/s). Total: [[Δp = {sig(dp, 4)} kg·m/s|unknown]], pointing up.",
  r"\Delta p = m\,v_\text{after} - m\,v_\text{before} = m\left(\sqrt{2gh_f}+\sqrt{2gh_i}\right) = \unknown{" + sig(dp, 4) + r"\ \text{kg m/s}}",
  what_if=[("If we forgot the minus sign on v_before", f"we'd compute {sig(m)} × ({sig(v_after, 4)} − {sig(abs(v_before), 4)}) = −{sig(abs(m * (v_after - v_perfect)), 3)} kg·m/s: about {sig(dp / abs(m * (v_after - v_perfect)), 2)} times too small and pointing the wrong way. Carried through, it would give N_ave = −{sig(abs(N_wrong_sign), 3)} N instead of +{sig(N_ave, 4)} N: a table pulling the ball down, which a table cannot do."),
           ("If the bounce were perfect", f"Δp = 2 m v = {sig(dp_perfect, 4)} kg·m/s, the biggest possible for this drop."),
           ("If the ball stuck", f"Δp = m × {sig(v_perfect, 4)} = {sig(dp_stick, 4)} kg·m/s: only the stopping part. A bouncing ball needs more push than a sticking one.")],
  measure=["Mass from a kitchen scale; velocities from video; multiply.",
           "A force plate under the table records force against time; the area under that curve minus mg·T is Δp.",
           "Two light gates just above the table time the ball going down and coming back up; each speed × mass gives a momentum, then subtract."]),

 step_w("Which forces act during the squash",
  f"While touching, two forces act: the [[table's push N|unknown]] up and [[gravity mg|given]] down, mg = {sig(m)} × {sig(g)} = {sig(W, 3)} N. N is [[not constant|warn]]: it starts at zero, peaks around when the ball is most squashed, and falls back to zero as it leaves. So the net upward force at each instant is N(t) − mg.",
  r"F_\text{net}(t) = \unknown{N(t)} - \given{m g}, \qquad m g = " + sig(W, 3) + r"\ \text{N}",
  what_if=[("If we forgot gravity during contact", f"we'd use N alone as the net force. Step 8 shows that costs {sig(err_no_g, 2)}% here."),
           ("If the ball were twice as heavy (same heights, same T)", f"mg doubles to {sig(2 * W, 3)} N and everything else in the answer doubles too: N_ave = {sig(2 * N_ave, 4)} N.")],
  measure=["Kitchen scale for m.",
           "A force plate (or a cheap load cell under a small board) records N(t) during contact.",
           "A piezo disc taped under the table gives a voltage spike whose shape follows N(t)."],
  note="We treat the ball as moving straight up and down, with no spin and no sideways motion."),

 step_w("Impulse: force × time equals change in momentum",
  f"Newton's second law says net force = rate of change of momentum. Adding that up over the contact gives the [[impulse law|law]]: the area under the net-force-vs-time graph equals Δp. The [[average force|unknown]] is defined so that a rectangle of height N_ave and width T has the same area as the real hump. So (N_ave − mg) × T = Δp, with [[T = {sig(T * 1000)} ms|given]].",
  r"\law{\int_0^T (N - mg)\,dt = \Delta p} \;\Rightarrow\; (\unknown{N_\text{ave}} - mg)\,\given{T} = \Delta p",
  what_if=[(f"If the contact lasted twice as long ({sig(2 * T * 1000)} ms, a softer floor)", f"the same Δp spread over double the time: the collision part halves to {sig(dp / (2 * T), 4)} N, so N_ave = {sig(N_2T, 4)} N."),
           ("If the real force were a smooth half-sine hump instead of a flat rectangle", f"its peak would be π/2 times the average, {sig(N_ave * math.pi / 2, 4)} N, but the bounce would be identical. Our build simulates that hump and gets exactly v_after.")],
  measure=["High-speed video (1000+ frames per second): count frames of contact.",
           "Electrical method: put foil on the ball and the table and time how long the circuit is closed.",
           "Force plate: the width of the spike on its trace is T."],
  note=f"T = {sig(T * 1000)} ms is our example; real tennis-ball contacts on hard surfaces are a few milliseconds."),

 step_w("Solve for the average push",
  f"Move mg to the other side: N_ave = Δp/T + mg = {sig(dp, 4)} / {sig(T)} + {sig(W, 3)} = {sig(coll, 4)} + {sig(W, 3)} = [[{sig(N_ave, 4)} N|unknown]]. That is about [[{sig(times_weight, 3)} times the ball's weight|warn]], for a few milliseconds.",
  r"\hl{\unknown{N_\text{ave}} = \frac{m\left(\sqrt{2gh_f}+\sqrt{2gh_i}\right)}{T} + mg} = " + sig(N_ave, 4) + r"\ \text{N}",
  what_if=[("If the bounce were perfect (h_f = h_i)", f"N_ave = {sig(N_perfect, 4)} N."),
           ("If the ball stuck (h_f = 0)", f"N_ave = {sig(N_stick, 4)} N."),
           (f"If T were doubled to {sig(2 * T * 1000)} ms", f"N_ave = {sig(N_2T, 4)} N. Note the mg part does not halve, so it's slightly more than half of {sig(N_ave, 4)} N.")],
  measure=["Average a force-plate trace over the contact time.",
           "Compute it from video: heights give the speeds, frame count gives T.",
           "Rough cross-check: press the ball slowly onto a scale until it flattens as much as in a high-speed video of the bounce; the reading is of the same order as the peak force (the ball acts roughly like a spring)."],
  note="This is an average. The peak force during the hump is larger."),

 step_w("How much does gravity matter here?",
  f"The collision part is {sig(coll, 4)} N; gravity adds only {sig(W, 3)} N, which is [[{sig(err_no_g, 2)}%|warn]] of the total. So ignoring gravity during the bounce would make the answer {sig(err_no_g, 2)}% too low: usually acceptable for hard, quick bounces. It matters only when T is long, because then Δp/T is small.",
  r"\frac{mg}{N_\text{ave}} = " + sig(err_no_g, 2) + r"\%",
  what_if=[(f"If the contact were stretched to T = {sig(T_soft)} s (a deep cushion; same speeds kept just to isolate the effect of T)", f"N_ave = {sig(N_soft, 3)} N, and gravity is {sig(frac_soft, 2)}% of it. Ignoring it would be a serious error."),
           (f"If T were {sig(2 * T * 1000)} ms", f"gravity's share rises to {sig(W / N_2T * 100, 2)}%."),
           (f"If dropped from {sig(2 * hi)} m with the same bounce ratio and the same T", f"Δp grows by √2, so gravity's share drops to {sig(W / (dp * math.sqrt(2) / T + W) * 100, 2)}%.")],
  measure=["Compare force-plate area with and without subtracting mg·T.",
           "Weigh the ball (mg) and compare with the force-plate peak.",
           "Estimate T from the squash depth d and impact speed: roughly T ≈ πd/v for a spring-like ball."]),

 step_w("Independent check: the whole trip from rest to rest",
  f"Look at the whole trip: start at rest, end at rest at the top. Total momentum change = [[0|given]]. So the table's total impulse must cancel gravity's impulse over the whole trip: N_ave T = mg × (fall time + T + rise time) = {sig(m)} × {sig(g)} × ({sig(t_fall, 4)} + {sig(T)} + {sig(t_rise, 4)}) s. That gives N_ave = [[{sig(N_trip, 4)} N|unknown]], the same answer by a different route.",
  r"\unknown{N_\text{ave}}\,T = m g\,(t_\text{fall} + T + t_\text{rise}) \;\Rightarrow\; N_\text{ave} = " + sig(N_trip, 4) + r"\ \text{N}",
  what_if=[("If the bounce were perfect", f"t_rise = t_fall = {sig(t_fall, 4)} s, giving N_ave = {sig(m * g * (2 * t_fall + T) / T, 4)} N, matching step 7."),
           ("If the ball stuck", f"t_rise = 0, giving {sig(m * g * (t_fall + T) / T, 4)} N, matching step 7.")],
  measure=["Stopwatch or audio timing of the fall and of the rise.",
           f"Video timestamps: release, impact, leaving the table, top of bounce.",
           "Same force plate data, checked against the flight times."],
  note="This works because gravity is the only other force over the whole trip (air resistance neglected)."),
]

exercise(
 "06-bouncing-ball", 6, "The bouncing ball", "Momentum and impulse",
 "15.3 Worked Example: Bouncing Ball",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-5-momentum-and-impulse/15-3-worked-example-bouncing-ball/",
 "A ball of mass m is let go from rest at height hᵢ above a table. It hits the table, stays in contact for a short time T, and bounces straight back up to a highest point h_f. How big, on average, is the force the table exerts on the ball during the contact?",
 [("m", "mass of the ball", f"{sig(m)} kg (our example, about a tennis ball)"),
  ("hᵢ", "release height", f"{sig(hi)} m (our example)"),
  ("h_f", "height after the bounce", f"{sig(hf)} m (our example)"),
  ("T", "contact time", f"{sig(T * 1000)} ms (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"N_\text{ave} = \frac{m\left(\sqrt{2gh_f}+\sqrt{2gh_i}\right)}{T} + mg = " + sig(N_ave, 4) + r"\ \text{N}",
 f"MIT gets the same formula, N_ave = m(√(2g h_f) + √(2g hᵢ))/T + mg, including gravity during contact; with our example numbers it gives {sig(N_ave, 4)} N, which we confirm by a simulated force pulse and by the whole-trip impulse.",
)
