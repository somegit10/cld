import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# Example numbers (ours: MIT's solution is symbolic)
m, R, g = 3.0, 0.30, 9.8                 # kg, m, m/s^2
phi_deg, h = 20.0, 1.5                   # slope angle (degrees), height dropped (m)
phi = math.radians(phi_deg)
I = 0.5 * m * R ** 2                     # solid uniform disk about its centre

def roll(k, ang=phi):
    """k = I/(m R^2) is the shape factor. Returns (acceleration, friction force per kg of wheel)."""
    a_ = g * math.sin(ang) / (1 + k)
    return a_, k * a_                    # friction / m = k * a

k_disk, k_hoop, k_sphere = 0.5, 1.0, 0.4
a = m * g * math.sin(phi) / (m + I / R ** 2)
alpha = a / R
f = I * m * g * math.sin(phi) / (m * R ** 2 + I)
N = m * g * math.cos(phi)
L = h / math.sin(phi)                    # distance along the slope
v = math.sqrt(2 * m * g * h / (m + I / R ** 2))
w_end = v / R
mu_min = f / N
Fpar, Fperp = m * g * math.sin(phi), m * g * math.cos(phi)

# Check 1: original equations hold
check(Fpar - f, m * a, "along slope: mg sin(phi) - f = m a")
check(f * R, I * alpha, "torque about centre: f R = I alpha")
check(a, R * alpha, "no slip: a = R alpha")
# Check 2: MIT's disk special case and closed forms
check(a, (2 / 3) * g * math.sin(phi), "disk: a = (2/3) g sin(phi)")
check(f, m * g * math.sin(phi) / 3, "disk: f = (1/3) m g sin(phi)")
check(mu_min, math.tan(phi) / 3, "disk: minimum mu_s = tan(phi)/3")
# Check 3: torque about the contact point (a different pivot gives the same a)
check(Fpar * R, (I + m * R ** 2) * alpha, "torque about contact point: mg sin(phi) R = (I + mR^2) alpha")
# Check 4: energy conservation vs kinematics
check(m * g * h, 0.5 * m * v ** 2 + 0.5 * I * w_end ** 2, "energy: mgh = KE_trans + KE_rot")
check(v ** 2, 2 * a * L, "v^2 = 2 a L with L = h/sin(phi)")
# Check 5: independent simulation. Friction is modelled as a very stiff 'drag' on any slipping
# of the contact point (f = c * slip speed); no-slip is NOT assumed, it has to emerge.
def simulate(c=1e4, dt=1e-5):
    x = vv = w = 0.0; fs = 0.0
    while x < L:
        slip = vv - R * w                 # contact-point speed relative to the ground
        fs = c * slip                     # friction opposes slipping (points uphill when slip > 0)
        vv += (Fpar - fs) / m * dt
        w += fs * R / I * dt
        x += vv * dt
    return vv, w, fs
sv, sw, sf = simulate()
check(sv, v, "simulated speed at bottom vs energy", rel=1e-3)
check(sw * R, v, "simulated spin matches rolling at bottom", rel=1e-3)
check(sf, f, "simulated friction force vs formula", rel=1e-3)

# What-if numbers
a_hoop, _ = roll(k_hoop); a_sph, _ = roll(k_sphere); a_slide = g * math.sin(phi)
t_of = lambda acc: math.sqrt(2 * L / acc)
t_disk, t_hoop, t_sph, t_slide = t_of(a), t_of(a_hoop), t_of(a_sph), t_of(a_slide)
v_of = lambda k: math.sqrt(2 * g * h / (1 + k))
v_hoop, v_sph, v_slide = v_of(k_hoop), v_of(k_sphere), math.sqrt(2 * g * h)
check(v_of(k_disk), v, "shape-factor speed formula")
phi2 = math.radians(40.0)
a40 = (2 / 3) * g * math.sin(phi2); mu40 = math.tan(phi2) / 3
mu_ice = 0.05; phi_ice = math.degrees(math.atan(3 * mu_ice))
f_hoop = m * a_hoop                       # k = 1: f = m a
f_sph = 0.4 * m * a_sph
KE_tr = 0.5 * m * v ** 2; KE_rot = 0.5 * I * w_end ** 2
m2 = 2 * m
f_m2 = m2 * g * math.sin(phi) / 3
phi_deg_small = 10.0
a10 = (2 / 3) * g * math.sin(math.radians(phi_deg_small))
check(mu40, (2 / 3 * m * g * math.sin(phi2) / 2) / (m * g * math.cos(phi2)), "40 degree mu_min")

# A raw accelerometer on the (non-rotating) axle reads (forces other than gravity)/m: along the slope -f/m, not a.
acc_raw = -f / m
check(acc_raw, a - g * math.sin(phi), "raw accelerometer along slope = a - g sin(phi)")
steps = [
 step("Tilt the axis to lie along the slope",
  f"The wheel moves along the slope, so we point our [[x-axis down the slope|law]] and the other axis straight out of the surface. Then the motion has only one direction to worry about. We also call the wheel's spin [[positive|law]] when it turns the way a wheel rolling downhill turns. The slope is tilted [[φ = {sig(phi_deg)}°|given]].",
  r"x: \text{down the slope},\quad y: \perp \text{slope},\quad \given{\varphi = " + sig(phi_deg) + r"^\circ}",
  what_if=[("If we used ordinary horizontal/vertical axes", "the acceleration would have two components (sideways and down) and so would the normal force; we would need twice as many equations to get the same answer."),
           ("If downhill were negative", f"we would find a = {sig(-a)} m/s², and the uphill friction would now count as +{sig(f)} N instead of −{sig(f)} N in the force sum. Same motion, flipped signs.")],
  measure=["Use a phone's inclinometer app laid on the plank to read φ.",
           "Measure the plank's rise and its length along the surface: sin φ = rise ÷ length.",
           "Use a protractor with a plumb line (string with a weight) against the slope."],
  note=f"Assumptions: the wheel is a solid uniform disk ({sig(m)} kg, radius {sig(R)} m, our example), it rolls without slipping, and we ignore air drag and rolling resistance."),

 step("Name every force and split gravity into two pieces",
  f"Three things touch or pull on the wheel: [[gravity mg = {sig(m * g)} N|given]] straight down, the [[normal force N|unknown]] from the slope (perpendicular to it), and [[static friction f|unknown]] at the contact point (along the slope). Gravity is tilted relative to our axes, so we split it: [[mg sin φ = {sig(Fpar)} N|law]] pulls down the slope and mg cos φ = {sig(Fperp)} N presses into it. Nothing moves perpendicular to the slope, so [[N = mg cos φ = {sig(N)} N]].",
  r"F_\parallel = m g\sin\varphi = " + sig(Fpar) + r"\ \text{N},\qquad \unknown{N} = m g\cos\varphi = " + sig(N) + r"\ \text{N}",
  what_if=[(f"If the slope were {sig(phi_deg_small)}°", f"the downhill pull would drop to {sig(m * g * math.sin(math.radians(phi_deg_small)))} N and the normal force rise to {sig(m * g * math.cos(math.radians(phi_deg_small)))} N."),
           ("If we mixed up sin and cos", "at φ = 0 (flat ground) we would get a downhill pull of the full weight, which is obviously wrong. Checking φ = 0 (flat) and φ = 90° (a wall) catches this every time.")],
  measure=["Hang the wheel from a spring scale to get mg.",
           "Put a bathroom scale on the slope under the wheel (scale surface parallel to the slope): it reads N = mg cos φ.",
           "Hold the wheel still with a spring scale tied to its axle, pulling parallel to the slope: it reads mg sin φ. (The wheel can turn freely on its axle, so friction has to be zero here, or it would start spinning.)"]),

 step("Newton's second law along the slope",
  f"Along the slope, mg sin φ pulls downhill (+) and friction f acts at the contact point. We [[guess f points uphill|warn]] (−); if the guess is wrong the answer will come out negative. Net force = mass × acceleration: [[mg sin φ − f = ma|law]]. This one equation has two unknowns (a and f), so we need another rule.",
  r"\law{m g\sin\varphi - \unknown{f} = m\,\unknown{a}} \qquad " + sig(Fpar) + r" - f = " + sig(m) + r"\,a",
  what_if=[("If the slope were perfectly frictionless (f = 0)", f"a = g sin φ = {sig(a_slide)} m/s²: the wheel slides down like a block, faster than rolling, but it never starts spinning, because nothing can twist it."),
           (f"If the mass were doubled to {sig(m2)} kg", f"both mg sin φ and the needed friction double (friction becomes {sig(f_m2)} N), and a stays {sig(a)} m/s². Mass cancels.")],
  measure=["Video the wheel against a tape measure and fit distance = ½at² to find a.",
           f"Phone on a non-rotating frame hung from the axle (like a cart's chassis), in a 'linear acceleration' (gravity-removed) mode, reads a. A raw accelerometer cannot feel gravity: along the slope it reads a − g sin φ = {sig(acc_raw, 3)} m/s², so add g sin φ back.",
           "Time it over a measured length with two photogates."]),

 step("Torque about the centre: only friction can spin the wheel",
  f"Now look at rotation about the wheel's centre. Gravity acts [[at the centre|warn]], so it has no lever arm and no torque. The normal force points straight through the centre: no torque. Only [[friction|law]], acting at the rim, a distance [[R = {sig(R)} m|given]] away, can twist the wheel. Uphill friction at the bottom turns the wheel the 'rolling downhill' way, so [[fR = I α|law]], with [[I = ½mR² = {sig(I)} kg·m²|given]] for a disk. That also confirms our guess: friction must point uphill to make the wheel spin up.",
  r"\law{\unknown{f}\,R = I\,\unknown{\alpha}},\qquad I = \tfrac12 m R^2 = " + sig(I) + r"\ \text{kg}\cdot\text{m}^2",
  what_if=[("If friction pointed downhill instead", "it would spin the wheel backwards while gravity drags it forwards, so the contact point would skid. That contradicts 'rolling without slipping', which is why uphill is right."),
           (f"If it were a hoop (I = mR² = {sig(m * R ** 2)} kg·m²)", f"it needs more torque for the same α, so friction rises to {sig(f_hoop)} N and a drops to {sig(a_hoop)} m/s²."),
           (f"If it were a solid ball (I = ⅖mR² = {sig(0.4 * m * R ** 2)} kg·m²)", f"less torque is needed: friction {sig(f_sph)} N, a = {sig(a_sph)} m/s².")],
  measure=["Weigh the wheel and measure its radius, then I = ½mR² if it really is a uniform solid disk.",
           "Measure I directly: hang a mass from a string wrapped around the wheel on a fixed axle and time its fall.",
           "Hang the wheel from a point on its rim and time its small swings: the period depends on I."],
  note="Choosing the centre as pivot is what makes this step simple: two of the three forces drop out."),

 step("Rolling without slipping links spin and motion",
  f"The contact point is momentarily [[at rest on the ground|law]]; that is what 'no slipping' means. For that, every turn must carry the wheel forward exactly one circumference. So distance = R × angle, speed = Rω, and [[a = Rα|law]]. This third equation ties the two unknowns together.",
  r"\law{\unknown{a} = R\,\unknown{\alpha}} \;\Rightarrow\; \alpha = \frac{a}{R}",
  what_if=[(f"If R were {sig(2 * R)} m (same shape and mass)", f"the wheel turns half as fast for the same motion: α would be {sig(alpha / 2)} rad/s² instead of {sig(alpha)} rad/s², while a stays {sig(a)} m/s²."),
           ("If the wheel spun on ice and skidded", "a = Rα would be false. Then friction is kinetic, f = μₖN, and the spin and the motion have to be worked out separately.")],
  measure=["Paint a dot on the rim and count turns over the slope length: expect " + sig(L / (2 * math.pi * R)) + " turns over " + sig(L) + " m.",
           "Put a wet paint spot on the rim and roll the wheel along paper: the spots it prints should be one circumference (" + sig(2 * math.pi * R) + " m) apart.",
           "Compare the speed from a photogate with ω × R from a spoke counter."]),

 step("Solve for the acceleration and the friction",
  f"From the torque equation, f = Iα/R = (I/R²)a. Put that into Newton's law: mg sin φ = (m + I/R²)a. So [[a = mg sin φ / (m + I/R²) = {sig(a, 4)} m/s²|unknown]]. For a disk I/R² = ½m, so a = ⅔ g sin φ. Then [[f = (I/R²)a = {sig(f, 4)} N|unknown]], positive, so it really does point uphill.",
  r"\unknown{a} = \frac{m g\sin\varphi}{m + I/R^2} = \tfrac23 g\sin\varphi = " + sig(a, 4) + r"\ \text{m/s}^2,\quad \unknown{f} = \frac{I\,m g\sin\varphi}{mR^2+I} = " + sig(f, 4) + r"\ \text{N}",
  what_if=[(f"Steeper slope, 40°", f"a = {sig(a40)} m/s² (only {sig(a40 / a)} times more, because it goes with sin φ, not φ)."),
           ("Frictionless slope", f"a = g sin φ = {sig(a_slide)} m/s²: the sliding wheel's acceleration is {sig(100 * (a_slide / a - 1))}% larger than when rolling, because none of gravity's push goes into spin."),
           ("Same disk shape but any mass or radius", f"a is always {sig(a)} m/s² on this slope: m and R cancel, only the shape factor I/(mR²) = ½ matters.")],
  measure=[f"Time the roll over the full {sig(L)} m: expect {sig(t_disk)} s, then a = 2L ÷ t².",
           "Ultrasonic motion sensor at the top of the slope: slope of its v-t graph.",
           "Force plate under the slope surface: reads the friction force (along) as well as N (perpendicular)."],
  note="The answer for a only holds while friction can supply f (next step)."),

 step("Is there enough friction to roll without slipping?",
  f"Static friction can push only up to [[μₛN|law]], where μₛ depends on the two surfaces. We need f = {sig(f, 4)} N with N = {sig(N, 4)} N, so μₛ must be at least [[{sig(mu_min)}|unknown]] (for a disk, tan φ ÷ 3). Rubber on dry wood usually grips far better than that (μₛ of roughly 0.5 or more), so it is plenty, but measure it if in doubt. If μₛ were smaller, the wheel would [[skid|warn]] and our a = ⅔ g sin φ would be wrong.",
  r"\unknown{f} \le \mu_s N \;\Rightarrow\; \mu_s \ge \frac{f}{m g\cos\varphi} = \frac{\tan\varphi}{3} = " + sig(mu_min),
  what_if=[("Steeper slope, 40°", f"the minimum μₛ grows to {sig(mu40)}: steeper slopes need more grip, and above about 71.6° (tan φ = 3) even μₛ = 1 is not enough for a disk."),
           (f"Icy surface with μₛ = {sig(mu_ice)}", f"the disk can roll without slipping only on slopes gentler than {sig(phi_ice)}°; on our {sig(phi_deg)}° slope it would skid."),
           ("A hoop instead of a disk", f"needs μₛ ≥ tan φ ÷ 2 = {sig(math.tan(phi) / 2)}, more grip than the disk's {sig(mu_min)}.")],
  measure=["Tilt the plank with the wheel locked (taped) until it starts to slide: μₛ = tan(that angle).",
           "Pull the locked wheel along a flat plank with a spring scale: μₛ = biggest reading before it moves ÷ weight.",
           "Look for skid marks or a dot on the rim that smears: signs that rolling without slipping failed."]),

 step("Speed at the bottom: two ways that must agree",
  f"The wheel drops a height [[h = {sig(h)} m|given]], which is a slope length L = h ÷ sin φ = {sig(L, 4)} m. Way 1 (forces): v² = 2aL gives v = [[{sig(v, 4)} m/s|unknown]]. Way 2 (energy): height energy mgh = {sig(m * g * h, 4)} J becomes ½mv² + ½Iω². Static friction does [[no work|law]], because the contact point does not move. Solving gives the same v. The energy splits {sig(KE_tr, 4)} J into moving and {sig(KE_rot, 4)} J into spinning.",
  r"m g h = \tfrac12 m v^2 + \tfrac12 I \left(\tfrac{v}{R}\right)^2 \;\Rightarrow\; \unknown{v} = \sqrt{\frac{2 m g h}{m + I/R^2}} = " + sig(v, 4) + r"\ \text{m/s}",
  what_if=[("Frictionless slope", f"v = √(2gh) = {sig(v_slide, 4)} m/s, all energy into sliding, no spin."),
           ("Hoop instead of disk", f"v = {sig(v_hoop, 4)} m/s: half its energy goes into spinning."),
           (f"Double the drop to {sig(2 * h)} m", f"v grows by √2 to {sig(math.sqrt(2) * v, 4)} m/s.")],
  measure=["Photogate at the bottom: card width ÷ blocked time.",
           "Let the wheel roll off a table edge onto the floor and measure how far it lands: launch speed from projectile motion.",
           "Count spoke flashes with a phone's slow-motion video to get ω, then v = ωR."],
  note="Independent check in the build: a time-stepping simulation where friction is a stiff resistance to any slipping (no-slip not assumed) gives the same speed, spin and friction to within 0.1%."),

 step("The race: hoop vs disk vs ball",
  f"Every shape has a = g sin φ ÷ (1 + I/(mR²)). The smaller I/(mR²), the less energy goes into spin and the faster it rolls. Over our {sig(L, 4)} m slope: [[ball {sig(t_sph, 3)} s|hl]], disk {sig(t_disk, 3)} s, hoop {sig(t_hoop, 3)} s. A frictionless slider would take {sig(t_slide, 3)} s. [[Mass and size do not matter|law]], only shape.",
  r"a = \frac{g\sin\varphi}{1 + I/(mR^2)}:\quad \text{ball } " + sig(a_sph) + r",\ \text{disk } " + sig(a) + r",\ \text{hoop } " + sig(a_hoop) + r"\ \text{m/s}^2",
  what_if=[("A heavy steel disk vs a light plastic disk", "they arrive at exactly the same time (ignoring air drag and rolling resistance)."),
           ("A hollow ball (I = ⅔mR²)", f"a = {sig(g * math.sin(phi) / (1 + 2 / 3))} m/s²: slower than the solid ball and the disk, faster than the hoop."),
           ("A can of soup (liquid inside)", "a thin liquid barely spins with the can, so little energy goes into rotation; such a can often beats a solid disk (exact result depends on the liquid and the can).")],
  measure=["Release a ball, a disk and a ring together from the same line and film the finish.",
           "Time each separately with the same two photogates.",
           "Measure each object's I by a swing test and predict the order before racing."]),
]
# fix the 'hl' markup (the page only understands given/unknown/law/warn)
for s in steps:
    s["say"] = s["say"].replace("|hl]]", "]]")

exercise(
 "10-wheel-rolling-down-a-slope", 10, "A wheel rolling down a slope", "Rolling motion",
 "36.2 Worked Example: Wheel Rolling Without Slipping Down Inclined Plane (Torque Method)",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-12-rotations-and-translation-rolling/36-2-worked-example-wheel-rolling-without-slipping-down-inclined-plane-torque-method/",
 "A wheel with mass m, radius R and moment of inertia I about its centre rolls down a ramp tilted at angle φ, gripping the ramp so it never skids. Find its acceleration, the friction force the ramp supplies, and its speed after it has dropped a height h.",
 [("m", "wheel mass", f"{sig(m)} kg (our example)"),
  ("R", "wheel radius", f"{sig(R)} m (our example)"),
  ("I", "moment of inertia (uniform disk, ½mR²)", f"{sig(I)} kg·m² (our example)"),
  ("φ", "slope angle", f"{sig(phi_deg)}° (our example)"),
  ("h", "height dropped", f"{sig(h)} m (our example)"),
  ("g", "gravity", f"{sig(g)} m/s²")],
 steps,
 r"a = \frac{m g\sin\varphi}{m + I/R^2} = " + sig(a, 4) + r"\ \text{m/s}^2,\ f = " + sig(f, 4) + r"\ \text{N},\ v = " + sig(v, 4) + r"\ \text{m/s}",
 f"MIT's torque-method solution gives a = mg sin φ/(m + I/R²), f = I mg sin φ/(mR² + I) and v = √(2mgh/(m + I/R²)), and notes the energy method agrees; with our disk numbers these give {sig(a, 4)} m/s², {sig(f, 4)} N and {sig(v, 4)} m/s, confirmed in the build by energy, by torques about the contact point, and by a no-slip-not-assumed simulation.",
)
