import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# Example numbers (ours, not MIT's: the original is symbolic)
v0, t1, c = 20.0, 2.0, 4.0            # m/s, s, m/s^3
x_t1 = v0 * t1                         # position when braking starts
v = lambda t: v0 if t <= t1 else v0 - c / 2 * (t - t1) ** 2
x = lambda t: v0 * t if t <= t1 else v0 * t - c / 6 * (t - t1) ** 3

# Independent route for checks: crude numeric integration of a(t)
def integrate(T, n=200000):
    dt = T / n; vv, xx = v0, 0.0
    for i in range(n):
        t = (i + 0.5) * dt
        a = 0 if t <= t1 else -c * (t - t1)
        xx += vv * dt + 0.5 * a * dt * dt; vv += a * dt
    return vv, xx
vn, xn = integrate(4.0)
check(round(vn, 6), round(v(4.0), 6), "v(4) numeric vs formula")
check(round(xn, 4), round(x(4.0), 4), "x(4) numeric vs formula")

t_stop = t1 + math.sqrt(2 * v0 / c)
x_stop = x(t_stop)
check(v(t_stop) + 1.0, 1.0, "car stopped: v(t_stop) = 0")
# doubled speed comparison for what-ifs
t_stop2 = t1 + math.sqrt(2 * 2 * v0 / c); x_stop2 = 2 * v0 * t_stop2 - c / 6 * (t_stop2 - t1) ** 3
brake_dist = x_stop - x_t1; brake_dist2 = x_stop2 - 2 * v0 * t1
check(brake_dist, (2 / 3) * v0 * math.sqrt(2 * v0 / c), "braking distance closed form")

steps = [
 step("Draw the road and pick a direction",
  "A car drives along a straight road. We call the road the [[x-axis]], put [[x = 0|given]] where the car is at the start, and call the direction it drives [[positive|law]]. Every number that follows depends on this choice, so we make it first and never change it.",
  r"\text{origin: } \given{x(0)=0} \qquad \text{positive direction} = \text{direction of travel}",
  what_if=[("If we pointed the axis backwards", f"every velocity and position flips sign: the start speed becomes {sig(-v0)} m/s and positions become negative. The car does exactly the same thing; only the labels change."),
           ("If we put x = 0 where braking starts", f"the car would start at x = {sig(-x_t1)} m instead of 0. All positions shift by {sig(x_t1)} m; all speeds stay the same.")],
  measure=["Paint marks on the road every metre and film the car passing them.",
           "Use a GPS logger and subtract its first reading.",
           "Use a laser rangefinder pointed along the road."]),

 step("Phase 1: no acceleration means the speed does not change",
  f"From t = 0 to [[t₁ = {sig(t1)} s|given]] the acceleration is [[zero|given]]. Acceleration is [[how fast the velocity changes]] each second. If it changes by 0 every second, after any number of seconds it has still changed by 0. So the velocity stays at [[v₀ = {sig(v0)} m/s|given]].",
  r"a = 0 \;\Rightarrow\; \hl{v(t) = v_0} = " + sig(v0) + r"\ \text{m/s} \quad (0\le t\le t_1)",
  what_if=[("If phase 1 had a = +1 m/s² instead of 0", f"the velocity would grow by 1 m/s every second, reaching {sig(v0 + 1 * t1)} m/s at t₁ instead of {sig(v0)} m/s."),
           (f"If v₀ were {sig(2 * v0)} m/s", f"the velocity in phase 1 would simply be {sig(2 * v0)} m/s the whole time. Zero acceleration keeps whatever speed you start with.")],
  measure=["Read the speedometer.", "Point a radar gun at the car.",
           "Time how long the car takes between two marks a known distance apart: speed = distance ÷ time."]),

 step("Phase 1: position grows by the same amount every second",
  f"At a steady {sig(v0)} m/s the car covers [[{sig(v0)} metres each second]]. After t seconds it has covered v₀ × t metres. When braking begins at t₁ = {sig(t1)} s, it is at [[x = {sig(x_t1)} m|unknown]].",
  r"\hl{x(t) = v_0\,t} \qquad x(t_1) = " + sig(v0) + r"\times" + sig(t1) + "=" + r"\unknown{" + sig(x_t1) + r"\ \text{m}}",
  what_if=[(f"If t₁ were {sig(t1 + 1)} s", f"the car would reach the braking point at {sig(v0 * (t1 + 1))} m: {sig(v0)} m further, one extra second of driving."),
           (f"If v₀ were doubled to {sig(2 * v0)} m/s", f"the braking point would be at {sig(2 * v0 * t1)} m: double the speed, double the distance in the same time.")],
  measure=["Read the odometer at t = 0 and at t₁ and subtract.", "Count road marks passed in a video.",
           "Find the area under a speed-time graph: a rectangle v₀ tall and t₁ wide."]),

 step("Phase 2: the brakes squeeze harder and harder",
  f"After t₁ the acceleration is [[a = −c(t − t₁)|given]]. At the instant braking starts, t − t₁ = 0, so a = 0. One second later it is [[−{sig(c)} m/s²]]; two seconds later [[−{sig(2 * c)} m/s²]]. The minus sign means it points [[backwards|warn]], against the motion, so it slows the car.",
  r"a(t) = -\given{c}\,(t-t_1), \qquad c=" + sig(c) + r"\ \text{m/s}^3",
  what_if=[(f"If c were {sig(2 * c)} instead of {sig(c)}", f"one second after braking starts the deceleration would be {sig(2 * c)} m/s² instead of {sig(c)} m/s², so the car slows twice as hard at every moment."),
           ("If the minus sign were missing", "the 'braking' would push the car forward and it would speed up. Always check that a points against the motion when something slows down.")],
  measure=["Use a phone's accelerometer (it reports m/s² directly).",
           "Read the speedometer every half second and divide each change in speed by 0.5 s.",
           "Hang a small pendulum from the mirror: the angle it tilts tells you the acceleration (a = g·tan angle)."],
  note="Units: c must be m/s³ so that c × (seconds) gives m/s²."),

 step("Phase 2 velocity: add up all the small changes",
  f"Velocity changes by (acceleration × time) in every tiny moment. Adding those changes from t₁ to t is the [[area under the acceleration graph]]. That area is a [[triangle]]: base (t − t₁), height c(t − t₁), so area ½·c·(t − t₁)². It is a loss, so we subtract it from the [[{sig(v0)} m/s we had at t₁|given]].",
  r"\hl{v(t) = v_0 - \tfrac{c}{2}(t-t_1)^2}",
  what_if=[("If we forgot to start from v₀", "we would get v = −(c/2)(t−t₁)², a car that is already moving backwards the instant braking begins. Checking the formula at t = t₁ catches this: it must give v₀."),
           (f"At t = 4 s with these numbers", f"v = {sig(v0)} − {sig(c / 2)}×({sig(4 - t1)})² = {sig(v(4.0))} m/s. With c halved to {sig(c / 2)} it would be {sig(v0 - c / 4 * (4 - t1) ** 2)} m/s.")],
  measure=["Speedometer readings at several times, compared with the formula.",
           "Doppler radar gun.", "Frame-by-frame video: distance moved between frames ÷ time between frames."],
  note="Check: at t = t₁ the formula gives v₀, matching the end of phase 1. No jump in speed, as it must be."),

 step("Phase 2 position: add up all the small distances",
  f"Distance in a tiny moment is (velocity × time). Adding those from t₁ on, and starting from where the car already was, [[{sig(x_t1)} m|given]], gives the position. The v₀ terms combine into v₀·t, and the slowing part becomes a [[cube]].",
  r"\hl{x(t) = v_0\,t - \tfrac{c}{6}(t-t_1)^3}",
  what_if=[("If we forgot the starting position", f"every position in phase 2 would be {sig(x_t1)} m too small. Check: at t = t₁ the formula must give {sig(x_t1)} m."),
           (f"At t = 4 s", f"x = {sig(v0)}×4 − ({sig(c)}/6)×({sig(4 - t1)})³ = {sig(x(4.0), 4)} m. Without braking it would be {sig(v0 * 4)} m, so braking has cost {sig(v0 * 4 - x(4.0), 3)} m so far.")],
  measure=["Tape-measure from the start mark to where the car is.", "GPS track.",
           "Area under the speed-time graph from 0 to t."],
  note="Check by going backwards: the rate of change of v₀t − (c/6)(t−t₁)³ is v₀ − (c/2)(t−t₁)², which is the velocity we found."),

 step("When does the car stop, and where?",
  f"The car stops when [[v = 0|unknown]]. Setting v₀ = (c/2)(t − t₁)² gives t − t₁ = √(2v₀/c) = [[{sig(t_stop - t1, 4)} s]] of braking. Stop time: t = [[{sig(t_stop, 4)} s|unknown]]. Putting that into x(t): it stops at [[{sig(x_stop, 4)} m|unknown]], having braked over {sig(brake_dist, 4)} m.",
  r"t_\text{stop}=t_1+\sqrt{\tfrac{2v_0}{c}} = " + sig(t_stop, 4) + r"\ \text{s}, \quad x_\text{stop}=" + sig(x_stop, 4) + r"\ \text{m}",
  what_if=[(f"If v₀ were doubled to {sig(2 * v0)} m/s", f"braking would last √2 times longer ({sig(t_stop2 - t1, 4)} s), and the braking distance would grow by a factor of 2√2 ≈ 2.83, from {sig(brake_dist, 4)} m to {sig(brake_dist2, 4)} m. Speed costs far more stopping distance than you might guess."),
           ("If c were 4 times bigger", f"braking time would halve to {sig(math.sqrt(2 * v0 / (4 * c)), 4)} s, and braking distance would halve to {sig((2 / 3) * v0 * math.sqrt(2 * v0 / (4 * c)), 4)} m."),
           ("If we used the formula after the stop", "it would say the car reverses. Real brakes don't push a car backwards: the formula only holds until the stop.")],
  measure=["Tape-measure from a chalk mark at the braking point to the stopped car (skid marks only appear if the wheels lock, which this smoothly growing braking does not describe).",
           "Video timestamp of the moment the wheels stop turning.", "Data logger reading wheel rotation."],
  note="The original MIT problem stops at x(t) and v(t); the stopping point is our extra step to make the numbers concrete."),
]

exercise(
 "01-braking-car", 1, "The braking car", "1D kinematics",
 "PS.1.3 Worked Example: Braking Car",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-1-kinematics/ps-1-3-worked-example-braking-car/",
 "A car passes x = 0 at speed v₀. It keeps that speed until time t₁, then brakes with an acceleration that grows steadily, a = −c(t − t₁). Find its velocity and position in both phases.",
 [("v₀", "starting speed", f"{sig(v0)} m/s (our example)"), ("t₁", "time braking starts", f"{sig(t1)} s"), ("c", "how quickly braking strengthens", f"{sig(c)} m/s³")],
 steps,
 r"v(t)=v_0-\tfrac{c}{2}(t-t_1)^2,\quad x(t)=v_0t-\tfrac{c}{6}(t-t_1)^3 \quad (t>t_1)",
 "MIT's video derives phase 1 as v = v₀, x = v₀t and sets up phase 2 from those starting values; our phase-2 formulas follow from integrating a = −c(t − t₁) and are checked against a numerical simulation in the build.",
)
