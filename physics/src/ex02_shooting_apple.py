import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# Example numbers (ours, not MIT's: the original is symbolic)
h, s, d, v0, g = 5.0, 1.0, 20.0, 25.0, 9.8      # m, m, m, m/s, m/s^2
rise = h - s
theta = math.atan2(rise, d)                       # the answer
deg = math.degrees(theta)
L = math.hypot(d, rise)                           # straight-line distance gun -> apple
vx, vy = v0 * math.cos(theta), v0 * math.sin(theta)
T = d / vx                                        # time when the x positions match
y_meet = h - 0.5 * g * T ** 2                     # height where they meet
drop = 0.5 * g * T ** 2

apple = lambda t, gg=g: (d, h - 0.5 * gg * t * t)
bullet = lambda t, th=theta, u=v0, gg=g: (u * math.cos(th) * t, s + u * math.sin(th) * t - 0.5 * gg * t * t)

# --- Independent checks -------------------------------------------------------
# 1. Formula route: at T both objects are at the same point.
ax, ay = apple(T); bx, by = bullet(T)
check(bx, ax, "x positions equal at T"); check(by, ay, "y positions equal at T")
# 2. Geometry route: T = (straight-line distance)/v0.
check(T, L / v0, "T from x-matching equals L/v0")

# 3. Simulation route: step both objects forward in small time steps using only
#    'velocity changes by g*dt each step', never the closed-form positions.
def simulate(th, u, gg, tend, n=100000):
    dt = tend / n
    pax, pay, vay = d, h, 0.0
    pbx, pby, vbx, vby = 0.0, s, u * math.cos(th), u * math.sin(th)
    for _ in range(n):
        pay += vay * dt - 0.5 * gg * dt * dt; vay -= gg * dt
        pbx += vbx * dt; pby += vby * dt - 0.5 * gg * dt * dt; vby -= gg * dt
    return math.hypot(pax - pbx, pay - pby), pay
sep, ysim = simulate(theta, v0, g, T)
check(round(sep, 9), 0.0, "simulated separation at T is zero")
check(round(ysim, 9), round(y_meet, 9), "simulated meeting height")
# 3b. Same aim on the Moon (g = 1.62): still a hit, at a different height.
gm = 1.62
sep_m, ysim_m = simulate(theta, v0, gm, T)
check(round(sep_m, 9), 0.0, "Moon: still a hit with same angle")
y_meet_moon = h - 0.5 * gm * T ** 2
check(round(ysim_m, 9), round(y_meet_moon, 9), "Moon meeting height")
# 3c. A wrong aim (1 degree too high) misses: separation at the x-match time is not small.
th_bad = theta + math.radians(1)
T_bad = d / (v0 * math.cos(th_bad))
miss = bullet(T_bad, th_bad)[1] - apple(T_bad)[1]
sep_bad, _ = simulate(th_bad, v0, g, T_bad)
check(round(sep_bad, 7), round(abs(miss), 7), "1-degree-high miss distance (sim vs formula)")
assert miss > 0.3, "a 1 degree error should miss by tens of cm"

# 4. Ground condition: the hit needs y_meet >= 0. Minimum speed v0_min = L*sqrt(g/(2h)).
v0_min = L * math.sqrt(g / (2 * h))
check(h - 0.5 * g * (L / v0_min) ** 2, 0.0, "at v0_min the meeting is exactly at ground level")
assert y_meet > 0
v_slow = 15.0
T_slow = L / v_slow
t_apple_lands = math.sqrt(2 * h / g)
y_slow = h - 0.5 * g * T_slow ** 2
assert T_slow > t_apple_lands and y_slow < 0
# Doubled speed what-if
T2 = L / (2 * v0); y2 = h - 0.5 * g * T2 ** 2
check(T2, T / 2, "double speed halves T")

# what-ifs for the angle formula
deg_45 = math.degrees(math.atan2(20.0, d))
deg_far = math.degrees(math.atan2(rise, 2 * d))
deg_down = math.degrees(math.atan2(1.0 - 5.0, d))   # gun at 5 m, apple at 1 m
check(deg_45, 45.0, "rise = d gives 45 degrees")
t_half = 0.5
# Ground condition for the step-7 what-ifs (they change h, s or d, so the minimum speed changes too)
vmin = lambda hh, ss, dd, gg=g: math.hypot(dd, hh - ss) * math.sqrt(gg / (2 * hh))
v0_min_45 = vmin(21.0, 1.0, d)          # apple 20 m above a 1 m gun
v0_min_far = vmin(h, s, 2 * d)          # tree at 40 m
v0_min_down = vmin(1.0, 5.0, d)         # gun at 5 m, apple at 1 m
assert v0_min_45 < v0 and v0_min_far > v0 and v0_min_down > v0
# confirm by simulation that at our v0 the far and downward cases really meet below ground (no hit)
for hh, ss, dd in [(h, s, 2 * d), (1.0, 5.0, d)]:
    TT = math.hypot(dd, hh - ss) / v0
    assert hh - 0.5 * g * TT ** 2 < 0, "apple would already be on the ground"
fall_half = 0.5 * g * t_half ** 2
check(fall_half, 1.225, "drop after 0.5 s")

steps = [
 step("Draw the picture and choose axes",
  f"Put the origin on the [[ground directly under the gun]]. [[x|law]] points horizontally toward the tree, [[y|law]] points straight up. Then the gun's muzzle is at (0, [[s = {sig(s)} m|given]]) and the apple starts at ([[d = {sig(d)} m|given]], [[h = {sig(h)} m|given]]). We pick 'up' as positive, so gravity will appear with a [[minus sign|warn]].",
  r"\text{gun: } (0,\ \given{s}) \qquad \text{apple: } (\given{d},\ \given{h}) \qquad a_y = -g",
  what_if=[("If we put the origin at the muzzle instead of on the ground",
            f"the gun would be at (0, 0) and the apple at ({sig(d)}, {sig(rise)}) m. Only the difference h − s = {sig(rise)} m will matter for the angle, so the answer cannot change."),
           ("If we chose y pointing down",
            f"gravity would be +{sig(g)} m/s² and the apple would start at y = −{sig(h)} m. Every height flips sign, the physics stays the same; mixing the two conventions halfway is the classic mistake.")],
  measure=["Tape measure from the ground to the muzzle (s) and to the apple's stem (h).",
           "Laser rangefinder held at the gun, pointed horizontally at the trunk, for d.",
           "Pace off d and multiply by your measured step length, for a rough check."],
  note="Assumptions for the whole problem: no air resistance, the apple and bullet are treated as points, and the ground is flat."),

 step("The apple: it only falls",
  f"The apple is [[let go from rest|given]]. Nothing pushes it sideways, so its x stays at d forever. Vertically it starts with zero speed and gravity adds [[{sig(g)} m/s of downward speed every second|law]]. The distance fallen is the area under that growing speed: a triangle, ½·g·t². So after {sig(t_half)} s it has dropped {sig(fall_half, 4)} m and is at {sig(h - fall_half, 4)} m.",
  r"x_A(t) = \given{d}, \qquad \hl{y_A(t) = h - \tfrac12 g t^2}",
  what_if=[(f"If the tree were on the Moon (g = {sig(gm)} m/s²)",
            f"after {sig(t_half)} s the apple would have dropped only {sig(0.5 * gm * t_half ** 2)} m instead of {sig(fall_half, 4)} m."),
           ("If the apple hung twice as high (10 m)",
            f"after {sig(t_half)} s it would still have dropped exactly {sig(fall_half, 4)} m. How far it falls depends only on time, not on where it started; it would be at {sig(10 - fall_half, 4)} m."),
           ("If a gust gave the apple a sideways push",
            "x_A would no longer stay at d, so the x-matching in step 5 (and with it the aim) would fail; this whole solution assumes the apple only falls straight down.")],
  measure=["Film the falling apple next to a metre stick and read its height frame by frame.",
           f"Drop it and time the fall with a phone stopwatch: from {sig(h)} m it should take √(2h/g) = {sig(t_apple_lands)} s.",
           "Light gate (two laser beams) at two heights to time the fall between them."]),

 step("Split the bullet's launch speed into two parts",
  f"The bullet leaves at speed [[v₀ = {sig(v0)} m/s|given]] tilted up by the angle [[θ₀|unknown]]. Sideways and up-down motions are handled separately, so we split v₀ with a right triangle: [[horizontal part v₀·cos θ₀]], [[vertical part v₀·sin θ₀]]. We don't know θ₀ yet; we carry it as a letter. (For the angle we'll find, those parts are {sig(vx)} m/s and {sig(vy)} m/s.)",
  r"v_{0x} = \given{v_0}\cos\unknown{\theta_0}, \qquad v_{0y} = \given{v_0}\sin\unknown{\theta_0}",
  what_if=[("If the gun were fired level (θ₀ = 0°)",
            f"all {sig(v0)} m/s would be horizontal and the vertical part would be 0 m/s."),
           ("If θ₀ were 45°",
            f"the two parts would be equal: {sig(v0 * math.cos(math.radians(45)))} m/s each. Their squares still add up to v₀² = {sig(v0 ** 2)} (m/s)²."),
           ("If we mixed up sin and cos",
            f"at our angle we'd claim the bullet moves sideways at only {sig(vy)} m/s; it would then need {sig(d / vy)} s instead of {sig(T)} s to cross, a big error. Check: at θ₀ = 0 the horizontal part must be all of v₀, and cos 0 = 1.")],
  measure=["Chronograph (two light screens a known distance apart) for the muzzle speed v₀.",
           "Phone inclinometer app laid on the barrel for θ₀.",
           "High-speed video: horizontal and vertical distance moved between two frames, each divided by the frame time."]),

 step("The bullet: steady sideways, falling up-and-down",
  "Sideways, nothing pushes on the bullet (no air), so its horizontal speed never changes: [[x grows by v₀cos θ₀ every second]]. Vertically it starts at height s, rises at v₀ sin θ₀, and gravity takes away speed exactly as it does for the apple, so the [[same −½gt²|law]] term appears.",
  r"x_B(t) = v_0\cos\theta_0\,t, \qquad \hl{y_B(t) = s + v_0\sin\theta_0\,t - \tfrac12 g t^2}",
  what_if=[("If there were no gravity",
            "the −½gt² term disappears and the bullet flies in a straight line along its barrel. The apple would also hang in place, so aiming straight at it would obviously work."),
           ("If air resistance were included",
            "the bullet's horizontal speed would drop over the flight, it would arrive later than our formula says, and the bullet and apple would no longer fall by exactly the same amount. Our answer would then only be approximate."),
           ("If the gun were raised from 1 m to 3 m",
            f"every bullet height y_B gains 2 m and the gap h − s shrinks to {sig(h - 3)} m, so the needed tilt drops to {sig(math.degrees(math.atan2(h - 3, d)), 4)}° (see step 7).")],
  measure=["Strobe photo of the bullet's path against a grid.",
           "Fire through a row of paper screens at known distances and measure the hole heights.",
           "Doppler radar for the bullet's speed along its path."]),

 step("What 'hit' means: same place at the same time",
  f"A hit needs the bullet and apple at the [[same x AND same y at the same instant T|unknown]]. Use x first, because the apple's x never changes: the bullet must travel d sideways at v₀cos θ₀. Time = distance ÷ speed, so T = d / (v₀ cos θ₀). (For our final angle: {sig(d)} ÷ {sig(vx)} = {sig(T)} s.)",
  r"v_0\cos\theta_0\,T = d \;\Rightarrow\; \unknown{T} = \frac{d}{v_0\cos\theta_0}",
  what_if=[("If we demanded the same height but forgot 'at the same time'",
            "the bullet's path crosses the apple's line of fall at some height, but the apple might pass that height earlier or later: a miss. The shared T is the whole problem."),
           ("If the tree were twice as far (d = 40 m) at the same aim",
            "T would double, because the sideways speed is unchanged and the distance doubled."),
           ("If v₀ were doubled",
            f"T would halve, to {sig(T2)} s.")],
  measure=["Microphone at the gun and a contact sensor on the apple; the time between the two signals is T.",
           "High-speed video at 1000 frames per second: count frames between the shot and the hit.",
           "Calculate it from d (tape) and the measured horizontal speed (chronograph × cos θ₀)."]),

 step("Match the heights: gravity cancels",
  "Now set y_B(T) = y_A(T). Both sides contain [[−½gT²|law]]: the bullet and the apple fall by [[exactly the same amount|law]] in the same time, because gravity gives every object the same acceleration. Subtract it from both sides and it vanishes. What is left: the bullet's upward travel v₀ sin θ₀·T must make up the height gap [[h − s|given]].",
  r"s + v_0\sin\theta_0\,T - \cancel{\tfrac12 gT^2} = h - \cancel{\tfrac12 gT^2} \;\Rightarrow\; \hl{v_0\sin\theta_0\,T = h - s}",
  what_if=[(f"If the experiment were on the Moon (g = {sig(gm)} m/s²)",
            f"the cancelled term is smaller but it still cancels, so the same angle hits. They would meet at {sig(y_meet_moon)} m instead of {sig(y_meet)} m."),
           ("If the apple were released a moment after the shot",
            "the apple would fall less than the bullet by the time they meet, the ½gT² terms would not cancel, and aiming at the apple would make the bullet pass underneath it."),
           ("If you aimed 1° higher",
            f"the bullet would pass {sig(miss)} m above the apple when it reaches the tree; a small angle error matters a lot at {sig(d)} m.")],
  measure=["Drop two balls side by side from the same height and confirm they land together.",
           "Film both objects and measure each one's drop from its own straight-line path: the drops match.",
           f"Measure g itself with a pendulum: g = 4π²·(length)/(period)². A 1 m pendulum takes about {sig(2 * math.pi * math.sqrt(1 / g))} s for one full back-and-forth swing (its period)."],
  note="This cancellation relies on both objects starting to fall at the same instant and on no air resistance."),

 step("Divide to get the angle",
  f"We have two equations: v₀cos θ₀·T = d and v₀sin θ₀·T = h − s. Dividing the second by the first cancels both [[v₀]] and [[T]], leaving [[tan θ₀ = (h − s)/d|unknown]] = {sig(rise)}/{sig(d)} = {sig(rise / d)}. So [[θ₀ = {sig(deg, 4)}°|unknown]]. That is exactly the angle of the line from the muzzle to the apple: [[aim straight at the apple]].",
  r"\tan\unknown{\theta_0} = \frac{h-s}{d} = \frac{" + sig(rise) + "}{" + sig(d) + r"} \;\Rightarrow\; \unknown{\theta_0} = " + sig(deg, 4) + r"^\circ",
  what_if=[("If the apple were 20 m above the gun (h − s = 20 m) at d = 20 m",
            f"tan θ₀ = 1, so θ₀ = {sig(deg_45)}°. (At {sig(v0)} m/s this still hits in the air: the apple, now at 21 m, has time; the minimum speed is {sig(v0_min_45, 4)} m/s.)"),
           ("If the tree were twice as far (d = 40 m)",
            f"θ₀ = {sig(deg_far, 4)}°, almost but not exactly half, because tan is not a straight-line function. Careful: at our {sig(v0)} m/s the apple would hit the ground before the bullet arrives; a hit now needs at least {sig(v0_min_far, 4)} m/s (step 9)."),
           ("If the gun were higher than the apple (gun at 5 m, apple at 1 m)",
            f"h − s is negative and θ₀ = {sig(deg_down, 4).replace('-', '−')}°: aim downward, still straight at the apple. But an apple only 1 m up lands after {sig(math.sqrt(2 / g))} s, so at {sig(v0)} m/s the bullet is too late; a hit needs at least {sig(v0_min_down, 4)} m/s (step 9).")],
  measure=["Sight along the barrel at the apple and read the tilt with an inclinometer.",
           "Measure h, s, d with tape and compute arctan((h − s)/d).",
           "Stretch a string from muzzle to apple and measure its angle with a protractor."]),

 step("When and where do they meet?",
  f"Since sin²+cos²=1, the flight time is [[T = √(d² + (h−s)²)/v₀|unknown]]: the straight-line distance {sig(L, 4)} m divided by {sig(v0)} m/s = [[{sig(T)} s]]. In that time the apple drops ½gT² = {sig(drop)} m, so they meet at height [[{sig(y_meet)} m|unknown]]. The bullet ends up {sig(drop)} m below its aiming line: exactly as far as the apple fell.",
  r"\unknown{T} = \frac{\sqrt{d^2+(h-s)^2}}{v_0} = " + sig(T) + r"\ \text{s}, \quad y_\text{meet} = h - \tfrac12 gT^2 = " + sig(y_meet) + r"\ \text{m}",
  what_if=[(f"If v₀ were doubled to {sig(2 * v0)} m/s",
            f"T halves to {sig(T2)} s, the apple drops only {sig(0.5 * g * T2 ** 2)} m (a quarter), and they meet at {sig(y2)} m. The angle stays {sig(deg, 4)}°."),
           (f"If v₀ were lowered to {sig(v0_min, 4)} m/s",
            "they would meet at exactly ground level, 0 m. Any slower and the apple reaches the ground first (next step).")],
  measure=["Mark the hit point on video against a measured pole to read the meeting height.",
           "Time T with a sound trigger and compute ½gT² to predict the drop.",
           "Stand a board just behind the apple's line of fall: the bullet's hole in it marks (very nearly) the meeting height."]),

 step("Check the hidden condition: the ground",
  f"Our maths assumed the meeting happens [[in the air|warn]]: we need h − ½gT² ≥ 0. Putting T = L/v₀ in and solving for v₀ gives the [[minimum speed v₀ ≥ L·√(g/2h) = {sig(v0_min, 4)} m/s|warn]]. Our {sig(v0)} m/s passes. A slower bullet still flies on the right line, but the apple is already lying on the ground.",
  r"h - \tfrac12 g\Big(\frac{L}{v_0}\Big)^2 \ge 0 \;\Rightarrow\; v_0 \ge L\sqrt{\frac{g}{2h}} = " + sig(v0_min, 4) + r"\ \text{m/s}",
  what_if=[(f"If v₀ were {sig(v_slow)} m/s",
            f"the bullet would need {sig(T_slow)} s to reach the tree, but the apple lands after only {sig(t_apple_lands)} s. The 'meeting height' formula gives {sig(y_slow)} m: below ground, so no hit."),
           ("If the apple hung higher (h = 10 m, same gun and distance)",
            f"the minimum speed becomes {sig(math.hypot(d, 10 - s) * math.sqrt(g / 20), 4)} m/s: more fall time helps more than the extra distance hurts."),
           ("On the Moon with our numbers",
            f"the minimum speed drops to {sig(L * math.sqrt(gm / (2 * h)), 4)} m/s, because the apple falls much more slowly.")],
  measure=[f"Time the apple's fall from {sig(h)} m alone: {sig(t_apple_lands)} s; the bullet must arrive sooner.",
           "Use a chronograph to confirm the gun really reaches the minimum speed.",
           "Compare the two times from one video: apple landing frame vs bullet reaching the tree."],
  note="MIT's solution gives the angle; this ground check is our addition. It also ignores the apple's size and the gun's height above any obstacle."),
]

exercise(
 "02-shooting-the-apple", 2, "Shooting the apple", "2D projectile motion",
 "PS.1.2 Shooting the Apple",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-1-kinematics/ps-1-2-shooting-the-apple/",
 "An apple hangs at height h. A gun sits at height s, a horizontal distance d away. The moment the apple is let go, the gun fires a bullet at speed v₀, tilted up by angle θ₀. With no air resistance, what angle makes the bullet hit the apple?",
 [("h", "apple's starting height", f"{sig(h)} m (our example)"), ("s", "gun's height", f"{sig(s)} m (our example)"),
  ("d", "horizontal distance gun to apple", f"{sig(d)} m (our example)"), ("v₀", "bullet's launch speed", f"{sig(v0)} m/s (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"\tan\theta_0 = \frac{h-s}{d}\ \ (\theta_0=" + sig(deg, 4) + r"^\circ),\quad T=\frac{\sqrt{d^2+(h-s)^2}}{v_0}=" + sig(T) + r"\ \text{s}",
 "MIT's solution reaches the same result, tan θ₀ = (h − s)/d: aim directly at the apple. MIT also finds the collision time from the x-coordinates, T = d/(v₀ cos θ₀), which is the same as our √(d² + (h − s)²)/v₀. Our example numbers and the worked-out requirement that the meeting happen above ground are our additions, checked by a step-by-step simulation in the build.",
)
