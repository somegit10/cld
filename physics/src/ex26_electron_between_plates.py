import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 1, Problem 6 (assigned from the textbook as Y&F 21.31).
# An electron enters the uniform, downward field between two parallel plates (2.00 cm long,
# 1.00 cm apart) midway between them, moving parallel to the plates at 1.60e6 m/s, and just
# misses the upper plate as it leaves. (a) E? (b) A proton in the same field: does it hit a plate,
# and how far is it deflected? (c) Compare the paths. (d) Is ignoring gravity reasonable?
# MIT's solution: t = 1.25e-8 s, E ~ 364 N/C; proton deflection ~ -2.73e-6 m (downward, no hit);
# accelerations ~1e13 (electron) and ~1e10 m/s^2 (proton) >> g, so gravity is negligible.
# Steps 6 (exit angle, energy gain) and the screen / gun-voltage numbers are ours.
# ---------------------------------------------------------------------------
L = 0.0200          # m, plate length
h = 0.0100          # m, gap between plates
v0 = 1.60e6         # m/s, entry speed, parallel to the plates
me = 9.11e-31       # kg, electron mass (3-figure value, as in MIT's solution)
mp = 1.67e-27       # kg, proton mass (MIT's value)
mp_precise = 1.67262192e-27  # kg, CODATA proton mass (note only)
e = 1.602e-19       # C, elementary charge (MIT's value)
g = 9.8             # m/s^2
k = 8.9875517923e9  # N m^2/C^2
G = 6.67430e-11     # N m^2/kg^2
c_light = 299792458.0
m_alpha = 6.64e-27  # kg (what-if only)


def sci(x, n=3):
    """Plain-text scientific notation, e.g. 8.93 × 10⁻³⁰."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    sign = "\u2212" if x < 0 else ""
    return f"{sign}{abs(man):.{n - 1}f} × 10{sup}"


def tex(x, n=3):
    """KaTeX scientific notation."""
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(man, n - 1) >= 10:
        man /= 10; ex += 1
    return f"{man:.{n - 1}f}\\times10^{{{ex}}}"


def s(x, n=3):
    """n significant figures, keeping trailing zeros (2.00, 0.500, 9.10)."""
    if x == 0:
        return "0"
    d = n - 1 - int(math.floor(math.log10(abs(x))))
    out = f"{x:.{d}f}" if d > 0 else f"{round(x, d):.0f}"
    return out.replace("-", "\u2212")

# Step 1: geometry. Origin at the entry point (midway), +x along v0, +y up toward the upper plate.
y_up = h / 2                      # height of the upper plate's surface above the entry line
y_low = -h / 2
off = 0.002                       # what-if: entering 0.200 cm below the midline
rise_off = y_up + off

# Step 3: time between the plates
t = L / v0
check(t, 1.25e-8, "MIT's t = 1.25e-8 s")

# Step 4: vertical acceleration needed to rise h/2 in time t
a_e = 2 * y_up / t ** 2
check(a_e, h * v0 ** 2 / L ** 2, "a = h v0^2 / L^2 (independent algebra)")

# Step 5: field (points down; electron charge -e gives an upward force)
E = me * a_e / e
check(round(E), 364, "matches MIT's 364 N/C")
check(E, me * h * v0 ** 2 / (e * L ** 2), "E closed form")
F_e = e * E
V_plates = E * h
# what-ifs for steps 4/5
a_2v = 2 * y_up / (L / (2 * v0)) ** 2
check(a_2v, 4 * a_e, "double speed -> 4x acceleration needed")
E_2v = 4 * E
E_short = me * 2 * y_up / (e * (0.5 * L / v0) ** 2)
check(E_short, 4 * E, "half-length plates -> 4x field")
y_halfE = 0.5 * (e * (E / 2) / me) * t ** 2
check(y_halfE, y_up / 2, "half field -> half the rise")
E_off = me * 2 * rise_off / (e * t ** 2)
check(E_off, E * rise_off / y_up, "entering lower needs proportionally more field")
a_wide = 2 * h / t ** 2           # gap doubled to 2.00 cm -> rise 1.00 cm
check(a_wide, 2 * a_e, "double gap -> double acceleration")
# what-if: doubled field -> reaches the upper plate's height part-way along
x_hit2E = v0 * math.sqrt(2 * y_up / (2 * a_e))
check(x_hit2E, L / math.sqrt(2), "double field: hits upper plate at x = L/sqrt(2)")
# Earth's magnetic field (our example value, typical mid-latitude) vs the electric force
B_earth = 5.0e-5                  # T
r_mag = e * v0 * B_earth / (e * E)
check(r_mag, v0 * B_earth / E, "magnetic/electric force ratio")

# Independent route: step the 2D motion forward in small time steps with F = qE, q = -e, E = (0, -E)
def simulate(q, m, Ey, vx0, T, n=200000):
    dt = T / n
    x = y = 0.0; vx = vx0; vy = 0.0; ymax = 0.0
    ax, ay = 0.0, q * Ey / m
    for _ in range(n):
        x += vx * dt + 0.5 * ax * dt * dt
        y += vy * dt + 0.5 * ay * dt * dt
        vx += ax * dt; vy += ay * dt
        ymax = max(ymax, y)
    return x, y, vx, vy, ymax
xs, ys, vxs, vys, ymaxs = simulate(-e, me, -E, v0, t)
check(xs, L, "simulation: electron reaches the far edge at time t", rel=1e-9)
check(ys, y_up, "simulation: electron is level with the upper plate as it leaves", rel=1e-8)
check(ymaxs, y_up, "simulation: highest point inside is the exit", rel=1e-8)

# Step 6: path shape, exit direction, speed and energy
vy_exit = a_e * t
check(vy_exit, vys, "exit vertical speed: formula vs simulation", rel=1e-8)
tan_th = vy_exit / v0
check(tan_th, 2 * y_up / L, "tan(theta) = 2y/L (tangent passes through the plate midpoint)")
theta = math.degrees(math.atan(tan_th))
v_exit = math.hypot(v0, vy_exit)
KE0 = 0.5 * me * v0 ** 2
KE_exit = 0.5 * me * v_exit ** 2
W_field = F_e * y_up
check(KE_exit - KE0, W_field, "work-energy: eE * (h/2) = gain in kinetic energy")
KE0_eV, W_eV, KEx_eV = KE0 / e, W_field / e, KE_exit / e
V_gun = KE0 / e                   # accelerating voltage that gives v0 from rest
D_screen = 0.100                  # m, screen 10 cm beyond the plates (our example)
y_screen = y_up + D_screen * tan_th
# check the straight-line extrapolation by simulating plates + field-free drift
x_hit = L + D_screen
y_drift = ys + vys * (D_screen / vxs)
check(y_drift, y_screen, "screen spot: simulation + drift vs formula", rel=1e-8)
# what-if: plates twice as long, same field -> it reaches the upper plate where?
x_strike = v0 * math.sqrt(2 * y_up / a_e)
check(x_strike, L, "longer plates: strikes upper plate at x = L")
beta = v0 / c_light
beta_exit = v_exit / c_light
# what-if: wrongly using the curved path length for the work. Path y = (h/(2L^2)) x^2, slope h x / L^2.
_n = 200000
arc = sum(math.hypot(L / _n, (h / (2 * L ** 2)) * (((i + 1) * L / _n) ** 2 - (i * L / _n) ** 2)) for i in range(_n))
_u = h / L                        # closed form: (L^2/h) * integral_0^{h/L} sqrt(1+u^2) du
arc_cf = (L ** 2 / h) * 0.5 * (_u * math.sqrt(1 + _u ** 2) + math.asinh(_u))
check(arc, arc_cf, "parabola arc length: polyline vs closed form", rel=1e-8)
W_wrong_eV = E * arc              # eE * arc / e
D_pick = 0.200                    # m, pickup spacing for time-of-flight (our example)

# Step 7: proton in the same field (charge +e, force downward)
a_p = e * E / mp
y_p = -0.5 * a_p * t ** 2
check(y_p, -y_up * me / mp, "proton deflection = -(me/mp) * h/2")
xp, yp_sim, vxp, vyp, _ = simulate(e, mp, -E, v0, t)
check(yp_sim, y_p, "simulation: proton deflection", rel=1e-8)
check(round(y_p * 1e6, 2), -2.73, "matches MIT's -2.73e-6 m")
ratio_m = mp / me
tan_p = abs(vyp) / v0
D_far = 1.00                      # m, a detector 1 m beyond the plates (our example)
y_p_far = abs(y_p) + D_far * tan_p
v_p_miss = v0 / math.sqrt(ratio_m)  # proton speed that would just miss the LOWER plate
check(0.5 * a_p * (L / v_p_miss) ** 2, y_up, "slow proton just misses the lower plate")
y_alpha = -0.5 * (2 * e * E / m_alpha) * t ** 2
check(y_alpha, y_p * 2 * mp / m_alpha, "alpha deflection scales with q/m")
r_alpha = m_alpha / mp
mp_codata, me_codata = 1.67262192e-27, 9.1093837e-31
y_pos = -y_up                     # positron: same mass, opposite charge -> mirror image

# Step 8: gravity
Wt_e = me * g
r_e = Wt_e / F_e
r_p = (mp * g) / F_e
check(r_e, g / a_e, "weight/electric force = g/a (electron)")
check(r_p, g / a_p, "weight/electric force = g/a (proton)")
sag = 0.5 * g * t ** 2
ee_ratio = k * e ** 2 / (G * me ** 2)
E_hold = me * g / e
E_weak = E / 1000
check((e * E_weak / me) / g, 1 / (1000 * r_e), "1000x weaker field still dominates")
q_over_m = e / me
r_p_radius = 0.84e-15             # m, proton charge radius (measured, about 0.84 fm)
check(sag < r_p_radius, True, "gravity sag is smaller than a proton")

W = [
 # Step 1
 [why("Why put the origin at the entry point, +x along the electron's motion and +y up toward the upper plate?",
      f"Because then the electron starts at (0, 0) moving at (+{sci(v0)} m/s, 0), the upper plate is at y = +h/2 and the lower at y = −h/2, and the sign of y tells at once which plate the electron has moved toward.",
      "We are free to pick axes purely for convenience because any other choice would predict the same path: axes are labels we add to the drawing, and the plates, the field and the electron do not depend on them.",
      "The labels do not matter because every equation we use (F = qE, F = ma) stays true when the component of every vector along an axis flips sign at once.",
      "They all flip at once because a component only says how much of an arrow points along that axis; reversing the axis reverses every such number while the arrows themselves stay put.",
      "The arrows stay put because the field and the motion are physical things in the apparatus, which exist before we draw any axis.",
      root="def-coordinates"),
  why(f"Why must the electron have risen exactly h/2 = {s(y_up * 100)} cm by the time it leaves?",
      f"Because it starts on the midline and, in the borderline 'just misses' case, leaves level with the upper plate's surface, which is h/2 = {s(y_up * 100)} cm above the midline.",
      "It must leave exactly level with that surface because 'just misses' is the borderline: leaving any lower, it would clear the plate with room to spare; any higher, it would have struck the plate before reaching the end.",
      "The borderline is decided at the far edge, not part-way along, because the electron climbs faster and faster all the way through, so it is never closer to the upper plate than at the moment it leaves.",
      "It climbs faster and faster because a steady upward push acts on it the whole time it is between the plates, and nothing pushes it down (step 2).",
      "The push is steady because the problem takes the field to be exactly uniform between the plates and exactly zero outside them, and treats the electron as a point.",
      "That sharp-edged uniform field is an idealisation: real plates have a fringing field that bulges a little way beyond their edges and is weaker there.",
      root="model")],
 # Step 2
 [why("Why does the force on the electron point up, against the field?",
      f"Because F = qE with q = −e: multiplying the downward field by a negative number reverses its direction, giving a force of size eE = {sci(F_e)} N pointing up.",
      "F = qE holds because the electric field at a point is defined as the force a small test charge feels there divided by that charge.",
      "Dividing by the charge gives one field that works for every test charge, negative ones included, because at a given point the force on any small charge is proportional to its charge, sign included.",
      "It is proportional to the charge, sign included, because the force is the sum of Coulomb forces from the charges on the plates (positive charge on the upper plate and negative on the lower, for a downward field), and each Coulomb force is proportional to the product of the two charges.",
      "Each Coulomb force is proportional to the product of the two charges, sign included, because that is what experiments on charged bodies find, from Coulomb's torsion balance onward: doubling either charge doubles the force, and flipping the sign of one turns attraction into repulsion. So the negative electron is pulled toward the positive upper plate and pushed away from the negative lower one, both upward.",
      root="coulomb"),
  why("Why is there no horizontal force on the electron between the plates?",
      "Because the only force on it (apart from its tiny weight, step 8) is −eE, and between the plates E points straight down, with no part along the plates.",
      "E has no part along the plates because, in the problem's idealisation (edges ignored, as if the plates went on far beyond the electron's path), the plates look the same in front of and behind any point between them, so there is no reason for the field to lean forward rather than backward.",
      "That symmetry argument works because one fixed set of charges produces only one field: if mirroring the arrangement front-to-back leaves the charges unchanged, it must leave their field unchanged too, so any forward lean would have to equal its own mirror image, a backward lean, which is only possible if the lean is zero.",
      "One set of charges produces only one field because a static field is completely fixed by its charges (each charge contributes its Coulomb field and the contributions add), with nothing left to choose.",
      "That the field is fixed by its sources is a property of Maxwell's equations for static charges (Gauss's law together with the rule that a static field has no swirl).",
      root="maxwell")],
 # Step 3
 [why(f"Why does the horizontal velocity stay exactly {sci(v0)} m/s all the way through?",
      "Because the horizontal acceleration is zero, and an acceleration of zero means the velocity is not changing.",
      "The horizontal acceleration is zero because the horizontal force is zero (step 2), and Newton's second law says each component of acceleration equals that component of force divided by the mass.",
      "The law works component by component because F = ma says the force arrow is m times the acceleration arrow, and two arrows are equal only if their horizontal parts and their vertical parts are each equal; so the upward push changes only the vertical velocity.",
      "The force arrow is m times the acceleration arrow because that is Newton's second law: the net force on a body sets the rate at which its momentum, mv, changes, and with m fixed that rate is m times the acceleration.",
      f"Momentum is mv to an excellent approximation here because the electron moves at only {sci(beta, 2)} of the speed of light, so the relativistic correction is about (v/c)² ≈ {sci(beta ** 2, 2)}, far below the 3-figure precision of the givens.",
      root="newton2"),
  why(f"Why is the time between the plates L/v₀ = {sci(t)} s?",
      f"Because the electron has to cover the plates' length L = {s(L * 100)} cm along x at the steady speed v₀, and at a steady speed time = distance ÷ speed: {s(L)} m ÷ ({sci(v0)} m/s) = {sci(t)} s.",
      "time = distance ÷ speed at a steady speed because then the distance covered is x = v₀t, so x reaches L when t = L/v₀.",
      "x = v₀t because the same distance, v₀ × (one second), is added each second, starting from x = 0 at the entrance.",
      "The same distance is added each second because the horizontal velocity, the rate at which x changes, does not change (previous chain).",
      "The rate at which x changes is what velocity means: velocity is defined as the rate of change of position.",
      root="def-velocity")],
 # Step 4
 [why("Why is the rise y = ½at² after a time t?",
      "Because the vertical velocity starts at 0 and grows steadily to at, so its average over the trip is ½at, and distance = average velocity × time = ½at × t.",
      "The average is half the final value because the vertical velocity rises in a straight line from zero, and a straight-line rise from 0 to some value averages exactly half that value.",
      "A straight-line rise averages half its final value because the area under it is a triangle, which is exactly half the rectangle with the same base and height.",
      "Distance equals that area because distance is the sum of (velocity × tiny time) over all the tiny times, and each such product is a thin strip of the area.",
      "Adding infinitely many thin strips to get the total is what an integral is; adding up the rate of change of position gives the total change in position (the fundamental theorem of calculus).",
      root="math-calculus"),
  why(f"Why must the upward acceleration be a = 2(h/2)/t² = {sci(a_e)} m/s²?",
      f"Because the rise at the exit must be h/2 (step 1) and the rise is ½at² (previous chain), so ½at² = h/2, which gives a = 2(h/2)/t² = {s(h)} ÷ ({sci(t)})² = {sci(a_e)} m/s².",
      "We can solve for a in one line because t is already known from the horizontal motion alone (step 3) and does not depend on a, so a is the only unknown left.",
      "t does not depend on a because the upward push changes only the vertical velocity; the horizontal speed, and so the time to cross 2.00 cm, are unaffected.",
      "The vertical push leaves the horizontal motion alone because Newton's second law holds separately along each axis (step 3).",
      "It holds separately along each axis because it is an equation between arrows, and two arrows are equal exactly when their components along each axis are equal.",
      root="newton2")],
 # Step 5
 [why("Why is the field E = m_e a / e?",
      "Because the electric force eE is the only force we include, and Newton's second law says the net force equals m_e a, so eE = m_e a and E = m_e a/e.",
      f"It is the only force we include because gravity is only about {sci(r_e, 2)} of it (step 8), the problem specifies no magnetic field, and there is nothing for the electron to collide with between the plates.",
      "There is nothing to collide with because the space between the plates is taken to be a vacuum, as in a cathode-ray tube, so there are no gas molecules in the electron's 2 cm flight.",
      "The vacuum has to be there for this picture to hold, because in air at normal pressure an electron travels less than about a micrometre between collisions with molecules, so it would be knocked about long before crossing 2 cm.",
      f"The problem therefore assumes, like every electron-beam device, an evacuated space and no magnetic field; both are parts of our model, and both must be enforced in a real apparatus (Earth's own field, about {sci(B_earth, 1)} T, would push this slow electron with up to about {s(r_mag, 2)} of the electric force; see step 2's note).",
      root="model"),
  why("Why does the field point down?",
      "Because the electron is deflected up, so the force on it points up, and for a negative charge the force points opposite to the field.",
      "The force points up because the electron's vertical velocity grows upward from zero, and by Newton's second law the net force points the way the velocity is changing.",
      "For a negative charge the force is opposite to the field because the field is the force per unit charge, E = F/q, and dividing an upward force by the negative charge −e gives a downward arrow.",
      "E is defined as force per unit charge, with the sign of the charge included, so that the field's direction is the push on a positive charge and one field describes the push on every charge.",
      "That definition is kept because a field defined this way is a property of the place, the same whichever test charge measures it, and it carries energy and momentum of its own.",
      root="def-charge-field"),
  why(f"Why would a voltmeter across the plates read about E·h = {s(V_plates)} V?",
      "Because a voltmeter reads the potential difference between its probes, and the potential difference between the plates is the work the field does on each coulomb of charge carried straight across the gap.",
      f"That work is E × h because the force on each coulomb is E (by the definition of the field), it points straight across the gap along the path, and it is the same at every point of the path (uniform field), so work = force × distance = {s(E)} × {s(h)} = {s(V_plates)} J per coulomb.",
      "A force that is the same at every point and along the path does work force × distance because work is the sum of (force along the path × tiny distance), and when every tiny piece has the same force the sum is just force × total distance.",
      "That sum is what work means: work is defined as force along the path times distance, added up over the path.",
      "Work is defined that way because, with this definition, Newton's second law makes the work done on a free body equal to its gain in kinetic energy, ½mv², so energy bookkeeping works.",
      root="def-work-energy")],
 # Step 6
 [why("Why is the electron's path between the plates a parabola?",
      "Because eliminating the time between x = v₀t and y = ½at² gives y = (a/2v₀²)x²: the height grows as the square of the distance along the plates.",
      "x is proportional to t and y to t², so y is proportional to x², because along x the velocity is steady (no force) while along y the electron accelerates steadily from rest.",
      f"Along y it accelerates steadily because the upward force is the same everywhere between the plates, and Newton's second law, a = F/m (accurate here to better than 1 part in 10⁴, since even at the exit the electron moves at only {sci(beta_exit, 2)} of light speed), turns a constant force into a constant acceleration.",
      "The force is the same everywhere because it is eE, and the electron's charge never changes while the field has the same strength and direction at every point between the plates.",
      "The field has the same strength everywhere because the problem tells us to take it as exactly uniform between the plates and zero outside.",
      f"That is an idealisation: real plates whose length is only {sig(L / h)} gap-widths would have a field that weakens near the ends and fringes out beyond them by a sizable fraction of the gap, so a real path would differ from this parabola near the entry and exit.",
      root="model"),
  why(f"Why does it leave at {s(theta)}° above the plates, with tan θ = v_y/v₀ = {s(tan_th)}?",
      f"Because the direction of motion is set by the ratio of its vertical to horizontal velocity, and at the exit v_y = at = {sci(vy_exit)} m/s while v_x = {sci(v0)} m/s, a ratio of {s(tan_th)}.",
      f"v_y at the exit is {sci(vy_exit)} m/s because it must be exactly twice the average vertical speed over the trip, which is rise ÷ time = (h/2)/t = {sci(y_up / t)} m/s; that is also why tan θ = 2(h/2)/L.",
      "The final vertical speed is twice the average because it grows in a straight line from zero, and such a ramp averages exactly half its final value.",
      "It grows in a straight line from zero because the electron enters moving parallel to the plates (no vertical velocity) and gains the same amount, a, of vertical velocity every second.",
      "Gaining the same amount every second is what a constant acceleration means: acceleration is the rate of change of velocity, and a is constant here (step 4).",
      root="def-acceleration"),
  why(f"Why does the electron leave with {s(W_eV)} eV more kinetic energy than it came in with?",
      f"Because by the work-energy theorem its kinetic energy rises by the work the field does on it, and that work is eE × (h/2) = {sci(W_field)} J = {s(W_eV)} eV.",
      f"The work is eE × (h/2), not eE times the whole curved path, because only movement along the force counts, and the force is vertical: the electron moves {s(y_up * 100)} cm upward while the {s(L * 100)} cm sideways movement is perpendicular to the force.",
      "Only movement along the force counts because work is defined as force × displacement × cos(angle between them), and cos 90° = 0.",
      "Work is defined that way because then Newton's second law turns into the work-energy theorem: adding up F·dx = m a·dx along the path gives the change in ½mv².",
      "a·dx adds up to the change in ½v² because a = dv/dt and dx = v dt, so a·dx = v·dv, and adding up v·dv gives ½v² (calculus).",
      root="def-work-energy")],
 # Step 7
 [why("Why does the proton feel a force of the same size as the electron did, but downward?",
      "Because F = qE in the same field, and the proton's charge, +e, has the same size as the electron's but the opposite sign, so the force has the same size, eE, and the opposite direction.",
      "We know the two charges are equal in size, to extreme precision, because ordinary matter is electrically neutral: a hydrogen atom, one proton plus one electron, carries no measurable net charge.",
      "The neutrality has been tested to extreme precision: experiments that look for gas atoms and molecules being pushed by an applied electric field find them neutral to about 1 part in 10²¹ of e or better.",
      "Such a test works because any leftover net charge, however small, would feel a force in the applied field and move the gas, and that motion is looked for and not found.",
      "Why nature makes the proton's charge cancel the electron's so exactly is not explained by any tested theory; some proposed unified theories would explain it, but none is confirmed.",
      root="measurement"),
  why(f"Why is the proton deflected only {s(abs(y_p) * 1e6)} μm, {s(ratio_m, 4)} times less than the electron's {s(y_up * 1e3)} mm?",
      f"Because it spends the same {sci(t)} s between the plates and the deflection is ½at², so the deflection shrinks in proportion to the acceleration, which is {s(ratio_m, 4)} times smaller.",
      "It spends the same time because it enters at the same horizontal speed and nothing changes its horizontal speed (no horizontal force, as for the electron).",
      "Its acceleration is that much smaller because the force on it has the same size, eE (previous chain), and Newton's second law, a = F/m, divides that force by a mass m_p/m_e = " + s(ratio_m, 4) + " times bigger.",
      "The proton is that much heavier because it is not an elementary particle: it is three quarks bound by the strong force, and about 99% of its mass is the energy of the quarks' motion and of the strong-force field that holds them together, while the electron is elementary and carries only its own small mass.",
      "That energy is so large because the strong force confines the quarks within about 10⁻¹⁵ m, and quantum mechanics makes anything squeezed that tightly move fast, with a large energy, which by E = mc² counts as mass.",
      "Computer calculations of the strong force (lattice QCD) reproduce the proton's mass to about 1% from the strength of that force, but the strength itself, like the electron's mass, is a measured input that no accepted theory predicts; so the ratio, about " + s(mp_codata / me_codata, 4) + " with precise masses (" + s(ratio_m, 4) + " with the rounded masses used here), is ultimately measured.",
      root="measurement")],
 # Step 8
 [why("Why can we ignore gravity?",
      f"Because the electron's weight, m_e g = {sci(Wt_e)} N, is only {sci(r_e)} of the electric force {sci(F_e)} N (for the proton, {sci(r_p)}), so including it would change the answers by far less than the 3-figure precision of the givens.",
      f"The ratio is that small because it equals g/a_e, and per kilogram the electron carries an enormous charge, e/m_e = {sci(q_over_m)} C/kg, so even this modest {s(E)} N/C field accelerates it {sci(1 / r_e)} times harder than gravity does.",
      f"That charge per kilogram counts as enormous, next to gravity's pull per kilogram, because for elementary particles electricity is intrinsically vastly stronger than gravity: two electrons repel each other electrically about {sci(ee_ratio, 2)} times more strongly than they attract each other gravitationally, at any distance.",
      "That ratio, ke²/(Gm_e²), is fixed by the elementary charge, the electron's mass and the constants k and G.",
      "No accepted theory predicts those values; each is measured, and why gravity is so weak compared with electricity between particles is not explained.",
      root="measurement"),
  why(f"Why would gravity pull the electron down by only {sci(sag)} m during its trip?",
      f"Because it spends only {sci(t)} s between the plates, and a body falling from rest drops ½gt² = 0.5 × {s(g)} × ({sci(t)})² = {sci(sag)} m in that time, less than the radius of a proton (about {sci(r_p_radius, 2)} m).",
      "A fall from rest covers ½gt² because the downward velocity grows steadily from 0 to gt, averaging ½gt, and distance = average velocity × time (step 4).",
      "It grows steadily because gravity gives the electron a constant downward acceleration g, unchanged over a 1 cm gap.",
      "The electron's acceleration is g, the same as a falling ball's, because gravity's pull on a body is proportional to its mass, so dividing the pull by the mass (a = F/m) gives the same g for every body.",
      "That gravity's pull is proportional to inertial mass is a measured fact, the equivalence principle, tested on ordinary matter (which contains electrons); the fall of a single free electron has never been measured cleanly, because stray electric fields swamp it.",
      root="gravity-g")],
]
_W = iter(W)
def step_w(*a_, **k_):
    return step(*a_, whys=next(_W), **k_)

steps = [
 step_w("Picture the plates and choose axes",
  f"Two flat plates, [[L = {s(L * 100)} cm|given]] long and [[h = {s(h * 100)} cm|given]] apart, have a [[uniform field pointing down|given]] between them and none outside. An electron enters [[midway between them|given]], moving parallel to the plates at [[v₀ = {sci(v0)} m/s|given]]. We put the origin where it enters, [[+x along its motion and +y up|law]]. It just misses the upper plate, so when it leaves it has risen exactly [[h/2 = {s(y_up * 100)} cm|unknown]].",
  r"\text{origin at entry}, \quad \given{L = " + s(L * 100) + r"\ \text{cm}}, \quad \given{h = " + s(h * 100) + r"\ \text{cm}}, \quad \text{upper plate at } y = +\tfrac{h}{2} = " + s(y_up * 100) + r"\ \text{cm}",
  what_if=[(f"If the electron entered {s(off * 100)} cm below the midline", f"it would have to rise {s(rise_off * 100)} cm to just miss the upper plate, so the field would need to be {s(rise_off / y_up)} times stronger, {s(E_off)} N/C instead of {s(E)} N/C."),
           ("If we pointed +y down instead", f"the upper plate would sit at y = {s(-y_up * 100)} cm and every vertical number would flip sign, but the electron would follow exactly the same path: axes are labels, not physics."),
           (f"If the plates were twice as long ({s(2 * L * 100)} cm) with the same field", f"the electron would reach the height of the upper plate at x = {s(x_strike * 100)} cm, halfway along, and hit it there.")],
  measure=["Measure the plate length and gap with vernier calipers, which read the distance between their jaws to about 0.02 mm.",
           "Check that the beam enters on the midline by sending it through a small aperture (a pinhole in a metal sheet) mounted midway between the plates, its position measured with the same calipers.",
           "With the plates switched off, the beam's spot on a phosphor screen beyond them marks the undeflected line, the y = 0 reference for every later deflection."],
  note=f"The field is taken to be exactly uniform between the plates and exactly zero outside them. Real plates whose length is only {sig(L / h)} gap-widths have fringing fields that reach a sizable fraction of the gap beyond each edge, so a real apparatus would differ from these ideal numbers by more than their 3-figure precision."),

 step_w("The force on the electron points up",
  f"Between the plates the electron feels [[F = qE|law]] with [[q = −e|given]]. The field points down, and the [[minus sign|warn]] of the electron's charge turns the force around: it points [[up|unknown]], with size eE. The field has [[no part along the plates]], so there is [[no horizontal force]].",
  r"\law{\vec F = q\vec E} = (-e)(-E\,\hat y) = +eE\,\hat y, \qquad F_x = 0",
  what_if=[("If the field pointed up instead", "the force would point down, and with the same field strength the electron would follow the mirror-image path and just miss the lower plate."),
           ("If a positron (same mass as an electron, charge +e) were sent in", f"its force would point down, along the field, and it would just miss the lower plate, ending at y = {s(y_pos * 100)} cm."),
           (f"If the field were doubled to {s(2 * E)} N/C", f"the force would double to {sci(2 * F_e)} N and the electron would hit the upper plate at x = L/√2 = {s(x_hit2E * 100)} cm, before reaching the end.")],
  measure=["A voltmeter with its red probe on the upper plate and black on the lower reads a positive voltage when the upper plate is at the higher potential, which is the case for a downward field.",
           "Watch the beam's spot on a phosphor screen while connecting the plates to a battery: the spot moves toward the positive plate; swap the battery leads and it moves the other way.",
           "An electrometer reads a plate's potential relative to ground: with the lower plate grounded the upper reads positive, and with the upper grounded the lower reads negative, the same signs as the charges on them."],
  note=f"We treat the electron as a point charge and the field as static, with no magnetic field. A real apparatus must enforce that last assumption: Earth's field, about {sci(B_earth, 1)} T (our example), would push this slow electron with evB, up to about {s(r_mag, 2)} of the electric force (when the field is across the beam), so real tubes cancel it with Helmholtz coils or a mu-metal shield."),

 step_w("Time between the plates",
  f"Since nothing pushes it sideways, the electron keeps its horizontal speed [[v₀|given]] the whole way. To cover the plate length [[L|given]] it takes [[t = L/v₀ = {sci(t)} s|unknown]], about {s(t * 1e9)} nanoseconds.",
  r"\unknown{t = \frac{L}{v_0}} = \frac{" + s(L) + r"\ \text{m}}{" + tex(v0) + r"\ \text{m/s}} = " + tex(t) + r"\ \text{s}",
  what_if=[(f"If v₀ were doubled to {sci(2 * v0)} m/s", f"the time would halve to {sci(t / 2)} s."),
           (f"If the plates were only {s(L * 50)} cm long", f"the time would halve to {sci(t / 2)} s."),
           ("If we thought the upward push slowed the electron's travel along the plates", f"we would be wrong: it only adds a vertical velocity. The time to cross is {sci(t)} s whatever the field.")],
  measure=[f"Get v₀ from the electron gun: an electron accelerated from rest through {s(V_gun)} V reaches {sci(v0)} m/s; a voltmeter between the gun's cathode and anode reads that accelerating voltage (at so low a voltage the electrons' emission energy and contact potentials, a few tenths of a volt, make this a rough check only).",
           "Time-of-flight: pulse the gun and let two thin pickup rings a known distance apart each give a small voltage blip as the bunch passes; a fast oscilloscope shows both blips against time, and speed = distance ÷ delay.",
           f"For a direct check, use a longer gap between the pickups: over {s(D_pick * 100)} cm the delay is {s(D_pick / v0 * 1e9)} ns, easier to read on an oscilloscope than the {s(t * 1e9)} ns spent between the plates."],
  note=f"The electron moves at {sci(beta, 2)} of light speed, so ordinary (non-relativistic) mechanics is accurate here."),

 step_w("Vertical motion: how hard must it be pushed?",
  f"Vertically the electron starts from rest and speeds up steadily, so it rises [[y = ½at²|law]]. It must rise [[h/2 = {s(y_up * 100)} cm|given]] in the [[{sci(t)} s|given]] it spends between the plates. Solving: [[a = 2(h/2)/t² = {sci(a_e)} m/s²|unknown]], about {sci(a_e / g, 2)} times g.",
  r"\law{\tfrac12 a t^2 = \tfrac{h}{2}} \;\Rightarrow\; \unknown{a = \frac{h}{t^2} = \frac{h v_0^2}{L^2}} = " + tex(a_e) + r"\ \text{m/s}^2",
  what_if=[(f"If v₀ were doubled to {sci(2 * v0)} m/s", f"the time would halve, so to rise the same {s(y_up * 100)} cm it would need 4 times the acceleration, {sci(a_2v)} m/s²."),
           (f"If the gap were {s(2 * h * 100)} cm (so it must rise {s(h * 100)} cm)", f"the acceleration needed would double to {sci(a_wide)} m/s²."),
           ("If we forgot the ½ and used y = at²", f"we would get a = {sci(a_e / 2)} m/s², half the true value, and the electron would only rise {s(y_up * 50)} cm.")],
  measure=[f"Put a phosphor screen right at the plates' exit and read the spot's height above the undeflected spot with a ruler ({s(y_up * 100)} cm here); then a = 2y/t².",
           "Move a narrow wire probe across the exit and record, with a picoammeter in its lead, the current it collects; the beam's height is where the current peaks.",
           f"Read the plate voltage on a voltmeter and the exit spot height on the screen for several voltages: the height grows in proportion to the voltage (a = eV/(m_e h)), and reaches {s(y_up * 100)} cm at about {s(V_plates)} V."],
  note="The vertical speed starts at zero because the electron enters parallel to the plates."),

 step_w("Newton's second law gives the field",
  f"The only force that matters is the electric one, so [[eE = m_e a|law]]. Solving for the field: [[E = m_e a/e = {s(E)} N/C|unknown]], pointing [[down|unknown]]. Across the {s(h * 100)} cm gap that is a potential difference of only about [[{s(V_plates)} V|unknown]].",
  r"\law{eE = m_e a} \;\Rightarrow\; \unknown{E = \frac{m_e h v_0^2}{e L^2}} = \frac{(" + tex(me) + r")(" + tex(a_e) + r")}{" + tex(e, 4) + r"} = \hl{" + s(E) + r"\ \text{N/C}}",
  what_if=[(f"If v₀ were doubled to {sci(2 * v0)} m/s", f"the field would have to be 4 times stronger, {s(E_2v)} N/C, because E grows as v₀²."),
           (f"If the field were halved to {s(E / 2)} N/C", f"the electron would rise only {s(y_halfE * 100)} cm and leave {s((y_up - y_halfE) * 100)} cm below the upper plate."),
           (f"If the plates were half as long ({s(L * 50)} cm)", f"the field would have to be 4 times stronger, {s(E_short)} N/C, because E grows as 1/L².")],
  measure=[f"A voltmeter across the plates reads their potential difference, about {s(V_plates)} V; dividing by the gap measured with calipers gives E = V/h = {s(E)} V/m (the same as N/C).",
           f"Raise the plate voltage slowly with a picoammeter in the upper plate's lead: the current, which reads electrons landing on that plate, starts to flow at the voltage where the electrons just stop missing it, about {s(V_plates)} V for a narrow beam entering on the midline.",
           "Map the field with an electric field mill mounted flush in one plate: it reads the field at its face, about " + s(E) + " V/m."],
  note=f"MIT's solution finds E ≈ 364 N/C; ours is {s(E)} N/C. E = m_e h v₀²/(eL²) depends on the square of the speed: faster electrons are harder to steer."),

 step_w("The path and how the electron leaves",
  f"With steady motion along x and steady acceleration along y, the path is a [[parabola|law]]: y = (a/2v₀²)x². At the exit the vertical speed is [[at = {sci(vy_exit)} m/s|unknown]], so it leaves at [[{s(theta)}°|unknown]] above the plates, at {sci(v_exit)} m/s. The field has done work eE·(h/2), raising its energy from {s(KE0_eV)} eV to [[{s(KEx_eV)} eV|unknown]].",
  r"y = \frac{a}{2v_0^2}x^2, \quad \tan\theta = \frac{v_y}{v_0} = \frac{2(h/2)}{L} = " + s(tan_th) + r", \quad \law{\Delta K = eE\cdot\tfrac{h}{2}} = " + s(W_eV) + r"\ \text{eV}",
  what_if=[(f"If a screen stood {s(D_screen * 100)} cm beyond the plates", f"the electron would travel straight after leaving and hit it {s(y_screen * 100)} cm above the undeflected spot: {s(y_up * 100)} cm from inside the plates plus {s(D_screen * tan_th * 100)} cm from its slanted flight."),
           (f"If the gap were {s(2 * h * 100)} cm and the field strong enough to raise the electron {s(h * 100)} cm", f"the exit slope would double to tan θ = {s(2 * tan_th)}, an angle of {s(math.degrees(math.atan(2 * tan_th)))}°."),
           ("If we used the curved path length to compute the work", f"we would get eE × {s(arc * 100)} cm = {s(W_wrong_eV)} eV instead of {s(W_eV)} eV: the force is vertical, so only the {s(y_up * 100)} cm climb counts, not the length along the curve.")],
  measure=[f"Put a phosphor screen {s(D_screen * 100)} cm beyond the plates and read the spot's height with a ruler (expect {s(y_screen * 100)} cm); the angle follows from the extra rise ÷ distance.",
           "Use two thin phosphor-coated meshes a known distance apart beyond the plates; the two spot heights give the slope of the exit line directly.",
           f"Read the plate voltage on a voltmeter ({s(V_plates)} V): the electron climbs from the midline to the upper plate, half-way across a uniform field, so it gains e × ½ × {s(V_plates)} V = {s(W_eV)} eV on top of the {s(KE0_eV)} eV it had from the gun."],
  note="The straight-line extension of the exit path, traced back, crosses y = 0 at the middle of the plates (x = L/2), a general property of a parabola that starts out flat; so on a distant screen the beam looks as if it came straight from the plates' centre. The energy gain is the energy at the moment of leaving the plates: in a real tube the fringing field beyond the exit takes it back if the region beyond is held at the midline's potential, so an analyser far downstream would read the gun energy again."),

 step_w("Swap in a proton",
  f"A proton has charge [[+e|given]], so the same field pushes it [[down|warn]] with the same force eE. But it is [[{s(ratio_m, 4)} times heavier|given]], so its acceleration is only [[{sci(a_p)} m/s²|unknown]]. In the same {sci(t)} s it drops [[{s(abs(y_p) * 1e6)} μm|unknown]], far less than the {s(y_up * 100)} cm to the lower plate, so it [[does not hit|unknown]] either plate: its path curves downward, gently, instead of upward.",
  r"a_p = \frac{eE}{m_p} = " + tex(a_p) + r"\ \text{m/s}^2, \qquad \unknown{y_p = -\tfrac12 a_p t^2 = -\frac{m_e}{m_p}\cdot\frac{h}{2}} = -" + tex(abs(y_p)) + r"\ \text{m}",
  what_if=[(f"If the proton were slowed to {sci(v_p_miss)} m/s", f"it would spend {s(math.sqrt(ratio_m))} times longer between the plates and just miss the lower plate, the mirror image of the electron."),
           (f"If it were an alpha particle (charge +2e, mass {sci(m_alpha)} kg) at the same speed", f"it would drop {s(abs(y_alpha) * 1e6)} μm: twice the charge but {s(r_alpha)} times the mass of a proton."),
           (f"If a detector stood {s(D_far)} m beyond the plates", f"the proton's slight downward slope would carry it {s(y_p_far * 1e3)} mm below the undeflected spot there, which a position-sensitive detector can read.")],
  measure=[f"Use a position-sensitive detector {s(D_far)} m downstream: it reads where each proton lands; switching the field on and off moves the landing spot by about {s(y_p_far * 1e3)} mm.",
           "Reverse the plate voltage: the proton spot moves by the same amount the other way, which separates the field's effect from any misalignment of the beam.",
           "Take the masses from tables based on Penning-trap measurements, which read an ion's cyclotron frequency f = qB/(2πm) in a known magnetic field."],
  note=f"MIT's solution gives −2.73 × 10⁻⁶ m; ours is {sci(y_p)} m. With the more precise proton mass, {sci(mp_precise, 4)} kg, it would be about {s(y_up * me / mp_precise * 1e6)} μm."),

 step_w("Was it fair to ignore gravity?",
  f"Compare accelerations: the electron's is [[{sci(a_e)} m/s²|given]] and the proton's [[{sci(a_p)} m/s²|given]], against [[g = {s(g)} m/s²|given]]. Gravity is [[{sci(r_e)}|warn]] of the electric force on the electron and {sci(r_p)} of that on the proton. In the {sci(t)} s trip it would pull the electron down only [[{sci(sag)} m|unknown]], less than the size of a proton. [[Ignoring gravity is fine.|unknown]]",
  r"\frac{m_e g}{eE} = \frac{g}{a_e} = " + tex(r_e) + r", \quad \frac{m_p g}{eE} = " + tex(r_p) + r", \quad \tfrac12 g t^2 = " + tex(sag) + r"\ \text{m}",
  what_if=[(f"If the field were 1000 times weaker ({s(E_weak, 3)} N/C)", f"the electron's electric acceleration would still be {sci(1 / (1000 * r_e))} times g."),
           ("If we asked what field could just hold an electron up against gravity", f"it would be E = m_e g/e = {sci(E_hold)} N/C, about {sci(E / E_hold, 2)} times weaker than ours."),
           ("If we kept gravity anyway", f"the field needed would change by about 1 part in {sci(1 / r_e, 2)}: invisible in a 3-figure answer.")],
  measure=["Measure g with a pendulum: time many swings with a stopwatch, and g = 4π²ℓ/T² for a pendulum of length ℓ and period T.",
           "Switch the plates off and watch the beam spot on a screen: any drop due to gravity is far too small to see.",
           f"Compare the electron's charge-to-mass ratio, e/m_e = {sci(q_over_m)} C/kg, measured by bending a beam in a known magnetic field (as J. J. Thomson did), with g: it shows why electric forces dominate."],
  note="Gravity matters for electron beams only in extremely weak fields; even then, stray electric fields from surface charges usually win."),
]

exercise(
 "26-electron-between-plates", 26, "Steering an electron between charged plates", "Charged particles in a uniform field: projectile-like motion",
 "8.02X Spring 2005, Problem Set 1, Problem 6 (textbook problem Y&F 21.31)",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/640bb7647f2a69ce330278b2ce565a76_802x_05_pset1.pdf",
 f"Two parallel plates, {s(L * 100)} cm long and {s(h * 100)} cm apart, have a uniform electric field pointing straight down between them and no field outside. An electron flies in exactly halfway between the plates, moving parallel to them at {sci(v0)} m/s, and on its way out it only just clears the upper plate. How strong is the field? If a proton were sent in the same way through the same field, would it hit a plate, and how far up or down would it be when it came out? How do the two paths differ, and was it fair to leave gravity out?",
 [("L", "length of the plates", f"{s(L * 100)} cm"),
  ("h", "gap between the plates", f"{s(h * 100)} cm"),
  ("v₀", "entry speed, parallel to the plates", f"{sci(v0)} m/s"),
  ("e", "elementary charge", f"{sci(e, 4)} C"),
  ("m_e", "electron mass", f"{sci(me)} kg"),
  ("m_p", "proton mass", f"{sci(mp)} kg"),
  ("g", "free-fall acceleration (step 8 comparison)", f"{s(g)} m/s² (our example)")],
 steps,
 r"E = \frac{m_e h v_0^2}{e L^2} \approx " + s(E) + r"\ \text{N/C, downward}; \quad \text{proton: } y_p = -\frac{m_e}{m_p}\frac{h}{2} \approx -" + tex(abs(y_p)) + r"\ \text{m (no hit)}; \quad g \text{ negligible}",
 f"MIT's solution finds t = 1.25 × 10⁻⁸ s and E ≈ 364 N/C, a proton deflection of about −2.73 × 10⁻⁶ m (downward, so it hits neither plate), and accelerations of order 10¹³ m/s² (electron) and 10¹⁰ m/s² (proton), so gravity is negligible. Our {s(E)} N/C, {sci(y_p)} m and the gravity comparison agree; the build confirms the paths with a step-by-step simulation and the energy gain with the work-energy theorem. The exit angle, screen positions and gun voltage are our additions.",
 course="8.02", verified="official",
)
