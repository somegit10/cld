import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 1, Problem 4 (assigned from the textbook as Y&F 21.9).
# How far apart must an electron and a proton be for the electric force between them
# to equal the electron's weight? MIT's solution sets m_e g = k e^2 / r^2, so
# r = sqrt(k e^2 / (m_e g)), and finds r ~ 5.1 m (with k = 9.0e9, m_e = 9.1e-31 kg, g = 9.8 m/s^2).
# Picture used here (ours): a proton held fixed directly above a free electron, so its pull
# holds the electron up against gravity. Steps 6-8 (atomic scale, stability, stray fields) are ours.
# ---------------------------------------------------------------------------
k = 8.9875517923e9          # Coulomb constant, N m^2/C^2 (CODATA 2018)
e = 1.602176634e-19         # elementary charge, C (exact in SI since 2019)
me = 9.1093837015e-31       # electron mass, kg (CODATA 2018)
mp = 1.67262192369e-27      # proton mass, kg (CODATA 2018)
g = 9.8                     # m/s^2, as in MIT's solution
hbar = 1.054571817e-34      # J s (exact in SI since 2019)
c = 299792458.0             # m/s (exact)
alpha = 7.2973525693e-3     # fine-structure constant (CODATA 2018)
a0 = 5.29177210903e-11      # Bohr radius, m (CODATA 2018)
G = 6.67430e-11             # gravitational constant, N m^2/kg^2 (CODATA 2018)
m_mu_over_me = 206.7682830  # muon/electron mass ratio (CODATA 2018)
M_earth = 5.972e24          # kg
g_moon = 1.62               # m/s^2
E_air = 100.0               # V/m, fair-weather atmospheric field (our example)
E_air_hi = 150.0            # V/m, upper end of the typical fair-weather range


def sci(x, n=3):
    """Plain-text scientific notation, e.g. 8.93 × 10⁻³⁰."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{man:.{n - 1}f} × 10{sup}"


def pow10(ex):
    """10 to an integer power in plain text, e.g. 10³⁹."""
    return "10" + str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))


def tex(x, n=3):
    """KaTeX scientific notation."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    return f"{man:.{n - 1}f}\\times10^{{{ex}}}"


F_el = lambda r, q1=e, q2=e: k * q1 * q2 / r ** 2   # size of the Coulomb force

# Step 2: weight
W = me * g
Wp = mp * g
W_moon = me * g_moon
d_sand = 0.5e-3
W_sand = math.pi / 6 * d_sand ** 3 * 2650 * g   # 0.5 mm quartz grain
e_over_m = e / me

# Step 3: the pull at sample distances
F1 = F_el(1.0); F2 = F_el(2.0); F10 = F_el(10.0)
check(F1 / F2, 4.0, "doubling r quarters the force")
# independent route for k: k = alpha hbar c / e^2
check(k, alpha * hbar * c / e ** 2, "k from the fine-structure constant", rel=1e-8)
n_per_C = 1 / e

# Step 5: the balance distance
r = math.sqrt(k * e ** 2 / (me * g))
check(F_el(r), W, "plug back: k e^2/r^2 = m_e g")
ratio1 = F1 / W
check(r, math.sqrt(ratio1) * 1.0, "route 2: r = sqrt(pull at 1 m / weight) metres")
# route 3: bisection on the net force
lo, hi = 0.1, 100.0
for _ in range(200):
    mid = (lo + hi) / 2
    if F_el(mid) > W: lo = mid
    else: hi = mid
check(lo, r, "route 3: bisection for zero net force", rel=1e-12)
r_mit = math.sqrt(9.0e9 * 1.602e-19 ** 2 / (9.1e-31 * 9.8))  # MIT's rounded inputs
check(round(r_mit, 1), 5.1, "MIT's rounded inputs give 5.1 m")
check(round(r, 1), 5.1, "our value rounds to MIT's 5.1 m")
r_moon = math.sqrt(k * e ** 2 / (me * g_moon))
check(r_moon, r * math.sqrt(g / g_moon), "Moon: r scales as 1/sqrt(g)")
r_alpha = math.sqrt(k * 2 * e * e / (me * g))
check(r_alpha, r * math.sqrt(2), "charge 2e above: r grows by sqrt 2")
r_proton_hangs = math.sqrt(k * e ** 2 / (mp * g))
check(r_proton_hangs, r * math.sqrt(me / mp), "swap roles: proton held up by electron")
a_wrong = g + F_el(r) / me
check(a_wrong, 2 * g, "proton below: both forces down, a = 2g")
ratio_eg = k * e ** 2 / (G * me * mp)              # electric / gravitational attraction, e-p
check(ratio_eg, alpha / (G * me * mp / (hbar * c)), "e-p force ratio from alpha and the gravitational coupling", rel=1e-8)
grav_coupling = G * me * mp / (hbar * c)
m_planck = math.sqrt(hbar * c / G)

# Step 6: atomic scale
ratio_bohr = F_el(a0) / W
check(ratio_bohr, (r / a0) ** 2, "pull at a0 / weight = (r/a0)^2")
ratio_1cm = F_el(0.01) / W
check(ratio_1cm, (r / 0.01) ** 2, "pull at 1 cm / weight")
a_1cm = (ratio_1cm - 1) * g                       # net upward acceleration 1 cm below the proton
r_mu = math.sqrt(k * e ** 2 / (m_mu_over_me * me * g))
check(r_mu, r / math.sqrt(m_mu_over_me), "muon: r shrinks by sqrt of the mass ratio")
g_ns = 1e12                                       # m/s^2, order of a neutron star's surface gravity
r_ns = math.sqrt(k * e * e / (me * g_ns))
check(r_ns, r * math.sqrt(g / g_ns), "neutron star: r scales as 1/sqrt(g)")
lam_ion_nm = 91.1753                              # hydrogen ionisation threshold wavelength, nm
E_ion_eV = 2 * math.pi * hbar * c / (lam_ion_nm * 1e-9) / e
check(round(E_ion_eV, 1), 13.6, "91.2 nm photon carries 13.6 eV")
E_bohr_eV = k * e ** 2 / (2 * a0) / e                 # hydrogen binding energy from the 1/r pull
check(round(E_bohr_eV, 1), round(E_ion_eV, 1), "binding energy ke^2/(2 a0) = 13.6 eV")

# Step 7: stability. y = downward slip (away from the proton).
dy = 1e-3
frac = 1 - (r / (r + dy)) ** 2                  # net downward force / W after a 1 mm slip
check(frac, 2 * dy / r, "small-slip net force ~ 2y/r times W", rel=2e-3)
lam = math.sqrt(2 * g / r)                      # growth rate of the linearised motion
t10 = math.acosh(10) / lam                      # time for a 1 mm slip (from rest) to reach 10 mm
# independent route: integrate the full (non-linear) vertical motion numerically
def fall_time(y0, ytarget, dt=1e-5):
    y, v, t = y0, 0.0, 0.0
    while y < ytarget:
        a = g - F_el(r + y) / me
        v += a * dt; y += v * dt; t += dt
    return t
check(fall_time(dy, 10 * dy), t10, "1 mm -> 10 mm time: simulation vs cosh formula", rel=5e-3)
T_side = 2 * math.pi * math.sqrt(r / g)         # sideways: like a pendulum of length r
# independent route for the sideways stiffness: numerically differentiate the horizontal force
s = 1e-6
Fx = -F_el(math.hypot(r, s)) * s / math.hypot(r, s)
check(-Fx / s, me * g / r, "sideways restoring stiffness = m_e g / r", rel=1e-6)
check(T_side, 2 * math.pi * math.sqrt(me / (me * g / r)), "sideways period from stiffness")
tau = 1 / lam                                   # e-folding time of a vertical error
lam_moon = math.sqrt(2 * g_moon / r_moon)
dx_q = 1e-3
dv_q = hbar / (2 * me * dx_q)                   # quantum speed spread if confined to 1 mm

# Step 8: stray fields
F_air = e * E_air
ratio_air = F_air / W
E_needed = W / e
check(E_needed * e, W, "field that matches the weight")
h_image = r / 2                                  # grounded metal floor: image charge at distance 2h
check(F_el(2 * h_image), W, "image-charge pull equals weight at h = r/2")
# independent route: integrate the pull of the induced surface charge,
# sigma(rho) = -e h / (2 pi (rho^2 + h^2)^(3/2)); vertical pull = integral k e |sigma| h / (rho^2+h^2)^(3/2) dA
def induced_pull(h, n=200000):
    tot = 0.0
    for i in range(n):                           # substitute rho = h tan(u), u in [0, pi/2)
        u = (i + 0.5) * (math.pi / 2) / n
        rho = h * math.tan(u)
        drho = h / math.cos(u) ** 2 * (math.pi / 2) / n
        sigma = e * h / (2 * math.pi * (rho ** 2 + h ** 2) ** 1.5)
        tot += k * e * sigma * h / (rho ** 2 + h ** 2) ** 1.5 * 2 * math.pi * rho * drho
    return tot
check(induced_pull(h_image), W, "surface-charge integral equals the image-charge pull", rel=1e-6)
# what-if: metal floor 1 m below the electron, proton still r above the electron
h1 = 1.0
down_1 = W + F_el(2 * h1)                        # weight + pull of the electron's own image
up_1 = F_el(r) + F_el(2 * h1 + r)                # proton + push of the proton's image (charge -e)
net_down_1 = (down_1 - up_1) / W
check(net_down_1, (r / (2 * h1)) ** 2 - (r / (2 * h1 + r)) ** 2, "floor 1 m below: net force in weights")
V_probe_lo, V_probe_hi = E_air * 1.0, E_air_hi * 1.0   # probe 1 m up in a uniform field

s_r = sig(r, 3)
s_W = sci(W)

W_ = [
 # Step 1: picture and directions
 [why("Why does the proton pull the electron up, toward itself?",
      "The electric force on the electron points straight at the proton, and the proton is directly above it, so the force points up.",
      "It points at the proton, rather than away from it, because the two charges have opposite signs, and opposite charges attract.",
      "Opposite charges attract because that is what Coulomb's law says: the force is proportional to the product q₁q₂, repulsive when the product is positive and attractive when it is negative, and (−e)(+e) is negative.",
      "Coulomb's law says this because it was written to sum up experiments: objects charged alike are always seen to repel and objects charged oppositely to attract, and Coulomb's torsion balance measured how the force depends on the charges and the distance.",
      "In the modern quantum theory of electromagnetism this pattern is tied to the force being carried by the photon, a particle of spin 1: exchanging a spin-1 particle makes like charges repel and unlike charges attract (gravity, carried by spin 2, makes all masses attract). Why nature's electric force works this way is not explained further.",
      root="coulomb"),
  why("Why does the electron's weight point straight down?",
      "'Down' is defined as the direction a plumb line hangs, and a plumb line hangs along gravity's pull at that spot.",
      "Gravity's pull there points almost exactly toward Earth's centre; Earth's spin and its slight flattening tilt the plumb line away from that direction by at most about 0.2°.",
      "It points (nearly) toward the centre because the Earth is nearly a sphere built of nearly spherical layers, and such a body pulls on outside objects as if all its mass sat at its centre.",
      "A sphere does that because when you add the pulls of all its parts, the sideways pieces cancel in pairs by symmetry, and what remains equals the pull of one point mass at the centre (Newton's shell theorem).",
      "That result depends on each piece pulling toward itself with a strength that falls as 1/r², which is Newton's law of gravitation.",
      root="newton-gravity"),
  why("Why may we call 'up' positive?",
      "Because any choice of positive direction gives the same physical answer: picking 'up' only decides which forces get a plus sign.",
      "It gives the same answer because flipping the axis flips the sign of every force component together, so an equation like 'sum of forces = 0' stays true.",
      "Every component flips together because a component only says how much of an arrow lies along +y; reversing +y reverses each 'how much' while the arrows themselves stay put.",
      "The arrows stay put because the forces are real pulls on the electron that exist before we draw any axis.",
      "An axis is a label we add to describe them, not a feature of nature.",
      root="def-coordinates")],
 # Step 2: weight
 [why("Why is the electron's weight m_e × g?",
      "If gravity were the only force, the electron would fall with acceleration g, and Newton's second law then says the force causing that acceleration is m_e × g.",
      "It would fall with acceleration g because every object near Earth's surface does, whatever its mass.",
      "Every object does because gravity's pull on a body is proportional to the same mass that resists being accelerated, so in a = F/m the mass cancels.",
      "That proportionality is the equivalence principle, tested with ordinary matter to better than 1 part in 10¹⁴.",
      "We apply it to the electron because electrons are part of every tested sample, so the tests include bound electrons; a single free electron's fall has never been cleanly measured, because stray electric fields swamp its weight (step 8).",
      root="gravity-g"),
  why(f"Why is m_e = {sci(me)} kg?",
      "It is the measured mass of the electron (CODATA 2018: 9.1093837015 × 10⁻³¹ kg), rounded.",
      "We must use a measured value because no accepted theory predicts the electron's mass.",
      "No theory predicts it because in the Standard Model the electron's mass is set by how strongly it couples to the Higgs field, and that coupling strength is an input to the theory, not an output.",
      "It is an input because the theory's symmetries allow any value for it; nothing in its structure picks one.",
      "So the number is read off experiments; the most precise one traps a single carbon nucleus with one electron bound to it (the ion ¹²C⁵⁺) in a Penning trap, and comparing two of its measured frequencies, with the help of quantum electrodynamics theory, gives the electron's mass relative to the carbon atom to a few parts in 10¹¹.",
      root="measurement")],
 # Step 3: Coulomb pull
 [why("Why does the pull fall off as 1/r²?",
      "The pull on the electron is its charge times the proton's electric field at its position, and that field's strength is proportional to how densely the proton's field lines pass through that region.",
      "The density falls as 1/r² because the same total number of lines crosses every sphere centred on the proton, spread evenly over it, and a sphere's area is 4πr².",
      "The same total crosses every sphere because Gauss's law ties the flux through any closed surface to the charge inside it alone, and every such sphere encloses just the proton; the lines are spread evenly because a point charge at rest picks out no direction in space.",
      "Gauss's law is one of Maxwell's equations, which sum up all experiments on electric and magnetic fields.",
      "The 1/r² shape it implies has been tested directly in the lab: writing the force as 1/r^(2+q), experiments with nested charged shells find |q| below about 10⁻¹⁵.",
      root="maxwell"),
  why("Why may we treat the proton and the electron as points?",
      "Every bit of each particle's charge is at almost exactly the same distance from the other particle, so the separate pulls add up to the pull of a single point.",
      "Almost the same distance because both particles are vastly smaller than metres: the proton's charge radius is about 0.84 × 10⁻¹⁵ m, and the electron shows no measurable size at all.",
      "The proton is that small because its charge is carried by quarks held together by the strong force, which confines them within about 10⁻¹⁵ m; the electron shows no size because, as far as every experiment can tell, it has no parts.",
      "We know these sizes from scattering: electrons fired at protons scatter less at large angles than they would from a point charge, which reveals the proton's spread-out charge, while high-energy electron collisions show no such sign of structure down to roughly 10⁻¹⁸ m.",
      "Why the strong force confines quarks at that particular scale, and whether the electron has structure at still smaller scales, are not derived; they are what measurements show.",
      root="measurement"),
  why(f"Why is k = {sig(k / 1e9, 3)} × 10⁹ N·m²/C²?",
      f"k is the force, in newtons, between two charges of one coulomb each held one metre apart, and that force would be about {sig(k / 1e9, 2)} × 10⁹ N.",
      f"It is that huge because a coulomb is a huge amount of charge, about {sci(n_per_C)} elementary charges, and the force grows as the product of the charges.",
      "The coulomb is that big because it was sized for currents in everyday wires (one ampere is one coulomb per second), not for charges at rest.",
      f"Once the unit's size is fixed (since 2019 by setting e = 1.602176634 × 10⁻¹⁹ C exactly), the only other ingredient in k is nature's own strength of electric forces: k = αħc/e², where α ≈ 1/{sig(1 / alpha, 3)} is the fine-structure constant, a pure number that no choice of units can change.",
      f"α is a measured number: no accepted theory explains why it is about 1/{sig(1 / alpha, 3)}.",
      root="measurement")],
 # Step 4: balance condition
 [why("Why must the two forces be exactly equal in size for the electron to stay put?",
      "Only two forces act on the electron, one up and one down, so they add to zero only if they are equal in size.",
      "They must add to zero because Newton's second law says net force = mass × acceleration, and the electron's acceleration must be zero.",
      "Its acceleration must be zero because 'staying put' means its velocity stays at zero, and acceleration is the rate of change of velocity: a velocity that never changes has zero rate of change.",
      "Net force is tied to acceleration, not to velocity, because an object with no net force keeps whatever velocity it has (Newton's first law); force is what changes motion, not what keeps it going.",
      "That forces change motion in proportion to the force and in inverse proportion to the mass is what experiments find, from air-track gliders to spacecraft.",
      root="newton2"),
  why("Why do only forces acting ON the electron matter?",
      "We want the electron's motion, and Newton's second law gives a body's acceleration from the net force on that same body.",
      "The law involves only that body's forces because a force is defined by what it does to the body it acts on: it changes that body's momentum.",
      "The definition gets its content from force laws that say how big each force on a body is; here Coulomb's law gives the pull on the electron and gravity gives its weight, so forces on the proton (its weight, the push of whatever holds it, the electron's pull back on it) never enter the electron's equation.",
      "Those forces on the proton could affect the electron only by moving the proton, which is held fixed; the pull on the electron depends only on the two charges and their distance, not on the proton's mass or on how it is held.",
      "Coulomb's law for charges at rest contains only the charges and the distance; nothing in it refers to the mass of either particle.",
      root="coulomb")],
 # Step 5: solve
 [why("Why does r come out as the square root of ke²/(m_e g)?",
      "Multiplying both sides of ke²/r² = m_e g by r² and dividing by m_e g leaves r² = ke²/(m_e g); taking the square root gives r.",
      "Those moves are allowed because doing the same thing to two equal quantities keeps them equal, as long as we never divide by zero (m_e g is not zero).",
      "Doing the same thing keeps them equal because 'equal' means they are the same number, and the same operation on the same number gives the same result.",
      f"The square root has two answers, ±, because squaring loses the sign: (−{s_r})² = ({s_r})². We keep the positive one because r is a distance, and a distance is never negative.",
      "These are rules of arithmetic and algebra, true whatever the physics.",
      root="math"),
  why(f"Why is the answer as large as {s_r} m when atoms are only about 10⁻¹⁰ m across?",
      f"r² = ke²/(m_e g) is the ratio (pull at 1 m) ÷ (weight) times 1 m², and that ratio is only {sig(ratio1, 3)}, so r = √{sig(ratio1, 3)} m ≈ {s_r} m.",
      f"The ratio is modest, although the electric attraction between an electron and a proton is about {sci(ratio_eg, 2)} times their gravitational attraction, because the electron's weight is gravity from the whole Earth, about {sci(M_earth, 1)} kg, not from one particle.",
      "The whole Earth contributes because gravity from every piece of it adds up and no piece cancels another.",
      "No piece cancels because every mass attracts: unlike charge, mass has no negative kind.",
      "That no negative mass exists is an observed fact; even antimatter falls down (in 2023 the ALPHA-g experiment at CERN saw antihydrogen atoms fall, consistent with ordinary gravity).",
      root="measurement")],
 # Step 6: atomic scale
 [why(f"Why is the pull at the Bohr radius ({sci(r / a0)})² times the pull at {s_r} m?",
      "Because the pull is proportional to 1/r² at both distances, so the ratio of the pulls is the square of the inverse ratio of the distances.",
      f"It is the inverse ratio squared because dividing by a fraction turns it upside down: (1/a₀²) ÷ (1/r²) = r²/a₀² = ({s_r} m ÷ a₀)².",
      "We may use the same 1/r² at a₀ as at metres because Coulomb's law has been checked at atomic distances: together with quantum mechanics it predicts hydrogen's spectral lines to many decimal places.",
      "Those lines test the power law because hydrogen's energy levels depend on the exact shape of the attraction: with a pure 1/r² force, states such as 2s and 2p have (almost) the same energy, and any other power law would split them and shift the lines far more than the tiny, well-understood corrections actually seen.",
      "Coulomb's law is the experimental law that these measurements confirm.",
      root="coulomb"),
  why("Why can atomic physics and chemistry ignore gravity completely?",
      f"Because inside an atom the electric pull on an electron is about {sci(ratio_bohr, 2)} times its weight, so the weight shifts nothing anyone can measure in an atom or a chemical bond.",
      f"The ratio is that large because the pull grows as 1/r² while the weight does not depend on the distance at all: going from {s_r} m to a₀ ({sci(r / a0, 2)} times closer) multiplies the pull by the square of that factor.",
      f"And already at {s_r} m the pull matched the weight, although the weight is the pull of the entire Earth; that is possible only because, particle for particle, electric forces dwarf gravity: an electron and a proton attract electrically about {sci(ratio_eg, 2)} times more strongly than gravitationally.",
      f"The gap is that big because the electric strength between two unit charges, α ≈ 1/{sig(1 / alpha, 3)} in natural units, is a modest number, while the gravitational strength between an electron and a proton, Gm_em_p/(ħc), is only about {sci(grav_coupling, 2)}: their masses are tiny compared with the Planck mass (about {sci(m_planck, 2)} kg), the scale at which gravity between two particles would rival electric forces.",
      "Why elementary particles are so light compared with the Planck mass (one form of the 'hierarchy problem') has no accepted explanation.",
      root="frontier")],
 # Step 7: stability
 [why("Why does a 1 mm slip downward weaken the pull by about 2 × (slip ÷ r) of the weight?",
      f"Because the pull falls as 1/r²: after the slip the pull is (r/(r + y))² times what it was, that is W × (1 + y/r)⁻², with y/r = 1 mm ÷ {s_r} m.",
      "(1 + x)⁻² ≈ 1 − 2x when x is small, so the pull drops by about 2x = 2y/r of the weight.",
      "That approximation holds because any smooth curve looks like a straight line (its tangent) when you zoom in close enough, and the tangent to u⁻² at u = 1 has slope −2.",
      "The slope of uⁿ is n·uⁿ⁻¹, so for n = −2 at u = 1 it is −2.",
      "That rule for slopes is proved from the definition of the derivative as a limit; it is mathematics, not physics.",
      root="math"),
  why("Why does the slip keep growing instead of dying away?",
      "After a downward slip the pull is smaller but the weight is not, so the net force points down, away from the balance point (after an upward slip it points up, again away).",
      "A net force pointing away from the balance point accelerates the electron farther away, which makes the slip bigger.",
      f"A bigger slip makes the imbalance bigger (the net force is about 2 m_e g × slip ÷ r, growing in proportion to the slip), so the acceleration away grows too and the slip feeds on itself, growing like cosh(λt) with λ = {sig(lam, 3)} s⁻¹.",
      "A force that grows with the displacement and points away gives runaway growth, the mirror image of a spring, whose force points back and gives oscillation: y'' = +λ²y instead of y'' = −ω²y.",
      "That the net force sets the acceleration (not the velocity), so a sustained push away makes the electron speed up, is Newton's second law.",
      root="newton2"),
  why("Why does a sideways nudge make the electron swing back, like a pendulum?",
      "After a sideways nudge the line to the proton tilts, so the pull, which points along that line, gains a small sideways part pointing back toward the vertical below the proton.",
      "It has a sideways part because a force along a tilted line splits into a vertical and a horizontal piece, the horizontal piece being (pull) × sine of the tilt ≈ (pull) × s/r for a nudge s; since the pull ≈ m_e g, that is m_e g s/r, exactly what a string of length r gives a pendulum bob.",
      "The pull lies along the tilted line because Coulomb's force between two point charges always acts along the line joining them.",
      "It acts along that line because two point charges at rest single out only that one direction; a force tilted off it would have to prefer one side, and nothing in the setup does.",
      "Coulomb's law is the experimental law describing that force.",
      root="coulomb"),
  why("Why can't any arrangement of fixed charges hold the electron stably in every direction?",
      "Earnshaw's theorem says no set of fixed charges (plus uniform gravity) can make a point where a charge is pushed back from every direction.",
      "It holds because a stable point needs the force to point inward from every side, so the total force field would have a net inward flux through any small sphere around that point.",
      "That is impossible for the electric part: Gauss's law says the electric flux out of a small sphere equals the charge inside divided by ε₀, and a sphere around an empty point holds no charge, so the flux is zero (as much in as out).",
      "Uniform gravity adds nothing to the flux, because a uniform field has as much flux in as out of any small sphere.",
      "Gauss's law is one of Maxwell's equations; real traps (Penning and Paul traps) get round Earnshaw by adding a magnetic field or a rapidly alternating electric field.",
      root="maxwell")],
 # Step 8: stray fields
 [why(f"Why would the ordinary electric field in the air outdoors (about {sig(E_air)} V/m) overwhelm the electron's weight?",
      f"The force on the electron from a field E is eE, here {sci(F_air)} N, while its weight is only {s_W} N: {sci(ratio_air, 2)} times smaller.",
      f"The gap is that huge because the field that would match the weight, m_e g/e = {sci(E_needed)} V/m, is tiny: the electron carries a full unit of charge but almost no mass (e/m_e ≈ {sci(e_over_m)} C/kg).",
      f"And about {sig(E_air)} V/m is ordinary outdoors because, in fair weather, the ground carries a negative charge and the upper atmosphere a positive one, a few hundred thousand volts apart.",
      "That charge separation is kept up by thunderstorms and electrified clouds around the world, which carry negative charge down to the ground, while the fair-weather air slowly leaks it back.",
      "This 'global electric circuit' is a measured feature of the atmosphere: the fair-weather field rises and falls each day in step with worldwide thunderstorm activity (the 'Carnegie curve', from ocean measurements in the 1920s).",
      root="measurement"),
  why(f"Why would a metal floor {sig(h_image, 3)} m below the electron pull it down as hard as gravity?",
      "The electron repels free electrons in the metal surface, leaving a patch of positive charge right under it, and that positive patch pulls it down.",
      f"For a large flat grounded metal sheet, that patch pulls exactly as hard as a single charge +e placed as far below the surface as the electron is above it (an 'image charge'), so at height h the pull is ke²/(2h)², equal to the weight when 2h = {s_r} m.",
      "The image-charge trick gives the exact answer because its field makes the metal surface a place of constant voltage, as a conductor in equilibrium must be, and only one field fits that condition.",
      "A conductor's surface must be at constant voltage because otherwise a field along the surface would push its free electrons, and they move until no such field remains.",
      "Only one field fits because Maxwell's equations for charges at rest, given the charges and the voltages on the boundaries, have exactly one solution (the uniqueness theorem).",
      root="maxwell")],
]
_W = iter(W_)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)

steps = [
 step_w("Draw the picture: a proton holds up an electron",
  "Picture a [[proton|given]] held fixed, with a free [[electron|given]] directly [[below it|given]]. Two forces act on the electron: Earth's gravity pulls it [[down|warn]], and the proton's electric attraction pulls it [[up|law]], toward the proton. We call [[up positive]]. The question: at what distance [[r|unknown]] do the two pulls cancel?",
  r"\text{on the electron: } \law{F_\text{e}}\ (\uparrow) \quad \text{and} \quad W = m_e g\ (\downarrow), \qquad +\ \text{is up}",
  what_if=[("If the proton were placed below the electron instead",
            f"both forces would point down; at the balance distance the electron would accelerate down at g + g = {sig(a_wrong, 3)} m/s², twice free fall."),
           ("If a fixed electron sat below the free electron instead of a proton above",
            f"the push would be a repulsion of the same size, so the same distance, {s_r} m, would balance the weight: only the size of the force matters for the balance."),
           ("If we called down positive",
            "every force would change sign (weight +, pull −), but the condition 'they add to zero' would give exactly the same distance.")],
  measure=["Hang a plumb line: the string shows the local 'down' direction, which is the direction of the weight.",
           "In an electron deflection tube, connect the two built-in deflection plates to a power supply (a voltmeter across them reads the voltage between them): the glowing beam bends toward the plate at higher voltage, and swapping the leads swaps the bend, showing that electrons are pulled toward positive charge.",
           "Hang two light foil-covered balls on threads; charge one by touching it with glass rubbed with silk (positive) and the other with PVC rubbed with wool (negative): they swing toward each other, while two balls charged from the same rod swing apart."],
  note="Our picture: the proton is held fixed by something we do not need to describe; MIT's problem only asks for the distance at which the two forces are equal in size."),

 step_w("The electron's weight is unbelievably small",
  f"Weight is mass times g. The electron's mass is [[m_e = {sci(me)} kg|given]] and [[g = {sig(g)} m/s²|given]] (the value MIT uses), so its weight is [[W = {s_W} N|unknown]]. For comparison, a 0.5 mm grain of sand weighs about {sci(W_sand, 2)} N, roughly {sci(W_sand / W, 1)} times as much.",
  r"\hl{W = m_e g} = (" + tex(me) + r"\ \text{kg})(" + sig(g) + r"\ \text{m/s}^2) = \unknown{" + tex(W) + r"\ \text{N}}",
  what_if=[(f"If the experiment were done on the Moon (g = {sig(g_moon)} m/s²)",
            f"the weight would drop to {sci(W_moon)} N, about {sig(g / g_moon, 2)} times less."),
           ("If we hung a proton instead of an electron",
            f"its weight would be {sci(Wp)} N, {sig(mp / me, 4)} times more, because the proton is that many times heavier."),
           ("If we used g = 9.81 m/s² instead of 9.8",
            f"the weight would grow by only {sig((9.81 / 9.8 - 1) * 100, 2)}%, to {sci(me * 9.81)} N; g itself varies by about 0.5% over Earth's surface.")],
  measure=["Measure g with a pendulum: time 20 swings with a stopwatch and divide by 20 to get the period T, measure the length L with a tape, then g = 4π²L/T².",
           "Hold a phone still and read its raw accelerometer: at rest it reports about 9.8 m/s² (it senses the push of its support, which balances gravity).",
           "Measure e/m with an e/m tube: a voltmeter reads the accelerating voltage V, an ammeter reads the Helmholtz-coil current I, which sets the field B (computed from I, the number of turns and the coil radius), and a scale behind the glowing circular beam gives its radius R; e/m = 2V/(B²R²). Dividing the known e by it gives m_e."],
  note="No balance can weigh a single electron; its weight is computed from its measured mass. Nobody has cleanly watched a free electron fall: in 1967 Witteborn and Fairbank timed very slow electrons travelling along a shielded vertical copper tube and found almost no net force on them, which they attributed to electric fields produced by the tube itself; how to interpret that result is still debated."),

 step_w("The electric pull between them: Coulomb's law",
  f"Opposite charges [[+e|given]] and [[−e|given]] at distance r attract with a force [[k e²/r²|law]], with [[k = {sig(k / 1e9, 4)} × 10⁹ N·m²/C²|given]] and [[e = {sci(e, 4)} C|given]]. At 1 m that is [[{sci(F1)} N]], about {sig(ratio1, 3)} times the electron's weight. Double the distance and it drops to a quarter.",
  r"\law{F_\text{e} = \dfrac{k e^2}{r^2}}, \qquad F_\text{e}(1\ \text{m}) = " + tex(F1) + r"\ \text{N}",
  what_if=[("If r were 2 m instead of 1 m", f"the pull would fall to {sci(F2)} N, a quarter, still {sig(F2 / W, 3)} times the weight."),
           ("If r were 10 m", f"the pull would be {sci(F10)} N, only {sig(F10 / W, 2)} of the weight: too weak, and the electron would fall."),
           ("If the upper particle carried charge 2e (an alpha particle)", f"the pull at 1 m would double to {sci(2 * F1)} N.")],
  measure=[f"No instrument can feel {sci(F1, 2)} N, so the law is tested with larger charges: on Coulomb's torsion balance the twist angle × the fibre's torsion constant ÷ the arm length gives the force between two charged spheres, which falls to ¼ when their distance doubles.",
           "Measure k through ε₀ (k = 1/(4πε₀)): an LCR meter reads the capacitance C of two parallel plates of area A and gap d, and ε₀ = Cd/A (use a gap much smaller than the plates, and subtract the capacitance of the leads).",
           "e is fixed exactly by the SI definition; historically it was measured with Millikan's oil drops, timing (with a stopwatch through a microscope) drops falling and rising between charged plates."],
  note="Coulomb's law is for charges at rest; we treat the electron as at rest, held at the balance point."),

 step_w("Balance: the pull must equal the weight",
  "For the electron to stay still its [[acceleration is zero|law]], so by Newton's second law the [[net force is zero|law]]. With one force up and one down, that means the two have [[equal size|unknown]]. Only forces acting on the electron count.",
  r"\sum F = \law{\dfrac{k e^2}{r^2}} - m_e g = 0 \;\Rightarrow\; \hl{\dfrac{k e^2}{r^2} = m_e g}",
  what_if=[("If the pull were 1% too strong", f"the electron would accelerate up at {sig(0.01 * g, 2)} m/s² and move {sig(0.5 * 0.01 * g * 100, 2)} cm toward the proton in the first second."),
           ("If the pull were 1% too weak", f"it would accelerate down at {sig(0.01 * g, 2)} m/s² and drift away; step 7 shows the drift then speeds up."),
           ("If the electron were moving slowly upward when it passed the balance point", "the net force there would still be zero, so its velocity would not change at that instant; but as it moves the distance changes, so the balance holds only at that one height.")],
  measure=["Large-scale analogue: rest a small charged ball on a top-pan balance and lower an oppositely charged plate above it; the reading falls as the pull grows and reaches zero when the pull equals the ball's weight.",
           "In Millikan's apparatus, adjust the plate voltage until a charged oil drop hangs still in the microscope: then qE = mg for that drop (ignoring the tiny buoyancy of the air), the same balance idea.",
           "Check 'not accelerating' by filming the object at a known frame rate: equal positions in every frame mean zero velocity and zero acceleration."],
  note=f"This is the classical picture of a point particle at rest. Quantum mechanics forbids an electron from being exactly still at an exact place: if its position is uncertain by {sig(dx_q * 1000)} mm, its speed is uncertain by at least ħ/(2m_eΔx) ≈ {sig(dv_q * 100, 2)} cm/s. Over a few seconds that blurs the picture, so the answer is a statement about forces, not a practical experiment."),

 step_w("Solve for the distance",
  f"Rearranging gives r² = ke²/(m_e g) = [[{sig(ratio1, 4)} m²]], so [[r = {s_r} m|unknown]]. With MIT's rounded constants (k = 9.0 × 10⁹ N·m²/C², e = 1.602 × 10⁻¹⁹ C, m_e = 9.1 × 10⁻³¹ kg) the same formula gives {sig(r_mit, 3)} m, which MIT reports as 5.1 m. Check: at {s_r} m the pull is {sci(F_el(r))} N, equal to the weight.",
  r"\unknown{r} = \sqrt{\dfrac{k e^2}{m_e g}} = \sqrt{\dfrac{" + tex(k * e * e) + r"\ \text{N}\cdot\text{m}^2}{" + tex(W) + r"\ \text{N}}} = \unknown{" + s_r + r"\ \text{m}}",
  what_if=[(f"On the Moon (g = {sig(g_moon)} m/s²)", f"r = {sig(r_moon, 3)} m: weaker gravity needs a weaker pull, so the proton can be farther away; r grows as 1/√g."),
           ("If the upper charge were 2e (an alpha particle)", f"r = {sig(r_alpha, 3)} m, √2 times farther, because doubling the pull at every distance is undone by moving √2 times farther away."),
           ("If roles were swapped (a fixed electron above holding up a proton)", f"the proton is {sig(mp / me, 4)} times heavier, so r = {sig(r_proton_hangs * 100, 3)} cm, smaller by √{sig(mp / me, 4)} ≈ {sig(math.sqrt(mp / me), 3)}.")],
  measure=["Get g with a pendulum or phone accelerometer at your location (step 2) and recompute r: for small changes, r falls by half the percentage by which g rises.",
           "Take e and m_e from the CODATA tables (themselves the outcome of Penning-trap and other precision measurements) rather than from rounded textbook values.",
           "A tape measure would read the distance between the two particles' holders; in practice no lab can do this with single particles (step 8 says why)."],
  note="Valid for two point charges at rest in vacuum, in a uniform g, with no other charges or fields nearby. Because r depends on the square root of ke²/(m_e g), doubling g shrinks r only by √2, not by half."),

 step_w("Compare with the size of an atom",
  f"Inside a hydrogen atom the electron is typically about [[a₀ = {sci(a0)} m|given]] from the proton, about {sci(r / a0, 2)} times closer than {s_r} m. Because the pull grows as 1/r², it is [[{sci(ratio_bohr, 2)} times the weight]] there. That is why atoms can ignore gravity entirely.",
  r"\frac{F_\text{e}(a_0)}{W} = \left(\frac{r}{a_0}\right)^2 = \left(\frac{" + s_r + r"\ \text{m}}{" + tex(a0) + r"\ \text{m}}\right)^2 = \hl{" + tex(ratio_bohr) + r"}",
  what_if=[("At 1 cm instead of the Bohr radius", f"the pull would be {sci(ratio_1cm, 2)} times the weight: an electron 1 cm below a proton would shoot up at about {sci(a_1cm, 2)} m/s²."),
           (f"If the electron were replaced by a muon (same charge, {sig(m_mu_over_me, 3)} times heavier)", f"the balance distance would shrink only by √{sig(m_mu_over_me, 3)} ≈ {sig(math.sqrt(m_mu_over_me), 3)}, to {sig(r_mu * 100, 3)} cm: still enormous compared with an atom."),
           (f"If gravity were as strong as at a neutron star's surface (about {pow10(round(math.log10(g_ns)))} m/s²)", f"r would shrink to {sig(r_ns * 1e6, 3)} μm: still about {sci(r_ns / a0, 1)} times the Bohr radius.")],
  measure=["Measure hydrogen's spectral lines with a diffraction-grating spectrometer: it reads the angle θ of each line, and in first order wavelength = d·sinθ (d = line spacing of the grating). The red Balmer line near 656 nm, with the Bohr model and the known e, h and ε₀, gives a₀.",
           f"Shine ultraviolet light of known wavelength on atomic hydrogen and detect the ions produced: ions appear only for wavelengths shorter than about {sig(lam_ion_nm, 3)} nm (photons above {sig(E_ion_eV, 3)} eV), and that binding energy, ke²/(2a₀) = {sig(E_bohr_eV, 3)} eV, is set by the 1/r² pull at atomic distances.",
           "X-ray diffraction reads the angles at which X-rays reflect from a crystal; the atom spacing it gives (a few × 10⁻¹⁰ m) confirms the atomic scale."],
  note="Quantum mechanics says the electron in hydrogen has no fixed orbit; in the ground state a₀ is its most likely distance from the proton. The force ratio here is only a size comparison."),

 step_w("Is the balance stable?",
  f"No, not up and down. If the electron slips [[1 mm|given]] down and is let go from rest, the pull weakens by about {sig(frac * 1e4, 3)} × 10⁻⁴ of the weight, so the [[net force points down, away|warn]] and the slip grows: 1 mm becomes 1 cm in about [[{sig(t10, 3)} s]]. Sideways, though, the tilted pull points back, and the electron swings like a pendulum [[{s_r} m long|law]] (period {sig(T_side, 3)} s).",
  r"\ddot y = \frac{2g}{r}\,y \;\Rightarrow\; y = y_0\cosh(\lambda t),\ \ \lambda=\sqrt{\tfrac{2g}{r}} = " + sig(lam, 3) + r"\ \text{s}^{-1}; \qquad T_\text{side} = 2\pi\sqrt{\tfrac{r}{g}} = \hl{" + sig(T_side, 3) + r"\ \text{s}}",
  what_if=[("If it slipped 1 mm up instead of down", "the pull would win and it would accelerate up toward the proton, the slip again growing at the same rate: unstable both ways along the vertical."),
           ("On the Moon", f"the balance would sit at {sig(r_moon, 3)} m and a slip would grow more slowly: λ = √(2g/r) = {sig(lam_moon, 3)} s⁻¹ instead of {sig(lam, 3)} s⁻¹."),
           ("With a 10 mm sideways nudge", f"the electron would swing back toward the vertical, one full back-and-forth every {sig(T_side, 3)} s; but any vertical error grows about e-fold every {sig(tau, 2)} s, so in practice it falls or flies up before completing a swing.")],
  measure=["Build the magnetic analogue: a steel ball held up below an electromagnet. Without control it either drops or jumps to the magnet, the same instability; levitation toys add a Hall probe (which reads the magnetic field, and so the ball's height) to adjust the current many times a second.",
           "Film the analogue with the control switched off at 240 frames/s and read the height in each frame against a scale: the gap grows faster and faster, the cosh-shaped runaway.",
           "Real electron traps (Penning traps) add a strong magnetic field, and detect the trapped electron's motion as a tiny current it induces in the electrodes."],
  note="Earnshaw's theorem: no arrangement of fixed charges can hold a charge stably in every direction, which is why real traps use magnetic or alternating fields. The pendulum picture holds only for small nudges (s ≪ r)."),

 step_w("Why nobody does this experiment",
  f"Any stray field ruins it. The fair-weather electric field in the air, about [[{sig(E_air)} V/m|given]], pushes on an electron with {sci(F_air)} N, [[{sci(ratio_air, 2)} times its weight|warn]]. A field of only [[{sci(E_needed)} V/m]] matches the weight. Even a grounded metal floor {sig(h_image, 3)} m below would pull it down as hard as gravity (through its 'image charge').",
  r"E_\text{match} = \frac{m_e g}{e} = \hl{" + tex(E_needed) + r"\ \text{V/m}}, \qquad \frac{eE_\text{air}}{m_e g} = " + tex(ratio_air, 2),
  what_if=[(f"If the stray field were 1000 times weaker ({sig(E_air / 1000, 2)} V/m)", f"it would still push {sci(ratio_air / 1000, 2)} times harder than gravity."),
           ("If a metal floor were 1 m below the electron", f"the electron's own image charge (2 m away) would pull it down with {sci(F_el(2.0))} N, {sig(F_el(2.0) / W, 3)} times the weight; even after adding the small upward push from the proton's image, the net force is {sig(net_down_1, 3)} times the weight, downward, so the electron could not be balanced at {s_r} m."),
           ("If we used a proton hanging below an electron", f"the field that matches its weight is {sci(Wp / e)} V/m, still absurdly small, so the problem is the same.")],
  measure=[f"An electric field mill (a rotating shutter that alternately covers and uncovers a sensing plate, whose induced current is proportional to the field) reads the atmospheric field in V/m; on a fair day near the ground it shows about {sig(E_air)}–{sig(E_air_hi)} V/m.",
           f"A radioactive probe (a weak source that ionises the air around a wire) lets the wire settle at the local air potential; an electrometer between it and the ground then reads the voltage difference, about {sig(V_probe_lo)}–{sig(V_probe_hi)} V for a probe 1 m up on a fair day.",
           "Inside a closed metal box (a Faraday cage) the field mill reads almost zero, which is why delicate charge experiments are shielded."],
  note="This is why the problem is a thought experiment: it shows how feeble gravity is next to electric forces, not something you can set up. The image-charge result assumes a flat, grounded metal sheet much wider than the height."),
]

exercise(
 "20-electron-held-up-by-proton", 20, "Holding up an electron with a proton", "Coulomb's law versus gravity (force balance)",
 "8.02X Spring 2005, Problem Set 1, Problem 4 (textbook problem Y&F 21.9)",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/640bb7647f2a69ce330278b2ce565a76_802x_05_pset1.pdf",
 "A proton is held in place and an electron sits directly beneath it, near Earth's surface. At what separation does the proton's electric attraction on the electron exactly cancel the pull of Earth's gravity on it (its weight)?",
 [("m_e", "electron mass", f"{sci(me, 4)} kg"),
  ("e", "elementary charge", f"{sci(e, 4)} C"),
  ("k", "Coulomb constant", f"{sig(k / 1e9, 4)} × 10⁹ N·m²/C²"),
  ("g", "free-fall acceleration (MIT's value)", f"{sig(g)} m/s²"),
  ("E_air", "fair-weather field in the air (step 8)", f"{sig(E_air)} V/m (our example)")],
 steps,
 r"r = \sqrt{\dfrac{k e^2}{m_e g}} \approx " + s_r + r"\ \text{m}",
 f"MIT's solution sets the electron's weight equal to ke²/r² and finds r ≈ 5.1 m; with the same formula and CODATA 2018 constants we get {s_r} m, and MIT's rounded inputs give {sig(r_mit, 3)} m, so the two agree. The atomic comparison, the stability analysis and the stray-field estimates are our additions, checked in the build (by simulation, numerical integration and independent formulas).",
 course="8.02", verified="official",
)
