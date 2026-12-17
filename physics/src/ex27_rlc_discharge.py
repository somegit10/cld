import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Harmonic Oscillators with Damping", Problems page, problem 2.
# A capacitor C holding charge Q0 is connected through an inductor L and a resistor R;
# the switch closes at t = 0. (a) For which R does Q later reverse sign? (b) Q(t), I(t).
# (c) R such that the energy is 1/e of its start value after 10 cycles.
# MIT's answers: (a) R < 2 sqrt(L/C) (underdamped);
#   (b) Q = Q0 e^{-gt/2}[cos w't + (g/2w') sin w't], I = Q0 (w0^2/w') e^{-gt/2} sin w't,
#       g = R/L, w0^2 = 1/LC, w'^2 = w0^2 - g^2/4;
#   (c) R = sqrt(L/C)/(20 pi).
# MIT's I is positive for sin > 0, so its current is counted as flowing OUT of the plate
# that started positive: I = -dQ/dt. We use the same convention.
# The problem is symbolic; all numbers below are ours.
# ---------------------------------------------------------------------------
L = 10e-3        # H   (our example)
C = 1.0e-6       # F   (our example)
V0 = 10.0        # V   capacitor charged to 10 V first (our example)
R = 20.0         # ohm example resistance for parts (a), (b) (our example)

Q0 = C * V0
w0 = 1 / math.sqrt(L * C)
f0 = w0 / (2 * math.pi)
Z = math.sqrt(L / C)              # characteristic resistance sqrt(L/C)
Rcrit = 2 * Z
E0 = Q0 ** 2 / (2 * C)

def params(R):
    g = R / L
    wp = math.sqrt(w0 ** 2 - g ** 2 / 4)
    return g, wp

g, wp = params(R)
Tp = 2 * math.pi / wp
Qf = lambda t, g=g, wp=wp: Q0 * math.exp(-g * t / 2) * (math.cos(wp * t) + g / (2 * wp) * math.sin(wp * t))
If = lambda t, g=g, wp=wp: Q0 * w0 ** 2 / wp * math.exp(-g * t / 2) * math.sin(wp * t)
Ef = lambda t: Qf(t) ** 2 / (2 * C) + 0.5 * L * If(t) ** 2

us = lambda x: x * 1e6
mA = lambda x: x * 1e3
ms = lambda x: x * 1e3

# --- Independent route: RK4 simulation of  Q/C = L dI/dt + R I,  dQ/dt = -I,
# from Q(0)=Q0, I(0)=0. No exponentials, cosines or omega' used.
def simulate(Rv, tmax, n=200000, q0=Q0, i0=0.0):
    dt = tmax / n; q, i = q0, i0; qs = [q]; is_ = [i]
    dq = lambda q, i: -i
    di = lambda q, i: (q / C - Rv * i) / L
    for _ in range(n):
        k1q, k1i = dq(q, i), di(q, i)
        k2q, k2i = dq(q + .5 * dt * k1q, i + .5 * dt * k1i), di(q + .5 * dt * k1q, i + .5 * dt * k1i)
        k3q, k3i = dq(q + .5 * dt * k2q, i + .5 * dt * k2i), di(q + .5 * dt * k2q, i + .5 * dt * k2i)
        k4q, k4i = dq(q + dt * k3q, i + dt * k3i), di(q + dt * k3q, i + dt * k3i)
        q += dt / 6 * (k1q + 2 * k2q + 2 * k3q + k4q)
        i += dt / 6 * (k1i + 2 * k2i + 2 * k3i + k4i)
        qs.append(q); is_.append(i)
    return dt, qs, is_

tsim = 5e-3
dt, qs, is_ = simulate(R, tsim)
for tt in (0.07e-3, 0.31e-3, 1.0e-3, 2.47e-3, 4.9e-3):
    j = round(tt / dt)
    check(round(qs[j] / Q0, 7), round(Qf(j * dt) / Q0, 7), f"sim Q({tt}) vs formula")
    check(round(is_[j] / (Q0 * w0), 7), round(If(j * dt) / (Q0 * w0), 7), f"sim I({tt}) vs formula")
# energy bookkeeping: E0 - E(t) = integral of I^2 R dt (trapezoid on the simulation)
heat = sum(0.5 * (is_[j] ** 2 + is_[j + 1] ** 2) * R * dt for j in range(len(is_) - 1))
Eend = qs[-1] ** 2 / (2 * C) + 0.5 * L * is_[-1] ** 2
check(round((E0 - Eend) / E0, 6), round(heat / E0, 6), "energy lost = heat in resistor")

# first time Q crosses zero (part a): formula vs simulation
t_zero = (math.pi - math.atan(2 * wp / g)) / wp
jz = next(j for j in range(1, len(qs)) if qs[j - 1] > 0 >= qs[j])
t_zero_sim = (jz - 1 + qs[jz - 1] / (qs[jz - 1] - qs[jz])) * dt
check(round(t_zero_sim * 1e6, 3), round(t_zero * 1e6, 3), "first zero of Q")
# undamped first zero for comparison (quarter period)
t_zero_lc = (math.pi / 2) / w0

# most negative charge in the first swing (Q reverses sign): at t = T'/2, sin=0, cos=-1
Q_half = Qf(Tp / 2)
check(Q_half / Q0, -math.exp(-g * Tp / 4), "Q at half a cycle = -Q0 e^{-g T'/4}")

# overdamped and critical: no sign change (simulate, and use closed forms)
R_over = 300.0
dto, qo, _ = simulate(R_over, 5e-3)
assert min(qo) > 0, "overdamped charge must never reverse"
dtc, qc, _ = simulate(Rcrit, 5e-3)
assert min(qc) > 0, "critically damped charge must never reverse"
s1 = -R_over / (2 * L) + math.sqrt((R_over / (2 * L)) ** 2 - w0 ** 2)
s2 = -R_over / (2 * L) - math.sqrt((R_over / (2 * L)) ** 2 - w0 ** 2)
Qover = lambda t: Q0 * (s1 * math.exp(s2 * t) - s2 * math.exp(s1 * t)) / (s1 - s2)
j = round(1e-3 / dto)
check(round(qo[j] / Q0, 7), round(Qover(j * dto) / Q0, 7), "overdamped closed form vs sim")
# slightly below critical: rings, so it does cross zero
dtn, qn, _ = simulate(0.9 * Rcrit, 5e-3)
assert min(qn) < 0, "underdamped (R = 0.9 Rcrit) charge must reverse"
Qmin_09 = min(qn)
g09, wp09 = params(0.9 * Rcrit)
check(round(Qmin_09 / Q0, 6), round(-math.exp(-g09 * math.pi / (2 * wp09)), 6), "deepest dip at R = 0.9 Rcrit")

# roots of the characteristic equation, checked by substitution
for (Rv, lab) in ((R, "underdamped"), (R_over, "overdamped")):
    gv = Rv / L
    disc = complex(gv ** 2 / 4 - w0 ** 2) ** 0.5
    for s in (-gv / 2 + disc, -gv / 2 - disc):
        res = s * s + gv * s + w0 ** 2
        check(abs(res) / w0 ** 2 + 1, 1.0, f"root satisfies s^2+gs+w0^2=0 ({lab})")

# peak current (part b) from the simulation vs formula maximum
Imax_sim = max(is_)
t_peak = math.atan(2 * wp / g) / wp          # dI/dt = 0: tan(w't) = 2w'/g
check(round(Imax_sim / (Q0 * w0), 5), round(If(t_peak) / (Q0 * w0), 5), "peak current")
Ilc = Q0 * w0                                 # undamped peak current

# energy at whole cycles (part c): E(nT') = E0 e^{-g n T'} exactly
for n in (1, 3, 7):
    jn = n * Tp / dt
    # interpolate simulated energy at t = n T'
    j0 = int(jn); fr = jn - j0
    En = lambda k: qs[k] ** 2 / (2 * C) + 0.5 * L * is_[k] ** 2
    Esim = En(j0) * (1 - fr) + En(j0 + 1) * fr
    check(round(Esim / E0, 6), round(math.exp(-g * n * Tp), 6), f"E({n}T') = E0 e^(-g n T')")

# part (c): R for energy 1/e after 10 cycles
R_mit = Z / (20 * math.pi)                        # MIT's (weak-damping) answer
R_ex = Z / math.sqrt(400 * math.pi ** 2 + 0.25)   # exact: g * 10 * 2pi/w' = 1
gc, wpc = params(R_ex)
check(gc * 10 * 2 * math.pi / wpc, 1.0, "exact R gives g*10T' = 1")
rel_diff = R_mit / R_ex - 1
Qfac = w0 / (R_mit / L)                           # quality factor w0/gamma = 20 pi
check(Qfac, 20 * math.pi, "Q-factor = 20 pi")
# simulate with R_mit: energy after 10 cycles of T'
gm, wpm = params(R_mit); Tm = 2 * math.pi / wpm
dtm, qm, im = simulate(R_mit, 10 * Tm, n=400000)
E10 = qm[-1] ** 2 / (2 * C) + 0.5 * L * im[-1] ** 2
check(round(E10 / E0, 4), round(math.exp(-1), 4), "energy after 10 cycles = 1/e (sim, MIT's R)")
# what-ifs for part (c)
gd, wpd = params(2 * R_mit)
E10_double = math.exp(-gd * 10 * 2 * math.pi / wpd)  # doubled R, 10 of its own cycles (exact at whole cycles)
check(round(E10_double, 3), round(math.exp(-2), 3), "doubled R leaves about e^-2")
R_100 = Z / (40 * math.pi)                            # 1/e after 20 cycles
# per-cycle energy loss fraction
loss_per_cycle = 1 - math.exp(-0.1)
V_after10 = V0 * math.exp(-0.5)                      # peak capacitor voltage after 10 cycles

# numbers for other what-ifs
g40, wp40 = params(40.0)
L2 = 2 * L
Zl2 = math.sqrt(L2 / C)
w0_C4 = 1 / math.sqrt(L * 4 * C)
gamma_txt = sig(g)

# ---------------------------------------------------------------------------
W = [
 # step 1: the circuit and the sign conventions
 [why("Why do we have to say which plate Q belongs to and which way I counts as positive?",
      "Because the problem's answers, Q(t) and I(t), are signed numbers, and a sign means nothing until we say what 'positive' refers to.",
      "The two plates always carry equal and opposite charges, so 'the charge on the capacitor' could mean +Q₀ or −Q₀ depending on which plate we pick.",
      "A current is charge moving around the loop, and it can move one way or the other, so its sign likewise depends on which way we call positive.",
      "Nature does not label plates or directions; those labels are bookkeeping that we add.",
      "Any choice gives the same physical prediction (which plate is positive at a given moment, which way the charge actually flows); only the signs written on paper change.",
      root="def-coordinates"),
  why("Why is I = −dQ/dt with our choice, and not +dQ/dt?",
      "We count I positive when charge flows out of the top plate into the wire.",
      "Charge that flows out of the top plate is no longer on it, so a positive I makes Q go down.",
      "Each second the top plate loses exactly I coulombs, so its charge changes at the rate −I: dQ/dt = −I.",
      "The plate loses exactly what flows away because charge does not appear or vanish on the plate; it can only move along the wire.",
      "No charge crosses the gap between the plates (the gap is an insulator), so the wire is the only way on or off.",
      "That charge is never created or destroyed is the law of charge conservation.",
      root="charge-conservation"),
  why("Why is the current zero at the instant the switch closes?",
      "Before the switch closes no current flows (the circuit is open), and the inductor does not let the current jump.",
      "A jump in current would mean an infinite rate of change, dI/dt → ∞, at that instant.",
      "The coil answers any change in current with a voltage L·dI/dt across it, so an infinite dI/dt would need an infinite voltage, but the only source in the loop is the capacitor, whose voltage Q₀/C is finite.",
      "The coil's voltage is L·dI/dt because its own current sends a magnetic flux Φ = L·I through its turns, so a changing current means a changing flux.",
      "A changing magnetic flux through a loop of wire induces a voltage around it equal to the rate of change of the flux (Faraday's law).",
      "Faraday's law is one of Maxwell's equations.",
      root="maxwell")],
 # step 2: the loop equation
 [why("Why is the capacitor's voltage Q/C?",
      "Because the charge on the plates makes an electric field in the gap, and the voltage is that field added up along a path from one plate to the other (for flat parallel plates, simply field × gap width).",
      "The field is proportional to the charge: double the charge on each plate and the field doubles everywhere.",
      "It is proportional because Maxwell's equations are linear: doubling every charge doubles the field that satisfies them, and on conducting plates the charge spreads in the same pattern, just twice as dense.",
      "So the voltage is proportional to Q; the constant of proportionality is written 1/C, which defines the capacitance C.",
      "C depends only on the geometry and the insulator (plate area, gap, material), not on Q, so V = Q/C holds at every instant.",
      root="maxwell"),
  why("Why is the coil's voltage L·dI/dt?",
      "Because the coil's magnetic flux is proportional to its current, Φ = L·I, and the induced voltage equals the rate of change of that flux.",
      "The flux is proportional to the current because the magnetic field made by a current is proportional to it (Ampère's law), and with no iron core to saturate nothing breaks that proportionality.",
      "So the rate of change of flux is L times the rate of change of current: dΦ/dt = L·dI/dt.",
      "The induced voltage equals dΦ/dt by Faraday's law, and its sign (Lenz's rule) is the one that opposes the change in current.",
      "Faraday's law is one of Maxwell's equations.",
      root="maxwell"),
  why("Why is the resistor's voltage I·R?",
      "Because in an ordinary resistor the current is proportional to the voltage across it, and R is the name for the ratio V/I (Ohm's law).",
      "The current is proportional to the voltage because the field from the voltage gives the electrons a drift speed proportional to the field.",
      "The drift speed is proportional to the field because the electrons keep scattering off vibrating atoms and impurities, losing their extra speed every tiny fraction of a nanosecond, so the field only adds a small steady drift.",
      "This proportionality holds for metals at steady temperature but fails for diodes, very hot wires or extreme fields, so it is a material model, not a law of nature.",
      "Here we assume R stays constant even as the current changes.",
      root="model"),
  why("Why must the capacitor's voltage equal the voltage across the coil plus the resistor?",
      "Because walking once around the closed loop, the rise across the capacitor (Q/C) must be used up exactly by the drops across the coil and the resistor, bringing you back to the potential you started from (Kirchhoff's loop rule).",
      "You return to the same potential because, in the wires, the resistor and the capacitor gap, the electric field has (to an excellent approximation) no swirl, and a swirl-free field adds up to zero around any closed path.",
      "There is no swirl there because a swirling electric field is made only by a changing magnetic flux (Faraday's law), and almost all of this circuit's changing flux is inside the coil, whose swirl we already count as its voltage L·dI/dt.",
      f"Almost all the flux is in the coil because its many tightly wound turns give it far more self-inductance ({sig(ms(L))} mH here) than the rest of the loop (a short wire loop has well under a microhenry).",
      "Many turns help twice over: N turns carrying the current make about N times the field, and that field threads all N turns, so the flux linkage, and with it the inductance, grows like N² (Ampère's law for the field, Faraday's law for the voltage).",
      "Ampère's and Faraday's laws are both part of Maxwell's equations.",
      root="maxwell")],
 # step 3: energy view
 [why("Why does the stored energy fall at exactly the rate I²R?",
      "Because the stored energy can only fall by as much as leaves the circuit, and the only exit is heat in the resistor, made at the rate I²R.",
      "The resistor is the only exit because the ideal capacitor and coil only store energy and hand it back, there is no source in the loop, and at these low frequencies the loop radiates a negligible amount (step 2's note).",
      "The resistor's heating rate is I²R because its power is (voltage across it) × (current) = (IR) × I.",
      "Power is voltage times current because voltage is the energy each coulomb gives up crossing the part, and current is the number of coulombs crossing per second.",
      "In a resistor that energy ends up as heat because the electrons, pushed by the field, keep colliding with the atoms and hand them the energy as random vibration.",
      "None of it vanishes: stored energy plus heat stays constant, because energy is conserved.",
      root="energy-conservation"),
  why("Why is the energy stored in the capacitor Q²/2C and in the coil ½LI²?",
      "Because those are the works needed to build up the charge Q against the voltage Q/C, and the current I against the voltage L·dI/dt.",
      "Charging from 0 to Q: each extra bit dq is pushed through a voltage q/C, costing (q/C)dq; adding all bits gives Q²/2C.",
      "Building the current from 0 to I: in each moment the work rate is (L dI/dt)·I, and adding it up gives ½LI².",
      "Both sums are the area of a triangle, because the capacitor's voltage q/C grows in proportion to q (area ½·Q·Q/C), and each tiny piece of coil work L·i·di grows in proportion to i (area ½·I·LI).",
      "Adding up tiny pieces this way is an integral.",
      root="math-calculus"),
  why("Why does differentiating the energy reproduce the loop equation?",
      "Because dE/dt = (Q/C)(dQ/dt) + L·I·(dI/dt) = I·(−Q/C + L dI/dt), using dQ/dt = −I.",
      "The loop equation says −Q/C + L dI/dt = −RI.",
      "So dE/dt = I·(−RI) = −I²R, the heating rate: the two descriptions agree term by term.",
      "This is no coincidence: the loop rule is energy conservation per coulomb, and the energy rate is that rule multiplied by the current (coulombs per second).",
      "Multiplying both sides of a true equation by the same quantity keeps it true.",
      root="math")],
 # step 4: try e^{st}
 [why("Why try a solution of the form e^{st}?",
      "Because the equation adds the function, its first derivative and its second derivative, each times a constant, and must give zero.",
      "For e^{st}, the derivatives are s·e^{st} and s²·e^{st}: the same function times a number.",
      "So every term has the common factor e^{st}, which is never zero and can be divided out, leaving an ordinary equation for the number s.",
      "For a linear equation with constant coefficients this always gives all the solutions (sums of such exponentials, or t·e^{st} when the two roots coincide).",
      "That is a theorem about linear differential equations.",
      root="math"),
  why("Why are the roots s = −γ/2 ± √(γ²/4 − ω₀²)?",
      "Because they are the solutions of s² + γs + ω₀² = 0, by the quadratic formula.",
      "The quadratic formula comes from completing the square: the equation can be rewritten as (s + γ/2)² = γ²/4 − ω₀².",
      "That rewriting works because (s + γ/2)² = s² + γs + γ²/4, so s² + γs = (s + γ/2)² − γ²/4.",
      "Then s + γ/2 must be a number whose square is γ²/4 − ω₀², and there are two such numbers, ±√(γ²/4 − ω₀²), because a and −a have the same square.",
      "When γ²/4 − ω₀² is negative those two numbers are imaginary, ±i√(ω₀² − γ²/4); allowing complex numbers is what guarantees every quadratic has two roots.",
      root="math"),
  why("Why does γ = R/L set the decay, and ω₀² = 1/(LC) the oscillation?",
      "Dividing the loop equation by L gives Q'' + (R/L)Q' + Q/(LC) = 0, so γ = R/L multiplies the first-derivative term and ω₀² = 1/(LC) multiplies Q itself.",
      "The Q term is what makes it swing: with R = 0 the equation is Q'' = −ω₀²Q, solved by cos ω₀t, because differentiating cos ω₀t twice gives −ω₀² cos ω₀t.",
      "The Q' term is what makes it die away: it comes from the resistor's voltage, and step 3 showed the resistor is the only part that removes energy.",
      "A bigger γ means faster decay because the real part of each root is −γ/2 (when the roots are complex), and that real part is the decay rate.",
      "The real part is the decay rate because e^{(a+ib)t} = e^{at}(cos bt + i sin bt) (Euler's formula): the factor e^{at} sets the size, while cos bt and sin bt only oscillate between −1 and 1.",
      root="math")],
 # step 5: when does Q reverse sign
 [why("Why does the charge reverse only when R < 2√(L/C)?",
      "Because R < 2√(L/C) is the same statement as γ²/4 < ω₀², and that is exactly when the roots are complex, s = −γ/2 ± iω′, so the solution contains cos ω′t and sin ω′t.",
      "The two statements are the same because γ²/4 < ω₀² means R²/(4L²) < 1/(LC); multiplying by 4L² gives R² < 4L/C, and since R, L and C are positive, taking square roots keeps the inequality: R < 2√(L/C).",
      "Complex roots give cos and sin because e^{(−γ/2 ± iω′)t} = e^{−γt/2}(cos ω′t ± i sin ω′t) (Euler's formula); the positive envelope e^{−γt/2} cannot stop cos and sin from changing sign every half cycle, so Q does reverse.",
      "Real roots (R ≥ 2√(L/C)) give only a sum of two decaying exponentials (or (a + bt)e^{−γt/2} when the roots coincide), and such a sum can cross zero at most once, because after factoring out one exponential what is left changes steadily in one direction.",
      "With these starting values (Q = Q₀, current zero) even that single crossing never happens: the next chain shows it for R > 2√(L/C), and at R = 2√(L/C) the solution is Q₀(1 + γt/2)e^{−γt/2}, a product of positive factors.",
      root="math"),
  why("Why does the overdamped charge never cross zero?",
      "Its solution is Q₀(s₁e^{s₂t} − s₂e^{s₁t})/(s₁ − s₂), with both roots negative and s₁ (the slower one) closer to zero.",
      "Rewrite it as Q₀e^{s₁t}·(s₁e^{(s₂−s₁)t} − s₂)/(s₁ − s₂).",
      "Since s₂ < s₁ < 0, the factor e^{(s₂−s₁)t} lies between 0 and 1 for t ≥ 0, so s₁e^{(s₂−s₁)t} ≥ s₁ > s₂ and the bracket s₁e^{(s₂−s₁)t} − s₂ is positive.",
      "The denominator s₁ − s₂ is also positive, and e^{s₁t} is always positive.",
      "A product of positive numbers is positive, so Q(t) > 0 for every t.",
      root="math")],
 # step 6: Q(t)
 [why("Why is Q(0) = Q₀ fixing A = Q₀?",
      "Because at t = 0 the exponential is 1, cos 0 = 1 and sin 0 = 0, so the formula gives Q(0) = A, and the real charge just after the switch closes is still Q₀.",
      "It is still Q₀ because charge on the plates cannot change in zero time: that would need an infinite current.",
      "An infinite current is ruled out because the current starts at zero and changes only at a finite rate.",
      "Its rate of change is finite because dI/dt = (voltage across the coil)/L, and that voltage is at most the capacitor's finite Q₀/C.",
      "The coil's voltage is L·dI/dt because a changing current changes the flux through its own turns, and a changing flux induces a voltage (Faraday's law, one of Maxwell's equations).",
      root="maxwell"),
  why("Why is the sine coefficient γQ₀/(2ω′)?",
      "Because the current, −dQ/dt, must be zero at t = 0, and by the product rule dQ/dt at t = 0 is −γA/2 + ω′B, so B = γA/(2ω′) = γQ₀/(2ω′).",
      "That derivative comes from the product rule: the factor e^{−γt/2} contributes −(γ/2)·A, and the bracket contributes ω′B, since d(cos ω′t)/dt = −ω′ sin ω′t and d(sin ω′t)/dt = ω′ cos ω′t.",
      "The current must be zero at t = 0 because it was zero with the switch open, and the coil does not let it jump (step 1).",
      "A jump would need an infinite voltage L·dI/dt across the coil, which the capacitor's finite voltage cannot provide.",
      "The coil's voltage is L·dI/dt because of Faraday's law of induction, one of Maxwell's equations.",
      root="maxwell"),
  why(f"Why does the charge first reach zero later than in a circuit with no resistor ({sig(us(t_zero), 4)} μs vs {sig(us(t_zero_lc), 4)} μs)?",
      "Because setting Q = 0 gives tan(ω′t) = −2ω′/γ, so ω′t = π − arctan(2ω′/γ), which is a little more than π/2 since the arctangent of any finite number is less than π/2.",
      "With R = 0, γ = 0 and the first zero is at exactly a quarter period, ω₀t = π/2; the resistor adds the extra angle, and also makes ω′ slightly smaller than ω₀, which stretches the time a little more.",
      "Physically, part of the capacitor's voltage is now used up across the resistor (as IR), so less is left across the coil to speed the current up.",
      "So the current builds up more slowly (dI/dt = (Q/C − IR)/L), charge leaves the plates more slowly, and the plate takes longer to empty.",
      "The coil's voltage fixes how fast the current changes (L·dI/dt) by Faraday's law, and the loop rule that splits the capacitor's voltage between coil and resistor also follows from Maxwell's equations (step 2).",
      root="maxwell")],
 # step 7: I(t)
 [why("Why does the current come out as Q₀(ω₀²/ω′)e^{−γt/2} sin ω′t, with no cosine term?",
      "Because I = −dQ/dt, and in the derivative the cosine terms cancel: −γA/2 + ω′B = 0 is exactly how we chose B.",
      "The sine terms add: −γB/2 − ω′A = −Q₀(γ²/4 + ω′²)/ω′.",
      "γ²/4 + ω′² = ω₀², from the definition ω′² = ω₀² − γ²/4.",
      "So dQ/dt = −Q₀(ω₀²/ω′)e^{−γt/2} sin ω′t, and the minus sign of I = −dQ/dt makes it positive.",
      "Those derivatives are d/dt e^{−γt/2} = −(γ/2)e^{−γt/2}, d/dt cos ω′t = −ω′ sin ω′t and d/dt sin ω′t = ω′ cos ω′t, combined with the product rule.",
      root="math-calculus"),
  why("Why is the current positive (flowing out of the top plate) for the whole first half cycle, 0 < ω′t < π?",
      "Because sin ω′t is positive there, and physically two things in turn keep charge flowing out of the top plate.",
      "At first the top plate is positive, so the capacitor's voltage pushes charge out of it, through the wire, toward the negative plate.",
      f"After the charge passes zero (at {sig(us(t_zero), 4)} μs) the capacitor pushes the other way, but the coil keeps the current going: its current can change only at the rate (voltage across it)/L, so it takes time to be slowed to zero.",
      "It reaches zero exactly at ω′t = π, when the top plate holds its most negative charge; then the current reverses.",
      "The capacitor's voltage pushes charge because the electric field between high and low potential pushes positive charge from high toward low.",
      "The field pushes charge because that is what an electric field is: the force per unit charge.",
      root="def-charge-field"),
  why(f"Why is the peak current ({sig(mA(If(t_peak)), 3)} mA) a bit below the no-resistor value Q₀ω₀ = {sig(mA(Ilc), 3)} mA?",
      "Because when the current peaks, part of the starting energy has already become heat and some is still in the capacitor, so less than all of it is in the coil.",
      "With no resistor all of Q₀²/2C reaches the coil when the capacitor is empty, giving ½LI² = Q₀²/2C, I = Q₀/√(LC) = Q₀ω₀; with resistance ½LI² is smaller, so I is smaller.",
      f"Some energy is still in the capacitor because the current peaks when dI/dt = 0, i.e. when the coil's voltage is zero, so the capacitor's voltage Q/C equals the resistor's IR > 0: here at {sig(us(t_peak), 3)} μs, before the capacitor empties at {sig(us(t_zero), 4)} μs.",
      "Heat has already been made because the resistor turns energy into heat at the rate I²R whenever current flows (step 3).",
      "None of the energy disappears: stored energy plus heat always equals E₀, because energy is conserved.",
      root="energy-conservation")],
 # step 8: energy after whole cycles and R for 1/e in 10 cycles
 [why("Why is the energy exactly E₀e^{−γt} at whole numbers of cycles?",
      "Because at t = nT′, sin ω′t = 0 and cos ω′t = 1, so I = 0 and Q = Q₀e^{−γt/2}.",
      "sin and cos take those values because ω′·nT′ = 2πn, a whole number of full turns, and sin and cos repeat every full turn.",
      "With zero current the coil holds no energy (½LI² = 0), so all of it is in the capacitor: E = Q²/2C = (Q₀²/2C)(e^{−γt/2})².",
      "(e^{−γt/2})² = e^{−γt} because multiplying powers of the same base adds the exponents.",
      "Exponents add because e^x·e^y means 'e multiplied by itself x times, then y more times' for whole numbers, and the rule is extended to all real exponents so that it keeps holding.",
      root="math"),
  why("Why does '1/e after 10 cycles' give R = √(L/C)/(20π)?",
      "Because the energy after 10 cycles is exactly E₀e^{−γ·10T′} (previous chain), and setting it equal to E₀/e = E₀e^{−1} gives γ·10T′ = 1, with T′ = 2π/ω′.",
      "Two powers of e are equal only when their exponents are equal, because e^x always increases with x and so never takes the same value twice.",
      "For light damping T′ ≈ 2π/ω₀ = 2π√(LC), so γ ≈ 1/(20π√(LC)) and R = γL = L/(20π√(LC)) = √(L/C)/(20π).",
      f"Using ω₀ for ω′ is fair because ω′ = ω₀√(1 − γ²/(4ω₀²)) and here γ/ω₀ = 1/(20π) ≈ {sig(1 / (20 * math.pi), 2)}, so ω′ differs from ω₀ by only about 1 part in {sig(1 / (1 - math.sqrt(1 - 1 / (1600 * math.pi ** 2))), 2)}.",
      f"Keeping ω′ exact gives γ = ω₀/√(400π² + 1/4), which changes R by only {sig(rel_diff * 100, 2)} %.",
      "L/√(LC) = √(L²/(LC)) = √(L/C) by the rules for square roots.",
      root="math")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Draw the circuit and fix the signs",
  f"A capacitor [[C = {sig(us(C))} μF|given]] is charged to [[Q₀ = {sig(us(Q0))} μC|given]] (that is {sig(V0)} V). At t = 0 a switch joins it in one loop with a coil [[L = {sig(ms(L))} mH|given]] and a resistor [[R|given]]. We call the plate that starts positive the [[top plate]], let [[Q]] be its charge, and count the current [[I]] as positive when it flows [[out of that plate|law]] into the wire. Then charge leaving means [[I = −dQ/dt]]. At the start the current is [[zero]]: the coil will not let it jump.",
  r"Q(0)=\given{Q_0},\qquad I(0)=0,\qquad \hl{I=-\frac{dQ}{dt}}",
  what_if=[("If we counted I as flowing onto the top plate instead", "we would write I = +dQ/dt and every current would flip sign: the answer for I(t) would carry a minus sign. The charge itself would be unchanged."),
           (f"If the capacitor had been charged to {sig(2 * V0)} V", f"Q₀ would double to {sig(us(2 * Q0))} μC, and since the circuit is linear every later charge and current doubles too. Nothing about the timing changes.")],
  measure=[f"Measure C and L with an LCR meter: it applies a small test AC signal and reports C or L from the current it draws (expect about {sig(us(C))} μF and {sig(ms(L))} mH).",
           f"Before closing the switch, put a multimeter on DC volts across the capacitor: it reads the potential difference V₀ between the plates, and Q₀ = C·V₀. Read it promptly: the meter's own input resistance (typically 10 MΩ) slowly drains the capacitor, with a time constant of about {sig(10e6 * C)} s here.",
           "Measure R with a multimeter on ohms, with the circuit unpowered: it reads resistance by pushing a small known current through. Include the coil's own wire resistance, which also counts toward R."],
  note="We assume ideal parts: the coil has no core losses, the capacitor does not leak, and the wires add nothing beyond what is counted in R."),

 step_w("Walk around the loop: Kirchhoff's rule",
  "The capacitor's voltage [[Q/C|law]] drives current through the coil and the resistor. The coil needs [[L·dI/dt|law]] (it fights any change in current) and the resistor needs [[I·R|law]]. Around a closed loop the voltages must balance. Putting in I = −dQ/dt and dividing by L gives one equation for Q alone, with [[γ = R/L]] and [[ω₀² = 1/LC]].",
  r"\frac{Q}{C}=L\frac{dI}{dt}+RI \;\Rightarrow\; \hl{\ddot Q+\gamma\dot Q+\omega_0^2 Q=0},\quad \gamma=\frac{R}{L},\ \omega_0^2=\frac{1}{LC}",
  what_if=[(f"With R = {sig(R)} Ω (our example)", f"γ = {sig(R)} Ω / {sig(L)} H = {sig(g)} s⁻¹ and ω₀ = {sig(w0)} rad/s (f₀ = {sig(f0, 4)} Hz). The decay rate γ/2 = {sig(g / 2)} s⁻¹ is only {sig(g / 2 / w0 * 100, 2)} % of ω₀, so we will see many cycles of ringing."),
           ("If we wrote I = +dQ/dt by mistake (keeping the loop equation as written)", f"the equation would become Q'' + γQ' − ω₀²Q = 0: the capacitor would seem to push charge further away instead of back, and one root, s = −γ/2 + √(γ²/4 + ω₀²) = {sig(-g / 2 + math.sqrt(g ** 2 / 4 + w0 ** 2), 3)} s⁻¹, is positive, so the charge would grow without limit. Checking that the energy must fall catches this sign slip."),
           (f"If C were 4 times bigger ({sig(us(4 * C))} μF)", f"ω₀ would halve to {sig(w0_C4)} rad/s: the charge swings half as fast. γ = R/L would not change.")],
  measure=["Put a two-channel oscilloscope across the capacitor and across the resistor (with a shared ground): it shows each voltage against time, so you can check Q/C = L dI/dt + RI at any instant.",
           "Read the coil voltage the same way; adding the coil and resistor traces should reproduce the capacitor trace.",
           "Use a differential probe if the parts do not share a ground, since a scope channel reads the voltage between its tip and the ground clip."],
  note=f"The loop rule holds because the circuit is small compared with the wavelength of an electromagnetic wave at this frequency (about {sig(3.0e8 / f0 / 1e3, 2)} km here), so radiation is negligible."),

 step_w("The same equation from energy",
  f"The circuit stores energy in the capacitor, [[Q²/2C]], and in the coil, [[½LI²]]. The resistor turns energy into heat at the rate [[I²R|warn]]. Taking the rate of change of the stored energy and using I = −dQ/dt gives back the loop equation multiplied by I. Here E₀ = {sig(E0 * 1e6, 3)} μJ, and the build checks that the energy lost equals the heat made in the resistor.",
  r"E=\frac{Q^2}{2C}+\frac{1}{2}LI^2,\qquad \hl{\frac{dE}{dt}=-I^2R}",
  what_if=[("If R were 0", f"the energy would stay at {sig(E0 * 1e6, 3)} μJ forever, sloshing between capacitor and coil: the ideal LC circuit."),
           (f"If V₀ were doubled to {sig(2 * V0)} V", f"the stored energy would be 4 times bigger, {sig(4 * E0 * 1e6, 3)} μJ, because it goes as Q₀²; the fraction lost per cycle would not change.")],
  measure=["From an oscilloscope trace of the capacitor voltage V(t), the capacitor's energy is ½CV², computed point by point.",
           "From a trace across a small, known sense resistor in the loop, the current is V/R_sense, and the coil's energy is ½LI².",
           "Square the sense-resistor current trace, multiply by R and add it up over time (many scopes have a math channel for this): the total heat should equal the drop in stored energy."],
  note="Ideal parts again: a real coil also loses energy in its wire and any core, and that simply adds to R."),

 step_w("Guess e^{st} and find the possible rates s",
  "Try [[Q = e^{st}|unknown]]. Each derivative just brings down a factor s, so the equation becomes [[s² + γs + ω₀² = 0]]. Its two roots decide everything: whether they are real (pure decay) or complex (decay with oscillation) depends on the sign of [[γ²/4 − ω₀²|law]].",
  r"s^2+\gamma s+\omega_0^2=0\;\Rightarrow\; \hl{s=-\frac{\gamma}{2}\pm\sqrt{\frac{\gamma^2}{4}-\omega_0^2}}",
  what_if=[(f"With R = {sig(R)} Ω", f"γ²/4 − ω₀² is negative, so s = −{sig(g / 2)} ± i·{sig(wp, 5)} s⁻¹: a decay rate of {sig(g / 2)} s⁻¹ and an oscillation at ω′ = {sig(wp, 5)} rad/s."),
           (f"With R = {sig(R_over)} Ω", f"γ²/4 − ω₀² is positive and both roots are real and negative: s = {sig(s1, 4)} and {sig(s2, 4)} s⁻¹. No oscillation, two decays."),
           (f"With R = {sig(Rcrit)} Ω exactly", f"the square root is zero and both roots equal −γ/2 = {sig(-Rcrit / (2 * L))} s⁻¹ (critical damping).")],
  measure=["On the oscilloscope, the period between successive peaks of the capacitor voltage gives ω′ = 2π/T′.",
           "The ratio of successive peaks of the same sign gives the decay: each is e^{−γT′/2} times the one before, so γ = (2/T′)·ln(earlier peak ÷ later peak).",
           "Drive the loop with a signal generator, sweep its sine frequency, and watch the current (the voltage across a small sense resistor) on a scope: it peaks at ω₀, and the width of the peak at half power (current down to 1/√2 of its peak), in angular frequency, is γ = R/L. The generator's own output resistance, often 50 Ω, adds to R."],
  note="We assume R, L and C stay constant (linear parts); only then do exponential trial solutions give every solution exactly."),

 step_w("When does the charge swing past zero?",
  f"Only when the roots are complex, so that cos and sin of [[ω′t|unknown]] appear. That needs γ/2 < ω₀, i.e. [[R < 2√(L/C)|unknown]]. Here 2√(L/C) = [[{sig(Rcrit)} Ω]]. With R = {sig(R)} Ω the charge overshoots and the top plate becomes [[negative|warn]]; with R ≥ {sig(Rcrit)} Ω it just creeps toward zero and never crosses.",
  r"\text{reverses} \iff \frac{\gamma}{2}<\omega_0 \iff \hl{R<2\sqrt{L/C}}=" + sig(Rcrit) + r"\ \Omega",
  what_if=[(f"With R = {sig(R)} Ω", f"after half a cycle the top plate holds {sig(us(Q_half), 3)} μC: the charge has swung to the opposite sign, smaller in size than the original {sig(us(Q0))} μC."),
           (f"With R = {sig(0.9 * Rcrit)} Ω (just below the threshold)", f"the charge still reverses, but its deepest dip is only {sig(us(Qmin_09), 2)} μC, about {sig(-Qmin_09 / Q0 * 100, 2)} % of Q₀ in the opposite sign."),
           (f"If L were doubled to {sig(ms(L2))} mH", f"the threshold rises to 2√(L/C) = {sig(2 * Zl2, 4)} Ω: more coil 'inertia' makes overshooting easier.")],
  measure=["Watch the capacitor voltage on an oscilloscope: if the trace dips below zero, the charge has reversed (V = Q/C has the same sign as Q).",
           f"Replace R with a decade resistance box and raise it step by step, watching the dip below zero shrink. It does not vanish visibly right at 2√(L/C): already at {sig(0.9 * Rcrit)} Ω it is only {sig(-Qmin_09 / Q0 * 100, 2)} % of V₀ ({sig(-Qmin_09 / C * 1e3, 2)} mV), so scope noise hides it somewhat below the threshold. Count the coil's own resistance in R.",
           "Compute 2√(L/C) from LCR-meter readings of L and C and compare."],
  note="Ideal parts assumed. Exactly at R = 2√(L/C) (critical damping) the charge also never reverses; reversal needs R strictly smaller."),

 step_w("The charge: a decaying oscillation",
  f"For R < 2√(L/C), Q = e^{{−γt/2}}(A cos ω′t + B sin ω′t). The start charge gives [[A = Q₀|given]]. The current starts at zero, so dQ/dt = 0 at t = 0, which gives [[B = γQ₀/(2ω′)]]. With our numbers the charge first reaches zero at [[{sig(us(t_zero), 4)} μs]], slightly later than the {sig(us(t_zero_lc), 4)} μs of a circuit without resistance.",
  r"\hl{Q(t)=Q_0\,e^{-\gamma t/2}\left[\cos\omega' t+\frac{\gamma}{2\omega'}\sin\omega' t\right]},\quad \omega'=\sqrt{\omega_0^2-\frac{\gamma^2}{4}}",
  what_if=[("If we forgot the sine term (B = 0)", f"the current at t = 0 would be −dQ/dt = γQ₀/2 = {sig(mA(g * Q0 / 2), 3)} mA, a jump the coil does not allow. The sine term is what makes I(0) = 0."),
           (f"With R = 40 Ω instead of {sig(R)} Ω", f"γ doubles to {sig(g40)} s⁻¹ and ω′ falls slightly to {sig(wp40, 5)} rad/s; the envelope e^(−γt/2) halves in {sig(ms(math.log(2) / (g40 / 2)), 3)} ms instead of {sig(ms(math.log(2) / (g / 2)), 3)} ms.")],
  measure=["Oscilloscope across the capacitor: it shows V(t) = Q(t)/C, a ringing wave inside a shrinking exponential envelope.",
           "Trigger the scope on the switch closing (single-shot mode), so the trace starts at t = 0.",
           f"A slow data-logging voltmeter would miss it: the ringing is at about {sig(f0 / 1e3, 2)} kHz, so you need a sample rate of at least tens of kHz."],
  note="Valid only for R < 2√(L/C), with ideal, constant R, L and C and a switch that closes instantly. The build also simulates the loop equation step by step and matches this formula."),

 step_w("The current: a decaying sine",
  f"The current is [[I = −dQ/dt]]. Differentiating, the cosine parts cancel (that is how B was chosen), and what is left is a pure sine: [[I(0) = 0|given]], and it oscillates at the same ω′ as the charge. With our numbers it peaks at [[{sig(mA(If(t_peak)), 3)} mA]] after {sig(us(t_peak), 3)} μs.",
  r"\hl{I(t)=Q_0\,\frac{\omega_0^2}{\omega'}\,e^{-\gamma t/2}\sin\omega' t}",
  what_if=[("With R = 0", f"ω′ = ω₀ and I = Q₀ω₀ sin ω₀t, peaking at {sig(mA(Ilc), 3)} mA, the ideal LC result."),
           (f"If C were 4 times bigger (same V₀)", f"Q₀ would be 4 times bigger but ω₀ half as big, so the peak current Q₀ω₀ would double to about {sig(mA(4 * Q0 * w0 / 2), 3)} mA (ignoring damping).")],
  measure=["Put a small sense resistor (say 1 Ω, counted as part of R) in the loop and scope across it: it reads I·R_sense against time.",
           "A clamp-on current probe around the wire reads the magnetic field the current makes and converts it to amperes, without breaking the circuit.",
           "Compare the two scope traces: the current trace should be zero where the capacitor voltage peaks, and peak near where it crosses zero."]),

 step_w("Energy after 10 cycles: find R",
  f"At every whole cycle t = nT′, the current is zero and the energy is exactly [[E₀e^{{−γt}}]]. We want this to be [[1/e|given]] after [[10 cycles|given]]: γ·10T′ = 1. For light damping T′ ≈ 2π/ω₀, giving [[R = √(L/C)/(20π)|unknown]] = [[{sig(R_mit, 3)} Ω|unknown]]. That is a quality factor ω₀/γ = 20π ≈ {sig(Qfac, 3)}.",
  r"\gamma\cdot 10\,\frac{2\pi}{\omega'}=1\;\Rightarrow\;\hl{R\approx\frac{1}{20\pi}\sqrt{\frac{L}{C}}}=" + sig(R_mit, 3) + r"\ \Omega",
  what_if=[("If R were doubled", f"after 10 cycles only {sig(E10_double, 3)} of the energy would remain, about e⁻²: γ doubles while T′ barely changes."),
           ("If we wanted 1/e after 20 cycles", f"R would halve to √(L/C)/(40π) = {sig(R_100, 3)} Ω."),
           ("Keeping ω′ exact instead of ω₀", f"R = √(L/C)/√(400π² + ¼) = {sig(R_ex, 7)} Ω versus {sig(R_mit, 7)} Ω: a difference of {sig(rel_diff * 100, 2)} %, far below any real resistor's tolerance.")],
  measure=[f"On the scope, compare the capacitor-voltage peak after 10 cycles with the first one: energy goes as V², so 1/e of the energy means the voltage falls to e^(−1/2) of its start, here {sig(V_after10, 3)} V from {sig(V0)} V.",
           f"Each cycle should lose about {sig(loss_per_cycle * 100, 2)} % of the energy: check by squaring the ratio of successive same-sign peaks.",
           f"A real {sig(ms(L))} mH coil often has more than {sig(R_mit, 2)} Ω of wire resistance by itself, so measure it with an ohmmeter first: you may not be able to reach this R without a low-resistance coil."],
  note="The formula R = √(L/C)/(20π) uses ω′ ≈ ω₀, valid because γ ≪ ω₀ here. 'Energy after 10 cycles' is clean only at whole cycles; between them it wiggles because the heating rate I²R varies."),
]

exercise(
 "27-rlc-discharge", 27, "When does a discharging RLC circuit ring?", "Damped oscillations in an RLC circuit",
 "RES.8-005 Fall 2012, Harmonic Oscillators with Damping: Problems (problem 2)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/harmonic-oscillators-with-damping-1/problems/",
 "A capacitor C carrying charge Q₀ is connected at t = 0, through a switch, in a single loop with an inductor L and a resistor R. For which values of R does the capacitor's charge later change sign? For those values, find Q(t) and the current I(t). Finally, choose R so that the circuit's energy has fallen to 1/e of its starting value after 10 oscillations.",
 [("C", "capacitance", f"{sig(us(C))} μF (our example)"),
  ("L", "inductance", f"{sig(ms(L))} mH (our example)"),
  ("Q₀", "starting charge (capacitor at 10 V)", f"{sig(us(Q0))} μC (our example)"),
  ("R", "resistance in parts 1–2", f"{sig(R)} Ω (our example)")],
 steps,
 r"R<2\sqrt{L/C};\quad Q(t)=Q_0e^{-\gamma t/2}\left[\cos\omega't+\frac{\gamma}{2\omega'}\sin\omega't\right],\quad I(t)=Q_0\frac{\omega_0^2}{\omega'}e^{-\gamma t/2}\sin\omega't;\quad R=\frac{1}{20\pi}\sqrt{\frac{L}{C}}\approx" + sig(R_mit, 3) + r"\ \Omega",
 f"MIT's answers on the problems page agree with ours: the charge reverses only for R < 2√(L/C); Q(t) = Q₀e^(−γt/2)[cos ω′t + (γ/2ω′) sin ω′t] and I(t) = Q₀(ω₀²/ω′)e^(−γt/2) sin ω′t. MIT does not state a direction for the current in words, but its formula is positive in the first half cycle, which corresponds to counting current leaving the plate that started positive (I = −dQ/dt), the convention used here; and R = (1/20π)√(L/C). That last answer uses ω′ ≈ ω₀; keeping ω′ exact changes R by only {sig(rel_diff * 100, 2)} %. The problem is symbolic; the numbers are our example. The build simulates the circuit step by step, checks energy lost against heat made, confirms the sign change below 2√(L/C) and not above, and confirms the energy is 1/e after 10 cycles.",
 course="8.03", verified="official",
)
