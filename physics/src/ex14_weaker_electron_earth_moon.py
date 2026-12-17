import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 1, Problem 2: if the electron's charge were
# smaller in size by 10^-9 % (a factor 1 - 1e-11) while the proton's stays e,
# compare the electric and gravitational forces between Earth and Moon, and
# decide whether they could stay bound.
# Constants: CODATA 2018. Earth/Moon data: standard reference values.
# Model (MIT's): half of each body's mass is protons, one electron per proton.
# ---------------------------------------------------------------------------
k = 8.9875517923e9          # Coulomb constant, N m^2/C^2
e = 1.602176634e-19         # elementary charge, C (exact in SI)
G = 6.67430e-11             # gravitational constant, N m^2/kg^2
m_p = 1.67262192369e-27     # proton mass, kg
m_e = 9.1093837015e-31      # electron mass, kg
M_E = 5.972e24              # Earth mass, kg
M_M = 7.342e22              # Moon mass, kg
d = 3.844e8                 # mean Earth-Moon centre distance, m
R_E = 6.371e6               # Earth mean radius, m
c_light = 299792458.0       # m/s
delta = 1e-11               # fractional reduction of the electron's charge (10^-9 percent)


def sci(x, n=3):
    """Plain-text scientific notation, e.g. 2.86 × 10²¹."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{man:.{n - 1}f} × 10{sup}"


def tex(x, n=3):
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    return f"{man:.{n - 1}f}\\times10^{{{ex}}}"


# --- Step 1: leftover charge per proton-electron pair ----------------------------
q_e_new = -(1 - delta) * e
q_pair = e + q_e_new                               # = +delta e
check(q_pair, delta * e, "pair leftover = delta e", rel=1e-4)   # float subtraction of near-equal numbers
q_pair = delta * e                                 # use the exact value from here on
check(1e-9 / 100, delta, "10^-9 percent = 1e-11")

# --- Step 2: proton counts --------------------------------------------------------
N_E = M_E / (2 * m_p)
N_M = M_M / (2 * m_p)
electron_mass_share = N_E * m_e / M_E              # fraction of Earth's mass in electrons (model)
check(electron_mass_share, m_e / (2 * m_p), "electron mass share = m_e/(2 m_p)")
N_E_allp = M_E / m_p                               # if all mass were protons (what-if)

# --- Step 3: net charges ----------------------------------------------------------
Q_E = N_E * q_pair
Q_M = N_M * q_pair
QperKg = delta * e / (2 * m_p)                     # C per kg, same for any body in this model
check(Q_E / M_E, QperKg, "Earth charge per kg")
check(Q_M / M_M, QperKg, "Moon charge per kg")
human_Q = 70 * QperKg                              # charge of a 70 kg person in this world

# --- Step 4: electric force -------------------------------------------------------
F_E = k * Q_E * Q_M / d ** 2
# --- Step 5: gravity ----------------------------------------------------------------
F_G = G * M_E * M_M / d ** 2
# Independent route for F_G: the Moon's centripetal need from its sidereal period
T_sid = 27.321661 * 86400
F_orbit = (M_E * M_M / (M_E + M_M)) * (2 * math.pi / T_sid) ** 2 * d   # reduced-mass form
check(round(F_orbit / F_G, 2), 1.0, "F_G agrees with the Moon's orbital period to ~1%", rel=0.02)

# --- Step 6: ratio ----------------------------------------------------------------
ratio = F_E / F_G
ratio_formula = delta ** 2 * k * e ** 2 / (4 * G * m_p ** 2)
check(ratio, ratio_formula, "F_E/F_G equals delta^2 k e^2/(4 G m_p^2)")
# Independent route: per-kilogram charge vs the balancing charge-per-kg sqrt(G/k)
check(ratio, (QperKg / math.sqrt(G / k)) ** 2, "ratio = (Q/M divided by sqrt(G/k))^2")
# Independent route: brute-force sum over 'chunks' (each body split into 1000 equal point lumps at its centre)
check(sum(k * (Q_E / 1000) * Q_M / d ** 2 for _ in range(1000)) / sum(G * (M_E / 1000) * M_M / d ** 2 for _ in range(1000)),
      ratio, "chunked sum gives the same ratio", rel=1e-9)
# Distance and masses cancel
for dd in (d / 2, 2 * d, R_E * 1.5):
    check(k * Q_E * Q_M / dd ** 2 / (G * M_E * M_M / dd ** 2), ratio, f"ratio unchanged at d = {dd}")
check(k * (QperKg * 1.0) * (QperKg * 1.0) / (G * 1.0 * 1.0), ratio, "two 1 kg lumps give the same ratio")
# MIT's rounded constants
mit_with4 = 9.0e9 * (1.6e-19) ** 2 * 1e-22 / (4 * 6.67e-11 * (1.67e-27) ** 2)
mit_no4 = 9.0e9 * (1.6e-19) ** 2 * 1e-22 / (6.67e-11 * (1.67e-27) ** 2)
check(round(mit_with4 / 1e13), 3, "MIT constants with the factor 4: about 3 x 10^13")
check(round(mit_no4 / 1e14), 1, "MIT constants without the 4: about 1 x 10^14 (MIT's printed value)")
check(mit_no4 / mit_with4, 4.0, "the two differ by exactly 4")
# what-ifs
ratio_2delta = ratio_formula * 4
delta_bal = delta / math.sqrt(ratio)                       # change that would make the forces equal
check(delta_bal ** 2 * k * e ** 2 / (4 * G * m_p ** 2), 1.0, "delta_bal makes F_E = F_G")
delta_limit = 1e-21                                        # experimental bound |q_p + q_e|/e < 1e-21 (Particle Data Group)
ratio_limit = delta_limit ** 2 * k * e ** 2 / (4 * G * m_p ** 2)
ratio_allp = delta ** 2 * k * e ** 2 / (G * m_p ** 2)      # if all mass were protons
check(ratio_allp, 4 * ratio, "all-proton bodies: 4x the ratio")

# --- Step 7: Moon's fate --------------------------------------------------------------
F_net = F_E - F_G                                          # outward
a_rel = F_net * (1 / M_M + 1 / M_E)
a_moon_now = F_G / M_M                                     # today's inward acceleration of the Moon
a_moon_new = F_net / M_M
v_orbit = 2 * math.pi * d / T_sid
t_to_tenth_c = 0.1 * c_light / a_rel
# independent check: tiny-time numerical integration of the separation under Coulomb + gravity
def sep_after(T, n=20000):
    r, v = d, 0.0
    dt = T / n
    for _ in range(n):
        f = k * Q_E * Q_M / r ** 2 - G * M_E * M_M / r ** 2
        a = f * (1 / M_M + 1 / M_E)
        v += a * dt; r += v * dt
    return r
T_small = 1e-4
check((sep_after(T_small) - d) / (0.5 * a_rel * T_small ** 2), 1.0, "numeric separation growth = a t^2/2", rel=1e-3)
# what-if: Moon at twice the distance: both forces / 4, ratio unchanged
F_net_2d = F_net / 4
check(k * Q_E * Q_M / (2 * d) ** 2 - G * M_E * M_M / (2 * d) ** 2, F_net_2d, "net force at 2d")
# energy stored in the repulsion vs the Moon's rest energy (shows Newtonian treatment fails)
U_rep = k * Q_E * Q_M / d
moon_rest = M_M * c_light ** 2
U_grav = G * M_E * M_M / d
check(U_rep / U_grav, ratio, "energy ratio equals force ratio (both 1/d)")

# --- Step 8: Earth alone ----------------------------------------------------------------
g = G * M_E / R_E ** 2
E_surf = k * Q_E / R_E ** 2                                 # electric field at Earth's surface, V/m
a_out_surface = E_surf * QperKg - g                          # net outward pull per kg of surface rock
check((a_out_surface + g) / g, ratio, "surface: electric push per kg / g = same ratio")
check(a_out_surface, (ratio - 1) * g, "net outward per kg = (ratio - 1) g")
sigma_rock = 1.0e7                                           # tensile strength of rock, Pa (order of magnitude, our assumption)
rho_crust = 2700.0                                           # kg/m^3
h_hold = sigma_rock / (rho_crust * a_out_surface)
atom_size = 1e-10
E_breakdown_air = 3e6                                        # V/m, dielectric breakdown of air (approx.)
E_fairweather = 100.0                                        # V/m, today's fair-weather field (order)
Moon_surf_a = k * Q_M * QperKg / (1.737e6) ** 2 - G * M_M / (1.737e6) ** 2
g_moon = G * M_M / (1.737e6) ** 2
check((Moon_surf_a + g_moon) / g_moon, ratio, "Moon surface has the same ratio")
h_hold_steel = 5e8 / (7800.0 * a_out_surface)                 # high-strength steel ~500 MPa
h_hold_cnt = 1e11 / (1300.0 * a_out_surface)                  # carbon nanotubes: ~1e11 Pa, ~1300 kg/m^3 (order of magnitude)
E_atom = k * e / 5.29177210903e-11 ** 2                      # field of a proton at the Bohr radius, V/m
check(E_surf, k * QperKg * M_E / R_E ** 2, "surface field from charge per kg")
check(h_hold * rho_crust * a_out_surface, sigma_rock, "h_hold plugged back gives sigma")

W = [
 # Step 1
 [why("Why does 'smaller by 10⁻⁹ %' mean the electron's charge is multiplied by (1 − 10⁻¹¹)?",
      "Because shrinking a quantity by a fraction δ of itself leaves (1 − δ) of it, and here the fraction is δ = 10⁻¹¹.",
      "Shrinking by δ leaves (1 − δ) because we subtract δ × q from q, and q − δq = (1 − δ)q (taking out the common factor q).",
      "The fraction is 10⁻¹¹ because '%' means 'hundredths', so 10⁻⁹ % = 10⁻⁹ ÷ 100 = 10⁻¹¹.",
      "Dividing 10⁻⁹ by 100 = 10² gives 10⁻⁹⁻² = 10⁻¹¹ because dividing powers of ten subtracts their exponents.",
      "Exponents subtract because 10ⁿ is n tens multiplied together, and dividing by 10² cancels two of those tens.",
      root="math"),
  why("Why would every proton–electron pair be left with a charge of +10⁻¹¹ e?",
      f"Because the pair's charges add to +e − (1 − 10⁻¹¹)e = +10⁻¹¹ e, which is {sci(q_pair)} C, instead of to zero.",
      "Their charges simply add because the total charge of any group of particles is the sum of the charges of its members.",
      "Charges add because charge is read off from the field a group makes far away, and the field of a group is the sum of its members' fields.",
      "Fields of separate charges add because the equations of electromagnetism (Maxwell's equations) are linear: two sources together make the sum of what each makes alone.",
      "Linear means the charges and fields appear in the equations only to the first power, so the field of two sources together is exactly the field of one plus the field of the other; in classical electromagnetism separate charges do not alter each other's fields.",
      root="superposition"),
  why("Why do we keep exactly one electron for every proton?",
      "Because the problem changes only the size of the electron's charge and asks what that change alone does, so the number of electrons in each body stays as it is today.",
      "Today bulk matter holds as many electrons as protons to extreme precision, because any surplus charge attracts opposite charges from its surroundings (or repels like ones) until it is neutralised.",
      "That neutralising pull is very effective because electric forces are enormously strong: between an electron and a proton about 10³⁹ times their gravity (exercise 11).",
      "Gravity is so much weaker between them because it grows with the product of the two masses, and an electron (about 10⁻³⁰ kg) and a proton (about 10⁻²⁷ kg) are extremely light, while the electric force depends on their charges, which are not small in the same sense.",
      "Why the particles' masses are so tiny compared with the mass scale set by G (the Planck mass, about 2 × 10⁻⁸ kg, some 10¹⁹ times a proton's) is an open question in physics, sometimes called the hierarchy problem.",
      root="frontier")],
 # Step 2
 [why("Why is about half of Earth's and the Moon's mass made of protons?",
      "Because they are made mostly of oxygen, silicon, magnesium and iron, whose nuclei hold about as many neutrons as protons (oxygen-16: 8 and 8; silicon-28: 14 and 14; iron-56: 26 and 30), and a neutron's mass is almost the same as a proton's (0.14 % more).",
      "Light and medium nuclei hold about equal numbers because a nucleus with many more of one kind has more energy and converts the spare kind by beta decay (a neutron turning into a proton, or the reverse) until it reaches a stable balance.",
      "Too many of one kind costs energy largely because protons and neutrons each obey the Pauli exclusion principle separately: no two identical particles share a state, so extra particles of one kind must go into higher-energy states. (The nuclear force between a proton and a neutron also adds to this preference.)",
      "Identical protons (or identical neutrons) cannot share a state because they are spin-½ particles (fermions), and the spin-statistics theorem says such particles cannot share a state.",
      "The spin-statistics theorem is proved from the basic requirements of relativistic quantum field theory (energy bounded below, and no influence travelling faster than light); it holds as long as those foundations do.",
      root="quantum"),
  why("Why can we ignore the electrons' contribution to the mass?",
      f"Because the electrons make up only about {sig(electron_mass_share * 100, 2)} % of the mass, far less than the few-per-cent uncertainty already in the 'half' share.",
      "They make up so little because there is one electron per proton and each has only 1/1836 of a proton's mass, while protons are about half the mass: ½ × 1/1836 ≈ 0.03 %.",
      "An electron is about 1836 times lighter than a proton because their masses have different origins: the electron is an elementary particle whose mass comes from its interaction with the Higgs field, while about 99 % of the proton's mass is the energy of the quarks and gluons confined inside it (E = mc²).",
      "These origins give very different sizes because the strong force confines the quarks so tightly that their energy is about 938 MeV, while the electron's interaction with the Higgs field is weak and gives it only 0.511 MeV.",
      "Why the electron's Higgs interaction and the strong force have the strengths they have is not predicted by current physics; both are measured (the ratio 1836.15 is measured by comparing how fast the two particles circle in the same magnetic field in Penning traps).",
      root="measurement")],
 # Step 3
 [why(f"Why is such a tiny change per pair a huge charge for Earth, {sci(Q_E)} C?",
      f"Because the tiny leftover is multiplied by an enormous count: Earth holds about {sci(N_E)} protons, so 10⁻¹¹ e from each adds to {sci(N_E * delta)} e, which is {sci(Q_E)} C.",
      f"The count is enormous because each proton is extremely light: half of Earth's mass, {sci(M_E / 2)} kg, divided by {sci(m_p)} kg per proton gives {sci(N_E)}.",
      "That quotient is huge because a proton is a single subatomic particle while the kilogram is a human-scale unit: one kilogram of matter contains about 6 × 10²⁶ nucleons (protons plus neutrons), and Earth has about 6 × 10²⁴ kilograms.",
      "A nucleon is that light in kilogram units because almost all of its mass is the energy of the quarks and gluons confined inside it, about 938 MeV = 1.5 × 10⁻¹⁰ J, and by E = mc² a kilogram corresponds to 9 × 10¹⁶ J, so 1.5 × 10⁻¹⁰ J is only 1.67 × 10⁻²⁷ kg.",
      "How much energy is locked inside a nucleon is set by the strength of the strong force, which is measured, not predicted.",
      root="measurement"),
  why("Why are both bodies positively charged, so that they repel?",
      "Because in every pair the positive charge (+e) is slightly larger in size than the negative one ((1 − 10⁻¹¹)e), so each pair leaves a positive leftover.",
      "Both bodies end up positive because they are built from the same kind of pairs, so their leftovers have the same sign.",
      "Two charges of the same sign push each other apart: Coulomb's force is proportional to the product q₁q₂, and a positive product means repulsion.",
      "The sign rule 'like charges repel, unlike attract' is what every experiment with charged objects finds, and it is built into Maxwell's equations.",
      "Quantum field theory goes one level deeper: forces carried by a spin-1 particle (the photon) make like charges repel; why nature's force carriers are what they are is not explained.",
      root="coulomb")],
 # Step 4
 [why("Why can we treat Earth and the Moon as point charges at their centres?",
      "Because each body's charge is spread through it in proportion to its mass (every kilogram carries the same leftover charge), and both bodies are very nearly spherically layered, so their charge is spherically symmetric too.",
      "A spherically symmetric charge acts, everywhere outside it, exactly like the same charge concentrated at its centre (the shell theorem).",
      "The shell theorem holds because of Gauss's law: the total field crossing a sphere drawn around the body depends only on the charge inside, and by symmetry that field points straight out with the same strength all over the sphere, which is just what a point charge at the centre would give.",
      "Gauss's law holds because field lines begin and end only on charges, so every line from the charge inside crosses the sphere; it is the same statement as the 1/r² law.",
      "Gauss's law is one of Maxwell's equations, confirmed by experiment (the power 2 in 1/r² is measured to better than 1 part in 10¹⁵).",
      root="maxwell"),
  why(f"Why is the push so enormous, {sci(F_E)} N?",
      f"Because both charges are enormous ({sci(Q_E)} C and {sci(Q_M)} C) and Coulomb's constant is large, k = {sci(k)} N·m²/C², so even divided by the distance squared, {sci(d ** 2)} m², the product is huge.",
      f"k is large because the coulomb is a huge amount of charge by everyday standards: two 1 C charges 1 m apart would push with {sci(k)} N, while a rubbed balloon typically carries less than a microcoulomb.",
      "The coulomb is so big because it was defined for currents (one ampere for one second), and everyday currents move vast numbers of electrons: 1 C is about 6.24 × 10¹⁸ of them.",
      "Moving that many electrons is easy in a wire because the wire stays neutral: as many electrons flow in as out, so no net charge builds up to push back.",
      f"Stored as a net charge, a coulomb is overwhelming: the field 1 m from it would be {sci(k)} V/m, thousands of times what tears air apart into sparks (about {sci(E_breakdown_air, 1)} V/m).",
      root="coulomb")],
 # Step 5
 [why(f"Why do we use {sig(d / 1e3, 4)} km for the distance?",
      f"Because, by the shell theorem, the gravitational and electric forces between spherical bodies depend on the distance between their centres, and the standard mean Earth–Moon centre distance (the size of the orbit, its semi-major axis) is {sig(d / 1e3, 4)} km.",
      "That distance is measured by lunar laser ranging: short laser pulses are bounced off reflectors left on the Moon by Apollo astronauts and Soviet rovers, and the distance is c × (round-trip time) ÷ 2.",
      "We halve c × time because the light travels there and back, and it travels at the fixed speed c the whole way.",
      "Light's speed is the same for every observer and in every direction; since 1983 the metre has been defined from it, so c = 299 792 458 m/s exactly.",
      "That light speed is the same for everyone is a measured fact (Michelson–Morley and many later tests), which Einstein's relativity takes as a starting point.",
      root="measurement"),
  why("Why is the gravitational force an attraction, which the electric push must fight?",
      "Because gravity acts on mass, and every mass ever measured is positive, so Newton's law always gives a pull.",
      "Every mass is positive in the sense that every body ever weighed is pulled down, and no body that falls up has ever been found.",
      "Even antimatter falls down: the ALPHA-g experiment at CERN (2023) found antihydrogen falling toward Earth at a rate consistent with ordinary matter, within its roughly 25 % uncertainty.",
      "So no 'negative' gravitational mass, which could cancel the positive kind as negative charge cancels positive, has ever been found.",
      "Why mass has only one sign has no accepted deeper explanation within Newton's theory; general relativity builds it in through the positive energy of ordinary matter.",
      root="measurement")],
 # Step 6
 [why("Why do the masses and the distance cancel out of the ratio?",
      "Because both forces contain the same 1/d², and both contain M_E × M_M: gravity directly, and the electric push because each body's charge is a fixed number of coulombs per kilogram times its mass.",
      f"Each charge is a fixed multiple of its mass because charge = 10⁻¹¹ e × (number of protons) and the number of protons is M ÷ (2mₚ) for both bodies, giving {sci(QperKg)} C per kilogram.",
      "The same rule M ÷ (2mₚ) fits both because both bodies are made of nuclei with about as many neutrons as protons (step 2).",
      "So when we divide one force by the other, d² and M_E M_M sit on both top and bottom, and anything divided by itself is 1.",
      "Any nonzero quantity divided by itself is 1 because division asks how many times one quantity fits into another, and a quantity fits into itself exactly once.",
      root="math"),
  why("Why does the ratio depend on the square of the change, (10⁻¹¹)²?",
      "Because each body's charge is proportional to the change δ, and the electric force is proportional to the product of the two charges, so it goes as δ × δ = δ².",
      "The force is proportional to the product of the charges because doubling either charge alone doubles the force.",
      "Doubling either one doubles the force because one charge sets the strength of the field, and the other sets how strongly it responds to that field (force = charge × field).",
      "The field is proportional to its source charge because twice the charge is two copies of the same field, which add (superposition).",
      "Fields add because Maxwell's equations are linear.",
      root="superposition"),
  why(f"Why do we say MIT's printed 'about 1 × 10¹⁴' is a slip, when its own formula gives {sci(ratio, 2)}?",
      f"Because evaluating MIT's formula, 10⁻²²ke²/(4Gmₚ²), even with rounded constants (k = 9 × 10⁹, e = 1.6 × 10⁻¹⁹, G = 6.67 × 10⁻¹¹, mₚ = 1.67 × 10⁻²⁷) gives {sci(mit_with4, 2)}, while 1 × 10¹⁴ matches the value without the 4, {sci(mit_no4, 2)}.",
      "The 4 does belong in the formula because each body's proton count carries a factor ½, and the force multiplies the two counts: ½ × ½ = ¼.",
      "Each count carries a ½ because only about half of each body's mass is protons (step 2); MIT writes this factor itself, N ≈ (M/mₚ)/2.",
      "The force multiplies the two counts because Coulomb's force is proportional to the product of the two charges, and each body's charge is proportional to its count.",
      "The force is proportional to the product of the charges because doubling either charge doubles the force: twice the charge is two copies of the same field, and fields add.",
      root="superposition")],
 # Step 7
 [why("Why can't the Moon stay in orbit?",
      "Because an orbit needs a net force on the Moon pointing toward Earth, to keep bending its path around Earth, and here the net force points away.",
      "A curved path around Earth needs an inward net force because, with no net force, the Moon would keep its velocity and move in a straight line (Newton's first law); bending toward Earth is an acceleration toward Earth.",
      "An acceleration toward Earth needs a net force toward Earth because acceleration = net force ÷ mass, and points the same way as the net force.",
      f"Here the net force points away because the outward electric push is {sci(ratio, 2)} times the inward gravitational pull, so their sum, {sci(F_net)} N, points outward.",
      f"The push is that much larger because each body carries {sci(QperKg)} C per kilogram, about {sci(QperKg / math.sqrt(G / k), 2)} times the {sci(math.sqrt(G / k), 2)} C/kg at which electric repulsion would just balance gravity, and the force ratio is the square of that factor.",
      "Charge per kilogram compares this way because Coulomb's force is k·q₁q₂/d² and Newton's is G·m₁m₂/d²: they have the same form, so their ratio is k(q₁/m₁)(q₂/m₂)/G, which equals 1 when each body carries √(G/k) coulombs per kilogram.",
      root="coulomb"),
  why(f"Why does the gap between them start to grow at {sci(a_rel)} m/s²?",
      "Because the outward net force pushes the Moon away from Earth and, equally hard, pushes Earth away from the Moon, and the gap grows at the sum of their two accelerations.",
      "The gap grows at the sum because the two move in opposite directions along the line between them, so each one's motion adds to the separation.",
      f"Earth is pushed equally hard because forces come in equal and opposite pairs (Newton's third law); being {sig(M_E / M_M, 3)} times heavier, it gets {sig(M_E / M_M, 3)} times less acceleration.",
      f"Each acceleration is force ÷ mass, so the Moon gets {sci(a_moon_new)} m/s², about {sci(a_moon_new / a_moon_now, 2)} times the {sci(a_moon_now, 2)} m/s² that gravity gives it today.",
      "Force ÷ mass gives the acceleration because of Newton's second law.",
      root="newton2")],
 # Step 8
 [why(f"Why is the outward electric push on surface rock {sci(ratio, 2)} times its weight, the same ratio as for the Moon?",
      "Because both forces on a piece of surface rock come from the whole Earth acting as if concentrated at its centre (shell theorem), so the ratio has the same form as for the Moon: k·Q_E·q ÷ (G·M_E·m), with the rock's charge q and mass m in place of the Moon's.",
      "That ratio equals k(Q_E/M_E)(q/m) ÷ G, so it depends only on the charge per kilogram of Earth and of the rock.",
      f"Earth and the rock have the same charge per kilogram, {sci(QperKg)} C/kg, because the charge per kilogram depends only on the change δ and the proton share, not on how big the lump is.",
      "The charge per kilogram is the same for every lump because it equals the leftover per pair, 10⁻¹¹ e, divided by the mass that comes with each pair, about two nucleon masses (2mₚ).",
      "Each pair comes with about two nucleon masses because, in our model, every proton is accompanied on average by one neutron of almost the same mass (step 2); real rock deviates from this by only a few per cent.",
      root="model"),
  why("Why couldn't the rock's strength hold the surface on?",
      f"Because a layer of rock of thickness h is pulled outward with force ρ·h·a per square metre, and the rock beneath can hold it with at most its tensile strength σ; even taking σ ≈ {sci(sigma_rock, 1)} Pa, the thickest layer it could hold is h = σ ÷ (ρa) ≈ {sci(h_hold, 1)} m, smaller than an atom.",
      "The outward force per square metre is ρha because the layer's mass per square metre is density × thickness, and force = mass × acceleration (here the net outward force per kilogram).",
      "Rock can resist with at most its tensile strength because pulling harder than that breaks the atomic bonds at the tips of the tiny cracks always present in rock, where the stress piles up, so the cracks grow and run through it (this is why rock breaks far below the strength of a flawless crystal).",
      "Bonds break beyond a certain stretch because each bond is an electric attraction between atoms that grows as they are pulled apart only up to a maximum, then weakens.",
      "Those bonds are electromagnetic forces between electrons and nuclei, shaped by quantum mechanics.",
      root="contact-em")],
]
_W = iter(W)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)


steps = [
 step_w("The thought experiment: a slightly weaker electron",
  f"In nature an electron's charge is [[exactly −e|given]], the same size as a proton's +e, so an atom with equal numbers of each is neutral. MIT asks: what if the electron's charge were smaller in size by [[10⁻⁹ %|given]], a factor [[(1 − 10⁻¹¹)|given]], while the proton's stayed e? Then every proton–electron pair would be left with a charge of [[+10⁻¹¹ e|unknown]] = {sci(q_pair)} C. We keep exactly one electron per proton, as in matter today.",
  r"q_\text{pair} = (+e) + \bigl(-(1-\given{10^{-11}})\,e\bigr) = \unknown{+10^{-11}\,e} = " + tex(q_pair) + r"\ \text{C}",
  what_if=[("If the change were 10⁻⁹ (not 10⁻⁹ %)",
            f"each pair would carry +10⁻⁹ e = {sci(1e-9 * e)} C: 100 times more, because the percent sign hides a factor of 100."),
           ("If the electron's charge were instead slightly larger than the proton's",
            f"each pair would carry −10⁻¹¹ e = −{sci(q_pair)} C. Both bodies would be negative, and they would still repel, just as strongly."),
           ("If we let each body collect one extra electron per 10¹¹ protons",
            "the leftover charge would be cancelled and the bodies would be neutral again; there would be no electric push at all. MIT's problem rules this out by keeping today's particle numbers.")],
  measure=["Gas-efflux test: let a large, known amount of gas flow out of an insulated metal container while an electrometer connected to it reads the container's net charge. Real experiments see no change, showing the proton and electron charges are equal in size to better than about 1 part in 10¹⁹; other methods (e.g. looking for sound waves driven by an alternating field in a gas) push the limit to about 1 part in 10²¹.",
           "Molecular-beam test: send a beam of neutral atoms between two plates at high voltage. A detector downstream records where the beam lands; any net charge per atom would deflect it. None is seen.",
           "The value of e itself: Millikan's oil-drop method. Adjust the voltage until a charged drop hovers between two plates; its charge is (weight × plate gap) ÷ voltage, always a whole multiple of e."],
  note="This is a hypothetical world. In our world the charges are equal in size to extraordinary precision; within the Standard Model this equality is tied to the mathematical consistency of the theory (anomaly cancellation), and grand unified theories would explain it more directly, but those theories are unconfirmed. Like MIT, we also assume each body keeps today's numbers of protons and electrons; in such a world matter would tend to gather spare electrons and cancel its charge, if any were available."),

 step_w("Count the protons in Earth and the Moon",
  f"Each body is mostly rock and metal, made of nuclei with about as many neutrons as protons. So about [[half the mass is protons]], and the electrons add only {sig(electron_mass_share * 100, 2)} %. Dividing half the mass by the proton mass gives the counts: Earth has [[N_E = {sci(N_E)}|unknown]] protons and the Moon [[N_M = {sci(N_M)}|unknown]].",
  r"N = \frac{M}{2\,\given{m_p}} \;\Rightarrow\; \unknown{N_E} = \frac{" + tex(M_E, 4) + r"}{2(" + tex(m_p, 4) + r")} = " + tex(N_E) + r", \quad \unknown{N_M} = " + tex(N_M),
  what_if=[("If all of each body's mass were protons (like a ball of hydrogen)",
            f"Earth would hold twice as many, {sci(N_E_allp)}, and every charge in the following steps would double."),
           ("If we forgot the factor ½",
            "every later force ratio would come out 4 times too large, because the ½ appears once in each body's count and the force multiplies the two counts."),
           ("For a 70 kg person",
            f"the same rule gives {sci(70 / (2 * m_p))} protons.")],
  measure=["Earth's mass: measure g with a pendulum (time 20 swings with a stopwatch; g = 4π²L/T²), know Earth's radius, and take G from a Cavendish torsion balance: M = gR²/G.",
           "The Moon's mass: track spacecraft orbiting the Moon by radio Doppler (receivers read the frequency shift of their signal, i.e. their speed along the line of sight); the orbit's size and period give M_Moon through Kepler's third law.",
           "The proton share: a mass spectrometer reads the mass-to-charge ratio of ions from rock samples, giving which isotopes are present; each isotope's protons and neutrons are then known. (The composition of Earth's deep interior is inferred from meteorites and seismic data, not sampled directly.)"],
  note="Earth's real proton share is a little below one half (iron, with 26 protons in 56 nucleons, is about a third of Earth's mass). MIT uses one half; the answer is good to roughly 10 %."),

 step_w("Each body's leftover charge",
  f"Each pair leaves +10⁻¹¹ e, so a body with N pairs carries [[Q = 10⁻¹¹ · e · N|law]]. Earth: [[Q_E = {sci(Q_E)} C|unknown]]. Moon: [[Q_M = {sci(Q_M)} C|unknown]]. Both are [[positive|warn]], so the two bodies repel. Every kilogram of this matter carries the same {sci(QperKg)} C.",
  r"\unknown{Q_E} = 10^{-11}\,e\,N_E = " + tex(Q_E) + r"\ \text{C}, \qquad \unknown{Q_M} = " + tex(Q_M) + r"\ \text{C}",
  what_if=[(f"If the change were 10⁻¹⁰ instead of 10⁻¹¹",
            f"each charge would be 10 times larger: Earth would carry {sci(10 * Q_E)} C."),
           ("For a 70 kg person in this world",
            f"the charge would be {sci(human_Q)} C, more than ten thousand times the charge on a rubbed balloon (typically less than 10⁻⁶ C)."),
           ("Compared with today's Earth",
            f"the fair-weather field (about {sig(E_fairweather)} V/m) implies Earth's surface carries roughly {sci(E_fairweather * R_E ** 2 / k, 1)} C today (negative), {sci(Q_E / (E_fairweather * R_E ** 2 / k), 1)} times less.")],
  measure=["A Faraday cup (a metal can on an insulating stand) connected to an electrometer: drop a sample in and the meter reads the sample's net charge.",
           "A coulombmeter reads the net charge of an object touched to its input, down to about a nanocoulomb.",
           "For a whole planet: an electric field mill reads the field at the ground, and Gauss's law gives the charge: Q ≈ E·R²/k."],
  note="We assume the charge sits where the matter is, every kilogram equally charged. A real conductor's charge would move to its surface, but that does not change the force from outside a sphere."),

 step_w("The electric push between Earth and the Moon",
  f"[[Coulomb's law|law]] gives the push: k·Q_E·Q_M/d², with d = {sig(d / 1e3, 4)} km between the centres. Because each body's charge is spread through it as evenly as its mass, it acts as if it were concentrated at the centre. The push is [[F_E = {sci(F_E)} N|unknown]], away from each other.",
  r"\law{F_E = \frac{k\,Q_E Q_M}{d^2}} = \frac{(" + tex(k, 4) + r")(" + tex(Q_E) + r")(" + tex(Q_M) + r")}{(" + tex(d, 4) + r")^2} = \unknown{" + tex(F_E) + r"\ \text{N}}",
  what_if=[("If the Moon were twice as far away",
            f"the push would fall to a quarter, {sci(k * Q_E * Q_M / (2 * d) ** 2)} N, because of the d² in the bottom."),
           ("If the change were doubled to 2 × 10⁻¹¹",
            f"both charges would double and the push would grow 4 times, to {sci(4 * F_E)} N."),
           ("If only Earth were charged and the Moon neutral",
            "the Coulomb push between net charges would vanish, since it needs charge on both bodies. (Earth's huge field would still polarise the Moon's rock and pull on it, a different effect we do not compute here.)")],
  measure=["A Coulomb torsion balance: two small charged spheres, one on a rod hanging from a thin fibre. You read the rod's twist angle; force = (torsion constant × angle) ÷ arm length.",
           "A digital balance with a charged sphere on the pan and another fixed above it: the reading changes by F/g, so the change in kilograms × 9.8 gives the force in newtons.",
           "For the bodies themselves: the force would show up in the Moon's motion, tracked by lunar laser ranging (the timer reads round-trip times of light pulses, giving distance to about a centimetre or better)."],
  note="Treating each body as a point at its centre is exact for spherically layered bodies (shell theorem); Earth's slight flattening changes the force by far less than the 10 % model uncertainty."),

 step_w("The gravitational pull between them",
  f"[[Newton's law of gravitation|law]] has the same shape with masses in place of charges: G·M_E·M_M/d². It gives [[F_G = {sci(F_G)} N|unknown]], an attraction. This is the pull that holds the Moon in orbit today. A check: the Moon's 27.3-day orbit needs an inward force of {sci(F_orbit)} N, which matches.",
  r"\law{F_G = \frac{G\,M_E M_M}{d^2}} = \frac{(" + tex(G, 4) + r")(" + tex(M_E, 4) + r")(" + tex(M_M, 4) + r")}{(" + tex(d, 4) + r")^2} = \unknown{" + tex(F_G) + r"\ \text{N}}",
  what_if=[("If the Moon were twice as far away",
            f"gravity would also fall to a quarter, {sci(F_G / 4)} N: exactly the same factor as the electric push."),
           ("If the Moon had twice its mass",
            f"gravity would double to {sci(2 * F_G)} N, and so would the electric push (twice the mass carries twice the charge)."),
           ("Compared with the electric push of step 4",
            f"gravity is {sci(F_E / F_G, 2)} times weaker: it is a rounding error.")],
  measure=["A Cavendish torsion balance gives G: a laser bounced off a mirror on the fibre moves a spot on the wall when big lead balls are brought close; the spot's shift gives the twist, and from it the tiny attraction.",
           "Lunar laser ranging gives d: a timer reads the round trip of laser pulses to the Moon's reflectors, and d = c × time ÷ 2.",
           "From the orbit: the Moon's period (27.3 days, from timing its position against the stars) and d give the needed inward force, μ·(2π/T)²·d, a check on G·M_E·M_M/d²; here μ = M_E·M_M/(M_E + M_M) is the Moon's mass reduced by about 1 % to allow for Earth's own wobble about their common centre."],
  note=f"The Earth–Moon distance varies between about 363 000 and 406 000 km over each orbit; we use the average. The ratio in the next step does not depend on d at all."),

 step_w("Part (a): divide, and almost everything cancels",
  f"Dividing the push by the pull, d² cancels and so do both masses, since each charge is proportional to its body's mass. What remains is [[F_E/F_G = 10⁻²²·ke²/(4G·mₚ²)|law]] = [[{sci(ratio, 2)}|unknown]]: the repulsion would be about thirty trillion times stronger than gravity. MIT's solution sets up the same formula but prints [[about 1 × 10¹⁴|warn]]; that number matches the formula with the factor 4 left out. Keeping the 4, even rounded constants give {sci(mit_with4, 2)}. Either way the repulsion wins by more than 13 powers of ten, so part (b) is unaffected.",
  r"\frac{F_E}{F_G} = \frac{k\,(10^{-11}e)^2\,\frac{M_E}{2m_p}\frac{M_M}{2m_p}}{G\,M_E M_M} = \hl{\frac{10^{-22}\,k\,e^2}{4\,G\,m_p^2}} = \unknown{" + tex(ratio) + r"}",
  what_if=[("If the change were twice as large (2 × 10⁻¹¹)",
            f"the ratio would grow 4 times, to {sci(ratio_2delta, 2)}, because it goes as the change squared."),
           ("How small would the change have to be for the two forces to balance?",
            f"Since the ratio goes as δ², δ would have to be 10⁻¹¹ ÷ √({sci(ratio, 2)}) = {sci(delta_bal, 2)}."),
           ("At the experimental limit on any real charge difference (|q_p + q_e| below about 10⁻²¹ e)",
            f"the ratio would be at most about {sci(ratio_limit, 1)}: far too small to notice in the Moon's orbit.")],
  measure=["You cannot measure this ratio in our world, because the change is imaginary. What you can measure is each ingredient: e (Millikan), G (Cavendish), mₚ (Penning trap: mass = eB ÷ (2π × circling frequency)), k = 1/(4πε₀) (from the fine-structure constant α, measured to parts in 10¹⁰ via the electron's magnetic moment or atom-recoil experiments: k = αħc/e²).",
           "A table-top analogue: hang two equal light charged spheres from threads and read the angle between the threads with a protractor; the repulsion that spreads them is easy to see, while their mutual gravity is far too small to detect.",
           "Compare the two kinds of force with torsion balances: a Coulomb balance reads a clear twist from charged spheres carrying only nanocoulombs, while a Cavendish balance needs kilogram lead balls, a laser spot and a quiet room to read the twist from gravity."],
  note="The ratio is the same for any two lumps of this matter at any distance. The 'half protons' model makes it uncertain by roughly 10 %, which does not matter for an answer that wins by 13 powers of ten."),

 step_w("Part (b): could the Moon stay in orbit?",
  f"No. An orbit needs a net pull [[toward Earth|law]] to keep bending the Moon's path. Here the net force, [[{sci(F_net)} N|unknown]], points [[away|warn]]. The gap between the bodies would start to grow at [[{sci(a_rel)} m/s²|unknown]], about {sci(a_rel / a_moon_now, 1)} times the acceleration gravity gives the Moon today. The Earth–Moon system would [[fly apart|unknown]].",
  r"F_\text{net} = F_E - F_G = " + tex(F_net) + r"\ \text{N (outward)}, \quad \unknown{a_\text{gap}} = F_\text{net}\Bigl(\frac{1}{M_M}+\frac{1}{M_E}\Bigr) = " + tex(a_rel) + r"\ \text{m/s}^2",
  what_if=[("If the Moon were moving much faster in its orbit",
            f"it would still fly off: at any speed (today {sig(v_orbit)} m/s) an orbit needs an inward net force, and here there is none."),
           ("If the Moon were twice as far away",
            f"the net outward force would drop to a quarter, {sci(F_net_2d)} N, but it would still point outward: distance cannot rescue the orbit."),
           ("How long could Newton's laws describe the escape?",
            f"At {sci(a_rel, 2)} m/s² the gap would grow at a tenth of the speed of light after only {sci(t_to_tenth_c, 1)} s; the stored electric energy, {sci(U_rep, 1)} J, is {sci(U_rep / moon_rest, 1)} times the Moon's rest energy Mc². Relativity would be needed for the details; the conclusion, no orbit, does not change.")],
  measure=["Lunar laser ranging would show the distance growing instead of staying near 384 400 km: the timer reads ever-longer round-trip times.",
           "Radio tracking of the Moon's motion: the Doppler shift of a signal reflected from it gives its speed along the line of sight, which would grow without limit.",
           "A telescope camera reads the Moon's angular diameter; distance = Moon's diameter ÷ angle (in radians), so a steadily shrinking image would show the Moon receding."],
  note="We used the forces at today's distance; as the gap grows both forces shrink as 1/d², but the outward one always stays 3 × 10¹³ times bigger."),

 step_w("Even the Earth alone would come apart",
  f"The same cancellation applies to any two lumps: Earth pushes every kilogram of its own surface rock outward with [[{sci(ratio, 2)} times|warn]] its weight. The net outward pull is [[{sci(a_out_surface, 2)} N per kg|unknown]]. Rock can withstand pulling of only about {sci(sigma_rock, 1)} Pa, enough to hold a layer just [[{sci(h_hold, 1)} m|unknown]] thick, less than an atom. So neither body could hold together, let alone orbit: MIT's 'not stable' is an understatement.",
  r"\frac{F_E}{F_G}\Big|_\text{surface} = \frac{k\,Q_E\,(Q/M)}{G\,M_E} = " + tex(ratio) + r", \qquad h_\text{max} = \frac{\sigma}{\rho\,a} \approx \unknown{" + tex(h_hold, 1) + r"\ \text{m}}",
  what_if=[("If the crust were high-strength steel (about 5 × 10⁸ Pa) instead of rock",
            f"it could hold a layer only {sci(h_hold_steel, 1)} m thick: about the size of a single atom."),
           ("On the Moon's surface",
            f"its own charge pushes its surface rock outward by the same ratio, {sci(ratio, 2)} times its weight there: an electric push of {sci(Moon_surf_a + g_moon, 2)} m/s² outward against {sig(g_moon, 2)} m/s² of gravity."),
           ("If the change were small enough to balance gravity (δ ≈ {0})".format(sci(delta_bal, 2)),
            "in this model every lump of matter would weigh nothing: the electric push would cancel gravity between any two lumps, so nothing would pull matter together into planets.")],
  measure=["A lab version of the comparison: hang a small charged sphere from a spring scale (or set it on a digital balance) above a charged plate. The scale reads the force needed to hold the sphere still; the change in reading when the plate is charged is the electric force, which you compare with the sphere's weight, the reading with the plate uncharged.",
           "A tensile-test machine pulls a rock core until it breaks, and its load cell reads the peak force; force ÷ cross-section is the tensile strength σ (roughly 10⁶–10⁷ Pa for rock).",
           f"Today an electric field mill at the ground reads about 100 V/m in fair weather. In the imagined world Gauss's law gives {sci(E_surf, 2)} V/m at the surface, about {sci(E_surf / E_atom, 1)} times the field a proton exerts on the electron in a hydrogen atom, so no instrument (or atom) could survive to read it. This field times the charge per kilogram is the outward push per kilogram."],
  note=f"The tensile strength {sci(sigma_rock, 1)} Pa and crust density {sig(rho_crust)} kg/m³ are our round values. Stronger materials raise h, but even carbon nanotubes (about 10¹¹ Pa, 1300 kg/m³) could hold only about {sci(h_hold_cnt, 1)} m, while Earth's crust is tens of kilometres thick. In such a world, matter would probably capture extra electrons to cancel its charge, if they were available; MIT's problem keeps particle numbers fixed."),
]

exercise(
 "14-weaker-electron-earth-moon", 14, "If the electron's charge were a little smaller", "Coulomb's law, neutrality and gravity",
 "8.02X Spring 2005, Problem Set 1, Problem 2",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/640bb7647f2a69ce330278b2ce565a76_802x_05_pset1.pdf",
 "Imagine the electron's charge were smaller in size than the proton's by one part in a hundred billion (10⁻⁹ %), with everything else unchanged. Earth and the Moon would then each carry a net charge. (a) How many times stronger would their electric force on each other be than their gravitational force? (b) Could they still orbit each other?",
 [("δ", "fractional reduction of the electron's charge (10⁻⁹ %)", "10⁻¹¹"),
  ("e", "elementary charge", f"{sci(e, 4)} C"),
  ("mₚ", "proton mass", f"{sci(m_p, 4)} kg"),
  ("M_E", "Earth mass", f"{sci(M_E, 4)} kg"),
  ("M_M", "Moon mass", f"{sci(M_M, 4)} kg"),
  ("d", "mean Earth–Moon centre distance", f"{sci(d, 4)} m"),
  ("k, G", "Coulomb and gravitational constants", f"{sci(k, 4)} N·m²/C², {sci(G, 4)} N·m²/kg²"),
  ("σ, ρ", "tensile strength and density of crustal rock (step 8)", f"{sci(sigma_rock, 1)} Pa, {sig(rho_crust)} kg/m³ (our example)")],
 steps,
 r"\frac{F_E}{F_G}=\frac{10^{-22}\,k\,e^2}{4\,G\,m_p^2}\approx" + tex(ratio, 2) + r"\ \Rightarrow\ \text{no stable orbit}",
 f"MIT's official solution uses the same model (half of each body's mass is protons, so N ≈ M/(2mₚ)) and the same formula, 10⁻²²·ke²/(4G·mₚ²), and concludes the system would be unstable, as we do. Its printed value, about 1 × 10¹⁴, does not follow from that formula: it matches the formula with the factor 4 left out ({sci(mit_no4, 2)} with rounded constants), while including the 4 the same rounded constants give {sci(mit_with4, 2)}, which agrees with our {sci(ratio, 2)}. So the printed number is too large by a factor of about 3 to 4, an arithmetic slip that does not affect part (b). The net-force, acceleration and Earth-surface steps are our additions.",
 course="8.02", verified="official",
)
