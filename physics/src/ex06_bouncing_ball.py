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

steps = [
 step("Split the story into three parts and pick 'up' as positive",
  f"The ball [[falls|given]] from {sig(hi)} m, is [[squashed against the table|warn]] for a very short time T, then [[rises|given]] to {sig(hf)} m. We handle each part separately. Velocities change direction during the bounce, so signs matter: we call [[up positive|law]] and keep that choice to the end. Anything moving down gets a minus sign.",
  r"\text{positive} = \uparrow, \qquad \text{fall} \to \text{contact (time } \given{T}) \to \text{rise}",
  what_if=[("If we chose down as positive", f"v_before would be +{sig(abs(v_before), 4)} m/s and v_after −{sig(v_after, 4)} m/s. The force's size comes out the same, {sig(N_ave, 4)} N; only its sign label flips."),
           ("If we skipped splitting and tried one formula for the whole motion", "we'd mix two kinds of motion: free fall (only gravity acts) and contact (a huge, changing table force). Splitting lets us use simple free-fall rules where they apply.")],
  measure=["Film the drop beside a metre stick, with the phone camera at mid-height to avoid a viewing-angle error.",
           "A motion sensor (ultrasonic ranger) above the ball records its height many times a second.",
           "Mark the drop height with tape on a wall."]),

 step("Speed just before hitting: from the drop height",
  f"During the fall only gravity acts, so the ball gains speed steadily. The free-fall rule [[v² = 2 g h|law]] (from energy: mgh of height becomes ½mv² of motion) gives speed √(2 × {sig(g)} × {sig(hi)}) = {sig(abs(v_before), 4)} m/s. It is moving [[down|warn]], so with up positive: [[v_before = −{sig(abs(v_before), 4)} m/s|unknown]].",
  r"\unknown{v_\text{before}} = -\sqrt{2 g \given{h_i}} = " + sig(v_before, 4) + r"\ \text{m/s}",
  what_if=[(f"If dropped from {sig(2 * hi)} m (double)", f"speed grows by √2 to {sig(abs(v_2h), 4)} m/s, not double, because height is inside a square root."),
           ("If dropped on the Moon (g = 1.62 m/s²)", f"it would hit at only {sig(abs(v_moon), 3)} m/s."),
           ("If air resistance mattered (light, large ball like a balloon)", "the real speed would be lower than √(2gh); for a tennis ball from 1 m the difference is small, a few percent at most.")],
  measure=["High-speed video: distance moved between the last two frames ÷ time between frames.",
           f"Time the fall from release to impact (slow-motion video, or a sound-triggered stopwatch app started by the click of a release clamp and stopped by the impact): v = g × fall time (here {sig(t_fall, 3)} s).",
           "Two light gates a few centimetres apart just above the table: gap ÷ time between them."],
  note="Assumes air resistance is negligible over a 1 m drop. Released from rest, as MIT states."),

 step("Speed just after leaving: work backwards from the bounce height",
  f"After the bounce only gravity acts again, so the same rule works in reverse: to reach {sig(hf)} m it must have left with speed √(2 × {sig(g)} × {sig(hf)}) = {sig(v_after, 4)} m/s. It moves [[up|given]], so [[v_after = +{sig(v_after, 4)} m/s|unknown]]. It is smaller than the incoming speed: the ball lost {sig(KE_loss * 1000, 3)} mJ to heat and sound.",
  r"\unknown{v_\text{after}} = +\sqrt{2 g \given{h_f}} = +" + sig(v_after, 4) + r"\ \text{m/s}",
  what_if=[(f"If the bounce were perfect (h_f = {sig(hi)} m)", f"v_after = +{sig(v_perfect, 4)} m/s, the same size as before, just reversed."),
           ("If the ball stuck to the table (h_f = 0, like putty)", "v_after = 0."),
           (f"If h_f were {sig(hf / 2)} m", f"v_after = {sig(math.sqrt(2 * g * hf / 2), 4)} m/s: half the height gives 1/√2 of the speed.")],
  measure=["Film the rise and read the peak height off a metre stick behind the ball.",
           f"Record the sound of two bounces with a phone: the gap is the flight time t = 2v/g (here {sig(flight_after, 3)} s), so v = g t / 2.",
           f"Bounce ratio: v_after ÷ |v_before| = √(h_f/h_i) = {sig(bounce_ratio, 3)}. Sports rules test balls this way by drop-and-rebound height."]),

 step("Change in momentum: a minus minus becomes a plus",
  f"Momentum is mass × velocity. The change is (after) − (before) = m v_after − m v_before = {sig(m)} × ({sig(v_after, 4)} − (−{sig(abs(v_before), 4)})). Subtracting a [[negative|warn]] number adds its size: the ball must first be [[stopped]] ({sig(abs(v_before), 4)} m/s) and then [[thrown back up]] ({sig(v_after, 4)} m/s). Total: [[Δp = {sig(dp, 4)} kg·m/s|unknown]], pointing up.",
  r"\Delta p = m\,v_\text{after} - m\,v_\text{before} = m\left(\sqrt{2gh_f}+\sqrt{2gh_i}\right) = \unknown{" + sig(dp, 4) + r"\ \text{kg m/s}}",
  what_if=[("If we forgot the minus sign on v_before", f"we'd compute {sig(m)} × ({sig(v_after, 4)} − {sig(abs(v_before), 4)}) = −{sig(abs(m * (v_after - v_perfect)), 3)} kg·m/s: about {sig(dp / abs(m * (v_after - v_perfect)), 2)} times too small and pointing the wrong way. Carried through, it would give N_ave = −{sig(abs(N_wrong_sign), 3)} N instead of +{sig(N_ave, 4)} N: a table pulling the ball down, which a table cannot do."),
           ("If the bounce were perfect", f"Δp = 2 m v = {sig(dp_perfect, 4)} kg·m/s, the biggest possible for this drop."),
           ("If the ball stuck", f"Δp = m × {sig(v_perfect, 4)} = {sig(dp_stick, 4)} kg·m/s: only the stopping part. A bouncing ball needs more push than a sticking one.")],
  measure=["Mass from a kitchen scale; velocities from video; multiply.",
           "A force plate under the table records force against time; the area under that curve minus mg·T is Δp.",
           "Two light gates just above the table time the ball going down and coming back up; each speed × mass gives a momentum, then subtract."]),

 step("Which forces act during the squash",
  f"While touching, two forces act: the [[table's push N|unknown]] up and [[gravity mg|given]] down, mg = {sig(m)} × {sig(g)} = {sig(W, 3)} N. N is [[not constant|warn]]: it starts at zero, peaks when the ball is most squashed, and falls back to zero as it leaves. So the net upward force at each instant is N(t) − mg.",
  r"F_\text{net}(t) = \unknown{N(t)} - \given{m g}, \qquad m g = " + sig(W, 3) + r"\ \text{N}",
  what_if=[("If we forgot gravity during contact", f"we'd use N alone as the net force. Step 8 shows that costs {sig(err_no_g, 2)}% here."),
           ("If the ball were twice as heavy (same heights, same T)", f"mg doubles to {sig(2 * W, 3)} N and everything else in the answer doubles too: N_ave = {sig(2 * N_ave, 4)} N.")],
  measure=["Kitchen scale for m.",
           "A force plate (or a cheap load cell under a small board) records N(t) during contact.",
           "A piezo disc taped under the table gives a voltage spike whose shape follows N(t)."],
  note="We treat the ball as moving straight up and down, with no spin and no sideways motion."),

 step("Impulse: force × time equals change in momentum",
  f"Newton's second law says net force = rate of change of momentum. Adding that up over the contact gives the [[impulse law|law]]: the area under the net-force-vs-time graph equals Δp. The [[average force|unknown]] is defined so that a rectangle of height N_ave and width T has the same area as the real hump. So (N_ave − mg) × T = Δp, with [[T = {sig(T * 1000)} ms|given]].",
  r"\law{\int_0^T (N - mg)\,dt = \Delta p} \;\Rightarrow\; (\unknown{N_\text{ave}} - mg)\,\given{T} = \Delta p",
  what_if=[(f"If the contact lasted twice as long ({sig(2 * T * 1000)} ms, a softer floor)", f"the same Δp spread over double the time: the collision part halves to {sig(dp / (2 * T), 4)} N, so N_ave = {sig(N_2T, 4)} N."),
           ("If the real force were a smooth half-sine hump instead of a flat rectangle", f"its peak would be π/2 times the average, {sig(N_ave * math.pi / 2, 4)} N, but the bounce would be identical. Our build simulates that hump and gets exactly v_after.")],
  measure=["High-speed video (1000+ frames per second): count frames of contact.",
           "Electrical method: put foil on the ball and the table and time how long the circuit is closed.",
           "Force plate: the width of the spike on its trace is T."],
  note=f"T = {sig(T * 1000)} ms is our example; real tennis-ball contacts on hard surfaces are a few milliseconds."),

 step("Solve for the average push",
  f"Move mg to the other side: N_ave = Δp/T + mg = {sig(dp, 4)} / {sig(T)} + {sig(W, 3)} = {sig(coll, 4)} + {sig(W, 3)} = [[{sig(N_ave, 4)} N|unknown]]. That is about [[{sig(times_weight, 3)} times the ball's weight|warn]], for a few milliseconds.",
  r"\hl{\unknown{N_\text{ave}} = \frac{m\left(\sqrt{2gh_f}+\sqrt{2gh_i}\right)}{T} + mg} = " + sig(N_ave, 4) + r"\ \text{N}",
  what_if=[("If the bounce were perfect (h_f = h_i)", f"N_ave = {sig(N_perfect, 4)} N."),
           ("If the ball stuck (h_f = 0)", f"N_ave = {sig(N_stick, 4)} N."),
           (f"If T were doubled to {sig(2 * T * 1000)} ms", f"N_ave = {sig(N_2T, 4)} N. Note the mg part does not halve, so it's slightly more than half of {sig(N_ave, 4)} N.")],
  measure=["Average a force-plate trace over the contact time.",
           "Compute it from video: heights give the speeds, frame count gives T.",
           "Rough cross-check: press the ball slowly onto a scale until it flattens as much as in a high-speed video of the bounce; the reading is of the same order as the peak force (the ball acts roughly like a spring)."],
  note="This is an average. The peak force during the hump is larger."),

 step("How much does gravity matter here?",
  f"The collision part is {sig(coll, 4)} N; gravity adds only {sig(W, 3)} N, which is [[{sig(err_no_g, 2)}%|warn]] of the total. So ignoring gravity during the bounce would make the answer {sig(err_no_g, 2)}% too low: usually acceptable for hard, quick bounces. It matters only when T is long, because then Δp/T is small.",
  r"\frac{mg}{N_\text{ave}} = " + sig(err_no_g, 2) + r"\%",
  what_if=[(f"If the contact were stretched to T = {sig(T_soft)} s (a deep cushion; same speeds kept just to isolate the effect of T)", f"N_ave = {sig(N_soft, 3)} N, and gravity is {sig(frac_soft, 2)}% of it. Ignoring it would be a serious error."),
           (f"If T were {sig(2 * T * 1000)} ms", f"gravity's share rises to {sig(W / N_2T * 100, 2)}%."),
           (f"If dropped from {sig(2 * hi)} m with the same bounce ratio and the same T", f"Δp grows by √2, so gravity's share drops to {sig(W / (dp * math.sqrt(2) / T + W) * 100, 2)}%.")],
  measure=["Compare force-plate area with and without subtracting mg·T.",
           "Weigh the ball (mg) and compare with the force-plate peak.",
           "Estimate T from the squash depth d and impact speed: roughly T ≈ πd/v for a spring-like ball."]),

 step("Independent check: the whole trip from rest to rest",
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
