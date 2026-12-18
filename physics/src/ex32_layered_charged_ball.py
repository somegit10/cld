import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 2, Problem 4 (Young & Freedman 22.65).
# Ball of radius R, total charge Q. Density alpha for r <= R/2, 2 alpha (1 - r/R) for R/2 <= r <= R, 0 outside.
# (a) alpha, (b) E(r) in the three regions, (c) share of the charge within R/2, (d) an electron displaced a little
# from the centre: SHM and its period, (e) amplitude beyond R/2: still SHM?
# MIT: alpha = 8Q/(5 pi R^3); E = 8Qr/(15 pi eps0 R^3); Q/(60 pi eps0 r^2) (64x^3 - 48x^4 - 1), x = r/R; Q/(4 pi eps0 r^2);
#      4/15; T = 2 pi sqrt(15 pi eps0 m R^3 / (8 e Q)); (e) no.
# Numbers are ours (the original is symbolic).
# ---------------------------------------------------------------------------
Q = 1.00e-9            # C
R = 0.100              # m
eps0 = 8.8541878128e-12
e = 1.602176634e-19
me = 9.1093837e-31
c = 2.99792458e8
g = 9.8
pi = math.pi
k = 1 / (4 * pi * eps0)
r1 = 0.0200            # m, example point in the core and release distance of the electron
r2 = 0.0750            # m, example point in the outer layer
r3 = 0.200             # m, example point outside
rA = 0.0900            # m, large release distance
qb = 1.00e-9           # C, charge of the test bead


def sci(x, n=3):
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(abs(man), n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    sign = "\u2212" if x < 0 else ""
    return f"{sign}{abs(man):.{n - 1}f} × 10{sup}"


def tex(x, n=3):
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(abs(man), n - 1) >= 10:
        man /= 10; ex += 1
    return f"{man:.{n - 1}f}\\times10^{{{ex}}}"


def s(x, n=3):
    """n significant figures, keeping trailing zeros."""
    if x == 0:
        return "0"
    x = float(f"{x:.12g}")
    dd = n - 1 - int(math.floor(math.log10(abs(x))))
    out = f"{x:.{dd}f}" if dd > 0 else f"{round(x, dd):.0f}"
    return out.replace("-", "\u2212")


def simpson(f, a, b, n=2000):
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


# --- charge ------------------------------------------------------------------
alpha = 8 * Q / (5 * pi * R ** 3)
rho = lambda r: alpha if r <= R / 2 else (2 * alpha * (1 - r / R) if r <= R else 0.0)
shell = lambda r: 4 * pi * r * r * rho(r)
q_core = simpson(shell, 0, R / 2)
q_layer = simpson(shell, R / 2, R)
check(q_core + q_layer, Q, "shells add up to Q")
check(q_core, pi * alpha * R ** 3 / 6, "core charge")
check(q_layer, 11 * pi * alpha * R ** 3 / 24, "layer charge")
check(q_core / Q, 4 / 15, "share of the charge in the core")
frac = q_core / Q


# --- field: formulas versus numerical Gauss, versus brute-force Coulomb ------
def Ef(r):
    x = r / R
    if x <= 0.5: return 8 * Q * r / (15 * pi * eps0 * R ** 3)
    if x <= 1: return Q / (60 * pi * eps0 * r * r) * (64 * x ** 3 - 48 * x ** 4 - 1)
    return Q / (4 * pi * eps0 * r * r)


def Qin(r):
    if r <= R / 2: return simpson(shell, 0, r)
    return q_core + simpson(shell, R / 2, min(r, R))


for r in (0.01, r1, 0.05, 0.06, r2, rA, 0.1, r3):
    check(Ef(r), k * Qin(r) / r ** 2, f"field at {r} m: formula vs numerical enclosed charge")
check(8 * Q / (15 * pi * eps0 * R ** 3), alpha / (3 * eps0), "core slope")
# MIT's layer field implies the density 2 alpha (1 - r/R): eps0/r^2 d(r^2 E)/dr
for r in (0.06, r2, rA):
    h_ = 1e-6
    check(eps0 * ((r + h_) ** 2 * Ef(r + h_) - (r - h_) ** 2 * Ef(r - h_)) / (2 * h_) / r ** 2, rho(r), "density back from field", rel=1e-7)


def V_direct(z, nr=1500, nt=1500):
    """Potential on the axis by summing Coulomb potentials of rings; no Gauss, no shell theorem."""
    tot = 0.0
    dr = R / nr
    for i in range(nr):
        a = (i + 0.5) * dr
        # ring sum over cos(theta), midpoint rule in u = sqrt(a^2+z^2-2az cos) would be the closed form; sum plainly:
        w = rho(a) * 2 * pi * a * a * dr
        # substitution cos = 1 - 2 t^2 clusters points near the singular direction
        acc = 0.0
        for j in range(0, nt, 10):
            t = (j + 5) / nt
            cs = 1 - 2 * t * t
            acc += 4 * t * (10 / nt) / math.sqrt(a * a + z * z - 2 * a * z * cs)
        tot += k * w * acc
    return tot


def V_of(r):
    """Potential from the field formulas (zero far away)."""
    if r >= R: return k * Q / r
    if r >= R / 2: return k * Q / R + simpson(Ef, r, R)
    return k * Q / R + simpson(Ef, R / 2, R) + simpson(Ef, r, R / 2)


for a_, b_ in ((0.01, 0.04), (0.055, 0.095), (0.12, 0.2)):
    check(V_direct(a_) - V_direct(b_), V_of(a_) - V_of(b_), f"potential drop {a_}->{b_}: direct Coulomb sum vs Gauss", rel=3e-3)

E1, EH, E2, ES, E3 = Ef(r1), Ef(R / 2), Ef(r2), Ef(R), Ef(r3)
# peak of the field
lo, hi = R / 2, R
for _ in range(200):
    a_, b_ = lo + (hi - lo) / 3, hi - (hi - lo) / 3
    if Ef(a_) < Ef(b_): lo = a_
    else: hi = b_
rP = lo; EP = Ef(rP)
check(rho(rP), (2 / 3) * Qin(rP) / (4 / 3 * pi * rP ** 3), "at the peak, local density = 2/3 of average inside", rel=1e-5)

# --- electron ----------------------------------------------------------------
K = e * alpha / (3 * eps0)                         # N/m
w0 = math.sqrt(8 * e * Q / (15 * pi * eps0 * me * R ** 3))
T = 2 * pi * math.sqrt(15 * pi * eps0 * me * R ** 3 / (8 * e * Q))
check(w0, math.sqrt(K / me), "omega")


def period_sim(A, n=40000):
    """Time-step the electron from rest at A until it reaches the centre, times 4."""
    dt = T / n; x, v, t = A, 0.0, 0.0
    acc = lambda x: -e / me * math.copysign(Ef(abs(x)), x) if x else 0.0
    ax = acc(x)
    while True:
        xn = x + v * dt + 0.5 * ax * dt * dt
        an = acc(xn); vn = v + 0.5 * (ax + an) * dt
        if xn <= 0: return 4 * (t + dt * x / (x - xn)), abs(v)
        x, v, ax = xn, vn, an; t += dt


def period_energy(A, n=4000):
    """Same quarter period from energy conservation: T = 4 * integral dx / v(x), x = A sin(u)."""
    VA = V_of(A)
    def f(u):
        x = A * math.sin(u)
        return A * math.cos(u) / math.sqrt(2 * e / me * (V_fast(x) - VA))
    h = (pi / 2) / n
    return 4 * h * sum(f((i + 0.5) * h) for i in range(n))


# closed-form potential for speed, checked against V_of
def V_fast(r):
    G = lambda r: (64 * r ** 2 / (2 * R ** 3) - 48 * r ** 3 / (3 * R ** 4) + 1 / r) / 15     # integral of layer E /(kQ)
    if r >= R: return k * Q / r
    if r >= R / 2: return k * Q * (1 / R + G(R) - G(r))
    return k * Q * (1 / R + G(R) - G(R / 2)) + K / e * ((R / 2) ** 2 - r * r) / 2
for r in (0.0, 0.02, 0.06, 0.09, 0.15):
    check(V_fast(r), V_of(r), "closed-form potential")

Ts, v1 = period_sim(r1)
check(Ts, T, "small amplitude: simulated period = formula", rel=1e-5)
check(v1, w0 * r1, "top speed", rel=1e-5)
TH, _ = period_sim(R / 2); check(TH, T, "release at exactly R/2: still the same period", rel=1e-5)
TA, vA = period_sim(rA); check(TA, period_energy(rA), "period from 9 cm: simulation vs energy integral", rel=1e-4)
TB, vB = period_sim(r3); check(TB, period_energy(r3), "period from 20 cm: simulation vs energy integral", rel=1e-4)
assert vB / c < 0.03, "non-relativistic"
check(0.5 * me * vA ** 2, e * (V_fast(0) - V_fast(rA)), "top speed from energy", rel=1e-4)
f0 = 1 / T
lin = lambda r: alpha * r / (3 * eps0)
weight_ratio = me * g / (e * E1)
assert weight_ratio < 1e-9
assert e * e * w0 ** 2 / (6 * pi * eps0 * me * c ** 3) * T < 1e-12, "energy radiated per cycle is negligible"

# --- extras for what-ifs ---------------------------------------------------------
Q_noTwo = pi * alpha * R ** 3 * (1 / 6 + 11 / 48)
check(Q_noTwo, q_core + 0.5 * q_layer, "total without the factor 2")
a_uni = Q / (4 / 3 * pi * R ** 3)
avg_layer = q_layer / (4 / 3 * pi * (R ** 3 - (R / 2) ** 3)) / alpha
check(avg_layer, 11 / 28, "average density of the layer")
check(7 * avg_layer, q_layer / q_core, "volume ratio x density ratio")
lumps_mm = alpha * 1e-9 / e
fluxH, fluxO = q_core / eps0, Q / eps0
check(fluxH, EH * 4 * pi * (R / 2) ** 2, "flux"); check(fluxO, E3 * 4 * pi * r3 ** 2, "flux outside")
rx = 0.300
Ex = k * 1e-9 / rx ** 2
E1_wrong = k * Q / r1 ** 2
E_uni = k * Q * r1 / R ** 3
q2 = Qin(r2)
E2_nocore = k * (q2 - q_core) / r2 ** 2
x2 = r2 / R
r_bad = 0.150
E_bad = k * Q / 15 / r_bad ** 2 * (64 * 1.5 ** 3 - 48 * 1.5 ** 4 - 1)
ug = lambda E: s(qb * E / g * 1e9)          # balance change in micrograms (kg -> ug)
pc = lambda x, n=3: s(100 * x, n) + "%"
cm = lambda x: s(x * 100) + " cm"
plug = alpha * 1e-6
from fractions import Fraction as Fr
layer_start = Fr(64, 5) * (Fr(1, 24) - Fr(1, 64))       # layer's running total r^3/3 - r^4/(4R) at R/2, in units of Q
assert layer_start == Fr(5, 15) and Fr(4, 15) - layer_start == Fr(-1, 15), "origin of the -1 in the bracket"
check(float(Fr(4, 15) - layer_start) + 64 / 15 * 0.75 ** 3 - 48 / 15 * 0.75 ** 4, Qin(r2) / Q, "bracket rebuilt from its pieces")
assert Fr(7, 24) - Fr(15, 64) == Fr(11, 192)

W = [
 # 1 density
 [why("Why can a single number, the distance r from the centre, tell us the density at a point?",
      "Because the charge is laid down in round, even layers, so two points at the same distance are in the same layer and have the same density.",
      "The layers are round and even because that is what the problem's rules say: they contain r and R but no angle, no 'up' and no 'left'.",
      "The rules leave out the angle because the ball is meant to be one that looks the same from every side.",
      "It is meant to look the same from every side because then one distance is all we need to keep track of, instead of three coordinates, and the field can be found without a computer.",
      "That is a choice made to keep the problem solvable: a real charged ball always has some patchiness.",
      root="model"),
  why("Why does the outer rule contain the number 2?",
      "Because with the 2 the outer rule starts at exactly α, so the density has no jump where the core ends.",
      "It starts at α because at r = R/2 the bracket 1 − r/R is ½, and 2α × ½ = α.",
      "The bracket is ½ there because r/R says what fraction of the way out we are; halfway out it is ½, and 1 − ½ = ½.",
      "Multiplying by 2 undoes the ½ because 2 and ½ are reciprocals: two halves make one whole.",
      "Two halves make one whole because that is what 'a half' means: one of two equal parts.",
      root="math"),
  why("Why may we treat the charge as smooth, although charge comes in lumps of size e?",
      f"Because even a tiny piece of the ball holds very many lumps: a cube of 1 mm in the core holds about {s(lumps_mm, 2)} of them, so one lump more or less hardly changes its charge.",
      f"It holds so many because one lump is only {sci(e)} C, while the cube contains α × 1 mm³ = {sci(alpha * 1e-9)} C.",
      "One lump is that small because the charge of a proton or an electron simply has that size, and the lumps we can add to or take from a body are these.",
      "Nobody can derive the size of that lump; it is found by experiment, for example by balancing charged oil drops in an electric field.",
      "The drops always carry whole-number multiples of the same amount, and that amount is what we call e.",
      root="measurement")],
 # 2 alpha
 [why("Why is the volume of a thin shell 4πr² × dr?",
      "Because the shell is a skin of thickness dr spread over a sphere of area 4πr², and the volume of a thin skin is area × thickness.",
      "Area × thickness works because a small patch of the skin is almost a flat little slab, and a slab's volume is its base × its height.",
      "It is almost flat because the patch and the thickness are tiny compared with r, so the bending of the sphere hardly shows.",
      "'Hardly' becomes 'not at all' in the sum, because the error in each shell shrinks faster than its thickness, so the total error goes to zero as the shells get thinner.",
      "Taking that limit of ever thinner shells is exactly what an integral does.",
      root="math-calculus"),
  why("Why does the outer layer hold more charge than the core, although its density is lower?",
      f"Because it has 7 times the core's volume, while its average density is {s(avg_layer)} of the core's, and 7 × {s(avg_layer)} = {s(7 * avg_layer)}.",
      "It has 7 times the volume because the core fills only ⅛ of the whole ball, which leaves ⅞ for the layer.",
      "The core fills only ⅛ because its radius is half of R, and the volume of a ball goes as the cube of its radius: ½ × ½ × ½ = ⅛.",
      "The volume goes as the cube because shrinking a ball to half size shrinks every little box inside it to half its length, half its width and half its height.",
      "The whole ball follows the little boxes because it can be filled with them as closely as we like, and its volume is the sum of theirs.",
      root="math"),
  why("Why do the outer layer's shells add up to 11παR³/24?",
      "Because the sum of 8πα(r² − r³/R)dr from R/2 to R is 8παR³ × (7/24 − 15/64), and 7/24 − 15/64 = 11/192, which times 8 is 11/24.",
      "The 7/24 and 15/64 are differences: r³/3 grows from R³/24 to R³/3, which is 7R³/24, and r⁴/(4R) grows from R³/64 to R³/4, which is 15R³/64.",
      "We take differences because a running total counted from the centre also includes the stretch from 0 to R/2, and that stretch is not part of the layer.",
      "The running totals are r³/3 and r⁴/(4R) because those are the quantities that grow at the rates r² and r³/R.",
      "Matching the rate of growth is enough because the rate at which a sum grows is exactly the last thin slice added, per unit of thickness.",
      root="math-calculus"),
  why("Why is setting the sum of the shells equal to Q enough to find α?",
      "Because α is the only unknown in that sum: the sum is (5/8)πR³ × α, and Q and R are given.",
      "The sum is simply a number times α because the density of every shell is α times something that depends only on r/R.",
      "The sum must equal Q because Q is the charge of the whole ball, and the shells together are the whole ball, with nothing left out and nothing counted twice.",
      "The charge of the whole is the plain sum of the charges of its parts because putting parts together neither creates charge nor destroys it.",
      "We rely on that because in every process ever examined the total charge afterwards equals the total charge before.",
      root="charge-conservation")],
 # 3 Gauss
 [why("Why must the field point straight away from the centre?",
      "Because a leaning arrow would contradict itself: turn the ball about the line from its centre to our point, and the arrow would swing to a new direction, although the ball is the same as before. (An arrow along the line stays put in such a turn. It points outward, not inward, because Q is positive and the field shows the push on a positive charge.)",
      "The ball is the same as before because every place in it holds the same density after the turn.",
      "The density is the same because it depends only on the distance from the centre, and a turn changes no distance from the centre.",
      "Distance is all that matters for the field as well, not only for the density, because the push between two charges depends only on how far apart they are and acts along the line that joins them.",
      "So nothing in the law of that push singles out a direction: turn the cause, and the effect turns with it.",
      root="space-symmetry"),
  why("Why does the charge farther out than r make no field at r?",
      "Because that charge sits in round, even shells, and such a shell makes no field anywhere in the space inside it.",
      "It makes none because its field would have to be radial and equally strong all over a smaller sphere, so it would send a total flux E × area through that sphere; but that flux is zero, so E is zero.",
      "The flux is zero because the smaller sphere contains none of the shell's charge, and charge outside a closed surface sends as much flux in as out.",
      "As much goes in as out because the field of each point charge weakens exactly as fast as the area of a widening cone grows, so the flux in each cone is the same where it enters as where it leaves.",
      "The match is exact because the field weakens as 1/(distance)² while the cone's area grows as (distance)²; that the exponent is 2 is what experiments find, with extreme precision.",
      root="coulomb"),
  why("Why is the flux simply E × 4πr²?",
      "Because the field crosses our imaginary sphere at right angles and equally strongly everywhere, so every patch contributes E × its area, and the patches add up to 4πr².",
      "It crosses at right angles because the field runs along the radius, and a sphere's surface is at right angles to its radius.",
      "It is equally strong everywhere because any point of the sphere can be brought to any other by turning the ball about its centre.",
      "Such a turn cannot change the strength because it leaves the ball looking exactly as before: the density depends only on r.",
      "The same cause must give the same effect after a turn because no direction in space is special.",
      root="space-symmetry")],
 # 4 core
 [why("Why does the field grow in proportion to r inside the core?",
      "Because the field is (charge inside r) ÷ (area of the sphere) ÷ ε₀, and in the core the charge inside grows as r³ while the area grows as r²: r³/r² = r.",
      "The charge inside grows as r³ because the core has the same density α everywhere, so the charge is α × volume.",
      "The volume goes as r³ and the area as r² because doubling every length doubles a small box in three directions but a small patch of surface in only two.",
      "We divide by the area because the same total flux is spread evenly over the whole sphere: a bigger sphere means less flux per square metre, and flux per square metre is the field.",
      "The total flux is fixed by the charge inside alone (it equals charge ÷ ε₀) because that is Gauss's law.",
      root="maxwell"),
  why("Why is the field exactly zero at the centre?",
      "Because every bit of charge on one side has an equal bit at the same distance on the opposite side, and at the centre their two fields cancel.",
      "They cancel because the two fields have the same strength and opposite directions, so adding them gives zero.",
      "They have the same strength because the two bits carry equal charge and are equally far from the centre, and they are opposite because each points away from its own bit.",
      "There is always an equal partner because the density depends only on the distance from the centre, which is the same for a point and the point straight opposite.",
      "And we may cancel pair by pair because the field of many charges is the plain sum of the fields of the single charges, in any order we like.",
      root="superposition"),
  why("Why is there a 3 in E = αr/(3ε₀)?",
      "Because E is (α × the ball's volume) ÷ (its surface area) ÷ ε₀, and for a ball volume ÷ surface area is (4/3)πr³ ÷ 4πr² = r/3.",
      "The ratio is r/3 because a ball can be cut into very many thin pyramids with their tips at the centre and their bases on the surface; each has height r, and its volume is ⅓ × base × r.",
      "The bases together make the surface, so the volumes add up to ⅓ × (surface) × r; the ⅓ is there because a pyramid has one third of the volume of a straight block with the same base and height.",
      "It is one third because a cube can be cut into three equal pyramids that share one corner as their tip and have three of the cube's faces as bases.",
      "Other pyramids follow the same ⅓ because stretching one, or sliding its slices sideways, changes pyramid and block in the same proportion.",
      root="math")],
 # 5 layer
 [why("Why can't we keep using the core's formula in the outer layer?",
      f"Because it would count too much charge: it assumes the density stays α, but beyond {cm(R / 2)} the density is lower.",
      "It assumes density α because it was made by multiplying α by the volume of the whole ball out to r.",
      "Multiplying one density by a volume works only if the density is the same throughout, because 'charge = density × volume' says how much each cubic metre holds, and here different cubic metres hold different amounts.",
      "With different amounts in different places the simple product is right only for a piece so thin that the density is practically the same all through it; that is why we add the layer shell by shell.",
      "It becomes exactly right in the sum because the density changes smoothly with r: the thinner the shell, the less the density varies across it, and the leftover error goes to zero.",
      root="math-calculus"),
  why("Why does the enclosed charge contain an r³ and an r⁴ term?",
      "Because the charge of a thin shell is 2α(1 − r/R) × 4πr² dr, which has an r² part and an r³ part, and adding up raises each power by one.",
      "There are two parts because the bracket has two terms: 1 × r² = r², and (r/R) × r² = r³/R.",
      "Adding up raises the power by one because the running total of r² must be something whose rate of growth is r², and that is r³/3.",
      "The rate of growth of r³/3 is r² because stepping from r to r + h adds (3r²h + 3rh² + h³)/3, and dividing by h and letting h shrink leaves r².",
      "Undoing a rate of growth in this way does give the sum because the sum's own rate of growth is exactly the last thin slice added, per unit of thickness.",
      root="math-calculus"),
  why("Why is there a −1 in the bracket?",
      "Because two fixed amounts are left over: the core adds 4Q/15, and starting the layer's sum at R/2 instead of at the centre takes away 5Q/15; together that is −Q/15.",
      "Starting at R/2 takes something away because the running total r³/3 − r⁴/(4R) counts from the centre, so we must remove what the layer's rule would have given for the core.",
      "That amount is 5Q/15, more than the 4Q/15 really there, because inside the core the layer's rule 2α(1 − r/R) would give a density larger than α.",
      "It would be larger than α because for r below R/2 the bracket 1 − r/R is larger than ½, so twice it is larger than 1.",
      "The bracket is larger than ½ there because r/R is then smaller than ½, and taking away less than a half from 1 leaves more than a half.",
      root="math"),
  why(f"Why is the field strongest inside the ball, at {cm(rP)}, and not at the surface?",
      "Because the field is (charge inside) ÷ (area): up to there each new shell raises the charge by a bigger fraction than the area, and beyond there by a smaller fraction.",
      "Beyond there it is a smaller fraction because the new shells are too thin in charge: their density has dropped below two thirds of the average density inside them.",
      "Two thirds is the dividing line because going out by a small fraction f raises the area by the fraction 2f, and raises the charge inside by 3f × (local density ÷ average density); the two match when that ratio is ⅔.",
      "The 3f and 2f appear because the volume goes as r³ and the area as r², with (1 + f)³ ≈ 1 + 3f and (1 + f)² ≈ 1 + 2f.",
      "Those hold for small f because multiplying out three (or two) brackets gives one f from each bracket, and all further terms contain f × f, which is negligible.",
      root="math")],
 # 6 outside
 [why("Why does the field outside not show how the charge is arranged inside?",
      "Because outside, the field depends only on the total charge inside our imaginary sphere, and that is Q for any round arrangement.",
      "It depends only on the total because the flux through the sphere is (total charge inside) ÷ ε₀, and for a round ball the field is that flux ÷ 4πr².",
      "The flux counts only the total because each bit of charge sends the same flux, its charge ÷ ε₀, through any closed surface around it, wherever inside it sits.",
      "Its position does not matter because the field lines that start on it have to come out somewhere: none can stop in empty space.",
      "None can stop in empty space because electric field lines (from charges at rest) begin and end only on charges, which is what Gauss's law says.",
      root="maxwell"),
  why("Why is there no jump in the field at the surface of the ball?",
      "Because the field is (charge inside) ÷ (area) ÷ ε₀, and neither the charge inside nor the area jumps there. (The formulas agree: the layer's bracket is 64 − 48 − 1 = 15 at r = R, and 15/15 of Q is Q.)",
      "The charge inside does not jump because stepping outward through the surface by a tiny distance adds only a tiny amount of charge.",
      "It adds only a tiny amount because the charge is spread through the volume, and a very thin shell has very little volume.",
      "It is spread through the volume because the problem gives every cubic metre a limited amount of charge; a jump would need charge packed into a skin of practically no thickness, as on a charged metal ball.",
      "Leaving out any such skin, and letting the density fade to zero at R, is how this ball was designed; a real ball can pick up a little extra charge on its surface.",
      root="model"),
  why(f"Why does the field drop to a quarter when we go from {cm(R)} to {cm(r3)}?",
      "Because the distance doubles, the sphere's area becomes 4 times as large, and the same flux is spread over it.",
      "The flux is the same because it equals (charge inside) ÷ ε₀, and both spheres contain the same charge Q.",
      f"They contain the same charge because there is no charge between {cm(R)} and {cm(r3)}: the ball ends at R.",
      "Empty space adds no flux because field lines cannot begin or end where there is no charge.",
      "They cannot because that is Gauss's law applied to a region with no charge in it: what flows in must flow out.",
      root="maxwell")],
 # 7 electron
 [why("Why is the electron always pushed back toward the centre?",
      "Because the force on it points against the field, and the field points away from the centre everywhere in the ball.",
      "The force points against the field because force = charge × field, and the electron's charge is negative.",
      "The field points away from the centre because the ball's charge is positive, and a positive charge pushes a positive test charge away.",
      "The field arrow is drawn for a positive test charge by agreement; a negative charge at the same place feels exactly the opposite push.",
      "It feels the opposite push because unlike charges attract while like charges repel, which is what experiments show.",
      root="coulomb"),
  why("Why does the period not depend on how far the electron is pulled out (within the core)?",
      "Because starting twice as far out makes the trip twice as long but also makes every speed twice as high, so the time is unchanged.",
      "Every speed is twice as high because the acceleration is twice as large at every matching moment, and it acts for the same times.",
      "The acceleration is twice as large because the force is proportional to the distance from the centre, and matching points are twice as far out.",
      "The force is proportional to the distance because the field in the core is αr/(3ε₀), a fixed number times r.",
      "And twice the force gives exactly twice the acceleration because acceleration = force ÷ mass, with the same electron mass.",
      root="newton2"),
  why("Why is ω = √(K/m)?",
      "Because x = A cos(ωt) has the acceleration −ω²x, while force ÷ mass gives −(K/m)x, and these agree at every moment only if ω² = K/m.",
      "The acceleration is −ω²x because x has to be turned into a rate of change twice, and each time a factor ω comes out: cos becomes −ω sin, and sin becomes ω cos.",
      "A factor ω comes out because the angle ωt runs ω times as fast as t itself, so everything that depends on the angle changes ω times as fast.",
      "Cos turns into −sin and sin into cos because they are the shadows of a point going round a circle of radius 1, and the point's velocity arrow is its position arrow turned by a quarter turn.",
      "It is a quarter turn because a point on a circle moves at right angles to the radius; and the arrow has length 1 because an angle in radians is the arc length on that circle.",
      root="math-calculus")],
 # 8 beyond
 [why(f"Why is the motion no longer simple harmonic when the electron starts beyond {cm(R / 2)}?",
      "Because simple harmonic motion needs a force proportional to the displacement all the way, and in the outer layer it is not.",
      "It is not because the layer's field is Q/(60πε₀r²) × (64(r/R)³ − 48(r/R)⁴ − 1), which is not a fixed number times r.",
      "It is not a fixed number times r because the density falls in the layer, so the charge inside no longer grows as r³.",
      "Charge growing as r³ is what is needed because the field is (charge inside) ÷ (area) ÷ ε₀, and the area grows as r²; only r³/r² gives r.",
      "The charge inside and the area are all that count because of Gauss's law, together with the roundness of the ball.",
      root="maxwell"),
  why("Why does the bigger swing take longer, and not shorter?",
      f"Because in the outer layer the electron is pulled back more weakly than a spring with the core's stiffness would pull it (at {cm(rA)} with only {pc(Ef(rA) / lin(rA))} of that force), and on that spring every swing, large or small, would take the same time T.",
      "A weaker pull means a longer time than T because the electron then moves more slowly than it would on the spring at every point on its way in, so it gets everywhere later.",
      "It stays slower even inside the core, where the pull is the same as the spring's, because it comes in with less speed and from there both gain the same motion energy.",
      "It comes in with less speed because a weaker force over the same distance does less work, and work is what becomes motion energy.",
      "Less force gives less speed over the same distance because acceleration = force ÷ mass, and the mass is the same.",
      root="newton2"),
  why("Why does the electron still swing back and forth regularly, even though the motion is not simple harmonic?",
      "Because on the far side it climbs out to the same distance as it started from, stops, turns round, and repeats the trip.",
      "It stops at the same distance because there its potential energy is back at the starting value, and nothing is left for motion.",
      "Nothing is left exactly there because the sum of motion energy and potential energy keeps its starting value, and the potential energy depends only on the distance from the centre (the force points along the radius, and its size depends only on r).",
      "The sum keeps its value because nothing takes energy away: we assume no air, and the radio waves the electron sends out carry off a negligible amount.",
      "The ball's field takes none away either, because the ball is fixed and its field does not change in time; in such a field energy is only swapped between the two forms, never lost.",
      root="energy-conservation")],
]
_W = iter(W)
def step_w(*a_, **k_):
    return step(*a_, whys=next(_W), **k_)

steps = [
 step_w("Picture how the charge is spread",
  f"A ball of radius [[R = {cm(R)}|given]] holds a total charge [[Q = {s(Q * 1e9)} nC|given]], but not evenly. In the core, out to R/2, every cubic metre holds the same charge [[α|unknown]]. From R/2 to R the density [[falls in a straight line to zero|law]]. Only the distance r from the centre matters. At r = R/2 both rules give α, so there is [[no jump]].",
  r"\rho(r)=\begin{cases}\unknown{\alpha} & r\le \given{R}/2\\[2pt] 2\unknown{\alpha}\left(1-\dfrac{r}{\given{R}}\right) & R/2\le r\le R\\[4pt] 0 & r> R\end{cases}",
  what_if=[(f"At r = {cm(r2)}, halfway through the outer layer", f"the density is 2α(1 − {sig(x2)}) = {sig(rho(r2) / alpha)}α: half of the core's value."),
           ("If the outer rule had no factor 2", f"the density would drop suddenly from α to α/2 at R/2, and the ball would hold only {pc(Q_noTwo / Q)} of the charge for the same α."),
           ("If the same charge were spread evenly over the whole ball", f"the density would be {sci(a_uni)} C/m³ everywhere, {pc(a_uni / alpha)} of the core density we will find.")],
  measure=["Build the ball from thin nested foam shells, each charged beforehand. Lower each shell into a metal pail joined to an electrometer (a Faraday pail): the meter reads that shell's charge in coulombs.",
           "Measure each shell's inner and outer diameter with calipers to get its volume; charge ÷ volume is the density at that radius.",
           f"Cut a 1 cm³ plug from the core and lower it into the pail: with our numbers the electrometer would read about {s(plug * 1e12)} pC."],
  note=f"We treat the charge as smooth and fixed in place. The MIT problem uses only letters; all numbers are our example. Real foam also weakens the field inside it slightly (by a few percent); we ignore that and use empty-space formulas."),

 step_w("Add up thin shells to find α",
  f"Cut the ball into thin shells. A shell of radius r and thickness dr has volume [[4πr² dr|law]], so its charge is ρ × 4πr² dr. Adding them gives παR³/6 for the [[core]] and 11παR³/24 for the [[outer layer]]. Together that is (5/8)παR³, which must equal Q. So [[α = {sci(alpha)} C/m³|unknown]]. The core holds (4/24) ÷ (15/24) = [[4/15 = {pc(frac)}|unknown]] of the charge.",
  r"\frac{\pi\alpha R^3}{6}+\frac{11\pi\alpha R^3}{24}=\frac{5\pi\alpha R^3}{8}=\given{Q}\;\Rightarrow\;\unknown{\alpha=\frac{8Q}{5\pi R^3}},\qquad \hl{\frac{Q_\text{core}}{Q}=\frac{4}{15}}",
  what_if=[(f"If R were doubled to {cm(2 * R)} with the same Q", f"α would fall to one eighth, {sci(alpha / 8)} C/m³, because the same charge fills 8 times the volume. The core's share would still be 4/15."),
           ("If you guessed the core's share from its volume alone", f"you would say ⅛ = 12.5%. The true share, {pc(frac)}, is {s(frac * 8)} times larger because the core is denser than the ball's average."),
           (f"If Q were doubled to {s(2 * Q * 1e9)} nC", f"α would double to {sci(2 * alpha)} C/m³.")],
  measure=[f"Lower the whole ball into the Faraday pail: the electrometer reads Q = {s(Q * 1e9)} nC.",
           f"Take off the outer foam shells and lower only the core, {cm(R)} across, into the pail: it should read {s(q_core * 1e9)} nC.",
           "Plot the charge of each shell against its radius: the area under (charge per unit thickness) against r is the total charge."],
  note="The outer sum is 8πα∫(r² − r³/R)dr from R/2 to R = 8παR³(7/24 − 15/64) = 11παR³/24."),

 step_w("Use the roundness: Gauss's law",
  "The ball looks the same from every side, so the field must point [[straight out]] and be [[equally strong]] everywhere on an imaginary sphere of radius r. The flux (field strength × area, for a field that crosses at right angles) through that sphere is then E × 4πr². [[Gauss's law|law]] says this equals the charge inside the sphere divided by the electric constant ε₀. So we only need to know [[how much charge lies inside r|unknown]].",
  r"\law{E\cdot 4\pi r^2=\frac{Q_\text{in}(r)}{\varepsilon_0}}\;\Rightarrow\;\hl{E(r)=\frac{Q_\text{in}(r)}{4\pi\varepsilon_0 r^2}}",
  what_if=[(f"If the imaginary sphere has radius {cm(R / 2)}, the edge of the core", f"it holds {s(q_core * 1e9)} nC, so the flux is {s(fluxH)} V·m."),
           (f"If it has radius {cm(r3)}, outside the ball", f"it holds all {s(Q * 1e9)} nC, and the flux is {s(fluxO)} V·m, however much bigger we make it."),
           (f"If another {s(1.0)} nC point charge stood {cm(rx)} from the centre", f"the flux through a sphere of radius {cm(R)} would not change, but the field would: the extra charge adds {s(Ex)} V/m at the centre. Gauss's law would still be true, yet E could no longer be pulled out so simply.")],
  measure=[f"Hang a small plastic bead carrying +{s(qb * 1e9)} nC on a long insulating thread from the hook under a microbalance. Then bring the ball, on an insulating stand, straight below it, with its centre a distance r from the bead. The ball pushes the bead up, so the reading falls by (force ÷ g); that force ÷ the bead's charge is E.",
           "Repeat with the ball turned to show other sides: the same reading each time confirms that the field is equally strong all round.",
           "Multiply the measured E by 4πr² and by ε₀: the result is the charge inside r, in coulombs."],
  note="Gauss's law is always true, but it gives E this easily only when the charge is arranged symmetrically. The balance method needs still, dry air: draughts and leaking charge easily spoil such small readings."),

 step_w("The field inside the core",
  f"Within the core the charge inside r is [[α × (4/3)πr³]]. Divide by 4πε₀r²: two powers of r cancel and one is left. So the field [[grows in proportion to r|law]], starting from [[zero at the centre]]. At {cm(r1)} it is [[{s(E1)} V/m|unknown]]; at the core's edge it is {s(EH)} V/m.",
  r"E=\frac{\alpha\,\frac43\pi r^3}{4\pi\varepsilon_0 r^2}=\frac{\alpha r}{3\varepsilon_0}=\unknown{\frac{8Q\,r}{15\pi\varepsilon_0R^3}}\qquad (r\le R/2)",
  what_if=[(f"If we put the whole charge Q into the formula at r = {cm(r1)}", f"we would get {s(E1_wrong)} V/m, {s(E1_wrong / E1)} times too much. The charge farther out than r does not count."),
           ("If we went half as far out", f"to {cm(r1 / 2)}, the field would be half as strong, {s(Ef(r1 / 2))} V/m."),
           ("If Q were spread evenly over the whole ball", f"the field at {cm(r1)} would be only {s(E_uni)} V/m, because less of the charge would sit close to the centre.")],
  measure=[f"Cut a narrow vertical channel right through the ball, along a line through its centre, and let the hanging +{s(qb * 1e9)} nC bead down into it: the microbalance reading falls by qE/g, about {ug(E1)} µg when the bead is {cm(r1)} above the centre.",
           "Plot the drop in the reading against r: in the core the points should lie on a straight line through zero.",
           f"Get α from that line: its slope in V/m per metre, times 3ε₀, is α (slope here: {sci(E1 / r1)} V/m²)."],
  note="The channel must be narrow so that little charge is removed. We assume that the ball's charges stay fixed and are not shifted by the bead."),

 step_w("The field in the outer layer",
  f"Between R/2 and R, start with the core's [[4Q/15]] and add the layer's shells out to r. That gives Q/15 × [[(64(r/R)³ − 48(r/R)⁴ − 1)]]. At r = {cm(r2)} the charge inside is {s(q2 * 1e9)} nC and the field is [[{s(E2)} V/m|unknown]]. The field is strongest at [[{cm(rP)}]], before the surface is reached.",
  r"Q_\text{in}=\frac{Q}{15}\left[64\frac{r^3}{R^3}-48\frac{r^4}{R^4}-1\right],\qquad \unknown{E=\frac{Q}{60\pi\varepsilon_0 r^2}\left[64\frac{r^3}{R^3}-48\frac{r^4}{R^4}-1\right]}",
  what_if=[(f"If we kept using the core's formula at {cm(r2)}", f"we would get {s(lin(r2))} V/m instead of {s(E2)} V/m: too big, because the layer is less dense than the core."),
           ("If we forgot the core and added only the layer's shells", f"we would get {s(E2_nocore)} V/m at {cm(r2)}, missing the part made by the core's {s(q_core * 1e9)} nC."),
           ("If we test the bracket at the two ends", f"at r = R/2 it is 8 − 3 − 1 = 4, the core's 4/15; at r = R it is 64 − 48 − 1 = 15, the whole charge. Both ends fit, so the sum was done correctly.")],
  measure=[f"Place the bead in the channel {cm(r2)} above the centre: the microbalance reading should fall by about {ug(E2)} µg.",
           f"Step the bead from {cm(R / 2)} to {cm(R)} and look for the largest drop in the reading: it should come near {cm(rP)}, about {ug(EP)} µg. The peak is very flat (at {cm(r2)} the drop is only {s(qb * (EP - E2) / g * 1e9, 1)} µg smaller), so this finds its place only roughly.",
           f"Peel off all shells beyond r = {cm(r2)} and lower the rest into the Faraday pail: the electrometer should read {s(q2 * 1e9)} nC."],
  note="The −1 in the bracket is the correction for the core: there the true density is α, not the larger value 2α(1 − r/R)."),

 step_w("The field outside the ball",
  f"For r beyond R, all of the charge is inside: [[Q_in = Q]]. The field is exactly that of a [[point charge Q at the centre|law]]. At the surface it is {s(ES)} V/m, the same as the layer's formula gives, so there is [[no jump]]. At {cm(r3)} it is [[{s(E3)} V/m|unknown]].",
  r"\unknown{E=\frac{Q}{4\pi\varepsilon_0 r^2}}\qquad (r\ge R),\qquad E(R)=" + s(ES) + r"\ \text{V/m}",
  what_if=[(f"If the ball were squeezed to half its radius with the same Q", f"the field at {cm(r3)} would still be {s(E3)} V/m. But at {cm(r1)}, in the core, it would become 8 times stronger: {s(8 * E1)} V/m."),
           (f"If we used the layer's formula at {cm(r_bad)}", f"the bracket would be {sig(64 * 1.5 ** 3 - 48 * 1.5 ** 4 - 1)} and the field {s(E_bad)} V/m, pointing inward. That is nonsense: the formula counts negative charge that is not there. The true value is {s(Ef(r_bad))} V/m."),
           ("If the distance from the centre is doubled", f"the field falls to a quarter: from {s(ES)} V/m at {cm(R)} to {s(E3)} V/m at {cm(r3)}.")],
  measure=[f"Hold the +{s(qb * 1e9)} nC bead {cm(r3)} above the ball's centre, hanging from the microbalance: the reading falls by about {ug(E3)} µg.",
           "Measure at several distances and plot E against 1/r²: outside the ball the points lie on a straight line through zero whose slope is Q/(4πε₀).",
           "Use a field mill, an instrument with a spinning shutter that reads the field at its own opening. It is made of earthed metal and pulls field lines toward itself, so calibrate it in the same position with a ball of known charge."],
  note="The outside field tells us Q, but it can never tell us how the charge is arranged inside a round ball."),

 step_w("An electron in the core swings like a mass on a spring",
  f"Let an electron go at rest {cm(r1)} from the centre. Its charge is −e, so the force points [[against the field, back to the centre|law]], and in the core it grows in proportion to r. That is the force of a [[spring with stiffness K = eα/(3ε₀)]] = {sci(K)} N/m. So it swings in simple harmonic motion with period [[T = {s(T * 1e9)} ns|unknown]].",
  r"F=-eE=-\hl{K}r,\quad K=\frac{8eQ}{15\pi\varepsilon_0R^3};\qquad \unknown{T=2\pi\sqrt{\frac{m}{K}}=2\pi\sqrt{\frac{15\pi\varepsilon_0 mR^3}{8eQ}}}=" + s(T * 1e9) + r"\ \text{ns}",
  what_if=[(f"If it were released at {cm(r1 / 2)} instead of {cm(r1)}", f"the period would still be {s(T * 1e9)} ns. Only its top speed at the centre would halve, from {sci(w0 * r1)} to {sci(w0 * r1 / 2)} m/s."),
           (f"If Q were 4 times larger", f"the stiffness would be 4 times larger and the period would halve to {s(T / 2 * 1e9)} ns."),
           ("If a proton were released there instead", "it would be pushed outward, away from the centre, and would leave the ball. Only a negative charge is pulled back to the centre.")],
  measure=[f"In principle: use a cloud of positive ions in a vacuum as the 'ball' and put a metal plate on either side: the swinging electron makes a tiny current flow between the plates. After a very sensitive amplifier, a spectrum analyser would show a peak at f = 1/T = {s(f0 / 1e6)} MHz.",
           "Apply a weak radio signal to the plates and sweep its frequency: the electron's swing grows strongly when the signal matches f.",
           f"Show the amplified signal on an oscilloscope, which draws voltage against time: the spacing of neighbouring peaks is the period T."],
  note=f"We assume a vacuum and a fixed ball that the electron can pass through freely, so not a foam ball. The ion cloud is a thought experiment: a real one needs a trap to hold it, its density would not follow our rule exactly, and the fields of the trap and plates would change the frequency. The electron's weight is about {sci(weight_ratio, 1)} of the electric force here, so we ignore it."),

 step_w("What if the electron swings beyond the core?",
  f"Now release it at [[{cm(rA)}|given]], in the outer layer. There the force is only {pc(Ef(rA) / lin(rA))} of what the spring formula would give. The force is [[no longer proportional to the distance|warn]], so the motion is [[not simple harmonic|unknown]]. The electron still swings back and forth regularly, but one swing takes longer: [[{s(TA * 1e9)} ns|unknown]] instead of {s(T * 1e9)} ns.",
  r"\tfrac R2<r\le R:\quad F=-\frac{eQ}{60\pi\varepsilon_0r^2}\left[64\frac{r^3}{R^3}-48\frac{r^4}{R^4}-1\right]\ \hl{\ne -Kr}",
  what_if=[(f"If it were released at exactly {cm(R / 2)}", f"it would never leave the core, and the period would still be exactly {s(T * 1e9)} ns. That is the largest swing that is simple harmonic."),
           (f"If it were released at {cm(r3)}, outside the ball", f"one swing would take {s(TB * 1e9)} ns, {s(TB / T)} times as long, because the pull out there is weak."),
           (f"If we trusted the spring formula for the release at {cm(rA)}", f"we would predict a top speed of {sci(w0 * rA)} m/s at the centre; the true value is {sci(vA)} m/s, because the weaker pull does less work.")],
  measure=[f"In the ion-cloud thought experiment of the last step, raise the size of the swing and watch the spectrum analyser: the peak stays at {s(f0 / 1e6)} MHz while the electron stays in the core, then moves down, to {s(1 / TA * 1e-6)} MHz for a {cm(rA)} swing.",
           f"Look for overtones: a swing that is not simple harmonic also contains weaker frequencies at whole multiples of its own (for this symmetric ball, at 3 times, 5 times and so on). Note that the plates and amplifier can add overtones of their own.",
           "Compute it: step the motion forward in tiny time steps on a computer using F = ma and read off the time for one full swing. That is how we got our number, and an energy calculation gave the same."],
  note="MIT asks only whether the motion is still simple harmonic (it is not). The periods for the larger swings are our extra step, found numerically; the electron is released at rest, so it moves along a straight line through the centre."),
]

exercise(
 "32-layered-charged-ball", 32, "An electron swinging through a charged ball",
 "Gauss's law with a density that changes with distance",
 "8.02X Problem Set 2, Problem 4 (Young & Freedman 22.65)",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/resources/802x_05_sol2/",
 "A ball of radius R carries a positive charge Q. Its charge density is a constant α from the centre out to R/2, then falls in a straight line, as 2α(1 − r/R), to zero at the surface. Find α, the electric field at every distance, and the share of the charge in the inner half. Then place an electron a little off centre: show that it swings in simple harmonic motion, find the period, and decide whether that is still true for swings larger than R/2.",
 [("Q", "total charge of the ball", f"{s(Q * 1e9)} nC (our example)"),
  ("R", "radius of the ball", f"{cm(R)} (our example)"),
  ("ρ(r)", "charge density", "α up to R/2, then 2α(1 − r/R) up to R"),
  ("e, m", "electron's charge (size) and mass", f"{sci(e)} C, {sci(me)} kg"),
  ("ε₀", "electric constant: how much field a given charge makes", f"{sci(eps0)} C²/(N·m²)")],
 steps,
 r"\alpha=\frac{8Q}{5\pi R^3},\quad E=\begin{cases}\dfrac{8Qr}{15\pi\varepsilon_0R^3} & r\le R/2\\[6pt] \dfrac{Q}{60\pi\varepsilon_0r^2}\left[64\dfrac{r^3}{R^3}-48\dfrac{r^4}{R^4}-1\right] & R/2\le r\le R\\[6pt] \dfrac{Q}{4\pi\varepsilon_0r^2} & r\ge R\end{cases}\quad \frac{Q_\text{core}}{Q}=\frac{4}{15},\quad T=2\pi\sqrt{\frac{15\pi\varepsilon_0mR^3}{8eQ}}",
 "Our α, the field in all three regions, and the electron's period are the same as in MIT's solution, as is the conclusion that swings larger than R/2 are not simple harmonic. The share 4/15 follows from MIT's own field at R/2. The example numbers and the periods of the larger swings are ours, checked in the build by adding up the Coulomb potentials of small pieces directly, and by simulating the electron's motion.",
 course="8.02", verified="official",
)
