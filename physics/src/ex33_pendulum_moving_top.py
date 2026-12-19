import sys, pathlib, math, cmath
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# RES.8-005 (Fall 2012), "Driven Harmonic Oscillators", problem 2 of the video:
# ideal pendulum (mass m, string L) whose top is held by a hand moving as x = x0 sin(wt).
# At t = 0 the mass is at rest straight below the hand and is let go. Friction -b * velocity. Find y(t) of the mass.
# MIT: T ~ mg, sin(theta) = (x - y)/L,  y'' + g y' + w0^2 y = f sin wt, g = b/m, w0^2 = g/L, f = g x0/L;
#   y = A sin(wt - d) + K e^{-gt/2} cos(w't + phi)   (MIT calls K "C"),
#   A = f / sqrt((w0^2-w^2)^2 + g^2 w^2), tan d = g w/(w0^2 - w^2), y(0) = 0, y'(0) = 0 fix K and phi (algebra left to viewer).
#   w < w0: in phase, like a longer string. w > w0: opposite, like a shorter string.
# MIT is symbolic; all numbers are ours.
# ---------------------------------------------------------------------------
G = 9.8          # m/s^2
L = 1.0          # m
m = 0.2          # kg
b = 0.04         # kg/s
x0 = 0.02        # m
w = 2.5          # rad/s

cm = lambda x: x * 100
deg = math.degrees


class Sol:
    """Closed-form small-angle answer (underdamped only)."""
    def __init__(s, w=w, b=b, L=L, x0=x0, m=m):
        s.w, s.b, s.L, s.x0, s.m = w, b, L, x0, m
        s.g, s.w0 = b / m, math.sqrt(G / L)
        s.wp = math.sqrt(s.w0 ** 2 - s.g ** 2 / 4)
        s.f = G * x0 / L
        s.A = s.f / math.hypot(s.w0 ** 2 - w ** 2, s.g * w)
        s.d = math.atan2(s.g * w, s.w0 ** 2 - w ** 2)
        s.Kc = s.A * math.sin(s.d)
        s.Ks = s.A / s.wp * (w * math.cos(s.d) - s.g / 2 * math.sin(s.d))
        s.K, s.phi = math.hypot(s.Kc, s.Ks), math.atan2(s.Ks, s.Kc)
    def ys(s, t): return s.A * math.sin(s.w * t - s.d)
    def yt(s, t): return s.K * math.exp(-s.g * t / 2) * math.cos(s.wp * t + s.phi)
    def y(s, t): return s.ys(t) + s.yt(t)
    def vs(s, t): return s.A * s.w * math.cos(s.w * t - s.d)
    def vt(s, t): return -s.K * math.exp(-s.g * t / 2) * (s.wp * math.sin(s.wp * t + s.phi) + s.g / 2 * math.cos(s.wp * t + s.phi))
    def v(s, t): return s.vs(t) + s.vt(t)


def rk4(F, u, h, n):
    out = [u]
    for i in range(n):
        t = i * h
        k1 = F(t, *u)
        k2 = F(t + h / 2, *[a + h / 2 * k for a, k in zip(u, k1)])
        k3 = F(t + h / 2, *[a + h / 2 * k for a, k in zip(u, k2)])
        k4 = F(t + h, *[a + h * k for a, k in zip(u, k3)])
        u = tuple(a + h / 6 * (p + 2 * q + 2 * r + s) for a, p, q, r, s in zip(u, k1, k2, k3, k4))
        out.append(u)
    return out

H = 1e-3
def simulate(s, T=60.0):
    """Force law only: string pull m g (x - y)/L and drag, from rest. No trial solution."""
    def F(t, y, v):
        x = s.x0 * math.sin(s.w * t)
        return v, (s.m * G * (x - y) / s.L - s.b * v) / s.m
    return rk4(F, (0.0, 0.0), H, round(T / H))

S = Sol()
g, w0, wp, A, d, K, phi, f = S.g, S.w0, S.wp, S.A, S.d, S.K, S.phi, S.f
S4, S05, S1, S10, S3 = Sol(w=4.0), Sol(w=0.5), Sol(w=1.0), Sol(w=10.0), Sol(w=3.0)
S2x, S2b, S2m, S4L = Sol(x0=2 * x0), Sol(b=2 * b), Sol(m=2 * m), Sol(L=4 * L)
S2bm = Sol(b=2 * b, m=2 * m)
sims = {}
for name, s in dict(S=S, S4=S4, S05=S05, S1=S1, S10=S10, S3=S3, S2x=S2x, S2b=S2b, S2m=S2m, S4L=S4L).items():
    sim = sims[name] = simulate(s)
    for tt in (0.1, 0.9, 2.3, 4.5, 11.0, 37.0, 59.0):
        j = round(tt / H)
        check(round(sim[j][0] / s.A, 7) + 3, round(s.y(tt) / s.A, 7) + 3, f"{name} y({tt})", rel=1e-7)
        check(round(sim[j][1] / s.A, 7) + 9, round(s.v(tt) / s.A, 7) + 9, f"{name} v({tt})", rel=1e-7)
    # steady state from complex response
    Y = s.w0 ** 2 * s.x0 / complex(s.w0 ** 2 - s.w ** 2, s.g * s.w)
    check(abs(Y), s.A, f"{name} |Y|"); check(-cmath.phase(Y), s.d, f"{name} lag")
    check(s.y(0) + 1, 1.0, "y(0)=0"); check(s.v(0) + 1, 1.0, "v(0)=0")

def biggest(name):
    sim = sims[name]
    j = max(range(len(sim)), key=lambda i: abs(sim[i][0]))
    return j * H, sim[j][0]
t_big, y_big = biggest("S")
t3, y3 = biggest("S3"); t2b, y2b = biggest("S2b")
check(round(y_big, 6), round(S.y(t_big), 6), "largest swing, sim vs formula")
over = abs(y_big) / A
ys_big, yt_big = S.ys(t_big), S.yt(t_big)

# --- Exact pendulum (no small-angle step): Lagrangian equation for the string angle th, bob at x - L sin th
def exact(s, T=60.0):
    X1 = lambda t: s.x0 * s.w * math.cos(s.w * t)
    X2 = lambda t: -s.x0 * s.w ** 2 * math.sin(s.w * t)
    def F(t, th, o):
        return o, X2(t) * math.cos(th) / s.L - G * math.sin(th) / s.L - s.g * (o - X1(t) * math.cos(th) / s.L)
    run = rk4(F, (0.0, X1(0) / s.L), H, round(T / H))   # bob at rest: L th' = x'
    ys, Ts, ths, rise = [], [], [], []
    for i, (th, o) in enumerate(run):
        t = i * H; o2 = F(t, th, o)[1]; sn, cs = math.sin(th), math.cos(th)
        ax, az = X2(t) - s.L * (cs * o2 - sn * o * o), s.L * (sn * o2 + cs * o * o)
        vx, vz = X1(t) - s.L * cs * o, s.L * sn * o
        Ts.append(s.m * (ax * sn + az * cs) + s.m * G * cs + s.b * (vx * sn + vz * cs))
        ys.append(s.x0 * math.sin(s.w * t) - s.L * sn); ths.append(th); rise.append(s.L * (1 - cs))
    return ys, Ts, ths, rise
ey, eT, eth, erise = exact(S)
th_max = max(abs(a) for a in eth); rise_max = max(erise)
T_lo, T_hi = min(eT), max(eT); Tdev = max(abs(T_hi / (m * G) - 1), abs(T_lo / (m * G) - 1))
err_small = max(abs(a - b_[0]) for a, b_ in zip(ey, sims["S"]))
assert err_small < 0.05 * A and Tdev < 0.02, (err_small, Tdev)
th_lin = max(abs(x0 * math.sin(w * i * H) - u[0]) for i, u in enumerate(sims["S"])) / L
check(round(th_lin, 2), round(th_max, 2), "largest tilt, small-angle vs exact")

# virtual pivot without friction
Leff = G / w ** 2; hpiv = Leff - L
ratio0 = w0 ** 2 / (w0 ** 2 - w ** 2)
check((hpiv + L) / hpiv, ratio0, "similar triangles give the same ratio as the equation")
check(math.sqrt(G / Leff), w, "fixed-top string of length Leff swings at w")
Leff4 = G / 4.0 ** 2; below4 = L - Leff4
r4 = w0 ** 2 / (w0 ** 2 - 16)
check(-Leff4 / below4, r4, "same for w = 4")
Leff1 = G / 1.0; r1 = w0 ** 2 / (w0 ** 2 - 1)
check(Leff1 / (Leff1 - L), r1, "same for w = 1")
# with friction: how still is that point?
Yc = A * cmath.exp(-1j * d)
resid = abs(x0 + (x0 - Yc) * hpiv / L)

t_set = 2 / g * math.log(100); t_half = 2 / g * math.log(2)
bcrit = 2 * m * w0
t_align = (math.pi - (phi - math.pi / 2 + d)) / (wp - w)
v_hand0 = x0 * w
y0s, v0s = S.ys(0), S.vs(0)
T0, Td = 2 * math.pi / w0, 2 * math.pi / w
pull = m * G * 0.01 / L          # sideways pull for a 1 cm offset
vmax = max(abs(u[1]) for u in sims["S"])
# mass released from 3 cm, for a what-if
def fit(y_i, v_i):
    kc = y_i - y0s; ks = (-(v_i - v0s) - g / 2 * kc) / wp
    return math.hypot(kc, ks), math.atan2(ks, kc)
check(fit(0, 0)[0], K, "fit reproduces K"); check(fit(0, 0)[1], phi, "fit reproduces phi")
K3, phi3 = fit(0.03, 0.0)
S0 = Sol(b=1e-12)
check(round(S0.K, 9), round(S0.A * w / w0, 9), "no friction: K = A w/w0")
check(round(deg(S0.phi), 6), 90.0, "no friction: phi = 90 deg")

# ---------------------------------------------------------------------------
W = [
 # 1 coordinates
 [why("Why do we measure the mass's position from a fixed line and not from the moving hand?",
      "Because we want to use F = ma with only the real forces, and that works only in a frame that is not accelerating.",
      "In an accelerating frame it fails because even an object with no force on it seems to change its velocity.",
      "It seems to because its velocity is compared with something whose own velocity is changing: here the hand, which speeds up and slows down all the time.",
      "Seen from the fixed line, the same object would keep its velocity, so the odd acceleration belongs to the hand and not to any force.",
      "A frame in which force-free objects keep their velocity is called inertial; the room is one to a very good approximation.",
      root="newton1"),
  why("Why is sin θ = (x − y)/L?",
      "Because sin θ is the side opposite θ divided by the longest side of a right triangle: here the sideways gap x − y, divided by the string length L.",
      "The string is that longest side because it runs in a straight slanted line from the mass to the hand, with one sideways and one vertical line completing the triangle.",
      "It is straight because it is pulled tight and we treat it as weightless.",
      "A tight weightless string cannot sag, because in a bent piece the pulls at its two ends would not be in line and would leave a net force on a piece with no mass.",
      "No net force may be left over, because by F = ma even a tiny one would give a piece with no mass an infinite acceleration.",
      root="newton2"),
  why(f"Why is the mass still at rest just after t = 0, although the hand is already moving at {sig(cm(v_hand0))} cm/s?",
      "Because its velocity can change only by acceleration × time, and just after t = 0 hardly any time has passed and the acceleration is still almost zero.",
      "The acceleration is almost zero because it is force ÷ mass, and the sideways forces are almost zero: friction needs a moving mass, and the string's sideways pull is T sin θ.",
      "T sin θ is almost zero because θ is: the string starts straight down, and the hand has had no time to get far from the middle.",
      "The hand's own speed does not matter here, only how far it has gone, because the string is the hand's only link to the mass, and it pulls sideways only by leaning.",
      "So the moving hand gives the mass no sudden push, and it is a force, not the speed of something nearby, that changes a velocity.",
      root="newton2")],
 # 2 tension
 [why("Why is the string's tension practically equal to the weight?",
      "Because the upward part of the string's pull, T cos θ, has to balance the weight mg, and cos θ is practically 1.",
      "It has to balance it because the mass hardly accelerates up or down.",
      f"It hardly does because it hardly rises: compared with the lowest point below the hand it climbs at most {sig(rise_max * 1000, 2)} mm, and it takes about half a second or more to do so.",
      f"The climb is so small because the mass hangs L cos θ below the hand, and the tilt never exceeds {sig(deg(th_max), 2)}°, where cos θ = {sig(math.cos(th_max), 4)}.",
      "cos θ stays so close to 1 because it leaves 1 very slowly: for a small angle it is about 1 − θ²/2 (θ in radians), and the square of a small number is tiny.",
      root="math"),
  why("Why does the string pull only along its own length?",
      "Because a string cannot push or pull sideways at its ends: it simply bends until it lies along the pull.",
      "It bends because bending a thin cord takes hardly any force.",
      "It takes hardly any because a fibre resists in proportion to how much it is stretched, and in a bend the fibres of a thin cord are hardly stretched.",
      "They are hardly stretched because the outside of a bend is longer than the inside only by an amount proportional to the cord's thickness.",
      "For our ideal string we take the thickness as zero, so there is no stiffness at all and only the pull along the length is left.",
      root="model"),
  why(f"Why is the weight m × g = {sig(m * G)} N?",
      "Because if the mass were falling freely, the weight would be the only force on it, and it would accelerate at g.",
      "Then F = ma gives force = m × g, and this is the weight.",
      "The weight is the same when the mass hangs on a string, because gravity's pull depends on the mass and on where it is, not on what else touches it.",
      f"It accelerates at g = {sig(G)} m/s² in free fall because that is what is measured near Earth's surface, for every object once air drag is removed.",
      "Every object gives the same number because gravity pulls twice as hard on twice the mass, which is exactly what a twice as heavy object needs for the same acceleration.",
      root="gravity-g")],
 # 3 equation of motion
 [why("Why is the string's sideways pull mg(x − y)/L?",
      "Because it is T sin θ, and we found T ≈ mg in step 2 and sin θ = (x − y)/L in step 1.",
      "The sideways part is T sin θ because the pull points along the string, which leans by θ away from the vertical. It points right when the hand is to the right of the mass, and then x − y is positive too, so the sign fits.",
      "Leaning by θ gives exactly the fraction sin θ because the pull and its sideways and vertical parts form a right triangle with the same shape as the string's triangle.",
      "The shape is the same because both triangles have a right angle and a longest side along the string, so all their angles are equal.",
      "Equal angles are enough because triangles with equal angles have equal side ratios, whatever their size: a theorem of geometry.",
      root="math"),
  why("Why does the friction term carry a minus sign?",
      "Because friction pushes against the motion: if the mass moves right (positive velocity), friction pushes left.",
      "It pushes against the motion because it takes energy out of the swing, and the energy a force gives per second is force × velocity, which is negative only when the two point opposite ways.",
      "It takes energy out because the moving mass stirs up something else: the air, or electric currents in a metal plate near a magnet.",
      "Stirring these up costs energy because the air and the moving charges gain energy of their own, which soon ends as heat.",
      "That energy has to come out of the swing because energy cannot appear from nothing: the total stays the same.",
      root="energy-conservation"),
  why("Why may the friction be proportional to the speed?",
      "Because in our example the mass carries a magnet and swings just above a fixed aluminium plate, and at such low speeds that brake's force is proportional to speed (the MIT problem simply assumes such friction).",
      "It is proportional to speed because the force comes from electric currents swirling in the plate, and those currents grow in proportion to the speed.",
      "The currents do because the voltages that drive them do, and in a metal the current is proportional to the voltage (Ohm's law).",
      "The voltages do because a magnet passing twice as fast changes the magnetic flux through each bit of plate twice as fast.",
      "A changing flux makes a voltage equal to its rate of change: Faraday's law, one of Maxwell's equations.",
      root="maxwell"),
  why("Why is the mass missing from ω₀² = g/L?",
      "Because we divide the whole equation by m, and the string's pull mg(x − y)/L already contains m, so it cancels.",
      "The pull contains m because it is a fraction (x − y)/L of the weight, and the weight is mg.",
      "The weight is proportional to m because all objects fall with the same acceleration, so twice the mass must be pulled with twice the force.",
      "Twice the force is needed for that because twice the mass is twice as hard to accelerate: F = ma.",
      "That gravity's pull doubles in exactly the same way as this resistance, so that all objects really do fall alike, does not follow from F = ma. It is an experimental finding.",
      root="gravity-g"),
  why("Why does the moving hand show up as a driving term f sin ωt on the right side?",
      "Because the string's pull splits into mgx/L and −mgy/L, and the first part contains no y: divided by m it is (g/L) × x₀ sin ωt = f sin ωt.",
      "It splits because the pull is simply proportional to the gap x − y, so the hand's position and the mass's position each give their own share.",
      "It is simply proportional to the gap because the tension is ≈ mg however the string leans, and only sin θ = (x − y)/L changes.",
      "The tension is ≈ mg because the string only has to carry the weight and cos θ ≈ 1 (step 2).",
      "cos θ ≈ 1 holds because we assume small swings: the hand moves little compared with the string's length and the pendulum never swings far.",
      root="model")],
 # 4 steady
 [why("Why does the steady swing have the hand's frequency and not the pendulum's own?",
      "Because the left-side terms must add up to f sin ωt at every moment, forever.",
      "Only a swing at ω can do that, because taking rates of change of a sine shifts and rescales it but never alters its frequency: a swing at ω gives only terms at ω.",
      "A steady swing at any other frequency would leave terms at that other frequency (at least the friction term, which y and ÿ can never cancel), and nothing on the right side could balance them.",
      "They could not balance f sin ωt because waves of different frequency drift in and out of step, so no fixed mix of them stays equal for all time.",
      "They are truly independent because, over a long time, the product of two sines of different frequency averages to zero, while a sine times itself does not: so neither can be built from the other.",
      root="math"),
  why(f"Why does the mass swing {sig(A / x0)} times as far as the hand?",
      f"Because A/x₀ = ω₀² ÷ √((ω₀² − ω²)² + γ²ω²) = {sig(w0 ** 2)} ÷ {sig(math.hypot(w0 ** 2 - w ** 2, g * w))}, and the bottom number is small.",
      f"It is small because most of the term ω₀²y is cancelled by ÿ: {sig(w0 ** 2)} − {sig(w ** 2)} leaves only {sig(w0 ** 2 - w ** 2)} per unit of y, so even a weak drive keeps a big swing going.",
      "ÿ cancels part of ω₀²y because in the steady swing ÿ = −ω²y: the acceleration always points opposite to the displacement.",
      "ÿ is −ω²y because each rate of change multiplies a sine by ω and shifts it by a quarter cycle, and two quarter cycles turn it upside down.",
      "The factor ω is the chain rule, and the quarter-cycle shift is the derivative of the sine, which is the cosine; both are proved from the definition of a limit.",
      root="math-calculus"),
  why(f"Why does the mass lag the hand by δ = {sig(deg(d))}°?",
      "Because the friction term γẏ must be balanced too, and it is a quarter cycle out of step with y.",
      "With no lag, the hand's term f sin ωt would be exactly in step with y and could balance only the terms in step with y, leaving γẏ over.",
      f"With a lag δ, a part f sin δ of it is in step with ẏ and balances friction: Aγω = f sin δ. The rest gives A(ω₀² − ω²) = f cos δ. Dividing the two: tan δ = {sig(g * w / (w0 ** 2 - w ** 2))}. (Squaring and adding them instead gives the formula for A.)",
      "The terms split so neatly because sin(u + δ) = sin u cos δ + cos u sin δ, with u = ωt − δ.",
      "That is the angle-addition rule for the sine, a theorem of geometry.",
      root="math")],
 # 5 ring-down
 [why("Why may we add a second part that ignores the hand completely?",
      "Because the sum still satisfies the full equation: the left side gives f sin ωt for the steady part and 0 for the second part (which is a swing with the hand held still), so f sin ωt in total.",
      "The left side may be worked out part by part because it contains only y, ẏ and ÿ times constants, with no y² or y × ẏ.",
      "There are no such products because both sideways forces are simply proportional: the string's pull to the gap x − y, the friction to the speed.",
      "The string's pull is proportional to the gap because the tension stays ≈ mg, so only sin θ = (x − y)/L varies.",
      "The tension stays ≈ mg because the tilts are small. With large swings it would change during the swing, the equation would no longer be linear, and the two parts could not simply be added.",
      root="superposition"),
  why("Why does this part shrink like e^(−γt/2)?",
      "Because the hand-still equation is solved by e^(st), where s is a number that may contain √−1. That √−1 part only makes the solution swing to and fro; the ordinary (real) part sets how the size changes, and it is −γ/2.",
      "The real part is −γ/2 because s = −γ/2 ± √(γ²/4 − ω₀²), and for light friction the number under the root is negative, so the root belongs entirely to the √−1 part.",
      "That formula for s is the solution of the quadratic equation s² + γs + ω₀² = 0.",
      "s must obey this equation because the rates of change of e^(st) are s and s² times e^(st) itself, so e^(st) divides out of every term of ÿ + γẏ + ω₀²y = 0.",
      "They are because an exponential is exactly the function whose rate of change is proportional to itself.",
      root="math"),
  why(f"Why does it swing at ω′ = {sig(wp, 4)} rad/s, practically the pendulum's own ω₀ = {w0:.3f} rad/s?",
      "Because this part solves the equation with the hand held still, so only the pendulum's own g, L and friction enter, not ω, and friction hardly changes the rate: ω′ = √(ω₀² − γ²/4).",
      "That is the rate because in s = −γ/2 ± √(γ²/4 − ω₀²) the part with √−1 is what swings to and fro, and its size is √(ω₀² − γ²/4).",
      f"It is almost ω₀ because γ²/4 = {sig(g * g / 4)} s⁻² is tiny next to ω₀² = {sig(w0 ** 2)} s⁻².",
      f"γ²/4 is tiny because γ = b/m is only {sig(g)} s⁻¹: the friction is weak compared with the string's pull back to the middle.",
      "It is weak because we chose b and m that way for our example.",
      root="model")],
 # 6 constants
 [why(f"Why must the second part start at +{sig(cm(-y0s))} cm?",
      f"Because the two parts together must give y = 0 at the start, and the steady part, which lags the hand by δ, alone gives −A sin δ = {sig(cm(y0s))} cm.",
      "Together they must give 0 because their sum is the mass's real position, and that is 0 just after the release.",
      "It is 0 just after the release because it was 0 at the release and a position cannot jump.",
      "It was 0 at the release because the mass is let go straight below the hand, and the hand passes x = 0 at t = 0. It cannot jump because it changes only by velocity × time, which is almost nothing in almost no time.",
      "Velocity × time is the only way for it to change because velocity is nothing other than how fast the position changes.",
      root="def-velocity"),
  why("Why do we need the starting velocity as well as the starting position?",
      "Because there are two unknown constants, K and φ, and one condition can fix only one of them.",
      "There are two because F = ma tells us only the acceleration, and going from acceleration back to position means undoing a rate of change twice.",
      "Each undoing leaves one constant open (first the starting velocity, then the starting position), because adding a constant to a function does not alter its rate of change.",
      "It does not alter the rate of change because a constant never changes: its own rate of change is zero, and rates of change of a sum simply add.",
      "Nothing else is left open because two functions with the same rate of change everywhere have a difference that never changes, so they can differ only by a constant.",
      root="math-calculus"),
  why(f"Why is K sin φ = {sig(cm(S.Ks))} cm?",
      f"Because the second part must start with the velocity {sig(cm(-v0s))} cm/s, which cancels the steady part's {sig(cm(v0s))} cm/s and leaves the mass at rest.",
      f"Its starting velocity is −(γ/2)K cos φ − ω′K sin φ, so ω′K sin φ = {sig(cm(v0s), 4)} − {sig(g / 2)} × {sig(cm(S.Kc))} = {sig(cm(wp * S.Ks), 4)} cm/s, and dividing by ω′ = {sig(wp)} rad/s gives {sig(cm(S.Ks))} cm.",
      "The starting velocity has two terms because the second part is a product, K e^(−γt/2) × cos(ω′t + φ), and both factors change with time: the first gives the term with γ/2, the second the term with ω′.",
      "Each factor gives its own term because of the product rule: the rate of change of a product is (rate of the first × second) + (first × rate of the second).",
      "That rule holds because in a tiny time each factor changes by a tiny amount, and the product of the two tiny changes is so much smaller still that it vanishes in the limit.",
      root="math-calculus"),
  why(f"Why does φ come out at {sig(deg(phi))}°, not far from 90°?",
      f"Because tan φ = K sin φ ÷ K cos φ = {sig(cm(S.Ks))} ÷ {sig(cm(S.Kc))} = {sig(math.tan(phi))}, with both numbers positive, and a large positive tangent means an angle not far below 90°.",
      f"K cos φ is the smaller number because it only has to cancel the steady part's starting position, {sig(cm(y0s))} cm.",
      f"That starting position is small because the steady swing passes close to the middle at t = 0: it lags the hand by only {sig(deg(d))}°, and the hand is exactly in the middle.",
      f"The lag is small because friction is weak: tan δ = γω/(ω₀² − ω²) = {sig(g * w)} ÷ {sig(w0 ** 2 - w ** 2)}.",
      f"Friction is weak because we chose b = {sig(b)} kg/s and m = {sig(m)} kg for our example.",
      root="model")],
 # 7 start-up
 [why(f"Why can the mass reach {sig(cm(abs(y_big)))} cm, when the steady swing is only {sig(cm(A))} cm?",
      f"Because at that moment the two parts point the same way and simply add: {sig(cm(ys_big), 4)} cm and {sig(cm(yt_big), 4)} cm.",
      f"They point the same way then because they started nearly opposite (they had to cancel) but drift into step: the second part gains {sig(deg(wp - w), 2)}° every second on the first and is in step near {sig(t_align, 2)} s. The largest swing is at {sig(t_big, 2)} s and not exactly then, because a turning point comes only about once a second and the second part is shrinking all the time.",
      "They drift because they swing at different rates, the steady part at ω and the second part at ω′.",
      "The rates differ because the hand sets the first one, while the string's length and gravity set the second one.",
      "Both swings can go on side by side, each at its own rate, because the equation is linear: neither part alters the other.",
      root="superposition"),
  why(f"Why does the start-up last about {sig(t_set, 2)} s?",
      f"Because the second part shrinks as e^(−γt/2), and that factor is 1 % when γt/2 = ln 100 = {sig(math.log(100))}, so t = 2 × {sig(math.log(100))} ÷ {sig(g)} s⁻¹ ≈ {sig(t_set, 2)} s.",
      "It shrinks this slowly because friction takes only about a fraction γ of the swing's energy per second, and the size shrinks at half that rate, γ/2, because the energy goes with the square of the size.",
      "The fraction is γ = b/m because friction drains bv² per second, while the swing's energy, ½mv² plus height energy, averages mv² over a cycle.",
      "Friction drains bv² per second because its force is bv, the mass moves v metres each second against it, and energy is force × distance.",
      "This energy does not come back to the swing because it has become heat, and the total is conserved: what the heat has gained, the swing has lost.",
      root="energy-conservation"),
  why("Why does the mass forget how it was started?",
      "Because the steady part is fixed completely by the hand, g, L and the friction, so the starting position and velocity enter only through K and φ, and the part containing them fades away.",
      "It fades because it loses energy to friction and nothing refills it.",
      "Nothing refills it because it is the swing of a pendulum whose hand is held still, and a still hand does no work.",
      "A still hand does no work because work is force × distance moved, and the hand does not move.",
      "Without work coming in, the energy lost to heat cannot be replaced, because energy is conserved.",
      root="energy-conservation")],
 # 8 in step / opposite
 [why("Why does the mass move the same way as the hand when the hand is slow (ω < ω₀)?",
      "Because the mass then needs a weaker sideways pull than a still hand would give it, and the pull is proportional to the gap, so the hand weakens it by being on the same side as the mass.",
      "A weaker pull is needed because a swing at ω has the acceleration −ω²y, while a still hand would give −ω₀²y, which is larger when ω < ω₀.",
      "The acceleration is smaller at a smaller ω because a slow swing of the same width has lower speeds and also more time to turn them round: that gives one factor ω for each.",
      "A smaller acceleration means a weaker pull because, friction left aside, the string's pull is the only sideways force on the mass.",
      "The only force must then equal mass × acceleration exactly: with a stronger pull the mass would swing to and fro faster than the hand.",
      root="newton2"),
  why("Why does the mass move opposite to the hand when the hand is fast (ω > ω₀)?",
      "Because now the mass needs a stronger pull than a still hand would give (its acceleration −ω²y is larger than −ω₀²y), and the hand gives it by being on the other side, which widens the gap.",
      "A wider gap gives a stronger pull because the string leans more, and the sideways pull is T sin θ.",
      "More lean is the only way to get more pull, because the tension T itself stays at about mg.",
      "The tension stays there because the mass hardly moves up or down, so the string only has to carry the weight.",
      "If it pulled harder than the weight, the mass would accelerate upwards.",
      root="newton2"),
  why(f"Why does the mass swing as if it hung from a still point {sig(hpiv)} m above the hand?",
      f"Because without friction the mass swings {sig(ratio0)} times as far as the hand and in step with it, so the straight line through the string always crosses one still point: ({sig(hpiv)} m + {sig(L)} m) ÷ {sig(hpiv)} m = {sig(ratio0)}.",
      f"It has to be that point, because a string hung there would be {sig(Leff)} m long, and the natural rate of such a pendulum is √(g/{sig(Leff)} m) = {sig(math.sqrt(G / Leff))} rad/s: exactly the hand's rate.",
      "The rates have to agree because the mass cannot tell the two cases apart: a longer string from the still point would pull it in the same direction with the same force.",
      "The force is the same because it depends only on the string's direction and on the tension, and the tension is ≈ mg in both cases.",
      "The same force on the same mass, with the same position and velocity at the start, gives the same motion.",
      root="newton2")],
]
_W = iter(W)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)

steps = [
 step_w("Two sideways positions, one fixed line",
  f"Draw a vertical line fixed in the room. Call the hand's sideways position [[x = x₀ sin ωt|given]] and the mass's sideways position [[y|unknown]], both measured from this line, with [[right as positive|law]]. The string of length [[L = {sig(L)} m|given]] leans by θ, and its sideways gap is x − y, so [[sin θ = (x − y)/L]]. At t = 0 the mass is let go [[at rest, straight below the hand|given]].",
  r"\sin\theta=\frac{x-y}{L},\qquad x=\given{x_0\sin\omega t},\qquad \given{y(0)=0,\ \dot y(0)=0}",
  what_if=[("If at some moment the hand is at +2 cm and the mass at −1 cm", f"the gap is 2 − (−1) = 3 cm, so sin θ = {sig(0.03 / L, 2)} and the string leans {sig(deg(math.asin(0.03 / L)))}°. Forgetting the sign would give 1 cm and a third of the lean."),
           ("If we measured the mass from the hand instead", f"it would seem to start with −x₀ω = {sig(cm(-v_hand0))} cm/s although nobody touches it, because the hand is moving right at that speed at t = 0."),
           ("If the string were twice as long", f"the same 3 cm gap would give half the lean: sin θ = {sig(0.03 / (2 * L), 2)}.")],
  measure=["Film from the front with a ruler taped behind the pendulum at the same height as the mass. Each frame shows the mass's position on the ruler; keep the camera far away so the view is straight on.",
           "Use free video-tracking software: mark the hand and the mass in every frame and it returns x and y against time, once you tell it the real length of something in the picture.",
           "For the string's lean, read a protractor fixed to the hand or slider that holds the top, with its zero line vertical."],
  note="The string is ideal: no mass, no stretch, always tight. The hand moves only sideways. x and y are both horizontal positions here, not the usual x and y axes."),

 step_w("Up and down: the string just carries the weight",
  f"The string pulls along its own length with tension T. Its upward part, T cos θ, must [[balance the weight|law]], because the mass hardly moves up or down. For small leans cos θ ≈ 1, so [[T ≈ mg]] = {sig(m, 2)} kg × {sig(G)} m/s² = [[{sig(m * G)} N|unknown]].",
  r"T\cos\theta-mg\approx0,\quad \cos\theta\approx1\;\Rightarrow\;\hl{T\approx mg}=" + sig(m * G) + r"\ \text{N}",
  what_if=[("If the string leaned 30°", f"cos θ would be {sig(math.cos(math.radians(30)))}, and calling it 1 would be {sig((1 - math.cos(math.radians(30))) * 100, 2)} % wrong. At the largest lean here, {sig(deg(th_max), 2)}°, the same step is only {sig((1 - math.cos(th_max)) * 100, 1)} % wrong."),
           (f"If the mass were {sig(2 * m)} kg", f"the tension would double to {sig(2 * m * G)} N."),
           ("If T were a little less than the weight", f"the mass would accelerate downwards: with T cos θ 1 % below mg, at {sig(0.01 * G, 2)} m/s².")],
  measure=[f"Put a force sensor between the hand and the string: it reads the tension directly (set it to zero before hanging the string on it). A full calculation without the small-angle step says it would stay between {sig(T_lo)} N and {sig(T_hi)} N, so most sensors will show hardly any change.",
           f"Hang the still mass from a spring scale. It reads {sig(m * G)} N, or {sig(m * 1000)} g if it is marked in grams (it really senses force).",
           "Weigh the mass on a kitchen scale and multiply the kilograms by 9.8 m/s². If the mass carries a magnet (step 3), put a thick block of foam or wood under it and press tare first, so that the magnet does not pull on steel parts of the scale."],
  note=f"This is an approximation, good while the swing is small compared with the string. In our example the full calculation keeps T within {sig(Tdev * 100, 1)} % of mg."),

 step_w("Sideways: Newton's second law for the mass",
  f"Two sideways forces act. The string pulls the mass [[towards the hand]] with T sin θ ≈ mg(x − y)/L, and friction pushes [[against the motion|warn]] with −bẏ. Set mass × acceleration equal to their sum, divide by m and collect the y terms on the left. With [[ω₀² = g/L|law]], [[γ = b/m|law]] and f = gx₀/L, the moving hand appears as a [[driving term f sin ωt]].",
  r"\begin{gathered}m\ddot y=\frac{mg}{L}(x-y)-b\dot y\\ \hl{\ddot y+\gamma\dot y+\omega_0^2\,y=f\sin\omega t}\\ \omega_0=" + sig(w0) + r"\ \text{rad/s},\ \gamma=" + sig(g) + r"\ \text{s}^{-1},\ f=" + sig(f) + r"\ \text{m/s}^2\end{gathered}",
  what_if=[(f"If the string were {sig(4 * L)} m long", f"ω₀ would halve to {sig(S4L.w0)} rad/s, slower than the hand's {sig(w)} rad/s. That changes the motion completely (step 8)."),
           (f"If the mass were {sig(2 * m)} kg with the same b", f"ω₀ would stay {sig(w0)} rad/s but γ would halve to {sig(S2m.g)} s⁻¹: heavy masses are slowed less by the same friction."),
           ("If we wrote the string's pull as mg(y − x)/L", "the string would push the mass away from the hand, and the smallest gap would grow without limit. Testing the sign with the hand to the right catches this.")],
  measure=[f"For ω₀: hold the top still, let the mass swing gently and time 10 full swings. Divide by 10 to get the period, about {sig(T0)} s, and take 2π ÷ period. Do not count many more: after 10 swings friction has already shrunk the swing to about {sig(100 * math.exp(-g / 2 * 10 * T0), 2)} % of its first width.",
           f"For γ: with the top still, time how long the swing takes to shrink to half its width. Here about {sig(t_half, 2)} s; then γ = 2 ln 2 ÷ that time.",
           f"For the string's pull: hold the mass 1 cm to the side with a sensitive force gauge pushing horizontally. It reads about {sig(pull * 1000)} mN, which is mg × 1 cm ÷ L. That is like the weight of {sig(pull / G * 1000, 2)} g, so the gauge must show steps of 1 mN or finer."],
  note="Friction proportional to speed is an assumption of the problem. A magnet swinging above an aluminium plate comes close to it, and the gap to the plate sets b; plain air drag on a ball of this size grows faster than the speed."),

 step_w("The steady part: same rate as the hand, its own size and lag",
  f"Try a swing at the [[hand's own rate ω|given]]: y = A sin(ωt − δ). Put into the equation, the parts in step with y must match, and so must the parts a quarter cycle away. That gives the size [[A = {sig(cm(A))} cm|unknown]], {sig(A / x0)} times the hand's {sig(cm(x0))} cm, and the lag [[δ = {sig(deg(d))}°|unknown]].",
  r"\begin{gathered}y_\text{steady}=A\sin(\omega t-\delta)\\ \hl{A=\frac{g x_0/L}{\sqrt{(\omega_0^2-\omega^2)^2+\gamma^2\omega^2}}},\qquad \hl{\tan\delta=\frac{\gamma\omega}{\omega_0^2-\omega^2}}\end{gathered}",
  what_if=[("If the hand moved very slowly, at 0.5 rad/s", f"A would be {sig(cm(S05.A))} cm with a lag of {sig(deg(S05.d), 2)}°: the mass would simply follow the hand."),
           (f"If the hand moved twice as far ({sig(cm(2 * x0))} cm)", f"A would double to {sig(cm(S2x.A))} cm, while the lag would stay {sig(deg(S2x.d))}°."),
           ("If the hand moved at 4 rad/s, faster than ω₀", f"A would be {sig(cm(S4.A))} cm and the lag {sig(deg(S4.d), 3)}°, nearly half a cycle: the mass would go the opposite way to the hand.")],
  measure=["Wait until the swing no longer changes, then film the mass in front of a ruler. Half the distance between its left and right turning points is A.",
           f"For the lag, film the hand and the mass together and find how long after the hand the mass crosses the fixed line in the same direction (crossings are sharp in time, turning points are not). The lag is 360° × that time ÷ the period. Here the time is only {sig(d / w, 2)} s, about {sig(d / w * 60, 2)} frames at 60 frames per second, so average over many crossings or use a faster camera.",
           f"For the rate ω itself, drive the top with a slider and a motor crank instead of a hand, which cannot keep a steady rate and width. A long connecting rod keeps the motion close to a sine. Time 10 turns, {sig(10 * Td)} s here; then ω = 2π × 10 ÷ that time."],
  note="This uses the small-angle equation. Very close to ω = ω₀ with little friction, the predicted swing becomes large and the small-angle step itself fails."),

 step_w("The second part: the pendulum's own fading swing",
  f"The steady part cannot be everything: it has no freedom to match the start. With the hand held still, the pendulum has its own swing, at [[ω′ = {sig(wp, 4)} rad/s]], which shrinks as [[e^(−γt/2)]]. Adding it still satisfies the full equation, because it contributes [[zero|law]] to the right side. Its size [[K|unknown]] and starting angle [[φ|unknown]] are still free.",
  r"y(t)=A\sin(\omega t-\delta)+\hl{K\,e^{-\gamma t/2}\cos(\omega' t+\varphi)},\qquad \omega'=\sqrt{\omega_0^2-\tfrac{\gamma^2}{4}}",
  what_if=[(f"If the friction were doubled to b = {sig(2 * b)} kg/s", f"the second part would shrink to half in {sig(2 / S2b.g * math.log(2))} s instead of {sig(t_half)} s, but ω′ would only change to {sig(S2b.wp, 4)} rad/s."),
           (f"If b were above about {sig(bcrit)} kg/s", "the mass on a still hand would not swing past the middle again and again; it would creep back, and this cosine form would no longer apply."),
           ("If there were no friction at all", "this part would never fade, and the motion would stay a mixture of two rates for ever.")],
  measure=["Hold the top still, pull the mass a few centimetres aside, let go, and film it: this is the second part on its own.",
           "Read the successive turning points on one side from the video. Each is smaller than the one before by the same factor, " + f"here e^(−γT′/2) = {sig(math.exp(-g * math.pi / wp))}, where T′ = 2π/ω′ is the time of one full swing.",
           "Put a photogate at the lowest point, set to pendulum mode: it reports the time of one full swing, from which ω′ = 2π ÷ time. The swing must stay wide enough for the mass to leave the light beam completely on both sides."],
  note=f"Light friction is assumed: γ/2 = {sig(g / 2)} s⁻¹ is far below ω₀ = {sig(w0)} s⁻¹."),

 step_w("Use the start to fix K and φ",
  f"At t = 0 the two parts together must give [[position 0|given]] and [[velocity 0|given]]. The steady part alone would have the mass at {sig(cm(y0s))} cm, moving at {sig(cm(v0s))} cm/s, so the second part must cancel both. That gives K cos φ = {sig(cm(S.Kc))} cm and K sin φ = {sig(cm(S.Ks))} cm, so [[K = {sig(cm(K))} cm|unknown]] and [[φ = {sig(deg(phi))}°|unknown]].",
  r"\hl{K\cos\varphi=A\sin\delta},\qquad \hl{K\sin\varphi=\frac{A}{\omega'}\left(\omega\cos\delta-\tfrac{\gamma}{2}\sin\delta\right)}",
  what_if=[(f"If the mass were let go at {sig(cm(y0s))} cm, already moving at {sig(cm(v0s))} cm/s", "K would be 0: no start-up at all, and the steady swing from the first moment."),
           ("If the mass were let go at rest from +3 cm instead of 0", f"K would be {sig(cm(K3))} cm and φ {sig(deg(phi3))}°. A and δ would not change."),
           ("If there were no friction", f"K would be A₀ω/ω₀ = {sig(cm(S0.K))} cm, with A₀ = {sig(cm(S0.A))} cm the steady size without friction, and φ exactly 90°.")],
  measure=["Hold the mass from behind with an electromagnet (put a small steel screw in the back of the mass) and switch it off just as the slider passes the middle, moving right: the mass starts at rest, without a push from fingers. From behind, any leftover magnetic pull acts across the swing and not along it. Keep the brake magnet well away from the electromagnet's iron core, which would attract it even when switched off.",
           "Film the release and check the first frames: the mass's position should not change between them by more than the reading error.",
           f"To find K and φ from data, fit a steady sine to the late part of the video data, extend it back to t = 0 and subtract it. What is left is the second part; its first value should be about +{sig(cm(-y0s))} cm."],
  note="MIT's video names these two conditions and leaves the algebra to the viewer. The formulas for K and φ are ours, checked by a step-by-step simulation from rest."),

 step_w("The whole motion: an irregular start, then steady",
  f"At first the two swings have different rates and drift in and out of step, so the motion looks irregular. At {sig(t_big, 2)} s they add up to the largest swing, [[{sig(cm(abs(y_big)))} cm|warn]], {sig(over)} times the steady size. By about [[{sig(t_set, 2)} s]] the second part is down to 1 % of its starting size, and the mass swings steadily by [[{sig(cm(A))} cm|unknown]]. [[How it was started no longer matters.]]",
  r"\hl{y(t)=A\sin(\omega t-\delta)+K e^{-\gamma t/2}\cos(\omega't+\varphi)}\;\xrightarrow{\ t\gg 2/\gamma\ }\;A\sin(\omega t-\delta)",
  what_if=[(f"If the friction were doubled to b = {sig(2 * b)} kg/s", f"the 1 % time would halve to {sig(2 / S2b.g * math.log(100), 2)} s and the largest swing would be {sig(cm(abs(y2b)))} cm."),
           ("If the hand moved at 3 rad/s, closer to ω₀", f"the two parts would drift apart more slowly, and the swing would build up to {sig(cm(abs(y3)))} cm, at about {sig(t3, 2)} s."),
           (f"If we judged the final size at {sig(t_big, 2)} s", f"we would be wrong by {sig((over - 1) * 100, 2)} %. Waiting for the second part to fade is what makes the reading of A correct.")],
  measure=["Track the mass on video from the release for a full minute and plot y against time. You read off position versus time, and the changing turning points show the start-up.",
           "Put an ultrasonic distance sensor to one side, about half a metre from the middle, level with the mass and facing it along its path. It must stay outside the swing, and most such sensors cannot measure closer than about 15 cm. It reports the distance to the mass many times per second; the change from the reading for the mass at rest in the middle is y (with the sensor on the left, farther away means positive y).",
           "Compare two runs with different starts: after a minute, at the same point of the hand's cycle, the two records should agree within the reading error."],
  note=f"The largest lean is {sig(deg(th_max), 2)}°. A simulation of the full pendulum, without the small-angle step, differs from this formula by at most {sig(cm(err_small), 1)} cm in the first minute."),

 step_w("Slow hand: together. Fast hand: opposite",
  f"The sign of [[ω₀² − ω²]] decides the steady motion. Here the hand is [[slower than ω₀]], so the mass goes [[with the hand|law]], as if it hung on a [[longer string]], {sig(Leff)} m, from a still point [[{sig(hpiv)} m above the hand|unknown]]. A hand [[faster than ω₀]] makes the mass go [[against it|warn]], as if on a shorter string.",
  r"\gamma\to0:\quad \frac{y}{x}=\frac{\omega_0^2}{\omega_0^2-\omega^2}=" + sig(ratio0) + r",\qquad \hl{L_\text{eff}=\frac{g}{\omega^2}}=" + sig(Leff) + r"\ \text{m}",
  what_if=[("If the hand moved at 4 rad/s", f"the effective length would be {sig(Leff4)} m, shorter than the string: the still point would lie on the string itself, {sig(below4)} m below the hand, and the mass would go opposite to the hand, {sig(abs(r4))} times as far."),
           ("If the hand moved at 1 rad/s", f"the effective length would be {sig(Leff1)} m and the mass would go with the hand, only {sig(r1)} times as far."),
           ("If the hand shook at 10 rad/s", f"the mass would hardly move: {sig(cm(S10.A), 2)} cm against the hand's {sig(cm(x0))} cm. A mass that stays nearly still while its support shakes is the basis of many seismographs.")],
  measure=["Film the steady swing from the front and, in several frames, draw the string's line and extend it. The lines cross close to one point: above the hand for a slow hand, on the string for a fast one.",
           "Hold a washer on the end of a thread, move your hand slowly, then quickly, and watch whether the washer goes with your hand or against it.",
           "Change the slider's rate in small steps, wait each time for the swing to settle, and note the size and direction. The switch from 'with' to 'against' happens around ω₀."],
  note=f"The still point is exact only without friction. With our friction the mass lags by {sig(deg(d))}° and swings {sig(A / x0)} instead of {sig(ratio0)} times as far, so that point still moves by about {sig(cm(resid), 1)} cm to each side. The switch is then gradual: at ω = ω₀ the lag is 90°."),
]

exercise(
 "33-pendulum-moving-top", 33, "A pendulum whose top is moved to and fro", "Driven, damped pendulum: start-up, steady swing and phase",
 "RES.8-005 Fall 2012, Driven Harmonic Oscillators (problem 2 of the video)",
 "https://ocw.mit.edu/courses/res-8-005-vibrations-and-waves-problem-solving-fall-2012/pages/problem-solving-videos/driven-harmonic-oscillators-1/",
 "A small mass hangs on a light string. The hand holding the top moves sideways as x₀ sin ωt. At t = 0 the mass is at rest straight below the hand and is let go. Friction is proportional to its speed, and the swings stay small. Find the sideways position y(t) of the mass.",
 [("L", "length of the string", f"{sig(L)} m (our example)"),
  ("m", "the mass", f"{sig(m)} kg (our example)"),
  ("b", "friction: force per speed", f"{sig(b)} kg/s (our example)"),
  ("x₀", "how far the hand moves to each side", f"{sig(cm(x0))} cm (our example)"),
  ("ω", "the hand's rate (angular frequency)", f"{sig(w)} rad/s, one full cycle in {sig(Td)} s (our example)"),
  ("g", "free-fall acceleration", f"{sig(G)} m/s²")],
 steps,
 r"\begin{aligned}y(t)&=A\sin(\omega t-\delta)+K e^{-\gamma t/2}\cos(\omega' t+\varphi)\\ A&=\frac{g x_0/L}{\sqrt{(\omega_0^2-\omega^2)^2+\gamma^2\omega^2}},\quad \tan\delta=\frac{\gamma\omega}{\omega_0^2-\omega^2}\\ \omega_0^2&=\frac gL,\quad \gamma=\frac bm,\quad \omega'=\sqrt{\omega_0^2-\tfrac{\gamma^2}{4}}\\ K\cos\varphi&=A\sin\delta,\quad K\sin\varphi=\frac{A}{\omega'}\left(\omega\cos\delta-\tfrac{\gamma}{2}\sin\delta\right)\end{aligned}",
 "Our equation of motion, the steady size A, the lag δ, the fading second part and the with/against behaviour (longer or shorter string) agree with MIT's video. MIT states that y(0) = 0 and dy/dt(0) = 0 fix the two constants and leaves that algebra to the viewer, so the formulas for K and φ, and the exact position of the still point, are ours, not MIT's. The build confirms them by simulating the forces step by step from rest for ten different cases, and it also simulates the full pendulum without the small-angle step. The problem is symbolic; the numbers are our example.",
 course="8.03", verified="official",
)
