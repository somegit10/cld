import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Harmonic Oscillators with Damping": the problem worked in the video.
# A uniform rod pivoted at one end hangs straight down; a sharp tap gives it angular velocity
# thetadot(0); a drag torque -b*thetadot acts. Find theta(t) for heavy and light damping, and Q.
# MIT's results (symbolic): theta'' + gamma theta' + w0^2 theta = 0, gamma = b/I, I = ml^2/3;
#   heavy (gamma^2 > 4 w0^2): theta = thetadot0/(a2 - a1) * (e^{-a1 t} - e^{-a2 t});
#   light: theta = (thetadot0 / w') e^{-gamma t/2} sin(w' t), w' = sqrt(w0^2 - gamma^2/4);
#   Q = w0 / gamma.
# The transcript says "omega 0 squared = 3g over l"; the gravity torque acts at l/2, so it is 3g/(2l)
# (his own end-of-video summary writes 3g/2l). The final forms above do not depend on this.
# All numbers below are ours.
# ---------------------------------------------------------------------------
g = 9.81          # m/s^2
l = 1.00          # m      a metre stick (our example)
m = 0.150         # kg     (our example)
W0 = 0.500        # rad/s  angular velocity just after the tap (our example)
b_lt = 0.0200     # N m s  light damping: e.g. a small paddle in water (our example)
b_hv = 0.500      # N m s  heavy damping: e.g. a large paddle in thick oil (our example)

deg = 180 / math.pi
r_cm = l / 2
I = m * l ** 2 / 3
w0sq = 3 * g / (2 * l)
w0 = math.sqrt(w0sq)
w0sq_slip = 3 * g / l                       # the transcript's slip, for comparison only
b_crit = 2 * I * w0                         # gamma = 2 w0

# light damping
gl = b_lt / I
wp = math.sqrt(w0sq - gl ** 2 / 4)
Tp = 2 * math.pi / wp
T0 = 2 * math.pi / w0
A_lt = W0 / wp
th_lt = lambda t: A_lt * math.exp(-gl * t / 2) * math.sin(wp * t)
t_pk = math.atan2(2 * wp, gl) / wp          # first peak: tan(w' t) = 2 w'/gamma
th_pk = th_lt(t_pk)
t_e = 2 / gl                                # amplitude falls to 1/e
N_e0 = t_e / T0                             # oscillations (using w0, as MIT does)
N_ep = t_e / Tp                             # oscillations (using w')
Q = w0 / gl
Q_count = math.pi * N_ep
peak_ratio = math.exp(-gl * Tp / 2)         # ratio of successive same-side peaks
E_ratio = math.exp(-gl * Tp)
E_lost_frac = 1 - E_ratio

# heavy damping
gh = b_hv / I
disc = math.sqrt(gh ** 2 - 4 * w0sq)
a1 = (gh - disc) / 2
a2 = (gh + disc) / 2
B_hv = W0 / (a2 - a1)
th_hv = lambda t: B_hv * (math.exp(-a1 * t) - math.exp(-a2 * t))
t_hpk = math.log(a2 / a1) / (a2 - a1)
th_hpk = th_hv(t_hpk)

# ---- Independent checks ---------------------------------------------------
# 1. I and gravity torque coefficient from 200000 slices (no l/2 or 1/3 used)
N = 200000
dm = m / N
rs = [(i + 0.5) * l / N for i in range(N)]
I_sum = sum(dm * r * r for r in rs)
k_sum = sum(dm * g * r for r in rs)         # torque = -k_sum * sin(theta)
check(I_sum, I, "I from slices", rel=1e-8)
check(k_sum / I_sum, w0sq, "w0^2 from slices = 3g/2l", rel=1e-8)
assert abs(k_sum / I_sum - w0sq_slip) > 1, "slices must disagree with the 3g/l slip"

# 2. roots of the characteristic equation
check(a1 + a2, gh, "Vieta: a1 + a2 = gamma")
check(a1 * a2, w0sq, "Vieta: a1 * a2 = w0^2")
for s in (-a1, -a2):
    check(s * s + gh * s + w0sq + 1.0, 1.0, f"root {s} satisfies s^2 + gamma s + w0^2 = 0")
check((gl / 2) ** 2 + wp ** 2, w0sq, "light roots: |s|^2 = w0^2")

# 3. RK4 simulation of the linear equation vs both closed forms
def simulate(th0, om0, gam, tmax, nonlin=False, n=200000):
    dt = tmax / n; th, om = th0, om0; ths = [th]; oms = [om]; diss = 0.0
    acc = (lambda x, v: -w0sq * (math.sin(x) if nonlin else x) - gam * v)
    for _ in range(n):
        k1t, k1o = om, acc(th, om)
        k2t, k2o = om + 0.5 * dt * k1o, acc(th + 0.5 * dt * k1t, om + 0.5 * dt * k1o)
        k3t, k3o = om + 0.5 * dt * k2o, acc(th + 0.5 * dt * k2t, om + 0.5 * dt * k2o)
        k4t, k4o = om + dt * k3o, acc(th + dt * k3t, om + dt * k3o)
        vmid = om + 0.5 * dt * k2o
        th += dt / 6 * (k1t + 2 * k2t + 2 * k3t + k4t)
        om += dt / 6 * (k1o + 2 * k2o + 2 * k3o + k4o)
        diss += gam * I * vmid * vmid * dt
        ths.append(th); oms.append(om)
    return dt, ths, oms, diss

dt, ths, oms, diss = simulate(0.0, W0, gl, 12.0)
for tt in (0.2, 1.0, 3.3, 7.7, 11.5):
    i = round(tt / dt)
    check(round(ths[i], 7), round(th_lt(i * dt), 7), f"light sim theta({tt}) vs formula")
i_pk = max(range(len(ths) // 4), key=lambda i: ths[i])
check(round(i_pk * dt, 3), round(t_pk, 3), "light first peak time sim vs formula", rel=2e-3)
check(ths[i_pk], th_pk, "light first peak angle sim vs formula", rel=1e-6)
# successive peaks shrink by e^{-gamma T'/2}
pks = [i for i in range(1, len(ths) - 1) if ths[i - 1] < ths[i] >= ths[i + 1] and ths[i] > 0]
check(ths[pks[1]] / ths[pks[0]], peak_ratio, "peak ratio sim vs e^{-gamma T'/2}", rel=1e-5)
# energy bookkeeping: E(0) - E(end) = energy dissipated by the drag torque
# gyroscope claim: a positive peak of thetadot comes just BEFORE theta crosses zero upward
i_wpk = max(range(int(Tp / 2 / dt), int(1.5 * Tp / dt)), key=lambda i: oms[i])
i_up = next(i for i in range(int(Tp / 2 / dt), len(ths)) if ths[i - 1] < 0 <= ths[i])
assert i_wpk < i_up and ths[i_wpk] < 0, "thetadot peak should precede the upward zero crossing"
E = lambda th, om:0.5 * I * om ** 2 + 0.5 * I * w0sq * th ** 2
check(E(0, W0) - E(ths[-1], oms[-1]), diss, "energy lost = integral of b*thetadot^2 dt", rel=1e-4)

dth, thh, omh, _ = simulate(0.0, W0, gh, 4.0)
for tt in (0.05, 0.237, 1.0, 3.0):
    i = round(tt / dth)
    check(round(thh[i], 8), round(th_hv(i * dth), 8), f"heavy sim theta({tt}) vs formula")
assert min(thh[1:]) > 0, "heavy damping never crosses vertical"
i_hpk = max(range(len(thh)), key=lambda i: thh[i])
check(round(i_hpk * dth, 3), round(t_hpk, 3), "heavy peak time sim vs formula", rel=2e-3)

# 4. full sin(theta) equation stays close to the small-angle answer
_, thn, _, _ = simulate(0.0, W0, gl, 4.0, nonlin=True)
pk_nl = max(thn[: len(thn) // 2])
nl_pct = 100 * (pk_nl / th_pk - 1)
assert abs(nl_pct) < 0.5, nl_pct
sin_err_pct = 100 * (th_pk - math.sin(th_pk)) / th_pk

# 5. Q: counting oscillations vs w0/gamma
Q_diff_pct = 100 * abs(Q_count / Q - 1)
assert Q_diff_pct < 0.5
check(Q, math.pi * N_e0, "Q = pi * (oscillations to 1/e, with period 2pi/w0)")
check(E_lost_frac, 1 - math.exp(-2 * math.pi * gl / wp), "energy lost per cycle")

# ---- what-if numbers --------------------------------------------------------
I_tip = m * l ** 2
b_2 = 2 * b_lt; Q_2 = w0 / (b_2 / I)
l_half = 0.5; w0_half = math.sqrt(3 * g / (2 * l_half))
w0_moon = math.sqrt(3 * 1.62 / (2 * l))
gh_c = b_crit / I
B_crit_pk_t = 1 / w0                         # critical: theta = W0 t e^{-w0 t}, peak at t = 1/w0
th_crit_pk = W0 * B_crit_pk_t * math.exp(-1)
b_vh = 5.0; gvh = b_vh / I; a1v = (gvh - math.sqrt(gvh ** 2 - 4 * w0sq)) / 2
slow_time_hv = 1 / a1                        # time for the slow exponential to fall by e
slow_time_vh = 1 / a1v
m2 = 2 * m; I2 = m2 * l ** 2 / 3; g2 = b_lt / I2; Q_m2 = w0 / g2
t_e_2 = 2 / (b_2 / I)
pct_e10 = math.exp(-gl * 10 * Tp / 2)
W0_2 = 2 * W0
Q_air = 300.0; t_e_air = 2 * Q_air / w0
Q_1 = 1.0; wp_q1 = w0 * math.sqrt(1 - 1 / (4 * Q_1 ** 2))

W = [
 # step 1: picture
 [why("Why does the tap change the rod's angular velocity but not its angle?",
      "Because the tap is very short: during it the rod turns only by (its angular velocity) × (the tap's duration), and that product shrinks to zero for a sharp enough tap.",
      "That product shrinks to zero because the angular velocity stays finite during the tap (it only rises from 0 to Ω): its change equals (torque × duration) ÷ I, and a sharp tap delivers a large torque for a short time, so that product is a definite, finite amount.",
      "Its change equals (torque × duration) ÷ I because the angular acceleration is τ/I at every instant, and adding up angular acceleration × tiny time over the tap gives the total change in angular velocity.",
      "The angular acceleration is τ/I because τ = Iα holds for a rigid body turning about a fixed pivot.",
      "τ = Iα holds because it is what Newton's second law, F = ma, gives for each small piece of the rod, once the forces are multiplied by their distances from the pivot and added up (the pivot's own force has zero lever arm and drops out).",
      root="newton2"),
  why(f"Why is the moment of inertia ml²/3 = {sig(I)} kg·m²?",
      f"Because I is the sum of (mass × distance² from the pivot) over every piece of the rod, and for a uniform rod that sum works out to ml²/3 = {sig(m)} kg × ({sig(l)} m)² ÷ 3 = {sig(I)} kg·m² (only a third of ml², because pieces near the pivot have tiny r² and add almost nothing).",
      "For a uniform rod, a slice of length dr at distance r has mass (m/l)dr and contributes (m/l) r² dr; adding these from r = 0 to r = l gives (m/l) × l³/3 = ml²/3.",
      "Adding r² dr from 0 to l gives l³/3 because r³/3 has r² as its rate of change, and adding up a rate of change gives the total change, l³/3 − 0.",
      "r³/3 has rate of change r² because increasing r by a tiny dr increases r³ by about 3r² dr (the other terms are far smaller), so r³/3 grows by r² dr.",
      "r³ grows by about 3r² dr because multiplying out (r + dr)³ gives r³ + 3r² dr + 3r dr² + dr³, and the last two terms contain dr² or dr³, which vanish much faster than dr as dr shrinks.",
      root="math-calculus")],
 # step 2: torques
 [why("Why is gravity's torque −mg(l/2) sin θ?",
      "Because the weight mg acts as if at the centre of mass, l/2 from the pivot, with lever arm (l/2) sin θ; the minus sign records that this torque always turns the rod back toward vertical (clockwise when θ is positive).",
      "It acts as if at the centre of mass because the torques on all the slices, each −(dm g) × (r sin θ), add up to −g sin θ × (sum of dm r), and that sum is m × (l/2) by the definition of the centre of mass (the middle, for a uniform rod).",
      "Each slice's torque is −(dm g)(r sin θ) because torque is force × lever arm, the slice's weight pulls straight down, and the horizontal distance from the pivot to a point r along a rod tilted by θ from the vertical is r sin θ (minus, because it turns the slice toward smaller θ).",
      "Each slice's weight is dm × g, with the same g for every slice, because near Earth's surface everything falls with the same acceleration g whatever its mass, and by F = ma the force giving mass dm that acceleration is dm × g.",
      "That g is the same for every slice is also what lets g come out of the sum in the line above; without it, the 'centre of gravity' would not sit at the centre of mass.",
      root="gravity-g"),
  why("Why is the drag torque −b θ̇, proportional to the angular velocity and opposite to it?",
      "Because that is the damping model the problem chooses (the lecturer says he picks it because the resulting equation can be solved exactly); the minus sign makes it oppose the rotation whichever way the rod turns, so it always takes energy out.",
      "The model is realistic for slow motion through a thick fluid such as oil or glycerine, where the drag is set by the fluid's viscosity rather than by the fluid's own momentum (low Reynolds number).",
      "Viscous drag is proportional to speed because the fluid next to the moving paddle is dragged along with it, and the resisting stress between neighbouring fluid layers is proportional to how fast they slide past each other, which here is proportional to the paddle's speed.",
      "The fluid's own momentum can be ignored at low speed because the force needed to push fluid out of the way grows like speed², while the viscous force grows only like speed, so at low enough speed viscosity wins (fast motion through air is the opposite case, with drag closer to speed²).",
      "That the sliding resistance of water, oil and similar 'Newtonian' fluids is proportional to the sliding rate is an empirical property, measured for each fluid as its viscosity; it is not derived here.",
      root="measurement"),
  why("Why may we replace sin θ by θ?",
      f"Because for small angles sin θ and θ (in radians) are almost equal: sin θ = θ − θ³/6 + …, so the relative error is about θ²/6; at our largest angle, {sig(th_pk)} rad ({sig(th_pk * deg)}°), that is {sig(sin_err_pct, 2)}%.",
      "The series sin θ = θ − θ³/6 + … holds because a smooth function near 0 is rebuilt from its value and derivatives there: the coefficient of θⁿ is the n-th derivative at 0 divided by n! (Taylor's theorem).",
      "The derivatives of sin at 0 cycle through 0, 1, 0, −1, which gives exactly the coefficients 1 (for θ), −1/3! = −1/6 (for θ³), and so on.",
      "They cycle because the rate of change of sin is cos and the rate of change of cos is −sin.",
      "Those rates hold when the angle is in radians: then a tiny turn dθ moves the point on the unit circle a distance dθ at right angles to its radius, so its height (sin θ) grows by cos θ · dθ and its sideways position (cos θ) shrinks by sin θ · dθ.",
      root="math")],
 # step 3: equation of motion
 [why(f"Why is ω₀² = 3g/(2l) = {sig(w0sq)} s⁻², and not 3g/l?",
      f"Because dividing Iθ̈ = −mg(l/2)θ − bθ̇ by I leaves ω₀² = (mg·l/2) ÷ (ml²/3) = 3g/(2l) = 3 × {sig(g)} ÷ (2 × {sig(l)}) = {sig(w0sq)} s⁻²; 3g/l (what the transcript says at this point) would need a gravity torque of mgl, as if the whole weight hung at the tip.",
      "The gravity-torque coefficient is mg·l/2, not mg·l, because the weight acts as if at the centre of mass, which for a uniform rod is at its middle, l/2 from the pivot (step 2).",
      "It acts as if at the centre of mass because the slice torques (dm g)(r sin θ) add up to g sin θ × (sum of dm r), and that sum is m × (centre-of-mass distance) by definition; the build checks the result by adding up 200 000 slices of the rod.",
      "Taking g out of the sum like that is allowed only because every slice has the same g.",
      "Every slice has the same g because near Earth's surface everything falls with the same acceleration whatever its mass, and over a 1 m rod g changes with height by only about 3 parts in 10 million.",
      root="gravity-g"),
  why("Why does the mass cancel from ω₀² but not from γ = b/I?",
      "Because ω₀² = mg(l/2) ÷ (ml²/3): the m from the weight on top cancels the m from I below; γ = b/I has m only below, because the drag torque is set by the paddle and the fluid, not by the rod's mass, so a heavier rod is slowed less by the same paddle.",
      "The m on top and the m below can cancel because each slice's weight, dm × g, is proportional to the very same dm that resists being swung round (dm × r² in I).",
      "That is so because gravity pulls on a body in proportion to its inertial mass: gravitational mass and inertial mass are equal.",
      "We can tell they are equal because, if they were not, bodies of different mass or material would fall with different accelerations, and they do not.",
      "Free-fall and torsion-balance experiments find the same acceleration for all materials to better than 1 part in 10¹⁴.",
      root="gravity-g")],
 # step 4: characteristic equation
 [why("Why try θ = e^{st}?",
      "Because the equation adds θ̈, γθ̇ and ω₀²θ with constant coefficients, and an exponential is the one function whose rate of change is just a constant times itself.",
      "With θ = e^{st}, θ̇ = s e^{st} and θ̈ = s² e^{st}, so every term is (a number) × e^{st}, and the equation becomes (s² + γs + ω₀²) e^{st} = 0.",
      "e^{st} is never zero, so we can divide by it, leaving the ordinary quadratic s² + γs + ω₀² = 0.",
      "Two different roots give two independent solutions, and any mixture of them also solves the equation, because the equation is linear (each term contains θ or its derivatives only to the first power).",
      "Two independent solutions are all there is, because a second-order linear equation's solution is fixed once θ(0) and θ̇(0) are chosen, and a mixture of two solutions has exactly two free constants to match them.",
      root="math"),
  why("Why does comparing γ with 2ω₀ decide whether the rod swings back past vertical?",
      "Because the roots are s = −γ/2 ± √(γ²/4 − ω₀²) (completing the square: s² + γs + ω₀² = (s + γ/2)² − (γ²/4 − ω₀²)), so γ > 2ω₀ gives two real negative roots, and γ < 2ω₀ gives an imaginary square root, ±iω′.",
      "Real negative roots make θ a mix of two decaying exponentials, which (for our start, vertical and moving) never cross zero again; imaginary parts ±iω′ bring in e^{±iω′t} = cos ω′t ± i sin ω′t, so θ oscillates inside a shrinking factor e^{−γt/2}.",
      "e^{±iω′t} = cos ω′t ± i sin ω′t is Euler's formula, e^{ix} = cos x + i sin x.",
      "Euler's formula holds because both sides obey the same rule, 'rate of change = i × itself', and both equal 1 at x = 0.",
      "Two functions obeying that rule and starting equal must stay equal: their difference d starts at 0 and has d′ = i d, so the rate of change of |d|² is d̄′d + d̄d′ = −i|d|² + i|d|² = 0, and |d| stays 0.",
      root="math"),
  why(f"Why is the dividing line b = 2Iω₀ = {sig(b_crit)} N·m·s?",
      f"Because the boundary is γ = 2ω₀ and γ = b/I, so b = 2Iω₀ = 2 × {sig(I)} × {sig(w0, 4)} = {sig(b_crit)} N·m·s (our heavy b = {sig(b_hv)} is {sig(b_hv / b_crit)} times this; our light b = {sig(b_lt)} is far below it).",
      "γ = b/I because dividing the drag torque −bθ̇ by I (to get θ̈ alone, step 3) turns b into b/I.",
      "We divide by I because Iθ̈ = total torque (τ = Iα): the angular acceleration is the total torque divided by the moment of inertia.",
      "τ = Iα holds for a rigid rod on a fixed pivot because applying F = ma to each small piece, multiplying by its distance from the pivot and adding up gives (sum of torques) = (sum of dm r²) × θ̈.",
      "In that sum the pivot's force drops out because its lever arm is zero, and the forces the pieces exert on each other cancel in equal and opposite pairs along the line joining them.",
      root="newton2")],
 # step 5: heavy damping
 [why("Why are the two constants equal and opposite, +B and −B, with B = Ω/(α₂ − α₁)?",
      f"Because writing θ = C₁e^{{−α₁t}} + C₂e^{{−α₂t}}, the start gives θ(0) = C₁ + C₂ = 0 (rod vertical) and θ̇(0) = −α₁C₁ − α₂C₂ = Ω (the tap); so C₂ = −C₁ = −B and B(α₂ − α₁) = Ω, giving B = {sig(W0)} ÷ ({sig(a2, 4)} − {sig(a1, 4)}) = {sig(B_hv, 4)} rad.",
      "Those two starting equations hold because at t = 0 each e^{−αt} equals 1 and has rate of change −α.",
      "e^{−αt} has rate of change −α e^{−αt} by the chain rule: e^u changes at the rate e^u × (rate of change of u), and u = −αt changes at rate −α; at t = 0, e⁰ = 1.",
      "e^u changes at the rate e^u because e^u = 1 + u + u²/2! + u³/3! + …, and taking the rate of change of each term turns it into the term before it, giving back the same series.",
      "Each term turns into the one before because the rate of change of uⁿ/n! is n uⁿ⁻¹/n! = uⁿ⁻¹/(n − 1)!.",
      root="math-calculus"),
  why("Why does the heavily damped rod never swing back past vertical?",
      "Because θ = B(e^{−α₁t} − e^{−α₂t}) with B > 0 and α₁ < α₂, so the first exponential is always the larger one for t > 0, and θ stays positive.",
      "e^{−α₁t} > e^{−α₂t} for t > 0 because their ratio is e^{(α₂ − α₁)t}, and that is greater than 1 whenever (α₂ − α₁)t > 0.",
      "e^x > 1 for every x > 0 because e^x = 1 + x + x²/2! + …, and for positive x every term after the 1 is positive.",
      "That series is e^x because e^x is its own rate of change and equals 1 at x = 0, which makes every derivative at 0 equal to 1, so the Taylor coefficients are 1/n!.",
      "The series really adds up to e^x for every x (not only small x) because the n! in the denominators eventually grows faster than any power xⁿ, so the leftover terms shrink to zero.",
      root="math")],
 # step 6: light damping
 [why("Why is the lightly damped motion a sine (not a cosine) inside the shrinking envelope?",
      f"Because θ = e^{{−γt/2}}(C cos ω′t + D sin ω′t), which at t = 0 is just C (cos 0 = 1, sin 0 = 0); the rod starts vertical, so C = 0 and only the sine is left. (Then θ̇(0) = Dω′ = Ω gives D = {sig(W0)} ÷ {sig(wp, 4)} = {sig(A_lt, 4)} rad = {sig(A_lt * deg)}°.)",
      "θ has that cosine-plus-sine form because the roots are −γ/2 ± iω′, and by Euler's formula e^{(−γ/2 ± iω′)t} = e^{−γt/2}(cos ω′t ± i sin ω′t); adding or subtracting these two solutions gives the cosine piece and the sine piece separately.",
      "Adding or subtracting solutions (and multiplying them by constants) is allowed because the equation is linear: any mixture of solutions is again a solution.",
      "That is because for a mixture, each term (θ̈, γθ̇, ω₀²θ) is the same mixture of that term for the separate solutions, so the left side is the same mixture of zeros, which is zero.",
      "Each term mixes that way because the rate of change of a sum is the sum of the rates of change, and a constant factor passes straight through, since a rate of change is a limit of (change ÷ small time) and changes add.",
      root="math"),
  why(f"Why is ω′ = √(ω₀² − γ²/4) = {sig(wp, 5)} rad/s slightly less than ω₀ = {sig(w0, 5)} rad/s?",
      f"Because the roots are s = −γ/2 ± iω′ with ω′² = ω₀² − γ²/4, and subtracting a positive γ²/4 makes ω′ smaller; here γ²/4 = {sig(gl ** 2 / 4)} s⁻² is tiny next to ω₀² = {sig(w0sq)} s⁻², so ω′ is lower by only {sig(100 * (1 - wp / w0), 2)}%.",
      "ω′² = ω₀² − γ²/4 because the product of the two roots of s² + γs + ω₀² = 0 is ω₀², and for −γ/2 ± iω′ that product is (γ/2)² + ω′² (using i² = −1), so γ²/4 + ω′² = ω₀².",
      "The product of the roots equals the constant term because (s − s₁)(s − s₂) = s² − (s₁ + s₂)s + s₁s₂, and comparing with s² + γs + ω₀² term by term gives it.",
      "We may compare term by term because two polynomials that are equal for every s must have equal coefficients.",
      "That is because their difference is a polynomial that is zero for every s, and a polynomial with any non-zero coefficient has at most as many roots as its degree, not infinitely many.",
      root="math")],
 # step 7: envelope
 [why("Why does the amplitude shrink by the same fraction every swing?",
      f"Because the envelope is e^{{−γt/2}}, and an exponential multiplies by the same factor in every equal stretch of time: e^{{−γ(t + T′)/2}} = e^{{−γt/2}} × e^{{−γT′/2}}; with one period T′ = {sig(Tp, 4)} s that factor is {sig(peak_ratio, 4)}.",
      "The envelope is e^{−γt/2} because the roots are −γ/2 ± iω′, and e^{(−γ/2 ± iω′)t} = e^{−γt/2} × e^{±iω′t}, where the second factor only oscillates (its size is always 1).",
      "Each root has real part −γ/2 because the two roots add to −γ, and complex-conjugate roots share their real part, so each has half the sum.",
      "The roots add to −γ because (s − s₁)(s − s₂) = s² − (s₁ + s₂)s + s₁s₂ must match s² + γs + ω₀² term by term.",
      "They are complex conjugates because the quadratic has real coefficients: taking the complex conjugate of the true equation s² + γs + ω₀² = 0 shows that the mirror image of a root is also a root.",
      root="math"),
  why("Why does the energy decay twice as fast, as e^{−γt}?",
      "Because the swing's energy is proportional to the amplitude squared, and (e^{−γt/2})² = e^{−γt}.",
      "Energy ∝ amplitude² because at the turning points it is all potential energy, ½ I ω₀² θ_max² (small angles), which grows as θ_max².",
      "The potential energy is ½ I ω₀² θ² = ½ mg(l/2)θ² because the centre of mass rises by (l/2)(1 − cos θ) ≈ (l/2)θ²/2 above its lowest point (using cos θ ≈ 1 − θ²/2 for small θ), and raising a weight mg by h stores mgh.",
      "Raising a weight mg by height h stores mgh of potential energy because gravity does work −mgh on the way up, and gives that same amount back as it falls.",
      "Gravity's work on the way up is −mgh because work is force × distance along the force, and the weight mg points down while the centre of mass moves up by h.",
      root="def-work-energy")],
 # step 8: Q
 [why("Why is Q = ω₀/γ?",
      f"Because Q is defined as π × (number of oscillations while the amplitude falls to 1/e); the amplitude reaches 1/e at t = 2/γ, and each oscillation takes about 2π/ω₀, so that number is (2/γ) ÷ (2π/ω₀) = ω₀/(πγ), and π times it is ω₀/γ = {sig(w0, 4)} ÷ {sig(gl)} = {sig(Q, 3)} (counting with the exact period 2π/ω′ gives {sig(Q_count, 4)}, only {sig(Q_diff_pct, 1)}% different).",
      "The amplitude reaches 1/e at t = 2/γ because the envelope e^{−γt/2} equals e^{−1} exactly when γt/2 = 1.",
      "The envelope is e^{−γt/2} because the roots are −γ/2 ± iω′, so θ ∝ e^{−γt/2} × (a pure oscillation of size 1) (step 7).",
      "Each root has real part −γ/2 because the two roots add to −γ and, as complex conjugates, share their real part.",
      "The roots add to −γ because (s − s₁)(s − s₂) = s² − (s₁ + s₂)s + s₁s₂ must match s² + γs + ω₀² term by term.",
      root="math"),
  why(f"Why does each cycle lose {sig(100 * E_lost_frac, 3)}% of the energy here, and why is the handy rule '2π/Q per cycle' only good when Q is large?",
      f"Because the energy goes as e^{{−γt}} (step 7), so over one period T′ it is multiplied by e^{{−γT′}} and the fraction lost is exactly 1 − e^{{−γT′}}; here γT′ = {sig(gl * Tp, 3)}, giving {sig(100 * E_lost_frac, 3)}%. The rule replaces 1 − e^{{−x}} by x, with x = γT′ ≈ γ × 2π/ω₀ = 2π/Q = {sig(100 * 2 * math.pi / Q, 3)}% for our Q of {sig(Q, 3)}: an overestimate. For Q = 100 the rule would be off by only about 3%.",
      f"Replacing 1 − e^{{−x}} by x is good only for small x because e^{{−x}} = 1 − x + x²/2 − …, so 1 − e^{{−x}} = x − x²/2 + …; the x²/2 term is negligible for small x, but at our x = {sig(gl * Tp, 3)} it is {sig((gl * Tp) ** 2 / 2, 2)}, far from negligible.",
      "e^{−x} = 1 − x + x²/2 − … because a function's Taylor coefficients are its derivatives at 0 divided by n!, and every derivative of e^{−x} at 0 is +1 or −1, alternating.",
      "They alternate because the rate of change of e^{−x} is −e^{−x} (chain rule), so each further derivative flips the sign, starting from e⁰ = 1.",
      "The series adds up to e^{−x} for every x because the n! in the denominators eventually grows faster than any power xⁿ, so the leftover terms shrink to zero.",
      root="math")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Picture: a hanging rod, a tap, and something that drags",
  f"A uniform rod of length [[l = {sig(l)} m|given]] and mass [[m = {sig(m)} kg|given]] hangs straight down from a pivot at its top end. We measure its angle [[θ]] from the vertical, [[anticlockwise positive|law]]. A sharp tap while it hangs still leaves it at [[θ(0) = 0|given]] but turning at [[θ̇(0) = Ω = {sig(W0)} rad/s|given]]. Its moment of inertia about the pivot is ml²/3 = [[{sig(I)} kg·m²]].",
  r"\given{\theta(0)=0},\quad \given{\dot\theta(0)=\Omega}=" + sig(W0) + r"\ \text{rad/s},\qquad \hl{I=\tfrac{1}{3}ml^2}=" + sig(I) + r"\ \text{kg}\cdot\text{m}^2",
  what_if=[(f"If the same mass were all at the tip", f"I would be ml² = {sig(I_tip)} kg·m², three times bigger, so the same tap torque would give a third of the angular velocity."),
           (f"If the tap gave {sig(W0_2)} rad/s instead", f"every angle later in the problem doubles (the equation is linear), e.g. the first peak in step 6 becomes {sig(2 * th_pk * deg)}° instead of {sig(th_pk * deg)}°.")],
  measure=["A phone taped flat to the rod, running a sensor app: its gyroscope reads angular velocity about each axis in rad/s, so the spike right after the tap gives Ω directly (a phone weighs more than our 150 g rod, so in practice use a heavier rod or include the phone in I).",
           "A rotary encoder on the pivot shaft counts slots as the shaft turns and reports the angle θ; differences between readings over time give θ̇.",
           "Weigh the rod on a kitchen scale (reads mass in g) and measure its length with a tape; I = ml²/3 then follows for a uniform rod."],
  note="Assumes a rigid, uniform rod and a frictionless pivot; any pivot friction would add to the damping."),

 step_w("Two torques: gravity pulls it back, drag fights the motion",
  f"Gravity's weight acts at the middle, l/2 from the pivot, giving torque [[−mg(l/2) sin θ|law]]: always back toward vertical. The drag torque is [[−b θ̇|law]]: proportional to the angular velocity and opposite to it. For small angles we use [[sin θ ≈ θ]] (error {sig(sin_err_pct, 2)}% at our largest angle).",
  r"\tau_\text{grav}=-mg\tfrac{l}{2}\sin\theta\approx -\law{mg\tfrac{l}{2}\,\theta},\qquad \tau_\text{drag}=-\law{b\,\dot\theta}",
  what_if=[("If the drag were proportional to θ̇² (air at higher speed)", "the equation would no longer be linear: doubling the tap would not simply double the motion, and the exact exponential solutions below would no longer apply."),
           ("If we forgot the minus sign on the drag", "the 'drag' would push the rod along its motion, feeding in energy: the swing would grow instead of dying away."),
           (f"At θ = 10°", f"the gravity torque is {sig(m * g * r_cm * math.sin(math.radians(10)), 4)} N·m; with sin θ replaced by θ it is {sig(m * g * r_cm * math.radians(10), 4)} N·m, {sig(100 * (math.radians(10) / math.sin(math.radians(10)) - 1), 2)}% too big.")],
  measure=["Hold the rod at a known angle with a spring scale hooked at its tip, pulling at right angles to the rod: the scale reads force in N, and force × l is the gravity torque it balances.",
           f"Find b from the decay (step 7): film the swing, read successive peak angles on the same side (one period T′ apart), and use b = 2I × ln(earlier peak ÷ next peak)/T′; with our b = {sig(b_lt)} N·m·s each same-side peak should be {sig(peak_ratio, 3)} of the previous one.",
           "A torque sensor on a motor that turns the rod steadily through the fluid at a few known speeds reads the drag torque in N·m; the slope of torque vs angular speed is b, if the drag really is linear."],
  note="Linear drag is a model: it fits slow motion in a viscous fluid or an eddy-current brake. It is not a law, and fast motion through air is closer to speed²."),

 step_w("The equation of motion",
  f"Total torque = I × angular acceleration. Dividing by I puts it in standard form with [[ω₀² = 3g/(2l) = {sig(w0sq)} s⁻²]] (so ω₀ = {sig(w0, 4)} rad/s) and [[γ = b/I]]. For our light paddle γ = {sig(gl)} s⁻¹; for our heavy one γ = {sig(gh)} s⁻¹.",
  r"I\ddot\theta=-mg\tfrac{l}{2}\theta-b\dot\theta\;\Rightarrow\;\hl{\ddot\theta+\gamma\dot\theta+\omega_0^2\theta=0},\quad \omega_0^2=\tfrac{3g}{2l},\ \gamma=\tfrac{b}{I}",
  what_if=[(f"If the rod were half as long ({sig(l_half)} m)", f"ω₀ would rise to {sig(w0_half, 4)} rad/s (×√2), since ω₀² = 3g/(2l)."),
           (f"If the rod were twice as heavy ({sig(m2)} kg) with the same paddle", f"ω₀ would be unchanged, but γ = b/I would halve to {sig(g2)} s⁻¹: a heavier rod is slowed less."),
           ("On the Moon (g = 1.62 m/s²)", f"ω₀ would fall to {sig(w0_moon, 3)} rad/s; γ would not change, because drag does not depend on g.")],
  measure=[f"Let the rod swing gently with no paddle and time 10 full back-and-forth swings with a stopwatch: T₀ = 2π/ω₀ should be {sig(T0, 4)} s, so 10 swings take {sig(10 * T0, 3)} s.",
           "A phone gyroscope on the rod gives θ̇(t); integrating that trace gives θ(t) and differentiating it gives θ̈(t), and a least-squares fit of θ̈ = −ω₀²θ − γθ̇ to the data gives both coefficients.",
           "A photogate at the bottom of the swing, with the rod's tip passing through its beam: it records the times the beam is blocked, and every second blocking marks one full period, so with no paddle it gives T₀ = 2π/ω₀ and hence ω₀."],
  note="The video transcript writes ω₀² = 3g/l at this point; that would put the weight at the tip. The gravity torque acts at l/2, so ω₀² = 3g/(2l), as the lecturer's own summary states."),

 step_w("Try an exponential: the drag decides the kind of motion",
  f"Putting θ = e^{{st}} in turns the equation into [[s² + γs + ω₀² = 0]]. Its roots are s = −γ/2 ± √(γ²/4 − ω₀²). If [[γ > 2ω₀|warn]] they are real: the rod creeps back without swinging. If [[γ < 2ω₀]] they are complex: it swings with shrinking amplitude. The dividing drag is [[b = 2Iω₀ = {sig(b_crit)} N·m·s]].",
  r"s^2+\gamma s+\omega_0^2=0\;\Rightarrow\; s=-\tfrac{\gamma}{2}\pm\sqrt{\tfrac{\gamma^2}{4}-\omega_0^2},\qquad b_\text{crit}=2I\omega_0=" + sig(b_crit) + r"\ \text{N}\cdot\text{m}\cdot\text{s}",
  what_if=[(f"With our heavy paddle, γ = {sig(gh)} s⁻¹", f"the roots are s = −{sig(a1, 4)} s⁻¹ and −{sig(a2, 4)} s⁻¹: both real, so no swinging."),
           (f"With our light paddle, γ = {sig(gl)} s⁻¹", f"the roots are s = −{sig(gl / 2)} ± {sig(wp, 4)}i s⁻¹: complex, so it swings."),
           (f"Exactly at b = {sig(b_crit)} N·m·s (critical damping)", f"the two roots merge at s = −ω₀ and θ = Ω t e^{{−ω₀t}}: it reaches {sig(th_crit_pk * deg)}° at t = 1/ω₀ = {sig(1 / w0)} s and returns faster than any heavier damping, still without overshoot.")],
  measure=["Video the rod after the tap and track the tip frame by frame (free apps like Tracker do this): the angle-vs-time curve either crosses zero (complex roots) or does not (real roots).",
           "Increase the paddle size or fluid thickness step by step; the setting where the first overshoot just disappears marks b ≈ 2Iω₀.",
           "Fit the recorded θ(t) curve with a sum of two exponentials (heavy) or a decaying sine (light); the fitted rates are the roots s."],
  note="Real fluids are not perfectly linear, so near the dividing line a real rod may show a tiny overshoot or not, depending on details the model ignores."),

 step_w("Heavy damping: it creeps back without swinging",
  f"With [[b = {sig(b_hv)} N·m·s|given]] (γ = {sig(gh)} s⁻¹) the decay rates are α₁ = {sig(a1, 4)} s⁻¹ and α₂ = {sig(a2, 4)} s⁻¹. Starting at θ = 0 with θ̇ = Ω fixes the constants: [[θ = B(e^{{−α₁t}} − e^{{−α₂t}})|unknown]], B = Ω/(α₂ − α₁) = {sig(B_hv, 4)} rad. It rises to only [[{sig(th_hpk * deg)}°]] at t = {sig(t_hpk)} s, then sinks back toward vertical without ever crossing it.",
  r"\unknown{\theta(t)=\frac{\Omega}{\alpha_2-\alpha_1}\left(e^{-\alpha_1t}-e^{-\alpha_2t}\right)},\quad \alpha_{1,2}=\tfrac{\gamma}{2}\mp\sqrt{\tfrac{\gamma^2}{4}-\omega_0^2}",
  what_if=[(f"If b were 10× larger ({sig(b_vh)} N·m·s)", f"the slow rate α₁ would drop to {sig(a1v, 3)} s⁻¹, so the rod would take about {sig(slow_time_vh, 3)} s (instead of {sig(slow_time_hv, 3)} s) to get e times closer to vertical: more drag means a slower return."),
           (f"If the tap were twice as hard ({sig(W0_2)} rad/s)", f"the peak would double to {sig(2 * th_hpk * deg)}°, at the same time {sig(t_hpk)} s: the time of the peak does not depend on Ω."),
           ("If we kept only the slow exponential, θ = B e^{−α₁t}", f"the rod would start at θ(0) = B = {sig(B_hv * deg, 3)}° instead of 0, contradicting a rod tapped while hanging straight down; the −B e^{{−α₂t}} term is what pins θ(0) to 0.")],
  measure=["Protractor fixed behind the pivot, filmed at 240 frames/s on a phone: read the largest angle and the time it occurs.",
           "Rotary encoder on the pivot logging θ every millisecond: the curve should rise once and decay with no sign change.",
           "Phone gyroscope on the rod: θ̇ starts at Ω, passes through 0 at the peak time, goes negative once and then returns to 0 without crossing again."],
  note="Valid while the angle stays small (here it peaks at only a few degrees) and the drag stays linear in speed."),

 step_w("Light damping: it swings, inside a shrinking envelope",
  f"With [[b = {sig(b_lt)} N·m·s|given]] (γ = {sig(gl)} s⁻¹) the roots are −γ/2 ± iω′, with [[ω′ = {sig(wp, 5)} rad/s]], a hair below ω₀. Starting at θ = 0 with θ̇ = Ω picks the sine: [[θ = (Ω/ω′) e^{{−γt/2}} sin ω′t|unknown]]. The first swing peaks at [[{sig(th_pk * deg)}°]] at t = {sig(t_pk)} s.",
  r"\unknown{\theta(t)=\frac{\Omega}{\omega'}e^{-\gamma t/2}\sin\omega' t},\qquad \omega'=\sqrt{\omega_0^2-\tfrac{\gamma^2}{4}}=" + sig(wp, 5) + r"\ \text{rad/s}",
  what_if=[(f"With no drag at all (b = 0)", f"ω′ = ω₀ = {sig(w0, 4)} rad/s and the first peak would be {sig(W0 / w0 * deg)}°; the drag has already trimmed it to {sig(th_pk * deg)}° by the first turning point."),
           (f"If Q were only 1 (much more drag, still below critical)", f"ω′ would fall to {sig(wp_q1, 3)} rad/s, {sig(100 * (1 - wp_q1 / w0), 2)}% below ω₀, so the swings would be visibly slower."),
           (f"After 10 swings with our numbers", f"the amplitude is e^{{−γ·10T′/2}} = {sig(100 * pct_e10, 3)}% of the start.")],
  measure=[f"Film at 240 frames/s and step through: the time between successive same-direction zero crossings is T′ = 2π/ω′ = {sig(Tp, 4)} s.",
           "Rotary encoder trace θ(t) fitted to A e^{−γt/2} sin ω′t by least squares gives ω′ and γ together.",
           "Phone gyroscope: θ̇(t) is also a decaying sinusoid with the same ω′ and γ; its peaks come just before θ crosses zero (exactly at the crossings only if there were no drag)."],
  note="Valid for small angles and linear drag; here the peak is under 8°, where sin θ ≈ θ is good to about 0.3%."),

 step_w("How fast the swing dies away",
  f"Each swing's peak is e^{{−γT′/2}} = [[{sig(peak_ratio, 4)}]] of the one before. The amplitude reaches 1/e of its starting size at [[t = 2/γ = {sig(t_e)} s]]. The energy goes as the amplitude squared, so it decays as e^{{−γt}}: about {sig(100 * E_lost_frac, 3)}% of what is left is lost each cycle.",
  r"\text{envelope}\propto e^{-\gamma t/2},\quad E\propto e^{-\gamma t},\qquad \hl{t_{1/e}=\tfrac{2}{\gamma}}=" + sig(t_e) + r"\ \text{s}",
  what_if=[(f"If b were doubled to {sig(b_2)} N·m·s", f"the 1/e time would halve to {sig(t_e_2)} s."),
           (f"If the rod were twice as heavy with the same paddle", f"γ would halve to {sig(g2)} s⁻¹, so the 1/e time would double to {sig(2 / g2)} s."),
           (f"With no paddle, just air (say Q ≈ {sig(Q_air)})", f"the 1/e time would be 2Q/ω₀ ≈ {sig(t_e_air, 2)} s: over two minutes of swinging.")],
  measure=["Read peak angles from a video against a protractor backdrop; plot ln(peak) against time: a straight line of slope −γ/2 confirms the exponential envelope.",
           f"Count swings until the peak angle is about 37% of the first one (1/e); with our numbers that takes about {sig(N_ep, 2)} swings, {sig(t_e)} s.",
           "Logging θ̇ from a phone gyroscope: ½Iθ̇² at the zero crossings tracks the energy; its log against time has slope −γ."],
  note="The constant fraction per swing is special to linear drag; with drag ∝ speed², big swings lose a larger fraction than small ones."),

 step_w("The quality factor Q",
  f"Q = π × (oscillations until the amplitude falls to 1/e) = [[ω₀/γ|law]]. With our light paddle that is about {sig(N_e0, 2)} oscillations, so [[Q = {sig(Q, 3)}|unknown]]. A large Q means a long-ringing oscillator: for large Q each cycle loses about 2π/Q of its energy (here, with a modest Q, the exact loss is {sig(100 * E_lost_frac, 3)}% per cycle).",
  r"\unknown{Q}=\pi\cdot\frac{2/\gamma}{2\pi/\omega_0}=\frac{\omega_0}{\gamma}=\frac{" + sig(w0, 4) + r"}{" + sig(gl) + r"}\approx " + sig(Q, 3),
  what_if=[(f"If b were doubled to {sig(b_2)} N·m·s", f"Q would halve to {sig(Q_2, 3)}."),
           (f"If the rod were twice as heavy with the same paddle", f"Q would double to {sig(Q_m2, 3)}: same ω₀, half the γ."),
           ("With heavy damping (step 5)", f"ω₀/γ would be {sig(w0 / gh, 2)}, below the critical value 0.5, but it no longer means anything: there are no oscillations to count. The lecturer notes that Q only makes sense for an oscillator that makes at least a few oscillations.")],
  measure=["Count swings until the amplitude drops to about 37% of the first (1/e), and multiply by π.",
           "Measure γ from the decay slope and ω₀ from the period, then divide: Q = ω₀/γ.",
           "Drive the pivot gently at different frequencies and measure the response: the full width of the resonance peak, measured where the response energy (amplitude squared) falls to half its peak value, is about ω₀/Q = γ (this needs a driven set-up)."],
  note=f"Q = ω₀/γ uses the period 2π/ω₀; counting with the true period 2π/ω′ gives {sig(Q_count, 4)}, only {sig(Q_diff_pct, 1)}% different. The approximation is good when Q is large."),
]

exercise(
 "24-damped-rod-swing", 24, "How fast does a damped swing die away?", "Damped harmonic oscillator: heavy and light damping, Q",
 "RES.8-005 Fall 2012, Harmonic Oscillators with Damping (video problem)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/harmonic-oscillators-with-damping-1/",
 "A uniform rod of mass m and length l hangs straight down from a pivot at one end. A quick tap sets it turning with angular velocity Ω. A drag torque proportional to its angular velocity, −bθ̇, resists the motion. For small swings, find the angle at every later time when the damping is heavy and when it is light, and find the quality factor Q of the lightly damped swing.",
 [("l", "rod length", f"{sig(l)} m (our example)"),
  ("m", "rod mass", f"{sig(m)} kg (our example)"),
  ("Ω", "angular velocity just after the tap", f"{sig(W0)} rad/s (our example)"),
  ("b", "drag constant: light / heavy", f"{sig(b_lt)} / {sig(b_hv)} N·m·s (our examples)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"\text{heavy: }\theta(t)=\frac{\Omega}{\alpha_2-\alpha_1}\left(e^{-\alpha_1t}-e^{-\alpha_2t}\right);\quad \text{light: }\theta(t)=\frac{\Omega}{\omega'}e^{-\gamma t/2}\sin\omega't,\quad \omega'=\sqrt{\tfrac{3g}{2l}-\tfrac{\gamma^2}{4}},\quad \gamma=\tfrac{3b}{ml^2},\quad Q=\frac{\omega_0}{\gamma}\approx" + sig(Q, 3),
 f"MIT's video reaches the same forms: with heavy damping, θ = [θ̇(0)/(α₂ − α₁)](e^(−α₁t) − e^(−α₂t)); with light damping, θ = (θ̇(0)/ω′)e^(−γt/2) sin ω′t; and Q = ω₀/γ. One slip: when the transcript first defines ω₀² it says 3g/l, but the gravity torque acts at l/2 and I = ml²/3, so ω₀² = 3g/(2l), which the lecturer's own closing summary writes. The video is symbolic; the numbers are our own example. The build rebuilds ω₀² from 200 000 slices of the rod, simulates both cases step by step, checks the energy lost against the work done by drag, and counts oscillations to confirm Q = {sig(Q, 3)}.",
 course="8.03", verified="official",
)
