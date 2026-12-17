import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 1, Problem 1: electric vs gravitational force
# between the electron and the proton of a hydrogen atom.
# Constants: CODATA 2018 values. The separation r is our example (Bohr radius);
# MIT's problem is symbolic in r and the ratio does not depend on it.
# ---------------------------------------------------------------------------
k = 8.9875517923e9          # Coulomb constant 1/(4 pi eps0), N m^2/C^2
e = 1.602176634e-19         # elementary charge, C (exact in SI)
G = 6.67430e-11             # gravitational constant, N m^2/kg^2
m_e = 9.1093837015e-31      # electron mass, kg
m_p = 1.67262192369e-27     # proton mass, kg
a0 = 5.29177210903e-11      # Bohr radius, m (our example separation)
hbar = 1.054571817e-34      # reduced Planck constant, J s
c = 299792458.0             # speed of light, m/s
alpha = 7.2973525693e-3     # fine-structure constant
E_ion_eV = 13.605693122994  # hydrogen ionisation energy (Rydberg energy), eV
m_u = 1.66053906660e-27     # atomic mass unit, kg
m_H = m_p + m_e             # hydrogen atom mass (binding energy neglected: 1 part in 10^8)
m_mu_over_m_e = 206.7682830  # muon/electron mass ratio (CODATA 2018)
R_inf = 10973731.568160     # Rydberg constant, 1/m
h = 6.62607015e-34          # Planck constant, J s (exact)


def sci(x, n=3):
    """Plain-text scientific notation, e.g. 2.27 × 10³⁹."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{man:.{n - 1}f} × 10{sup}"


def tex(x, n=3):
    """KaTeX scientific notation, e.g. 2.27\\times10^{39}."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    return f"{man:.{n - 1}f}\\times10^{{{ex}}}"


def F_elec(q1, q2, r):
    return k * q1 * q2 / r ** 2


def F_grav(M1, M2, r):
    return G * M1 * M2 / r ** 2


# --- Step quantities --------------------------------------------------------
FE = F_elec(e, e, a0)
FG = F_grav(m_e, m_p, a0)
ratio = FE / FG
ratio_formula = k * e ** 2 / (G * m_e * m_p)

# Check 1: the ratio of the two computed forces equals the r-free formula
check(ratio, ratio_formula, "F_E/F_G at a0 equals k e^2/(G m_e m_p)")
# Check 2 (independent constants): k e^2 = alpha * hbar * c, so the ratio = alpha hbar c / (G m_e m_p)
check(ratio, alpha * hbar * c / (G * m_e * m_p), "ratio via fine-structure constant", rel=1e-8)
# Check 3: the Bohr radius from the energy route: a0 = k e^2 / (2 E_ion) and a0 = hbar^2/(m_e k e^2)
check(a0, k * e ** 2 / (2 * E_ion_eV * e), "a0 from the 13.6 eV ionisation energy", rel=1e-8)
check(a0, hbar ** 2 / (m_e * k * e ** 2), "a0 = hbar^2/(m_e k e^2)", rel=1e-8)
# Check 4: MIT's rounded constants give the same answer to their quoted precision (about 2 x 10^39)
ratio_mit_consts = 9.0e9 * (1.6e-19) ** 2 / (6.67e-11 * 9.1e-31 * 1.67e-27)
check(round(ratio_mit_consts / 1e39), 2, "MIT constants: ratio rounds to 2 x 10^39")
check(round(ratio / 1e39), 2, "CODATA constants: ratio rounds to 2 x 10^39")
check(round(ratio_mit_consts / ratio, 2), 1.0, "MIT-constant ratio within 1% of CODATA ratio")

# Distance independence (part b)
r_list = [a0 / 2, 2 * a0, 1.0, 3.844e8]
for r in r_list:
    check(F_elec(e, e, r) / F_grav(m_e, m_p, r), ratio, f"ratio unchanged at r = {r} m")
FE_2r, FG_2r = F_elec(e, e, 2 * a0), F_grav(m_e, m_p, 2 * a0)
check(FE_2r, FE / 4, "doubling r quarters F_E")
check(FG_2r, FG / 4, "doubling r quarters F_G")
# Distance at which the electric force would fall to today's (r = a0) gravitational force
r_match = a0 * math.sqrt(ratio)
check(F_elec(e, e, r_match), FG, "electric force at r_match equals F_G at a0")

# Weaker-falling hypothetical: if gravity went as 1/r (it does not), the distance where it would catch up
# F_E = k e^2/r^2,  F_G' = G m_e m_p a0 /(a0 r) scaled so F_G'(a0) = FG  ->  F_E = F_G' at r = a0 * ratio
r_cross_1overr = a0 * ratio
check(F_elec(e, e, r_cross_1overr), FG * a0 / r_cross_1overr, "hypothetical 1/r gravity crossover")

# Proton-proton comparison (two hydrogen nuclei), and the electron-electron one
ratio_pp = k * e ** 2 / (G * m_p ** 2)
ratio_ee = k * e ** 2 / (G * m_e ** 2)
check(ratio_pp, ratio * m_e / m_p, "pp ratio = ep ratio x m_e/m_p")
check(ratio_ee, ratio * m_p / m_e, "ee ratio = ep ratio x m_p/m_e")

# Part (c): bulk matter.  Two 1 kg balls of hydrogen 1 m apart
N_H = 1.0 / m_H                          # atoms in 1 kg of hydrogen
Q_p = N_H * e                            # total proton charge in 1 kg
FG_balls = F_grav(1.0, 1.0, 1.0)
FE_stripped = F_elec(Q_p, Q_p, 1.0)      # if every electron were removed from both balls
check(FE_stripped / FG_balls, k * e ** 2 / (G * m_H ** 2), "stripped-ball ratio = k e^2/(G m_H^2)")

# Earth and Moon
M_E, M_M, d_EM = 5.972e24, 7.342e22, 3.844e8
FG_EM = F_grav(M_E, M_M, d_EM)
check(FG_EM, G * M_E * M_M / d_EM ** 2, "Earth-Moon gravity")

# Imbalance fraction f: fraction of electrons that would have to be missing from two hydrogen bodies
# for their electric repulsion to cancel their gravitational attraction (charge proportional to mass)
f_bal = math.sqrt(G / k) * m_H / e
# Independent check: plug back into the two-ball forces (both F scale the same way with r and mass)
check(F_elec(f_bal * Q_p, f_bal * Q_p, 1.0), FG_balls, "imbalance f makes repulsion equal gravity (1 kg, 1 m)")
check(F_elec(f_bal * e * M_E / m_H, f_bal * e * M_M / m_H, d_EM), FG_EM, "same f balances Earth-Moon")
check(f_bal, 1 / math.sqrt(k * e ** 2 / (G * m_H ** 2)), "f = 1/sqrt(ratio for two H atoms)")
f_10 = 10 * f_bal
check(F_elec(f_10 * Q_p, f_10 * Q_p, 1.0) / FG_balls, 100.0, "10x imbalance -> 100x gravity")
# Ordinary rock/water: roughly one proton per two nucleons (approximate)
f_rock = math.sqrt(G / k) / (0.5 * e / m_u)
# Earth's net charge from the fair-weather field (~100 V/m, order of magnitude)
R_E = 6.371e6
Q_earth = 100.0 * R_E ** 2 / k
check(F_elec(Q_earth, 1.0, R_E), 100.0, "field of Q_earth at surface is 100 V/m")
Earth_protons_charge = 0.5 * M_E / m_u * e   # approximate total proton charge of Earth
frac_earth = Q_earth / Earth_protons_charge
gram_protons = 0.5 * 1e-3 / m_u * e         # proton charge in 1 g of ordinary matter (approx.)

# Balmer lines (vacuum wavelengths, reduced-mass Rydberg) and the ionisation energy from R
R_H = R_inf / (1 + m_e / m_p)
balmer_nm = [1e9 / (R_H * (1 / 4 - 1 / n ** 2)) for n in (3, 4, 5)]
check(h * c * R_inf / e, E_ion_eV, "hcR_inf equals the 13.6 eV Rydberg energy", rel=1e-8)
check(balmer_nm[0], 656.47, "H-alpha vacuum wavelength", rel=1e-4)
# Zeros after the decimal point in F_G (0.000...0ddd): one fewer than the size of the exponent
FG_exp = int(math.floor(math.log10(FG)))
FG_zeros = -FG_exp - 1
check(len(f"{FG:.60f}".split(".")[1]) - len(f"{FG:.60f}".split(".")[1].lstrip("0")), FG_zeros, "count zeros in F_G")
# Muon: same charge, larger mass
FG_mu = F_grav(m_mu_over_m_e * m_e, m_p, a0)
# Magnetic/motional corrections inside the atom are of relative size alpha^2 (v/c = alpha in the Bohr ground state)
v_bohr = hbar / (m_e * a0)
check(v_bohr / c, alpha, "Bohr ground-state speed is alpha c", rel=1e-8)
# Neutral hydrogen atom 1 m from an electron: induced-dipole attraction (static polarizability 4.5 a0^3, exact for H)
r1 = 1.0
alpha_pol = 4.5 * a0 ** 3                       # polarizability volume, m^3 (SI polarizability = 4 pi eps0 * this)
E_at_atom = k * e / r1 ** 2
p_ind = alpha_pol * E_at_atom / k               # p = 4 pi eps0 alpha_pol E = alpha_pol E / k
F_dip = 2 * alpha_pol * k * e ** 2 / r1 ** 5    # from U = -(1/2)(4 pi eps0 alpha_pol) E^2
# Independent route: the dipole as charges +e and -e separated by d = p/e, summed point-charge forces
d_sep = p_ind / e
F_dip_pts = F_elec(e, e, r1 - d_sep / 2) - F_elec(e, e, r1 + d_sep / 2)
check(F_dip, F_dip_pts, "induced-dipole force: energy route vs point charges", rel=1e-6)
F_bare = F_elec(e, e, r1)
FG_eH = F_grav(m_e, m_H, r1)
# Earth-Moon: the orbital-period route and its centre-of-mass bias
T_moon_days = 2 * math.pi * math.sqrt(d_EM ** 3 / (G * (M_E + M_M))) / 86400
F_from_period = M_M * (2 * math.pi / (T_moon_days * 86400)) ** 2 * d_EM
bias_pct = (F_from_period / FG_EM - 1) * 100
check(bias_pct / 100, M_M / M_E, "period route is high by M_Moon/M_Earth")
# Net charge per kilogram that balances gravity is composition-independent: Q/M = sqrt(G/k)
check(f_rock * 0.5 * e / m_u, f_bal * e / m_H, "same Q/M for rock and hydrogen")

# Pythagoras-style sanity: forces in the atom vs electron weight on Earth
W_e = m_e * 9.8
FE_over_weight = FE / W_e

from lib import why
ke2, Gmm = k * e ** 2, G * m_e * m_p
one_in = 1 / f_bal
m_stoney = math.sqrt(k * e ** 2 / G)            # mass at which two e-charged particles' gravity equals their electric force
m_planck = math.sqrt(hbar * c / G)
check(ratio, alpha * m_planck ** 2 / (m_e * m_p), "ratio = alpha * m_Planck^2/(m_e m_p)", rel=1e-8)
QM_balance = math.sqrt(G / k)                    # C/kg needed for electric repulsion to cancel gravity, any material
lam_c = hbar / (m_e * c)                         # reduced Compton wavelength of the electron
check(F_elec(e, e, 2 * a0) / F_elec(e, e, a0), 0.25, "doubling r quarters the force (why-chain number)")
W = [
 [why("Why do the electron and the proton pull on each other in two different ways at once?",
      "Forces act on particular properties of a particle, and these two particles have two that matter here: electric charge and mass.",
      "Electric forces act on charge; gravity acts on mass.",
      "The proton has charge +e and the electron −e, so they attract electrically.",
      "Both also have mass, and any two masses attract, so they attract gravitationally too.",
      "Charge and mass are separate properties: a neutron has mass but no charge, so having one does not fix the other.",
      root="measurement"),
  why(f"Why do we use the Bohr radius, {sci(a0)} m, as the distance?",
      "Because the problem leaves the distance as a symbol, so we pick a natural number to make the forces concrete (our example): the typical size of a hydrogen atom.",
      "The choice cannot change the answer to part (a), because the ratio of the two forces does not depend on the distance (step 4); it only sets the size of each separate force.",
      "The Bohr radius is a natural choice because it is the most likely electron–proton distance in hydrogen's lowest-energy state: the chance of finding the electron in a thin shell at distance r peaks at r = a₀ (very nearly; about 0.05% further, because the proton is not infinitely heavy). Quantum mechanics gives no fixed orbit, and the average distance is larger, 1.5 a₀.",
      "The ground state has this size because it is the state of lowest total energy: bringing the electron closer lowers its electric energy, but confining it more tightly raises its kinetic energy, and a₀ is where the trade-off is best.",
      "Tighter confinement raises the kinetic energy because in quantum mechanics a particle confined to a smaller region must have a larger spread of momentum (the uncertainty principle), and more momentum means more kinetic energy.",
      f"Working out the trade-off gives a₀ = ħ²/(mₑke²) = {sci(a0)} m, which agrees with hydrogen's measured 13.6 eV ionisation energy through a₀ = ke²/(2 × 13.6 eV).",
      root="model")],
 [why("Why does the electric force fall off as 1/r²?",
      "The proton's electric field spreads out equally in every direction.",
      "Field lines only start and end on charges; they never start or stop in empty space (Gauss's law).",
      "So every line leaving the proton still exists at any distance r.",
      "At distance r those lines are spread over a sphere of area 4πr², which grows as r².",
      "Field strength is lines per unit area, so it falls as 1/r².",
      "The force on the electron is its charge times the field there, so the force also falls as 1/r².",
      "This picture shows that Gauss's law and the 1/r² law go together; neither is derived from something deeper. Both are part of Maxwell's equations and are tested by experiment: the power of r has been measured to be 2 to better than 1 part in 10¹⁵.",
      root="maxwell"),
  why("Why does the force contain the product e × e = e²?",
      f"Because Coulomb's law makes the force proportional to the product of the two charges, and both charges have the same size, e = {sci(e, 4)} C.",
      "The force goes with the product because doubling either charge doubles the force, so it is proportional to each, and therefore to both multiplied together.",
      "Doubling either one doubles the force because the proton's charge sets how strong its field is, and the electron's charge sets how strongly it responds to that field (force = charge × field).",
      "Field strength is proportional to the source charge because fields of separate charges simply add (superposition), so twice the charge is two copies of the same field.",
      "The two charges have the same size because every proton and every electron ever measured carries the same amount of charge with opposite signs; experiments find the sizes equal to better than 1 part in 10²⁰, though no accepted theory yet explains why.",
      root="measurement"),
  why("Why is the electric force an attraction here?",
      "The two charges have opposite signs, +e and −e.",
      "Opposite charges attract and like charges repel.",
      "That sign rule is what experiments with charged objects always find.",
      "It is built into Maxwell's equations through the way the fields of positive and negative charges point.",
      "Quantum field theory goes one level deeper: forces carried by a spin-1 particle (the photon) make like charges repel and opposite charges attract. Why nature's force carriers and charges are what they are is not explained.",
      root="coulomb")],
 [why("Why does gravity also fall off as 1/r²?",
      "The proton's gravitational influence spreads out equally in every direction, just like its electric field.",
      "Gravitational field lines end only on masses and never start or stop in empty space (Gauss's law for gravity, which, as for electricity, goes hand in hand with 1/r²).",
      "So the same total amount of field crosses every sphere around the proton.",
      "A sphere's area grows as r², so the field per unit area falls as 1/r².",
      "Newton checked this against the sky: the Moon, about 60 Earth radii away, falls toward Earth about 60² = 3600 times more weakly than an apple does.",
      root="newton-gravity"),
  why(f"Why is the gravitational force so tiny, {sci(FG)} N?",
      "It equals G × mₑ × mₚ ÷ r², and both masses are extremely small.",
      f"The electron's mass is {sci(m_e)} kg and the proton's {sci(m_p)} kg, so their product is only {sci(m_e * m_p)} kg².",
      f"G is also small, {sci(G)} N·m²/kg²: two 1 kg balls 1 m apart attract with only {sci(FG_balls)} N.",
      f"'Tiny' really reflects how light the particles are: two particles carrying charge e would attract by gravity as strongly as they repel electrically only if each had about {sci(m_stoney, 2)} kg, some 10¹⁸–10²¹ times the electron's and proton's masses.",
      "Why the electron and proton are so light compared with that scale (and with the Planck mass, about 2 × 10⁻⁸ kg) is an open question. A closely related puzzle, why the weak-force scale that sets particle masses sits so far below the Planck scale, is called the 'hierarchy problem'.",
      root="frontier"),
  why("Why is gravity always an attraction?",
      "Gravity acts on mass, and every mass ever measured is positive.",
      "In Newton's law two positive masses give a pull, never a push.",
      "No object with negative mass has ever been found.",
      "Even antimatter falls down: the ALPHA-g experiment at CERN (2023) found antihydrogen falling toward Earth, not away, at a rate consistent with ordinary matter within its roughly 25% uncertainty.",
      "So there is no 'negative' gravity to cancel the positive kind, unlike positive and negative charges.",
      root="measurement")],
 [why("Why does the distance cancel when we divide one force by the other?",
      "Both forces have r² underneath: k e²/r² and G mₑ mₚ/r².",
      "Dividing one by the other puts r² both on the top and on the bottom.",
      "Anything divided by itself is 1, so the r² parts cancel.",
      "This only works because both forces fall off with exactly the same power of distance.",
      "Both fall as 1/r² because both spread out over spheres in our three-dimensional space (steps 2 and 3).",
      root="measurement"),
  why(f"Why is the ratio such an enormous number, {sci(ratio)}?",
      "The ratio is k e² divided by G mₑ mₚ: the electric 'strength' of the pair over its gravitational 'strength'.",
      f"The electric part is k e² = {sci(ke2)} N·m².",
      f"The gravitational part is G mₑ mₚ = {sci(Gmm)} N·m².",
      f"Another way to see it: the ratio equals α × (m_Planck)²/(mₑmₚ), where α ≈ 1/137 is an ordinary-sized pure number, so the hugeness comes from the particles being far lighter than the Planck mass, √(ħc/G) ≈ {sci(m_planck, 2)} kg.",
      "That gap comes from the measured values of e, mₑ, mₚ, k and G, which current physics takes from experiment rather than predicting.",
      root="measurement")],
 [why("Why can no distance, near or far, make gravity win, according to these two laws?",
      f"Because changing the distance changes both forces by exactly the same factor (doubling r makes each {sig(1 / 0.25)} times smaller), so their ratio stays the same.",
      "When two numbers are divided by the same factor, their ratio is unchanged, because the factor cancels between top and bottom.",
      "Both change by the same factor because both laws use the same 1/r², so neither falls off faster than the other at any distance.",
      "Only a force that fell off more slowly than the other could ever catch up, and here neither does.",
      "This is a statement about the laws as written. Gravity's 1/r² has been tested only down to tens of micrometres, so at atomic distances it is an extrapolation; Coulomb's law also changes below about 10⁻¹⁵ m, where the proton's size matters (step note).",
      root="math"),
  why("Why does the same ratio hold from atoms to the Earth–Moon distance?",
      "Because the ratio k e²/(G mₑ mₚ) contains no distance at all, so it is the same at half the Bohr radius, twice it, 1 m or the Earth–Moon distance.",
      "It contains no distance because neither law has a built-in length: each depends on distance only through 1/r², with no other length that could start to matter at large or small r.",
      "Whether nature really has no such length is an experimental question: the electric inverse-square law is confirmed from well below atomic sizes out to planetary scales, and gravity's from tens of micrometres to the solar system.",
      f"Quantum electrodynamics does add a length to Coulomb's law (vacuum polarisation, important only within roughly {sci(lam_c, 1)} m of a charge), but its effect fades exponentially beyond that; at the Bohr radius, over 100 times farther out, it changes the force by far less than a millionth.",
      "Gravity's law has not been tested at atomic distances, so applying it there is an extrapolation; known corrections (general relativity) are utterly negligible for such light, slow particles.",
      root="measurement")],
 [why("Why do the electric forces between large bodies like planets cancel out?",
      "A distant body feels the pull of every proton and the push of every electron in a planet.",
      "If a planet has equal numbers of the two, those pulls and pushes cancel.",
      "Planets contain almost exactly equal numbers of protons and electrons.",
      "That is because any spare charge attracts opposite charges from its surroundings (and pushes like charges away) until it is neutralised.",
      "That neutralising pull is strong because electric forces are so much stronger than gravity (about 10³⁹ times, between an electron and a proton): even a minute net charge makes forces large enough to drag charged particles in or out.",
      f"So imbalances are erased, and big bodies are left almost perfectly neutral: Earth's net charge, estimated from the fair-weather field of about 100 V/m, is roughly {sci(frac_earth, 1)} of its total proton charge (an order-of-magnitude estimate).",
      root="coulomb"),
  why("Why doesn't gravity cancel out the same way?",
      "Gravity only ever attracts; there is no negative mass to cancel it (step 3).",
      "So every kilogram of a planet adds to the pull, and nothing takes any away.",
      f"The pull grows with the total masses involved: Earth and Moon attract with about {sci(FG_EM)} N.",
      "Mass cannot be neutralised the way charge is, because there is no negative mass for a body to attract: gravity pulls more mass in, which adds to the pull instead of cancelling it.",
      "So at the scale of moons, planets and stars, gravity is the one large force left.",
      root="measurement")],
 [why("Why does the needed imbalance come out as one divided by a square root?",
      "Suppose each body is missing the same fraction f of its electrons, so each has a net charge proportional to f.",
      "Their electric repulsion is proportional to (charge₁ × charge₂), so it is proportional to f × f = f².",
      "Gravity between them does not depend on f (removing so few electrons changes the masses by a negligible amount).",
      "Setting repulsion equal to gravity gives f² × (the electric-to-gravity ratio for two hydrogen atoms) = 1.",
      f"Solving for f gives one over the square root of that ratio: f = {sci(f_bal)}, about one electron missing in every {sci(one_in)}.",
      root="math"),
  why("Why does the same tiny imbalance work for bodies of any size?",
      "If each body's charge is the same fraction of its mass, charge and mass grow together.",
      "The repulsion goes as (charge₁ × charge₂)/r² and gravity as (mass₁ × mass₂)/r².",
      "With charge proportional to mass, the two products grow in exactly the same way.",
      "So the balance depends only on charge per kilogram, not on the bodies' sizes or their distance.",
      f"So the balance needs a net charge of √(G/k) ≈ {sci(QM_balance, 2)} C per kilogram, for any size and any material; only the fraction of electrons this represents depends on the material.",
      root="math")],
]
_W = iter(W)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)

# --- Steps ------------------------------------------------------------------
steps = [
 step_w("Picture the hydrogen atom",
  f"Hydrogen is the simplest atom: one [[proton|given]] (charge +e) and one [[electron|given]] (charge −e), a distance [[r|given]] apart. They pull on each other in two different ways at once: [[electrically|law]], because their charges are opposite, and [[gravitationally|law]], because both have mass. We want to know how the two pulls compare. For concrete numbers we use r = [[{sci(a0)} m|given]], the Bohr radius (our example). MIT's problem leaves r unspecified, and we will see why that is fine.",
  r"\text{proton: } +\given{e},\ \given{m_p} \qquad \text{electron: } -\given{e},\ \given{m_e} \qquad \text{separation } \given{r} = " + tex(a0) + r"\ \text{m}",
  what_if=[("If we picked r = 1 m instead (a hydrogen atom stretched to the size of a person)",
            f"both forces become tiny: the electric pull drops to {sci(F_elec(e, e, 1.0))} N and gravity to {sci(F_grav(m_e, m_p, 1.0))} N. Both shrink by the same factor, (1 m ÷ a₀)² = ({sci(1.0 / a0)})² = {sci((1.0 / a0) ** 2)}."),
           ("If we compared two protons instead of an electron and a proton",
            f"the charges are the same size, but the masses are both m_p, so gravity is m_p/m_e = {sig(m_p / m_e, 4)} times stronger than for the electron–proton pair. (Two protons push apart electrically instead of pulling.)")],
  measure=[f"View a hydrogen discharge tube through a diffraction-grating spectrometer: the visible (Balmer) lines near {sig(balmer_nm[0])}, {sig(balmer_nm[1])} and {sig(balmer_nm[2])} nm fit 1/λ = R(1/4 − 1/n²). The fitted Rydberg constant R gives the energy needed to pull the electron away, hcR ≈ {sig(E_ion_eV)} eV, and r = ke²/(2 × {sig(E_ion_eV)} eV) gives the Bohr radius.",
           "Look up the electron and proton charge and masses in the CODATA tables (NIST): these are the measured values we use.",
           "Electron diffraction off a crystal gives atomic spacings of a few × 10⁻¹⁰ m, confirming atoms are this size (it measures spacing between atoms, not the radius of one atom)."],
  note="Quantum mechanics says the electron has no fixed orbit; the Bohr radius is its most likely distance from the proton in the ground state. The comparison below does not depend on r, so this subtlety does not affect the answer."),

 step_w("The electric pull: Coulomb's law",
  f"[[Coulomb's law|law]] says the electric force between two charges is k times the product of the charges, divided by the distance squared. Here both charges have size e, so the size of the force is [[F_E = ke²/r²|unknown]]. With r = {sci(a0)} m that is [[{sci(FE)} N|unknown]]. The charges are opposite, so the force is an [[attraction|law]]: the electron is pulled toward the proton and vice versa, equally hard.",
  r"\law{F_E = \frac{k\,e^2}{r^2}} = \frac{(" + tex(k, 4) + r")(" + tex(e, 4) + r")^2}{(" + tex(a0, 4) + r")^2} = \unknown{" + tex(FE) + r"\ \text{N}}",
  what_if=[("If r were halved",
            f"the force would be 4 times larger, {sci(F_elec(e, e, a0 / 2))} N, because the distance is squared in the bottom of the fraction."),
           ("If the nucleus were helium's (charge +2e) with one electron",
            f"the pull at the same r would double to {sci(F_elec(2 * e, e, a0))} N: the force is proportional to each charge."),
           ("Compared with the electron's weight on Earth",
            f"the electron weighs m_e·g = {sci(W_e)} N, so inside the atom the electric pull is {sci(FE_over_weight)} times its weight.")],
  measure=["A Coulomb torsion balance: two small charged spheres, one on a hanging rod. The scale reads the rod's twist angle; force = (torsion constant × angle) ÷ arm length.",
           "A digital balance with a charged sphere fixed above a charged sphere on the pan: the reading changes by F/g, so the change in grams × 0.0098 gives the force in newtons.",
           "The value of e itself: Millikan's oil-drop experiment. You watch a drop through a microscope and adjust the voltage between two plates until it hovers, so its charge is q = (weight × plate gap) ÷ voltage (the weight comes from its fall speed with the voltage off). Every drop's charge turns out to be a whole-number multiple of one smallest charge, e."],
  note=f"Coulomb's law as written holds for point charges at rest. The proton is about 10⁻¹⁵ m across, far smaller than r, so treating both as points is excellent here. The electron is not at rest (in Bohr's picture it moves at about c/{sig(1 / alpha)}), but the corrections from its motion are only about α² ≈ {sci(alpha ** 2, 1)} of the force."),

 step_w("The gravitational pull: Newton's law of gravity",
  f"[[Newton's law of gravitation|law]] has exactly the same shape as Coulomb's law, but with masses in place of charges and G in place of k: [[F_G = G·m_e·m_p/r²|unknown]]. Gravity always [[attracts|law]], since no negative mass is known. At the same distance this gives [[{sci(FG)} N|unknown]]. Look at that exponent: written out, the number has {FG_zeros} zeros after the decimal point before its first digit.",
  r"\law{F_G = \frac{G\,m_e m_p}{r^2}} = \frac{(" + tex(G, 4) + r")(" + tex(m_e, 4) + r")(" + tex(m_p, 4) + r")}{(" + tex(a0, 4) + r")^2} = \unknown{" + tex(FG) + r"\ \text{N}}",
  what_if=[(f"If the electron were replaced by a muon (same charge, {sig(m_mu_over_m_e)} times the mass)",
            f"gravity at the same r would grow {sig(m_mu_over_m_e)} times, to {sci(FG_mu)} N, while the electric pull would not change at all, because only the mass changed."),
           ("If r were doubled",
            f"gravity would fall to a quarter, {sci(FG_2r)} N, exactly as the electric force falls to a quarter, {sci(FE_2r)} N.")],
  measure=["A Cavendish torsion balance: small lead balls on a rod hanging from a thin fibre, with big lead balls brought close. A laser reflected off a mirror on the fibre moves a spot on the wall; the spot shift gives the twist angle, and from it G.",
           "The electron mass: an e/m tube (fine-beam tube) in Helmholtz coils. A voltmeter reads the accelerating voltage V, an ammeter reads the coil current (which sets B), and you measure the beam circle's radius with a ruler: e/m = 2V/(B²r²). Combined with Millikan's e, that gives m_e.",
           "The proton mass: a mass spectrometer or Penning trap, which measures how fast a proton circles in a known magnetic field (its cyclotron frequency); mass = eB ÷ (2π × frequency)."],
  note="The fields here are so weak that general relativity changes nothing measurable. One honest caveat: gravity's 1/r² law has been tested directly only down to separations of tens of micrometres; using it at atomic distances is an extrapolation that every physicist makes, and no experiment contradicts it."),

 step_w("Divide one by the other: the distance cancels",
  f"To compare, we divide. Both forces have [[r²|warn]] in the bottom, so r² cancels and the ratio is [[ke²/(G·m_e·m_p)|unknown]], with no r left in it. Putting in the numbers: [[F_E/F_G = {sci(ratio)}|unknown]]. The electric pull is about two thousand trillion trillion trillion times stronger. MIT's official solution gets [[about 2 × 10³⁹|law]] with rounded constants, which agrees.",
  r"\frac{F_E}{F_G} = \frac{k e^2/\cancel{r^2}}{G m_e m_p/\cancel{r^2}} = \hl{\frac{k\,e^2}{G\,m_e m_p}} = \unknown{" + tex(ratio) + r"}",
  what_if=[("If we used MIT's rounded constants (k = 9.0 × 10⁹, e = 1.6 × 10⁻¹⁹ C, G = 6.67 × 10⁻¹¹, m_e = 9.1 × 10⁻³¹ kg, m_p = 1.67 × 10⁻²⁷ kg)",
            f"the ratio comes out {sci(ratio_mit_consts)}: within {sig(abs(ratio_mit_consts / ratio - 1) * 100, 2)}% of our value, and both round to 2 × 10³⁹."),
           ("If we compared two electrons (they repel electrically and attract gravitationally)",
            f"gravity is weaker still because both masses are tiny: the ratio becomes {sci(ratio_ee)}."),
           ("If we compared two protons",
            f"the ratio drops to {sci(ratio_pp)}: still unimaginably large.")],
  measure=["You cannot weigh the two forces inside one atom directly; you obtain the ratio by measuring each constant separately (Millikan for e, a Cavendish balance for G, an e/m tube and a mass spectrometer for the masses; k is fixed by the speed of light and the definition of the SI units, k ≈ c² × 10⁻⁷) and combining them.",
           "A table-top feel for it: a balloon rubbed on hair carries only a small charge, yet it lifts bits of paper against the gravitational pull of the entire Earth.",
           f"A cross-check with different constants: ke² equals α·ħ·c, where α ≈ 1/{sig(1 / alpha)} is the fine-structure constant measured from the electron's magnetic moment. Using that route gives the same ratio (the build checks this)."],
  note="The cancellation needs both forces to fall off with the same power of r. Coulomb's 1/r² law is confirmed to extreme precision, including inside atoms; Newton's has been tested directly only down to tens of micrometres, so at atomic distances it is assumed (no experiment contradicts it)."),

 step_w("Can moving them closer or farther help gravity win?",
  f"Part (b) asks whether some distance would let gravity beat the electric force. Changing r multiplies [[both|warn]] forces by the same factor, so their ratio never changes. At r = 1 m, at half the Bohr radius, or at the Earth–Moon distance, the ratio is still [[{sci(ratio)}|unknown]]. [[No distance|law]] makes gravity stronger between these two particles.",
  r"\frac{F_E(r)}{F_G(r)} = \frac{k e^2}{G m_e m_p} \quad \text{for every } r \;\Rightarrow\; \hl{\text{no crossover}}",
  what_if=[("If we pull them apart until the electric force is as weak as gravity is now",
            f"we would need r = a₀·√(ratio) = {sci(r_match)} m, about {sig(r_match / d_EM, 2)} times the Earth–Moon distance. Yet at that distance gravity would have dropped by the same factor, so it is still {sci(ratio)} times weaker."),
           ("If gravity instead fell off as 1/r (a made-up law, not ours)",
            f"the ratio would grow with r, and the two forces would be equal at r = {sci(r_cross_1overr)} m. The answer is 'never' only because both laws fall off with the same power of r (both 1/r²)."),
           ("If we halve r",
            f"both forces become 4 times bigger: {sci(F_elec(e, e, a0 / 2))} N and {sci(F_grav(m_e, m_p, a0 / 2))} N. Their ratio is unchanged.")],
  measure=["With the torsion balance, measure the electric force between two charged spheres at 10 cm and at 20 cm: the twist angle drops to about a quarter.",
           "With a Cavendish balance, move the big lead balls from one distance to twice that (centre to centre): the laser-spot shift drops to about a quarter.",
           "Plot force against 1/r² for several separations: both sets of data fall on straight lines through the origin. That is what '1/r²' means, and why the ratio is the same at every distance."],
  note="Limits: at about 10⁻¹⁵ m the proton's size matters and it is no longer a point charge, and gravity's 1/r² law is directly tested only down to tens of micrometres. Within the two laws as given, the ratio is the same at every distance."),

 step_w("So why does gravity run the solar system?",
  f"Part (c). Charges come in [[two signs that cancel|law]]: a neutral object has as many protons as electrons, so the pulls and pushes a distant charge feels from it almost exactly cancel. Mass has [[one sign only|law]], so gravity from every particle adds up. Two 1 kg balls of hydrogen 1 m apart attract by gravity with only [[{sci(FG_balls)} N]]. If every electron were stripped from both, their protons would repel with [[{sci(FE_stripped)} N|warn]]. Real matter stays neutral, so the electric part cancels and only gravity remains between planets: the Earth–Moon pull is [[{sci(FG_EM)} N|unknown]].",
  r"\text{neutral: } \sum q = 0 \Rightarrow F_E \approx 0, \qquad \sum m > 0 \Rightarrow \unknown{F_G^{\text{Earth-Moon}} = " + tex(FG_EM) + r"\ \text{N}}",
  what_if=[("If one ball kept only its protons and the other kept only its electrons",
            "the two would attract instead of repel, with the same size of force, because the charges are equal and opposite. Either way, electric forces between bulk matter only appear when the charges do not balance."),
           ("If the Moon were twice as far away",
            f"the gravitational pull would drop to a quarter, {sci(F_grav(M_E, M_M, 2 * d_EM))} N, but it would still be the only significant force between them, because both bodies stay neutral."),
           ("For a neutral hydrogen atom 1 metre from an electron",
            f"the proton pulls the electron and the atom's own electron pushes it almost equally hard. Only a tiny attraction remains, because the electron's push slightly shifts the atom's charges apart: about {sci(F_dip, 2)} N, versus {sci(F_bare)} N from a bare proton. (Even this leftover is far larger than their gravity, {sci(FG_eH, 2)} N.)")],
  measure=["Hold an electroscope or electrometer near a neutral object: it reads essentially zero charge, while it reads clearly after you rub the object.",
           "An electric field mill on open ground reads the fair-weather field, on the order of 100 V/m pointing down. Put another way, Earth's surface carries a small negative charge.",
           f"The Earth–Moon force: from the Moon's orbital period (about {sig(T_moon_days)} days) and distance (measured by bouncing lasers off retro-reflectors on the Moon), F ≈ M_Moon·(2π/T)²·d (about {sig(bias_pct, 1)}% high, because the Moon actually circles the Earth–Moon centre of mass, slightly short of Earth's centre)."],
  note="Neutrality is not perfect: thunderclouds and the fair-weather field show local charge separation. But the net charge of planets and stars is tiny compared with their proton count, as the next step quantifies."),

 step_w("How neutral must matter be for gravity to win?",
  f"Suppose a fraction [[f|unknown]] of the electrons were missing from two bodies of hydrogen, so each carries net charge f·(number of protons)·e. Their electric repulsion equals their gravity when f = √(G/k)·m_H/e = [[{sci(f_bal)}|unknown]]: fewer than one missing electron in a billion billion. Because the charge then grows with mass, this balance holds for any two such bodies at any distance. Earth's surface charge, from the fair-weather field, is roughly [[{sci(Q_earth, 2)} C|given]] (an estimate), only about {sci(frac_earth, 1)} of its proton charge, far below the f ≈ {sci(f_rock, 2)} that rocky matter would need. So gravity wins.",
  r"k\,\frac{(f N e)^2}{r^2} = G\,\frac{(N m_H)^2}{r^2} \;\Rightarrow\; \hl{f = \sqrt{\tfrac{G}{k}}\,\frac{m_H}{e}} = \unknown{" + tex(f_bal) + r"}",
  what_if=[("If the imbalance were 10 times larger",
            f"f = {sci(f_10)} and the electric repulsion would be 10² = 100 times gravity, because the force goes as charge squared."),
           ("If the bodies were rock or water instead of hydrogen (roughly one proton per two nucleons)",
            f"each kilogram holds about half as many protons, so the balance needs about twice the fraction, f ≈ {sci(f_rock, 2)}."),
           (f"If Earth and Moon each carried the balancing imbalance (f ≈ {sci(f_rock, 2)} for rock, i.e. a net charge of √(G/k) = {sci(math.sqrt(G / k))} C per kilogram)",
            f"the electric repulsion would cancel the {sci(FG_EM)} N gravitational pull exactly. Earth would no longer hold the Moon in orbit: the Moon would drift off in a straight line relative to Earth (while both still circle the Sun).")],
  measure=["A Faraday cup connected to an electrometer reads the net charge put into the cup, so you can measure how much charge a rubbed object really carries.",
           f"A coulombmeter (a charge-measuring electrometer) reads charges down to about a nanocoulomb. Comparing that with the roughly {sci(gram_protons, 1)} C of proton charge in a single gram of ordinary matter shows how good everyday neutrality is.",
           f"For Earth: integrate the field-mill reading over the whole surface (Gauss's law), so Q ≈ E·R²/k with R = {sig(R_E / 1000, 4)} km. That is how we estimated Earth's charge here."],
  note="The Earth-charge figure is an order-of-magnitude estimate (the fair-weather field varies with weather and location; we used 100 V/m and assumed one proton per two nucleons). It is far from f either way, so the conclusion is safe."),
]

exercise(
 "11-hydrogen-electric-vs-gravity", 11, "Electric vs gravitational pull in hydrogen", "Coulomb's law vs gravity",
 "8.02X Spring 2005, Problem Set 1, Problem 1",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/640bb7647f2a69ce330278b2ce565a76_802x_05_pset1.pdf",
 "The electron and the proton in a hydrogen atom pull on each other in two ways: through their opposite charges and through their masses. (a) How many times stronger is the electric force than the gravitational one? (b) Could a different separation make gravity the stronger of the two? (c) Use these answers to explain why gravity, not electricity, controls the motion of planets and stars.",
 [("e", "elementary charge (proton +e, electron −e)", f"{sci(e, 4)} C"),
  ("mₑ", "electron mass", f"{sci(m_e, 4)} kg"),
  ("mₚ", "proton mass", f"{sci(m_p, 4)} kg"),
  ("k", "Coulomb constant 1/(4πε₀)", f"{sci(k, 4)} N·m²/C²"),
  ("G", "gravitational constant", f"{sci(G, 4)} N·m²/kg²"),
  ("r", "electron–proton separation (Bohr radius)", f"{sci(a0, 4)} m (our example)")],
 steps,
 r"\frac{F_E}{F_G}=\frac{k\,e^2}{G\,m_e m_p}=" + tex(ratio) + r"\ \ \text{(independent of } r\text{)}",
 f"MIT's official solution gives F_E/F_G ≈ 2 × 10³⁹ from the same formula ke²/(G·mₑ·mₚ), notes that it does not depend on distance because both laws go as 1/r², and explains (c) by the charge neutrality of matter on large scales. Our value with CODATA constants, {sci(ratio)}, agrees; MIT's rounded constants give {sci(ratio_mit_consts)}. The forces at the Bohr radius and the neutrality estimate in the last step are our additions.",
 course="8.02", verified="official",
)
