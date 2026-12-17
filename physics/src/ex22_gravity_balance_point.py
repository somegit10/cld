import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# Example numbers (ours, not MIT's: the original is symbolic). Earth and Moon, measured values.
G = 6.674e-11          # N m^2 / kg^2
m1 = 5.972e24          # kg, planet 1 (Earth)
m2 = 7.342e22          # kg, planet 2 (Moon)
d = 3.844e8            # m, mean centre-to-centre distance
m = 1000.0             # kg, the floating test body (a small spacecraft; our example)

r1, r2 = math.sqrt(m1), math.sqrt(m2)
x = d * r1 / (r1 + r2)                          # our closed form (step 6)
F1 = G * m * m1 / x ** 2                        # size of planet 1's pull at x
F2 = G * m * m2 / (d - x) ** 2                  # size of planet 2's pull at x
net = lambda X, mm=m, M1=m1, M2=m2, D=d: -G * mm * M1 / X ** 2 * (1 if X > 0 else -1) + G * mm * M2 / (D - X) ** 2 * (1 if X < D else -1)

# --- Check 1: the pulls really are equal at x (plug the answer back into the original condition)
check(F1, F2, "pulls equal at the balance point", rel=1e-12)

# --- Check 2 (independent route): bisection on the net force between the planets, never using the formula
lo, hi = 1.0, d - 1.0
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if net(mid) < 0:   # planet 1 wins -> balance point is further out
        lo = mid
    else:
        hi = mid
check(0.5 * (lo + hi), x, "bisection root vs closed form", rel=1e-9)

# --- Check 3: MIT's quadratic route. (m1 - m2) x^2 - 2 d m1 x + m1 d^2 = 0
A, B, C = (m1 - m2), -2 * d * m1, m1 * d ** 2
disc = B * B - 4 * A * C
x_minus = (-B - math.sqrt(disc)) / (2 * A)
x_plus = (-B + math.sqrt(disc)) / (2 * A)
x_mit_minus = d * (m1 - math.sqrt(m1 * m2)) / (m1 - m2)
x_mit_plus = d * (m1 + math.sqrt(m1 * m2)) / (m1 - m2)
check(x_minus, x_mit_minus, "quadratic formula vs MIT's minus root")
check(x_plus, x_mit_plus, "quadratic formula vs MIT's plus root")
check(x_mit_minus, x, "MIT minus root equals d*sqrt(m1)/(sqrt(m1)+sqrt(m2))")
check(x_mit_plus, d * r1 / (r1 - r2), "MIT plus root equals d*sqrt(m1)/(sqrt(m1)-sqrt(m2))")
# at the plus root the sizes match but both pulls point toward -i
F1p = G * m * m1 / x_plus ** 2
F2p = G * m * m2 / (x_plus - d) ** 2
check(F1p, F2p, "equal sizes at the spurious root")
net_plus = net(x_plus)
check(net_plus, -2 * F1p, "at the spurious root both pulls point toward -i")

# --- Check 4: limiting case m1 = m2 -> midpoint (formula), and bisection agrees
x_eq = d * 1 / (1 + 1)
lo, hi = 1.0, d - 1.0
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if net(mid, M2=m1) < 0: lo = mid
    else: hi = mid
check(0.5 * (lo + hi), x_eq, "equal masses: balance at the midpoint", rel=1e-9)

# Derived numbers for the walkthrough
frac = x / d
from_moon = d - x
ratio_mass = m1 / m2
ratio_dist = x / (d - x)
check(ratio_dist, math.sqrt(ratio_mass), "distance ratio = sqrt(mass ratio)")
g_here = G * m1 / x ** 2                     # acceleration each pull alone would give
g_surface = 9.8
F1_half = G * m * m1 / (x / 2) ** 2          # pull of planet 1 at half the distance
check(F1_half, 4 * F1, "halving distance quadruples the pull")

# what-ifs
x_moon4 = d * r1 / (r1 + math.sqrt(4 * m2))           # Moon 4x heavier
x_d2 = 2 * d * r1 / (r1 + r2)                          # distance doubled
check(x_d2, 2 * x, "doubling d doubles x")
m2_half_earth = m1 / 4                                  # planet 2 a quarter of planet 1
x_quarter = d * r1 / (r1 + math.sqrt(m2_half_earth))
check(x_quarter, 2 * d / 3, "mass ratio 4 -> two-thirds of the way")

# off the line: sideways part of the net pull at 1000 km off the axis above the balance point
h = 1.0e6
s1, s2 = math.hypot(x, h), math.hypot(d - x, h)
side = G * m * m1 / s1 ** 2 * (h / s1) + G * m * m2 / s2 ** 2 * (h / s2)   # both point back toward the line

# instability: nudge 1000 km toward the Moon / toward Earth
dx = 1.0e6
net_moonward = net(x + dx)       # positive = toward Moon
net_earthward = net(x - dx)      # negative = toward Earth
assert net_moonward > 0 and net_earthward < 0, "balance point should be unstable along the line"

# Spurious root numbers
beyond = x_plus - d

# L1 (Earth-Moon rotating frame, circular restricted three-body model): solve by bisection
w2 = G * (m1 + m2) / d ** 3
r_cm = d * m2 / (m1 + m2)
f_L1 = lambda r: G * m1 / r ** 2 - G * m2 / (d - r) ** 2 - w2 * (r - r_cm)
lo, hi = 0.5 * d, x       # L1 lies between half-way and our static point
check(1.0 if f_L1(lo) > 0 else 0.0, 1.0, "L1 bracket low end")
check(1.0 if f_L1(hi) < 0 else 0.0, 1.0, "L1 bracket high end")
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if f_L1(mid) > 0: lo = mid
    else: hi = mid
xL1 = 0.5 * (lo + hi)
# independent check: simulate in a NON-rotating frame. Earth and Moon move on their circular orbits about the
# centre of mass; a body started at xL1 with the co-rotating velocity must stay on the Earth-Moon line for a day
# (the point is unstable, so we only ask for a short time), while a body started at our static x must not.
def drift(r0, hours=24.0, dt=10.0):
    w = math.sqrt(w2)
    pos = lambda t, R: (R * math.cos(w * t), R * math.sin(w * t))
    xe0, xm0 = -r_cm, d - r_cm
    px, py = r0 - r_cm, 0.0
    vx, vy = 0.0, w * (r0 - r_cm)
    def acc(t, px, py):
        ex, ey = pos(t, xe0); mx, my = pos(t, xm0)
        ax = ay = 0.0
        for (bx, by), M in (((ex, ey), m1), ((mx, my), m2)):
            rx, ry = bx - px, by - py; r3 = (rx * rx + ry * ry) ** 1.5
            ax += G * M * rx / r3; ay += G * M * ry / r3
        return ax, ay
    t = 0.0
    for _ in range(int(hours * 3600 / dt)):   # RK4
        k1 = (vx, vy, *acc(t, px, py))
        k2 = (vx + k1[2] * dt / 2, vy + k1[3] * dt / 2, *acc(t + dt / 2, px + k1[0] * dt / 2, py + k1[1] * dt / 2))
        k3 = (vx + k2[2] * dt / 2, vy + k2[3] * dt / 2, *acc(t + dt / 2, px + k2[0] * dt / 2, py + k2[1] * dt / 2))
        k4 = (vx + k3[2] * dt, vy + k3[3] * dt, *acc(t + dt, px + k3[0] * dt, py + k3[1] * dt))
        px += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]); py += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
        vx += dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2]); vy += dt / 6 * (k1[3] + 2 * k2[3] + 2 * k3[3] + k4[3])
        t += dt
    cx, cy = pos(t, r0 - r_cm)          # where a co-rotating point would now be
    return math.hypot(px - cx, py - cy)
drift_L1, drift_static = drift(xL1), drift(x)
assert drift_L1 < 1.0e3, f"L1 body drifted {drift_L1} m in a day"
assert drift_static > 100 * drift_L1, "static balance point should not co-rotate"

km = lambda v: sig(v / 1000, 3)
SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
def sci(v, n=4):
    e = int(math.floor(math.log10(abs(v))))
    return f"{sig(v / 10 ** e, n)} × 10{str(e).translate(SUP)}"
def sci_tex(v, n=4):
    e = int(math.floor(math.log10(abs(v))))
    return sig(v / 10 ** e, n) + r"\times10^{" + str(e) + "}"
R_E, R_M = 6.371e6, 1.7374e6               # m, mean radii (measured)
g_moon_dist = G * m1 / d ** 2               # Earth's pull per kg at the Moon's distance
g_moon_surface = G * m2 / R_M ** 2
M_sun, AU = 1.989e30, 1.496e11
g_sun = G * M_sun / AU ** 2
T_month = 2 * math.pi / math.sqrt(w2) / 86400   # days, two-body circular orbit
moon_ratio = g_surface / g_moon_dist
km_d = lambda v: sig(v / 1000, 4)            # d is known to 4 figures: show it that way (384400 km, not 384000)
flat_E = 1 / 298.257                         # Earth's flattening (measured, WGS84)

# off-line point: the small along-line leftover (toward Earth) next to the sideways pull
along_off = -G * m * m1 * x / s1 ** 3 + G * m * m2 * (d - x) / s2 ** 3
check(side, G * m * h * (m1 / s1 ** 3 + m2 / s2 ** 3), "sideways pull off the line")

# step 4 what-if: a small leftover force and how far it moves the body in a day
F_left = 1.0e-3                              # N, an example leftover force (ours)
a_left = F_left / m
drift_day = 0.5 * a_left * 86400 ** 2
check(drift_day, 0.5 * (F_left / m) * (24 * 3600) ** 2, "distance moved in a day from rest")

# step 6 what-if: Moon k times heavier
k_moon = 4
x_moonk = d * r1 / (r1 + math.sqrt(k_moon * m2))
check(x_moonk, x_moon4, "Moon 4x heavier")

# step 8: Newton's Moon test uses the Moon's ORBITAL acceleration (measured distance and sidereal month)
T_sid = 27.321661 * 86400                    # s, sidereal month (measured)
a_moon_orbit = 4 * math.pi ** 2 * d / T_sid ** 2
newton_ratio = g_surface / a_moon_orbit
check(a_moon_orbit, g_moon_dist, "Moon's orbital acceleration vs G*m1/d^2", rel=0.02)

# step 8: L1 needs a net pull per kg toward the centre of mass equal to omega^2 * r
a_L1 = w2 * (xL1 - r_cm)
check(G * m1 / xL1 ** 2 - G * m2 / (d - xL1) ** 2, a_L1, "at L1 the pull difference supplies the circling")

# step 8 note: the Sun's uneven (tidal) pull, worst case along the Sun line, and how far it moves the point
a_sun_tide = 2 * G * M_sun * x / AU ** 3
stiff = 2 * G * m1 / x ** 3 + 2 * G * m2 / (d - x) ** 3   # change of net pull per kg per metre along the line
shift_sun = a_sun_tide / stiff
# independent: re-solve the balance with the extra tidal acceleration added (bisection)
lo, hi = 1.0, d - 1.0
for _ in range(200):
    mid = 0.5 * (lo + hi)
    if net(mid) / m + 2 * G * M_sun * mid / AU ** 3 < 0: lo = mid
    else: hi = mid
check(x - 0.5 * (lo + hi), shift_sun, "Sun's tidal shift of the balance point", rel=0.01)

# step 8 instability: nearer planet's pull changes faster
dF2_dF1 = (G * m2 / (d - x) ** 3) / (G * m1 / x ** 3)
check(dF2_dF1, x / (d - x), "rate ratio = distance ratio at equal pulls")

# Earth's spin: centripetal share of g at the equator (bathroom-scale remark)
spin_frac = (7.2921e-5) ** 2 * 6.378e6 / (G * m1 / 6.378e6 ** 2)

W = [
 # step 1
 [why("Why can the balance point only lie on the line through the two centres?",
      "Anywhere off that line, the total pull has a part pointing sideways, back toward the line, so it cannot be zero.",
      "It has that sideways part because each planet's pull has a sideways part toward the line, and the two sideways parts point the same way, so they add instead of cancelling.",
      "Each pull has a sideways part toward the line because each pull points straight at its planet's centre, both centres lie on the line, and our point does not.",
      "Each pull points straight at the planet's centre because gravity between two bodies is a pull along the line joining them (for round planets, the line to the centre).",
      "Newton's law of gravitation states exactly this: the force is attractive and acts along the line joining the two masses, and every test of the law (falling bodies, orbits, torsion balances) agrees.",
      root="newton-gravity"),
  why("Why may we treat each planet as a single point at its centre?",
      "Outside a round planet whose density depends only on depth, its pull is exactly the same as if all its mass sat at its centre.",
      "That is because such a planet can be cut into thin, nested spherical shells, and each shell, seen from outside, pulls exactly like a point mass at the centre.",
      "Each shell does so because the pulls of all its pieces, each pointing a slightly different way and with a different strength, add up (an integral over the shell) to exactly G·m·M_shell/r² toward the centre: Newton's shell theorem.",
      "That sum comes out so neatly because the pull of each piece falls off as 1/r²; for almost any other force law (a force growing in proportion to distance is the one other simple exception) the shell would not act like a point.",
      "The 1/r² fall-off is part of Newton's law of gravitation, tested from laboratory distances out to planetary orbits.",
      root="newton-gravity")],
 # step 2
 [why("Why is planet 1's pull on the body G·m·m₁/x² in size?",
      "Newton's law gives the pull between two round bodies as G × (one mass) × (other mass) ÷ (distance between centres)²; here the masses are m and m₁, and the distance is x because x is measured from planet 1's centre.",
      "The pull is proportional to each mass because every kilogram of one body pulls on every kilogram of the other, so doubling either mass doubles the number of kilogram-pairs, and so doubles the pull.",
      "Doubling the pairs doubles the pull because the pulls of all those pairs simply add: each piece of mass pulls on another piece without being affected by the pieces around it.",
      "Each piece is unaffected by its neighbours because, in Newton's law, the pull between two pieces depends only on their own two masses and their separation; nothing else appears in it.",
      "Measurements bear this out: for example, the Sun's and the Moon's tide-raising effects on Earth's oceans simply add, giving bigger (spring) tides when they line up and smaller (neap) tides when they are at right angles.",
      root="newton-gravity"),
  why("Why does planet 1's pull point in the −î direction?",
      "Because the pull points from the body toward planet 1's centre, and planet 1 (at x = 0) lies at smaller x than the body, which is the −î side, since in step 1 we chose î to point toward increasing x.",
      "It points toward planet 1, not away from it, because gravity attracts: it pulls bodies together and never pushes them apart.",
      "Gravity attracts here because both masses are positive, and in Newton's law two positive masses attract.",
      "Both masses are positive because every mass ever measured is positive; even antimatter falls down, not up (in 2023 the ALPHA-g experiment at CERN released antihydrogen atoms and saw them fall).",
      "Newton's law takes this from experiment rather than explaining it: it is written so that masses, all found to be positive, always attract.",
      root="newton-gravity")],
 # step 3
 [why("Why is the distance from the body to planet 2 equal to d − x?",
      "Because the distance between two points on a line is the larger coordinate minus the smaller, and here planet 2's coordinate d is the larger one, since the body lies between the planets (x < d).",
      "Larger minus smaller gives the distance because a coordinate is the distance from the origin counted along +î, so the farther point's coordinate is the nearer point's coordinate plus the gap between them.",
      "Planet 2 is the farther point along +î because we put the origin at planet 1's centre and pointed î toward planet 2, which puts planet 2 at +d and the body somewhere between 0 and d.",
      "We were free to set things up that way because where zero is and which way is positive are not fixed by nature; they are labels we choose.",
      "Any other choice (say î pointing the other way) would change the formula's look but not the physical distance between the body and planet 2, which is the same number of kilometres.",
      root="def-coordinates"),
  why("Why do the two pulls point in opposite directions between the planets?",
      "Because each pull points toward its own planet's centre, and from a point between them the two planets lie on opposite sides (planet 1 at smaller x, planet 2 at larger x).",
      "Each pull points at its own planet's centre because gravity is attractive (step 2) and, for a round planet, the pulls of all its pieces combine into one pull aimed at its centre (the shell theorem, step 1).",
      "They combine that way because each piece pulls along the straight line between itself and the body, and the round planet is the same on every side of the line to its centre, so the sideways parts cancel in pairs.",
      "Each piece pulls along the line joining the two because, for two small masses on their own, that line is the only direction singled out; a pull in any other direction would have to pick a preferred direction in space.",
      "Space has no preferred direction: the laws of physics are observed to be the same whichever way an experiment points.",
      root="space-symmetry")],
 # step 4
 [why("Why is the total pull just the vector sum F₁ + F₂?",
      "Because the body feels both pulls at once, and how it moves depends on the sum of all the forces on it.",
      "Each pull goes into that sum unchanged, because planet 1's pull on the body does not depend on planet 2 being there, and vice versa.",
      "It does not depend on the other planet because Newton's law for the pull between two bodies contains only their two masses and their distance; no third body appears in it. (This is the same adding rule that let us build a planet's pull from its pieces in step 1.)",
      "Newton's law has no third body in it because observation shows that adding a third body does not change the pull between the other two.",
      "The sharpest test is the solar system: orbits computed by adding the Sun's pull to the planets' small pulls on each other match so well that in 1846 Le Verrier (and, independently, Adams) used a leftover mismatch in Uranus's motion to predict an unseen planet, and Galle found Neptune within about 1° of Le Verrier's position.",
      root="newton-gravity"),
  why("Why does zero total force mean the body can float there?",
      "Floating means staying in the same place with nothing holding it.",
      "A body stays in the same place if its velocity stays zero, because velocity is the rate of change of position.",
      "Its velocity stays zero (once placed at rest) if its acceleration is zero, because acceleration is the rate of change of velocity.",
      "Its acceleration is zero when the total force on it is zero, because acceleration = total force ÷ mass.",
      "That relation is Newton's second law, the experimental law linking force to change of motion.",
      root="newton2")],
 # step 5
 [why("Why does the balance point not depend on the mass m of the floating body?",
      "Both pulls are proportional to m, so doubling m doubles both pulls, and two pulls that were equal stay equal.",
      "Both are proportional to m because, in Newton's law, the pull on a body contains its own mass as a factor.",
      "Its own mass is a factor because the body is made of many pieces, each pulled independently, and the pulls on the pieces add: twice the mass means twice as many pieces pulled.",
      "The pieces are pulled independently because gravity on one kilogram is not changed by the kilograms next to it (superposition, step 4).",
      "Experiments bear this out: torsion balances (Eötvös around 1900, the Eöt-Wash group today) and the MICROSCOPE satellite find that bodies of very different size and make-up are pulled with the same strength per kilogram, to better than 1 part in 10¹³.",
      root="newton-gravity"),
  why("Why is G the same number in both pulls?",
      "Because G is a universal constant: Newton's law uses one single value of G for every pair of masses.",
      "One value can serve every pair because the pull per kilogram does not depend on what the bodies are made of; only their masses and separation matter.",
      "We know that because bodies of different materials, tested side by side in torsion balances and in orbit, fall with the same acceleration to better than 1 part in 10¹³.",
      "They fall alike because a body's 'gravitational mass' (how hard gravity pulls it) is exactly proportional to its inertial mass (how hard it is to accelerate): the equivalence principle.",
      "No deeper reason for that equality is known; general relativity is built on it rather than explaining it.",
      root="gravity-g"),
  why("Why may we divide both sides by G·m?",
      f"Because G·m is the same factor on both sides and it is not zero (G ≈ {sci(G)} N·m²/kg², and m > 0), and dividing both sides of an equation by the same non-zero number keeps it true.",
      "Dividing keeps it true because dividing by c means multiplying by 1/c, and multiplying two equal numbers by the same number gives equal results.",
      "Equal inputs give equal results because multiplication gives exactly one answer for each pair of numbers.",
      "Dividing needs c ≠ 0 because 1/c is the number that times c gives 1, and no number times 0 gives 1.",
      "These are the rules of arithmetic of the real numbers, proved from their axioms.",
      root="math")],
 # step 6
 [why("Why may we take square roots without a ± sign?",
      "Because m₁/x² = m₂/(d − x)² says (√m₁/x)² = (√m₂/(d − x))², and between the planets both √m₁/x and √m₂/(d − x) are positive (positive masses, positive distances x and d − x), so they must be equal; no minus option survives.",
      "They must be equal because two positive numbers with equal squares are equal.",
      "That is because if one were bigger, its square would be bigger too: for 0 < a < b we have a·a < a·b < b·b.",
      "Those inequalities hold because multiplying both sides of an inequality by the same positive number keeps its direction (a < b times a gives a·a < a·b; times b gives a·b < b·b).",
      "That rule holds because the product of two positive numbers is positive, so b·c − a·c = (b − a)·c > 0 whenever b > a and c > 0; this is an axiom-level fact about real numbers.",
      root="math"),
  why("Why is the balance point much closer to the lighter planet?",
      "Because the lighter planet's pull, weaker at equal distances, has to be made as strong as the heavier planet's pull.",
      "The only way to make it as strong is to be nearer the lighter planet, because a planet's pull grows as you approach it and shrinks as you move away.",
      f"A pull grows as you approach because it goes as 1/distance²: with Earth {sig(ratio_mass)} times heavier than the Moon, the point must be {sig(math.sqrt(ratio_mass))} times nearer the Moon, since {sig(math.sqrt(ratio_mass))}² ≈ {sig(ratio_mass)}.",
      "One way to picture 1/distance²: in Newton's theory a planet's gravitational field spreads out over spheres around it, and a sphere's area grows as distance², so the field through each square metre falls as 1/distance² (Gauss's law for gravity).",
      "Gauss's law for gravity is just Newton's law rewritten; why gravity behaves this way is taken from experiment, which confirms 1/distance² from the laboratory to planetary orbits.",
      root="newton-gravity")],
 # step 7
 [why("Why does MIT's quadratic give two answers when there is only one balance point?",
      "Because the quadratic only demands that the two pulls have equal SIZES, not that they point opposite ways, and equal sizes happen at two places: once between the planets, and once beyond the lighter planet.",
      "It only demands equal sizes because it was made by squaring, and squaring throws away the sign: (−a)² = a².",
      "(−a)² = a² because (−a)·(−a) = a·a: the product of two negatives is positive.",
      "That follows from the distributive law: (−a)(−a) + (−a)·a = (−a)(−a + a) = 0, and (−a)·a = −a², so (−a)(−a) must be +a².",
      "The distributive law is an axiom of the real numbers; it is also why, after squaring, every candidate root must be checked against the original equation.",
      root="math"),
  why("Why do the pulls not cancel at the second (plus-sign) point?",
      "Because there the two pulls point the same way (both toward −î, toward Earth), and two pulls in the same direction add instead of cancelling.",
      f"They point the same way because each pull points toward its own planet, and at that point, {km(beyond)} km beyond planet 2, both planets lie on the same side of the body (at smaller x).",
      "Each pull points toward its own planet because gravity attracts and acts along the line joining the two bodies.",
      "It attracts because both masses are positive, and in Newton's law positive masses attract.",
      "Newton's law is written that way to match every observation of gravity so far; no repulsive gravity between masses has ever been seen.",
      root="newton-gravity"),
  why("Why is our formula the same as MIT's minus-sign answer?",
      "Because MIT's top, m₁ − √(m₁m₂), and bottom, m₁ − m₂, share the factor (√m₁ − √m₂), which is non-zero when m₁ ≠ m₂; cancelling it leaves d√m₁ ÷ (√m₁ + √m₂), our formula.",
      "They share that factor because the top equals √m₁·(√m₁ − √m₂) and the bottom equals (√m₁ − √m₂)(√m₁ + √m₂).",
      "Those factorings hold because √m₁·√m₁ = m₁ and √m₁·√m₂ = √(m₁m₂), and because multiplying out the bottom gives m₁ + √m₁√m₂ − √m₂√m₁ − m₂, where the middle terms cancel.",
      "√a·√b = √(ab) because (√a·√b)² = (√a·√a)(√b·√b) = a·b, and √a·√b is positive, so it is the positive square root of ab.",
      "Regrouping the factors that way is allowed because multiplication can be done in any order (the commutative and associative laws of arithmetic).",
      root="math")],
 # step 8
 [why(f"Why is each pull only about {sig(F1)} N at the balance point?",
      f"Because at {km(x)} km from Earth's centre, Earth's gravity gives only {sig(g_here)} m/s² of acceleration, and the pull is the spacecraft's mass times that: {sig(m)} kg × {sig(g_here)} m/s².",
      f"The acceleration is that small because the point is about {sig(x / R_E)} Earth radii from Earth's centre and the pull weakens as 1/distance²: {sig(x / R_E)}² ≈ {sig((x / R_E) ** 2)} times weaker than the {sig(g_surface)} m/s² at the surface.",
      f"We know the pull weakens as 1/distance² partly from Newton's own test on this very scale: the Moon's acceleration around its orbit (from its distance and its {sig(T_sid / 86400, 3)}-day period) is about 1/{sig(newton_ratio, 2)} of g, and the Moon is about {sig(d / R_E, 2)} Earth radii away ({sig(d / R_E, 2)}² ≈ {sig((d / R_E) ** 2, 2)}).",
      "That match told Newton that the force making apples fall and the force holding the Moon in orbit are the same force, weakening as 1/distance²; the same law applied to the Sun then reproduced Kepler's laws of the planets.",
      "Modern measurements confirm the 1/distance² law from tens of micrometres in the laboratory to planetary orbits.",
      root="newton-gravity"),
  why("Why would a body nudged off the balance point along the line drift away instead of coming back?",
      f"Because after a nudge toward the Moon the Moon's pull exceeds Earth's, so the net pull points further toward the Moon (and after a nudge toward Earth, Earth's pull wins): the net pull always points away from the point, an unstable equilibrium, like a pencil balanced on its tip.",
      "The Moon's pull wins after a nudge toward it because the nudge brings the Moon closer and Earth farther, so the Moon's pull grows while Earth's shrinks.",
      "A pull grows when its planet gets closer because the pull goes as 1/distance².",
      "We know it goes as 1/distance² from observation, starting with Newton's comparison of the Moon's orbit with falling bodies on Earth (the chain above).",
      "Modern tests confirm the 1/distance² law from tens of micrometres in the laboratory to planetary orbits.",
      root="newton-gravity"),
  why(f"Why does the real 'parking spot' near the Moon (the L1 point, about {km(xL1)} km from Earth) differ from our {km(x)} km?",
      f"Because the real Earth and Moon are not held still: they circle their common centre of mass (inside Earth, {km(r_cm)} km from its centre) about once every {sig(T_month)} days. A spacecraft that keeps its place relative to them must circle too, which needs a net pull toward that centre, on Earth's side, of about {sig(a_L1, 2)} m/s² at L1; so Earth's pull must beat the Moon's, which happens only nearer Earth than the equal-pull point.",
      "Circling needs a net pull toward the centre because, by Newton's second law, the net force points the same way as the acceleration, and moving in a circle is an acceleration toward the centre.",
      "Moving in a circle is an acceleration toward the centre because the velocity keeps turning: each moment it changes by a small amount pointing at the centre, even though its size stays the same.",
      "A velocity that only turns still counts as changing, because velocity has a direction as well as a size; a change in either is a change in velocity.",
      "Acceleration is defined as the rate of change of that velocity, direction included.",
      root="def-acceleration")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Put both planets and the floating body on one line",
  f"Planet 1 (mass [[m₁|given]]) and planet 2 (mass [[m₂|given]]) have centres a distance [[d|given]] apart. We put the [[origin at planet 1's centre|law]] and point [[î from planet 1 toward planet 2|law]]. The floating body (mass m) sits at [[x|unknown]] on that line, because off the line the two pulls can never cancel. In our example planet 1 is Earth, planet 2 the Moon, d = {km_d(d)} km.",
  r"\text{planet 1 at } 0,\quad \text{planet 2 at } \given{d},\quad \text{body at } \unknown{x}\ \text{with}\ 0<x<d",
  what_if=[("If we put the origin at the Moon instead (î still pointing from Earth to Moon)", f"the body's coordinate would change from {km(x)} km to {km(x - d)} km, but its place in space would be exactly the same."),
           (f"If the body sat {km(h)} km off the line, level with our answer", f"the pulls would no longer cancel: a sideways pull of about {sig(side)} N would point back toward the line (plus a much smaller {sig(abs(along_off))} N along the line, toward Earth).")],
  measure=["Lunar laser ranging: fire a laser pulse at the reflectors left on the Moon and time the echo; distance = speed of light × round-trip time ÷ 2 (then add the known offsets from the telescope and the reflector to the two centres).",
           "Radar ranging works the same way with radio pulses instead of light.",
           "Parallax: two observatories far apart see the Moon against slightly different background stars, and the angle difference plus their separation gives the distance."],
  note=f"Assumes both planets are round with mass arranged in spherical layers (Earth is flattened by about {sig(100 * flat_E, 1)}%, a negligible effect this far out) and that no other body pulls (the Sun is ignored here; see step 8)."),

 step_w("Planet 1's pull on the body",
  f"Newton's law of gravitation: the pull is [[G·m·m₁ ÷ (distance)²|law]], and the distance to planet 1's centre is x. It points [[toward planet 1|warn]], which is the −î direction. For our {sig(m)} kg spacecraft at the answer we will find, this pull is [[{sig(F1)} N]].",
  r"\vec F_1 = -\law{\frac{G\,m\,m_1}{x^2}}\,\hat\imath",
  what_if=[("If the body were at half the balance-point distance from Earth", f"Earth's pull would be 4 times bigger: {sig(F1_half)} N instead of {sig(F1)} N, because halving the distance quarters the distance squared."),
           ("If we forgot the minus sign", "both pulls would point toward +î, and they could never add to zero anywhere: a sign error, not new physics.")],
  measure=[f"Track a satellite orbiting Earth by radio: the Doppler shift of its signal gives its speed along the line of sight, and fitting its orbit gives G·m₁ (about {sci(G * m1, 2)} m³/s²), hence Earth's pull per kilogram at any distance.",
           "An accelerometer on board would read (almost) zero, because in free fall it senses only non-gravitational forces such as thruster pushes or sunlight pressure; so gravity in space is measured from the trajectory, not from an onboard accelerometer.",
           f"On Earth's surface, a bathroom scale reads almost exactly Earth's pull on you (Earth's spin lowers the reading by at most about {sig(100 * spin_frac, 1)}%, at the equator), because the scale must push up nearly as hard as gravity pulls down to keep you still."]),

 step_w("Planet 2's pull on the body",
  f"The distance to planet 2's centre is [[d − x|given]], and that pull points [[toward planet 2|warn]], the +î direction. Between the planets the two pulls point [[opposite ways]], which is what makes cancelling possible.",
  r"\vec F_2 = +\law{\frac{G\,m\,m_2}{(d-x)^2}}\,\hat\imath",
  what_if=[("If we used (x − d)² instead of (d − x)²", "nothing changes here, because the square is the same; but in step 6 we take square roots, and there the positive choice d − x is what we need."),
           ("If the body were beyond the Moon (x > d)", "the Moon's pull would point toward −î, the same way as Earth's, so the pulls would add and never cancel.")],
  measure=["Lunar orbiters (from the 1966–67 Lunar Orbiters to Apollo and later craft): an orbit's period T and semi-major axis a give G·m₂ ≈ 4π²a³/T² (Kepler's third law), and hence the Moon's pull at any distance. GRAIL's twin craft (2012) then mapped the Moon's gravity in fine detail by measuring the changing distance between them.",
           f"Earth's monthly wobble: Earth and Moon circle their common centre about {km(r_cm)} km from Earth's centre; measuring that wobble (for example from tracking of spacecraft and the apparent positions of nearby asteroids) gives the mass ratio m₁/m₂.",
           "Ocean tides show the Moon's pull only indirectly: they come from the DIFFERENCE between its pull at each place on Earth and its pull on Earth's centre, not from the pull itself."]),

 step_w("Add the pulls and set the total to zero",
  "Gravity obeys [[superposition|law]]: the total pull is the vector sum of each planet's pull. The body floats where the [[total is zero|unknown]], because zero force means zero acceleration (Newton's second law).",
  r"\vec F_1+\vec F_2 = \left(-\frac{G m m_1}{x^2}+\frac{G m m_2}{(d-x)^2}\right)\hat\imath = \hl{0}",
  what_if=[("If only Earth were there", f"the total pull at {km(x)} km would be {sig(F1)} N toward Earth, and the spacecraft would start falling toward Earth at {sig(g_here)} m/s²."),
           (f"If the total were not zero but a tiny {sig(F_left)} N toward the Moon", f"the {sig(m)} kg body would speed up toward the Moon by {sci(a_left, 1)} m/s every second: starting from rest it would drift about {sig(drift_day / 1000, 2)} km in a day, so it would not float.")],
  measure=["Spacecraft navigation tests the sum directly: trajectories computed by adding Earth's, the Moon's and the Sun's pulls are fitted to radio Doppler and ranging data from lunar missions, and they match.",
           "In the lab, a torsion balance (Cavendish's instrument) can carry a small mass between two large lead spheres of unequal mass; the twist shows which pull wins, and moving the spheres finds the position where the twist vanishes.",
           "On a computer: add the two pulls, with directions, at many points along the line and find where the total changes sign (the build does exactly this by bisection)."],
  note="Our model holds the two planets fixed, as MIT's problem does. Real planets also move (step 8)."),

 step_w("Cancel what both sides share",
  f"Move one pull to the other side. [[G|given]] and [[m|given]] appear on both sides, so they cancel. The answer therefore does [[not depend on the floating body's mass|law]]: a pebble and a {sig(m)} kg spacecraft balance at the same place.",
  r"\frac{G\,m\,m_1}{x^2}=\frac{G\,m\,m_2}{(d-x)^2} \;\Rightarrow\; \hl{\frac{m_1}{x^2}=\frac{m_2}{(d-x)^2}}",
  what_if=[(f"If the spacecraft were {sig(2 * m)} kg", f"each pull would double to {sig(2 * F1)} N, but they would still be equal at the same place, {km(x)} km from Earth."),
           ("If G were twice as big", f"both pulls would double, and the balance point would stay at {km(x)} km: only the ratio m₁/m₂ and the distance d matter.")],
  measure=[f"G: a torsion balance (Cavendish experiment) measures the tiny twist produced by lead spheres; modern versions give G ≈ {sci(G)} N·m²/kg².",
           "G·m₁ for Earth: from any satellite's orbit size and period (Kepler's third law), known far more precisely than G or m₁ separately.",
           "That m drops out is itself tested: drop towers, torsion balances and the MICROSCOPE satellite find that bodies of different mass and material fall with the same acceleration."]),

 step_w("Take square roots and solve for x",
  f"Between the planets x and d − x are positive, so we can take [[positive square roots|law]]: √m₁·(d − x) = √m₂·x. Collect the x terms and divide. The balance point is [[closer to the lighter planet|warn]], by the square root of the mass ratio.",
  r"\sqrt{m_1}\,(d-x)=\sqrt{m_2}\,x \;\Rightarrow\; \unknown{x = \frac{\sqrt{m_1}}{\sqrt{m_1}+\sqrt{m_2}}\,d}",
  what_if=[("If both planets had the same mass", "x = d/2: the balance point is exactly half-way, as symmetry demands."),
           (f"If planet 2 had a quarter of planet 1's mass", f"√ of the mass ratio is 2, so x = ⅔d: {km(x_quarter)} km for our d."),
           (f"If the Moon were {k_moon} times heavier", f"x would move from {km(x)} km to {km(x_moonk)} km: toward Earth, because a heavier Moon pulls harder.")],
  measure=[f"Plug the answer back in: with our numbers, G·m₁/x² and G·m₂/(d − x)² both come out {sig(g_here)} m/s² (the build checks this to 12 digits).",
           f"Mass ratio m₁/m₂ ≈ {sig(ratio_mass)} from Earth's monthly wobble or from comparing G·m for satellites of each body.",
           "Distance d from lunar laser ranging (step 1)."]),

 step_w("MIT's route: a quadratic with one answer too many",
  f"MIT multiplies out instead and gets a quadratic, (m₁ − m₂)x² − 2dm₁x + m₁d² = 0, with two roots. The [[minus-sign root|unknown]] is ours. The plus-sign root lands [[{km(beyond)} km beyond the Moon|warn]]: the pulls are equal in size there, but both point toward Earth, so they do not cancel.",
  r"x=\frac{d\left(m_1\pm\sqrt{m_1m_2}\right)}{m_1-m_2}\;\Rightarrow\;\text{take } \hl{-}:\; \frac{d\left(m_1-\sqrt{m_1m_2}\right)}{m_1-m_2}=\frac{\sqrt{m_1}\,d}{\sqrt{m_1}+\sqrt{m_2}}",
  what_if=[("If you kept the plus-sign root", f"you would put the spacecraft {km(x_plus)} km from Earth, where the total pull is {sig(abs(net_plus))} N toward Earth, not zero."),
           ("If m₁ = m₂", "MIT's formula becomes 0 ÷ 0 and cannot be used (the quadratic collapses to a straight-line equation); our form gives d/2 directly, so writing the answer with square roots avoids that trap.")],
  measure=["Plug each root back into F₁ + F₂ with directions included: only the true answer gives zero.",
           "Sketch both pulls along the line, with arrows, and see that they point opposite ways only between the planets.",
           "Solve numerically: start between the planets and halve the interval repeatedly toward where the total pull changes sign (the build does this and agrees to 9 digits)."]),

 step_w("Earth–Moon numbers and what they mean",
  f"With Earth and the Moon, x = [[{km(x)} km|unknown]] from Earth's centre, {sig(100 * frac)}% of the way, only {km(from_moon)} km from the Moon. Each pull on a {sig(m)} kg spacecraft is just [[{sig(F1)} N]]. The point is [[unstable|warn]] along the line: nudge the body and the nearer planet wins.",
  r"x=\frac{d}{1+\sqrt{m_2/m_1}}=\frac{" + km_d(d) + r"\ \text{km}}{1+" + sig(r2 / r1, 4) + r"} \;\Rightarrow\; \unknown{x \approx " + km(x) + r"\ \text{km}}",
  what_if=[(f"If the spacecraft were nudged {km(dx)} km toward the Moon", f"the total pull would become {sig(net_moonward)} N toward the Moon, pulling it further away from the balance point (nudged {km(dx)} km toward Earth instead: {sig(abs(net_earthward))} N toward Earth)."),
           ("If the Earth–Moon distance doubled", f"the balance point would double too, to {km(x_d2)} km: x is proportional to d."),
           ("If we allowed for the Earth and Moon circling each other", f"the place where a body keeps step with them (the L1 point) is about {km(xL1)} km from Earth, {km(x - xL1)} km nearer Earth than our static answer.")],
  measure=["NASA's two ARTEMIS probes (2010–2011) orbited near the Earth–Moon L1 and L2 points; radio Doppler and ranging tracked them, and they needed regular small engine burns to stay, because these points are unstable.",
           f"Check the 1/r² numbers: Earth's pull gives {sig(g_surface)} m/s² at the surface and about {sig(g_moon_dist, 2)} m/s² at the Moon's distance; both follow from the same G·m₁.",
           f"Compare with the Moon's own surface gravity, about {sig(g_moon_surface, 2)} m/s² (G·m₂ ÷ R²), known from tracking lunar orbiters and confirmed by the gravimeter Apollo 17's astronauts carried across the surface."],
  note=f"The Sun pulls on everything here with roughly {sig(g_sun, 1)} m/s², but it pulls Earth, Moon and spacecraft almost equally; only the small difference (at most about {sig(a_sun_tide, 1)} m/s²) matters, and it would move this point by at most about {sig(shift_sun / 1000, 2)} km. Newtonian gravity is accurate to far better than that at these distances."),
]

exercise(
 "22-gravity-balance-point", 22, "Where do two planets' pulls cancel?", "Newton's law of gravitation and superposition",
 "5.2 Worked Example: Gravity Superposition",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-2-newtons-laws/5-2-worked-example-gravity-superposition/",
 "Two round planets of masses m₁ and m₂ (not equal) have their centres a distance d apart, and are held in place. Measuring from the centre of planet 1, at what distance x along the line joining them would a small body of mass m feel no net gravitational pull, so that it could float there?",
 [("m₁", "mass of planet 1", f"{sci(m1)} kg (Earth; our example)"),
  ("m₂", "mass of planet 2", f"{sci(m2)} kg (Moon; our example)"),
  ("d", "distance between the centres", f"{km_d(d)} km (our example)"),
  ("m", "mass of the floating body", f"{sig(m)} kg (our example; it cancels)"),
  ("G", "gravitational constant", f"{sci(G)} N·m²/kg² (measured)")],
 steps,
 r"x=\frac{d\left(m_1-\sqrt{m_1 m_2}\right)}{m_1-m_2}=\frac{\sqrt{m_1}}{\sqrt{m_1}+\sqrt{m_2}}\,d",
 "MIT's video sets the total pull to zero, solves the resulting quadratic and keeps the minus-sign root, x = d(m₁ − √(m₁m₂))/(m₁ − m₂), because it is the one between the planets. Our square-root form is algebraically identical; the build confirms both against a numerical root search and shows why the plus-sign root is not a balance point.",
 course="8.01", verified="official",
)
