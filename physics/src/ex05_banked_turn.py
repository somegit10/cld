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
dt_demo = 0.01                                   # s, a short time used to illustrate the turning velocity
extra_perp = m * a_c * s                         # how much N exceeds mg cos(phi)
check(m * g * c + extra_perp, N, "mg cos(phi) + m a sin(phi) = mg / cos(phi)")
along_g = m * g * s                              # gravity's part down the slope
need_along_slow = m * v_slow ** 2 / r * c        # down-slope force a circle at v_slow needs

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
W = [
 [why("Why is a car going round a curve at steady speed accelerating at all?",
      "Acceleration is the rate of change of velocity, and velocity is an arrow: it has a size (the speed) and a direction.",
      "On a circle the car always moves along the tangent, the line that just touches the circle where the car is.",
      "As the car goes round, its position on the circle changes, so the tangent there points a different way.",
      f"So the velocity arrow keeps turning, even though its length stays {sig(v, 4)} m/s.",
      "An arrow that turns is a changing arrow: the velocity a moment later minus the velocity now is not zero.",
      "A velocity that changes, in size or in direction, is by definition an acceleration.",
      root="def-acceleration"),
  why("Why does that acceleration point at the centre, not outward?",
      "The speed is not changing, so the acceleration has no part along the direction of motion.",
      "A part along the motion would speed the car up; a part against it would slow the car down.",
      "So the acceleration is at right angles to the velocity.",
      "The car stays in a horizontal plane, so the acceleration has no part sticking out of that plane either.",
      "In that plane, the direction at right angles to the tangent is along the radius.",
      "The velocity arrow turns toward the inside of the curve, so its change points inward, toward the centre.",
      root="math"),
  why("Why is the size of that acceleration v²/r?",
      f"In a short time, say {sig(dt_demo)} s, the car travels an arc of length v × time = {sig(v * dt_demo, 3)} m.",
      f"That arc turns it through an angle (in radians) of arc ÷ radius = {sig(v * dt_demo / r, 3)}.",
      "The velocity stays along the tangent, so the velocity arrow turns through that same angle.",
      "When an arrow of length v turns through a small angle, its tip moves about v × angle, and that is the change in velocity.",
      "So the change in velocity is v × (v × time ÷ r) = (v²/r) × time.",
      f"Dividing by the time gives the rate of change: v²/r = {sig(v, 4)}² ÷ {sig(r)} = {sig(a_c, 4)} m/s².",
      "The 'about' becomes exact as the time shrinks to zero: that limit is what a derivative is.",
      root="math-calculus"),
  why("Why is the acceleration horizontal, and not along the tilted road?",
      "The problem says the car stays at the same height on the bank.",
      "So its height never changes, which means its vertical velocity is zero at every moment.",
      "A vertical velocity that is always zero never changes, so the vertical acceleration is zero too.",
      "The circle the car traces therefore lies in a horizontal plane, with its centre at the car's height.",
      "The acceleration points from the car to that centre, which is a horizontal line.",
      "The tilted road surface only supports the car; it is not the plane the car moves in.",
      root="def-acceleration"),
  why("Why is there no outward 'centrifugal' force in our analysis, even though passengers on a turning car feel pushed outward?",
      "Because we analyse from the ground, and seen from the ground every force on the car must be exerted by something: in our model only the Earth and the road act on it, and neither pulls it outward.",
      "What a passenger feels as 'outward' is their own body tending to keep going in a straight line while the car turns inward under them.",
      "A body tends to keep going straight because, with no net force on it, it keeps moving in a straight line at constant speed.",
      "So to turn with the car the passenger needs an inward push from the car. On a flat road that comes sideways, from the seat's grip or the door, and being pushed inward by the door feels like being thrown outward against it.",
      f"On this bank at exactly the design speed, the tilted seat supplies the inward push by pressing at right angles to itself, so the passenger feels pressed into the seat (about {sig(N_heavier_pct, 2)}% harder than when parked on flat ground), not slid toward the door.",
      "(Someone who analyses from the car's own turning frame adds an outward 'centrifugal' term as bookkeeping, because that frame is not inertial; it has no physical source, and we do not use that frame here.)",
      root="newton1")],
 [why("Why are gravity and the normal force the only two forces?",
      "A force on the car comes either from something touching it or from a pull acting at a distance.",
      "The only thing touching the car is the road (we ignore the air: at this speed its drag is expected to be well under 1% of the car's weight).",
      "A road can push in two ways: across its surface (the normal force) and along it (friction).",
      "On the ice we assume the along-the-surface part is zero, so the road gives one force, N.",
      "The only pull at a distance that matters is Earth's gravity; the car carries no significant overall electric charge, so electric pulls on it are negligible.",
      "Ignoring the air and setting the friction to exactly zero are choices we make to keep the problem exact.",
      root="model"),
  why(f"Why does gravity pull on the car with mg = {sig(m * g, 4)} N?",
      f"If the road vanished, gravity would be the only force and the car would fall with acceleration g = {sig(g)} m/s².",
      "Newton's second law says force = mass × acceleration, so that pull must be m × g.",
      f"With m = {sig(m)} kg: {sig(m)} × {sig(g)} = {sig(m * g, 4)} N.",
      "The pull is the same whether the car falls or sits on a road, because gravity depends on mass and place, not on what else touches the car.",
      "It is proportional to mass because every object, heavy or light, falls with the same g.",
      "That every mass falls with the same g is a measured fact.",
      root="gravity-g"),
  why("Why does the normal force point at right angles to the road surface?",
      "'Normal' means perpendicular: N is the part of the road's push that stops the car sinking into the surface.",
      "When the car presses on the road, the road's surface atoms are pushed very slightly closer together.",
      "Squashed atoms push back, and the squashing here is across the surface, so the push-back is across it, at right angles.",
      "Any push along the surface would be a separate part, which we call friction.",
      "On frictionless ice that along-the-surface part is zero, so the whole push is perpendicular.",
      "Atoms resist being squashed because of electric repulsion between their electrons and the Pauli exclusion principle.",
      root="contact-em"),
  why(f"Why is N tilted by exactly φ = {sig(phi_deg)}° from vertical?",
      f"The road surface is tilted φ = {sig(phi_deg)}° from horizontal.",
      "N is at 90° to the road surface.",
      "The vertical is at 90° to the horizontal.",
      "Turning a line by some angle turns the line at right angles to it by the same angle.",
      f"So the road's perpendicular is turned {sig(phi_deg)}° from the horizontal's perpendicular, which is the vertical.",
      "Rotating two lines together keeps the angle between them unchanged: a fact of geometry.",
      root="math"),
  why("Why may we treat the icy road as giving no friction at all?",
      "Because on ice the friction is small compared with the normal force, and the problem replaces 'small' with exactly zero.",
      "It is small because ice's surface is slippery, so the grip between tyre and road, which on dry asphalt is strong, is weak.",
      "Small is not zero: commonly quoted values for car tyres on ice are roughly 0.05 to 0.2 of the normal force, lowest for wet ice near 0 °C (dry asphalt is nearer 0.7 or more).",
      "Exactly why ice is so slippery is still being researched; a thin, water-like layer at the surface is thought to play a large part.",
      "Setting friction to exactly zero is a choice: it leaves only one speed that works, which makes the problem sharp and exactly solvable. With real ice friction there would be a small range of workable speeds instead.",
      root="model")],
 [why("Why are we free to choose any pair of axes?",
      "Forces and accelerations are arrows; they exist before we draw any axes.",
      "Newton's second law, net force = m × acceleration, is a statement about those arrows.",
      "If two arrows are equal, their parts along any direction are equal too.",
      "So splitting both sides along any two perpendicular directions gives two true equations.",
      "Different axes just give different, equivalent pairs of equations with the same solution.",
      "Axes are labels we choose, not features of the road.",
      root="def-coordinates"),
  why("Why does the vertical equation have exactly zero on the acceleration side?",
      "From step 1, the acceleration is horizontal, pointing at the centre.",
      "The part of an arrow along a direction is its length × cos(angle between them).",
      "A horizontal arrow is at 90° to the vertical.",
      "cos 90° = 0, so the acceleration's vertical part is zero.",
      "So the vertical equation reads (forces up) − (forces down) = m × 0.",
      "That leaves only one unknown, N, in it, which is why this axis choice is convenient.",
      root="math"),
  why("Why do tilted axes put a piece of the acceleration on both axes?",
      f"The acceleration is horizontal, {sig(a_c, 4)} m/s², toward the centre.",
      f"Axes along and across the slope are turned {sig(phi_deg)}° from horizontal and vertical.",
      f"So the acceleration makes an angle of {sig(phi_deg)}° with the along-slope axis and {sig(90 - phi_deg)}° with the across-slope axis.",
      f"Its parts are {sig(a_c, 4)} × cos {sig(phi_deg)}° = {sig(a_c * c, 3)} m/s² and {sig(a_c, 4)} × sin {sig(phi_deg)}° = {sig(a_c * s, 3)} m/s².",
      f"Neither is zero, because for any angle strictly between 0° and 90° both sin and cos are non-zero.",
      "So both tilted-axis equations contain v²/r, and the unknowns are tangled together in both.",
      root="math")],
 [why("Why is the vertical part of N equal to N cos φ?",
      "Draw N as the long side (hypotenuse) of a right triangle whose other two sides are vertical and horizontal.",
      f"The angle between N and the vertical side is φ = {sig(phi_deg)}° (step 2).",
      "In a right triangle, cos of an angle is defined as (side next to the angle) ÷ (long side).",
      "The side next to φ is the vertical one.",
      "So vertical side = long side × cos φ = N cos φ.",
      f"Here cos {sig(phi_deg)}° = {sig(c, 4)}, so the upward part is {sig(c * 100, 3)}% of N.",
      root="math"),
  why("Why is the horizontal part N sin φ, and why does it point toward the centre?",
      "In the same triangle, sin φ is defined as (side opposite the angle) ÷ (long side).",
      "The side opposite φ is the horizontal one, so it equals N sin φ.",
      f"sin {sig(phi_deg)}° = {sig(s, 4)}, so the sideways part is {sig(s * 100, 3)}% of N.",
      "The road is banked with its outer edge higher than its inner edge.",
      "A line perpendicular to such a surface leans toward the low side, the inner edge.",
      "The inner edge is on the centre's side, so N's sideways part points toward the centre.",
      root="math"),
  why(f"Why don't {sig(c * 100, 3)}% and {sig(s * 100, 3)}% add up to 100%?",
      "Simple adding works only for arrows pointing the same way.",
      "These two parts point at right angles to each other.",
      "Arrows at right angles combine by Pythagoras: (N cos φ)² + (N sin φ)² = N², so it is the squares (cos²φ + sin²φ = 1), not the percentages, that add up to the whole.",
      "Adding the lengths would overcount, because going along one part and then the other is a detour around two sides of a triangle, and the direct arrow (the long side) is shorter than that detour.",
      "Pythagoras' theorem is proved from the geometry of flat space, for example by fitting four copies of the triangle into a square and counting area two ways.",
      root="math")],
 [why("Why must the vertical forces cancel?",
      "The car stays at the same height, so its vertical acceleration is zero (step 1).",
      "Newton's second law along the vertical: (net vertical force) = m × (vertical acceleration).",
      "m × 0 = 0, so the net vertical force is zero.",
      "The forces with vertical parts are N cos φ (up) and the whole of mg (down), since gravity points straight down.",
      "So N cos φ − mg = 0, which means N cos φ = mg.",
      root="newton2"),
  why("Why is N = mg / cos φ here, bigger than mg, and not mg cos φ as for a block on a ramp?",
      "Only the vertical part of N, N cos φ, holds the car up.",
      "cos φ is less than 1 for any tilt, so that part is smaller than N itself.",
      "For the smaller part to equal mg, N must be bigger than mg: N = mg / cos φ.",
      "For a block resting or sliding on a ramp, the acceleration has no part across the ramp, and that gives N = mg cos φ.",
      f"Here the acceleration is horizontal, and it has a part across the road, a sin φ = {sig(a_c * s, 3)} m/s², pointing out of the road surface.",
      f"So the road must push harder than mg cos φ by m a sin φ = {sig(extra_perp, 4)} N: {sig(m * g * c, 5)} + {sig(extra_perp, 4)} = {sig(N, 5)} N.",
      "Both ways of writing it come from the same Newton's second law, applied to an acceleration that is not zero across the road.",
      root="newton2"),
  why(f"Why is N {sig(N_heavier_pct, 2)}% more than the car's weight?",
      "Dividing N = mg / cos φ by mg gives N / mg = 1 / cos φ.",
      f"1 / cos {sig(phi_deg)}° = 1 / {sig(c, 4)} = {sig(1 / c, 4)}.",
      f"So N is {sig(N_heavier_pct, 2)}% bigger than mg.",
      "The extra appears because only the upward part of a leaning push holds the car up.",
      "The more the push leans, the smaller its upward share, so the bigger the whole push must be.",
      "A leaning push's upward share is its size × cos(lean), because the upward share is the side next to the lean angle in the right triangle (step 4); cos is less than 1 for any lean, and smaller for a bigger lean.",
      root="math")],
 [why("Why has gravity no part along the radial (horizontal) axis?",
      "Our radial axis is horizontal.",
      "Horizontal means at right angles to vertical.",
      "Vertical is defined as the direction a plumb line hangs.",
      "A hanging plumb bob is held only by its string and by gravity, so at rest the string must line up with gravity to cancel it.",
      "So 'vertical' is, by our definition, exactly the direction of gravity.",
      "An arrow along the vertical has zero part along any horizontal direction.",
      root="def-coordinates"),
  why("Why must the inward force equal m v²/r?",
      "Newton's second law along the radial axis: net radial force = m × radial acceleration.",
      "The radial acceleration is v²/r toward the centre (step 1).",
      "The only force with a radial part is N sin φ (gravity has none).",
      "So N sin φ = m v²/r.",
      "There is no extra outward 'centrifugal' term, because from the ground nothing pushes the car outward.",
      "The net inward force does not speed the car up; it turns the direction of its velocity.",
      root="newton2"),
  why(f"Why is the inward push fixed at {sig(have, 4)} N rather than adjustable?",
      "N was already fixed by the vertical balance: N = mg / cos φ.",
      "So its inward part is N sin φ = mg sin φ / cos φ = mg tan φ.",
      f"Numbers: {sig(m * g, 4)} × {sig(t, 4)} = {sig(have, 4)} N.",
      "A bigger or smaller N would make the car rise or sink, breaking the vertical balance.",
      "A frictionless road can only push at right angles to itself, so it has no other way to add inward force.",
      "That 'no friction' condition is the assumption that fixes everything.",
      root="model")],
 [why("Why are we allowed to divide one equation by the other?",
      "Both equations are true: in each, the left side equals the right side.",
      "If a = b and c = d, and c is not zero, then a ÷ c = b ÷ d.",
      "Here c = N cos φ and d = mg are not zero: the car has weight and the road holds it up.",
      "Dividing equal quantities by equal non-zero quantities keeps them equal.",
      "So the ratio of left sides equals the ratio of right sides.",
      root="math"),
  why("Why does the mass cancel?",
      "m appears once on the right of each equation: m v²/r and m g.",
      "In the ratio (m v²/r) ÷ (m g), the m on top and bottom divide to 1.",
      "Physically: a heavier car needs more inward force, in proportion to its mass (F = ma).",
      "But it also gets more inward force, because its weight is bigger, so N and N sin φ are bigger in proportion to its mass.",
      "Both grow in step with the mass, so their ratio does not change.",
      "That weight is proportional to mass, with the same g for all objects, is a measured fact (the equivalence principle).",
      root="gravity-g"),
  why("Why is sin φ ÷ cos φ equal to tan φ?",
      "In a right triangle, sin φ = opposite ÷ long side and cos φ = adjacent ÷ long side.",
      "Dividing: (opposite ÷ long side) ÷ (adjacent ÷ long side).",
      "The long side appears in both and cancels.",
      "That leaves opposite ÷ adjacent.",
      f"tan φ is defined as opposite ÷ adjacent; tan {sig(phi_deg)}° = {sig(t, 4)}.",
      root="math"),
  why(f"Why is the speed {sig(v, 4)} m/s, about {sig(kmh(v), 3)} km/h?",
      "From tan φ = v²/(r g), multiply both sides by r g: v² = r g tan φ.",
      f"v² = {sig(r)} × {sig(g)} × {sig(t, 4)} = {sig(v * v, 4)} m²/s².",
      f"The square root is {sig(v, 4)} m/s; we keep the positive root because a speed is a size.",
      f"1 m/s = {sig(kmh(1))} km/h, because 1 km = 1000 m and 1 h = 3600 s, and 3600 ÷ 1000 = {sig(kmh(1))}.",
      f"So {sig(v, 4)} m/s × {sig(kmh(1))} = {sig(kmh(v), 3)} km/h.",
      root="math")],
 [why(f"Why does a car going too fast ({sig(v_fast)} m/s) drift up the bank?",
      f"To follow this circle at {sig(v_fast)} m/s it would need m v²/r = {sig(need_fast, 4)} N of inward force.",
      f"Held at its height, the road supplies only {sig(have, 4)} N inward.",
      "With less inward force than the circle needs, the path bends less sharply than the circle.",
      "A path that bends less than the circle runs outside it, to a larger radius.",
      "On this bank a larger radius is higher up the slope, because the outer edge is higher.",
      "No outward force is involved: the car is simply not pulled inward hard enough, and the rate a path bends is set by the inward force ÷ mass.",
      root="newton2"),
  why(f"Why does a car going too slowly ({sig(v_slow)} m/s) drift down the bank?",
      f"At {sig(v_slow)} m/s the circle needs only {sig(need_slow, 4)} N inward.",
      f"If the car stayed at this height, N would still have to be mg / cos φ, with an inward part of {sig(have, 4)} N.",
      "That is more inward force than the circle needs.",
      "So the path bends more sharply than the circle and curves inside it, to a smaller radius.",
      "A smaller radius on this bank is lower down the slope.",
      f"Same story along the slope: gravity pulls down-slope with {sig(along_g, 4)} N, but the circle needs only {sig(need_along_slow, 4)} N down-slope; the rest speeds the car down the bank.",
      root="newton2"),
  why("Why does a parked car (v = 0) slide straight down?",
      "At v = 0 there is no circle to follow, so no inward force is needed.",
      f"Along the slope, only gravity has a part: mg sin φ = {sig(along_g, 4)} N down the slope.",
      "N is at right angles to the road, so it has no part along the slope to cancel that.",
      "On frictionless ice, nothing else can push up the slope.",
      "An unbalanced force gives an acceleration in its direction: down the slope.",
      root="newton2")],
 [why("Why does 'down the slope' point toward the centre (and down)?",
      "Going down the slope means going from the higher outer edge toward the lower inner edge.",
      "The outer edge is higher because the curve is banked that way (that is what makes N lean toward the centre, as it must for the car to turn).",
      "The inner edge is nearer the centre.",
      "So the down-slope direction has a horizontal part toward the centre and a vertical part downward.",
      "That is a statement about the geometry of a tilted plane.",
      root="math"),
  why(f"Why does only gravity have a part along the slope, equal to mg sin φ = {sig(along_g, 4)} N?",
      "N is at right angles to the road, and there is no friction (step 2).",
      "An arrow at 90° to the road has zero part along it, since cos 90° = 0.",
      f"Gravity points straight down; the down-slope direction is {sig(phi_deg)}° below horizontal, so it makes {sig(90 - phi_deg)}° with straight down.",
      f"Gravity's part along it is mg cos {sig(90 - phi_deg)}° = mg sin {sig(phi_deg)}°.",
      "cos(90° − φ) = sin φ because the two sharp angles of a right triangle add to 90°, so the side next to one is opposite the other.",
      f"Numbers: {sig(m * g, 4)} × {sig(s, 4)} = {sig(along_g, 4)} N.",
      root="math"),
  why("Why is the acceleration's part along the slope (v²/r) cos φ, and not zero?",
      "The acceleration is horizontal, toward the centre, of size v²/r.",
      f"The down-slope direction tilts {sig(phi_deg)}° below horizontal, also toward the centre.",
      "So the angle between the acceleration and the down-slope axis is φ.",
      "Part along an axis = size × cos(angle), giving (v²/r) cos φ.",
      f"It is not zero ({sig(a_c * c, 3)} m/s²) because the car is turning; setting it to zero would describe a car with no acceleration.",
      "With zero there, the equation would read mg sin φ = 0, which is true only for a flat road: the classic tilted-axis mistake.",
      root="math"),
  why("Why does the across-the-road equation give N = mg cos φ + m (v²/r) sin φ?",
      "Across the road, the forces are N (out of the surface) and gravity's part mg cos φ (into the surface).",
      f"The horizontal acceleration has a part across the road, (v²/r) sin φ = {sig(a_c * s, 3)} m/s², pointing out of the surface.",
      "Newton's second law across the road: N − mg cos φ = m (v²/r) sin φ.",
      f"So N = {sig(m * g * c, 5)} + {sig(extra_perp, 4)} = {sig(N_tilt, 5)} N.",
      "That matches mg / cos φ from step 5, as it must.",
      "Using N = mg cos φ here would quietly assume zero acceleration across the road, which is false for a turning car.",
      root="newton2"),
  why("Why must both axis choices give identical answers?",
      "Each axis choice measures the same two arrows (net force and m × acceleration) along different directions.",
      "If two arrows are equal, their parts along every direction are equal.",
      "Two perpendicular directions are enough to pin down an arrow in a plane.",
      "So any pair of perpendicular axes leads to equations with the same solution.",
      f"Here both give {sig(v, 4)} m/s and {sig(N, 4)} N.",
      "Rotating the axes only relabels directions, and labels cannot change what the car does.",
      root="def-coordinates")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Picture the motion: a horizontal circle",
  f"The car goes round a curve of [[radius r = {sig(r)} m|given]], staying at the same height. So it moves on a [[flat, horizontal circle]]. Anything moving on a circle at steady speed is [[accelerating toward the centre|law]], with size v²/r, even though its speed never changes, because the [[direction]] of its velocity keeps turning. That centre is level with the car, so the acceleration is [[horizontal]], not along the tilted road.",
  r"\law{a_\text{centre} = \dfrac{v^2}{r}} \quad \text{(horizontal, pointing at the centre)}",
  what_if=[("If the road were straight (r → ∞)", "v²/r → 0: no sideways acceleration is needed, so no sideways force is needed either. Ice would not be a problem."),
           (f"If the car went {sig(2 * v, 3)} m/s (double the speed we will find) on the same curve", f"the needed acceleration would be 4 times bigger: {sig(a_c_at_double_v)} m/s² instead of {sig(a_c)} m/s², because v is squared."),
           (f"If r were halved to {sig(r / 2)} m at the same speed", f"the needed acceleration would double to {sig(2 * a_c)} m/s². Tight curves need more inward push.")],
  measure=["Get r from a map: trace the curve and fit a circle; its radius is r.",
           "On a FLAT road, a phone lying flat in the car reads v²/r on its sideways axis. (On this bank, a phone lying on the tilted floor would read about 0 sideways at the design speed: the road's push is straight 'up' through the seat.)",
           "Measure the chord length C across the curve and the bulge height h in the middle: r = C²/(8h) + h/2."],
  note="We treat the car as a point and the speed as steady, as MIT does."),

 step_w("List every force: only two",
  f"Two things touch or pull the car. [[Gravity|given]] pulls straight down with mg = {sig(m)} × {sig(g)} = [[{sig(m * g, 4)} N]] (our {sig(m)} kg car). The road pushes with the [[normal force N|unknown]], which always points [[perpendicular to the road surface]], so it is tilted toward the centre by the bank angle [[φ = {sig(phi_deg)}°|given]]. The road is [[icy|warn]], so there is [[no friction]]: nothing pushes along the road surface.",
  r"\text{forces: } \given{m g}\ (\text{down}),\quad \unknown{N}\ (\perp \text{ road, tilted } \given{\varphi} \text{ from vertical})",
  what_if=[("If the road had friction", "a third force along the road surface would appear, and the car could go round at a whole range of speeds, not just one. Ice removes that freedom."),
           ("If the road were flat (φ = 0)", "N would point straight up. Then neither force has any horizontal part, so nothing could pull the car toward the centre: on flat ice it cannot turn at all."),
           (f"If the bank were steeper, φ = 30°", f"N would lean 30° from vertical instead of {sig(phi_deg)}°, giving a bigger horizontal share.")],
  measure=["Weigh the car on a truck scale (a weighbridge) to get mg.",
           "Measure φ with a phone's inclinometer app laid on the road surface.",
           "Use a 1 m spirit level held level, and measure the gap down to the road at its far end: tan φ = gap ÷ 1 m."],
  note="Why is N tilted by exactly φ from vertical? The road is tilted φ from horizontal, and N is at 90° to the road, so it is tilted φ from vertical."),

 step_w("Choose axes that match the acceleration",
  "We choose one axis [[horizontal, pointing at the centre (radial)|law]] and one [[vertical]]. The reason: the acceleration is entirely horizontal, so along the radial axis it is v²/r and along the vertical axis it is [[exactly zero]]. Many beginners tilt their axes along the slope, as for a block on a ramp. That is [[not wrong|warn]], but then the acceleration has parts along both tilted axes and the algebra gets messier.",
  r"\hat{r}: \text{ horizontal, toward centre}, \quad \hat{z}: \text{ up}, \qquad a_r = \tfrac{v^2}{r},\ a_z = 0",
  what_if=[("If we used axes along and perpendicular to the slope", f"the acceleration {sig(a_c)} m/s² would split into {sig(a_c * c)} m/s² along the slope and {sig(a_c * s)} m/s² perpendicular to the slope. Both equations would carry v²/r. The last step shows it still works."),
           ("If we pointed the radial axis outward instead of inward", "every radial quantity would flip sign: the acceleration would be −v²/r and N's horizontal part −N sin φ. The final speed would be exactly the same.")],
  measure=["Hang a plumb line (a weight on a string) from a post beside the road: it shows true vertical. (One hanging inside the car while it turns at the design speed would hang perpendicular to the road, tilted by φ, so it can't be used for this.)",
           "The centre direction is perpendicular to the road's edge line, seen from above on a map.",
           "Mark the centre of the curve on a map and draw a line to the car: that is the radial direction."]),

 step_w("Split the normal force into its two parts",
  f"N leans {sig(phi_deg)}° from vertical toward the centre. Draw a right triangle with N as the long side: the side next to the {sig(phi_deg)}° angle is vertical and equals [[N cos φ]]; the side opposite the angle is horizontal and equals [[N sin φ]]. Numbers: cos {sig(phi_deg)}° = {sig(c, 4)} and sin {sig(phi_deg)}° = {sig(s, 4)}, so the upward part is [[{sig(c * 100, 3)}%]] of N and the inward part is [[{sig(s * 100, 3)}%]] of N. These don't add to 100%: the parts are at right angles, so it is their squares that add up ({sig(c, 4)}² + {sig(s, 4)}² = 1).",
  r"N_z = \unknown{N}\cos\given{\varphi}, \qquad N_r = \unknown{N}\sin\given{\varphi}",
  what_if=[("If φ were 45°", "sin and cos are equal (0.707), so N would push up and inward equally hard."),
           ("If φ were 0°", "sin 0° = 0: the horizontal part vanishes. This is why a flat icy curve can't be taken at any speed."),
           ("If we mixed up sin and cos", f"we would claim {sig(c * 100, 3)}% of N points inward on a gentle {sig(phi_deg)}° bank. Sanity test: a nearly flat road should give almost no inward push, so the inward part must be the one with sin.")],
  measure=["A protractor on a scale drawing of the force arrows.",
           "A phone inclinometer gives φ; then sin φ and cos φ come from a calculator.",
           "Lean a ruler at φ from vertical and measure how far its top sits sideways and how far up from its bottom end: as fractions of the ruler length these are sin φ and cos φ."]),

 step_w("Vertical: up and down must balance",
  f"The car does not rise or sink, so its vertical acceleration is [[zero|given]]. Newton's second law vertically: (N cos φ) up minus (mg) down = m × 0. So N cos φ = mg, giving [[N = mg / cos φ = {sig(N, 4)} N|unknown]]. That is [[{sig(N_heavier_pct, 2)}% more|warn]] than the car's weight: the road has to push harder than on a flat road, because only part of its push points up.",
  r"\unknown{N}\cos\varphi - m g = 0 \;\Rightarrow\; \hl{N = \frac{m g}{\cos\varphi}} = " + sig(N, 4) + r"\ \text{N}",
  what_if=[(f"If φ were 30°", f"N = mg/cos 30° = {sig(N_30, 4)} N, which is {sig((1 / math.cos(phi30) - 1) * 100, 3)}% above the weight."),
           ("If the road were flat (φ = 0)", f"N = mg = {sig(m * g, 4)} N exactly, as when parked."),
           (f"If the car were twice as heavy ({sig(2 * m)} kg)", f"N would double to {sig(2 * N, 4)} N. N is proportional to m.")],
  measure=["Load cells (force sensors) under the tyres on a test track read N directly.",
           f"A passenger sitting on a bathroom scale would read about {sig(N_heavier_pct, 2)}% more than at rest, since the seat pushes harder too.",
           "Suspension-height sensors: the springs compress more when N is larger (spring force = stiffness × compression)."],
  note="This uses the vertical acceleration being zero, which is true only while the car stays at the same height on the bank."),

 step_w("Radial: the inward push supplies the turning",
  f"Along the radial axis the acceleration is v²/r toward the centre. The only force with a part in that direction is [[N sin φ|law]] (gravity is vertical, so it has no radial part). Newton's second law: N sin φ = m v²/r. With our N, the inward push is {sig(N, 4)} × {sig(s, 4)} = [[{sig(have, 4)} N]]. That one number decides how fast the car can go.",
  r"\law{\sum F_r = m a_r}: \quad \unknown{N}\sin\varphi = m\,\frac{\unknown{v}^2}{r}",
  what_if=[("If we forgot that N also has to hold the car up", "we might think any speed works by choosing N. But step 5 already fixed N = mg/cos φ, so the inward push is fixed too."),
           (f"If the car were twice as heavy", f"the inward push doubles to {sig(2 * have, 4)} N, but m v²/r also doubles. The two sides grow together."),
           ("If the road were flat", "sin 0 = 0, so the left side is 0, and the only solution is v = 0.")],
  measure=["An accelerometer held with its axis truly horizontal (levelled, not tilted with the car) reads v²/r; times the mass that is the net inward force. A phone lying on the tilted floor would instead read about 0 sideways here.",
           "On a test rig, a force sensor mounted parallel to the ground under the wheel reads the horizontal part of N.",
           "Compute it from the measured speed: m v²/r with a speed from GPS and r from a map."]),

 step_w("Divide the two equations: the mass disappears",
  f"Dividing the radial equation by the vertical one cancels [[N]] (unknown) and [[m]] together: sin φ / cos φ = (v²/r) / g, so [[tan φ = v²/(r g)|law]]. Solving: v = √(r g tan φ) = √({sig(r)} × {sig(g)} × {sig(t, 4)}) = [[{sig(v, 4)} m/s|unknown]], about [[{sig(kmh(v), 3)} km/h]].",
  r"\frac{N\sin\varphi}{N\cos\varphi} = \frac{m v^2/r}{m g} \;\Rightarrow\; \hl{\unknown{v} = \sqrt{r\,g\tan\varphi}} = " + sig(v, 4) + r"\ \text{m/s}",
  what_if=[(f"If r were doubled to {sig(2 * r)} m", f"v grows by √2 to {sig(v_2r, 4)} m/s ({sig(kmh(v_2r), 3)} km/h), not double, because r sits inside a square root."),
           ("If φ were 30° or 45°", f"v = {sig(v_30, 4)} m/s or {sig(v_45, 4)} m/s. Steeper banks allow faster safe speeds. With φ = 5° it would be only {sig(v_5, 3)} m/s."),
           ("If the mass changed to any value", f"v stays {sig(v, 4)} m/s. A truck and a bicycle need the same speed on this icy bank. On the Moon (g = 1.62 m/s²) it would be {sig(v_moon, 3)} m/s.")],
  measure=["Drive round on a test track at the speed where the car neither drifts up nor down, and read the speedometer.",
           "Time one full lap of the circle: v = 2πr ÷ lap time.",
           "Use a radar gun aimed along the car's direction of travel (from a point ahead of it on the curve's tangent). Not from the centre: there the car moves across the line of sight and the radar would read about 0."],
  note="This single speed works only on perfectly frictionless ice. With grip, a band of speeds around it is safe."),

 step_w("Too fast or too slow: which way does it slide?",
  f"At the special speed the tilted push gives exactly the inward force needed. At [[{sig(v_fast)} m/s|warn]] the turn needs m v²/r = {sig(need_fast, 4)} N inward, but the push that also holds the car up gives only {sig(have, 4)} N: not enough, so the car [[slides up the bank|warn]] (outward). At [[{sig(v_slow)} m/s|warn]] only {sig(need_slow, 4)} N is needed, so the extra pushes it [[down the bank|warn]] (inward).",
  r"v > \sqrt{r g\tan\varphi}:\ \text{up the bank}, \qquad v < \sqrt{r g\tan\varphi}:\ \text{down the bank}",
  what_if=[(f"At {sig(v_fast)} m/s, simulated on the frictionless bank for 4 s", f"the car drifts outward; within those 4 s it climbs as much as {sig(rise_fast, 2)} m higher up the bank."),
           (f"At {sig(v_slow)} m/s, simulated the same way", f"it drifts inward; within those 4 s it sinks as much as {sig(drop_slow, 2)} m lower down the bank."),
           ("If the car were parked (v = 0)", "it would slide straight down the icy bank, like a block on a frictionless ramp.")],
  measure=["Watch the tyre track on snow: a line drifting toward the outer edge means too fast.",
           "Mark the car's height on the bank with stakes and film it.",
           "Compare the speedometer reading with √(r g tan φ) computed from map and inclinometer."],
  note="The simulation treats the car as a sliding point on a frictionless cone-shaped surface; a real car would also have tyre and steering effects."),

 step_w("Check with tilted axes: same answer",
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
