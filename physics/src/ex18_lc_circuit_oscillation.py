import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Simple Harmonic Motion and Introduction to Problem Solving",
# problem 3 of the video: a capacitor C whose plates are joined by a resistance-free loop of
# inductance L. At t = 0 the plates hold +Q0 and -Q0 and no current flows.
# MIT's result: Q(t) = Q0 cos(w0 t), I(t) = -Q0 w0 sin(w0 t), w0 = 1/sqrt(LC).
# MIT's video is symbolic; the numbers below are ours.
# Sign conventions (ours, same as MIT's): Q = charge on the top plate; I > 0 means current
# flowing through the wire ONTO the top plate, so I = dQ/dt.
# ---------------------------------------------------------------------------
L = 25e-3        # H    a small coil (our example)
C = 0.47e-6      # F    (our example)
V0 = 9.0         # V    capacitor first charged by a 9 V battery (our example)

Q0 = C * V0
w0 = 1 / math.sqrt(L * C)
f0 = w0 / (2 * math.pi)
T = 1 / f0
Imax = Q0 * w0
U0 = Q0 ** 2 / (2 * C)
Q = lambda t: Q0 * math.cos(w0 * t)
I = lambda t: -Q0 * w0 * math.sin(w0 * t)
uC = lambda t: Q(t) ** 2 / (2 * C)
uL = lambda t: 0.5 * L * I(t) ** 2

us = lambda x: x * 1e6
mA = lambda x: x * 1e3
ms = lambda x: x * 1e3

# --- Independent route 1: RK4 simulation of the loop law  L dI/dt = -Q/C,  dQ/dt = I,
# started from Q(0)=Q0, I(0)=0. No cosine or 1/sqrt(LC) used.
def simulate(q0, i0, tmax, R=0.0, n=120000):
    dt = tmax / n; q, i = q0, i0; qs = [q]; is_ = [i]
    dq = lambda q, i: i
    di = lambda q, i: (-q / C - R * i) / L
    for _ in range(n):
        k1q, k1i = dq(q, i), di(q, i)
        k2q, k2i = dq(q + 0.5 * dt * k1q, i + 0.5 * dt * k1i), di(q + 0.5 * dt * k1q, i + 0.5 * dt * k1i)
        k3q, k3i = dq(q + 0.5 * dt * k2q, i + 0.5 * dt * k2i), di(q + 0.5 * dt * k2q, i + 0.5 * dt * k2i)
        k4q, k4i = dq(q + dt * k3q, i + dt * k3i), di(q + dt * k3q, i + dt * k3i)
        q += dt / 6 * (k1q + 2 * k2q + 2 * k3q + k4q)
        i += dt / 6 * (k1i + 2 * k2i + 2 * k3i + k4i)
        qs.append(q); is_.append(i)
    return dt, qs, is_

tsim = 3.0e-3
dt, qs, is_ = simulate(Q0, 0.0, tsim)
for tt in (0.05e-3, 0.17e-3, 0.5e-3, 1.234e-3, 2.9e-3):
    j = round(tt / dt)
    check(round(qs[j] / Q0, 8), round(Q(j * dt) / Q0, 8), f"sim Q({tt}) vs Q0 cos(w0 t)")
    check(round(is_[j] / Imax, 8), round(I(j * dt) / Imax, 8), f"sim I({tt}) vs -Q0 w0 sin(w0 t)")

def downward_crossings(dt, ys):
    out = []
    for j in range(1, len(ys)):
        if ys[j - 1] > 0 >= ys[j]:
            out.append((j - 1 + ys[j - 1] / (ys[j - 1] - ys[j])) * dt)
    return out
cr = downward_crossings(dt, qs)
check(round(cr[1] - cr[0], 10), round(T, 10), "sim period vs 2 pi sqrt(LC)")
check(round(cr[0], 10), round(T / 4, 10), "sim: charge first reaches zero at T/4")
Imax_sim = max(abs(x) for x in is_)
check(round(Imax_sim / Imax, 7), 1.0, "sim peak current vs Q0 w0")
# sign: just after release the current is negative (charge leaves the top plate)
assert is_[10] < 0 and qs[10] < Q0

# --- Independent route 2: energy. Q0^2/2C must equal 1/2 L Imax^2, and uC + uL constant.
check(U0, 0.5 * L * Imax ** 2, "energy: capacitor energy at t=0 equals coil energy at peak current")
for tt in (0.0, 0.1e-3, 0.3e-3, 0.77e-3):
    check(uC(tt) + uL(tt), U0, f"energy constant at t={tt}")
for j in range(0, len(qs), 7919):
    check(qs[j] ** 2 / (2 * C) + 0.5 * L * is_[j] ** 2, U0, "sim energy constant", rel=1e-8)
# also from the battery picture: U0 = 1/2 C V0^2
check(U0, 0.5 * C * V0 ** 2, "U0 = 1/2 C V0^2")

# --- Independent route 3: mechanical analogue m <-> L, k <-> 1/C, x <-> Q
m_eq, k_eq = L, 1 / C
check(math.sqrt(k_eq / m_eq), w0, "spring analogue sqrt(k/m) = 1/sqrt(LC)")

# --- Independent route 4: plug the closed-form answer back into the loop law and the starting state,
# using finite differences (no calculus by hand): Q/C + L Q'' = 0, Q(0) = Q0, Q'(0) = 0, and I = dQ/dt.
h = 1e-8
for tt in (0.0, 0.11e-3, 0.4e-3, 0.9e-3):
    Qpp = (Q(tt + h) - 2 * Q(tt) + Q(tt - h)) / h ** 2
    check(round((Q(tt) / C + L * Qpp) / V0, 5), 0.0, f"plug-back: loop law at t={tt}")
    check(round((Q(tt + h) - Q(tt - h)) / (2 * h) / Imax, 7), round(I(tt) / Imax, 7), f"plug-back: I = dQ/dt at t={tt}")
check(Q(0.0), Q0, "plug-back: Q(0) = Q0")
check(round((Q(h) - Q(-h)) / (2 * h) / Imax, 9), 0.0, "plug-back: I(0) = 0")
# starting rate of change of current, from the loop law, two ways
dIdt0 = -Q0 / (L * C)
check(dIdt0, -V0 / L, "dI/dt at t=0 = -Q0/(LC) = -V0/L")
check(round((is_[1] - is_[0]) / dt / dIdt0, 6), 1.0, "sim: starting dI/dt")

# --- numbers for what-ifs
w0_2C = 1 / math.sqrt(L * 2 * C); f_2C = w0_2C / (2 * math.pi)
f_4L = 1 / (2 * math.pi * math.sqrt(4 * L * C))
check(f_4L, f0 / 2, "4L halves f")
Q0_18 = C * 18.0; Imax_18 = Q0_18 * w0
V_half_time = T / 6                       # cos(w0 t) = 1/2 at w0 t = pi/3
check(Q(V_half_time), Q0 / 2, "charge halves at T/6")
C_10x = 10 * C; f_10C = 1 / (2 * math.pi * math.sqrt(L * C_10x))
# resistance: real coil, R = 20 ohm, underdamped
R = 20.0
gam = R / L
wd = math.sqrt(w0 ** 2 - gam ** 2 / 4)
Qd = lambda t: Q0 * math.exp(-gam * t / 2) * (math.cos(wd * t) + gam / (2 * wd) * math.sin(wd * t))
dtd, qd, _ = simulate(Q0, 0.0, tsim, R=R)
for tt in (0.2e-3, 1.0e-3, 2.5e-3):
    j = round(tt / dtd)
    check(round(qd[j] / Q0, 7), round(Qd(j * dtd) / Q0, 7), f"damped sim vs exact at {tt}")
tau_amp = 2 * L / R                      # amplitude falls by e in this time
n_periods_tau = tau_amp / T
Qfactor = (1 / R) * math.sqrt(L / C)
f_damped = wd / (2 * math.pi)
f_shift_pct = 100 * (1 - wd / w0)
# a sense resistor of 1 ohm
Rs = 1.0; Vs_peak = Imax * Rs
tau_amp_Rs = 2 * L / Rs
# start with a current as well: I(0) = I0
I0b = 20e-3
A_b = math.sqrt(Q0 ** 2 + (I0b / w0) ** 2)
phi_b = math.atan2(-I0b / w0, Q0)       # Q = A cos(w0 t + phi): A cos phi = Q0, -A w0 sin phi = I0
check(A_b * math.cos(phi_b), Q0, "case b: Q(0)"); check(-A_b * w0 * math.sin(phi_b), I0b, "case b: I(0)")
_, qb, _ = simulate(Q0, I0b, T, n=40000)
check(round(max(abs(x) for x in qb) / A_b, 6), 1.0, "case b: sim amplitude")
# charging current scale: time to reach first zero of charge
t_zero = T / 4
# average current during first quarter period: Q0 / (T/4)
I_avg_q = Q0 / t_zero
check(I_avg_q, Imax * 2 / math.pi, "average over a quarter of a sine = 2/pi of the peak")
# energy at T/8: half and half
check(uC(T / 8), uL(T / 8), "energy shared equally at T/8")
f_energy = 2 * f0

# ---------------------------------------------------------------------------
W = [
 # step 1: picture, sign conventions, I = dQ/dt
 [why("Why may we call the top plate's charge Q and count current toward it as positive?",
      "Because the circuit behaves exactly the same whichever plate we call 'top'; only the signs written on paper change. Counting current toward that same plate as positive is a matching free choice, made so that I = dQ/dt carries no minus sign.",
      "The predictions are unchanged because relabelling the plates flips the sign of Q and, since current is counted toward the chosen plate, the sign of I too; the equations we will use (I = dQ/dt and Q/C + L·dI/dt = 0) keep exactly the same form when both signs flip.",
      "Q and I flip together because each is a 'how much, counted in the chosen sense' number: charge on the chosen plate, and charge per second moving toward it.",
      "Such numbers depend on the chosen sense because the real charges and their motion exist before we label them; a sign convention is only a label attached to them.",
      "Attaching labels like this is the same act as choosing which way an x-axis points: a definition, not a fact of nature.",
      root="def-coordinates"),
  why("Why is the current toward the top plate equal to dQ/dt, the rate of change of its charge?",
      "Because the only way charge can arrive at or leave the top plate is through the one wire attached to it; none jumps the gap (the gap is an insulator, here empty space).",
      "So every coulomb per second flowing along that wire onto the plate adds one coulomb per second to the plate's charge, and a negative flow removes charge.",
      "That bookkeeping is exact only if charge is never created or destroyed on the plate: then 'change of charge = charge in − charge out'.",
      "Charge is never created or destroyed on the plate because charge is conserved locally: the charge in any region changes only by the amount that flows across its boundary (the continuity equation), and the plate's only boundary crossing is the wire.",
      "This local form is built into Maxwell's equations (Gauss's law combined with the Ampère–Maxwell law gives exactly the continuity equation), and no experiment has ever seen charge appear or vanish.",
      root="charge-conservation")],
 # step 2: capacitor voltage Q/C and Q0 = C V0
 [why("Why is the voltage across the capacitor proportional to its charge, V = Q/C?",
      "Because doubling the charge on both plates doubles the electric field at every point of the gap, and the voltage (work per coulomb, ∫E·dl across the gap) is that field added up, so it doubles too; the fixed ratio Q/V, set by the plates' shape and spacing, is what we call C.",
      "The field doubles because the doubled charge spreads over the plates in the same pattern as before, only twice as dense, and a pattern with every piece of charge doubled makes twice the field.",
      "The pattern stays the same because the old pattern, doubled, still makes the field inside the metal zero (twice zero is zero), so it is still a valid resting arrangement, and electrostatics allows only one resting arrangement for given charges on given conductors (a uniqueness theorem).",
      "Doubling every piece doubles the field because the field of a set of charges is the sum of the fields of its pieces, each proportional to its own charge (Coulomb's law).",
      "Fields simply add like this because Maxwell's equations are linear in the charges and fields: the sum of two solutions is again a solution.",
      root="superposition"),
  why(f"Why does charging with a {sig(V0)} V battery leave Q₀ = CV₀ = {sig(us(Q0), 3)} µC on the plate?",
      "Because charge keeps flowing onto the plate only while the battery's voltage exceeds the capacitor's, and the capacitor's voltage Q/C rises as charge arrives; the flow stops when Q/C = V₀, that is Q = CV₀.",
      "Charge keeps flowing while the two voltages differ because the difference, V₀ − Q/C, is left over across the (slightly resistive) charging wires, and a voltage across a resistance drives a current through it (Ohm's law).",
      "The leftover voltage is exactly V₀ − Q/C because the voltage changes round any closed loop add to zero (Kirchhoff's loop rule), so whatever the capacitor does not take up must appear across the wires.",
      "The loop rule holds because, while the magnetic flux through the charging loop is not changing appreciably (true as the slow charging finishes), the electric field added up round any closed loop is zero, so voltage is a well-defined 'height' at each point.",
      "That last statement is Faraday's law (one of Maxwell's equations) for the special case of unchanging magnetic flux.",
      root="maxwell")],
 # step 3: the coil / Faraday
 [why("Why does the coil push back against a change of current, with strength L·dI/dt?",
      "Because the push is the electric field added up round the loop, and Faraday's law says that sum is −dΦ/dt, where Φ is the magnetic flux through the loop; with Φ = LI this is −L·dI/dt, and its minus sign is what makes it oppose the change (Lenz's rule).",
      "Φ = LI, flux proportional to current, because the magnetic field at every point is proportional to the current making it, so the flux (field added up over the loop's area) is too; L is the fixed ratio, set by the coil's shape and number of turns.",
      "The field is proportional to the current because the field of a current is the sum of the fields of its little pieces, each proportional to the current in it (Biot–Savart law), so doubling I doubles B everywhere.",
      "The Biot–Savart law is what Maxwell's equations give for slowly changing currents, and because those equations are linear, the fields of the pieces simply add.",
      "Treating the current as slowly changing is fine here: one cycle (about 0.7 ms) is enormously longer than the few nanoseconds light needs to cross a bench-top circuit. Both Faraday's law and this magnetic-field law are parts of Maxwell's equations.",
      root="maxwell"),
  why("Why is the electric field zero inside the resistance-free wire?",
      "Because any field along the wire would push the free charges there, and with nothing slowing them they would shift until their own rearranged charge cancels the field along the wire.",
      "The rearranged charge cancels the field because charges that move pile up as small surface charges whose field points against the push that moved them, and the shifting stops only when the push is gone.",
      "This cancellation keeps up with the circuit because electrons are very light and very numerous: a tiny shift of surface charge is enough, and it happens in about the time light takes to cross the circuit (nanoseconds), far shorter than a 0.7 ms cycle.",
      "'Nothing slowing them' is exactly the zero-resistance assumption: in real copper the electrons keep bumping into vibrating atoms and impurities, so a small field (current density × resistivity) remains to keep the current flowing.",
      "We adopt the perfect-conductor idealisation, as the problem does, to get a clean answer; step 8's what-if shows what a real coil's resistance does.",
      root="model")],
 # step 4: loop law -> equation of motion
 [why("Why does going round the loop give Q/C + L·dI/dt = 0?",
      "Because Faraday's law says the electric field added up round the closed loop (walked in the + current direction) equals −L·dI/dt; the wire, coil turns included, contributes nothing (step 3), so the whole sum is the gap's +Q/C, giving Q/C = −L·dI/dt.",
      "The gap contributes +Q/C because walking in the + direction (along the wire onto the top plate, then across the gap) crosses from the + plate to the − plate, along the field, and the field added up across the gap is the capacitor voltage Q/C.",
      "Walking from the + plate to the − plate goes along the field because the field points the way a positive test charge is pushed: away from the + plate and toward the − plate.",
      "A positive test charge is pushed that way because like charges repel and unlike charges attract (Coulomb's law).",
      "Coulomb's law and Faraday's law are both contained in Maxwell's equations, which hold round any closed loop, including this one.",
      root="maxwell"),
  why("Why does replacing I by dQ/dt turn this into d²Q/dt² = −Q/(LC)?",
      "Because if I = dQ/dt at every instant (step 1), then dI/dt is the rate of change of dQ/dt, which is d²Q/dt²; so the loop law reads Q/C + L·d²Q/dt² = 0, and dividing by the non-zero L and moving Q/(LC) across gives the result.",
      "Taking the rate of change of both sides of I = dQ/dt is allowed because two quantities that are equal at every instant change at the same rate.",
      "They change at the same rate because a rate of change is fixed entirely by the values of a quantity at nearby instants, and the two quantities have the same values at every instant.",
      "A rate of change depends only on those values because the derivative is defined as the limit of (value a moment later − value now) ÷ (that moment), as the moment shrinks to zero.",
      "Limits of expressions that agree for every small moment are equal: this is proved from the definition of a limit.",
      root="math-calculus"),
  why("Why does the minus sign in d²Q/dt² = −Q/(LC) mean the charge oscillates instead of draining away and staying at zero?",
      "Because when Q reaches zero the current is not zero, so charge keeps moving and Q passes through to the other sign instead of stopping; once past zero the push reverses, slows the current and sends the charge back, and the swing repeats.",
      "The current is not zero at Q = 0 because during the whole approach to zero the equation kept making the current grow in the direction of travel: the minus sign makes d²Q/dt² point back toward zero, which is the way Q was heading.",
      "The current kept growing during the approach because its rate of change, dI/dt = −Q/(LC), is set by the capacitor's charge, which keeps the same sign, and so keeps pushing the same way, until Q actually reaches zero.",
      "dI/dt is set by the charge alone because the loop law L·dI/dt = −Q/C (step 4) is the only thing deciding how the current changes; the coil lets current change only gradually, like a flywheel, so it cannot stop dead at Q = 0.",
      "The loop law comes from Faraday's law round the loop with zero field inside the ideal wire; Faraday's law is one of Maxwell's equations.",
      root="maxwell")],
 # step 5: omega0, f, T
 [why(f"Why is the angular frequency ω₀ = 1/√(LC) = {sig(w0, 4)} rad/s?",
      "Because cos(ω₀t) solves d²Q/dt² = −Q/(LC) only if ω₀² = 1/(LC): its second derivative is −ω₀² cos(ω₀t), which must equal −cos(ω₀t)/(LC).",
      "The second derivative of cos(ω₀t) is −ω₀² cos(ω₀t) because each differentiation brings out a factor ω₀ (chain rule) and cos → −sin → −cos gives one overall minus sign.",
      "Each differentiation brings out ω₀ because the inside of the cosine grows at rate ω₀ per second.",
      "The derivative rules for sine and cosine come from the limit definition of the derivative together with sin x / x → 1 for x in radians.",
      "These are results of calculus, proved from the definition of a limit.",
      root="math-calculus"),
  why(f"Why is one full cycle T = 2π√(LC) = {sig(ms(T), 4)} ms long ({sig(f0, 4)} Hz)?",
      f"Because cos(ω₀t) repeats when ω₀t has grown by 2π, which takes T = 2π/ω₀ = 2π√(LC); the frequency, cycles per second, is then 1/T = {sig(f0, 4)} Hz.",
      "The cosine repeats every 2π because it is the horizontal coordinate of a point going round a circle of radius 1, and one full turn brings the point back to its start.",
      "One full turn is 2π radians because the radian measures angle by arc length on a circle of radius 1, and the whole way round is the circumference.",
      "The circumference of a circle of radius 1 is 2π because π is defined as circumference ÷ diameter, and the diameter is 2.",
      "That ratio is the same number π for every circle, so the definition makes sense, because all circles are scaled copies of one another: a theorem of Euclidean geometry.",
      root="math"),
  why("Why does the circuit behave exactly like a mass on a spring, with L playing mass and 1/C playing spring stiffness?",
      "Because the spring's law m·d²x/dt² = −kx and the circuit's law L·d²Q/dt² = −(1/C)·Q have exactly the same form, with Q where x is, L where m is (the coil resists changes of current as a mass resists changes of velocity) and 1/C where k is; so ω₀ = √(k/m) becomes √((1/C)/L) = 1/√(LC).",
      "Same form means same behaviour because whether a curve solves the equation depends only on the equation's form and its numbers, not on what the letters stand for physically.",
      "Same behaviour includes the same timing because the solution is completely fixed by the equation plus two starting values (position and rate), so with matching numbers the two curves are identical.",
      "The solution is completely fixed by those starting values because the equation gives the 'acceleration' from the present position, and the present position and rate then fix both a moment later, step after step, leaving no freedom.",
      "That this step-by-step argument yields exactly one solution is the existence-and-uniqueness theorem for such differential equations.",
      root="math")],
 # step 6: initial conditions
 [why("Why is the current zero at t = 0?",
      "The problem states it: at the start the charge is sitting still on the plates (MIT's set-up). Physically, this is what happens just after a switch closes the loop on a charged capacitor.",
      "Just after the switch closes the current is still zero because the coil does not let current change in zero time.",
      "It cannot change in zero time because a jump in I would need an infinite dI/dt, and the coil would then need an infinite voltage L·dI/dt.",
      "An infinite voltage is impossible here because the only voltage available round the loop is the capacitor's, Q₀/C, which is finite.",
      "The loop law (step 4), which comes from Faraday's law, ties L·dI/dt to that capacitor voltage at every instant.",
      root="maxwell"),
  why("Why does Q(0) = Q₀ with I(0) = 0 force φ = 0 and A = Q₀?",
      "Because the general solution Q = A cos(ω₀t + φ) has current I = −Aω₀ sin(ω₀t + φ), so I(0) = 0 needs sin φ = 0, i.e. φ = 0 or π; and then Q(0) = A cos φ = Q₀.",
      "Choosing φ = 0 gives A = Q₀; choosing φ = π gives A = −Q₀, and −Q₀ cos(ω₀t + π) is exactly the same curve as Q₀ cos(ω₀t), so both choices describe the same motion.",
      "They are the same curve because shifting a cosine by half a cycle (π) flips its sign: cos(x + π) = −cos x.",
      "That identity holds because adding π turns the point on the unit circle half way round, to the diametrically opposite point, whose horizontal coordinate is the negative of the original.",
      "This is a fact of trigonometry, following from the definition of the cosine on the unit circle.",
      root="math"),
  why("Why does a second-order equation need exactly two starting facts (Q₀ and I₀)?",
      "Because the equation fixes only how fast the current changes (dI/dt = −Q/(LC)), not the current itself or the charge; so Q and I at the start must both be supplied, and then they are enough.",
      "They are enough because, given Q and I at one instant, the rules dQ = I·dt and dI = −Q/(LC)·dt give both a tiny time dt later, and repeating builds the whole future: that is exactly what the build's computer simulation does.",
      "This step-by-step future is exact, not just approximate, because as dt shrinks the steps converge to one single curve, so the two starting values fix the true solution.",
      "The steps converge because the rules change smoothly, in simple proportion to Q and I, so the small error made in each step shrinks faster than the number of steps grows.",
      "That such a smooth, proportional rule has exactly one solution for each starting pair (Q₀, I₀) is the existence-and-uniqueness theorem for differential equations (Picard–Lindelöf).",
      root="math")],
 # step 7: current
 [why(f"Why is the peak current Q₀ω₀ = {sig(mA(Imax), 3)} mA?",
      f"Because I(t) = dQ/dt = −Q₀ω₀ sin(ω₀t), and the sine's largest size is 1; so the largest current is Q₀ω₀ = {sig(us(Q0), 3)} µC × {sig(w0, 4)} rad/s = {sig(mA(Imax), 3)} mA.",
      "The derivative of Q₀ cos(ω₀t) is −Q₀ω₀ sin(ω₀t) because differentiating cos gives −sin, and the chain rule multiplies by ω₀, the rate at which the inside ω₀t grows.",
      "The chain rule multiplies by that rate because in a small time dt the inside grows by ω₀·dt, and the cosine changes by (its change per unit of inside) × (how much the inside changed).",
      "cos changes at −sin per unit of its inside because, on a circle of radius 1, the point moves along the arc at one unit of length per radian, at right angles to its radius, so its horizontal coordinate cos θ changes at −sin θ.",
      "That the point moves one unit of arc per radian is the definition of the radian; turning this picture into the derivative uses the limit definition of the derivative, a result of calculus.",
      root="math-calculus"),
  why("Why is the current negative just after t = 0?",
      f"Because I starts at zero and its rate of change starts negative, dI/dt = −Q₀/(LC) = −V₀/L = {sig(dIdt0, 3)} A/s, so a moment later I is below zero: charge is leaving the top plate (in the metal it is really electrons arriving, which has the same effect).",
      "dI/dt starts at −Q₀/(LC) because the loop law says L·dI/dt = −Q/C at every instant (step 4), and at the start Q = +Q₀.",
      "The loop law has that form because Faraday's law makes the field added round the loop equal −L·dI/dt, the ideal wire contributes nothing, and the gap contributes +Q/C.",
      "The gap contributes +Q/C (not −Q/C) because, walking in the + direction, we cross the gap from the + plate to the − plate, along the field, which points the way a positive test charge is pushed.",
      "Faraday's law and the field of the plate charges are both parts of Maxwell's equations.",
      root="maxwell"),
  why(f"Why does the current peak at t = T/4 = {sig(ms(T / 4), 3)} ms, exactly when the capacitor is empty?",
      "Because the current is largest in size at the moment it stops growing, and it stops growing exactly when the capacitor's push on it, Q/C, falls to zero; Q = Q₀ cos(ω₀t) first reaches zero at ω₀t = π/2, that is t = T/4.",
      "It stops growing exactly when the push is zero because the loop law ties its rate of change to the push, L·dI/dt = −Q/C: dI/dt is zero exactly when Q = 0, and changes sign there, so the current turns from growing to shrinking.",
      "The loop law holds at every instant because the field added up round the loop must equal −L·dI/dt (Faraday's law), and only the gap, with +Q/C, contributes to that sum.",
      "Only the gap contributes because inside the ideal, resistance-free wire the field is zero (step 3).",
      "Faraday's law, which forces this sum, is one of Maxwell's equations.",
      root="maxwell")],
 # step 8: energy check
 [why(f"Why is the energy stored in the capacitor Q²/2C ({sig(us(U0), 3)} µJ at the start)?",
      "Because that is the work needed to charge it: moving each small charge dq across the voltage q/C already there costs (q/C)·dq, and adding these up from 0 to Q gives Q²/2C.",
      "The sum is Q²/2C because the voltage grows steadily from 0 to Q/C as the charge builds up, so the average voltage while charging is half the final one, and work = average voltage × total charge = ½(Q/C)·Q.",
      "Each dq costs (q/C)·dq because voltage is defined as work per unit charge, and the voltage across the plates when charge q is on them is q/C (step 2).",
      "The work done charging is stored rather than lost because the electric force is conservative: carrying charge back gets the work back, so the energy is held in the field between the plates.",
      "Energy given to a system that is not lost elsewhere stays in it: conservation of energy.",
      root="energy-conservation"),
  why(f"Why must ½LI²_max equal the starting capacitor energy, so that I_max = Q₀/√(LC) = {sig(mA(Imax), 3)} mA (an independent route to step 7)?",
      "Because at t = T/4 the capacitor is empty, so all of the starting energy Q₀²/2C must then be in the coil as ½LI²; solving ½LI² = Q₀²/2C gives I = Q₀/√(LC).",
      "All of it must be there because the total ½LI² + Q²/2C cannot change: the circuit has no resistance to turn energy into heat (and we neglect radiation).",
      "These two terms are the only places energy can sit in the ideal loop: the capacitor's electric field holds Q²/2C, and the coil's magnetic field holds ½LI², the work ∫(L·dI/dt)·I dt needed to build up current I against its push-back; the ideal wire holds and loses none.",
      "With nowhere else to go, the total cannot change because energy cannot be created or destroyed, only moved between the electric field of the capacitor and the magnetic field of the coil.",
      "That is conservation of energy, which holds because the laws of physics do not change with time.",
      root="energy-conservation"),
  why(f"Why does the energy slosh between capacitor and coil at {sig(f_energy, 4)} Hz, twice the charge's frequency?",
      "Because each energy depends on the square of a sine wave, cos² or sin², and squaring a sine wave makes it repeat twice as often: the capacitor is full at both Q = +Q₀ and Q = −Q₀, twice per cycle, since energy does not care about the sign of the charge.",
      "Squaring doubles the frequency because cos²x = ½(1 + cos 2x): the squared wave is a constant plus a cosine of twice the angle.",
      "That identity follows from the double-angle formula cos 2x = cos²x − sin²x together with sin²x + cos²x = 1.",
      "The double-angle formula is the angle-addition formula cos(a + b) = cos a cos b − sin a sin b with a = b = x.",
      "The angle-addition formula and sin² + cos² = 1 follow from the definitions of sine and cosine on the unit circle (rotation and Pythagoras).",
      root="math")],
]
_W = iter(W)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)

steps = [
 step_w("Picture the circuit and choose signs",
  f"A capacitor (two metal plates, [[C = {sig(us(C), 2)} µF|given]]) is joined into a loop by a resistance-free wire with a coil of [[L = {sig(ms(L), 2)} mH|given]]. We call the charge on the top plate [[Q|unknown]] (the bottom plate then holds −Q) and count current as [[positive when it flows onto the top plate|law]]. With that choice, the current is just the rate of change of Q: I = dQ/dt.",
  r"\unknown{Q(t)} = \text{charge on top plate}, \qquad \law{I = \frac{dQ}{dt}}",
  what_if=[("If we counted current toward the bottom plate as positive", "we would have I = −dQ/dt; every current in this walkthrough flips sign, but the charges flow exactly the same way and every frequency is unchanged."),
           ("If some charge could leak across the gap", "I would no longer equal dQ/dt, because charge would reach the bottom plate without passing through the coil; a leaky capacitor acts like a resistor in parallel and drains energy.")],
  measure=["An LCR meter clipped across the capacitor (removed from the circuit) reads C: it applies a small AC test voltage, usually at 1 kHz, and computes C from the current that flows.",
           "The same LCR meter across the coil reads L (and its small resistance R).",
           "A multimeter's capacitance mode also reads C, by timing how fast it charges the capacitor with a known current."],
  note="Model: ideal capacitor (no leakage), wire and coil with zero resistance, and no energy lost as radio waves. MIT's video uses the loop's own inductance; a coil just makes L bigger and easier to measure."),

 step_w("The capacitor's push: V = Q/C",
  f"The capacitor's voltage is [[proportional to its charge|law]], V = Q/C. Charged first by a [[{sig(V0)} V battery|given]] (our example), it starts with [[Q₀ = CV₀ = {sig(us(Q0), 3)} µC|given]] on the top plate. At that moment the + plate is {sig(V0)} V above the − plate, ready to push charge round the loop.",
  r"V_C = \frac{Q}{C}, \qquad \given{Q_0} = C V_0 = " + sig(us(Q0), 3) + r"\ \mu\text{C}",
  what_if=[("If we charged it to 18 V", f"Q₀ doubles to {sig(us(Q0_18), 3)} µC, because Q is proportional to V for a fixed C."),
           (f"If C were 10× larger ({sig(us(C_10x), 2)} µF)", f"the same {sig(V0)} V would store 10× the charge, {sig(us(10 * Q0), 3)} µC.")],
  measure=[f"A multimeter on DC volts across the plates reads the potential difference between its probes: {sig(V0)} V just before the switch closes (its ~10 MΩ input slowly drains the charge, so read it quickly).",
           "An oscilloscope probe across the capacitor shows that same voltage as a trace against time; Q follows as C × the reading.",
           "An electrometer in coulomb (charge) mode connected across the charged capacitor reads the stored charge directly: its input soaks up the charge that flows out, so this test empties the capacitor and is done separately."],
  note="V = Q/C holds for any fixed capacitor; C depends only on plate size, spacing and the insulator between them."),

 step_w("The coil's push back: Faraday's law",
  "Current through the coil makes a [[magnetic flux|law]] Φ = LI through it. When the current changes, the flux changes, and by [[Faraday's law|law]] that makes an electric field circle the loop, adding up to −dΦ/dt = −L dI/dt. Inside the [[resistance-free wire|warn]] the electric field is zero, so the only place the field adds up to something is the gap between the plates.",
  r"\law{\oint \vec E\cdot d\vec l = -\frac{d\Phi}{dt} = -L\,\frac{dI}{dt}}, \qquad \vec E = 0 \text{ inside the wire}",
  what_if=[(f"If the current changed by 1 mA every microsecond", f"the coil would push back with L·dI/dt = {sig(L * 1e-3 / 1e-6, 3)} V, which is why current in a coil cannot be switched instantly."),
           ("If the coil had an iron core", "L would be many times bigger (iron concentrates the flux), so the same change in current would produce a much bigger push back; the iron also adds some losses.")],
  measure=["An LCR meter reads L: it drives a small AC current at a known frequency and measures the voltage across the coil, which is about ωL × current for a low-resistance coil.",
           "A search coil (a few turns of wire) placed next to the coil, connected to an oscilloscope, shows a voltage proportional to the rate of change of the coil's magnetic flux, so it reads dΦ/dt, not Φ.",
           f"A Hall-effect probe held at the coil's end reads the magnetic field itself, which is proportional to I. A phone's magnetometer app can do this only for a steady (DC) test current: it samples at most a few hundred times per second, far too slowly to follow a {sig(f0, 4)} Hz swing."],
  note="Zero field in the wire is the 'superconducting' idealisation; with real wire resistance R there is an extra IR term (see step 8)."),

 step_w("Go round the loop: the equation for Q",
  f"Walking round the loop in the + direction, the field adds up to +Q/C across the gap and to [[zero in the wire|warn]]. Faraday's law sets this equal to −L dI/dt. With [[I = dQ/dt|law]], dI/dt is d²Q/dt², so d²Q/dt² = −Q/(LC). The [[minus sign|warn]] means the charge is always driven back toward zero, the signature of an oscillation. Here 1/(LC) = {sig(1e-7 / (L * C), 4)} × 10⁷ s⁻².",
  r"\frac{Q}{C} = -L\frac{dI}{dt} \;\Rightarrow\; \hl{\frac{d^2Q}{dt^2} = -\frac{1}{LC}\,Q}",
  what_if=[("If we had walked the loop the other way", "the gap term becomes −Q/C and the flux term changes sign too (the loop's normal flips); the same equation d²Q/dt² = −Q/LC comes out."),
           ("If the sign were + instead of −", "Q would grow or decay exponentially instead of swinging; no real LC circuit does that, so a wrong sign here shows up immediately.")],
  measure=[f"An oscilloscope across the capacitor shows V_C(t) = Q/C swinging between +{sig(V0)} V and −{sig(V0)} V; its curvature (second derivative) is always opposite in sign to its value, as the equation says.",
           "A second scope channel across a 1 Ω sense resistor in the loop shows I(t) as a voltage (1 mV per mA); its slope at each instant, times L, matches minus the capacitor voltage."],
  note="This is exact for the ideal model. It is the same equation as a mass on a spring, with Q in place of position."),

 step_w("Read off the frequency",
  f"The equation is the spring equation with L as the mass and 1/C as the stiffness, so the charge swings at [[ω₀ = 1/√(LC) = {sig(w0, 4)} rad/s|unknown]]. One full cycle takes [[T = 2π√(LC) = {sig(ms(T), 4)} ms|unknown]], a frequency of [[{sig(f0, 4)} Hz]], in the range of frequencies our ears can hear.",
  r"\unknown{\omega_0 = \frac{1}{\sqrt{LC}}} = " + sig(w0, 4) + r"\ \tfrac{\text{rad}}{\text{s}}, \quad \unknown{T = 2\pi\sqrt{LC}} = " + sig(ms(T), 4) + r"\ \text{ms}",
  what_if=[("If C were doubled", f"f drops by √2 to {sig(f_2C, 4)} Hz: a bigger capacitor takes longer to fill and empty."),
           ("If L were 4× larger", f"f halves to {sig(f_4L, 4)} Hz: the coil's greater 'inertia' slows the sloshing."),
           ("If we charged to 18 V instead of 9 V", f"the frequency stays {sig(f0, 4)} Hz: like a spring, the period does not depend on how big the swing is.")],
  measure=[f"Oscilloscope across the capacitor: read the time between successive peaks, {sig(ms(T), 3)} ms; most scopes also display the frequency, computed from that period.",
           "A frequency counter connected across the capacitor counts zero-crossings per second and reads f directly.",
           "A small pickup coil near the circuit, plugged into a phone or laptop microphone input with a spectrum-analyser app, shows a peak at f (the coil turns the changing magnetic field into a voltage at the same frequency)."],
  note="The ideal formula; a real coil's resistance lowers the frequency very slightly (step 8)."),

 step_w("Fit the solution to the starting state",
  f"The general solution is Q = A cos(ω₀t + φ). At t = 0 the current is [[zero|given]], which forces φ = 0 (φ = π gives the same curve), and the charge is [[Q₀|given]], which forces A = Q₀. So [[Q(t) = Q₀ cos(ω₀t)|unknown]] = {sig(us(Q0), 3)} µC × cos({sig(w0, 4)} t). The charge on the top plate falls to half after T/6 = {sig(ms(V_half_time), 3)} ms and to zero after T/4.",
  r"I(0)=0\Rightarrow\varphi=0,\quad Q(0)=Q_0\Rightarrow A=Q_0 \;\Rightarrow\; \hl{Q(t) = Q_0\cos(\omega_0 t)}",
  what_if=[(f"If the current were already {sig(mA(I0b), 2)} mA (onto the top plate) at t = 0", f"the swing grows to A = √(Q₀² + (I₀/ω₀)²) = {sig(us(A_b), 3)} µC and the cosine is shifted by φ = {sig(phi_b, 3)} rad; the frequency is unchanged."),
           ("If we started with the capacitor empty but a current flowing", "Q would be a sine instead of a cosine: Q = (I₀/ω₀) sin(ω₀t), starting in the middle of the swing instead of at the edge.")],
  measure=["Oscilloscope set to single-shot trigger on the switch closing: the capacitor trace starts at its maximum and follows a cosine.",
           f"Read the trace at T/6 = {sig(ms(V_half_time), 3)} ms: the voltage should be half its starting value, {sig(V0 / 2)} V.",
           "A data-acquisition card logging V_C at 100 kHz or more gives the curve point by point, to fit A and φ."],
  note=f"A mechanical switch can bounce for a millisecond or more, longer than a whole {sig(ms(T), 3)} ms cycle here, which would spoil the start of the trace; a transistor or mercury-wetted relay switch closes cleanly."),

 step_w("The current: how fast charge moves round",
  f"Differentiating Q gives the current: [[I(t) = −Q₀ω₀ sin(ω₀t)|unknown]]. It is [[negative|warn]] at first: positive charge leaves the top plate. Its peak size is [[Q₀ω₀ = {sig(mA(Imax), 3)} mA|unknown]], reached at T/4 = {sig(ms(T / 4), 3)} ms, exactly when the capacitor is empty. The current then keeps flowing, charging the plates the other way round.",
  r"\hl{I(t) = \frac{dQ}{dt} = -Q_0\,\omega_0\,\sin(\omega_0 t)}, \qquad |I|_\text{max} = Q_0\omega_0 = " + sig(mA(Imax), 3) + r"\ \text{mA}",
  what_if=[("If L were 4× larger", f"ω₀ halves, so the peak current halves to {sig(mA(Imax / 2), 3)} mA: the same charge moves round half as fast."),
           ("If we charged to 18 V", f"the peak current doubles to {sig(mA(Imax_18), 3)} mA, while the timing stays the same."),
           ("If we compared with the average current over the first quarter cycle", f"Q₀ ÷ (T/4) = {sig(mA(I_avg_q), 3)} mA, which is 2/π of the peak, as it must be for a sine.")],
  measure=[f"A 1 Ω sense resistor in the loop with an oscilloscope across it: the trace is I × 1 Ω, peaking at {sig(1000 * Vs_peak, 3)} mV (it also adds a little damping).",
           "A clamp-on Hall-effect current probe connected to the oscilloscope reads the current through its jaws as a voltage, without breaking the circuit.",
           "Comparing scope channels: each peak of the current trace (in size) comes a quarter period after a peak of the capacitor-voltage trace, exactly where the capacitor voltage crosses zero; with the sense resistor wired to read I as defined here, the current trace first swings negative."],
  note="A multimeter on AC amps would show the RMS value, peak ÷ √2, and many cheap meters are inaccurate at kHz frequencies; use a scope."),

 step_w("Check with energy, and with a simulation",
  f"At the start all the energy is in the capacitor, [[Q₀²/2C = {sig(us(U0), 3)} µJ|given]]. A quarter cycle later it is all in the coil, ½LI²_max, which gives I_max = Q₀/√(LC) = [[{sig(mA(Imax), 3)} mA|unknown]], the same as step 7. The total stays constant at every moment, and the energy sloshes at {sig(f_energy, 4)} Hz, twice the charge's frequency. A computer simulation of the loop law, step by tiny step, reproduces Q(t), I(t) and the period.",
  r"\frac{Q^2}{2C} + \frac12 L I^2 = \frac{Q_0^2}{2C} = " + sig(us(U0), 3) + r"\ \mu\text{J} \;\Rightarrow\; I_\text{max} = \frac{Q_0}{\sqrt{LC}}",
  what_if=[(f"If the coil had R = {sig(R)} Ω of wire resistance", f"the swing dies away: its amplitude falls by a factor e every 2L/R = {sig(ms(tau_amp), 3)} ms (about {sig(n_periods_tau, 2)} cycles), and the frequency drops only {sig(f_shift_pct, 2)}% to {sig(f_damped, 5)} Hz (quality factor √(L/C)/R = {sig(Qfactor, 3)})."),
           ("At t = T/8", f"the energy is split exactly in half, {sig(us(uC(T / 8)), 3)} µJ in the capacitor and {sig(us(uL(T / 8)), 3)} µJ in the coil."),
           ("If we forgot the coil's energy", "the capacitor's energy would seem to vanish at T/4, an obvious violation of energy conservation; the coil's magnetic field is where it went.")],
  measure=["Oscilloscope with two channels (capacitor voltage, and sense-resistor current): compute ½CV² + ½LI² from the two traces at several times; it stays nearly constant, slowly falling because of real resistance.",
           "An oscilloscope trace over many cycles shows the decaying envelope of a real circuit; the time for the peaks to fall by a factor e (to 37%) gives 2L/R.",
           "A circuit simulator (e.g. SPICE) with the measured L, C and coil resistance predicts the same trace to compare with."],
  note="Ideal model: no resistance and no radiation. Real circuits lose energy as heat in the wire (and a tiny amount as radio waves), so the oscillation slowly dies away."),
]

exercise(
 "18-lc-circuit-oscillation", 18, "Charge sloshing in an LC circuit", "LC circuit as a harmonic oscillator",
 "RES.8-005 Fall 2012, Simple Harmonic Motion and Introduction to Problem Solving (problem 3)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/simple-harmonic-motion-and-introduction-to-problem-solving-1/",
 "A capacitor C has its two plates connected to each other through a loop of wire that has inductance L but no resistance. To begin with, one plate carries +Q₀, the other −Q₀, and nothing is flowing. Work out how the charge on the plates and the current round the loop vary with time from then on.",
 [("C", "capacitance", f"{sig(us(C), 2)} µF (our example)"),
  ("L", "inductance of the loop (a coil)", f"{sig(ms(L), 2)} mH (our example)"),
  ("V₀", "starting capacitor voltage", f"{sig(V0)} V (our example), so Q₀ = CV₀ = {sig(us(Q0), 3)} µC"),
  ("I₀", "starting current", "0")],
 steps,
 r"Q(t) = Q_0\cos(\omega_0 t),\quad I(t) = -Q_0\omega_0\sin(\omega_0 t),\quad \omega_0=\frac{1}{\sqrt{LC}},\quad T = 2\pi\sqrt{LC} = " + sig(ms(T), 3) + r"\ \text{ms}",
 "MIT's video reaches the same result: the charge obeys d²Q/dt² = −Q/(LC), so with zero starting current Q(t) = Q₀ cos(ω₀t) and I(t) = −Q₀ω₀ sin(ω₀t), with ω₀ = 1/√(LC). The numbers are our own example; the build checks the result with a step-by-step simulation of the loop law and with energy conservation.",
 course="8.03", verified="official",
)
