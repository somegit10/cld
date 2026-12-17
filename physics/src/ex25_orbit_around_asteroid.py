import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
def sci(v, n=3):
    e = int(math.floor(math.log10(abs(v))))
    return f"{sig(v / 10 ** e, n)} × 10{str(e).translate(SUP)}"
def sci_tex(v, n=3):
    e = int(math.floor(math.log10(abs(v))))
    return sig(v / 10 ** e, n) + r"\times10^{" + str(e) + "}"

# ---------------------------------------------------------------------------
# Example numbers (ours, not MIT's: the original is symbolic). A made-up asteroid
# roughly the size of Vesta, with a small satellite.
G = 6.674e-11            # N m^2/kg^2 (measured)
m1 = 2.6e20              # kg, asteroid mass (our example)
R = 2.6e5                # m, asteroid radius (our example)
m2 = 500.0               # kg, satellite mass (our example; it cancels)
T = 10 * 3600.0          # s, satellite's orbital period (our example)
Ta = 5.3 * 3600.0        # s, asteroid's spin period (our example)
GM = G * m1
w = 2 * math.pi / T                                   # angular speed of the satellite

# --- Part (a): orbit radius, closed form (step 5)
r = (GM * T ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
check(GM / r ** 2, w ** 2 * r, "pull per kg equals required inward acceleration at r")
# independent route: solve G m1 m2 / r^2 = m2 w^2 r by bisection, never using the cube-root formula
lo, hi = 1.0, 1e9
f = lambda x: G * m1 * m2 / x ** 2 - m2 * w ** 2 * x    # >0: pull too strong -> orbit must be farther out
for _ in range(300):
    mid = 0.5 * (lo + hi)
    if f(mid) > 0: lo = mid
    else: hi = mid
check(0.5 * (lo + hi), r, "bisection root vs cube-root formula", rel=1e-9)

# --- Part (b): speed. MIT's route v = sqrt(G m1 / r); independent route v = 2 pi r / T
v = math.sqrt(GM / r)
check(v, 2 * math.pi * r / T, "sqrt(Gm1/r) vs circumference / period", rel=1e-12)
check(v, (2 * math.pi * GM / T) ** (1 / 3), "v closed form in T only", rel=1e-12)

# --- Independent check: simulate the orbit numerically (velocity Verlet) for one period
def simulate(r0, v0, tmax, n=200000):
    dt = tmax / n
    x, y, vx, vy = r0, 0.0, 0.0, v0
    def acc(x, y):
        d3 = (x * x + y * y) ** 1.5
        return -GM * x / d3, -GM * y / d3
    ax, ay = acc(x, y); rmin = rmax = r0
    for _ in range(n):
        vx += 0.5 * dt * ax; vy += 0.5 * dt * ay
        x += dt * vx; y += dt * vy
        ax, ay = acc(x, y)
        vx += 0.5 * dt * ax; vy += 0.5 * dt * ay
        d = math.hypot(x, y); rmin = min(rmin, d); rmax = max(rmax, d)
    return x, y, rmin, rmax
xs, ys, rmin, rmax = simulate(r, v, T)
check(rmax, r, "simulated orbit never drifts outward", rel=1e-6)
check(rmin, r, "simulated orbit never drifts inward", rel=1e-6)
check(xs, r, "after one period T the satellite is back where it started (x)", rel=1e-6)
check(1.0 + ys / r, 1.0, "after one period T the satellite is back where it started (y)", rel=1e-5)

# --- Part (c): radius where the satellite looks stationary from the spinning asteroid
r_s = (GM * Ta ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
assert r_s > R, "stationary orbit must clear the surface"
v_s = 2 * math.pi * r_s / Ta
check(v_s, math.sqrt(GM / r_s), "stationary orbit: speed from period vs from force balance", rel=1e-12)
# independent route: simulate that orbit for one spin period; it must stay on its circle and be back over the same
# ground point after exactly T_a (both the satellite and the ground have then turned through 2*pi)
xs_s, ys_s, rmin_s, rmax_s = simulate(r_s, v_s, Ta)
check(rmax_s, r_s, "stationary orbit stays on its circle (out)", rel=1e-6)
check(rmin_s, r_s, "stationary orbit stays on its circle (in)", rel=1e-6)
check(xs_s, r_s, "after one spin period the satellite is back over the same ground point (x)", rel=1e-6)
check(1.0 + ys_s / r_s, 1.0, "after one spin period the satellite is back over the same ground point (y)", rel=1e-5)
# independent check against a measured fact: Earth's geostationary radius is 42,164 km
GM_E, T_sid = 3.986004418e14, 86164.0905
r_geo = (GM_E * T_sid ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
check(r_geo, 42164e3, "formula reproduces Earth's geostationary radius", rel=1e-4)

# --- Numbers used in the text
F = G * m1 * m2 / r ** 2                       # size of the pull on the satellite (N)
a_c = w ** 2 * r                               # required inward acceleration (m/s^2)
check(F, m2 * a_c, "F = m2 a at the answer")
g_surf = GM / R ** 2                           # pull per kg at the surface
W_pole = m2 * g_surf                           # spring-scale reading at the pole
wa = 2 * math.pi / Ta
W_eq = m2 * (g_surf - wa ** 2 * R)             # spring-scale reading at the equator (spin reduces it)
mass_ratio = m1 / m2
d_cm = r * m2 / (m1 + m2)                      # asteroid's own circle about the shared balance point
# exact fractional change of r when m1 -> m1 + m2 (computed with expm1/log1p: m2/m1 is below double precision)
frac_twobody = math.expm1(math.log1p(m2 / m1) / 3)
check(frac_twobody / (m2 / (3 * m1)), 1.0, "two-body correction ~ m2/(3 m1)", rel=1e-3)
# the Sun, at 2.4 AU (our example)
GM_sun, AU = 1.32712e20, 1.495979e11
d_sun = 2.4 * AU
a_sun = GM_sun / d_sun ** 2                    # Sun's pull per kg on both bodies
a_tide = 2 * GM_sun * r / d_sun ** 3           # largest difference across the orbit (tidal)
pull_here = GM / r ** 2
# what-ifs
r_2m = (G * 2 * m1 * T ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
r_2T = (GM * (2 * T) ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
check(r_2m / r, 2 ** (1 / 3), "doubling m1 scales r by 2^(1/3)")
check(r_2T / r, 2 ** (2 / 3), "doubling T scales r by 2^(2/3)")
v_2T = math.sqrt(GM / r_2T)
v_2m = math.sqrt(2 * GM / r_2m)
check(v_2T / v, 2 ** (-1 / 3), "doubling T scales v by 2^(-1/3)")
F_2r = G * m1 * m2 / (2 * r) ** 2
T_skim = 2 * math.pi * math.sqrt(R ** 3 / GM)  # period of an orbit skimming the surface
rho = m1 / (4 / 3 * math.pi * R ** 3)
check(T_skim, math.sqrt(3 * math.pi / (G * rho)), "skim period depends only on density")
Ta_fast = 2 * 3600.0
r_s_fast = (GM * Ta_fast ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
T_24 = 24 * 3600.0
r_s_24 = (GM * T_24 ** 2 / (4 * math.pi ** 2)) ** (1 / 3)
v_esc_r = math.sqrt(2 * GM / r)                # escape speed from the orbit radius
check(v_esc_r / v, math.sqrt(2), "escape speed is sqrt(2) times circular speed")
v_fast = 1.1 * v
T_pass = 1 / (1 / Ta - 1 / T)                  # time between overhead passes seen from the spinning ground
check(2 * math.pi / T_pass, 2 * math.pi / Ta - 2 * math.pi / T, "relative angular speed = spin rate - orbit rate")
km = lambda x: sig(x / 1000, 3)

# ---------------------------------------------------------------------------
W = [
 # step 1: the picture and the model
 [why("Why can we treat the whole asteroid as if all its mass sat at its centre?",
      "Because, outside a round body whose density depends only on depth, the total pull equals that of a single point with the same mass at the centre.",
      "That is true because such a body can be cut into thin hollow shells, and each shell, seen from outside, pulls exactly like a point of its own mass at the centre (Newton's shell theorem); adding the shells adds their masses.",
      "Each shell pulls like a point because, when the pulls of all its small pieces are added up, the sideways parts cancel in mirror-image pairs and the parts toward the centre total exactly G·M_shell·m/d², with d the distance to the shell's centre.",
      "That total comes out exactly so because each piece's pull weakens as 1/distance²; doing the sum (an integral) with that law gives exactly G·M_shell·m/d², while for most other force laws it would not.",
      "Each piece pulls with G·m·m_piece/distance², and the pulls of the pieces simply add, because that is Newton's law of gravitation for small bodies, including the rule that pulls from several bodies add.",
      root="newton-gravity"),
  why("Why can we treat the asteroid as standing still?",
      f"Because it does move, but only around a circle of radius {sci(d_cm)} m about the pair's shared balance point (centre of mass), absurdly small next to the orbit's {km(r)} km.",
      f"Its circle is that small because the two circle radii are inversely proportional to the masses: asteroid's circle ÷ satellite's circle = m₂/m₁ = 1/{sci(mass_ratio)}.",
      "The radii go inversely with mass because the two bodies pull each other equally hard, so m₁·a₁ = m₂·a₂, and both go round with the same period, so each acceleration is proportional to its own circle's radius (a = ω²·radius).",
      "They pull each other equally hard because the asteroid's pull on the satellite and the satellite's pull on the asteroid are a Newton's-third-law pair.",
      "For gravity this pairing is built into the force law: the size G·m₁·m₂/d² is the same expression whichever body you calculate it for, and each pull points along the line joining them, toward the other body.",
      root="newton-gravity")],
 # step 2: the pull
 [why("Why does the pull carry a minus sign?",
      "Because the pull points inward, toward the asteroid's centre, while we chose outward as the positive direction.",
      "A component is negative whenever its arrow points against the chosen positive direction.",
      "The pull points inward because gravity is attractive: it pulls each body toward the other, and from the satellite the asteroid's centre lies inward.",
      "Gravity has no repelling case because every mass ever measured is positive, and in Newton's law two positive masses always attract.",
      "Every test has found positive mass: electric charge comes in two signs, which is why electric forces can repel, but no negative mass has ever been found, and even antimatter was seen in 2023 (the ALPHA-g experiment at CERN) to fall down, not up.",
      "That masses attract with this law is Newton's law of gravitation, a measured fact.",
      root="newton-gravity"),
  why("Why does the pull weaken as 1/r², so that doubling r cuts it to a quarter?",
      "Because the asteroid's gravitational field can be pictured as field lines, all pointing into the asteroid, coming evenly from every direction, and the pull at a place is proportional to how densely packed the lines are there.",
      "At distance r the same lines cross a sphere of area 4πr², so their density, and with it the pull, falls as 1/r².",
      "The same number of lines crosses every sphere around the asteroid because lines do not start or end in empty space (Gauss's law for gravity, which is another way of writing Newton's law).",
      "The area grows as r² because space has three dimensions; in a flat two-dimensional world the 'sphere' would be a circle and this picture would give a 1/r pull instead.",
      "The picture is only a way of seeing the law; that gravity actually falls off as 1/r² is a measured fact, checked from laboratory distances out to planetary orbits.",
      root="newton-gravity"),
  why("Why is the pull proportional to the asteroid's mass m₁?",
      "Because doubling the asteroid's mass is like putting a second identical asteroid in the same place, and the pulls of the two simply add.",
      "They simply add because gravity obeys superposition: each lump of mass pulls the satellite as if the others were not there.",
      "Superposition holds because Newton's gravity is linear: the field of several masses is the sum of their separate fields.",
      "Einstein's gravity is not exactly linear, but for a body as small as an asteroid the corrections are far too tiny to measure.",
      "Linearity is part of Newton's law of gravitation, confirmed by how accurately it predicts orbits pulled on by many bodies at once.",
      root="newton-gravity")],
 # step 3: circular motion needs an inward acceleration
 [why("Why must the satellite accelerate inward even though its speed never changes?",
      "Because its velocity keeps changing direction, and a change of direction is a change of velocity, which is an acceleration.",
      "The direction keeps changing because the velocity always points along the circle (along the tangent), and the tangent turns as the satellite goes round.",
      "In a short time the velocity arrow (length v) turns by a small angle; its tip then moves at right angles to the arrow, which is along the radius, toward the centre.",
      "The tip moves at right angles because turning an arrow without changing its length moves its tip along a circle around the arrow's tail, and a circle's direction is always at right angles to its radius.",
      "So the change in velocity, and with it the acceleration, points to the centre, because acceleration is defined as the rate of change of velocity, direction included.",
      root="def-acceleration"),
  why("Why is the size of that acceleration ω²r?",
      "Because the velocity arrow has length v = ωr and turns at ω radians per second, so its tip moves at v·ω = ωr·ω = ω²r.",
      "Its tip moves at v·ω because an arrow of length v turned by a small angle dθ moves its tip by v·dθ (arc = radius × angle), and here dθ = ω·dt.",
      "The velocity arrow turns at the same rate ω as the satellite goes round because it always stays at right angles to the radius, so when the radius turns, the velocity turns with it.",
      "v = ωr because each radian of turning carries the satellite along an arc of length r (arc = radius × angle).",
      "Arc = radius × angle because the radian is defined as the angle whose arc equals the radius, and arcs grow in proportion to angle.",
      root="def-acceleration"),
  why("Why is ω = 2π/T?",
      "Because in one period T the satellite makes one full turn, which is 2π radians, at a steady rate, and angular speed is angle turned ÷ time taken.",
      "A full turn is 2π radians because a radian is the angle whose arc equals the radius, and a whole circle's circumference is 2π radii.",
      "The circumference is 2π radii because π is defined as circumference ÷ diameter, and the diameter is 2 radii.",
      "π is the same number for every circle because all circles are scaled copies of one another.",
      "Scaling a figure multiplies every length by the same factor, so a ratio of two lengths, like circumference ÷ diameter, does not change.",
      root="math")],
 # step 4: Newton's second law, m2 cancels
 [why("Why is the asteroid's pull the whole net force on the satellite?",
      f"Because, for its motion around the asteroid, every other force is either absent or cancels out in effect, leaving only the asteroid's pull of {sig(F)} N.",
      "Nothing touches the satellite: it moves through the near-vacuum of space, so there are no contact forces such as air drag or friction.",
      f"The Sun's pull is not small (about {sig(a_sun / pull_here * 100, 2)}% of the asteroid's here), but it gives the asteroid and the satellite almost exactly the same acceleration, so it hardly changes how the satellite moves around the asteroid.",
      f"It gives nearly the same acceleration to both because they are very close together compared with their distance from the Sun, and all bodies at the same place fall equally fast; only the small difference across the orbit (the tidal pull) matters, at most about {sci(a_tide / pull_here, 2)} of the asteroid's pull here.",
      "So leaving out everything except the asteroid's pull is a choice we make on purpose, justified by those sizes.",
      root="model"),
  why("Why does the satellite's mass m₂ cancel?",
      "Because m₂ appears on both sides: in the pull, G·m₁·m₂/r², and in mass × acceleration, m₂·ω²r, so dividing both sides by m₂ removes it.",
      "It appears in the pull because gravity pulls on a body in proportion to its mass (its 'gravitational mass').",
      "It appears in m₂·a because a body resists acceleration in proportion to its mass (its 'inertial mass'), which is what F = ma says.",
      "These two masses are the same number because, for every material ever tested, gravitational mass equals inertial mass (the equivalence principle).",
      "That is why a hammer and a feather dropped together on the airless Moon land together, and torsion-balance experiments confirm it to extraordinary precision.",
      root="gravity-g")],
 # step 5: solve for r (part a)
 [why("Why do we get r³ = G·m₁·T²/(4π²)?",
      "Because after cancelling m₂ the balance reads G·m₁/r² = (4π²/T²)·r, and multiplying both sides by r²·T²/(4π²) collects every r on one side.",
      "Multiplying both sides by the same non-zero amount is allowed because it keeps a true equation true: equal amounts times equal amounts are equal.",
      "On the right, r × r² = r³, because powers of the same number multiply by adding their exponents: r¹·r² = r¹⁺².",
      "Exponents add because rⁿ just means n copies of r multiplied together, so 1 copy times 2 copies is 3 copies.",
      "On the left, r² cancels because (G·m₁/r²)·r² = G·m₁: dividing by a number and then multiplying by it undoes the division.",
      root="math"),
  why("Why does doubling the period T multiply the radius by only 2^(2/3) ≈ 1.59, not 2?",
      "Because r = (G·m₁/4π²)^(1/3) × T^(2/3), so doubling T multiplies r by 2^(2/3).",
      "r grows as T^(2/3) because r³ is proportional to T²; taking the cube root of both sides gives r proportional to (T²)^(1/3) = T^(2/3).",
      "r³ is proportional to T² because a farther orbit takes longer for two reasons at once: the circle is longer (in proportion to r) and the satellite must go slower (v in proportion to 1/√r), so T = 2πr/v is proportional to r^(3/2).",
      "The satellite must go slower farther out because the inward acceleration it needs, v²/r, has to equal the pull per kg, G·m₁/r², which gives v² = G·m₁/r.",
      "The pull per kg is G·m₁/r² because of Newton's law of gravitation (and m₂ cancels, as in step 4).",
      root="newton-gravity")],
 # step 6: speed (part b)
 [why("Why is v = √(G·m₁/r)?",
      "Because, written with speed instead of period, the balance reads G·m₁/r² = v²/r; multiplying both sides by r gives v² = G·m₁/r, and we take the positive square root because a speed is never negative.",
      "The needed inward acceleration can be written v²/r because v = ωr, so ω²r = (v/r)²·r = v²/r.",
      "Swapping ω²r for v²/r cannot change the balance, because they are the same quantity written with different letters, once v = ωr.",
      "v = ωr because each radian of turning carries the satellite along an arc of length r, and it turns ω radians each second.",
      "An arc of one radian has length r because that is how the radian is defined: the angle whose arc equals the radius.",
      root="math"),
  why("Why must v also equal 2πr/T?",
      "Because in one period T the satellite travels once around the circle, a distance 2πr (π times the diameter 2r), at a steady speed.",
      "At a steady speed, speed = distance ÷ time for any stretch of the motion, including one whole lap.",
      "That holds because speed is how fast distance is covered, and if that rate never changes, the total distance is just rate × time.",
      "Speed is how fast distance along the path is covered because, over a tiny time, the distance moved along the path equals the length of the tiny change-of-position arrow.",
      "Dividing that tiny change of position by the tiny time gives the velocity, by its definition, so the speed is the velocity's size.",
      root="def-velocity")],
 # step 7: stationary orbit (part c)
 [why("Why must the satellite's period equal the asteroid's spin period for it to look still?",
      "Because the person on the asteroid is carried around by the spin, so the satellite stays in the same spot of their sky only if it goes round at the same rate, in the same direction.",
      "Going round at the same rate keeps the angle between 'straight up from the person' and 'toward the satellite' constant, which is what staying in one spot of the sky means.",
      "The same rate means the same period because angular speed is 2π ÷ period (step 3): equal ω gives equal T.",
      "That angle stays constant only at equal rates because, measured from the spinning ground, the satellite's direction turns at (its rate − the ground's rate), which is zero only when the two are equal.",
      "'Looking still' is a statement about the satellite's position measured in coordinates fixed to the spinning ground; in coordinates fixed to the stars it is moving fast, and both descriptions are correct.",
      root="def-coordinates"),
  why("Why must that orbit lie over the equator?",
      "Because a satellite that keeps a fixed place relative to the spinning ground is carried, like every point of the ground, round a circle centred on the spin axis; of all those circles, only the one centred on the asteroid's centre, in the equator's plane, can be an orbit.",
      "Only a circle centred on the asteroid's centre can be an orbit because the pull always points at the asteroid's centre, while a circle needs its inward acceleration to point at the circle's own centre (step 3).",
      "For a circle north or south of the equator those two points differ, so part of the pull would point along the spin axis; nothing balances that part, so it would drag the satellite toward the equator's plane and off the circle.",
      "The pull points exactly at the asteroid's centre because the asteroid is round, with density depending only on depth (step 1).",
      "A round body looks the same after any turn about the line joining the satellite to its centre, so its pull cannot favour any sideways direction; with no preferred sideways direction, the only direction left is straight at the centre.",
      root="space-symmetry"),
  why("Why can we reuse the step-5 formula with Tₐ in place of T?",
      "Because the step-5 result holds for every circular orbit around this asteroid: give it any period and it returns the radius.",
      "It holds for any period because nothing in steps 2–5 used the particular value of T, only that the orbit is a circle gone round at a steady rate under the asteroid's pull alone.",
      "That pull is the same whether or not the asteroid spins, because outside a round body whose density depends only on depth the pull depends only on its mass and the distance (step 1).",
      "In Newton's gravity the pull contains only masses and distances, no speeds, so a spinning body pulls just like a still one (Einstein's gravity adds a tiny 'frame-dragging' effect from spin, utterly negligible here).",
      "That the pull depends only on masses and distance is Newton's law of gravitation.",
      root="newton-gravity"),
  why(f"Why would an asteroid like ours that spun faster than about {sig(T_skim / 3600, 3)} hours have no stationary orbit at all?",
      "Because a faster spin needs a shorter orbital period, and a shorter period means a smaller orbit (r grows as T^(2/3)).",
      f"Below {sig(T_skim / 3600, 3)} h the formula puts the 'stationary' orbit inside the rock, because {sig(T_skim / 3600, 3)} h is the period of an orbit that just skims the surface: T = 2π√(R³/(G·m₁)).",
      "That skim period follows from step 5 with r = R: R³ = G·m₁·T²/(4π²), solved for T.",
      f"Writing m₁ = density × (4/3)πR³ turns it into T = √(3π/(G·density)), so it depends only on the average density, here {sig(rho, 3)} kg/m³.",
      "The R³ in the mass cancels the R³ under the square root, because both the pull at the surface and the distance round it scale with R in exactly compensating ways.",
      root="math")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Picture it: a small moon circling a round asteroid",
  f"A round asteroid of mass [[m₁ = {sci(m1, 2)} kg|given]] and radius [[R = {km(R)} km|given]] has a small satellite of mass [[m₂ = {sig(m2)} kg|given]] going round it in a circle, once every [[T = {sig(T / 3600)} h|given]]. We measure distances from the [[asteroid's centre]], and call [[outward|law]] positive. Two simplifications: the asteroid pulls as if all its mass were at its centre, and it stays put because it is about {sci(mass_ratio)} times heavier.",
  r"\text{centre of asteroid} = \text{origin},\qquad \hat r\ \text{points outward},\qquad \given{m_1}\gg\given{m_2}",
  what_if=[(f"If the satellite were as heavy as the asteroid (m₂ = m₁)", f"both would circle a balance point halfway between them, and the exact formula would use m₁ + m₂ = {sci(2 * m1, 2)} kg: the distance between their centres for the same period would be 2^(1/3) ≈ 1.26 times bigger, {km(r * 2 ** (1 / 3))} km instead of {km(r)} km (each body would circle at half that distance)."),
           ("If we kept the asteroid's tiny wobble anyway", f"the radius would change by a fraction of only about {sci(frac_twobody, 2)}: m₁ becomes m₁ + m₂ in the formula, and m₂ is negligible."),
           ("If the asteroid were lumpy instead of round", "the pull would no longer point exactly at its centre, and the orbit would wobble slightly; the closer the satellite comes to a lumpy body, the bigger the effect.")],
  measure=["Size of the asteroid: several observers time how long a star disappears behind it (a stellar occultation). Each stopwatch reading × the shadow's known speed gives the length of one chord across it.",
           "Mass of the asteroid: track the radio signal of a spacecraft flying past or orbiting it. The Doppler shift reads its speed along the line of sight, and the change in that speed shows how hard the asteroid pulled it (this is how the Dawn spacecraft measured Vesta's mass).",
           "Mass from a moon: the moon's orbit itself, through this exercise's formula, gives m₁. This is how the mass of the asteroid Ida was estimated from its small moon Dactyl."],
  note="Model: a perfectly round (spherically symmetric) asteroid, a satellite far lighter than it, and only the asteroid's gravity acting. Real asteroids are lumpy and spin, so very low orbits are disturbed."),

 step_w("The asteroid's pull on the satellite",
  f"Newton's law of gravitation gives the pull's size: [[G·m₁·m₂/r²|law]]. It points [[inward|warn]], toward the asteroid's centre, so with outward positive it gets a [[minus sign]]. It weakens with distance: at twice the distance, a quarter of the pull.",
  r"\vec F = -\law{\dfrac{G\,m_1 m_2}{r^2}}\,\hat r",
  what_if=[("If the satellite orbited twice as far out (same masses)", f"the pull would drop to a quarter: from {sig(F)} N to {sig(F_2r)} N."),
           ("If the asteroid had twice the mass", f"the pull at the same distance would double, to {sig(2 * F)} N."),
           ("If we forgot the minus sign", "the 'pull' would push the satellite away from the asteroid, and no circular orbit would be possible.")],
  measure=[f"G itself: a Cavendish torsion balance. Two small lead balls on the ends of a light rod hang from a thin fibre; large balls brought near twist it. The twist angle (read from a light spot reflected off a mirror on the fibre) times the fibre's stiffness (found from how slowly the rod swings back and forth) gives the tiny pull, so G = {sci(G, 4)} N·m²/kg².",
           f"Before launch, a spring scale on the asteroid at its pole reads the satellite's weight, m₂·G·m₁/R² = {sig(W_pole)} N (at the equator the spin makes it read less, about {sig(W_eq)} N).",
           "Careful: an accelerometer on the orbiting satellite reads (almost) zero, because it falls freely together with the satellite. The pull has to be inferred from the orbit instead."],
  note="Newton's law of gravitation, valid for these weak fields and slow speeds; the asteroid counts as a point at its centre (step 1)."),

 step_w("Going round in a circle needs an inward acceleration",
  f"Even at steady speed the satellite's [[velocity keeps turning]], and a turning velocity is an acceleration. It points to the centre with size [[ω²r|law]], where the angular speed is [[ω = 2π/T|given]] = {sci(w)} rad/s.",
  r"\vec a = -\law{\omega^2 r}\,\hat r,\qquad \omega=\frac{2\pi}{\given{T}}=" + sci_tex(w) + r"\ \text{rad/s}",
  what_if=[(f"If the period were halved to {sig(T / 2 / 3600)} h at the same radius", "ω doubles and the inward acceleration needed grows four times (it goes as ω²)."),
           ("If the satellite went round backwards", "ω changes sign but ω² does not: the needed acceleration still points inward with the same size."),
           ("If the speed were changing too", "there would also be an acceleration along the circle; the inward part would still be v²/r at each moment.")],
  measure=[f"Time T from the ground: time successive passes of the satellite overhead. The ground turns faster than the satellite goes round, so (for an orbit over the equator, going the same way as the spin) the passes come every {sig(T_pass / 3600)} h, not every {sig(T / 3600)} h; T then follows from 1/T = 1/Tₐ − 1/T_pass.",
           "Acceleration directly: radar-track the satellite's position several times a minute, work out velocities from the changes in position, and divide each change of velocity by the time between them.",
           "Compute it: once r and T are known, a = 4π²r/T² (this is the route we take)."],
  note="Exact for steady circular motion; for an elliptical orbit the distance and the needed acceleration change around the orbit."),

 step_w("Newton's second law: the pull supplies the inward acceleration",
  f"The asteroid's pull is the only force, so it must equal m₂ × the inward acceleration. Both sides are inward, so the minus signs cancel. [[m₂ appears on both sides and cancels|law]]: a pebble and a satellite at the same distance orbit in the same time.",
  r"-\dfrac{G\,m_1 \hl{m_2}}{r^2} = -\hl{m_2}\,\omega^2 r \;\Rightarrow\; \dfrac{G\,m_1}{r^2} = \dfrac{4\pi^2}{T^2}\,r",
  what_if=[(f"If the satellite were 100 times heavier ({sig(100 * m2)} kg)", f"the pull would be 100 times bigger, but so would the mass to accelerate, so the orbit would be unchanged: same {km(r)} km for the same {sig(T / 3600)} h."),
           (f"If we included the Sun's pull (the Sun at 2.4 AU, our example)", f"it is about {sig(a_sun / pull_here * 100, 2)}% of the asteroid's pull, but it acts almost equally on both, so the part that disturbs the orbit (the difference across it, the tidal pull) is at most about {sci(a_tide / pull_here, 2)} of the asteroid's pull."),
           ("If a thruster kept pushing the satellite outward", "the net inward force would be less than m₂ω²r for this radius, so it would drift outward instead of staying on the circle.")],
  measure=["A dropped tool near an orbiting spacecraft keeps pace with it for a long time: different masses, same orbit, as the cancellation predicts.",
           "Torsion-balance tests (Eötvös-type) compare how strongly gravity pulls on different materials; they read a twist angle that would appear if gravitational and inertial mass differed, and find none.",
           "Compare two satellites of different mass at the same radius: their measured periods agree."],
  note="Uses F = ma in an inertial frame centred on the asteroid; valid because the satellite's pull barely accelerates the asteroid (step 1) and the Sun's and other bodies' pulls accelerate both almost equally."),

 step_w("Part (a): solve for the orbit radius",
  f"Gather every r on one side: [[r³ = G·m₁·T²/(4π²)|law]]. Take the cube root: [[r = {km(r)} km|unknown]], about {sig(r / R, 3)} times the asteroid's radius, so the orbit clears the surface. r³ ∝ T² is [[Kepler's third law]].",
  r"\unknown{r}=\left(\frac{G\,m_1\,T^2}{4\pi^2}\right)^{1/3}=" + sci_tex(r) + r"\ \text{m}",
  what_if=[("If the period doubled (20 h)", f"r would grow by 2^(2/3) ≈ 1.59, to {km(r_2T)} km, not double."),
           ("If the asteroid's mass doubled", f"r for the same 10 h period would grow by 2^(1/3) ≈ 1.26, to {km(r_2m)} km."),
           ("Earth check: same formula with Earth's mass and its 23.93 h spin", f"r = {sig(r_geo / 1000, 5)} km from Earth's centre, the real geostationary radius.")],
  measure=["From the asteroid's surface: a lander's laser rangefinder reads the distance to the satellite when it passes straight overhead; add R to get r.",
           "From a telescope: the largest angle between the asteroid and its moon, times the asteroid's distance from us, gives r (if we see the orbit face-on, any angle works; edge-on, use the widest).",
           "From radar: the round-trip time of a radio pulse × light speed ÷ 2 gives the distance to the satellite, and repeated ranges map the orbit."],
  note="Exact for a circular orbit with m₂ ≪ m₁; with both masses it becomes r³ = G(m₁ + m₂)T²/(4π²)."),

 step_w("Part (b): the satellite's speed",
  f"Write the needed acceleration as v²/r instead: G·m₁/r² = v²/r, so [[v = √(G·m₁/r)|law]] = [[{sig(v)} m/s|unknown]]. Check: one lap, 2πr = {km(2 * math.pi * r)} km, in {sig(T / 3600)} h gives the [[same speed]], {sig(2 * math.pi * r / T)} m/s.",
  r"\unknown{v}=\sqrt{\dfrac{G\,m_1}{r}}=\dfrac{2\pi r}{T}=\left(\dfrac{2\pi G m_1}{T}\right)^{1/3}=" + sig(v) + r"\ \text{m/s}",
  what_if=[("If the period doubled (20 h)", f"the satellite would orbit farther out and slower: v drops by 2^(1/3) to {sig(v_2T)} m/s."),
           (f"If it were pushed to 10% more speed ({sig(v_fast)} m/s) at the same radius", f"gravity would be too weak to hold it on this circle, so it would swing out onto an ellipse; it escapes completely only above √2 × v = {sig(v_esc_r)} m/s."),
           ("If the asteroid were twice as massive (same 10 h period)", f"v = (2πG·m₁/T)^(1/3) grows by 2^(1/3), to {sig(v_2m)} m/s.")],
  measure=["Doppler: the satellite's radio beacon has a known frequency; a receiver on Earth reads the shifted frequency, which gives the speed along the line of sight. After removing the shift from the asteroid's own motion, the biggest shift left around the orbit gives v (if we see the orbit edge-on; tilted, it gives less).",
           "Distance ÷ time: measure r (step 5) and T (step 3) and compute 2πr/T.",
           "Star tracker plus radar: successive measured positions a known time apart give velocity directly."],
  note="Holds for a circular orbit only; on an ellipse the speed changes around the orbit."),

 step_w("Part (c): an orbit that looks still from the spinning asteroid",
  f"The asteroid spins once every [[Tₐ = {sig(Ta / 3600)} h|given]]. A satellite looks still to someone on it if it goes round [[with the same period, in the same direction, over the equator|warn]]. The step-5 formula with Tₐ gives [[r = {km(r_s)} km|unknown]], above the surface ({km(R)} km).",
  r"\unknown{r_\text{s}}=\left(\frac{G\,m_1\,\given{T_a}^2}{4\pi^2}\right)^{1/3}=" + sci_tex(r_s) + r"\ \text{m}",
  what_if=[("If the asteroid spun once every 24 h", f"the stationary orbit would be farther out, at {km(r_s_24)} km."),
           ("If it spun once every 2 h", f"the formula gives {km(r_s_fast)} km, just above the surface. Any spin faster than {sig(T_skim / 3600, 3)} h puts it inside the rock: no stationary orbit exists."),
           ("If the satellite had period Tₐ but went round the opposite way to the spin", "it would cross the observer's sky at twice the rate the stars do, once every Tₐ/2; going the wrong way, no orbit can look still.")],
  measure=["Spin period Tₐ: a photometer (a camera reading brightness) records the asteroid's light over hours. An elongated asteroid brightens twice per turn, so Tₐ is the time between every second peak.",
           "Stationarity check: a theodolite on the surface reads the satellite's elevation angle and its horizontal angle measured from a fixed landmark (a compass is useless there: an asteroid has no usable magnetic field); both stay constant for a correctly placed satellite.",
           "Earth example: a fixed satellite dish never needs to move to follow a geostationary TV satellite."],
  note="MIT's transcript for this part could not be fetched; this result is our own derivation, checked by an independent reviewer. A circular orbit with period Tₐ but tilted to the equator would swing north and south each turn, tracing a figure-of-eight in the sky instead of hanging still. A real spinning asteroid is slightly flattened, which shifts the radius a little."),
]

exercise(
 "25-orbit-around-asteroid", 25, "A satellite circling an asteroid", "Circular orbits: gravity, Kepler's third law, stationary orbits",
 "PS.3.1 Worked Example: Orbital Circular Motion",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-3-circular-motion/ps-3-1-worked-example-orbital-circular-motion/",
 "Someone standing on a round asteroid (mass m₁, radius R) watches a small satellite (mass m₂) go round it on a circle, once every period T. (a) How far from the asteroid's centre is the orbit? (b) How fast does the satellite move? (c) The asteroid spins once every Tₐ. At what radius would a satellite seem to hang still in the sky above the observer?",
 [("m₁", "asteroid mass", f"{sci(m1, 2)} kg (our example)"),
  ("R", "asteroid radius", f"{km(R)} km (our example)"),
  ("m₂", "satellite mass", f"{sig(m2)} kg (our example; it cancels)"),
  ("T", "satellite's orbital period", f"{sig(T / 3600)} h (our example)"),
  ("Tₐ", "asteroid's spin period", f"{sig(Ta / 3600)} h (our example)"),
  ("G", "gravitational constant", f"{sci(G, 4)} N·m²/kg² (measured)")],
 steps,
 r"r=\left(\frac{G m_1 T^2}{4\pi^2}\right)^{1/3},\quad v=\sqrt{\frac{G m_1}{r}}=\left(\frac{2\pi G m_1}{T}\right)^{1/3},\quad r_\text{s}=\left(\frac{G m_1 T_a^2}{4\pi^2}\right)^{1/3}",
 "Parts (a) and (b) match MIT's worked-example transcripts: r³ = G·m₁·T²/(4π²) (MIT notes this is Kepler's third law) and v = √(G·m₁/r). MIT's transcript for part (c) could not be retrieved, so r_s is our own derivation (the part-(a) formula with Tₐ), confirmed by an independent reviewer's separate derivation and by reproducing Earth's measured geostationary radius. The build also checks every result against a bisection root search and a numerical simulation of the orbit.",
 course="8.01", verified="official",
)
