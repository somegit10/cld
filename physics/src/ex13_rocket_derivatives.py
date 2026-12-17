import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# Example numbers (ours, not MIT's: the original is symbolic)
a0, t0, g = 40.0, 2.0, 9.8            # m/s^2, s, m/s^2

def y(t, a0=a0, t0=t0, g=g):
    return 0.5 * (a0 - g) * t ** 2 - a0 / (30 * t0 ** 4) * t ** 6

def v(t, a0=a0, t0=t0, g=g):
    return (a0 - g) * t - a0 / (5 * t0 ** 4) * t ** 5

def a(t, a0=a0, t0=t0, g=g):
    return (a0 - g) - a0 / t0 ** 4 * t ** 4

def push(t, a0=a0, t0=t0):
    """Non-gravity force per kilogram (engine push, minus any drag) = a + g."""
    return a0 * (1 - (t / t0) ** 4)

# --- Independent route 1: numerical derivatives of the GIVEN y(t) (central differences) ---
h = 1e-3
for tt in (0.3, 1.0, 1.7):
    check((y(tt + h) - y(tt - h)) / (2 * h), v(tt), f"v({tt}) = numerical dy/dt", rel=1e-5)
    check((y(tt + h) - 2 * y(tt) + y(tt - h)) / h ** 2, a(tt), f"a({tt}) = numerical d2y/dt2", rel=1e-4)

# --- Independent route 2: start from rest, integrate a(t) numerically, recover y(t0), v(t0) ---
def integrate(T, n=200000):
    dt = T / n; vv, yy = 0.0, 0.0
    for i in range(n):
        tm = (i + 0.5) * dt
        am = a(tm)
        yy += vv * dt + 0.5 * am * dt * dt; vv += am * dt
    return vv, yy
vn, yn = integrate(t0)
check(round(vn, 5), round(v(t0), 5), "v(t0): integrate a(t) from rest vs formula")
check(round(yn, 4), round(y(t0), 4), "y(t0): integrate a(t) from rest vs formula")

# Starting conditions
check(y(0) + 1, 1, "y(0) = 0"); check(v(0) + 1, 1, "v(0) = 0")
a_start = a(0); check(a_start, a0 - g, "a(0) = a0 - g")

# Burnout: acceleration must equal -g (engine off -> only gravity)
a_burn = a(t0)
check(a_burn, -g, "a(t0) = -g")
for aa, tt in ((80.0, 2.0), (25.0, 1.0), (13.0, 3.5)):
    check(a(tt, aa, tt), -g, f"a(t0) = -g for a0={aa}, t0={tt}")

# Burnout speed and height, closed forms
v_burn, y_burn = v(t0), y(t0)
check(v_burn, t0 * (0.8 * a0 - g), "v(t0) closed form")
check(y_burn, t0 ** 2 * ((a0 - g) / 2 - a0 / 30), "y(t0) closed form")

# Fastest moment during the burn: a = 0
t_star = t0 * ((a0 - g) / a0) ** 0.25
check(a(t_star) + 1, 1, "a(t*) = 0")
v_max = v(t_star)
# brute-force scan of v(t) on the burn interval
v_scan = max(v(i * t0 / 200000) for i in range(200001))
check(v_scan, v_max, "max of v(t) found by scanning", rel=1e-8)

# Coasting phase after burnout: a = -g
t_up = v_burn / g
t_peak = t0 + t_up
y_peak = y_burn + v_burn ** 2 / (2 * g)
def coast_sim(n=400000):
    dt = 10.0 / n; vv, yy, t = v_burn, y_burn, t0
    best = yy
    for _ in range(n):
        yy += vv * dt - 0.5 * g * dt * dt; vv -= g * dt; t += dt
        best = max(best, yy)
        if vv < 0: break
    return best, t
y_pk_sim, t_pk_sim = coast_sim()
check(round(y_pk_sim, 3), round(y_peak, 3), "peak height: coasting simulation vs formula")
check(round(t_pk_sim, 3), round(t_peak, 3), "peak time: coasting simulation vs formula")
# energy route for the coast
check(0.5 * v_burn ** 2, g * (y_peak - y_burn), "coast: kinetic energy per kg at burnout = g x extra height")

# Values used in what-ifs
a1 = a(1.0); v1 = v(1.0); y1 = y(1.0)
moon = 1.62
a_start_moon = a0 - moon
v_burn_2a0 = v(2.0, 2 * a0); a_start_2a0 = 2 * a0 - g
v_burn_t1 = v(1.0, a0, 1.0)
t0b = 4.0; v_burn_t4 = v(t0b, a0, t0b); y_burn_t4 = y(t0b, a0, t0b); y_peak_t4 = y_burn_t4 + v_burn_t4 ** 2 / (2 * g)
a_weak = 1.2 * g; v_burn_weak = v(t0, a_weak); y_burn_weak = y(t0, a_weak)
check(v_burn_weak < 0, True, "weak engine: falling at burnout")
a_noexp = (a0 - g) - a0 / (30 * t0 ** 4) * t0 ** 4     # forgot the 6 and 5 from the power rule
a_20 = (a0 - g) - 1.5 * a0                              # coefficient 1/20 instead of 1/30
push0, push1, push15 = push(0), push(1.0), push(1.5)
check(push0, a(0) + g, "push = a + g at 0"); check(push15, a(1.5) + g, "push = a + g at 1.5 s")
m_r = 0.5; thrust0 = m_r * push0
t_star_2a0 = t0 * ((2 * a0 - g) / (2 * a0)) ** 0.25; v_max_2a0 = v(t_star_2a0, 2 * a0)
t_star_moon = t0 * ((a0 - moon) / a0) ** 0.25
extra_rise = v_burn ** 2 / (2 * g)
check(y_peak_t4 / y_peak, 4.0, "peak height scales as t0^2")
pad_h = 10.0

W = [
 [why("Why do we have to choose 'up is positive' and 'y = 0 at the pad' before anything else?",
      "The formula y(t) gives a single number, and a single number only becomes a place once we know where it is counted from and in which direction.",
      "The sky has no built-in zero and no built-in 'positive'; those are labels we attach.",
      "The given formula is positive for small t (its t² term wins when t is small), so for the rocket to rise it must be counting heights upward.",
      "It must also be counted from the launch pad, because the formula gives y = 0 at t = 0, the moment the rocket sits on the pad.",
      "So the formula itself fixes our choice: zero at the pad, up positive; any other choice would need a different formula for the same flight.",
      root="def-coordinates"),
  why("Why do both pieces of y(t) come out in metres?",
      "In ½(a₀ − g)t², an acceleration (m/s²) times a time squared (s²) gives m/s² × s² = m.",
      "In (a₀/30t₀⁴)·t⁶, the t⁶ on top and the t₀⁴ underneath leave two powers of seconds: s⁶ ÷ s⁴ = s².",
      "So that piece is also (m/s²) × s² = m; the 30 is a pure number with no unit.",
      "Two quantities can be added or subtracted only if they have the same unit, because you cannot take 'seconds' away from 'metres'.",
      "So a formula for a height whose pieces all come out in metres passes this basic test; one piece in different units would mean a typing or algebra error.",
      root="math")],
 [why("Why is the velocity the derivative of y(t)?",
      "Velocity is how fast position changes: the change in y divided by the time it took.",
      "Over a long stretch that division gives only an average; we want the value at one instant.",
      "So we shrink the time stretch towards zero and see what the ratio settles to.",
      "That 'settled ratio' as the time stretch shrinks to zero is exactly what a derivative is.",
      "So by definition, v(t) = dy/dt.",
      root="def-velocity"),
  why("Why does the derivative of t⁶ give 6t⁵ (the power rule)?",
      "Write (t + Δt)⁶ out in full: it is t⁶ + 6t⁵Δt + (terms with Δt², Δt³, … up to Δt⁶).",
      "The 6 appears because there are 6 ways to take one Δt and five t's when multiplying six brackets (t + Δt) together.",
      "So the change (t + Δt)⁶ − t⁶, divided by Δt, is 6t⁵ plus terms that each still contain Δt.",
      "As Δt shrinks to zero those extra terms vanish, leaving exactly 6t⁵.",
      "The same counting for any whole power n gives n·tⁿ⁻¹, which is the power rule; it is pure algebra plus the definition of a limit.",
      root="math-calculus"),
  why("Why must v(0) come out as 0, and why is it a check rather than an extra assumption?",
      "The problem says the rocket is at rest at t = 0, just about to launch.",
      "'At rest' means its position is not changing at that instant.",
      "A position that is not changing has zero rate of change, and that rate is the velocity.",
      "Our formula for v has a t in every term, so putting t = 0 makes every term 0, giving v(0) = 0.",
      "Since we got that from differentiating the given y(t), not by imposing it, it confirms the given formula really describes a rocket starting from rest.",
      root="def-velocity")],
 [why("Why is the acceleration the derivative of the velocity?",
      "Acceleration measures how quickly the velocity changes.",
      "As with velocity, we want its value at one instant, not an average over a stretch.",
      "So we take the change in velocity over a short time, divide by that time, and let the time shrink to zero.",
      "That limit is the derivative of v(t), which is also the second derivative of y(t).",
      "So a(t) = dv/dt = d²y/dt², by the definition of acceleration.",
      root="def-acceleration"),
  why("Why does the constant term (a₀ − g)t give just (a₀ − g) when differentiated?",
      "(a₀ − g) is a fixed number; it does not change with time.",
      "(a₀ − g)·t grows by exactly (a₀ − g) for every second that passes.",
      "A quantity that grows by the same amount each second changes at that steady rate.",
      "Its rate of change is therefore (a₀ − g), the slope of a straight line.",
      "In power-rule terms, t = t¹ differentiates to 1·t⁰ = 1, so (a₀ − g)·t becomes (a₀ − g)·1.",
      root="math-calculus"),
  why(f"Why is the starting acceleration a₀ − g = {sig(a_start)} m/s², less than a₀?",
      "At t = 0 the t⁴ term is zero, so only (a₀ − g) is left.",
      "The g is there because gravity pulls the rocket down the whole time; in our 'up positive' axis gravity's acceleration is −g.",
      "The engine (with any other non-gravity push) on its own would give +a₀ at launch; gravity takes g of that away.",
      "Accelerations from different forces add because forces add, and Newton's second law makes acceleration proportional to the net force.",
      f"So the rocket actually speeds up at {sig(a0)} − {sig(g)} = {sig(a_start)} m/s² at the start.",
      root="newton2")],
 [why("Why must the acceleration be exactly −g at burnout?",
      "At t₀ the fuel is used up, so the engine stops pushing.",
      "With no engine push (and ignoring air drag), the only force left on the rocket is its weight.",
      "Weight is m·g downward, so Newton's second law gives acceleration = (−mg)/m = −g in our 'up positive' axis.",
      "The mass cancels because the same mass sets both the weight and the resistance to acceleration.",
      "That is why every freely falling object near Earth has acceleration −g, whatever its mass.",
      root="gravity-g"),
  why("Why does our formula give −g at t₀ for any a₀ and t₀, not just our numbers?",
      "Put t = t₀ into a(t) = (a₀ − g) − a₀t⁴/t₀⁴.",
      "The fraction t⁴/t₀⁴ becomes t₀⁴/t₀⁴ = 1.",
      "So a(t₀) = (a₀ − g) − a₀·1.",
      "The a₀ terms cancel exactly, leaving −g.",
      "No number was plugged in for a₀ or t₀, so the cancellation holds for every rocket this formula describes; the build also tests three different pairs.",
      root="math"),
  why("Why does it matter that the acceleration has no jump at t₀?",
      "Just after burnout the acceleration is −g (only gravity acts).",
      "Our formula reaches exactly −g as t approaches t₀, so before and after join smoothly.",
      "A jump in acceleration would mean the force on the rocket changes suddenly at t₀.",
      "For this formula the engine push per kilogram, a + g, has already fallen to zero by t₀, so switching the engine off changes nothing.",
      "So the given y(t) describes an engine whose push fades to nothing exactly at burnout, and the motion joins smoothly onto free flight.",
      root="newton2")],
 [why("Why is 'acceleration + g' the engine's push per kilogram?",
      "Newton's second law: the net force equals mass × acceleration, F_net = m·a.",
      "The net force is the engine push P (up) plus the weight −mg (down, in our axis), ignoring drag for now.",
      "So P − mg = m·a, and dividing by m gives P/m = a + g.",
      "That means: whatever acceleration we see, add g back to undo gravity and you are left with the push per kilogram.",
      "With a = (a₀ − g) − a₀t⁴/t₀⁴, adding g gives a₀(1 − t⁴/t₀⁴): it starts at a₀ and fades to 0 at t₀.",
      root="newton2"),
  why("Why does an accelerometer on the rocket read a + g, not a?",
      "An accelerometer is a small mass on a spring inside a case; it reports how much the spring is stretched or squeezed.",
      "Gravity pulls the small mass and the case equally per kilogram, so gravity alone never stretches the spring; only the other forces on the case (engine, drag, the pad's support) do.",
      "So the spring's stretch tracks the non-gravity force per kilogram, which is a + g by the previous chain.",
      "That is why a phone lying still on a table reads about 9.8 m/s² (a = 0, so a + g = g), and a freely falling phone reads about 0.",
      "The same equal-pull-per-kilogram of gravity is why astronauts in orbit feel weightless.",
      root="gravity-g")],
 [why("Why is the rocket fastest exactly when a = 0?",
      "Acceleration is the rate of change of velocity.",
      "While a is positive, the velocity is still increasing.",
      "Once a turns negative, the velocity starts decreasing.",
      "The changeover from increasing to decreasing is the highest point of the velocity curve, and at that instant the rate of change is zero.",
      "So the maximum of v(t) is where a(t) = 0, the same reason a hill's top is where the ground is level.",
      root="math-calculus"),
  why("Why does the rocket start slowing down while its engine is still firing?",
      "After t*, a is negative, so velocity falls.",
      "a = (push per kg) − g, so a is negative once the push per kg is less than g.",
      "The push per kilogram fades as a₀(1 − t⁴/t₀⁴), from a₀ down to 0.",
      "It passes through g at some instant before t₀; after that the engine no longer holds up the rocket's own weight.",
      "An engine push smaller than the weight cannot keep speeding the rocket up, because by Newton's second law the net force then points down.",
      root="newton2"),
  why("Why is t* = t₀·((a₀ − g)/a₀)^¼?",
      "Set a(t*) = 0: (a₀ − g) − a₀t*⁴/t₀⁴ = 0.",
      "Move one term across: a₀t*⁴/t₀⁴ = a₀ − g.",
      "Divide by a₀ and multiply by t₀⁴: t*⁴ = t₀⁴(a₀ − g)/a₀.",
      "Take the fourth root (both sides are positive, so the positive root is the time we want): t* = t₀((a₀ − g)/a₀)^¼.",
      "Since (a₀ − g)/a₀ is between 0 and 1, its fourth root is also between 0 and 1, so t* always comes before burnout.",
      root="math")],
 [why(f"Why is the burnout speed t₀(⅘a₀ − g) = {sig(v_burn)} m/s?",
      "Put t = t₀ into v(t) = (a₀ − g)t − a₀t⁵/(5t₀⁴).",
      "The second term becomes a₀t₀⁵/(5t₀⁴) = a₀t₀/5.",
      "So v(t₀) = (a₀ − g)t₀ − a₀t₀/5 = t₀(a₀ − a₀/5 − g) = t₀(⅘a₀ − g).",
      f"With our numbers: {sig(t0)} × (0.8 × {sig(a0)} − {sig(g)}) = {sig(t0)} × {sig(0.8 * a0 - g)} = {sig(v_burn)} m/s.",
      "The build confirms it by a separate route: stepping the acceleration forward from rest in 200 000 small time steps gives the same speed.",
      root="math"),
  why("Why is the burnout speed negative (the rocket already falling) if a₀ is less than 1.25 g?",
      "v(t₀) = t₀(⅘a₀ − g), and t₀ is positive.",
      "So the sign of v(t₀) is the sign of (⅘a₀ − g).",
      "⅘a₀ − g is negative exactly when ⅘a₀ < g, that is a₀ < 5g/4 = 1.25g.",
      "Physically, the push per kilogram, a₀(1 − t⁴/t₀⁴), averages only ⅘a₀ over the burn (the average of t⁴/t₀⁴ from 0 to t₀ is ⅕).",
      "If that average push is less than g, gravity takes away more speed over the burn than the engine adds, so the rocket is moving down by burnout.",
      root="math-calculus")],
 [why("Why is the acceleration exactly −g after burnout?",
      "The engine has stopped, and we are ignoring air drag.",
      "The only force left is the rocket's weight, m·g downward.",
      "Newton's second law gives a = −mg/m = −g; the mass cancels.",
      "So the velocity drops by g every second, like any thrown ball.",
      "That is the same −g our burn formula already reached at t₀, so the two phases join with no jump.",
      root="gravity-g"),
  why(f"Why does the rocket climb an extra v²/(2g) = {sig(extra_rise, 4)} m after burnout?",
      "The kinetic energy per kilogram at burnout is ½v(t₀)².",
      "Rising a height h against gravity costs g·h of energy per kilogram, stored as gravitational potential energy.",
      "With no drag, no energy is lost, so the rocket keeps rising until all ½v² is turned into g·h.",
      "Setting ½v(t₀)² = g·h gives h = v(t₀)²/(2g).",
      "No energy leaks away because gravity is the only force doing work, and the work it does depends only on the change in height, so it is stored as potential energy and could be given back in full.",
      "That bookkeeping always balances because total energy is never created or destroyed.",
      root="energy-conservation"),
  why(f"Why does it take v(t₀)/g = {sig(t_up, 3)} s to reach the top?",
      "At the top the rocket stops rising for an instant: its velocity is 0.",
      f"After burnout the velocity drops by g = {sig(g)} m/s every second.",
      f"Starting from {sig(v_burn)} m/s, it takes {sig(v_burn)} ÷ {sig(g)} seconds to lose all of it.",
      "That works because the speed drops by the same amount each second, so total drop = rate × time.",
      "This uses only the definition of acceleration (change of velocity per second) with a constant value −g.",
      root="def-acceleration")],
]
_W = iter(W)
def step_w(*a_, **k):
    return step(*a_, whys=next(_W), **k)

steps = [
 step_w("Set up the axis: up is positive, zero at the pad",
  f"A small rocket stands on its pad. We measure height [[y|unknown]] [[upward|law]] from the pad, and start the clock at launch. The given height is y(t) = ½(a₀ − g)t² − (a₀/30t₀⁴)t⁶ while the fuel burns. Check it first: at t = 0 both terms are 0, so [[y(0) = 0]], the rocket starts on the pad. Each term comes out in metres. One second in, our example rocket is at y = {sig(y1, 3)} m.",
  r"\hl{y(t) = \tfrac12(\given{a_0}-g)\,t^2 - \frac{\given{a_0}}{30\,\given{t_0}^4}\,t^6} \qquad (0\le t\le t_0)",
  what_if=[("If we measured y downward instead", f"every height would change sign: one second in, y = {sig(-y1, 3)} m, and the starting acceleration would read {sig(-a_start)} m/s². The flight is the same; only the labels flip."),
           (f"If the pad stood on a {sig(pad_h)} m hill and we put y = 0 at the hill's foot", f"every height would be {sig(pad_h)} m larger (one second in: {sig(y1 + pad_h, 3)} m), but velocities and accelerations would not change at all, because adding a constant does not change any rate of change."),
           ("If a term came out in metres per second instead of metres", "it could not be added to the other term; that would tell us the formula had been copied wrongly before we did any calculus.")],
  measure=["A barometric altimeter on board: it reads air pressure and converts it to height above the pressure it read on the pad.",
           "Film the flight from the side next to a pole of known height and read y off each video frame.",
           "Stand a known distance from the pad and measure the angle up to the rocket with a clinometer: height = distance × tan(angle)."],
  note="The given y(t) holds only while the fuel burns (0 ≤ t ≤ t₀). Example values a₀ and t₀ are ours; MIT's problem is symbolic."),

 step_w("Velocity: differentiate the height once",
  f"Velocity is how fast height changes: [[v = dy/dt|law]]. Use the power rule (tⁿ becomes n·tⁿ⁻¹) on each term. The t² term gives (a₀ − g)t; the t⁶ term gives 6t⁵/30 = t⁵/5. At t = 0 every term is 0, so [[v(0) = 0]], as a rocket at rest should. One second in: v = [[{sig(v1)} m/s|unknown]].",
  r"\unknown{v(t)} = \frac{dy}{dt} = (a_0-g)\,t - \frac{a_0}{5\,t_0^4}\,t^5",
  what_if=[(f"If a₀ doubled to {sig(2 * a0)} m/s²", f"the speed at burnout would be {sig(v_burn_2a0)} m/s instead of {sig(v_burn)} m/s."),
           (f"If the fuel burned for {sig(1.0)} s instead of {sig(t0)} s (same a₀)", f"the speed at burnout would be only {sig(v_burn_t1)} m/s: v(t₀) = t₀(⅘a₀ − g) grows in proportion to the burn time."),
           ("If we forgot to multiply by the power (wrote t⁵/30 instead of 6t⁵/30)", f"we would get the wrong burnout speed, {sig((a0 - g) * t0 - a0 / (30 * t0 ** 4) * t0 ** 5)} m/s instead of {sig(v_burn)} m/s.")],
  measure=["Doppler radar pointed straight up: it reads the frequency shift of the reflected wave, which is proportional to the rocket's speed along the beam.",
           "Video: height change between two frames ÷ time between frames (1/30 s at 30 frames per second).",
           "Take the onboard altimeter's height log and divide each change in height by the time between readings."],
  note="Each derivative is exact; the build also checks v(t) against a numerical slope of the given y(t)."),

 step_w("Acceleration: differentiate a second time",
  f"Acceleration is how fast velocity changes: [[a = dv/dt|law]]. The (a₀ − g)t term gives the constant (a₀ − g). The t⁵ term gives 5t⁴/5 = t⁴. So a(t) = (a₀ − g) − a₀t⁴/t₀⁴. At launch the rocket speeds up at [[{sig(a_start)} m/s²|unknown]]; one second in, {sig(a1)} m/s².",
  r"\hl{\unknown{a(t)} = (a_0-g) - \frac{a_0}{t_0^4}\,t^4}",
  what_if=[(f"If a₀ were {sig(2 * a0)} m/s²", f"the launch acceleration would be {sig(a_start_2a0)} m/s² instead of {sig(a_start)} m/s²."),
           (f"If the same rocket and engine flew on the Moon (g = {sig(moon)} m/s²)", f"the launch acceleration would be {sig(a_start_moon)} m/s²: gravity takes much less away."),
           ("If we wrote +g instead of −g", f"the launch acceleration would come out {sig(a0 + g)} m/s², as if gravity helped the rocket up. A sign check against 'up is positive' catches this.")],
  measure=["An onboard accelerometer reads a + g (step 5); subtract 9.8 m/s² from its reading to get a.",
           "Fit a curve to the Doppler-radar speeds and take its slope at each time.",
           "Video: take the change in speed between frames, divided by the time between them (noisy, so average over several frames)."],
  note="This a(t) is MIT's answer. The build also checks it against a numerical second derivative of y(t)."),

 step_w("Check at burnout: only gravity should be left",
  f"At [[t₀|given]] the fuel is gone, so only gravity acts and a must be [[−g|law]]. Put t = t₀: t⁴/t₀⁴ = 1, so a = (a₀ − g) − a₀ = [[−g|unknown]] = {sig(a_burn)} m/s². The a₀ cancels for every rocket, not just ours. This also shows the acceleration has [[no jump|warn]] at burnout.",
  r"a(t_0) = (a_0-g) - a_0\cdot\frac{t_0^4}{t_0^4} = \hl{-g} = -" + sig(g) + r"\ \text{m/s}^2",
  what_if=[("If we had forgotten the power-rule factors (6, then 5)", f"we would get a(t₀) = {sig(a_noexp)} m/s², positive at burnout: impossible for a rocket with no engine. The check catches the mistake."),
           ("If the t⁶ coefficient were 1/20 instead of 1/30", f"a(t₀) would be {sig(a_20)} m/s², a stronger downward pull than gravity alone; with no drag that would need the 'engine' to pull the rocket downward (push per kg a + g = {sig(a_20 + g)} m/s²). The 1/30 in the problem is exactly what makes a(t₀) come out as −g."),
           (f"If a₀ were {sig(2 * a0)} m/s² or t₀ were 1 s", f"a(t₀) is still exactly {sig(-g)} m/s²; the build checks three different pairs.")],
  measure=["The onboard accelerometer reads about 0 at burnout (it reads a + g, and a = −g), the same as in free fall.",
           "Video after burnout: the speed drops by about 9.8 m/s every second, like a thrown ball.",
           "The altimeter log after burnout fits a parabola whose second derivative is −9.8 m/s²."],
  note="We ignore air drag. A real rocket also feels drag, which would make the deceleration after burnout a bit bigger than g while it moves up."),

 step_w("What the engine is doing: push per kilogram",
  f"Newton's second law: engine push minus weight = m·a, so the [[push per kilogram = a + g|law]] (ignoring drag). Here that is a₀(1 − t⁴/t₀⁴): [[{sig(push0)} m/s²]] at launch, {sig(push1)} m/s² at 1 s, {sig(push15)} m/s² at 1.5 s, and [[0 at burnout|warn]]. The engine fades out smoothly.",
  r"\frac{P}{m} = a+g = \hl{a_0\Big(1-\frac{t^4}{t_0^4}\Big)}",
  what_if=[(f"If the rocket's mass at launch were {sig(m_r)} kg", f"the engine push at launch would be {sig(m_r)} × {sig(push0)} = {sig(thrust0)} N."),
           ("If the push were constant at a₀ the whole burn instead of fading", f"the acceleration would stay at {sig(a_start)} m/s² until burnout and then drop suddenly to −{sig(g)} m/s²: a jump, unlike our smooth formula."),
           (f"If we forgot to add g back", f"we would say the engine pushes only {sig(a_start)} m/s² at launch, underestimating it by {sig(g)} m/s²: part of the push goes into holding the rocket up against its weight.")],
  measure=["An onboard accelerometer reads this directly: it measures a + g, the non-gravity force per kilogram (strictly, engine push minus drag, per kilogram).",
           "A thrust stand: clamp the motor to a load cell, which reads the push in newtons over time; divide by the rocket's mass at that moment.",
           "Read the motor's published thrust curve (newtons vs time) from its maker and divide by the rocket's mass."],
  note="We treat the push as the only non-gravity force and do not track the fuel mass being lost. P/m here is the push per kilogram of the rocket's mass at that moment; real motors also have a sharp spike at ignition that this smooth formula leaves out."),

 step_w("The fastest moment comes before burnout",
  f"Speed is greatest where [[a = 0|law]]. Set (a₀ − g) = a₀t⁴/t₀⁴: [[t* = {sig(t_star, 4)} s|unknown]], before burnout at {sig(t0)} s. Top speed: [[v = {sig(v_max, 4)} m/s|unknown]]. After t* the push per kilogram is below g, so the rocket [[slows down|warn]] even though the engine still fires.",
  r"t^* = t_0\Big(\frac{a_0-g}{a_0}\Big)^{1/4} = " + sig(t_star, 4) + r"\ \text{s}, \qquad v(t^*) = " + sig(v_max, 4) + r"\ \text{m/s}",
  what_if=[(f"If a₀ were {sig(2 * a0)} m/s²", f"the fastest moment would move later, to {sig(t_star_2a0, 4)} s, with top speed {sig(v_max_2a0, 4)} m/s."),
           (f"On the Moon (g = {sig(moon)} m/s²)", f"the fastest moment would be at {sig(t_star_moon, 4)} s, nearly at burnout, because the fading push stays above the weak gravity almost to the end."),
           ("With no gravity at all (deep space)", f"t* would equal t₀ = {sig(t0)} s: any push at all keeps speeding the rocket up, so it is fastest at burnout.")],
  measure=["Find the peak of the Doppler-radar speed record and read its time.",
           f"Find when the onboard accelerometer reading drops through 9.8 m/s² (where a + g = g, so a = 0); at {sig(t_star, 4)} s for our rocket.",
           "Fit the video heights and find where the height-vs-time curve is steepest."],
  note="The build confirms t* and the top speed by scanning v(t) at 200 000 times during the burn."),

 step_w("Height and speed at burnout",
  f"Put t = t₀ into v and y. Speed: v(t₀) = t₀(⅘a₀ − g) = [[{sig(v_burn)} m/s|unknown]], upward. Height: y(t₀) = t₀²(½(a₀ − g) − a₀/30) = [[{sig(y_burn, 4)} m|unknown]]. The build gets the same two numbers by stepping the acceleration forward from rest.",
  r"v(t_0) = t_0\big(\tfrac45 a_0 - g\big) = " + sig(v_burn) + r"\ \text{m/s},\quad y(t_0) = " + sig(y_burn, 4) + r"\ \text{m}",
  what_if=[(f"If the burn lasted {sig(t0b)} s instead of {sig(t0)} s (same a₀)", f"burnout speed would double to {sig(v_burn_t4)} m/s and burnout height would quadruple to {sig(y_burn_t4, 4)} m, because v(t₀) ∝ t₀ and y(t₀) ∝ t₀²."),
           (f"If a₀ were only 1.2g = {sig(a_weak, 4)} m/s²", f"the burnout speed would be {sig(v_burn_weak, 3)} m/s: the rocket would already be sinking at burnout (it is falling whenever a₀ < 1.25g), at a height of {sig(y_burn_weak, 3)} m."),
           ("If we used the 'average' speed v(t₀)/2 to get the height", f"we would get {sig(v_burn / 2 * t0, 4)} m instead of {sig(y_burn, 4)} m; that shortcut only works for constant acceleration.")],
  measure=["The altimeter log: read the height at the moment the accelerometer reading drops to about 0.",
           "Video: the bright exhaust flame goes out at burnout (a hobby motor's thin smoke trail continues afterwards, from its delay charge); read the height in that frame.",
           "Doppler radar: read the speed at the burnout time."],
  note="Formulas assume the given y(t) is exact during the burn and no drag. The 1.25g limit is a property of this particular push profile."),

 step_w("After burnout: coast up to the peak",
  f"After t₀ only gravity acts, so a = [[−g|law]] (as step 4 promised). The speed falls by {sig(g)} m/s each second, reaching zero after {sig(v_burn)}/{sig(g)} = [[{sig(t_up, 3)} s]]. Energy gives the extra climb: v²/(2g) = {sig(extra_rise, 4)} m. Peak: [[{sig(y_peak, 4)} m|unknown]] at t = [[{sig(t_peak, 3)} s|unknown]].",
  r"y_\text{peak} = y(t_0) + \frac{v(t_0)^2}{2g} = " + sig(y_peak, 4) + r"\ \text{m}, \quad t_\text{peak} = t_0 + \frac{v(t_0)}{g} = " + sig(t_peak, 3) + r"\ \text{s}",
  what_if=[(f"If the burn lasted {sig(t0b)} s", f"the peak would be {sig(y_peak_t4, 4)} m, exactly {sig(y_peak_t4 / y_peak, 3)} times higher: with a₀ fixed, burnout speed ∝ t₀ and burnout height ∝ t₀², so both the burnout height and the extra climb v²/(2g) grow as t₀²."),
           ("If the burnout speed were doubled", f"the coast would last twice as long ({sig(2 * t_up, 3)} s) and the extra climb would be four times bigger ({sig(4 * extra_rise, 4)} m), because the climb grows with v²."),
           ("With real air drag", "the rocket would slow faster than g on the way up, so it would peak lower and sooner than these drag-free numbers.")],
  measure=["The onboard altimeter's maximum reading (most hobby altimeters report the peak height directly).",
           "A stopwatch from launch until the rocket stops rising (many model rockets fire a parachute charge near this moment).",
           "Two people a known distance apart each measure the angle to the peak; triangulate the height."],
  note="This step is our extension; MIT's worked example ends with a(t). Drag-free numbers are an upper limit for a real rocket."),
]

exercise(
 "13-rocket-derivatives", 13, "Rocket: from height to acceleration", "1D kinematics (derivatives)",
 "1.7 Worked Example: Derivatives in Kinematics",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-1-kinematics/1-7-worked-example-derivatives-in-kinematics/",
 "A model rocket rises straight up from rest on its pad. While its fuel burns (from t = 0 to the burnout time t₀), its height is y(t) = ½(a₀ − g)t² − (a₀/30t₀⁴)t⁶, where a₀ is a positive constant larger than g. Find its acceleration as a function of time during the burn. We then go further: what the engine is doing, when the rocket is fastest, and how high it gets.",
 [("a₀", "push per kilogram at launch (a₀ > g)", f"{sig(a0)} m/s² (our example)"),
  ("t₀", "burn time", f"{sig(t0)} s (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"a(t) = (a_0-g) - \frac{a_0}{t_0^4}\,t^4 \quad (0\le t\le t_0),\qquad a(t_0) = -g",
 "MIT's video differentiates y(t) twice and gets the same acceleration, a = (a₀ − g) − a₀t⁴/t₀⁴, and notes it equals −g at burnout. Our a(t) and burnout check agree with theirs exactly. The numbers, the engine-push reading and the coasting climb are our own extension, each checked in the build by a separate numerical route.",
 course="8.01", verified="official",
)
