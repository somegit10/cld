import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# MIT's own numbers
b1, t1, v0 = 2.0, 1.0, 3.0          # m/s^2, s, m/s


def solve(b1, t1, v0):
    """Return (b2, t2, x_meet, case) or None if no physical answer."""
    num = 2 * b1 * t1 * v0 - v0 ** 2
    if num <= 0:
        return None
    b2 = num / (b1 * t1 ** 2)
    t2 = v0 / b2
    if t2 >= t1:
        return b2, t2, v0 ** 2 / (2 * b2), "after"
    # otherwise the meeting happens while the car is still speeding up: then b2 = b1
    b2 = b1; t2 = v0 / b2
    return b2, t2, v0 ** 2 / (2 * b2), "during"


def car_x(t, b1=b1, t1=t1):
    return 0.5 * b1 * t * t if t <= t1 else 0.5 * b1 * t1 ** 2 + b1 * t1 * (t - t1)


def bike_x(t, v0, b2):
    tt = min(t, v0 / b2)                 # it stays put once stopped
    return v0 * tt - 0.5 * b2 * tt * tt


b2, t2, xm, case = solve(b1, t1, v0)
check(b2, 1.5, "MIT's answer b2 = 1.5 m/s^2"); check(t2, 2.0, "t2 = 2 s"); check(xm, 3.0, "meet at 3 m")
assert case == "after" and t2 >= t1
x_car_t1 = car_x(t1); v_car = b1 * t1
check(car_x(t2), xm, "car formula at t2 equals bike stopping point")
check(b1 * t1 * t2 - 0.5 * b1 * t1 ** 2, xm, "x1(t2) = b1 t1 t2 - b1 t1^2/2")

# Independent route: simulate both with tiny time steps, using only accelerations.
def simulate(b1, t1, v0, b2, tend, n=200000):
    dt = tend / n; xc = vc = 0.0; xb, vb = 0.0, v0
    for i in range(n):
        t = (i + 0.5) * dt
        ac = b1 if t < t1 else 0.0
        xc += vc * dt + 0.5 * ac * dt * dt; vc += ac * dt
        ab = -b2 if vb > 0 else 0.0
        step_dt = min(dt, vb / b2) if vb > 0 else 0.0
        xb += vb * step_dt + 0.5 * ab * step_dt ** 2; vb = max(vb + ab * dt, 0.0)
    return xc, vc, xb, vb
xc, vc, xb, vb = simulate(b1, t1, v0, b2, t2)
check(round(xc, 6), round(xm, 6), "simulated car position at t2")
check(round(xb, 6), round(xm, 6), "simulated bike position at t2")
check(round(vb, 9), 0.0, "simulated bike at rest at t2")
check(round(vc, 6), v_car, "simulated car speed after t1")
# The bike is ahead of the car the whole time before t2 (they meet only at t2).
gaps = [bike_x(k * t2 / 1000, v0, b2) - car_x(k * t2 / 1000) for k in range(1, 1000)]
assert min(gaps) > 0, "bike should be ahead before t2"
gap_t1 = bike_x(t1, v0, b2) - car_x(t1)

# What-ifs with different cyclist speeds
r35 = solve(b1, t1, 3.5); r4 = solve(b1, t1, 4.0); r1 = solve(b1, t1, 1.0); r25 = solve(b1, t1, 2.5)
assert r4 is None and r35[3] == "after" and r1[3] == "during"
for vv, r in [(3.5, r35), (1.0, r1), (2.5, r25)]:
    sc, _, sb, sv = simulate(b1, t1, vv, r[0], r[1])
    check(round(sc, 6), round(r[2], 6), f"v0={vv}: simulated car at meeting")
    check(round(sb, 6), round(r[2], 6), f"v0={vv}: simulated bike at meeting")
check(r1[0], b1, "slow cyclist case gives b2 = b1")
v_lo, v_hi = b1 * t1, 2 * b1 * t1     # range of v0 where the 'after t1' formula is valid

t1b = 1.2
rb = solve(b1, t1b, v0)
assert rb[3] == "after" and rb[0] > b2
sc, _, sb, _ = simulate(b1, t1b, v0, rb[0], rb[1])
check(round(sc, 6), round(rb[2], 6), "t1=1.2: simulated car at meeting"); check(round(sb, 6), round(rb[2], 6), "t1=1.2: simulated bike at meeting")
# With t1 = 1.2 s the car is identical up to t = 1 s and ahead afterwards (so it reaches points beyond x_car_t1 sooner).
for k in range(1, 400):
    tt = k * 0.01
    xa, xb = car_x(tt), car_x(tt, b1, t1b)
    assert (abs(xa - xb) < 1e-12) if tt <= t1 else (xb > xa)
# what-if numbers for single steps
b2_big = 3.0
t_stop_big = v0 / b2_big
x_stop_big = v0 ** 2 / (2 * b2_big)

steps = [
 step("One road, one origin, one clock",
  "Both the car and the cyclist move along the same straight road, so one [[x-axis]] is enough. Put [[x = 0|given]] at the traffic light, call the direction they travel [[positive|law]], and start the clock [[t = 0|given]] when the light turns green. With this choice both start at x = 0, which makes the algebra short.",
  r"x_1(0) = x_2(0) = \given{0}, \qquad \text{positive} = \text{direction of travel}",
  what_if=[("If we put x = 0 at the place where they finally meet",
            f"both would start at x = −{sig(xm)} m; every position shifts by {sig(xm)} m but the answer for b₂ stays {sig(b2)} m/s²."),
           ("If we started the clock 1 s before the light turned green",
            "every time would gain 1 s, the car would start moving at t = 1 s, and every formula would need (t − 1) in place of t. Same physics, messier algebra.")],
  measure=["Chalk mark at the stop line as the zero.",
           "Phone video with the light in view: the frame where it turns green is t = 0.",
           "Measuring wheel rolled along the road from the stop line."],
  note="Car = object 1, cyclist = object 2. Both are treated as points moving in one line."),

 step("Cyclist: speed drops by b₂ every second",
  f"The cyclist passes the light at [[v₀ = {sig(v0)} m/s|given]] and brakes with a steady deceleration [[b₂|unknown]]. 'Deceleration b₂' means the speed falls by b₂ each second, so v₂ = v₀ − b₂t. The bike stops when this hits zero: [[t₂ = v₀ / b₂|unknown]]. (With the answer we'll find, b₂ = {sig(b2)} m/s², that is {sig(v0)} ÷ {sig(b2)} = {sig(t2)} s.)",
  r"v_2(t) = \given{v_0} - \unknown{b_2}\,t, \qquad v_2(t_2)=0 \Rightarrow \hl{t_2 = \frac{v_0}{b_2}}",
  what_if=[(f"If the cyclist braked twice as hard (b₂ = {sig(b2_big)} m/s²)",
            f"it would stop after {sig(t_stop_big)} s instead of {sig(t2)} s."),
           ("If we wrote +b₂t by mistake",
            f"the formula would say the bike speeds up to {sig(v0 + b2 * t2)} m/s after {sig(t2)} s and never stops. Braking means the acceleration points against the motion: negative here.")],
  measure=["Bike computer (wheel magnet sensor) logging speed every second; the slope of the speed graph is −b₂.",
           "Phone accelerometer strapped to the handlebars.",
           "Time how long braking lasts and divide the starting speed by it."]),

 step("Cyclist: how far it goes before stopping",
  f"Distance is the [[area under the speed-time graph]]. While braking the graph is a straight line falling from v₀ to 0 over time t₂: a [[triangle]] with area ½·v₀·t₂. Using t₂ = v₀/b₂ that becomes [[v₀² / (2b₂)]]. The general position is x₂ = v₀t − ½b₂t².",
  r"x_2(t) = v_0 t - \tfrac12 b_2 t^2, \qquad \hl{x_2(t_2) = \frac{v_0^2}{2\,b_2}}",
  what_if=[(f"If v₀ were doubled to {sig(2 * v0)} m/s with the same b₂ = {sig(b2)} m/s²",
            f"the stopping distance would grow four times, from {sig(xm)} m to {sig((2 * v0) ** 2 / (2 * b2))} m, because speed appears squared."),
           (f"If b₂ were {sig(b2_big)} m/s²",
            f"the stopping distance would halve to {sig(x_stop_big)} m.")],
  measure=["Tape-measure from the stop line to where the bike stands still.",
           "Count bike wheel turns and multiply by the wheel's circumference.",
           "GPS track from a phone on the bike (rough at these short distances)."]),

 step("Car, phase 1: speeding up from rest",
  f"The car starts [[at rest|given]] and speeds up with [[b₁ = {sig(b1)} m/s²|given]] until [[t₁ = {sig(t1)} s|given]]. Its speed is b₁t; its distance is the triangle area ½b₁t². At t₁ it is moving at b₁t₁ = [[{sig(v_car)} m/s]] and has gone [[{sig(x_car_t1)} m]].",
  r"v_1 = b_1 t, \quad x_1 = \tfrac12 b_1 t^2 \quad (0\le t\le t_1) \qquad x_1(t_1) = " + sig(x_car_t1) + r"\ \text{m}",
  what_if=[("If the car accelerated for 2 s instead of 1 s",
            f"it would reach {sig(b1 * 2)} m/s and cover {sig(0.5 * b1 * 4)} m in that phase: twice the time, four times the distance."),
           (f"If b₁ were {sig(2 * b1)} m/s²",
            f"at t₁ the car would be at {sig(0.5 * 2 * b1 * t1 ** 2)} m and moving at {sig(2 * b1 * t1)} m/s: both doubled.")],
  measure=["Phone accelerometer on the dashboard reads b₁ directly.",
           "Speedometer reading at t₁ divided by t₁.",
           "Video of the car passing road marks: distance vs time should fit a parabola."]),

 step("Car, phase 2: cruising at constant speed",
  f"After t₁ there is [[no acceleration|given]], so the car keeps the {sig(v_car)} m/s it had. Its position is where it was at t₁, plus that speed times the extra time (t − t₁). Expanding gives [[x₁ = b₁t₁t − ½b₁t₁²]].",
  r"x_1(t) = \tfrac12 b_1 t_1^2 + b_1 t_1\,(t - t_1) = \hl{b_1 t_1\,t - \tfrac12 b_1 t_1^2} \quad (t \ge t_1)",
  what_if=[("If we forgot the ½b₁t₁² starting distance",
            f"we'd say the car is at {sig(b1 * t1 * (t2 - t1))} m at t = {sig(t2)} s instead of {sig(xm)} m: wrong by the {sig(x_car_t1)} m covered in phase 1."),
           ("If we used phase-1's formula ½b₁t² after t₁",
            f"at t = {sig(t2)} s we'd get {sig(0.5 * b1 * t2 ** 2)} m instead of {sig(xm)} m, because the car would wrongly keep speeding up.")],
  measure=["Cruise control plus speedometer confirms the speed is constant.",
           "Equal road-mark spacings passed in equal times on video.",
           "Odometer difference between two times."],
  note=f"We assume the meeting happens in this phase (t₂ ≥ t₁). We must check this at the end."),

 step("The meeting condition: same place when the bike stops",
  "The problem says the bike [[stops exactly where the car is at that moment]]. So at t = t₂: x₁(t₂) = x₂(t₂). Put in t₂ = v₀/b₂ and the stopping distance, multiply both sides by 2b₂ to clear fractions, and solve for b₂.",
  r"b_1t_1\frac{v_0}{b_2} - \tfrac12 b_1t_1^2 = \frac{v_0^2}{2b_2} \;\Rightarrow\; \unknown{b_2} = \frac{2b_1t_1v_0 - v_0^2}{b_1 t_1^2}",
  what_if=[("If the condition were only 'same place' without 'at that moment'",
            "almost any b₂ would work, because the car eventually drives past wherever the bike stops. The time condition is what pins down a single answer."),
           (f"If t₁ were {sig(t1b)} s (with v₀ = {sig(v0)} m/s)",
            f"b₂ = (2·{sig(b1)}·{sig(t1b)}·{sig(v0)} − {sig(v0 ** 2)}) ÷ ({sig(b1)}·{sig(t1b ** 2)}) = {sig(rb[0], 4)} m/s²: the cyclist must brake harder and stop sooner (t₂ = {sig(rb[1])} s, at {sig(rb[2])} m), because the car, accelerating longer, is going faster after t = {sig(t1)} s and so reaches every point beyond {sig(x_car_t1)} m sooner.")],
  measure=["Photograph the moment the bike stops: is the car's front bumper level with the bike?",
           "Two people with stopwatches, one stopping when the bike halts, one when the car passes that point; the times must match.",
           "Overhead drone video giving both positions at once."]),

 step("Put in the numbers",
  f"b₂ = (2·{sig(b1)}·{sig(t1)}·{sig(v0)} − {sig(v0)}²) ÷ ({sig(b1)}·{sig(t1)}²) = ({sig(2 * b1 * t1 * v0)} − {sig(v0 ** 2)}) ÷ {sig(b1 * t1 ** 2)} = [[{sig(b2)} m/s²|unknown]]. The bike stops at t₂ = {sig(v0)} ÷ {sig(b2)} = [[{sig(t2)} s]], and both are at [[x = {sig(xm)} m]]. Check: the bike travels {sig(v0)}²/(2·{sig(b2)}) = {sig(xm)} m; the car travels {sig(x_car_t1)} m + {sig(v_car)}·({sig(t2)}−{sig(t1)}) = {sig(xm)} m. ✓",
  r"\unknown{b_2} = " + sig(b2) + r"\ \text{m/s}^2, \quad t_2 = " + sig(t2) + r"\ \text{s}, \quad x = " + sig(xm) + r"\ \text{m}",
  what_if=[("Is our assumption t₂ ≥ t₁ true?",
            f"Yes: t₂ = {sig(t2)} s ≥ t₁ = {sig(t1)} s, so using the cruising formula was allowed."),
           ("Did they meet earlier by accident?",
            f"No. At t = {sig(t1)} s the bike is still {sig(gap_t1)} m ahead; the gap only closes to zero at t₂. At that instant the car is doing {sig(v_car)} m/s and passes the stopped bike."),
           (f"If the cyclist used b₂ = {sig(b2_big)} m/s² instead",
            f"it would stop at {sig(x_stop_big)} m at t = {sig(t_stop_big)} s, while the car is only at {sig(car_x(t_stop_big))} m: no meeting at the stop.")],
  measure=["Repeat the test with a bike computer and a dashcam, and compare the measured deceleration with 1.5 m/s².",
           "Mark the stop point and the car's position at the same video frame.",
           "Compute b₂ from a measured stopping distance: v₀²/(2·distance)."]),

 step("When does an answer exist?",
  f"The top of the fraction, v₀(2b₁t₁ − v₀), must be [[positive|warn]], so we need v₀ < 2b₁t₁ = {sig(v_hi)} m/s. Our assumption t₂ ≥ t₁ also needs v₀ ≥ b₁t₁ = {sig(v_lo)} m/s. So the formula is valid for [[{sig(v_lo)} ≤ v₀ < {sig(v_hi)} m/s|warn]]. For a slower cyclist the meeting happens while the car is still accelerating, and the answer changes to b₂ = b₁.",
  r"b_1t_1 \le v_0 < 2b_1t_1 \;\Longleftrightarrow\; " + sig(v_lo) + r"\le v_0 < " + sig(v_hi) + r"\ \text{m/s}",
  what_if=[("If v₀ = 3.5 m/s",
            f"b₂ = {sig(r35[0])} m/s², the bike stops at t₂ = {sig(r35[1])} s at x = {sig(r35[2])} m; still valid (t₂ ≥ {sig(t1)} s)."),
           ("If v₀ = 4 m/s",
            "the top of the fraction becomes 2·2·1·4 − 16 = 0, so b₂ = 0: the cyclist would never stop. No physical answer. Any faster and b₂ comes out negative (speeding up), also impossible."),
           ("If v₀ = 1 m/s",
            f"the cruising formula would give t₂ < t₁, breaking our assumption. Redoing it with the car still accelerating gives b₂ = b₁ = {sig(r1[0])} m/s², stopping at t₂ = {sig(r1[1])} s at x = {sig(r1[2])} m.")],
  measure=["Run the scenario at several cyclist speeds and record whether a stop-and-meet is possible.",
           "Plot v₀ against measured b₂ and compare with the curve v₀(2b₁t₁ − v₀)/(b₁t₁²).",
           "Use a radar gun to set v₀ precisely before each run."],
  note="MIT's solution assumes the meeting happens after t₁; the validity range and the slow-cyclist case are our additions, each checked by simulation in the build."),
]

exercise(
 "03-car-and-bike", 3, "Car and bike at the light", "1D kinematics, two objects",
 "PS.1.5 Worked Example: Pedestrian and Bike at Intersection",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-1-kinematics/ps-1-5-worked-example-pedestrian-and-bike-at-intersection/",
 "When a light turns green, a car starts from rest and speeds up with acceleration b₁ for a time t₁, then holds its speed. At that same moment a cyclist rolls past the light at speed v₀ in the same direction and brakes steadily, coming to a stop exactly beside the car. How hard did the cyclist brake (b₂)?",
 [("b₁", "car's acceleration", f"{sig(b1)} m/s²"), ("t₁", "how long the car accelerates", f"{sig(t1)} s"),
  ("v₀", "cyclist's speed at the light", f"{sig(v0)} m/s")],
 steps,
 r"b_2 = \frac{2b_1t_1v_0 - v_0^2}{b_1t_1^2} = " + sig(b2) + r"\ \text{m/s}^2,\quad t_2=" + sig(t2) + r"\ \text{s},\quad x=" + sig(xm) + r"\ \text{m}",
 f"This matches MIT's worked example exactly: with b₁ = {sig(b1)} m/s², t₁ = {sig(t1)} s and v₀ = {sig(v0)} m/s both arrive at b₂ = {sig(b2)} m/s². Our build also confirms it with a step-by-step simulation of both vehicles.",
)
