import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 1, Problem 5 (assigned from the textbook as Y&F 21.25).
# An alpha particle moving right at v0 enters a uniform electric field; a time t later it is
# moving left with the same speed. MIT's solution: a = -2 v0 / t, E = -2 m v0 / (q t) with q = 2e,
# |E| ~ 23.5 N/C, pointing opposite to the initial velocity (to the left).
# Steps 6-7 (turnaround time, depth, energy / stopping voltage) are ours.
# ---------------------------------------------------------------------------
m = 6.64e-27        # kg, alpha mass (value used in the textbook problem and MIT's solution)
e = 1.602e-19       # C, elementary charge (MIT's value)
v0 = 1.50e3         # m/s, initial speed (to the right)
t = 2.65e-6         # s, time from entering to moving left at the same speed
g = 9.8             # m/s^2
k = 8.9875517923e9  # N m^2/C^2 (only for the proton-proton force comparison)
G = 6.67430e-11     # N m^2/kg^2
mp = 1.67262192369e-27  # kg, proton mass
me = 9.1093837015e-31   # kg, electron mass
kB = 1.380649e-23   # J/K (exact in SI)
c_light = 299792458.0
h = 6.62607015e-34  # J s (exact in SI)


def sci(x, n=3):
    """Plain-text scientific notation, e.g. 8.93 × 10⁻³⁰."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    sign = "\u2212" if man < 0 else ""
    return f"{sign}{abs(man):.{n - 1}f} × 10{sup}"


def tex(x, n=3):
    """KaTeX scientific notation."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    return f"{man:.{n - 1}f}\\times10^{{{ex}}}"


# Step 1: charge
q = 2 * e

# Step 3: velocity change and acceleration (x positive to the right)
dv = -v0 - v0
a = dv / t
check(a, -2 * v0 / t, "a = -2 v0 / t")

# Step 4: force and field
F = m * a                     # negative: points left
E = F / q                     # negative: points left
E_mag = abs(E)
check(E, -2 * m * v0 / (q * t), "E = -2 m v0 / (q t)")
check(round(E_mag, 1), 23.5, "matches MIT's 23.5 N/C")
# independent route: impulse. Force x time = change of momentum
check(F * t, m * dv, "impulse F t = m (v_final - v_initial)")

# Step 2: gravity is negligible
W = m * g
ratio_W = W / abs(F)
sag = 0.5 * g * t ** 2
pp_ratio = k * e ** 2 / (G * mp ** 2)   # electric / gravitational force between two protons
check(sag, 0.5 * g * t * t, "gravity sag over the trip")
a_el = e * E_mag / me                   # electron's acceleration in the same field
check(a_el / abs(a), (e / me) / (q / m), "electron vs alpha acceleration ratio = ratio of q/m")
E_weak = E_mag / 10
ratio_W_weak = W / (q * E_weak)
check(ratio_W_weak, 10 * ratio_W, "10x weaker field -> gravity 10x more important")

# Step 6: inside the field (numerical simulation, independent of the formulas)
t_stop = -v0 / a
d = v0 ** 2 / (2 * abs(a))
check(t_stop, t / 2, "stops at t/2")
check(d, v0 * t / 4, "depth = v0 t / 4")
N = 200000
dt = t / N
x_s, v_s, x_min = 0.0, v0, 0.0     # x measured from the entry plane, positive to the right (into the field)
x_max = 0.0
for i in range(N):
    acc = q * E / m                 # constant (uniform field)
    x_s += v_s * dt + 0.5 * acc * dt * dt
    v_s += acc * dt
    x_max = max(x_max, x_s)
check(round(v_s, 6), round(-v0, 6), "simulation: velocity after t is -v0")
check(x_s + 1.0, 1.0, "simulation: back at the entry plane after t", rel=1e-9)
check(x_max, d, "simulation: deepest point = v0^2/(2|a|)", rel=1e-8)
# what-if: shallow field region 0.5 mm deep -> punches through
d_short = 0.5e-3
v_through = math.sqrt(v0 ** 2 - 2 * abs(a) * d_short)
check(v_through ** 2, v0 ** 2 - 2 * abs(a) * d_short, "speed leaving a 0.5 mm field")
d_2v = (2 * v0) ** 2 / (2 * abs(a))
check(d_2v, 4 * d, "double speed, same field: depth x4")

# Step 7: energy
KE = 0.5 * m * v0 ** 2
check(q * E_mag * d, KE, "work by field over depth = starting kinetic energy")
V_stop = KE / q
check(V_stop, E_mag * d, "stopping voltage = E d")
KE_eV = KE / e
v_rms_He = math.sqrt(3 * kB * 300 / m)    # rms speed of helium at 300 K (alpha mass; 2 electrons add 0.03%)
V_stop_2v = 4 * V_stop
check(V_stop_2v, 0.5 * m * (2 * v0) ** 2 / q, "double speed -> 4x stopping voltage")

# extras for the measurement lines
plate_gap = 0.01
V_plates = E_mag * plate_gap
tof_L = 0.10
tof = tof_L / v0
beta = v0 / c_light
lam_dB = h / (m * v0)
E_proton = 2 * mp * v0 / (e * t)
check(E_proton / E_mag, (mp / e) / (m / q), "proton field scales with m/q")
E_electron = 2 * me * v0 / (e * t)
E_2v = 2 * E_mag
E_backhalf = m * (v0 + v0 / 2) / (q * t)
a_backhalf = -(v0 + v0 / 2) / t
check(abs(a_backhalf) * m / q, E_backhalf, "half-speed return field")
x_backhalf = v0 * t + 0.5 * a_backhalf * t ** 2
check(x_backhalf, v0 * t / 4, "half-speed case: position after t")
a_2t = a / 2
v_wrong_dir = v0 + abs(a) * t      # if E pointed right
check(v_wrong_dir, 3 * v0, "field pointing right: speed triples")
# review additions
check(ratio_W < 1e-8, True, "gravity changes E by less than 1 part in 10^8")
m_per_q = m / q
a_over_g = abs(a) / g
check(a_over_g, 1 / ratio_W, "electric acceleration / g = 1 / (weight / electric force)")
t_proton = 2 * v0 * mp / (e * E_mag)          # same field, proton turned around
check(t_proton, t * (mp / e) / (m / q), "proton turnaround time scales with m/q")
E_2E = 2 * E_mag                                # doubled field: half depth, half time
d_2E = v0 ** 2 / (2 * q * E_2E / m)
check(d_2E, d / 2, "doubled field halves the depth")
L_defl = 3e-3                                   # sideways-deflection measurement: 3 mm of field
y_defl = 0.5 * (q * E_mag / m) * (L_defl / v0) ** 2
check(y_defl, q * E_mag * L_defl ** 2 / (2 * m * v0 ** 2), "sideways deflection")
E_mag_from_y = 2 * m * v0 ** 2 * y_defl / (q * L_defl ** 2)
check(E_mag_from_y, E_mag, "field recovered from deflection")
KE_decay_eV = 5e6                               # a typical decay alpha, about 5 MeV
decay_ratio = KE_decay_eV / KE_eV
KE_rel_err = 0.75 * beta ** 2                   # (gamma-1)mc^2 / (1/2 m v^2) - 1 ~ 3/4 beta^2
gamma_m1 = math.expm1(-0.5 * math.log1p(-beta ** 2))   # gamma - 1 without round-off
check(KE_rel_err, gamma_m1 * c_light ** 2 / (0.5 * v0 ** 2) - 1, "KE relativistic correction", rel=1e-3)

s = lambda x, n=3: sig(x, n)

W_ = [
 # Step 1
 [why(f"Why is the alpha particle's charge exactly +2e = {sci(q, 4)} C?",
      "Because an alpha particle is a bare helium-4 nucleus: 2 protons and 2 neutrons, with no electrons (that is how it leaves a decaying nucleus, and the problem treats it that way).",
      f"Each proton carries +e = {sci(e, 4)} C and each neutron carries zero, so the parts carry 2 × e + 2 × 0 = 2e.",
      "The nucleus carries exactly the sum of its parts' charges, because building it from them (or breaking it apart) cannot create or destroy charge.",
      "Binding cannot create or destroy charge because no reaction ever measured, nuclear ones included, changes the total charge: in the alpha decay of uranium-238 (charge 92e), for example, the thorium-234 left behind (90e) plus the alpha (2e) add back up to exactly 92e.",
      "That every reaction balances in this way is the law of conservation of electric charge, which has never been seen to fail.",
      root="charge-conservation"),
  why("Why point +x the way the alpha first moves?",
      f"Because then the starting velocity is +{s(v0)} m/s and the final one is {s(-v0)} m/s, so the sign of each velocity says at once which way the alpha is going.",
      "Any other choice would give the same physical answer, because the direction of an axis is a label we add; neither the field nor the alpha 'knows' about it.",
      "The label does not matter because every equation we use (F = qE, F = ma) stays true when every vector component flips sign together.",
      "All components flip together because a component only says how much of an arrow points along +x; reversing +x reverses every such number while the arrows themselves stay put.",
      "The arrows stay put because the field and the motion are physical things in the lab, which exist before we draw any axis.",
      root="def-coordinates")],
 # Step 2
 [why("Why is the force on the alpha F = qE?",
      "Because the electric field at a point is defined as the force a test charge feels there divided by its charge, E = F/q; turned around, F = qE.",
      "That definition gives the same E whatever test charge we use, because at a given point the force on any small charge is exactly proportional to its charge.",
      "The force is proportional to the charge because it is the sum of Coulomb pulls from all the source charges (for example, those on the plates), and each pull is proportional to the product of the two charges.",
      "The pulls simply add because electric forces obey superposition: each source charge pulls as if the others were not there.",
      "And each pull is proportional to the product of the charges because that is the form of Coulomb's law, the experimental law for the force between charges.",
      root="coulomb"),
  why("Why can we leave gravity out?",
      f"Because the alpha's weight, mg = {sci(W)} N, is only {sci(ratio_W)} times the electric force on it, {sci(abs(F))} N, so including it would change the field we find by less than 1 part in 100 million, far below the 1 part in 1000 to which the 3-figure givens are known.",
      f"The ratio is that small because weight ÷ electric force = (m/q) × g ÷ E, and the alpha carries very little mass per unit charge, m/q = {sci(m_per_q)} kg/C; so even this weak {s(E_mag)} N/C field gives it an acceleration {sci(a_over_g, 2)} times g.",
      f"Its mass per unit charge is so small because, measured against gravity, the elementary charge is enormous: two protons repel each other electrically about {sci(pp_ratio, 2)} times harder than they attract each other gravitationally, so anything built from a few nucleons and carrying a few elementary charges is pushed far harder by electric fields than it is pulled by gravity.",
      "That ratio, ke²/(Gm_p²), is set by the elementary charge, the proton's mass and the constants k and G.",
      "No accepted theory predicts those values; each is measured, and why gravity is so weak compared with electricity between particles is not explained.",
      root="measurement"),
  why("Why is the force the same everywhere the alpha goes?",
      "Because F = qE, and both q and E stay the same along its whole path (q stays 2e because, in a vacuum, the alpha has nothing to pick electrons up from).",
      "E is the same at every point because the problem says the field is uniform (and steady, so it does not change during the trip).",
      "A field like that is what two large, closely spaced, oppositely charged parallel plates make between them, away from their edges; that is how we picture this one being made.",
      "Between such plates the field is the same everywhere because each plate is a wide, flat sheet of charge whose field does not weaken with distance from it, and the two sheets' fields add between them.",
      "A wide flat sheet's field does not weaken with distance because its field lines leave it straight and parallel, so they never spread apart, and the field's strength is how densely its lines are packed.",
      "That the field's strength follows the packing of its lines, which start and end only on charges, is Gauss's law, one of Maxwell's equations (real plates fall short of this near their edges, where the lines bulge outward).",
      root="maxwell")],
 # Step 3
 [why(f"Why is the change in velocity {s(dv)} m/s and not zero?",
      f"Because the velocity goes from +{s(v0)} m/s to {s(-v0)} m/s, and change = final − initial = ({s(-v0)}) − (+{s(v0)}) = {s(dv)} m/s.",
      "The two velocities have opposite signs, even though the speeds are equal, because a velocity records which way the particle moves as well as how fast.",
      "It records the direction because velocity is the rate of change of position, and along x the position can be increasing (moving right, +) or decreasing (moving left, −).",
      "The position itself carries a sign because we measure it from a chosen zero in a chosen positive direction (step 1), so a position that is shrinking over time has a negative rate of change.",
      "Velocity is defined as that signed rate, not just as a speed, because the signed quantity is the one whose change Newton's second law ties to force: going from +1 to −1 needs a push, even though the speed is unchanged.",
      root="def-velocity"),
  why(f"Why is the acceleration −2v₀/t = {sci(a)} m/s²?",
      f"Because acceleration is the rate of change of velocity, and when that rate is steady it is the total change divided by the time it took: ({s(dv)} m/s) ÷ ({sci(t)} s).",
      "The rate is steady, so this is the acceleration at every instant and not just an average, because the force on the alpha does not change during the trip.",
      "The force does not change because it is qE, and both the charge and the uniform, steady field are the same all along the path (step 2).",
      "An unchanging force gives an unchanging acceleration because Newton's second law ties them together, a = F/m, and the alpha's mass is fixed.",
      f"Newton's second law in this simple form applies because the alpha is slow, {sci(beta)} of the speed of light, so relativistic corrections (about (v/c)² ≈ {sci(beta ** 2, 2)}) are invisible, and its path is far longer than its de Broglie wavelength, {sci(lam_dB)} m, so quantum effects are too.",
      root="newton2")],
 # Step 4
 [why(f"Why is the force on the alpha m × a = {sci(abs(F))} N in size?",
      f"Because Newton's second law says the net force on a body equals its mass times its acceleration, and here the electric force is the net force: {sci(m)} kg × {sci(abs(a))} m/s² = {sci(abs(F))} N.",
      f"The electric force is the net force because every other force is missing or negligible: gravity is only {sci(ratio_W)} of it (step 2), and in a vacuum there are no gas atoms to collide with.",
      "In a vacuum nothing else can act, because the only forces that reach across empty space are gravity and electromagnetism, and this problem has an electric field but no magnetic one.",
      "Only those two reach across empty space because the other two known fundamental forces, the strong and weak nuclear forces, act only over about 10⁻¹⁵ m or less, roughly the size of a nucleus.",
      "That nature has just these four fundamental interactions, two long-ranged and two confined to nuclear distances, is what every experiment so far has found; physics does not explain why there are four.",
      root="measurement"),
  why("Why do we divide the force by the charge 2e to get the field?",
      "Because the field is defined as force per unit charge, E = F/q.",
      "Defining it per unit charge makes E a property of the place, not of whichever particle we put there.",
      "It is a property of the place because, at a given point, every small charge feels a force exactly proportional to its own charge, so F/q comes out the same for all of them.",
      "The force is proportional to the charge because each Coulomb pull from the source charges is proportional to the product of the two charges, and the pulls add.",
      "The pulls add because electric forces obey superposition: each source acts as if the others were not there.",
      root="superposition")],
 # Step 5
 [why("Why must the force on the alpha point left?",
      "Because the force points the same way as the acceleration, and the acceleration points left.",
      f"The acceleration points left because it is the change in velocity per unit time, and the velocity changed by {s(dv)} m/s, a leftward change; dividing by a positive time keeps that direction.",
      "Force and acceleration point the same way because F = ma with m a positive number, and multiplying a vector by a positive number keeps its direction.",
      "Mass is positive because it measures how strongly a body resists a change in its motion, and every body resists: none moves toward the side it is pushed from.",
      "That every body resists in this way is the experimental content of Newton's second law, confirmed for charged particles by electric and magnetic deflection experiments.",
      root="newton2"),
  why("Why does a leftward force on the alpha mean a leftward field?",
      "Because F = qE and the alpha's charge q = +2e is positive.",
      "A positive number times a vector points the same way as the vector, so F and E are parallel, not opposite.",
      "F = qE carries this sign because the field is defined as the force per unit charge on a positive test charge, so E points the way a positive charge is pushed.",
      "Which kind of charge is called positive is a convention dating from Benjamin Franklin; swapping the names would flip every charge sign and every field arrow together.",
      "Flipping both together leaves every force, and so every motion, unchanged, which is why the convention is free to choose and the alpha still turns around the same way.",
      root="def-charge-field")],
 # Step 6
 [why(f"Why does the alpha stop exactly halfway through, at t/2 = {s(t_stop * 1e6, 4)} μs?",
      f"Because its velocity at a time τ after entering is v₀ + aτ with a = −2v₀/t, and v₀ − 2v₀τ/t = 0 exactly when τ = t/2.",
      "v = v₀ + aτ holds because the acceleration is constant, so the velocity drops by the same amount in every equal stretch of time.",
      "The acceleration is constant because the force qE is constant (uniform, steady field and fixed charge), the mass is fixed, and a = F/m.",
      "The mass is fixed because the alpha neither gains nor loses particles on the way.",
      f"It does not gain or lose particles because the region is a vacuum, so there is nothing for it to collide with or pick up; and at {sci(beta)} of light speed no relativistic change of its effective mass is detectable either, so a = F/m, Newton's second law, applies as it stands.",
      root="newton2"),
  why(f"Why does it get only {s(d * 1e3)} mm into the field?",
      f"Because distance = average velocity × time, and from entry to stop the velocity falls steadily from {s(v0)} to 0 m/s, averaging {s(v0 / 2)} m/s, for {s(t_stop * 1e6, 4)} μs: {s(v0 / 2)} × {sci(t_stop, 4)} = {sci(d)} m.",
      "The average of a steadily changing velocity is the midpoint of its start and end values because the velocity-time graph is a straight line, symmetric about its middle.",
      "Distance equals average velocity × time because distance is the area under the velocity-time graph, and here that area is a triangle, ½ × base × height.",
      "The area under the velocity graph equals the distance because each thin strip, velocity × tiny time, is the tiny distance covered in that moment.",
      "Adding all the strips gives the total distance; making them infinitely thin makes this exact, which is what an integral is.",
      root="math-calculus"),
  why("Why does it come back out at the entry point, at the same speed, exactly at time t?",
      f"Because the way back is the way in played backwards: starting from rest at the turning point it takes another {s(t_stop * 1e6, 4)} μs to cover the {s(d * 1e3)} mm and regain {s(v0)} m/s, so it is back at the entrance at t/2 + t/2 = t.",
      "The way back mirrors the way in because, measured from the turning point (where the speed is zero), a constant acceleration gives a distance ½|a|τ² and a speed |a||τ|, where τ is the time since the stop (or, before it, minus the time until it).",
      "Those two expressions are the same for τ and −τ, because they depend only on τ² and |τ|; so equal times before and after the stop put the alpha at the same place with the same speed.",
      "Same place, same speed is also forced by energy: the force depends only on where the alpha is, not on its velocity or on the time, so it can be described by a potential energy.",
      "With a potential energy, kinetic + potential energy stays constant; at the same place the potential energy is the same, so the kinetic energy, and the speed, must be too.",
      root="energy-conservation")],
 # Step 7
 [why("Why does the field's work on the alpha, qE × d, equal its starting kinetic energy ½mv₀²?",
      "Because the alpha goes from ½mv₀² to zero kinetic energy between entering and stopping, and the work-energy theorem says the net work done on it equals that change.",
      "The net work is the electric force times the distance moved along it, −qE × d (negative because force and motion are opposite), since gravity's work is negligible.",
      "The work-energy theorem holds because it follows from Newton's second law: multiply F = ma by each small displacement dx and add up.",
      "Adding up m·a·dx gives the change in ½mv² because a·dx = (dv/dt)·dx = v·dv, and adding up v·dv gives ½v² (calculus).",
      "Work and kinetic energy are defined precisely so that this identity holds.",
      root="def-work-energy"),
  why(f"Why is the voltage across that {s(d * 1e3)} mm equal to E × d = {s(V_stop * 1e3)} mV?",
      "Because in a uniform field the potential difference between two points along the field is the field strength times the distance between them.",
      "That is because the potential difference is the work the field does per unit charge between the two points, and in a uniform field that work per charge is just E × d.",
      "Potential difference is a single well-defined number for each pair of points because a static electric field does the same work whatever path a charge takes between them.",
      "The work is path-independent because a static electric field has no 'swirl' (zero curl), which is what Faraday's law says when no magnetic field is changing.",
      "Faraday's law is one of Maxwell's equations, the fundamental laws of classical electromagnetism.",
      root="maxwell"),
  why("Why is this alpha 'extremely slow' compared with the alphas from radioactive decay?",
      f"Because its kinetic energy is only {s(KE_eV)} eV, while a typical decay alpha leaves the nucleus with about {s(KE_decay_eV / 1e6)} MeV, roughly {sci(decay_ratio, 1)} times more.",
      "Decay alphas carry millions of electronvolts because the energy released in a decay is the difference between the binding energies of the nuclei before and after, and nuclear binding energies are millions of electronvolts.",
      "Nuclear energies are about a million times larger than chemical ones (a few eV) because nucleons are held about 10⁵ times closer together (about 10⁻¹⁵ m instead of about 10⁻¹⁰ m) by the far stronger nuclear force.",
      "Holding particles closer together means larger energies because a particle squeezed into a smaller region must have a larger spread of momentum, and so more kinetic energy, which the binding force must overcome.",
      "That squeezed particles must have larger momenta is the uncertainty principle, a basic result of quantum mechanics.",
      root="quantum")],
]
_W = iter(W_)
def step_w(*a_, **k_):
    return step(*a_, whys=next(_W), **k_)

steps = [
 step_w("The particle and the axis",
  f"An [[alpha particle|given]] is a helium nucleus: 2 protons and 2 neutrons, so its charge is [[q = +2e = {sci(q, 4)} C|given]] and its mass is [[m = {sci(m)} kg|given]]. We point [[+x to the right|law]], the way it first moves, so it starts at [[+{s(v0)} m/s|given]] and, {s(t * 1e6)} μs later, is moving at [[{s(-v0)} m/s|given]].",
  r"\given{q = 2e = " + tex(q, 4) + r"\ \text{C}}, \quad \given{m = " + tex(m) + r"\ \text{kg}}, \quad v_i = +" + s(v0) + r"\ \text{m/s}, \quad v_f = -" + s(v0) + r"\ \text{m/s}",
  what_if=[("If we pointed +x to the left instead", f"the alpha would start at {s(-v0)} m/s and end at +{s(v0)} m/s, and the field would come out as +{s(E_mag)} N/C: positive now means left, so it is the same leftward field."),
           ("If the alpha had captured one electron (a He⁺ ion)", f"its charge would halve to {sci(e, 4)} C, while its mass would barely change (+{sig(me / m * 100, 2)}%), so the same turnaround would need twice the field, {s(2 * E_mag)} N/C."),
           (f"If it were a proton instead (charge e, mass {sci(mp)} kg)", f"its charge-to-mass ratio would be {s((e / mp) / (q / m), 3)} times the alpha's, so the same {s(E_mag)} N/C field would turn it around in only {s(t_proton * 1e6)} μs instead of {s(t * 1e6)} μs.")],
  measure=["Bend a beam in a known magnetic field B: the circle's radius is r = mv/(qB), so a ruler or position-sensitive detector reading r, together with a separately measured speed, gives q/m.",
           "Collect alphas in a metal cup wired to an electrometer, which reads the total charge collected, and divide by the number of alphas a detector counted (Rutherford and Geiger's 1908 method): about 2e each.",
           "Take the mass from atomic-mass tables, which come from Penning traps: they read an ion's cyclotron frequency f = qB/(2πm) in a known field."],
  note=f"Values m = {sci(m)} kg and e = {sci(e, 4)} C are the ones used in the problem and in MIT's solution."),

 step_w("Which forces act?",
  f"Inside the field the alpha feels an electric force [[F = qE|law]]. The field is [[uniform|given]], so this force is the same everywhere it goes. Its weight is only [[{sci(ratio_W)}|warn]] of the electric force, so we [[ignore gravity]].",
  r"\law{\vec F = q\vec E}, \qquad \frac{mg}{|qE|} = " + tex(ratio_W) + r"\ \ (\text{negligible})",
  what_if=[(f"If the field were 10 times weaker ({s(E_weak)} N/C)", f"gravity would still be only {sci(ratio_W_weak)} of the electric force: still negligible."),
           ("If we kept gravity anyway", f"in the whole {s(t * 1e6)} μs trip it would pull the alpha down by ½gt² = {sci(sag)} m, less than the width of one atom (about 10⁻¹⁰ m)."),
           (f"If an electron sat in the same {s(E_mag)} N/C field", f"its acceleration would be {sci(a_el)} m/s², {s(a_el / abs(a), 3)} times the alpha's, because it has half the charge but about 1/{s(m / me, 2)} of the mass.")],
  measure=[f"Measure the voltage between the two plates that make the field with a voltmeter (it reads the potential difference between its probes) and divide by the plate gap: for {s(E_mag)} N/C and a 1 cm gap expect {s(V_plates * 1e3)} mV.",
           "Map the field with an electric field mill (a few centimetres across, so it is mounted flush in the surface of one plate rather than squeezed into the gap); it reads the field arriving at its sensing face, and readings at several spots across the plate check that the field really is uniform.",
           f"Test that gravity does not matter: turn the apparatus on its side (field horizontal, then vertical) and check that the measured return time does not change (gravity could shift it by at most about {sci(ratio_W, 1)} of itself, far below any timing precision)."],
  note="Assumes a vacuum (no collisions), a steady uniform field, and that the alpha keeps its charge. The alpha's de Broglie wavelength, " + sci(lam_dB) + " m, is far smaller than the " + s(d * 1e3) + " mm scale of its path, so treating it as a classical particle is safe."),

 step_w("How much did the velocity change?",
  f"Turning around at the same speed is [[not zero change|warn]]: velocity has a direction. It goes from +{s(v0)} to {s(-v0)} m/s, a change of [[{s(dv)} m/s|unknown]]. The force is constant, so the acceleration is constant and equals that change divided by the time: [[a = −2v₀/t = {sci(a)} m/s²|unknown]].",
  r"\Delta v = (-v_0) - (+v_0) = -2v_0, \qquad \unknown{a = \frac{\Delta v}{t} = -\frac{2v_0}{t}} = " + "-" + tex(abs(a)) + r"\ \text{m/s}^2",
  what_if=[("If we used the change in speed (zero) instead", "we would get a = 0 and so E = 0: no field at all, and the alpha would sail straight through. Turning around needs the full 2v₀ change."),
           (f"If the trip took twice as long ({s(2 * t * 1e6)} μs)", f"the acceleration would halve to {sci(a_2t)} m/s²."),
           (f"If, after the same {s(t * 1e6)} μs, it were moving left at only {s(v0 / 2)} m/s", f"the change would be {s(-1.5 * v0)} m/s, so a = {sci(a_backhalf)} m/s²; at that moment it would still be inside the field, {s(x_backhalf * 1e3)} mm from the entrance, since in a uniform field it only gets back to the entrance at full speed.")],
  measure=[f"Time-of-flight: chop the beam into short bursts and let each burst fly a known distance to an ion detector (such as a microchannel plate); an oscilloscope shows the chopper's trigger pulse and the detector's pulse against time, and speed = distance ÷ delay (for {s(v0)} m/s over {s(tof_L * 100)} cm the delay is {s(tof * 1e6)} μs).",
           "Send one short burst in and watch a detector placed just beside the entrance on an oscilloscope: the delay between the burst crossing the entrance (the trigger time plus its known flight time from the chopper) and the returning alphas' pulse, minus the short flight from the entrance to the detector, is the time t spent in the field.",
           f"Get the acceleration a second way from the stopping depth: find the depth d at which the alphas just stop getting through a movable mesh back plate (step 6) and use |a| = v₀²/(2d); d = {s(d * 1e3)} mm gives {sci(v0 ** 2 / (2 * d))} m/s² again."],
  note="Δv/t is the acceleration at every instant only because the force is constant (uniform, steady field). In a non-uniform field the same Δv and t would give only the average acceleration over the trip."),

 step_w("Newton's second law gives the field strength",
  f"The electric force is the only force, so [[qE = ma|law]]. Solving for E: [[E = −2mv₀/(qt)|unknown]]. With the numbers, the force has size {sci(abs(F))} N, and dividing by the charge {sci(q, 4)} C gives [[|E| = {s(E_mag)} N/C|unknown]].",
  r"E = \frac{ma}{q} = \unknown{-\frac{2 m v_0}{q t}}, \qquad |E| = \frac{2(" + tex(m) + r")(" + tex(v0) + r")}{(" + tex(q, 4) + r")(" + tex(t) + r")} = \hl{" + s(E_mag) + r"\ \text{N/C}}",
  what_if=[(f"If the speed were doubled to {s(2 * v0)} m/s (same time)", f"the field would double to {s(E_2v)} N/C."),
           ("If the particle were a proton (same speeds and time)", f"the field would be {s(E_proton)} N/C, because the proton has a smaller mass per unit charge."),
           ("If it were an electron (same speeds and time)", f"only {sci(E_electron)} N/C would be needed (pointing the other way), because an electron is about {s(m / me, 2)} times lighter than an alpha but carries half its charge.")],
  measure=[f"Set the plate voltage with a lab supply and confirm it with a voltmeter across the plates: {s(E_mag)} N/C across a 1 cm gap is {s(V_plates * 1e3)} mV (on the voltmeter's millivolt range).",
           f"Read the field directly with an electric field mill mounted flush in one plate; it should report about {s(E_mag)} V/m (the same as N/C).",
           f"Fire the beam across the field instead of along it: over {s(L_defl * 1e3)} mm of field at {s(v0)} m/s it is pushed sideways by y = ½(qE/m)(L/v₀)² = {s(y_defl * 1e3)} mm, which a position-sensitive detector reads; solving for E gives {s(E_mag_from_y)} N/C again."],
  note=f"N/C is the same unit as V/m. Our {s(E_mag)} N/C matches MIT's 23.5 N/C; the build also confirms it by impulse (force × time = mass × change in velocity). F = ma in this simple form is valid because v/c is only {sci(beta, 2)}."),

 step_w("Which way does the field point?",
  f"The velocity changed by a [[leftward|warn]] amount, so the acceleration and the force point [[left|unknown]]. For a [[positive charge|given]], F = qE means the force points [[along the field|law]]. So E points [[left|unknown]], against the alpha's first motion, which is why our E came out negative.",
  r"q>0:\ \vec F \parallel \vec E \;\Rightarrow\; \unknown{\vec E\ \text{points in } {-x}}",
  what_if=[("If the particle were an electron", "its negative charge would make the force point opposite to the field, so to turn it around the field would have to point right (+x)."),
           ("If the field pointed right instead", f"the alpha would speed up: after {s(t * 1e6)} μs it would be moving right at {s(v_wrong_dir)} m/s, three times faster, instead of coming back.")],
  measure=["Read the plate voltages: a voltmeter (red probe on the right-hand plate, black on the left) reads positive if the right plate is at higher potential, and the field points from higher to lower potential, so here it must read positive.",
           "Watch where the beam goes: if detectors at the entrance (not the far side) catch the alphas, the force on them is pointing back, against their motion.",
           "Use an electric field mill mounted flush in the left plate: its reading is signed, telling whether field lines end on its face or start from it; with the field pointing left, the lines end on the left plate, which is the negative one."],
  note="In our picture (ours, not the problem's) the field is made by two parallel plates with the alpha entering through a fine mesh in the left plate; the right plate is then the positive one."),

 step_w("Where does it turn around?",
  f"The velocity falls steadily, so it reaches zero [[halfway through|unknown]], at t/2 = {s(t_stop * 1e6, 4)} μs. Moving at an average {s(v0 / 2)} m/s for that time, it gets [[{s(d * 1e3)} mm|unknown]] into the field. Then it retraces its path and leaves at the entry point, at {s(v0)} m/s, after exactly t.",
  r"t_\text{stop} = \frac{t}{2} = " + s(t_stop * 1e6, 4) + r"\ \mu\text{s}, \qquad \unknown{d = \frac{v_0^2}{2|a|} = \frac{v_0 t}{4}} = " + s(d * 1e3) + r"\ \text{mm}",
  what_if=[(f"If the field region were only {s(d_short * 1e3)} mm deep", f"the alpha would punch through and leave the far side at {s(v_through)} m/s instead of turning back."),
           (f"If the alpha came in at {s(2 * v0)} m/s with the same {s(E_mag)} N/C field", f"it would take twice as long to stop ({s(2 * t_stop * 1e6, 4)} μs) and go 4 times as deep, {s(d_2v * 1e3)} mm."),
           (f"If the field were doubled to {s(E_2E)} N/C (same {s(v0)} m/s entry)", f"the deceleration would double, so the alpha would stop in half the time ({s(t_stop / 2 * 1e6, 4)} μs) and half the depth, {s(d_2E * 1e3)} mm, and be back out after {s(t / 2 * 1e6, 4)} μs.")],
  measure=[f"Use a field region of adjustable depth (make the back plate a fine mesh and move it): the alphas pass through only when the region is shallower than about {s(d * 1e3)} mm, which a detector behind the mesh shows.",
           "Put a detector just beside the entrance: an oscilloscope shows the returning alphas arriving a time t after they entered.",
           "Simulate it: the build steps the motion forward in tiny time steps and confirms the stop depth, the return to the entrance and the final velocity."],
  note=f"This assumes the field fills at least {s(d * 1e3)} mm of depth; if it is shallower, the alpha escapes out the far side."),

 step_w("Energy check: the stopping voltage",
  f"The alpha's kinetic energy is [[½mv₀² = {sci(KE)} J|given]]. The field takes all of it over the distance d: [[qE·d = ½mv₀²|law]]. Per unit charge that is a potential difference of only [[{s(V_stop * 1e3)} mV|unknown]], the same as E × d. So this alpha is [[extremely slow|warn]] for an alpha particle.",
  r"\law{qEd = \tfrac12 m v_0^2} \;\Rightarrow\; \unknown{\Delta V = Ed = \frac{m v_0^2}{2q}} = " + s(V_stop * 1e3) + r"\ \text{mV}",
  what_if=[(f"If it came in at {s(2 * v0)} m/s", f"its kinetic energy would be 4 times as big, so it would take {s(V_stop_2v * 1e3)} mV to stop it."),
           ("If we compare with helium gas at room temperature", f"its energy is {s(KE_eV)} eV, and helium atoms at 300 K have an rms speed of about {s(v_rms_He)} m/s, close to this alpha's {s(v0)} m/s: it moves like a thermal helium ion, not like a fresh alpha from radioactive decay (those carry several MeV)."),
           ("If the alpha had captured one electron (charge e)", f"the same kinetic energy would need {s(2 * V_stop * 1e3)} mV to stop it, twice as much, because each coulomb of charge now carries twice the energy.")],
  measure=[f"A retarding-potential analyser: a grid in front of a collector is raised in voltage while a picoammeter reads the collector current; the current drops to zero once the grid is about {s(V_stop * 1e3)} mV above the potential at the point where the alphas move at {s(v0)} m/s (in practice the beam's own spread of speeds rounds off this edge).",
           f"Measure the speed by time-of-flight (step 3) and calculate ½mv₀² = {sci(KE)} J.",
           "Read the plate voltage with a voltmeter, then scale by depth ÷ plate gap to get the voltage across the stopping distance."],
  note=f"Kinetic energy ½mv² is the low-speed form; at v/c ≈ {sci(beta, 1)} it is accurate to about {sci(KE_rel_err, 1)} (the relativistic correction is about ¾(v/c)²)."),
]

s_E = s(E_mag)
exercise(
 "23-alpha-particle-turned-around", 23, "Turning an alpha particle around", "Electric field force and constant acceleration",
 "8.02X Spring 2005, Problem Set 1, Problem 5 (textbook problem Y&F 21.25)",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/640bb7647f2a69ce330278b2ce565a76_802x_05_pset1.pdf",
 f"A helium nucleus (an alpha particle, charge +2e) is heading rightward at {s(v0)} m/s when it crosses into a zone where the electric field has the same strength and direction everywhere. Exactly {s(t * 1e6)} μs later it is heading back leftward, just as fast as before. What field strength, and which direction, would do that?",
 [("m", "alpha particle mass", f"{sci(m)} kg"),
  ("q", "alpha particle charge, 2e", f"{sci(q, 4)} C"),
  ("v₀", "initial speed (to the right)", f"{sig(v0, 3)} m/s"),
  ("t", "time until it moves left at the same speed", f"{s(t * 1e6)} μs"),
  ("g", "free-fall acceleration (step 2 comparison)", f"{s(g)} m/s² (our example)")],
 steps,
 r"\vec E = -\frac{2 m v_0}{q t}\,\hat x, \qquad |E| \approx " + s_E + r"\ \text{N/C, pointing left (against the initial motion)}",
 f"MIT's solution uses a = −2v₀/t and E = ma/q with q = 2e, finding |E| ≈ 23.5 N/C pointing opposite to the initial velocity; our {s_E} N/C and direction agree. The impulse check, the turnaround depth (confirmed by a step-by-step simulation in the build), and the stopping-voltage energy check are our additions.",
 course="8.02", verified="official",
)
