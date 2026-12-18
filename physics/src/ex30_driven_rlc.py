import sys, pathlib, math, cmath
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Driven Harmonic Oscillators", problem 1 of the video:
# C, L, R in series with a source V0 cos(wt). Open before t = 0 (no charge, no current), closed at t = 0.
# Find the current later.
# MIT: Q'' + g Q' + w0^2 Q = f cos wt, g = R/L, w0^2 = 1/LC, f = V0/L;
#   Q = A cos(wt - d) + K e^{-gt/2} cos(w't + phi)   (MIT calls K "C"),
#   A = f / sqrt((w0^2-w^2)^2 + g^2 w^2), tan d = g w/(w0^2 - w^2), underdamped assumed;
#   constants fixed by Q(0) = 0, Q'(0) = 0; I = dQ/dt.
# MIT says these two conditions give two algebraic equations for K and phi, but neither writes them out nor solves them; we do.
# Sign convention (same as MIT's): I > 0 charges the plate whose charge is Q, so I = +dQ/dt.
# MIT is symbolic; all numbers are ours.
# ---------------------------------------------------------------------------
L = 10e-3        # H
C = 1.0e-6       # F
R = 20.0         # ohm, everything in the loop
V0 = 1.0         # V, peak of the source
w = 8000.0       # rad/s, driving frequency

w0 = 1 / math.sqrt(L * C)
Rcrit = 2 * math.sqrt(L / C)


class Sol:
    """Closed-form answer for a given R, w, V0 (underdamped only)."""
    def __init__(s, R=R, w=w, V0=V0):
        s.R, s.w, s.V0 = R, w, V0
        s.g = R / L
        s.wp = math.sqrt(w0 ** 2 - s.g ** 2 / 4)
        s.f = V0 / L
        s.A = s.f / math.sqrt((w0 ** 2 - w ** 2) ** 2 + (s.g * w) ** 2)
        s.d = math.atan2(s.g * w, w0 ** 2 - w ** 2)          # between 0 and 180 degrees
        Kc = -s.A * math.cos(s.d)                             # K cos(phi)
        Ks = s.A * (w * math.sin(s.d) + s.g / 2 * math.cos(s.d)) / s.wp   # K sin(phi)
        s.K, s.phi = math.hypot(Kc, Ks), math.atan2(Ks, Kc)
        s.b = math.atan2(s.g / 2, s.wp)
        s.I0 = s.A * w
    def Qs(s, t): return s.A * math.cos(s.w * t - s.d)
    def Qt(s, t): return s.K * math.exp(-s.g * t / 2) * math.cos(s.wp * t + s.phi)
    def Q(s, t): return s.Qs(t) + s.Qt(t)
    def Is(s, t): return -s.A * s.w * math.sin(s.w * t - s.d)
    def It(s, t): return -s.K * math.exp(-s.g * t / 2) * (s.wp * math.sin(s.wp * t + s.phi) + s.g / 2 * math.cos(s.wp * t + s.phi))
    def I(s, t): return s.Is(t) + s.It(t)


S = Sol()
g, wp, A, d, K, phi, beta, I0 = S.g, S.wp, S.A, S.d, S.K, S.phi, S.b, S.I0
uC = lambda x: x * 1e6
mA = lambda x: x * 1e3
ms = lambda x: x * 1e3
us = lambda x: x * 1e6
deg = math.degrees
f_drive, f0, fp = w / (2 * math.pi), w0 / (2 * math.pi), wp / (2 * math.pi)

# --- Independent route 1: RK4 on the loop rule, from rest. No trial solution used.
def simulate(R=R, w=w, tmax=6e-3, n=120000, V0=V0):
    dt = tmax / n; q = i = 0.0; qs, is_ = [q], [i]
    F = lambda t, q, i: (i, (V0 * math.cos(w * t) - R * i - q / C) / L)
    for k in range(n):
        t = k * dt
        a1, b1 = F(t, q, i)
        a2, b2 = F(t + dt / 2, q + dt / 2 * a1, i + dt / 2 * b1)
        a3, b3 = F(t + dt / 2, q + dt / 2 * a2, i + dt / 2 * b2)
        a4, b4 = F(t + dt, q + dt * a3, i + dt * b3)
        q += dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4); i += dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        qs.append(q); is_.append(i)
    return dt, qs, is_

w_res, w_hi, w_lo = w0, 12000.0, 1000.0
Sres, Shi, Slo, S40, S2, S2V = Sol(w=w_res), Sol(w=w_hi), Sol(w=w_lo), Sol(R=40.0), Sol(R=2.0), Sol(V0=2 * V0)
for sol in (S, Sres, Shi, Slo, S40, S2):
    dt_, q_, i_ = simulate(sol.R, sol.w)
    for tt in (0.01e-3, 0.11e-3, 0.39e-3, 1.07e-3, 2.5e-3, 5.5e-3):
        j = round(tt / dt_)
        check(round(q_[j] / sol.A, 7), round(sol.Q(j * dt_) / sol.A, 7), f"sim Q({tt}) R={sol.R} w={sol.w}")
        check(round(i_[j] / sol.I0, 7), round(sol.I(j * dt_) / sol.I0, 7), f"sim I({tt}) R={sol.R} w={sol.w}")
    # --- Independent route 2: steady state from complex impedance
    Z = complex(sol.R, sol.w * L - 1 / (sol.w * C))
    check(sol.I0, sol.V0 / abs(Z), "steady current = V0/|Z|")
    qph = (sol.V0 / Z) / (1j * sol.w)
    check(-cmath.phase(qph), sol.d, "steady charge lags the source by delta")
    check(sol.Q(0) / sol.A + 1, 1.0, "Q(0) = 0")
    check(sol.I(0) / sol.I0 + 1, 1.0, "I(0) = 0")
check(wp ** 2 + g ** 2 / 4, w0 ** 2, "w'^2 + g^2/4 = w0^2")
for tt in (0.0, 0.3e-3, 1.1e-3):
    check(S.It(tt) / I0 + 5, -K * w0 * math.exp(-g * tt / 2) * math.sin(wp * tt + phi + beta) / I0 + 5, "compact transient current")

dt, qs, is_ = simulate()
# energy bookkeeping on the simulation: work by source = stored + heat
n = len(is_) - 1
work = sum(0.5 * (V0 * math.cos(w * k * dt) * is_[k] + V0 * math.cos(w * (k + 1) * dt) * is_[k + 1]) * dt for k in range(n))
heat = sum(0.5 * (is_[k] ** 2 + is_[k + 1] ** 2) * R * dt for k in range(n))
stored = qs[-1] ** 2 / (2 * C) + 0.5 * L * is_[-1] ** 2
check(round(work / heat, 6), round((stored + heat) / heat, 6), "source work = stored + heat")

# biggest current swing: simulation against formula
jmax = max(range(len(is_)), key=lambda j: abs(is_[j]))
t_big = jmax * dt; I_big = S.I(t_big)
check(round(is_[jmax] / I0, 6), round(I_big / I0, 6), "largest swing")
assert jmax < n // 2 and I_big < 0
over = abs(I_big) / I0 - 1
def biggest(sol):
    _, _, i_ = simulate(sol.R, sol.w, tmax=12e-3)
    return max(abs(x) for x in i_)
big_res, big_2 = biggest(Sres), biggest(S2)
assert big_res < Sres.I0 * (1 + 1e-6), "at resonance the current never exceeds the steady value here"

t1 = 1e-3                                        # sample time, 1 ms
t_settle = 2 / g * math.log(100)                 # ring-down factor down to 1 %
t_set40, t_set2 = 2 / S40.g * math.log(100), 2 / S2.g * math.log(100)
tau = 2 / g
slope0 = V0 / L
check(round(is_[round(1e-7 / dt)] / (slope0 * 1e-7), 2), 1.0, "first slope of the current is V0/L")
Qs0, Is0 = S.Qs(0), S.Is(0)
check(-Qs0, S.Qt(0), "transient charge cancels steady charge at 0")
check(-Is0, S.It(0), "transient current cancels steady current at 0")
Xc, Xl = 1 / (w * C), w * L
Zmag = math.hypot(R, Xl - Xc)
lead = 90 - deg(d)                               # current leads source by this
diff0 = deg(phi + beta + d)                      # phase of ring-down sine ahead of steady sine at t = 0
t_align = (2 * math.pi - (phi + beta + d)) / (wp - w)
diff_big = diff0 + deg((wp - w) * t_big)
# the pieces at the largest swing
Is_big, It_big = S.Is(t_big), S.It(t_big)
# capacitor voltage amplitude
Vc0 = A / C
DC = V0 * C
A_half = Sol(w=4000.0)
k = lambda x: f"{x / 1000:g}"

# ---------------------------------------------------------------------------
W = [
 # 1 signs and start
 [why("Why is the current I = +dQ/dt here?",
      "Because we call Q the charge on the plate that a positive current flows onto, so a positive current makes Q grow.",
      "It grows at exactly the rate I, because current means charge passing per second: each second, I amperes bring I coulombs to that plate.",
      "All the charge that arrives stays on the plate, because the gap behind it is an insulator and lets none through.",
      "Nothing else can change the plate's charge, because the wire is its only connection: charge can enter or leave only there.",
      "Charge also cannot appear or vanish on the plate by itself, because charge is never created or destroyed.",
      root="charge-conservation"),
  why("Why is the current still zero just after the switch closes?",
      "Because it was zero while the circuit was open, and with a coil in the loop the current cannot jump.",
      "A jump would mean an infinitely fast change of current, dI/dt → ∞.",
      "The voltage across the coil is L·dI/dt, so that would take an infinite voltage, while the source supplies at most V₀.",
      "The coil's voltage is L·dI/dt because its current threads its own turns with magnetic flux L·I, and a changing flux induces a voltage (Faraday's law).",
      "Faraday's law is one of Maxwell's equations.",
      root="maxwell"),
  why("Why is the charge zero at t = 0 too?",
      "Because the capacitor starts empty, and its charge cannot jump at the moment of switching.",
      "A jump in charge would need an infinite current, which this loop cannot carry, because charge arrives only as current × time, and no time has passed.",
      "Charge arrives only that way because it must travel along the wire: none crosses the gap.",
      "It cannot simply appear on the plate either, because charge is conserved.",
      "Charge conservation has never been seen to fail.",
      root="charge-conservation")],
 # 2 loop rule
 [why("Why do the three voltages Q/C, RI and L·dI/dt have to add up to the source voltage?",
      "Because if you follow the voltage once around the loop, the rise at the source must equal the sum of the three drops.",
      "Rise and drops must balance because, outside the coil, each point of the loop has one definite voltage at any moment, so a full trip ends at the value it started from.",
      "Each point has one definite voltage because the electric field outside the coil has practically no swirl: its push on a charge adds up to zero around any closed path that stays out there.",
      "There is practically no swirl there because only a changing magnetic flux makes one, and in such a small circuit nearly all the changing flux is inside the coil.",
      "That flux inside the coil is not forgotten: it is what causes the voltage L·dI/dt between the coil's two ends.",
      "That a changing magnetic flux makes a swirling electric field is Faraday's law, one of Maxwell's equations.",
      root="maxwell"),
  why("Why is the capacitor's voltage Q/C?",
      "Because the voltage is proportional to the charge Q, and C is simply the name for the fixed ratio Q ÷ voltage.",
      "It is proportional because the voltage is the electric field added up across the gap, and doubling the charge doubles that field everywhere.",
      "The field doubles because the fields of two equal sets of charge simply add.",
      "They simply add because the equations linking charge to field are linear, and we assume the insulator in the gap responds in proportion to the field.",
      "Those linear equations are Maxwell's equations.",
      root="maxwell"),
  why("Why is the resistor's voltage R·I?",
      "Because in an ordinary resistor the current is proportional to the voltage across it, and R is the name of the ratio voltage ÷ current.",
      "It is proportional because the electric field makes the electrons drift at an average speed proportional to the field.",
      "The drift speed settles instead of growing because the electrons keep scattering off the vibrating atoms and impurities and lose what the field just gave them.",
      "The scattering rate hardly depends on the field, because the drift is tiny compared with the electrons' own random speeds.",
      "This works well for metals at a steady temperature but not for diodes or a glowing filament, so it is a model of the material, and we assume R stays constant.",
      root="model"),
  why("Why do we divide the whole equation by L?",
      "Because then the second derivative Q″ stands alone, and the equation has the same shape as every driven, damped oscillator.",
      "Before dividing, Q″ carries the factor L, because the coil's voltage is L·dI/dt and I = dQ/dt makes dI/dt = Q″.",
      "Dividing removes that factor and leaves R/L, 1/(LC) and V₀/L in the other places, because every term is divided by the same L.",
      "We may do this because dividing every term by the same non-zero number does not change which functions Q(t) solve the equation.",
      "That is because equal things divided by the same non-zero number are still equal, and multiplying by L again would bring the old equation back.",
      root="math")],
 # 3 split
 [why("Why may we write the answer as two separate parts added together?",
      "Because if Q_steady satisfies the equation with the source, and Q_ring satisfies it with the source off, their sum satisfies it with the source.",
      "Putting the sum into the left side gives (left side for Q_steady) + (left side for Q_ring) = f cos ωt + 0.",
      "The left side splits like that because it contains only Q, Q′ and Q″ multiplied by constants, with no Q² or products such as Q·Q′.",
      "There are no such products because each part's voltage is simply proportional to the charge, the current or the current's rate of change.",
      "The capacitor and the coil behave that way because Maxwell's equations are linear; the resistor does because of Ohm's law, a good model for ordinary resistors.",
      root="superposition"),
  why("Why does this sum cover every possible way the circuit can behave?",
      "Because any two solutions with the same source differ by something that solves the equation with the source off: subtracting them cancels f cos ωt.",
      "So once we know one solution with the source, every other one is that solution plus a source-off one.",
      "The source-off solutions all have the form K e^(−γt/2) cos(ω′t + φ), when the damping is light, because that form can match any starting charge and starting current.",
      "Matching the start is enough, because the equation then fixes everything later: Q and Q′ now give Q″ now, and so Q and Q′ a moment later, and so on.",
      "This step-by-step argument is made exact by the uniqueness theorem for linear differential equations.",
      root="math"),
  why("Why are there exactly two unknown constants, K and φ?",
      "Because the circuit's start is described by two independent numbers, the charge Q(0) and the current I(0), and two constants are needed to match them.",
      "Both numbers are needed because the loop equation tells us only Q″, how fast the current changes; it does not say where Q and Q′ begin.",
      "To get from Q″ back to Q we must undo a rate of change twice, first to reach I and then to reach Q, and each time one constant stays open.",
      "It stays open because adding a constant to a function does not alter its rate of change, so the rate alone cannot reveal the constant.",
      "It does not alter the rate because a constant never changes: its own rate of change is zero.",
      root="math-calculus")],
 # 4 steady state
 [why("Why does the steady charge swing at the source's frequency ω and not at the circuit's own?",
      "Because its left-side terms must add up to f cos ωt at every moment, forever.",
      "Taking the rate of change of a sine or cosine shifts and rescales it but never alters its frequency, so a swing at ω produces only terms at ω.",
      "A swing at some other frequency would produce terms at that other frequency, and nothing on the right side could balance them.",
      "They could not secretly balance f cos ωt because waves of different frequency drift in and out of step, so no fixed mix of them stays equal for all time.",
      "In mathematics this is called the linear independence of sines and cosines of different frequencies.",
      root="math"),
  why("Why does the amplitude formula have that square root?",
      "Because matching the two sides gives two conditions, A(ω₀² − ω²) = f cos δ and Aγω = f sin δ, and squaring and adding them removes δ.",
      "δ disappears because cos²δ + sin²δ = 1, leaving A²[(ω₀² − ω²)² + γ²ω²] = f²; dividing and taking the square root gives A.",
      "There are two conditions because the left side contains a cosine part (from Q and Q″) and a sine part (from Q′), and each must match on its own.",
      "Each must match on its own because at the moments when the sine is zero the cosine is not, and the other way round.",
      "That, and cos² + sin² = 1, follow from the geometry of a point going around a circle of radius 1: cos and sin are its two coordinates.",
      root="math"),
  why(f"Why does the charge lag the source by δ = {sig(deg(d))}°, rather than by nothing?",
      "Because the resistor's term γQ′ must be supplied by the source, and it is a quarter cycle out of step with Q.",
      "With no lag the source term f cos ωt would be in step with Q and could supply only terms in step with Q, leaving γQ′ unbalanced.",
      f"Lagging by δ gives the source term a part f sin δ that is in step with Q′, and that part balances the resistor's term: Aγω = f sin δ. Together with A(ω₀² − ω²) = f cos δ this gives tan δ = {sig(g * w / (w0 ** 2 - w ** 2))}, so δ = {sig(deg(d))}°.",
      "Q′ is a quarter cycle out of step with Q because a cosine rises fastest where it crosses zero on the way up, a quarter cycle before its peak.",
      "That is a property of the derivative of cos: d/dt cos θ = −sin θ · dθ/dt.",
      root="math-calculus")],
 # 5 ring-down
 [why("Why does the second part die away like e^(−γt/2)?",
      "Because the source-off equation is solved by e^(st), and for light damping both allowed values of s have real part −γ/2.",
      "The real part alone sets the size, because e^((a+ib)t) = e^(at)·(cos bt + i sin bt), and the bracket always has size 1 (cos² + sin² = 1).",
      "The real part is −γ/2 because s must obey s² + γs + ω₀² = 0, so s = −γ/2 ± √(γ²/4 − ω₀²), and for light damping that square root is imaginary and adds nothing to the real part.",
      "s must obey this because the first and second rates of change of e^(st) are s and s² times e^(st) itself, so e^(st) can be divided out of every term.",
      "They are because an exponential is exactly the function whose rate of change is proportional to itself.",
      root="math"),
  why("Why does the resistor make the ring-down fade, in physical terms?",
      "Because the ring-down's energy drains away as heat in the resistor and, being the source-off solution, it has no source of its own to refill it.",
      "The resistor takes energy at the rate I²R: the voltage across it, R·I, times the current I.",
      "Voltage times current is power because voltage is energy per coulomb and current is coulombs per second.",
      "That energy becomes heat because the drifting electrons keep scattering off the atoms and leave them shaking harder.",
      "The circuit cannot keep the energy as well, because energy is conserved: what turns into heat is gone from the coil and capacitor.",
      root="energy-conservation"),
  why(f"Why does it ring at ω′ = {sig(wp, 4)} rad/s, the circuit's own frequency, instead of at the source's {sig(w)} rad/s?",
      "Because this part solves the equation with the source off, so the source's frequency never enters it; only R, L and C do.",
      "With the source off, the size of the imaginary part of s is the ringing frequency: ω′ = √(ω₀² − γ²/4).",
      f"It is a little below ω₀ = {sig(w0)} rad/s because γ²/4 is subtracted, but only a little because γ/2 = {sig(g / 2)} s⁻¹ is {sig(w0 / (g / 2))} times smaller than ω₀.",
      "There is a ringing frequency at all, and not just a slow creep back to zero, because γ²/4 is smaller than ω₀² (light damping).",
      f"The damping is light because R = {sig(R)} Ω is well below 2√(L/C) = {sig(Rcrit)} Ω, which is the same condition written with R, L and C (our example values; MIT's video also assumes light damping).",
      root="model")],
 # 6 constants
 [why("Why must the ring-down part start at exactly minus the steady part?",
      "Because the real charge at t = 0 is zero, and it is the sum of the two parts.",
      f"The sum is zero only if one part is minus the other: the steady part gives A cos δ = {sig(uC(Qs0))} μC, so the ring-down must give {sig(uC(-Qs0))} μC.",
      "The steady part is not zero at t = 0 because it describes a swing that has been running forever; it knows nothing about the switch.",
      "The real charge is zero then because the capacitor was empty before the switch closed, and its charge cannot jump.",
      "It cannot jump because charge reaches the plate only along the wire, at a finite rate, and cannot appear there out of nothing.",
      root="charge-conservation"),
  why("Why does the current give a second, separate condition?",
      "Because the current is dQ/dt, and two functions can have the same value at one instant while changing at different rates.",
      f"Here the steady part alone would already carry Aω sin δ = {sig(mA(Is0))} mA at t = 0, so the ring-down must carry {sig(mA(-Is0))} mA then.",
      "The two must cancel because the real current at t = 0 is zero.",
      "It is zero because the coil does not let the current jump from its value before the switch closed.",
      "A jump would take an infinite voltage L·dI/dt across the coil, by Faraday's law of induction.",
      root="maxwell"),
  why(f"Why is φ = {sig(deg(phi), 4)}° and not the angle a calculator gives from tan φ?",
      f"Because K cos φ is negative and K sin φ is positive, so φ must lie between 90° and 180°, while a calculator's arctan gives {sig(deg(math.atan(math.tan(phi))), 3)}°.",
      "The calculator cannot know, because tan φ = sin φ / cos φ is the same when both signs are flipped.",
      "Arctan is defined to return only angles between −90° and 90°, because tan takes every value once in that range.",
      "So the pair of signs, not the ratio alone, decides the quarter of the circle: negative cosine with positive sine means the second quarter.",
      "That is so because cos and sin are the horizontal and vertical coordinates of a point on a circle.",
      root="math")],
 # 7 current
 [why("Why is the steady current's amplitude Aω?",
      "Because the current is the rate of change of the charge, and the rate of change of A cos(ωt − δ) is −Aω sin(ωt − δ).",
      "The factor ω appears because a swing with twice the ω passes through the same charges twice as fast, so its rate of change is twice as large.",
      "In calculus this is the chain rule: the angle ωt − δ grows at the rate ω, and that rate multiplies the derivative.",
      "The cosine turns into minus sine because cosine falls fastest where it passes downward through zero, exactly where sine is at its maximum.",
      "That derivative is proved from the definition of a limit.",
      root="math-calculus"),
  why("Why does the ring-down part of the current have two terms, a sine and a cosine?",
      "Because the ring-down charge is a product, e^(−γt/2) times cos(ω′t + φ), and both factors change with time.",
      "The product rule gives one term for each changing factor: the oscillation changing gives ω′ sin, the envelope shrinking gives (γ/2) cos.",
      "Both come with a minus sign because the derivative of cos is −sin and the envelope's exponent is negative.",
      "The product rule holds because in a tiny time the product changes by (change of the first × second) + (first × change of the second), plus a piece too small to matter.",
      "That last piece is a product of two tiny changes, so it vanishes in the limit that defines the derivative.",
      root="math-calculus"),
  why("Why do those two terms merge into a single sine of size Kω₀?",
      "Because ω′ sin θ + (γ/2) cos θ is always a single sine, with size √(ω′² + γ²/4).",
      "And √(ω′² + γ²/4) = ω₀, because ω′² was defined as ω₀² − γ²/4.",
      "The single-sine form comes from sin(θ + β) = sin θ cos β + cos θ sin β, with ω′ = ω₀ cos β and γ/2 = ω₀ sin β.",
      f"Such an angle β exists because (ω′/ω₀)² + (γ/2ω₀)² = 1, just like cos² + sin²; here β = {sig(deg(beta), 3)}°.",
      "The angle-addition rule for the sine is a theorem of geometry.",
      root="math")],
 # 8 settle / overshoot
 [why(f"Why does the start-up last about {sig(ms(t_settle), 2)} ms?",
      f"Because the ring-down shrinks by the factor e^(−γt/2), and that factor is down to 1 % when γt/2 = ln 100 ≈ {sig(math.log(100))}.",
      f"With γ = {sig(g)} s⁻¹ that is t = 2 × {sig(math.log(100))} / {sig(g)} s.",
      f"γ has this value because γ = R/L = {sig(R)} Ω / {sig(L)} H: more resistance drains the ringing faster, more inductance holds it up longer.",
      "More resistance drains it faster because the heating rate I²R grows with R for the same current.",
      "More inductance holds it up longer because the coil then stores more energy, ½LI², at the same current, while the heating rate stays the same.",
      "So the fading time is set by stored energy ÷ rate of loss, which is energy conservation at work.",
      root="energy-conservation"),
  why(f"Why can the current swing past its final {sig(mA(I0))} mA, to {sig(mA(abs(I_big)))} mA?",
      f"Because at that moment the steady part ({sig(mA(Is_big))} mA) and the ring-down part ({sig(mA(It_big))} mA) have the same sign and add.",
      "At t = 0 they had opposite signs and cancelled, but they do not stay that way, because they swing at different frequencies, ω and ω′.",
      f"The ring-down's angle gains (ω′ − ω) × t on the steady one, about {sig(deg((wp - w) * 1e-3))}° in the first millisecond.",
      f"They would be exactly in step at about {sig(ms(t_align), 3)} ms, but the ring-down shrinks all the while, so the largest swing comes earlier, at {sig(ms(t_big), 3)} ms.",
      "The two parts add instead of disturbing each other because the circuit's equation is linear.",
      root="superposition"),
  why(f"Why is the steady size Aω = {sig(mA(I0))} mA also V₀/√(R² + (ωL − 1/(ωC))²)?",
      "Because it is the A from step 4 times ω, with top and bottom multiplied by L/ω: the top becomes V₀ and the bottom √((L(ω₀² − ω²)/ω)² + (Lγ)²).",
      f"There Lγ is R, and L(ω₀² − ω²)/ω is 1/(ωC) − ωL = {sig(Xc)} Ω − {sig(Xl)} Ω, because γ = R/L and ω₀² = 1/(LC). Squaring removes the sign, so the order does not matter.",
      "The coil and the capacitor enter as a difference because in a steady swing their voltages always have opposite signs: the capacitor's goes with Q, the coil's with Q″ = −ω²Q.",
      "Q″ is −ω²Q because taking the rate of change of a cosine twice gives the same cosine upside down, with one factor ω each time.",
      "That follows from the derivatives of cos and sin: cos turns into −sin, and sin turns into cos.",
      root="math-calculus"),
  why("Why does the circuit forget how it was started?",
      "Because the starting charge and current enter only through K and φ, and the part containing them fades away.",
      "They enter only there because A and δ were fixed completely by the source and by R, L and C, with no reference to t = 0: the steady part must balance f cos ωt at every moment, which leaves it no freedom.",
      "The part containing K and φ fades because the current it adds loses energy in the resistor and, as the source-off solution, it has no source of its own to refill it.",
      "The resistor takes that energy because the drifting electrons keep scattering off the atoms and leave them shaking harder: the resistor warms up.",
      "What has become heat is no longer in the coil and the capacitor, because the total energy stays the same.",
      root="energy-conservation")],
]
_W = iter(W)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)

steps = [
 step_w("Draw the circuit and fix the start",
  f"A source [[V₀ cos ωt|given]], a resistor [[R = {sig(R)} Ω|given]], a coil [[L = {sig(ms(L))} mH|given]] and a capacitor [[C = {sig(uC(C))} μF|given]] form one loop with a switch. The switch closes at t = 0. Call [[Q]] the charge on the plate that a positive current flows onto, so [[I = +dQ/dt|law]]. The capacitor starts empty, and the coil does not let the current jump, so [[both Q and I start at zero|given]].",
  r"I=\frac{dQ}{dt},\qquad \given{Q(0)=0},\qquad \given{I(0)=0}",
  what_if=[("If we called Q the charge on the other plate", "Q would have the opposite sign and I = −dQ/dt. The real current in the wire would be exactly the same."),
           (f"If the capacitor already held {sig(uC(V0 * C))} μC at t = 0", f"Q(0) would be {sig(uC(V0 * C))} μC (that is {sig(V0)} V across it) instead of 0. Only the start-up would change; the long-run swing would not."),
           ("If there were no coil in the loop (L = 0)", f"the current could jump: just after closing it would be V₀/R = {sig(mA(V0 / R))} mA instead of 0.")],
  measure=["Before connecting the source, put a multimeter on DC volts across the capacitor: it reads the potential difference between the plates, and Q = C × that reading. It should read 0.",
           "Measure L and C with an LCR meter: it applies a small AC test signal and works out L or C from the voltage and current. Choose a test frequency near 1 kHz.",
           "Measure the resistor and the coil's wire one at a time with a multimeter on ohms, disconnected from the circuit (the capacitor would block the meter's steady test current). Add the source's output resistance from its data sheet, because it carries the same current. The sum is R."],
  note="R means all the resistance in the loop. Many signal generators have 50 Ω inside, so this example needs a low-resistance amplifier between generator and circuit."),

 step_w("Walk around the loop",
  "At every instant three voltages add up to the source voltage: [[Q/C|law]] across the capacitor, [[R·I|law]] across the resistor and [[L·dI/dt|law]] across the coil. Put I = dQ/dt everywhere and divide by L. One equation for Q remains, with three combinations that matter: [[γ = R/L]], [[ω₀² = 1/(LC)]] and [[f = V₀/L]].",
  r"V_0\cos\omega t=\frac{Q}{C}+RI+L\frac{dI}{dt}\;\Rightarrow\;\hl{\ddot Q+\gamma\dot Q+\omega_0^2Q=f\cos\omega t}",
  what_if=[("With our example values", f"γ = {sig(R)}/{sig(L)} = {sig(g)} s⁻¹, ω₀ = {sig(w0)} rad/s (that is {sig(f0)} Hz) and f = {sig(V0)}/{sig(L)} = {sig(S.f)} A/s."),
           ("At the very first instant", f"Q = 0 and I = 0, so the whole {sig(V0)} V is across the coil and the current starts rising at V₀/L = {sig(slope0)} A/s: about {sig(mA(S.I(5e-6)), 2)} mA after 5 μs."),
           ("If V₀ were doubled", f"only f would change, to {sig(S2V.f)} A/s. γ and ω₀ belong to the circuit and stay the same.")],
  measure=["Put one oscilloscope channel across the resistor alone: it shows that resistor's voltage against time, and dividing by its own resistance gives the current.",
           "Use a differential probe across the capacitor: it shows Q/C against time. An ordinary scope probe reads the voltage between its tip and ground, so it can read directly only a part that has one end at ground.",
           "Measure all three voltages with differential probes, add them with the scope's math function and compare with the source trace: they should match at every instant."],
  note="Assumes ideal parts whose R, L and C do not change with current or frequency, and a circuit far smaller than the radio wavelength at this frequency."),

 step_w("Split the motion into two parts",
  "The charge does two things at once. One part is a [[steady swing|unknown]] that the source keeps going. The other is a [[ring-down|unknown]], the circuit's own oscillation that the sudden start sets off. Their sum still obeys the equation, because the left side is [[linear|law]]: it only adds up Q and its rates of change.",
  r"Q(t)=\underbrace{\hl{A\cos(\omega t-\delta)}}_{\text{steady}}+\underbrace{\hl{K\,e^{-\gamma t/2}\cos(\omega' t+\varphi)}}_{\text{ring-down}}",
  what_if=[("If we kept only the steady part", f"the formula would claim {sig(uC(Qs0))} μC on the plate at t = 0, when the capacitor is in fact empty."),
           ("If we kept only the ring-down part", "its left side would add up to 0 and not to f cos ωt: it would describe a circuit with the source switched off."),
           ("If the voltage across a part were not proportional (a diode, say)", "the two parts could not simply be added, and this method would fail.")],
  measure=["Record the capacitor voltage on an oscilloscope from the moment of switching. Late in the trace only the steady part is left.",
           "Extend that late, steady wave back to t = 0 in software and subtract it from the recording: what is left is the ring-down on its own.",
           "Let the circuit run, then switch the source to 0 V while its output stays connected: what the scope shows next is a pure ring-down with the same γ and ω′."],
  note="We write K for the constant that MIT's video calls C, because C is already the capacitance here. This form needs light damping, R < 2√(L/C)."),

 step_w("The steady part: how big and how late",
  f"Put A cos(ωt − δ) into the equation. The parts in step with Q and the parts a quarter cycle away must [[match separately]]. That gives two conditions, and from them the amplitude [[A = {sig(uC(A))} μC|unknown]] and the lag [[δ = {sig(deg(d))}°|unknown]], for a source at [[ω = {sig(w)} rad/s|given]] ({sig(f_drive)} Hz).",
  r"\hl{A=\frac{f}{\sqrt{(\omega_0^2-\omega^2)^2+\gamma^2\omega^2}}},\qquad \hl{\tan\delta=\frac{\gamma\omega}{\omega_0^2-\omega^2}}",
  what_if=[(f"If the source ran at ω₀ = {sig(w0)} rad/s", f"the first term under the root would vanish: A = f/(γω₀) = {sig(uC(Sres.A))} μC, almost twice as large, and δ = {sig(deg(Sres.d))}°."),
           (f"If the source ran much slower, at {sig(w_lo)} rad/s", f"A = {sig(uC(Slo.A))} μC, close to the battery value V₀C = {sig(uC(DC))} μC, and the charge would follow the source almost without lag (δ = {sig(deg(Slo.d))}°)."),
           (f"If it ran faster than ω₀, at {sig(w_hi)} rad/s", f"tan δ would be negative and δ = {sig(deg(Shi.d))}°, an angle between 90° and 180°; a calculator's arctan would show {sig(deg(Shi.d) - 180)}°, so add 180°.")],
  measure=[f"After the start-up has faded, read the peak voltage across the capacitor on an oscilloscope (differential probe): it shows A/C = {sig(Vc0)} V, more than the source's {sig(V0)} V. Multiply by C to get A.",
           f"Show source and capacitor voltage together and read the time between their peaks: δ in radians is that time × ω. Expect about {sig(us(d / w), 3)} μs.",
           "Sweep the signal generator's frequency and plot the capacitor voltage's amplitude at each setting: the curve peaks near ω₀."],
  note=f"For light damping the peak of A lies slightly below ω₀, at √(ω₀² − γ²/2) = {sig(math.sqrt(w0 ** 2 - g ** 2 / 2), 4)} rad/s here."),

 step_w("The ring-down: the circuit's own note",
  f"With the source term set to zero, the equation is that of a struck bell. It [[rings at ω′ = {sig(wp, 4)} rad/s]], set only by R, L and C, and it [[fades as e^(−γt/2)|warn]]: every {sig(ms(tau))} ms it shrinks to 1/e, about {sig(100 / math.e, 2)} % of what it was. Its size K and starting angle φ are still unknown.",
  r"\ddot Q+\gamma\dot Q+\omega_0^2Q=0\;\Rightarrow\; K e^{-\gamma t/2}\cos(\omega' t+\varphi),\quad \hl{\omega'=\sqrt{\omega_0^2-\tfrac{\gamma^2}{4}}}",
  what_if=[(f"If R were {sig(S40.R)} Ω", f"γ would double and the ring-down would shrink to 1/e in {sig(ms(2 / S40.g))} ms instead of {sig(ms(tau))} ms; ω′ would drop only slightly, to {sig(S40.wp, 4)} rad/s."),
           (f"If R were above {sig(Rcrit)} Ω, that is 2√(L/C)", "ω₀² − γ²/4 would be negative: no ringing at all; this part would just creep to zero. The formula with cos ω′t would have to be replaced."),
           ("If R could be 0", f"the ring-down would never fade, and the circuit would mix two frequencies, {sig(f_drive)} Hz and {sig(f0)} Hz, for ever.")],
  measure=["Set the source to 0 V with its output still connected and record the capacitor voltage in the scope's single-shot mode. Measure the time T′ between peaks: ω′ = 2π/T′.",
           "On the same trace compare two peaks one period T′ apart: γ = (2/T′) × ln(earlier ÷ later).",
           f"Show that source-off recording on a spectrum (FFT) display: one broad peak near {sig(fp)} Hz, not at the source's {sig(f_drive)} Hz. It is roughly {sig(g / (2 * math.pi), 1)} Hz wide at 70 % of its height, because the ring-down lasts only a few milliseconds. In the start-up itself this peak is hard to see, because it blurs into the source's."],
  note="Light damping is assumed, as in MIT's video. With heavy damping the start-up part is a sum of two plain exponentials."),

 step_w("Use the start to fix the last two unknowns",
  f"At t = 0 the steady part alone would give a charge of {sig(uC(Qs0))} μC and a current of {sig(mA(Is0))} mA. The real values are [[both zero|given]], so the ring-down must start at [[exactly the opposite]]. Two conditions, two unknowns: [[K = {sig(uC(K))} μC|unknown]] and [[φ = {sig(deg(phi), 4)}°|unknown]].",
  r"\hl{K\cos\varphi=-A\cos\delta},\qquad \hl{K\sin\varphi=\frac{A}{\omega'}\left(\omega\sin\delta+\frac{\gamma}{2}\cos\delta\right)}",
  what_if=[("If we used only Q(0) = 0 and took φ = 180°", f"K would be {sig(uC(Qs0))} μC, but the current at t = 0 would come out as {sig(mA(Is0 + (g / 2) * Qs0))} mA instead of 0."),
           ("If V₀ were doubled", f"A and K would both double (K = {sig(uC(S2V.K))} μC), while δ and φ would stay the same."),
           ("If the source ran exactly at ω₀", f"δ would be 90°, so K cos φ = 0, φ = {sig(deg(Sres.phi))}° and K = {sig(uC(Sres.K), 4)} μC, almost equal to A = {sig(uC(Sres.A))} μC.")],
  measure=["Subtract the late steady wave, extended back to t = 0, from the recorded capacitor voltage. The remainder at t = 0, times C, is K cos φ.",
           "Fit K e^(−γt/2) cos(ω′t + φ) to that remainder with curve-fitting software; it returns K and φ.",
           f"Trigger the scope on the switching moment and check the sum directly: both the capacitor voltage and the voltage across R must start from 0."],
  note="MIT's video says the two starting values give two equations for the two unknowns, but leaves writing them out and solving them to the viewer. K and φ would be different if the switch closed at another point of the source's cycle."),

 step_w("The current: take the rate of change",
  f"The question asks for the current, so take the rate of change of Q. The steady part becomes a swing of size [[Aω = {sig(mA(I0))} mA|unknown]]. The ring-down part becomes a fading swing whose amplitude starts at Kω₀ = {sig(mA(K * w0))} mA. For example, [[at t = {sig(ms(t1))} ms the current is {sig(mA(S.I(t1)))} mA|unknown]].",
  r"\hl{I(t)=-A\omega\sin(\omega t-\delta)-K e^{-\gamma t/2}\left[\omega'\sin(\omega' t+\varphi)+\tfrac{\gamma}{2}\cos(\omega' t+\varphi)\right]}",
  what_if=[("Check at t = 0", f"the first part gives {sig(mA(Is0))} mA and the second {sig(mA(-Is0))} mA: together 0, as the coil demands."),
           ("If we left out the ring-down part", f"we would predict {sig(mA(S.Is(t1)))} mA at t = {sig(ms(t1))} ms instead of {sig(mA(S.I(t1)))} mA."),
           ("If we forgot that the envelope also changes (the γ/2 term)", f"the formula would give {sig(mA(Is0 - K * wp * math.sin(phi)))} mA at t = 0 and not 0.")],
  measure=[f"Put an oscilloscope across a 1 Ω resistor in the loop (counted in R): it reads 1 mV for every 1 mA, so the steady peak shows as {sig(mA(I0))} mV.",
           "Clip an AC current probe around one wire: it senses the magnetic field around the wire and shows the current against time.",
           "Record Q/C with the scope and let its math function take the slope: C × slope is the current."],
  note=f"The same ring-down current can be written −Kω₀ e^(−γt/2) sin(ω′t + φ + β) with tan β = γ/(2ω′), here β = {sig(deg(beta))}°."),

 step_w("Start-up, then steady for good",
  f"During start-up the two parts drift in and out of step. The largest swing is [[{sig(mA(abs(I_big)))} mA|warn]], at {sig(ms(t_big), 3)} ms: {sig(over * 100, 2)} % above the final size. After about [[{sig(ms(t_settle), 2)} ms]] the fading factor e^(−γt/2) is down to 1 %, and what remains is practically a plain swing of [[{sig(mA(I0))} mA|unknown]] at the source's frequency. [[How it was switched on hardly matters any more.]]",
  r"t\gg\frac{2}{\gamma}:\quad \hl{I(t)\to-A\omega\sin(\omega t-\delta)},\qquad A\omega=\frac{V_0}{\sqrt{R^2+\left(\omega L-\frac{1}{\omega C}\right)^2}}=" + sig(mA(I0)) + r"\ \text{mA}",
  what_if=[(f"If the source ran at ω₀ = {sig(w0)} rad/s", f"the coil's and capacitor's voltages would cancel in the steady state and the current would build up to V₀/R = {sig(mA(Sres.I0))} mA, without overshooting."),
           (f"If R were only {sig(S2.R)} Ω", f"the 1 % time would be {sig(ms(t_set2), 2)} ms, and the current would surge to {sig(mA(big_2))} mA, about twice its final {sig(mA(S2.I0))} mA."),
           (f"If R were {sig(S40.R)} Ω", f"the 1 % time would halve to {sig(ms(t_set40), 2)} ms and the final swing would be {sig(mA(S40.I0))} mA.")],
  measure=["Use the scope in single-shot mode, triggered by the switching, to catch the start-up across a 1 Ω resistor; read the largest peak and the size of the late peaks.",
           f"For the steady current use a true-RMS multimeter on AC milliamps, in series: it reads the RMS value, {sig(mA(I0) / math.sqrt(2))} mA, which is the peak ÷ √2. Check that it is rated for {sig(f_drive / 1000, 2)} kHz and count its own resistance in R.",
           "Use a signal generator's burst mode with a 90° start phase, so the wave begins at the top of the cosine, and repeat the burst: the same start-up appears every time. Leave several times the 1 % time between bursts, and check on the scope that the output rests at 0 V there: some generators rest at the wave's starting value, which would charge the capacitor beforehand."],
  note=f"The steady current is ahead of the source by 90° − δ = {sig(lead)}°, because here the capacitor limits the current more than the coil (1/(ωC) = {sig(Xc)} Ω against ωL = {sig(Xl)} Ω). A real mechanical switch may bounce for a millisecond or so, which spoils the start-up; an electronic switch or burst mode avoids this. In this model the ring-down never reaches exactly zero; it just becomes too small to notice."),
]

exercise(
 "30-driven-rlc-switch-on", 30, "Switching on an AC-driven circuit", "Driven, damped oscillator: start-up and steady state",
 "RES.8-005 Fall 2012, Driven Harmonic Oscillators (problem 1 of the video)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/driven-harmonic-oscillators-1/",
 "A capacitor, a coil and a resistor are joined in series with an alternating source V₀ cos ωt. Until t = 0 the loop is open, the capacitor is empty and no current flows. At t = 0 the loop is closed. Find the current at any later time.",
 [("V₀", "peak voltage of the source", f"{sig(V0)} V (our example)"),
  ("ω", "driving frequency", f"{sig(w)} rad/s, about {sig(f_drive)} Hz (our example)"),
  ("R", "all the resistance in the loop", f"{sig(R)} Ω (our example)"),
  ("L", "inductance", f"{sig(ms(L))} mH (our example)"),
  ("C", "capacitance", f"{sig(uC(C))} μF (our example)")],
 steps,
 r"\begin{aligned}I(t)&=-A\omega\sin(\omega t-\delta)-K e^{-\gamma t/2}\left[\omega'\sin(\omega't+\varphi)+\tfrac{\gamma}{2}\cos(\omega't+\varphi)\right]\\ A&=\frac{V_0/L}{\sqrt{(\omega_0^2-\omega^2)^2+\gamma^2\omega^2}},\quad \tan\delta=\frac{\gamma\omega}{\omega_0^2-\omega^2}\\ K\cos\varphi&=-A\cos\delta,\quad K\sin\varphi=\frac{A}{\omega'}\left(\omega\sin\delta+\tfrac{\gamma}{2}\cos\delta\right)\end{aligned}",
 "Our equation, the steady amplitude A, the lag δ, the fading ring-down and the rule I = dQ/dt agree with MIT's video, which also assumes light damping. MIT states the two starting conditions Q(0) = 0 and dQ/dt(0) = 0, says they give two equations for the two constants, and leaves that algebra to the viewer, so the formulas for K and φ are ours, not MIT's. The build confirms them by simulating the loop equation step by step from rest for six different circuits, and checks the steady part against the impedance formula. The problem is symbolic; the numbers are our example.",
 course="8.03", verified="official",
)
