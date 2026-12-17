import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# ---------------- givens (MIT's problem is symbolic; these numbers are ours) ----------------
r, phi_deg, g, m = 50.0, 15.0, 9.8, 1200.0      # m, degrees, m/s^2, kg
phi = math.radians(phi_deg)
s, c, t = math.sin(phi), math.cos(phi), math.tan(phi)

# ---------------- the answer, by the official route (radial + vertical axes) ----------------
N = m * g / c                      # vertical balance
v = math.sqrt(r * g * t)           # divide radial by vertical
a_c = v ** 2 / r                   # centripetal acceleration
kmh = lambda u: u * 3.6

# Check 1: plug the answer back into BOTH original equations
check(N * s, m * v ** 2 / r, "radial equation N sin(phi) = m v^2/r satisfied")
check(N * c, m * g, "vertical balance N cos(phi) = m g")

# Check 2: tilted axes (along the slope / perpendicular to it) must give the same v and N
v_tilt = math.sqrt(r * (m * g * s) / (m * c))          # along slope: mg sin = m (v^2/r) cos
N_tilt = m * g * c + m * (v_tilt ** 2 / r) * s          # perpendicular: N - mg cos = m (v^2/r) sin
check(v_tilt, v, "tilted axes give the same speed")
check(N_tilt, N, "tilted axes give the same normal force")

# Check 3: vector check -- (normal force + weight) must equal m*a, pointing horizontally at the centre
Fx = -N * s                       # x pointing outward from centre; N tilts toward the centre
Fz = N * c - m * g
check(Fx, -m * a_c, "net force horizontal component = m v^2/r toward centre")
check(abs(Fz) + 1.0, 1.0, "net force has no vertical component")

# Check 4: independent numerical simulation of a frictionless bead on the banked (conical) surface.
# Surface: height z = (rho - r) tan(phi). Lagrangian in (rho, theta), angular momentum L = rho^2 * theta_dot conserved:
#   (1 + tan^2 phi) rho_ddot = L^2 / rho^3 - g tan(phi)
def simulate(speed, T=4.0, n=40000):
    L = r * speed
    rho, rd = r, 0.0
    dt = T / n
    f = lambda rr: (L ** 2 / rr ** 3 - g * t) / (1 + t * t)
    lo = hi = rho
    for _ in range(n):  # RK4
        k1r, k1v = rd, f(rho)
        k2r, k2v = rd + 0.5 * dt * k1v, f(rho + 0.5 * dt * k1r)
        k3r, k3v = rd + 0.5 * dt * k2v, f(rho + 0.5 * dt * k2r)
        k4r, k4v = rd + dt * k3v, f(rho + dt * k3r)
        rho += dt / 6 * (k1r + 2 * k2r + 2 * k3r + k4r)
        rd += dt / 6 * (k1v + 2 * k2v + 2 * k3v + k4v)
        lo, hi = min(lo, rho), max(hi, rho)
    return lo, hi
lo, hi = simulate(v)
check(round(lo, 9), r, "simulation at the design speed stays on the circle (min radius)")
check(round(hi, 9), r, "simulation at the design speed stays on the circle (max radius)")
v_fast, v_slow = 15.0, 8.0
lo_f, hi_f = simulate(v_fast)
lo_s, hi_s = simulate(v_slow)
assert hi_f > r + 1 and lo_f >= r - 1e-9, "too fast must drift outward = up the bank"
assert lo_s < r - 1 and hi_s <= r + 1e-9, "too slow must drift inward = down the bank"
rise_fast = (hi_f - r) * t                         # height gained up the bank (m)
drop_slow = (r - lo_s) * t

# ---------------- what-if numbers ----------------
v_2r = math.sqrt(2 * r * g * t)
check(v_2r / v, math.sqrt(2), "doubling r multiplies v by sqrt 2")
v_half_r = math.sqrt(0.5 * r * g * t)
phi30 = math.radians(30); v_30 = math.sqrt(r * g * math.tan(phi30)); N_30 = m * g / math.cos(phi30)
phi45 = math.radians(45); v_45 = math.sqrt(r * g * math.tan(phi45))
phi5 = math.radians(5); v_5 = math.sqrt(r * g * math.tan(phi5))
v_moon = math.sqrt(r * 1.62 * t)
need_fast = m * v_fast ** 2 / r                    # inward force needed at 15 m/s
need_slow = m * v_slow ** 2 / r
have = N * s                                       # inward force the tilted normal supplies while holding the car up
a_c_at_double_v = (2 * v) ** 2 / r
N_heavier_pct = (1 / c - 1) * 100
check(N_heavier_pct, (N - m * g) / (m * g) * 100, "percent heavier")
check(have, m * g * t, "inward push = mg tan(phi)")

# What an accelerometer / plumb line in the car shows. A sensor feels (a - g_vec) = N/m (only the road touches the car).
# Component of that along the tilted car floor (toward the centre, parallel to the road) at the design speed:
floor_reading = a_c * c - g * s
check(floor_reading + 1.0, 1.0, "phone lying on the tilted floor reads zero sideways at the design speed")
# A truly horizontal (levelled) sensor axis reads the full centripetal acceleration
check(N * s / m, a_c, "levelled horizontal accelerometer reads v^2/r")
# Plumb line in the car hangs along N, i.e. tilted phi from true vertical
check(math.atan2(N * s, N * c), phi, "plumb line in the turning car tilts by phi")
# Radar gun at the centre: velocity is perpendicular to the line of sight, so its reading would be v*cos(90 deg) = 0
check(v * math.cos(math.pi / 2) + 1.0, 1.0, "radar from the centre reads ~0")
check(c * c + s * s, 1.0, "the parts' squares add to 1")

steps = [
 step("Picture the motion: a horizontal circle",
  f"The car goes round a curve of [[radius r = {sig(r)} m|given]], staying at the same height. So it moves on a [[flat, horizontal circle]]. Anything moving on a circle at steady speed is [[accelerating toward the centre|law]], with size v²/r, even though its speed never changes, because the [[direction]] of its velocity keeps turning. That centre is level with the car, so the acceleration is [[horizontal]], not along the tilted road.",
  r"\law{a_\text{centre} = \dfrac{v^2}{r}} \quad \text{(horizontal, pointing at the centre)}",
  what_if=[("If the road were straight (r → ∞)", "v²/r → 0: no sideways acceleration is needed, so no sideways force is needed either. Ice would not be a problem."),
           (f"If the car went {sig(2 * v, 3)} m/s (double the speed we will find) on the same curve", f"the needed acceleration would be 4 times bigger: {sig(a_c_at_double_v)} m/s² instead of {sig(a_c)} m/s², because v is squared."),
           (f"If r were halved to {sig(r / 2)} m at the same speed", f"the needed acceleration would double to {sig(2 * a_c)} m/s². Tight curves need more inward push.")],
  measure=["Get r from a map: trace the curve and fit a circle; its radius is r.",
           "On a FLAT road, a phone lying flat in the car reads v²/r on its sideways axis. (On this bank, a phone lying on the tilted floor would read about 0 sideways at the design speed: the road's push is straight 'up' through the seat.)",
           "Measure the chord length C across the curve and the bulge height h in the middle: r = C²/(8h) + h/2."],
  note="We treat the car as a point and the speed as steady, as MIT does."),

 step("List every force: only two",
  f"Two things touch or pull the car. [[Gravity|given]] pulls straight down with mg = {sig(m)} × {sig(g)} = [[{sig(m * g, 4)} N]] (our {sig(m)} kg car). The road pushes with the [[normal force N|unknown]], which always points [[perpendicular to the road surface]], so it is tilted toward the centre by the bank angle [[φ = {sig(phi_deg)}°|given]]. The road is [[icy|warn]], so there is [[no friction]]: nothing pushes along the road surface.",
  r"\text{forces: } \given{m g}\ (\text{down}),\quad \unknown{N}\ (\perp \text{ road, tilted } \given{\varphi} \text{ from vertical})",
  what_if=[("If the road had friction", "a third force along the road surface would appear, and the car could go round at a whole range of speeds, not just one. Ice removes that freedom."),
           ("If the road were flat (φ = 0)", "N would point straight up. Then neither force has any horizontal part, so nothing could pull the car toward the centre: on flat ice it cannot turn at all."),
           (f"If the bank were steeper, φ = 30°", f"N would lean 30° from vertical instead of {sig(phi_deg)}°, giving a bigger horizontal share.")],
  measure=["Weigh the car on a truck scale (a weighbridge) to get mg.",
           "Measure φ with a phone's inclinometer app laid on the road surface.",
           "Use a 1 m spirit level held level, and measure the gap down to the road at its far end: tan φ = gap ÷ 1 m."],
  note="Why is N tilted by exactly φ from vertical? The road is tilted φ from horizontal, and N is at 90° to the road, so it is tilted φ from vertical."),

 step("Choose axes that match the acceleration",
  "We choose one axis [[horizontal, pointing at the centre (radial)|law]] and one [[vertical]]. The reason: the acceleration is entirely horizontal, so along the radial axis it is v²/r and along the vertical axis it is [[exactly zero]]. Many beginners tilt their axes along the slope, as for a block on a ramp. That is [[not wrong|warn]], but then the acceleration has parts along both tilted axes and the algebra gets messier.",
  r"\hat{r}: \text{ horizontal, toward centre}, \quad \hat{z}: \text{ up}, \qquad a_r = \tfrac{v^2}{r},\ a_z = 0",
  what_if=[("If we used axes along and perpendicular to the slope", f"the acceleration {sig(a_c)} m/s² would split into {sig(a_c * c)} m/s² along the slope and {sig(a_c * s)} m/s² perpendicular to the slope. Both equations would carry v²/r. The last step shows it still works."),
           ("If we pointed the radial axis outward instead of inward", "every radial quantity would flip sign: the acceleration would be −v²/r and N's horizontal part −N sin φ. The final speed would be exactly the same.")],
  measure=["Hang a plumb line (a weight on a string) from a post beside the road: it shows true vertical. (One hanging inside the car while it turns at the design speed would hang perpendicular to the road, tilted by φ, so it can't be used for this.)",
           "The centre direction is perpendicular to the road's edge line, seen from above on a map.",
           "Mark the centre of the curve on a map and draw a line to the car: that is the radial direction."]),

 step("Split the normal force into its two parts",
  f"N leans {sig(phi_deg)}° from vertical toward the centre. Draw a right triangle with N as the long side: the side next to the {sig(phi_deg)}° angle is vertical and equals [[N cos φ]]; the side opposite the angle is horizontal and equals [[N sin φ]]. Numbers: cos {sig(phi_deg)}° = {sig(c, 4)} and sin {sig(phi_deg)}° = {sig(s, 4)}, so the upward part is [[{sig(c * 100, 3)}%]] of N and the inward part is [[{sig(s * 100, 3)}%]] of N. These don't add to 100%: the parts are at right angles, so it is their squares that add up ({sig(c, 4)}² + {sig(s, 4)}² = 1).",
  r"N_z = \unknown{N}\cos\given{\varphi}, \qquad N_r = \unknown{N}\sin\given{\varphi}",
  what_if=[("If φ were 45°", "sin and cos are equal (0.707), so N would push up and inward equally hard."),
           ("If φ were 0°", "sin 0° = 0: the horizontal part vanishes. This is why a flat icy curve can't be taken at any speed."),
           ("If we mixed up sin and cos", f"we would claim {sig(c * 100, 3)}% of N points inward on a gentle {sig(phi_deg)}° bank. Sanity test: a nearly flat road should give almost no inward push, so the inward part must be the one with sin.")],
  measure=["A protractor on a scale drawing of the force arrows.",
           "A phone inclinometer gives φ; then sin φ and cos φ come from a calculator.",
           "Lean a ruler at φ from vertical and measure how far its top sits sideways and how far up from its bottom end: as fractions of the ruler length these are sin φ and cos φ."]),

 step("Vertical: up and down must balance",
  f"The car does not rise or sink, so its vertical acceleration is [[zero|given]]. Newton's second law vertically: (N cos φ) up minus (mg) down = m × 0. So N cos φ = mg, giving [[N = mg / cos φ = {sig(N, 4)} N|unknown]]. That is [[{sig(N_heavier_pct, 2)}% more|warn]] than the car's weight: the road has to push harder than on a flat road, because only part of its push points up.",
  r"\unknown{N}\cos\varphi - m g = 0 \;\Rightarrow\; \hl{N = \frac{m g}{\cos\varphi}} = " + sig(N, 4) + r"\ \text{N}",
  what_if=[(f"If φ were 30°", f"N = mg/cos 30° = {sig(N_30, 4)} N, which is {sig((1 / math.cos(phi30) - 1) * 100, 3)}% above the weight."),
           ("If the road were flat (φ = 0)", f"N = mg = {sig(m * g, 4)} N exactly, as when parked."),
           (f"If the car were twice as heavy ({sig(2 * m)} kg)", f"N would double to {sig(2 * N, 4)} N. N is proportional to m.")],
  measure=["Load cells (force sensors) under the tyres on a test track read N directly.",
           f"A passenger sitting on a bathroom scale would read about {sig(N_heavier_pct, 2)}% more than at rest, since the seat pushes harder too.",
           "Suspension-height sensors: the springs compress more when N is larger (spring force = stiffness × compression)."],
  note="This uses the vertical acceleration being zero, which is true only while the car stays at the same height on the bank."),

 step("Radial: the inward push supplies the turning",
  f"Along the radial axis the acceleration is v²/r toward the centre. The only force with a part in that direction is [[N sin φ|law]] (gravity is vertical, so it has no radial part). Newton's second law: N sin φ = m v²/r. With our N, the inward push is {sig(N, 4)} × {sig(s, 4)} = [[{sig(have, 4)} N]]. That one number decides how fast the car can go.",
  r"\law{\sum F_r = m a_r}: \quad \unknown{N}\sin\varphi = m\,\frac{\unknown{v}^2}{r}",
  what_if=[("If we forgot that N also has to hold the car up", "we might think any speed works by choosing N. But step 5 already fixed N = mg/cos φ, so the inward push is fixed too."),
           (f"If the car were twice as heavy", f"the inward push doubles to {sig(2 * have, 4)} N, but m v²/r also doubles. The two sides grow together."),
           ("If the road were flat", "sin 0 = 0, so the left side is 0, and the only solution is v = 0.")],
  measure=["An accelerometer held with its axis truly horizontal (levelled, not tilted with the car) reads v²/r; times the mass that is the net inward force. A phone lying on the tilted floor would instead read about 0 sideways here.",
           "On a test rig, a force sensor mounted parallel to the ground under the wheel reads the horizontal part of N.",
           "Compute it from the measured speed: m v²/r with a speed from GPS and r from a map."]),

 step("Divide the two equations: the mass disappears",
  f"Dividing the radial equation by the vertical one cancels [[N]] (unknown) and [[m]] together: sin φ / cos φ = (v²/r) / g, so [[tan φ = v²/(r g)|law]]. Solving: v = √(r g tan φ) = √({sig(r)} × {sig(g)} × {sig(t, 4)}) = [[{sig(v, 4)} m/s|unknown]], about [[{sig(kmh(v), 3)} km/h]].",
  r"\frac{N\sin\varphi}{N\cos\varphi} = \frac{m v^2/r}{m g} \;\Rightarrow\; \hl{\unknown{v} = \sqrt{r\,g\tan\varphi}} = " + sig(v, 4) + r"\ \text{m/s}",
  what_if=[(f"If r were doubled to {sig(2 * r)} m", f"v grows by √2 to {sig(v_2r, 4)} m/s ({sig(kmh(v_2r), 3)} km/h), not double, because r sits inside a square root."),
           ("If φ were 30° or 45°", f"v = {sig(v_30, 4)} m/s or {sig(v_45, 4)} m/s. Steeper banks allow faster safe speeds. With φ = 5° it would be only {sig(v_5, 3)} m/s."),
           ("If the mass changed to any value", f"v stays {sig(v, 4)} m/s. A truck and a bicycle need the same speed on this icy bank. On the Moon (g = 1.62 m/s²) it would be {sig(v_moon, 3)} m/s.")],
  measure=["Drive round on a test track at the speed where the car neither drifts up nor down, and read the speedometer.",
           "Time one full lap of the circle: v = 2πr ÷ lap time.",
           "Use a radar gun aimed along the car's direction of travel (from a point ahead of it on the curve's tangent). Not from the centre: there the car moves across the line of sight and the radar would read about 0."],
  note="This single speed works only on perfectly frictionless ice. With grip, a band of speeds around it is safe."),

 step("Too fast or too slow: which way does it slide?",
  f"At the special speed the tilted push gives exactly the inward force needed. At [[{sig(v_fast)} m/s|warn]] the turn needs m v²/r = {sig(need_fast, 4)} N inward, but the push that also holds the car up gives only {sig(have, 4)} N: not enough, so the car [[slides up the bank|warn]] (outward). At [[{sig(v_slow)} m/s|warn]] only {sig(need_slow, 4)} N is needed, so the extra pushes it [[down the bank|warn]] (inward).",
  r"v > \sqrt{r g\tan\varphi}:\ \text{up the bank}, \qquad v < \sqrt{r g\tan\varphi}:\ \text{down the bank}",
  what_if=[(f"At {sig(v_fast)} m/s, simulated on the frictionless bank for 4 s", f"the car drifts outward; within those 4 s it climbs as much as {sig(rise_fast, 2)} m higher up the bank."),
           (f"At {sig(v_slow)} m/s, simulated the same way", f"it drifts inward; within those 4 s it sinks as much as {sig(drop_slow, 2)} m lower down the bank."),
           ("If the car were parked (v = 0)", "it would slide straight down the icy bank, like a block on a frictionless ramp.")],
  measure=["Watch the tyre track on snow: a line drifting toward the outer edge means too fast.",
           "Mark the car's height on the bank with stakes and film it.",
           "Compare the speedometer reading with √(r g tan φ) computed from map and inclinometer."],
  note="The simulation treats the car as a sliding point on a frictionless cone-shaped surface; a real car would also have tyre and steering effects."),

 step("Check with tilted axes: same answer",
  f"Now redo it with axes along the slope and perpendicular to it. The outer edge is higher, so 'down the slope' points [[toward the centre and down]]. Along that direction only gravity has a part, mg sin φ (N is perpendicular to the road). The acceleration's part along it is (v²/r) cos φ. So mg sin φ = m (v²/r) cos φ, which again gives [[tan φ = v²/(r g)|law]] and v = [[{sig(v_tilt, 4)} m/s]]. Perpendicular to the road: N − mg cos φ = m (v²/r) sin φ, giving N = [[{sig(N_tilt, 4)} N]]. [[Identical|given]].",
  r"m g\sin\varphi = m\frac{v^2}{r}\cos\varphi \;\Rightarrow\; v=" + sig(v_tilt, 4) + r"\ \text{m/s}; \quad N = mg\cos\varphi + m\frac{v^2}{r}\sin\varphi = " + sig(N_tilt, 4) + r"\ \text{N}",
  what_if=[("If we used tilted axes but set the acceleration to zero along the slope", "we'd conclude mg sin φ = 0, i.e. no bank at all. That's the classic mistake: the car does accelerate, toward the centre, which has a part along the slope."),
           ("If we used tilted axes and forgot the acceleration's part into the slope", f"we'd get N = mg cos φ = {sig(m * g * c, 4)} N instead of {sig(N, 4)} N, {sig((N - m * g * c) / N * 100, 2)}% too small.")],
  measure=["Draw both axis sets on the same force diagram and compare the projections with a protractor.",
           "Check numerically: the two methods must give the same v to every digit, as they do here.",
           "Sanity limit: at φ = 0 both methods give v = 0 and N = mg."],
  note="Choice of axes never changes the physics; it only changes how much algebra you do."),
]

exercise(
 "05-banked-turn", 5, "The banked icy turn", "Circular motion",
 "11.2 Worked Example: Car on a Banked Turn",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-3-circular-motion/11-2-worked-example-car-on-a-banked-turn/",
 "A car of mass m drives round a curve of radius r whose road surface is tilted (banked) at angle φ. The road is covered in ice, so there is no friction at all. At what speed can the car round the curve without sliding up or down the bank?",
 [("r", "radius of the curve", f"{sig(r)} m (our example)"),
  ("φ", "bank angle of the road", f"{sig(phi_deg)}° (our example)"),
  ("m", "mass of the car", f"{sig(m)} kg (our example; it cancels)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"v = \sqrt{r\,g\tan\varphi} = " + sig(v, 4) + r"\ \text{m/s}\ (\approx " + sig(kmh(v), 3) + r"\ \text{km/h}), \quad N = \frac{mg}{\cos\varphi}",
 f"MIT also uses horizontal-radial and vertical axes and reaches v = √(r g tan φ), with faster cars sliding up and slower ones sliding down; our {sig(v, 3)} m/s is that formula with our example numbers, confirmed by tilted axes and by a numerical simulation.",
)
