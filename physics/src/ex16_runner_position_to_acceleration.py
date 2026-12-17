import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# Example numbers (ours, not MIT's: the original is symbolic)
b = 1.5          # m/s^2
T = 3.0          # s, the stretch we look at
m_run = 70.0     # kg, runner's mass (our example, used only for the force)

def x(t, b=b): return b * t ** 2
def v(t, b=b): return 2 * b * t
def a(t, b=b): return 2 * b

# --- Independent route 1: numerical derivatives of the GIVEN x(t) ---
h = 1e-4
for tt in (0.5, 1.0, 2.0, 3.0):
    check((x(tt + h) - x(tt - h)) / (2 * h), v(tt), f"v({tt}) = numerical dx/dt", rel=1e-8)
    check((x(tt + h) - 2 * x(tt) + x(tt - h)) / h ** 2, a(tt), f"a({tt}) = numerical d2x/dt2", rel=1e-5)

# --- Independent route 2: start from rest at x = 0, integrate a = 2b numerically ---
def integrate(Tend, n=100000):
    dt = Tend / n; vv, xx = 0.0, 0.0
    for i in range(n):
        xx += vv * dt + 0.5 * a(0) * dt * dt; vv += a(0) * dt
    return vv, xx
vn, xn = integrate(T)
check(vn, v(T), "v(T): integrate a from rest vs 2bT", rel=1e-9)
check(xn, x(T), "x(T): integrate a from rest vs bT^2", rel=1e-9)

# Key numbers
xT, vT, aT = x(T), v(T), a(T)
check(xT, 13.5, "x(3 s)"); check(vT, 9.0, "v(3 s)"); check(aT, 3.0, "a")

# Odd-number pattern: distance in the n-th second = b(2n - 1)
d_sec = [x(n) - x(n - 1) for n in (1, 2, 3)]
for n, d in zip((1, 2, 3), d_sec):
    check(d, b * (2 * n - 1), f"distance in second {n}")
check(sum(d_sec), xT, "seconds' distances add to x(3)")

# Units: same motion with the clock in minutes
b_min = b * 60 ** 2                      # m/min^2
check(b_min * (T / 60) ** 2, xT, "x(3 s) with time in minutes")

# Step 3: average velocity over [t, t + dt] -> 2bt
t_s = 2.0
avg = lambda t, dt: (x(t + dt) - x(t)) / dt
avgs = [(dt, avg(t_s, dt)) for dt in (1.0, 0.1, 0.01, 0.001)]
for dt, av in avgs:
    check(av, b * (2 * t_s + dt), f"avg velocity formula dt={dt}", rel=1e-9)
avg_c = (x(t_s + 0.5) - x(t_s - 0.5)) / 1.0   # centred 1 s window
check(avg_c, v(t_s), "centred average = exact velocity for a parabola")

# Step 6: area under v from 0..T (trapezoid sum, exact for a straight line) and average speed
area = sum((v(i * T / 1000) + v((i + 1) * T / 1000)) / 2 * (T / 1000) for i in range(1000))
check(area, xT, "area under v-t graph = x(T)", rel=1e-9)
v_avg = xT / T
check(v_avg, vT / 2, "average speed = half final speed")
x_head = 2.0 * T + x(T)                   # starting at 2 m/s instead of rest
check(x_head, 19.5, "x(3) when starting at 2 m/s")

# Step 5: force
F_net = m_run * aT
check(F_net, 210.0, "net force for 70 kg")
g0 = 9.8
# what-if: x = b t^3 has a(t) = 6bt (numerical check at t = 1, 2)
for tt in (1.0, 2.0):
    xc = lambda t: b * t ** 3
    check((xc(tt + h) - 2 * xc(tt) + xc(tt - h)) / h ** 2, 6 * b * tt, f"a for bt^3 at {tt}", rel=1e-5)

# Step 8: model limits
t100 = math.sqrt(100 / b); v100 = v(t100)
check(x(t100), 100.0, "x(t100) = 100 m")
t10 = 10 / (2 * b); x10 = x(t10)
check(v(t10), 10.0, "reaches 10 m/s")
t100_b1 = math.sqrt(100 / 1.0)
check(t100_b1 / t100, math.sqrt(b / 1.0), "100 m time scales as 1/sqrt(b)")
t100_half = math.sqrt(100 / (b / 2))
check(t100_half / t100, math.sqrt(2), "halving b multiplies time by sqrt 2")
WR = 9.58  # s, men's 100 m world record (Bolt, 2009) - measured fact

W = [
 # Step 1: axis and model
 [why("Why does the runner start at x = 0?",
      "Because the formula gives x(0) = b × 0² = 0, which matches the problem placing the runner at the origin at t = 0.",
      "The two match because whoever set the problem put the zero of the x-axis exactly at the runner's starting line.",
      "They were free to put it there because a position is only a distance measured from a reference point that someone chooses.",
      "A reference point has to be chosen because the track has no zero mark supplied by nature; painted lines are ones we add.",
      "Any choice is allowed because moving the zero shifts every position by the same amount, which leaves every distance run, and so every speed, unchanged.",
      root="def-coordinates"),
  why("Why is x = bt² only a model of a real runner, not an exact description?",
      "Because it makes the speed grow at the same rate forever (we will find v = 2bt), while a real sprinter's speed levels off after several seconds.",
      "The speed levels off because the net forward force on the runner shrinks towards zero as the speed rises, and by Newton's second law the velocity stops changing when the net force is zero.",
      "The net forward force shrinks because, as the speed rises, each push from the track gets weaker and briefer, while the backward pulls (the braking as each foot lands, and air drag, which grows roughly as the speed squared) do not shrink.",
      "Each push gets briefer because the foot stays put on the track while the body sweeps over it, through a roughly fixed distance; the faster the body moves, the sooner it has passed (sprint studies measure contacts of only about a tenth of a second at top speed).",
      "A briefer, faster contact gives a weaker push because muscles need time to build up force, and they pull less hard the faster they have to shorten; both are measured properties of muscle, not something derived from deeper physics.",
      root="measurement")],
 # Step 2: units of b, x at 3 s
 [why("Why must b be measured in m/s²?",
      "Because b × (a time squared, in s²) must come out in metres; so (units of b) × s² = m, and dividing by s² gives m/s².",
      "It must come out in metres because the equation sets b·t² equal to x, and x is a position, measured in metres.",
      "Both sides must have the same units because an equation says two quantities are equal, and quantities of different kinds (a length and a time, say) can never be equal.",
      "They can never be equal because a unit is part of what a quantity is: '3 m' means 3 times the metre, and no number of metres is a number of seconds.",
      "No number of metres is a number of seconds because the number attached to a quantity depends on the unit: switching from metres to centimetres turns 3 m into 300 cm but leaves 3 s as 3 s, so an 'equality' between a length and a time would hold in one choice of units and fail in another, and could not describe anything real.",
      root="math"),
  why(f"Why is the runner {sig(xT)} m along at t = {sig(T)} s, not {sig(b * T)} m?",
      f"Because the formula multiplies b by t², not by t: {sig(b)} × {sig(T)}² = {sig(b)} × {sig(T * T)} = {sig(xT)} m. (b × t = {sig(b * T)} would have units m/s² × s = m/s, a speed, not a position.)",
      f"Squaring, rather than multiplying by t, describes a runner who covers more ground in each second than in the second before: here {sig(d_sec[0])}, {sig(d_sec[1])} and {sig(d_sec[2])} m in seconds 1, 2 and 3, adding to {sig(xT)} m.",
      "Each second covers more than the last because the distance in the n-th second is b·n² − b·(n − 1)² = b(2n − 1), which grows by 2b from one second to the next.",
      "That difference is b(2n − 1) because (n − 1)² = n² − 2n + 1, so subtracting it from n² leaves 2n − 1.",
      "(n − 1)² = n² − 2n + 1 because multiplying (n − 1) by (n − 1) means multiplying each part of one bracket by each part of the other (the distributive law): n·n − n·1 − 1·n + 1·1.",
      root="math")],
 # Step 3: velocity as a limit
 [why("Why does the average velocity from t to t + Δt come out as b(2t + Δt)?",
      "Because average velocity = change in position ÷ time taken, the change in position is b(2tΔt + Δt²), and dividing each term by Δt gives b(2t + Δt).",
      "The change in position is b(2tΔt + Δt²) because b(t + Δt)² = b(t² + 2tΔt + Δt²), and subtracting the starting position bt² removes the bt² term.",
      "(t + Δt)² = t² + 2tΔt + Δt² because multiplying (t + Δt) by (t + Δt) means multiplying each part of one bracket by each part of the other and adding: t·t + t·Δt + Δt·t + Δt·Δt.",
      "Each part multiplies each part because of the distributive law: a × (c + d) = a × c + a × d.",
      "The distributive law holds because a rows of (c + d) dots are the same dots as a rows of c dots placed next to a rows of d dots.",
      root="math"),
  why("Why is the velocity at the instant t the value 2bt that these averages approach?",
      f"Because the averages b(2t + Δt) differ from 2bt only by b × Δt, and that gap can be made as small as we like: at t = {sig(t_s)} s, Δt = 0.1 s gives {sig(avgs[1][1], 4)} m/s, 0.01 s gives {sig(avgs[2][1], 5)} m/s, 0.001 s gives {sig(avgs[3][1], 6)} m/s.",
      "The gap can be made as small as we like because it is proportional to Δt: shrink Δt ten times and the gap shrinks ten times, with no floor below which it cannot go.",
      "Getting as close as we like is enough, even though no average ever equals 2bt exactly, because the velocity at an instant is defined as the value the averages approach as Δt shrinks (the limit, written dx/dt), not as any one average.",
      "It is defined by this approach, rather than by simply setting Δt = 0, because at Δt = 0 the runner moves 0 m in 0 s, and change in position ÷ time would be 0 ÷ 0.",
      "0 ÷ 0 has no value because every number times 0 gives 0, so no single number is singled out as the answer.",
      root="math")],
 # Step 4: v = 2bt
 [why("Why does differentiating bt² give 2bt, with a factor 2?",
      "Because the rate of change of t² at time t is 2t, and multiplying by the fixed number b multiplies that rate by b too.",
      "The rate of change of t² is 2t because when t grows by a tiny Δt, t² grows by 2t·Δt plus a far smaller Δt², and dividing by Δt leaves 2t once Δt shrinks to zero.",
      "t² grows by about 2t·Δt because a t-by-t square, widened by Δt, gains two strips of area t × Δt (plus a tiny Δt-by-Δt corner).",
      "There are two strips, not one, because the square grows along its width and its height at the same time.",
      "Both grow at once because the area of a square is side × side, and both factors are the same t that is increasing.",
      root="math"),
  why("Why is the runner at rest at t = 0, even though it then speeds away?",
      f"Because v(0) = 2b × 0 = 0, while the acceleration at that same instant is 2b = {sig(aT)} m/s², not zero.",
      "Zero velocity together with a non-zero acceleration is no contradiction because velocity says how fast the position is changing at that instant, while acceleration says how fast the velocity is changing: the velocity is passing through zero on its way up (just after the start it is 2b·Δt).",
      "The velocity is exactly zero at t = 0 because in a short time Δt after the start the runner moves only bΔt², so the average velocity bΔt² ÷ Δt = bΔt shrinks to zero with Δt (on the x–t graph: the flat bottom of the parabola).",
      "bΔt² is so small because squaring a small number makes it much smaller still: 0.1² = 0.01, and 0.01² = 0.0001.",
      "Squaring shrinks numbers below 1 because multiplying by a number less than 1 keeps only a fraction of what you had.",
      root="math")],
 # Step 5: a = 2b
 [why(f"Why is the acceleration 2b = {sig(aT)} m/s², and not b?",
      f"Because acceleration is how much the velocity changes per second, and v = 2bt changes by 2b = {sig(aT)} m/s every second.",
      "It changes by exactly 2b each second because v(t + 1 s) − v(t) = 2b(t + 1) − 2bt = 2b, whatever t is.",
      "The t's cancel because v is a straight-line function of t: equal steps in t always give equal steps in v.",
      "It is a straight line because it is a fixed number (2b) times t, and t itself grows steadily.",
      "The fixed number is 2b rather than b because of the 2 that came from the rate of change of t² (step 4); guessing a = b is a common slip.",
      root="math"),
  why(f"Why must the track push the runner forward with about {sig(F_net)} N on average?",
      f"Because Newton's second law says net force = mass × acceleration, so a fixed {sig(aT)} m/s² needs a fixed net forward force: {sig(m_run)} kg × {sig(aT)} m/s² = {sig(F_net)} N (our example runner).",
      "The track has to supply it because the only horizontal forces on the runner are the track's push on the feet (forward) and air drag (backward); so the track's average forward push is the net force plus the drag, which is small at these speeds.",
      "The track pushes forward at all because of Newton's third law: the foot pushes backward on the track, so the track pushes the foot equally hard forward.",
      "The foot can push backward along the track without skidding because of static friction (grip): while the sole does not slide, the track supplies whatever force along its surface is needed, up to a limit.",
      "Grip exists because, where shoe and track touch, their atoms push and pull on each other electrically.",
      root="contact-em")],
 # Step 6: going backwards
 [why("Why does starting from rest with acceleration 2b give back x = bt²?",
      "Because the distance from rest is the area under the v–t graph, and with v = 2bt that area is a triangle with base t and height 2bt: ½ × t × 2bt = bt².",
      "Distance equals the area under the v–t graph because in each tiny time dt the runner moves v × dt, which is the area of a thin strip of height v and width dt.",
      "The strips' areas add up to the total area, and their distances add up to the total distance, so the two totals are equal.",
      "Making the strips thinner removes the error from v changing during a strip, because over a shorter time v changes less.",
      "In the limit of infinitely thin strips the sum is exact; adding up tiny changes (integrating) undoes taking rates of change (differentiating).",
      root="math-calculus"),
  why(f"Why is the average speed over the first {sig(T)} s ({sig(v_avg)} m/s) exactly half the final speed ({sig(vT)} m/s)?",
      f"Because average speed = distance ÷ time = {sig(xT)} m ÷ {sig(T)} s = {sig(v_avg)} m/s, which is ½ × {sig(vT)} m/s.",
      f"It is half because the speed rises in a straight line from 0 to {sig(vT)} m/s, and the average of a straight-line rise is the midpoint of its start and end values.",
      f"The midpoint is the average because each moment a certain time before the halfway time, {sig(T / 2)} s (speed below {sig(v_avg)} m/s by some amount), pairs with the moment the same time after it, with speed above {sig(v_avg)} m/s by the same amount.",
      "Those pairs balance exactly because a straight line rises by equal amounts in equal times.",
      "The speed graph is a straight line here because the acceleration, the rate at which the speed changes, is constant; with a changing acceleration the graph would curve and the average would not be the midpoint.",
      root="def-acceleration")],
 # Step 7: graphs
 [why("Why does the x–t curve get steeper and steeper?",
      "Because the steepness of the x–t curve at a moment is (rise in x) ÷ (run in t) over a tiny stretch around it, which is exactly the runner's velocity then, and the velocity keeps growing.",
      f"The velocity keeps growing because the acceleration is positive: {sig(aT)} m/s is added to it every second ({sig(v(0))}, {sig(v(1))}, {sig(v(2))}, {sig(v(3))} m/s at 0, 1, 2, 3 s).",
      "The acceleration is positive because a = 2b and the problem says b is positive.",
      "a = 2b because acceleration is the rate of change of velocity, and v = 2bt rises by 2b(t + 1) − 2bt = 2b in every second, whatever t is.",
      "v = 2bt because the rate of change of bt² is 2bt: in a tiny Δt, bt² grows by about 2bt·Δt (step 4).",
      root="math"),
  why(f"Why is the a–t graph a flat line at 2b = {sig(aT)} m/s², while the v–t graph is a sloping line from 0?",
      "Because the a–t graph plots, at each moment, the slope of the v–t graph, and v = 2bt is a straight line starting at v(0) = 0 whose slope is 2b everywhere.",
      "The a–t graph plots the slope of the v–t graph because acceleration is the rate of change of velocity, and on a v–t graph that rate is (rise in v) ÷ (run in t).",
      "The slope of v = 2bt is 2b everywhere because moving 1 s later always adds 2b(t + 1) − 2bt = 2b to v: the t's cancel.",
      "The t's cancel because v is a fixed number (2b) times t, so each extra second adds the same 2b × 1 s whatever t already is.",
      "v is a fixed number times t because the rate of change of bt² is 2bt: the rate of change of t² is 2t, and the constant b just scales it (step 4).",
      root="math")],
 # Step 8: limits of the model
 [why(f"Why does the model predict a 100 m time of {sig(t100, 3)} s, faster than the {WR} s world record?",
      f"Because setting bt² = 100 m gives t = √(100 m ÷ b) = {sig(t100, 3)} s, while the men's world record, run by Usain Bolt in 2009, is {WR} s.",
      f"The model is too fast because it lets the speed keep growing: by {sig(t100, 3)} s it says v = 2bt = {sig(v100, 3)} m/s.",
      f"No human runs that fast: the highest speeds measured in elite 100 m races are a little over 12 m/s (about 44 km/h, Bolt's peak in 2009), about half the model's {sig(v100, 3)} m/s.",
      "Human top speed is limited because, at high speed, each foot is on the ground for only about a tenth of a second, too short for the legs to push much harder than is needed to replace what each landing and air drag take away (sprint studies).",
      "Why the limit is about 12 m/s rather than 8 or 20 depends on muscle and tendon properties that we measure rather than derive from physics.",
      root="measurement"),
  why("Why does halving b make the 100 m time √2 times longer, not 2 times?",
      f"Because the time is t = √(100 m ÷ b): halving b doubles 100 m ÷ b, and the square root turns that ×2 into ×√2 ({sig(t100, 3)} s → {sig(t100_half, 3)} s).",
      "The square root appears because distance grows as t²: covering the same 100 m with half the b needs t² twice as big, and since (√2 × t)² = 2 × t², that means t only √2 times bigger.",
      "Distance grows as t² because distance = average speed × time, and the average speed itself grows in proportion to t.",
      "The average speed grows in proportion to t because it is half the speed reached (step 6), and the speed reached, 2bt, is proportional to t.",
      "The speed reached is proportional to t because the acceleration is constant, adding the same 2b to the velocity in every second.",
      root="def-acceleration")],
]
_W = iter(W)
def step_w(*a_, **k):
    return step(*a_, whys=next(_W), **k)

steps = [
 step_w("Set up the track: the start line is x = 0",
  "A sprinter runs along a straight track, which we call the [[x-axis]]. Zero is at the [[start line|given]] and [[positive|law]] is the direction of running. The problem says the position is [[x(t) = bt²|given]], with b a positive constant. We will get the runner's velocity and acceleration from this one formula.",
  r"\given{x(t) = b\,t^2}, \qquad \given{x(0) = 0}, \qquad b > 0",
  what_if=[("If we pointed the axis backwards", f"the formula would become x = −bt², the velocity −2bt and the acceleration −2b = {sig(-aT)} m/s². The runner does exactly the same thing; only the signs of the labels change."),
           ("If we put x = 0 two metres behind the start line", f"positions would become x = 2 + bt² (at {sig(T)} s: {sig(2 + xT)} m instead of {sig(xT)} m), but the velocity and acceleration would not change at all.")],
  measure=["Freeze a side-on video frame at a chosen moment, note where the runner's foot is against marks on the track, and measure that spot from the start line with a tape.",
           "Cones every 5 m along the track, filmed from the side: the frame number at which the runner passes each cone gives the time at which x = 5 m, 10 m, 15 m.",
           "A laser distance meter behind the runner (as used in sprint research): it times reflected light pulses and converts the time into distance."],
  note="x = bt² is a model of the first few seconds of a sprint start; step 8 shows where it stops being realistic."),

 step_w("What units does b have?",
  f"b·t² must be a [[distance|law]], in metres. t² is in s², so b must be in [[m/s²|unknown]]. With our example [[b = {sig(b)} m/s²|given]], after {sig(T)} s the runner is at x = {sig(b)} × {sig(T)}² = [[{sig(xT)} m]].",
  r"[b] = \frac{[x]}{[t^2]} = \unknown{\text{m/s}^2}, \qquad x(" + sig(T) + r"\,\text{s}) = " + sig(b) + r"\times" + sig(T) + r"^2 = " + sig(xT) + r"\ \text{m}",
  what_if=[("If we measured time in minutes", f"b would be {sig(b_min, 4)} m/min² and t = {sig(T / 60)} min, giving the same {sig(xT)} m. The number changes; the motion does not."),
           (f"If b were {sig(2 * b)} m/s²", f"every position doubles: {sig(x(T, 2 * b))} m at {sig(T)} s."),
           ("If someone wrote b in m/s", "b·t² would come out in m·s, which is not a length: the units warn you the formula is wrong before any numbers are checked.")],
  measure=["Video the start and read x at several times; plot x against t²: it is a straight line whose slope is b.",
           "Timing gates at 5 m and 10 m, with the clock started by the start signal: each gives a time t for a known distance d, and b = d ÷ t² (both values should agree if the model fits).",
           "A stopwatch started with the gun and stopped as the runner passes a cone a known distance away: b = distance ÷ time²."]),

 step_w("Velocity: shrink the time interval",
  f"Velocity is how fast x changes. First take the [[average velocity|law]] from t to t + Δt: (b(t + Δt)² − bt²) ÷ Δt = [[b(2t + Δt)]]. At t = {sig(t_s)} s: Δt = 1 s gives {sig(avgs[0][1], 3)} m/s, 0.1 s gives {sig(avgs[1][1], 4)} m/s, 0.01 s gives {sig(avgs[2][1], 5)} m/s. As Δt shrinks, the leftover bΔt vanishes and the average settles on [[2bt|unknown]].",
  r"\frac{x(t+\Delta t)-x(t)}{\Delta t} = b\,(2t+\Delta t)\;\xrightarrow{\;\Delta t\to 0\;}\;\unknown{2bt}",
  what_if=[("If we stopped at Δt = 1 s", f"we would report {sig(avgs[0][1], 3)} m/s at t = {sig(t_s)} s instead of {sig(v(t_s))} m/s: {sig(100 * (avgs[0][1] / v(t_s) - 1), 2)}% too high, because the runner speeds up during that second."),
           ("If we centred the interval on t (from t − ½ s to t + ½ s)", f"the average is exactly {sig(avg_c)} m/s for any interval length: for a parabola the speeding up before and after t cancels."),
           ("If b were twice as big", f"every average doubles, so the limit at t = {sig(t_s)} s would be {sig(v(t_s, 2 * b))} m/s.")],
  measure=["Two photogates a short distance apart: each starts or stops a timer when the runner breaks its light beam, and average speed = gap ÷ time between the two triggers.",
           "Slow-motion video (240 frames per second): distance moved between frames ÷ (1/240 s).",
           "The laser distance meter's record of distance against time: take differences over shorter and shorter time spans."],
  note="A measured 'speed' is always an average over some short time; it equals the instantaneous velocity only when that time is short enough that the speed barely changes."),

 step_w("Velocity: v(t) = 2bt",
  f"So the velocity is [[v(t) = 2bt|unknown]]. It starts at [[0]] (the runner leaves the blocks from rest) and grows in proportion to time. At {sig(T)} s it is 2 × {sig(b)} × {sig(T)} = [[{sig(vT)} m/s]] (about {sig(vT * 3.6)} km/h).",
  r"\unknown{v(t) = \frac{dx}{dt} = 2bt}, \qquad v(" + sig(T) + r"\,\text{s}) = " + sig(vT) + r"\ \text{m/s}",
  what_if=[(f"At t = {sig(T / 2)} s", f"v = {sig(v(T / 2))} m/s: half the time, half the speed, because v is proportional to t."),
           (f"If b were {sig(2 * b)} m/s²", f"the speed at {sig(T)} s would be {sig(v(T, 2 * b))} m/s instead of {sig(vT)} m/s."),
           ("If we forgot the 2 and wrote v = bt", f"we would say {sig(b * T)} m/s at {sig(T)} s, but then the average speed would be {sig(b * T / 2)} m/s and the runner would cover only {sig(b * T * T / 2)} m, not the {sig(xT)} m the formula gives.")],
  measure=["A radar gun aimed along the track: it reads the Doppler shift of the reflected microwaves, which is proportional to the runner's speed along the beam.",
           "Differentiate the laser distance record: distance change ÷ time change over short spans.",
           "A GPS watch reports speed from position changes, but it is too coarse for the first few seconds; use it only as a rough check."]),

 step_w("Acceleration: differentiate again",
  f"Acceleration is how fast v changes. v = 2bt rises by the same [[2b|unknown]] every second, so [[a = 2b = {sig(aT)} m/s²|unknown]], the same at every moment. Note it is [[2b, not b|warn]]. A steady acceleration needs a steady net forward force, supplied by the track: {sig(F_net)} N for a {sig(m_run)} kg runner.",
  r"\unknown{a(t) = \frac{dv}{dt} = 2b} = " + sig(aT) + r"\ \text{m/s}^2, \qquad \law{F_\text{net} = ma} = " + sig(F_net) + r"\ \text{N}",
  what_if=[(f"If b were {sig(2 * b)} m/s²", f"a would be {sig(a(0, 2 * b))} m/s², and the net force for the same runner {sig(m_run * a(0, 2 * b))} N."),
           ("If the position were x = bt³ instead", f"the acceleration would be 6bt, no longer constant: {sig(6 * b * 1)} m/s² at 1 s and {sig(6 * b * 2)} m/s² at 2 s."),
           ("If the runner were 90 kg", f"the same {sig(aT)} m/s² would need {sig(90 * aT)} N of net force instead of {sig(F_net)} N.")],
  measure=["The slope of the radar speed-against-time record: change in speed ÷ change in time.",
           f"A phone accelerometer strapped to the lower back with one axis pointing forward and level: that axis reads the forward acceleration (an accelerometer reads the non-gravity force per kilogram, and gravity has no forward part when the axis is level). Each stride makes it spiky, so average over a few strides; and if the phone tips by 10°, gravity leaks in as about {sig(g0 * math.sin(math.radians(10)), 2)} m/s², so keep it level.",
           "Force plates in the starting blocks or under the track read the horizontal force from the feet; dividing by the runner's mass gives the acceleration while the foot is down (ignoring the small air drag)."],
  note=f"The track's push actually comes in pulses, one per foot contact; '{sig(F_net)} N' is the average over strides. Air drag, small at these speeds, is ignored."),

 step_w("Check by going backwards",
  f"Start from rest at x = 0 with constant a = 2b. The speed grows as v = 2bt, and the distance is the [[area under the v–t line|law]]: a triangle, ½ × t × 2bt = [[bt²]]. We get back exactly the position we started from. Over the first {sig(T)} s the average speed is {sig(xT)} m ÷ {sig(T)} s = [[{sig(v_avg)} m/s]], half the final {sig(vT)} m/s.",
  r"x(t) = \int_0^t 2b\,t'\,dt' = \hl{b\,t^2}, \qquad \bar v = \frac{x(" + sig(T) + r"\,\text{s})}{" + sig(T) + r"\,\text{s}} = " + sig(v_avg) + r"\ \text{m/s} = \tfrac12 v(" + sig(T) + r"\,\text{s})",
  what_if=[("If the runner had a flying start at 2 m/s", f"the area gains a 2 m/s × {sig(T)} s rectangle: x({sig(T)} s) = {sig(x_head)} m instead of {sig(xT)} m, so x = bt² would no longer fit."),
           ("If the acceleration were halved", f"the triangle's height halves, so the distance after {sig(T)} s halves to {sig(x(T, b / 2))} m."),
           ("If we forgot that the runner starts at x = 0", "adding the area to a wrong starting point shifts every position by the same mistake; checking t = 0 (must give 0) catches it.")],
  measure=["Compare video positions at each second with the area under the radar speed record.",
           "A timing gate at a cone a known distance away, with the clock started by the start signal: average speed = distance ÷ time; compare it with half the radar speed as the runner passes the cone.",
           "A tape measure to where the runner is at the end of the stretch, against the computed area."],
  note="The build checks this numerically too: stepping a = 2b forward from rest in many tiny steps lands on bt² and 2bt."),

 step_w("Draw the three graphs",
  f"[[x–t|unknown]]: an upward parabola, flat at t = 0 and steeper each second ({sig(xT)} m at {sig(T)} s). [[v–t|unknown]]: a straight line from 0 with slope 2b, reaching {sig(vT)} m/s. [[a–t|unknown]]: a flat line at {sig(aT)} m/s². Each graph's [[slope|law]] is the next graph's height; each graph's [[area|law]] is the previous graph's change.",
  r"x = bt^2 \;\xrightarrow{\;d/dt\;}\; v = 2bt \;\xrightarrow{\;d/dt\;}\; a = 2b",
  what_if=[(f"If b were {sig(2 * b)} m/s²", "all three graphs are stretched vertically by 2: the parabola is steeper, the line rises twice as fast, the flat line sits twice as high."),
           ("If b were negative", "the parabola would open downward, v would be negative and growing in size, and a would be a flat line below zero: a runner speeding up in the −x direction."),
           (f"Reading the x–t graph at t = {sig(T)} s", f"its slope there (the tangent line's rise ÷ run) is {sig(vT)} m/s, exactly the height of the v–t graph at {sig(T)} s.")],
  measure=[f"An ultrasonic motion sensor (as used in school labs) behind the start line: it reads the echo time of sound pulses and converts it to distance; its software then differentiates that record to plot v and a. Its range is only about 6 m, so it covers just the first {sig(math.sqrt(6 / b), 2)} s here.",
           "A phone app such as phyphox, using the phone's accelerometer ('acceleration without g', phone strapped with one axis pointing forward): plots the forward acceleration against time.",
           "Spreadsheet: enter video positions against time, then plot them, their differences ÷ Δt, and the differences of those."]),

 step_w("Where the model breaks",
  f"Taken literally, x = bt² reaches 100 m at t = √(100 ÷ b) = [[{sig(t100, 3)} s|warn]], faster than the {WR} s world record, at a speed of {sig(v100, 3)} m/s. The fastest sprinters top out a little above 12 m/s. So the model is a description of the [[first few seconds|law]] only: here it reaches 10 m/s at {sig(t10, 3)} s, after {sig(x10, 3)} m.",
  r"t_{100} = \sqrt{\frac{100\ \text{m}}{b}} = " + sig(t100, 3) + r"\ \text{s}, \qquad v(t_{100}) = " + sig(v100, 3) + r"\ \text{m/s}\ (\text{unrealistic})",
  what_if=[("If b were 1.0 m/s²", f"the model's 100 m time would be {sig(t100_b1, 3)} s: slower, but the speed at the line would still be {sig(v(t100_b1, 1.0), 3)} m/s, far above any human."),
           ("If b were halved", f"the 100 m time grows by √2, from {sig(t100, 3)} s to {sig(t100_half, 3)} s, not by 2."),
           ("If we only used the model up to 10 m/s", f"it covers {sig(x10, 3)} m in {sig(t10, 3)} s; after that a better model holds the speed roughly constant.")],
  measure=["Fully automatic race timing: the clock starts with the gun's signal and stops when a finish-line camera sees the torso cross.",
           "Split times every 10 m from laser or video studies of races: they show speed rising quickly, then levelling off.",
           "A radar gun record over a whole 100 m: the speed curve flattens after a few seconds, unlike the straight line v = 2bt."],
  note="Real sprinters accelerate hardest out of the blocks and less with every stride; a constant acceleration is a simple average description of the start."),
]

exercise(
 "16-runner-acceleration-from-position", 16, "A sprinter's start: from position to acceleration", "1D kinematics (derivatives)",
 "2.3 Worked Example: Acceleration from Position",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-1-kinematics/2-3-worked-example-acceleration-from-position/",
 "A runner leaves the origin at t = 0 and moves along the x-axis with position x(t) = bt², where b is a positive constant. What units does b have? Find the runner's velocity and acceleration as functions of time, and sketch x, v and a against time.",
 [("b", "constant in x = bt²", f"{sig(b)} m/s² (our example)"),
  ("t", "time window we look at", f"0 to {sig(T)} s (our example)"),
  ("m", "runner's mass, only for the force", f"{sig(m_run)} kg (our example)")],
 steps,
 r"[b]=\text{m/s}^2,\quad v(t)=2bt,\quad a(t)=2b\ \text{(constant)}",
 "MIT's video gets the same results: b is in metres per second squared, v = 2bt and a = 2b, constant in time, with x a parabola, v a straight line and a a flat line. Our numbers, the limit table, the force and the model's limits are our own additions, each checked in the build by a separate route.",
 course="8.01", verified="official",
)
