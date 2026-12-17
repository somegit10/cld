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

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
t_eq = v0 / (b1 + b2)                       # moment the two speeds are equal (gap is largest)
assert t_eq < t1
gap_max = bike_x(t_eq, v0, b2) - car_x(t_eq)
num, den = 2 * b1 * t1 * v0 - v0 ** 2, b1 * t1 ** 2
check(num / den, b2, "numerator / denominator")
W = [
 [why("Why is one x-axis enough?",
      "Both vehicles stay on the same straight road and move along it.",
      "A place on a straight line is fixed by one number: how far along it is from a chosen zero.",
      "So each vehicle's position at any moment is just one number, x.",
      "Their sideways positions (which lane) never change, so they add nothing to the problem.",
      "'Beside each other' then simply means 'the same x'.",
      "How many numbers a position needs is set by how many directions the motion can go in; the zero and the positive direction are labels we choose.",
      root="def-coordinates"),
  why("Why can't moving the origin, or restarting the clock, change b₂?",
      "b₂ is how fast the cyclist's speed drops each second.",
      "Speed is change of position per second, so it uses only differences of positions and differences of times.",
      "Moving the origin adds the same number to every position, and that number cancels in every difference.",
      "Starting the clock earlier adds the same number to every clock reading, which also cancels in every time difference.",
      "So every speed and every change of speed, b₂ included, is unchanged.",
      "Where zero sits, on the road or on the clock, is a label we choose, not part of the physics.",
      root="def-coordinates"),
  why("Why may we treat the car and the cyclist as points?",
      "We only need where each one is along the road, not its shape.",
      "Driving straight, the body of a car or a bike moves forward as one piece: every part of the frame moves forward by the same amount (spinning wheels and pedals aside).",
      "When the whole body moves forward together, tracking one point (say the front) tells us where all of it is.",
      "Their lengths would only change 'beside' by a fixed offset, such as front bumper versus front wheel.",
      "Ignoring that fixed offset is a simplifying choice the problem makes.",
      root="model")],
 [why("Why is the cyclist's speed v₀ − b₂t?",
      "Each second the speed drops by the same amount, b₂.",
      "After t seconds it has dropped t times that, b₂t.",
      "This holds for fractions of a second too, because a steady change is spread evenly over time.",
      "So the speed is the starting v₀ minus b₂t.",
      "'Deceleration b₂' means exactly this: an acceleration of −b₂, a steady change of velocity of −b₂ every second, and acceleration is defined as change of velocity per second.",
      root="def-acceleration"),
  why("Why does braking need a minus sign?",
      f"We chose the direction of travel as positive, so the cyclist's velocity, +{sig(v0)} m/s, is positive.",
      "Braking makes that velocity smaller.",
      "Making a positive number smaller needs a negative change.",
      "Acceleration is the change of velocity per second, so it is negative: −b₂.",
      "The sign of an acceleration is the sign of the velocity change, because acceleration is defined as that change per second, direction included; it is not 'positive for speeding up' in general.",
      root="def-acceleration"),
  why("Why does the bike stop at t₂ = v₀ / b₂?",
      f"Because the bike must lose all of its speed v₀, and it loses b₂ every second, so it needs v₀ ÷ b₂ seconds: {sig(v0)} ÷ {sig(b2)} = {sig(t2)} s.",
      "v₀ ÷ b₂ is the right count because it is the number of b₂-sized pieces in v₀; the same follows from v₀ − b₂t₂ = 0 by dividing by b₂ (not zero, since the cyclist does brake).",
      "It loses the same b₂ every second because the deceleration is constant (given), and acceleration is defined as change of velocity per second.",
      "Losing all its speed is what stopping means, because a stopped bike is one whose position no longer changes.",
      "Position not changing means zero velocity because velocity is, by definition, the rate at which position changes.",
      root="def-velocity"),
  why("Why doesn't the bike roll backwards after t₂, as the formula would say?",
      "The formula assumes a backward push that never switches off.",
      "The real backward push comes from friction (pads on the wheel, tyre on the road).",
      "Friction only resists slipping that is happening or about to happen.",
      "Once the bike is at rest on a flat road, nothing is trying to move it, so friction has nothing to resist and drops to zero.",
      "Friction pushing only as hard as needed, up to a maximum, is part of the standard friction model.",
      "With no horizontal force the bike's velocity stays zero, so we only use the formula up to t₂.",
      root="friction-model")],
 [why("Why is distance the area under the speed-time graph?",
      "In a tiny time dt the bike moves (speed × dt), since speed is distance per unit time.",
      "That is a thin strip of the graph: height = speed, width = dt.",
      "The total distance is the sum of all those tiny moves.",
      "So it is the sum of all the strips: the area under the graph.",
      "Making the strips thinner and thinner makes the sum exact; that limit is what an integral is.",
      root="math-calculus"),
  why("Why is the stopping distance ½·v₀·t₂ = v₀²/(2b₂)?",
      f"Because the distance is the area under the speed graph, which while braking is a right triangle of height v₀ and base t₂: area ½·v₀·t₂ = ½·v₀·(v₀/b₂) = v₀²/(2b₂) = {sig(v0)}² ÷ (2·{sig(b2)}) = {sig(xm)} m.",
      "It is a triangle because the speed graph is a straight line from v₀ down to 0 at t₂, and with the time axis such a line encloses a right triangle.",
      "The line is straight because the speed drops by the same b₂ every second.",
      "Its area is ½ × height × base because two copies of the triangle make a v₀-by-t₂ rectangle.",
      "Area under the speed graph equals distance because each thin strip, speed × tiny time, is the distance moved in that tiny time, and the strips add up to the whole.",
      root="math-calculus"),
  why(f"Why does doubling v₀ make the stopping distance four times longer ({sig(xm)} m → {sig((2 * v0) ** 2 / (2 * b2))} m)?",
      "The distance is v₀²/(2b₂): v₀ appears squared.",
      "It is squared because two things double together: braking lasts twice as long (t₂ = v₀/b₂), and the average speed while braking, v₀/2, is twice as big.",
      "Distance = average speed × time, so 2 × 2 = 4 times as far.",
      "The average speed is exactly v₀/2 because the speed falls in a straight line, and the average of a straight line over an interval is the midpoint of its two ends.",
      "The midpoint is the average because a straight line is symmetric about its middle: each moment above the midpoint value is matched by one equally far below it.",
      root="math")],
 [why(f"Why is the car's speed b₁t (so {sig(v_car)} m/s at t₁ = {sig(t1)} s)?",
      "Because it starts at 0 and gains b₁ every second, so after t seconds it has gained b₁·t: v₁ = 0 + b₁t.",
      "It starts at 0 because it is waiting at the red light.",
      f"It gains b₁ = {sig(b1)} m/s every second because its acceleration is the constant b₁ (given).",
      "A constant acceleration means equal gains in equal times, including fractions of a second, so t seconds give t × b₁.",
      "Gaining b₁ every second is what acceleration b₁ means, because acceleration is defined as change of velocity per second.",
      root="def-acceleration"),
  why(f"Why is the car's distance ½b₁t² (so {sig(x_car_t1)} m at t₁)?",
      "Because distance is the area under the speed-time graph, and from rest that graph is a triangle with base t and height b₁t, area ½·t·b₁t = ½b₁t².",
      "It is a triangle because the speed rises in a straight line from 0 (previous chain).",
      "A triangle's area is ½ × base × height because two copies of it make a rectangle.",
      "Area equals distance because each thin strip, speed × tiny time, is the distance moved in that tiny time.",
      "The strips add up to the whole distance, and making them thinner and thinner makes the sum exact: that limit is what an integral is.",
      root="math-calculus"),
  why(f"Why does twice the time give four times the distance ({sig(x_car_t1)} m in 1 s, {sig(0.5 * b1 * 4)} m in 2 s, if it kept speeding up)?",
      "Because x = ½b₁t² has t squared, and doubling a number quadruples its square.",
      "It is squared because both the triangle's base (t) and its height (b₁t) grow in proportion to t.",
      "The height grows in proportion to t because the car gains the same b₁ of speed every second.",
      "Doubling both the base and the height of a triangle multiplies its area by 2 × 2 = 4.",
      "That is because an area is a product of two lengths: scaling each by 2 scales the product by 4.",
      root="math")],
 [why(f"Why does the car keep exactly {sig(v_car)} m/s after t₁?",
      "After t₁ its acceleration is zero (given in the problem).",
      "Zero acceleration means the velocity changes by zero each second, so it keeps whatever it had.",
      f"At t₁ it had b₁t₁ = {sig(v_car)} m/s, the end of phase 1.",
      "Phase 2 starts from that same value because speed cannot jump: a jump would need an infinitely large acceleration.",
      "An infinite acceleration would need an infinite force, since F = ma, and no engine or brake provides that.",
      root="newton2"),
  why("Why is x₁ = ½b₁t₁² + b₁t₁(t − t₁) = b₁t₁t − ½b₁t₁²?",
      "Position now = where it was at t₁ + distance covered since t₁.",
      f"At t₁ it was at ½b₁t₁² = {sig(x_car_t1)} m (step 4).",
      "Since t₁ it has moved at the steady speed b₁t₁ for (t − t₁) seconds, covering b₁t₁(t − t₁).",
      "Expanding: b₁t₁t − b₁t₁² + ½b₁t₁² = b₁t₁t − ½b₁t₁².",
      "Steady speed × time = distance because velocity is defined as distance per unit time.",
      root="def-velocity"),
  why("Why must we check t₂ ≥ t₁ at the end?",
      "The cruising formula is only true after t₁.",
      "Before t₁ the car is still speeding up and its position is ½b₁t², a different formula.",
      "We will use the cruising formula at the meeting time t₂, so we are quietly assuming t₂ ≥ t₁.",
      "An answer built on an assumption is only correct if the assumption turns out to be true.",
      "So once we have t₂ we must check it; if t₂ < t₁ we must redo the problem with the phase-1 formula (step 8).",
      root="math")],
 [why("Why does 'stops beside the car' give x₁(t₂) = x₂(t₂)?",
      "'Beside' means at the same position along the road, at the same moment.",
      "The moment is the instant the bike stops, t₂.",
      "At that instant the car is at x₁(t₂) and the bike is at x₂(t₂).",
      "Without the 'same moment' part, almost any b₂ would do, because the car eventually passes every point on the road.",
      "'Same position' is written as 'same x' because x is how we chose to label places on the road.",
      root="def-coordinates"),
  why("Why does the algebra give b₂ = (2b₁t₁v₀ − v₀²)/(b₁t₁²)?",
      "Because it is the meeting equation, b₁t₁·(v₀/b₂) − ½b₁t₁² = v₀²/(2b₂), rearranged to put b₂ alone on one side.",
      "Multiplying every term by 2b₂ (not zero) gives 2b₁t₁v₀ − b₁t₁²·b₂ = v₀², where b₂ appears only once; moving that term and dividing by b₁t₁² (not zero) gives the formula.",
      "Each of these moves keeps the equation true, because doing the same operation to two equal numbers gives two equal numbers.",
      "That is because an equation says its two sides are one and the same number, and one number put through one operation gives one result.",
      "We may divide only by non-zero numbers because division by zero has no answer: no number times 0 gives a non-zero result.",
      root="math"),
  why(f"Why does a longer t₁ ({sig(t1b)} s) force the cyclist to brake harder?",
      "A steadily braking bike always stops at v₀t₂/2: average speed v₀/2 times braking time t₂.",
      "So the meeting time t₂ is when the car's position catches up with the growing line v₀t/2.",
      f"With t₁ = {sig(t1b)} s the car is in the same place up to {sig(t1)} s and further ahead at every moment after, because it keeps speeding up for longer.",
      "Being at least as far ahead at every moment, it reaches that line sooner, so t₂ is smaller.",
      f"A smaller t₂ = v₀/b₂ with the same v₀ needs a bigger b₂ (the formula gives {sig(rb[0], 4)} m/s², stopping at {sig(rb[1])} s).",
      "That is because braking time and braking strength are inversely related for a fixed starting speed: losing the same v₀ in less time needs a bigger loss per second.",
      root="math")],
 [why(f"Why is b₂ = {sig(b2)} m/s²?",
      f"Because the formula from step 6 gives it: top 2·{sig(b1)}·{sig(t1)}·{sig(v0)} − {sig(v0)}² = {sig(2 * b1 * t1 * v0)} − {sig(v0 ** 2)} = {sig(num)}, bottom {sig(b1)}·{sig(t1)}² = {sig(den)}, and {sig(num)} ÷ {sig(den)} = {sig(b2)}.",
      "The formula gives the right value because it is the only braking rate that makes the bike's stopping point equal the car's position at the stopping moment.",
      f"Physically: brake more gently than {sig(b2)} m/s² and the car has already passed by the time the bike stops; brake harder and the bike stops before the car arrives. Only {sig(b2)} m/s² makes them level.",
      "There is only one such rate because, after multiplying through by 2b₂, the equation has the form (b₁t₁²) × b₂ = (a fixed number), with b₂ appearing just once.",
      "An equation of that form has exactly one solution, because dividing both sides by the non-zero multiplier b₁t₁² gives b₂ outright, and division by a non-zero number has a single answer.",
      root="math"),
  why(f"Why do the bike's and the car's positions both come out {sig(xm)} m?",
      "Because b₂ was found by demanding exactly this: the meeting condition x₁(t₂) = x₂(t₂) (step 6).",
      "Solving an equation for b₂ means finding the value that makes its two sides equal, so putting that value back must make them equal.",
      "It must, because every step we used (multiplying by non-zero numbers, moving terms) can be undone, so the steps run backward as well as forward.",
      f"Each side is computed from one vehicle's motion alone: bike v₀²/(2b₂) = {sig(xm)} m; car {sig(x_car_t1)} + {sig(v_car)}·({sig(t2)} − {sig(t1)}) = {sig(xm)} m.",
      "So the agreement is a check, not a coincidence: a slip in the algebra or arithmetic would almost certainly make the two numbers differ.",
      root="math"),
  why("Why didn't they meet earlier by accident?",
      f"At t = 0 both are at x = 0, but the bike moves at {sig(v0)} m/s and the car at 0, so the bike pulls ahead.",
      f"The bike stays faster until t = v₀/(b₁ + b₂) = {sig(t_eq)} s, when the speeds are equal and the gap is largest, {sig(gap_max)} m.",
      "After that the car is faster, so the gap only shrinks, and it first reaches zero at t₂.",
      "The gap grows or shrinks according to which vehicle is faster because its rate of change is the difference of their speeds.",
      "That is because each position's rate of change is that vehicle's velocity, and the rate of change of a difference is the difference of the rates.",
      root="def-velocity")],
 [why(f"Why must v₀ be less than 2b₁t₁ = {sig(v_hi)} m/s?",
      "b₂ must be positive, because the cyclist brakes (b₂ ≤ 0 would mean never stopping, or speeding up).",
      "The bottom of the fraction, b₁t₁², is positive.",
      "A fraction with a positive bottom is positive only if its top is positive: v₀(2b₁t₁ − v₀) > 0.",
      "That is because dividing by a positive number never changes a sign, so the fraction has the sign of its top.",
      "v₀ is positive, so we need 2b₁t₁ − v₀ > 0, that is v₀ < 2b₁t₁.",
      root="math"),
  why(f"Why does t₂ ≥ t₁ need v₀ ≥ b₁t₁ = {sig(v_lo)} m/s?",
      "t₂ = v₀/b₂, so t₂ ≥ t₁ means v₀ ≥ b₂t₁ (b₂ is positive).",
      "Putting in b₂: v₀ ≥ t₁(2b₁t₁v₀ − v₀²)/(b₁t₁²) = (2b₁t₁v₀ − v₀²)/(b₁t₁).",
      "Multiplying by b₁t₁ (positive): b₁t₁v₀ ≥ 2b₁t₁v₀ − v₀², so v₀² ≥ b₁t₁v₀.",
      f"Dividing by v₀ (positive): v₀ ≥ b₁t₁ = {sig(v_lo)} m/s, and our {sig(v0)} m/s passes.",
      "Multiplying or dividing an inequality by a positive number keeps it pointing the same way.",
      "That is because it stretches (or shrinks) both sides by the same factor, so the bigger side stays bigger.",
      root="math"),
  why(f"Why does a slow cyclist (v₀ = 1 m/s) give b₂ = b₁ = {sig(r1[0])} m/s² (meeting at {sig(r1[2])} m after {sig(r1[1])} s)?",
      "If v₀ < b₁t₁ the meeting comes before t₁, while the car is still speeding up, so the car is at ½b₁t².",
      "The meeting condition becomes ½b₁t₂² = v₀²/(2b₂) with t₂ = v₀/b₂.",
      "That is ½b₁v₀²/b₂² = v₀²/(2b₂).",
      "Multiplying both sides by 2b₂²/v₀² (positive) gives b₁ = b₂.",
      "Picture: with b₂ = b₁ the bike's speed graph (falling from v₀ to 0) and the car's (rising from 0 to v₀) are mirror-image triangles over the same time, so they cover equal distances.",
      "Mirror-image triangles cover equal distances because the area under a straight speed line depends only on its two end speeds and the time (average of the ends × time), and both lines have ends 0 and v₀ over the same t₂.",
      root="math")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("One road, one origin, one clock",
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

 step_w("Cyclist: speed drops by b₂ every second",
  f"The cyclist passes the light at [[v₀ = {sig(v0)} m/s|given]] and brakes with a steady deceleration [[b₂|unknown]]. 'Deceleration b₂' means the speed falls by b₂ each second, so v₂ = v₀ − b₂t. The bike stops when this hits zero: [[t₂ = v₀ / b₂|unknown]]. (With the answer we'll find, b₂ = {sig(b2)} m/s², that is {sig(v0)} ÷ {sig(b2)} = {sig(t2)} s.)",
  r"v_2(t) = \given{v_0} - \unknown{b_2}\,t, \qquad v_2(t_2)=0 \Rightarrow \hl{t_2 = \frac{v_0}{b_2}}",
  what_if=[(f"If the cyclist braked twice as hard (b₂ = {sig(b2_big)} m/s²)",
            f"it would stop after {sig(t_stop_big)} s instead of {sig(t2)} s."),
           ("If we wrote +b₂t by mistake",
            f"the formula would say the bike speeds up to {sig(v0 + b2 * t2)} m/s after {sig(t2)} s and never stops. Braking means the acceleration points against the motion: negative here.")],
  measure=["Bike computer (wheel magnet sensor) logging speed every second; the slope of the speed graph is −b₂.",
           "Phone accelerometer strapped to the handlebars.",
           "Time how long braking lasts and divide the starting speed by it."]),

 step_w("Cyclist: how far it goes before stopping",
  f"Distance is the [[area under the speed-time graph]]. While braking the graph is a straight line falling from v₀ to 0 over time t₂: a [[triangle]] with area ½·v₀·t₂. Using t₂ = v₀/b₂ that becomes [[v₀² / (2b₂)]]. The general position is x₂ = v₀t − ½b₂t².",
  r"x_2(t) = v_0 t - \tfrac12 b_2 t^2, \qquad \hl{x_2(t_2) = \frac{v_0^2}{2\,b_2}}",
  what_if=[(f"If v₀ were doubled to {sig(2 * v0)} m/s with the same b₂ = {sig(b2)} m/s²",
            f"the stopping distance would grow four times, from {sig(xm)} m to {sig((2 * v0) ** 2 / (2 * b2))} m, because speed appears squared."),
           (f"If b₂ were {sig(b2_big)} m/s²",
            f"the stopping distance would halve to {sig(x_stop_big)} m.")],
  measure=["Tape-measure from the stop line to where the bike stands still.",
           "Count bike wheel turns and multiply by the wheel's circumference.",
           "GPS track from a phone on the bike (rough at these short distances)."]),

 step_w("Car, phase 1: speeding up from rest",
  f"The car starts [[at rest|given]] and speeds up with [[b₁ = {sig(b1)} m/s²|given]] until [[t₁ = {sig(t1)} s|given]]. Its speed is b₁t; its distance is the triangle area ½b₁t². At t₁ it is moving at b₁t₁ = [[{sig(v_car)} m/s]] and has gone [[{sig(x_car_t1)} m]].",
  r"v_1 = b_1 t, \quad x_1 = \tfrac12 b_1 t^2 \quad (0\le t\le t_1) \qquad x_1(t_1) = " + sig(x_car_t1) + r"\ \text{m}",
  what_if=[("If the car accelerated for 2 s instead of 1 s",
            f"it would reach {sig(b1 * 2)} m/s and cover {sig(0.5 * b1 * 4)} m in that phase: twice the time, four times the distance."),
           (f"If b₁ were {sig(2 * b1)} m/s²",
            f"at t₁ the car would be at {sig(0.5 * 2 * b1 * t1 ** 2)} m and moving at {sig(2 * b1 * t1)} m/s: both doubled.")],
  measure=["Phone accelerometer on the dashboard reads b₁ directly.",
           "Speedometer reading at t₁ divided by t₁.",
           "Video of the car passing road marks: distance vs time should fit a parabola."]),

 step_w("Car, phase 2: cruising at constant speed",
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

 step_w("The meeting condition: same place when the bike stops",
  "The problem says the bike [[stops exactly where the car is at that moment]]. So at t = t₂: x₁(t₂) = x₂(t₂). Put in t₂ = v₀/b₂ and the stopping distance, multiply both sides by 2b₂ to clear fractions, and solve for b₂.",
  r"b_1t_1\frac{v_0}{b_2} - \tfrac12 b_1t_1^2 = \frac{v_0^2}{2b_2} \;\Rightarrow\; \unknown{b_2} = \frac{2b_1t_1v_0 - v_0^2}{b_1 t_1^2}",
  what_if=[("If the condition were only 'same place' without 'at that moment'",
            "almost any b₂ would work, because the car eventually drives past wherever the bike stops. The time condition is what pins down a single answer."),
           (f"If t₁ were {sig(t1b)} s (with v₀ = {sig(v0)} m/s)",
            f"b₂ = (2·{sig(b1)}·{sig(t1b)}·{sig(v0)} − {sig(v0 ** 2)}) ÷ ({sig(b1)}·{sig(t1b ** 2)}) = {sig(rb[0], 4)} m/s²: the cyclist must brake harder and stop sooner (t₂ = {sig(rb[1])} s, at {sig(rb[2])} m), because the car, accelerating longer, is going faster after t = {sig(t1)} s and so reaches every point beyond {sig(x_car_t1)} m sooner.")],
  measure=["Photograph the moment the bike stops: is the car's front bumper level with the bike?",
           "Two people with stopwatches, one stopping when the bike halts, one when the car passes that point; the times must match.",
           "Overhead drone video giving both positions at once."]),

 step_w("Put in the numbers",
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

 step_w("When does an answer exist?",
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
