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
# torque direction check (step 4 why-chain): slope axes x' down-slope, y' out of slope, z = x' cross y'.
# contact point relative to centre r = (0, -R); friction uphill F = (-f, 0); tau_z = r_x F_y - r_y F_x
tau_z = 0 * 0 - (-R) * (-f)
assert tau_z < 0, "uphill friction at the bottom gives a negative z torque"
# rolling down the slope (+x') with the contact point at rest needs omega_z < 0: v_contact = v + omega_z * R (x' comp)
check(v + (-v / R) * R + 1.0, 1.0, "omega_z = -v/R makes the contact point still: same sense as the friction torque")
check(KE_rot / KE_tr, 0.5, "disk: spin energy is half the moving energy")
check(f / (m * g * math.sin(phi)), 1 / 3, "disk: friction is one third of the downhill pull")

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
# Each 'because' line explains the line before it (the first explains the claim).
W = [
 # 1. axes
 [why("Why point the x-axis along the slope?",
      "Because the wheel's centre can only move parallel to the slope, so with x along the slope its acceleration has only an x part, and the other part is exactly zero.",
      "The centre can only move parallel to the slope because it always stays a distance R above the flat slope surface.",
      "With horizontal and vertical axes the acceleration would have two non-zero parts, tied together by the slope angle: more equations.",
      "We may pick whichever axes we like because axes are labels we choose.",
      "So we choose the ones that make the fewest equations; the physics comes out the same.",
      root="def-coordinates"),
  why("Why can't tilting the axes change how the wheel actually moves?",
      "Because the axes are only a way of describing the forces and the acceleration, which exist before we draw any axes.",
      "Turning the axes only changes how each arrow is split into parts, not the arrow itself.",
      "F = ma says two arrows are equal; if they are equal, their parts along any set of axes are equal, because both are split by the same rule.",
      "So tilted axes predict the same motion as horizontal and vertical ones; only the bookkeeping differs.",
      "Choosing axes is a labelling choice, like choosing where zero is.",
      root="def-coordinates"),
  why("Why call the 'rolling downhill' spin positive?",
      "Because then positive spin goes with positive (downhill) motion, and the no-slip link later reads a = +Rα, with no minus sign to forget.",
      "Spin needs a sign too, and which way counts as + is our choice.",
      "Pairing it with the downhill direction makes the two signs move together when the wheel rolls.",
      "Any choice works if used consistently.",
      "This one simply removes a minus sign we could forget.",
      root="def-coordinates")],
 # 2. forces
 [why(f"Why is the downhill part of gravity mg sin φ = {sig(Fpar)} N, and the pressing part mg cos φ?",
      "Because gravity makes angle φ with the slope's perpendicular, so in the right triangle of gravity and its two parts, the part along the perpendicular (next to φ) is mg cos φ and the part along the slope (opposite φ) is mg sin φ.",
      "Gravity makes angle φ with the perpendicular because tilting the slope by φ from horizontal also tilts its perpendicular by φ from vertical.",
      "'Next to φ' gives cos and 'opposite φ' gives sin because cos and sin are defined as (side next to the angle) ÷ (longest side) and (side opposite) ÷ (longest side).",
      f"Numbers: {sig(m * g)} × sin {sig(phi_deg)}° = {sig(Fpar)} N, and {sig(m * g)} × cos {sig(phi_deg)}° = {sig(Fperp)} N.",
      "Check the limits: flat ground (φ = 0) gives no downhill part, a vertical wall (φ = 90°) gives all of it.",
      root="math"),
  why(f"Why does the normal force equal mg cos φ = {sig(N)} N?",
      "Because perpendicular to the slope the forces must cancel, and only N (outward) and mg cos φ (inward) act in that direction.",
      "They must cancel because the wheel's acceleration perpendicular to the slope is zero.",
      "It is zero because the wheel neither sinks into the flat slope nor lifts off it.",
      "Friction lies along the slope, so it has no perpendicular part.",
      "Zero acceleration needs zero net force, by Newton's second law.",
      root="newton2"),
  why("Why does the slope push with two separate forces, N and f?",
      "Because the slope's single contact force is split into a part perpendicular to the surface (N) and a part along it (f), since each part obeys a different rule.",
      "The perpendicular part is whatever stops the wheel sinking in; the along part is whatever stops the contact point sliding, up to a limit (step 7).",
      "The perpendicular part comes from the surface atoms resisting being squeezed closer.",
      "The along part comes from the surfaces' atoms bonding and their tiny bumps catching on each other (the details are still studied).",
      "Both are electrical forces between atoms, together with the rule that electrons cannot be squeezed into the same state.",
      root="contact-em"),
  why(f"Why does gravity pull the wheel with mg = {sig(m * g)} N?",
      f"Because gravity's pull is m × g = {sig(m)} kg × {sig(g)} m/s² = {sig(m * g)} N.",
      "It is m × g because, falling freely near Earth, the wheel would speed up by g each second, and by Newton's second law the force giving mass m that acceleration is mg.",
      "This works for every mass because heavier objects are pulled harder in exact proportion to their mass.",
      "So everything near Earth falls with the same g.",
      f"g = {sig(g)} m/s² is a measured value.",
      root="gravity-g")],
 # 3. Newton along the slope
 [why("Why is the net force along the slope mg sin φ − f?",
      "Because Newton's second law adds all forces along the chosen axis, each with its sign: +mg sin φ for gravity's downhill part, −f for friction (guessed uphill), and nothing from N.",
      "Gravity's along-slope part points downhill, the positive direction, so it counts +mg sin φ.",
      "Friction is guessed to point uphill, so it counts −f.",
      "N is perpendicular to the slope, so it adds nothing along it.",
      "That sum equals mass × acceleration of the centre, ma.",
      root="newton2"),
  why("Why is it safe to guess friction's direction?",
      "Because if the guess is wrong, f simply comes out negative, meaning 'opposite to the guessed direction'.",
      "It comes out with the right sign because we write friction as an unknown signed number, and all the equations are linear in f.",
      "A linear equation has exactly one solution, and it comes with its own sign.",
      "This works for static friction because its value is not fixed by a rule that depends on direction; it is whatever the equations need (up to μₛN).",
      "Negative would mean downhill.",
      root="math"),
  why("Why does doubling the mass leave the acceleration unchanged?",
      "Because every force on the wheel doubles while the mass to be accelerated also doubles, and twice the force on twice the mass gives the same acceleration.",
      "The downhill pull mg sin φ doubles because it is proportional to m.",
      "The friction needed, (I/R²)a, doubles too, because for the same shape I = ½mR² doubles.",
      "Same acceleration from twice the force on twice the mass because a = F/m.",
      "Underneath, gravity pulls on mass in exact proportion to the mass that resists acceleration, a measured fact.",
      root="gravity-g")],
 # 4. torque about the centre
 [why("Why do gravity and the normal force make no torque about the centre?",
      "Because both forces' lines pass through the centre, so their lever arms about it are zero.",
      "Gravity's line passes through the centre because its total acts as if at the centre of mass, which for a uniform disk is the centre, by symmetry.",
      "N's line passes through the centre because N acts at the contact point perpendicular to the slope, which is along the radius to the centre.",
      "Torque about the centre is force × the perpendicular distance from the centre to the force's line.",
      "So a lever arm of zero means zero torque.",
      root="def-torque-inertia"),
  why("Why does uphill friction at the bottom spin the wheel the 'rolling downhill' way?",
      "Because a backward (uphill) push at the bottom of a wheel turns it so that its bottom moves back and its top moves forward, which is exactly how a wheel rolling downhill turns.",
      "Picture the slope going down to the right: friction at the bottom points left, uphill.",
      "A leftward push at the bottom edge moves the bottom left and, the wheel being rigid, the top right: that is clockwise.",
      "A wheel rolling down to the right turns clockwise, so this is the 'rolling downhill' way.",
      "This had to be so: the wheel starts at rest and must spin up that way, which needs a torque in that sense, and friction is the only force with any torque about the centre.",
      root="newton2"),
  why(f"Why is I = ½mR² = {sig(I)} kg·m² for a uniform disk?",
      "Because adding up mass × distance² over thin rings gives (2m/R²) × (sum of r³·dr from 0 to R) = (2m/R²)(R⁴/4) = ½mR².",
      "A thin ring at radius r, width dr, has mass (2m/R²) r·dr (its area 2πr·dr times the mass per area m/(πR²)), and all of it is at distance r, so it adds (2m/R²) r³·dr.",
      "We add mass × distance² because that is the definition of I.",
      "The sum of r³·dr from 0 to R is R⁴/4, by integration.",
      f"Numbers: ½ × {sig(m)} × {sig(R)}² = {sig(I)} kg·m².",
      root="math-calculus"),
  why("Why is fR = Iα, even though the centre itself is accelerating?",
      "Because τ = Iα still holds about the centre of mass when that centre accelerates, and about the centre the only torque is friction's, f × R.",
      "Friction's torque is f × R because friction acts along the surface, tangent to the wheel at the contact point, and a tangent is perpendicular to the radius, so the lever arm is R.",
      "τ = Iα survives the centre's acceleration because, measured from the accelerating centre, each piece of the wheel behaves as if an extra force, −(its mass) × (the centre's acceleration), acted on it.",
      "Those extra forces are proportional to each piece's mass and all point the same way, just like a uniform gravity field, so their total torque about the centre of mass is zero, for the same reason gravity's is.",
      "This cancellation works about the centre of mass (or a fixed point), not about an arbitrary accelerating point; the centre of a uniform disk is its centre of mass, so we may use it.",
      "τ = Iα itself is Newton's second law applied to every piece and added up.",
      root="newton2")],
 # 5. rolling without slipping
 [why("Why is the contact point momentarily at rest?",
      "Because 'rolling without slipping' means the touching rim point does not slide over the ground, and the ground is still, so the touching point must be still too.",
      "That is possible while the wheel moves because the bottom point's velocity is the centre's v (downhill) plus its spin velocity ωR (uphill at the bottom), so v − ωR, which is zero when v = ωR.",
      "The spin carries the bottom point uphill because turning the 'rolling downhill' way moves the bottom backward.",
      "The spin speed of a rim point is ωR because an arc of angle θ on radius R has length Rθ.",
      "It is at rest only for an instant; the next instant a neighbouring rim point is the one touching.",
      "Real tyres flatten slightly at the contact, so 'one point at rest' is an idealisation of a small patch.",
      root="model"),
  why("Why does v = Rω give a = Rα?",
      "Because v = Rω holds at every instant, and two quantities equal at every instant change at the same rate.",
      "The rate of change of Rω is R times the rate of change of ω, because R is fixed for a rigid wheel.",
      "The rate of change of v is a; the rate of change of ω is α.",
      "So a = Rα.",
      "Equal functions have equal derivatives: a fact of calculus.",
      root="math-calculus"),
  why("Why does one full turn carry the wheel forward by one circumference?",
      "Because without slipping the rim is laid down along the ground like a tape measure being unrolled, so one turn lays down one rim length.",
      "It is laid down like that because every bit of the rim touches the ground once per turn, each next to the last, with no sliding.",
      f"The rim's length is the circumference 2πR = {sig(2 * math.pi * R)} m.",
      "So one turn moves the contact point, and the centre above it, forward by that length.",
      f"Over {sig(L)} m that is {sig(L / (2 * math.pi * R))} turns.",
      root="math")],
 # 6. solve
 [why("Why does f = (I/R²)a?",
      "Because the torque equation fR = Iα, with α = a/R from no-slip, becomes fR = I·a/R, and dividing by R gives f = Ia/R².",
      "The torque equation is fR = Iα (step 4).",
      "No slip says α = a/R (step 5).",
      "Substituting and dividing both sides by R keeps the equation true.",
      "So the friction needed grows with how hard the wheel is to spin (I) and how fast it speeds up (a).",
      root="math"),
  why(f"Why is a = ⅔ g sin φ = {sig(a, 4)} m/s² for a disk?",
      "Because putting f = (I/R²)a into mg sin φ − f = ma gives mg sin φ = (m + I/R²)a, and for a disk I/R² = ½m, so mg sin φ = (3/2)m·a and a = ⅔ g sin φ.",
      "For a disk, I/R² = ½mR²/R² = ½m.",
      "Dividing both sides by (3/2)m gives a = ⅔ g sin φ.",
      f"⅔ × {sig(g)} × sin {sig(phi_deg)}° = ⅔ × {sig(g * math.sin(phi), 4)} = {sig(a, 4)} m/s².",
      "m and R both cancelled, so every uniform disk does this on this slope.",
      root="math"),
  why("Why does the rolling wheel speed up more slowly than a frictionless slider?",
      "Because for each metre down the slope both get the same energy from gravity per kilogram, but the rolling wheel must put part of it into spinning, leaving less for moving, so its speed at every point is lower.",
      "It must put energy into spinning because its spin is tied to its speed (ω = v/R), so as it speeds up its spin speeds up too, and spin carries kinetic energy ½Iω².",
      "Lower speed at every point means a smaller acceleration, because with constant acceleration v² = 2aL.",
      "The slider puts all of it into moving because with no friction nothing twists it, so it never spins.",
      "No energy is lost in either case (static friction does no work, step 8); it is only shared between moving and spinning.",
      root="energy-conservation"),
  why(f"Why does f = {sig(f, 4)} N come out positive, confirming that it points uphill?",
      f"Because f = (I/R²)a is a product of positive numbers: I > 0, R² > 0 and a = {sig(a, 4)} m/s² > 0 (downhill).",
      "I is positive because it is a sum of (mass × distance²); masses are positive and squares are never negative.",
      "R² is positive because it is a square of a non-zero length.",
      "A product of positive numbers is positive, so f points the way we guessed, uphill.",
      "I being a sum of mass × distance² is its definition.",
      root="def-torque-inertia")],
 # 7. enough friction?
 [why("Why can static friction push at most μₛN?",
      "Because experiments find that the grip between dry surfaces breaks loose at a force roughly proportional to how hard they are pressed together, N; the factor is called μₛ.",
      "Below that limit static friction adjusts itself to whatever is needed to stop sliding.",
      "There is a limit because the grip between surfaces (bonds and interlocking bumps at the contact points) can only hold so much before they break loose.",
      "The factor μₛ depends on the two materials and must be measured.",
      "This proportional rule is an approximate model for dry surfaces, not a fundamental law.",
      root="friction-model"),
  why(f"Why must μₛ be at least tan φ ÷ 3 = {sig(mu_min)}?",
      "Because friction can supply at most μₛN, rolling needs f = ⅓ mg sin φ, and so μₛ ≥ f/N = (⅓ mg sin φ)/(mg cos φ) = ⅓ tan φ.",
      f"Rolling needs f = (I/R²)a = ½m × ⅔ g sin φ = ⅓ mg sin φ = {sig(f, 4)} N (step 6).",
      f"The normal force is N = mg cos φ = {sig(N, 4)} N (step 2).",
      "In f/N the m and g cancel, and sin φ ÷ cos φ = tan φ.",
      f"⅓ × tan {sig(phi_deg)}° = {sig(mu_min)}.",
      root="math"),
  why("Why would the wheel skid if μₛ were too small?",
      "Because then friction could not reach the value f that rolling needs, and with less friction the centre speeds up faster than Rα while the spin speeds up slower, so v outgrows Rω and the contact point slides.",
      "Less friction means less torque, so the spin speeds up more slowly than a/R.",
      "Less friction also means less backward force, so the centre speeds up faster than ⅔ g sin φ.",
      "Then v − ωR is no longer zero, which means the contact point moves over the ground: it slides.",
      "Sliding surfaces feel kinetic friction μₖN instead, a different, also empirical, rule.",
      root="friction-model")],
 # 8. speed at the bottom
 [why(f"Why is the slope length h ÷ sin φ = {sig(L, 4)} m?",
      "Because sin φ = h/L in the right triangle formed by the slope, the height and the floor, so L = h ÷ sin φ.",
      "sin φ = h/L because the slope is the longest side (hypotenuse), h is the side opposite φ, and sin φ is defined as opposite ÷ hypotenuse.",
      "Rearranging (multiply both sides by L, divide by sin φ) gives L = h ÷ sin φ.",
      f"{sig(h)} ÷ sin {sig(phi_deg)}° = {sig(h)} ÷ {sig(math.sin(phi), 4)} = {sig(L, 4)} m.",
      "Doing the same to both sides keeps an equation true.",
      root="math"),
  why("Why does static friction do no work here?",
      "Because the point where friction acts is at rest at each instant, so while the force acts that point moves no distance, and the work a force does on a body is force × distance moved by the point it acts on.",
      "That point is at rest because the wheel rolls without slipping (step 5); the next instant a new rim point touches, and it too is at rest.",
      "It is the point of application that counts because a force hands energy to a body through the material it pushes on, at a rate force × that material's velocity.",
      "Adding up zero over every instant gives zero, so in this model friction turns no energy into heat.",
      "It still matters: it takes energy out of the moving (its work on the centre's motion is −f × L) and puts the same amount into spinning (its torque's work is +f × R × angle = +f × L).",
      root="def-work-energy"),
  why(f"Why does the height energy mgh = {sig(m * g * h, 4)} J become ½mv² + ½Iω²?",
      f"Because gravity does work mgh = {sig(m)} × {sig(g)} × {sig(h)} = {sig(m * g * h, 4)} J as the wheel drops h, and no other force adds or removes energy, so it all becomes kinetic energy, which for a rolling wheel is ½mv² + ½Iω².",
      "No other force adds or removes energy because the normal force is perpendicular to the motion, static friction does no work (previous chain), and we ignore air drag and rolling resistance.",
      "A rolling wheel's kinetic energy splits into ½mv² for its centre moving and ½Iω² for spinning about the centre, because, measured from the centre of mass, the cross terms between the two motions add up to zero.",
      "They add to zero because, relative to the centre of mass, the pieces' total momentum is zero (that is what being the centre of mass means); for a spinning disk, mass on opposite sides moves in opposite directions.",
      "With nothing lost, energy conservation says the work by gravity equals the kinetic energy gained.",
      root="energy-conservation"),
  why(f"Why does a disk keep twice as much energy in moving ({sig(KE_tr, 4)} J) as in spinning ({sig(KE_rot, 4)} J)?",
      "Because for a rolling disk the spinning energy is ¼mv², half of the moving energy ½mv².",
      "½Iω² = ½ × ½mR² × v²/R² = ¼mv², using I = ½mR² and ω = v/R.",
      "ω = v/R because the disk rolls without slipping (step 5).",
      "I = ½mR² for a uniform disk (step 4).",
      f"So the {sig(m * g * h, 4)} J splits 2 : 1, i.e. ⅔ moving and ⅓ spinning.",
      root="math")],
 # 9. the race
 [why("Why does every shape obey a = g sin φ ÷ (1 + I/(mR²))?",
      "Because a = mg sin φ ÷ (m + I/R²) from step 6 holds for any wheel rolling without slipping, and dividing top and bottom by m gives g sin φ ÷ (1 + I/(mR²)).",
      "Step 6 never used the disk's shape until the last line, so the formula holds for any wheel rolling without slipping.",
      "Dividing top and bottom by the same number does not change a fraction.",
      "The number k = I/(mR²) has no units: it only describes how the mass is spread out.",
      f"So a = g sin φ ÷ (1 + k), with k = {sig(k_sphere)} (ball), {sig(k_disk)} (disk), {sig(k_hoop)} (hoop).",
      root="math"),
  why("Why do mass and size not matter, only shape?",
      "Because a depends only on g, φ and k = I/(mR²), and k stays the same whatever the mass or size of a given shape.",
      "k stays the same because I grows exactly as m does when the mass changes, and exactly as R² does when the size changes.",
      "I grows like m because making the object heavier (same shape) multiplies every piece's mass by the same factor.",
      "I grows like R² because making it bigger (same shape) multiplies every distance by the same factor, so every distance² by its square.",
      "Both follow from I being the sum of (mass of each piece × its distance²).",
      root="def-torque-inertia"),
  why("Why does the ball win and the hoop lose?",
      "Because the smaller k is, the bigger the speed at every height, v² = 2gh ÷ (1 + k), and the ball has the smallest k, the hoop the largest.",
      "v² = 2gh ÷ (1 + k) because the total kinetic energy, ½mv² + ½Iω² = ½mv²(1 + k) (using ω = v/R and I = kmR²), must equal the height energy lost, mgh.",
      f"The ball has the smallest k because much of its mass is near the centre (k = {sig(k_sphere)}), while a hoop has all its mass at the rim (k = {sig(k_hoop)}); a disk is between (k = {sig(k_disk)}).",
      f"Faster at every height means a shorter time: ball {sig(t_sph, 3)} s, disk {sig(t_disk, 3)} s, hoop {sig(t_hoop, 3)} s.",
      "The kinetic energy equals the height energy lost because nothing removes energy (step 8).",
      root="energy-conservation")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)
steps = [
 step_w("Tilt the axis to lie along the slope",
  f"The wheel moves along the slope, so we point our [[x-axis down the slope|law]] and the other axis straight out of the surface. Then the motion has only one direction to worry about. We also call the wheel's spin [[positive|law]] when it turns the way a wheel rolling downhill turns. The slope is tilted [[φ = {sig(phi_deg)}°|given]].",
  r"x: \text{down the slope},\quad y: \perp \text{slope},\quad \given{\varphi = " + sig(phi_deg) + r"^\circ}",
  what_if=[("If we used ordinary horizontal/vertical axes", "the acceleration would have two components (sideways and down) and so would the normal force; we would need twice as many equations to get the same answer."),
           ("If downhill were negative", f"we would find a = {sig(-a)} m/s², and the uphill friction would now count as +{sig(f)} N instead of −{sig(f)} N in the force sum. Same motion, flipped signs.")],
  measure=["Use a phone's inclinometer app laid on the plank to read φ.",
           "Measure the plank's rise and its length along the surface: sin φ = rise ÷ length.",
           "Use a protractor with a plumb line (string with a weight) against the slope."],
  note=f"Assumptions: the wheel is a solid uniform disk ({sig(m)} kg, radius {sig(R)} m, our example), it rolls without slipping, and we ignore air drag and rolling resistance."),

 step_w("Name every force and split gravity into two pieces",
  f"Three things touch or pull on the wheel: [[gravity mg = {sig(m * g)} N|given]] straight down, the [[normal force N|unknown]] from the slope (perpendicular to it), and [[static friction f|unknown]] at the contact point (along the slope). Gravity is tilted relative to our axes, so we split it: [[mg sin φ = {sig(Fpar)} N|law]] pulls down the slope and mg cos φ = {sig(Fperp)} N presses into it. Nothing moves perpendicular to the slope, so [[N = mg cos φ = {sig(N)} N]].",
  r"F_\parallel = m g\sin\varphi = " + sig(Fpar) + r"\ \text{N},\qquad \unknown{N} = m g\cos\varphi = " + sig(N) + r"\ \text{N}",
  what_if=[(f"If the slope were {sig(phi_deg_small)}°", f"the downhill pull would drop to {sig(m * g * math.sin(math.radians(phi_deg_small)))} N and the normal force rise to {sig(m * g * math.cos(math.radians(phi_deg_small)))} N."),
           ("If we mixed up sin and cos", "at φ = 0 (flat ground) we would get a downhill pull of the full weight, which is obviously wrong. Checking φ = 0 (flat) and φ = 90° (a wall) catches this every time.")],
  measure=["Hang the wheel from a spring scale to get mg.",
           "Put a bathroom scale on the slope under the wheel (scale surface parallel to the slope): it reads N = mg cos φ.",
           "Hold the wheel still with a spring scale tied to its axle, pulling parallel to the slope: it reads mg sin φ. (The wheel can turn freely on its axle, so friction has to be zero here, or it would start spinning.)"]),

 step_w("Newton's second law along the slope",
  f"Along the slope, mg sin φ pulls downhill (+) and friction f acts at the contact point. We [[guess f points uphill|warn]] (−); if the guess is wrong the answer will come out negative. Net force = mass × acceleration: [[mg sin φ − f = ma|law]]. This one equation has two unknowns (a and f), so we need another rule.",
  r"\law{m g\sin\varphi - \unknown{f} = m\,\unknown{a}} \qquad " + sig(Fpar) + r" - f = " + sig(m) + r"\,a",
  what_if=[("If the slope were perfectly frictionless (f = 0)", f"a = g sin φ = {sig(a_slide)} m/s²: the wheel slides down like a block, faster than rolling, but it never starts spinning, because nothing can twist it."),
           (f"If the mass were doubled to {sig(m2)} kg", f"both mg sin φ and the needed friction double (friction becomes {sig(f_m2)} N), and a stays {sig(a)} m/s². Mass cancels.")],
  measure=["Video the wheel against a tape measure and fit distance = ½at² to find a.",
           f"Phone on a non-rotating frame hung from the axle (like a cart's chassis), in a 'linear acceleration' (gravity-removed) mode, reads a. A raw accelerometer cannot feel gravity: along the slope it reads a − g sin φ = {sig(acc_raw, 3)} m/s², so add g sin φ back.",
           "Time it over a measured length with two photogates."]),

 step_w("Torque about the centre: only friction can spin the wheel",
  f"Now look at rotation about the wheel's centre. Gravity acts [[at the centre|warn]], so it has no lever arm and no torque. The normal force points straight through the centre: no torque. Only [[friction|law]], acting at the rim, a distance [[R = {sig(R)} m|given]] away, can twist the wheel. Uphill friction at the bottom turns the wheel the 'rolling downhill' way, so [[fR = I α|law]], with [[I = ½mR² = {sig(I)} kg·m²|given]] for a disk. That also confirms our guess: friction must point uphill to make the wheel spin up.",
  r"\law{\unknown{f}\,R = I\,\unknown{\alpha}},\qquad I = \tfrac12 m R^2 = " + sig(I) + r"\ \text{kg}\cdot\text{m}^2",
  what_if=[("If friction pointed downhill instead", "it would spin the wheel backwards while gravity drags it forwards, so the contact point would skid. That contradicts 'rolling without slipping', which is why uphill is right."),
           (f"If it were a hoop (I = mR² = {sig(m * R ** 2)} kg·m²)", f"it needs more torque for the same α, so friction rises to {sig(f_hoop)} N and a drops to {sig(a_hoop)} m/s²."),
           (f"If it were a solid ball (I = ⅖mR² = {sig(0.4 * m * R ** 2)} kg·m²)", f"less torque is needed: friction {sig(f_sph)} N, a = {sig(a_sph)} m/s².")],
  measure=["Weigh the wheel and measure its radius, then I = ½mR² if it really is a uniform solid disk.",
           "Measure I directly: hang a mass from a string wrapped around the wheel on a fixed axle and time its fall.",
           "Hang the wheel from a point on its rim and time its small swings: the period depends on I."],
  note="Choosing the centre as pivot is what makes this step simple: two of the three forces drop out."),

 step_w("Rolling without slipping links spin and motion",
  f"The contact point is momentarily [[at rest on the ground|law]]; that is what 'no slipping' means. For that, every turn must carry the wheel forward exactly one circumference. So distance = R × angle, speed = Rω, and [[a = Rα|law]]. This third equation ties the two unknowns together.",
  r"\law{\unknown{a} = R\,\unknown{\alpha}} \;\Rightarrow\; \alpha = \frac{a}{R}",
  what_if=[(f"If R were {sig(2 * R)} m (same shape and mass)", f"the wheel turns half as fast for the same motion: α would be {sig(alpha / 2)} rad/s² instead of {sig(alpha)} rad/s², while a stays {sig(a)} m/s²."),
           ("If the wheel spun on ice and skidded", "a = Rα would be false. Then friction is kinetic, f = μₖN, and the spin and the motion have to be worked out separately.")],
  measure=["Paint a dot on the rim and count turns over the slope length: expect " + sig(L / (2 * math.pi * R)) + " turns over " + sig(L) + " m.",
           "Put a wet paint spot on the rim and roll the wheel along paper: the spots it prints should be one circumference (" + sig(2 * math.pi * R) + " m) apart.",
           "Compare the speed from a photogate with ω × R from a spoke counter."]),

 step_w("Solve for the acceleration and the friction",
  f"From the torque equation, f = Iα/R = (I/R²)a. Put that into Newton's law: mg sin φ = (m + I/R²)a. So [[a = mg sin φ / (m + I/R²) = {sig(a, 4)} m/s²|unknown]]. For a disk I/R² = ½m, so a = ⅔ g sin φ. Then [[f = (I/R²)a = {sig(f, 4)} N|unknown]], positive, so it really does point uphill.",
  r"\unknown{a} = \frac{m g\sin\varphi}{m + I/R^2} = \tfrac23 g\sin\varphi = " + sig(a, 4) + r"\ \text{m/s}^2,\quad \unknown{f} = \frac{I\,m g\sin\varphi}{mR^2+I} = " + sig(f, 4) + r"\ \text{N}",
  what_if=[(f"Steeper slope, 40°", f"a = {sig(a40)} m/s² (only {sig(a40 / a)} times more, because it goes with sin φ, not φ)."),
           ("Frictionless slope", f"a = g sin φ = {sig(a_slide)} m/s²: the sliding wheel's acceleration is {sig(100 * (a_slide / a - 1))}% larger than when rolling, because none of gravity's push goes into spin."),
           ("Same disk shape but any mass or radius", f"a is always {sig(a)} m/s² on this slope: m and R cancel, only the shape factor I/(mR²) = ½ matters.")],
  measure=[f"Time the roll over the full {sig(L)} m: expect {sig(t_disk)} s, then a = 2L ÷ t².",
           "Ultrasonic motion sensor at the top of the slope: slope of its v-t graph.",
           "Force plate under the slope surface: reads the friction force (along) as well as N (perpendicular)."],
  note="The answer for a only holds while friction can supply f (next step)."),

 step_w("Is there enough friction to roll without slipping?",
  f"Static friction can push only up to [[μₛN|law]], where μₛ depends on the two surfaces. We need f = {sig(f, 4)} N with N = {sig(N, 4)} N, so μₛ must be at least [[{sig(mu_min)}|unknown]] (for a disk, tan φ ÷ 3). Rubber on dry wood usually grips far better than that (μₛ of roughly 0.5 or more), so it is plenty, but measure it if in doubt. If μₛ were smaller, the wheel would [[skid|warn]] and our a = ⅔ g sin φ would be wrong.",
  r"\unknown{f} \le \mu_s N \;\Rightarrow\; \mu_s \ge \frac{f}{m g\cos\varphi} = \frac{\tan\varphi}{3} = " + sig(mu_min),
  what_if=[("Steeper slope, 40°", f"the minimum μₛ grows to {sig(mu40)}: steeper slopes need more grip, and above about {math.degrees(math.atan(3)):.1f}° (tan φ = 3) even μₛ = 1 is not enough for a disk."),
           (f"Icy surface with μₛ = {sig(mu_ice)}", f"the disk can roll without slipping only on slopes gentler than {sig(phi_ice)}°; on our {sig(phi_deg)}° slope it would skid."),
           ("A hoop instead of a disk", f"needs μₛ ≥ tan φ ÷ 2 = {sig(math.tan(phi) / 2)}, more grip than the disk's {sig(mu_min)}.")],
  measure=["Tilt the plank with the wheel locked (taped) until it starts to slide: μₛ = tan(that angle).",
           "Pull the locked wheel along a flat plank with a spring scale: μₛ = biggest reading before it moves ÷ weight.",
           "Look for skid marks or a dot on the rim that smears: signs that rolling without slipping failed."]),

 step_w("Speed at the bottom: two ways that must agree",
  f"The wheel drops a height [[h = {sig(h)} m|given]], which is a slope length L = h ÷ sin φ = {sig(L, 4)} m. Way 1 (forces): v² = 2aL gives v = [[{sig(v, 4)} m/s|unknown]]. Way 2 (energy): height energy mgh = {sig(m * g * h, 4)} J becomes ½mv² + ½Iω². Static friction does [[no work|law]], because the contact point does not move. Solving gives the same v. The energy splits {sig(KE_tr, 4)} J into moving and {sig(KE_rot, 4)} J into spinning.",
  r"m g h = \tfrac12 m v^2 + \tfrac12 I \left(\tfrac{v}{R}\right)^2 \;\Rightarrow\; \unknown{v} = \sqrt{\frac{2 m g h}{m + I/R^2}} = " + sig(v, 4) + r"\ \text{m/s}",
  what_if=[("Frictionless slope", f"v = √(2gh) = {sig(v_slide, 4)} m/s, all energy into sliding, no spin."),
           ("Hoop instead of disk", f"v = {sig(v_hoop, 4)} m/s: half its energy goes into spinning."),
           (f"Double the drop to {sig(2 * h)} m", f"v grows by √2 to {sig(math.sqrt(2) * v, 4)} m/s.")],
  measure=["Photogate at the bottom: card width ÷ blocked time.",
           "Let the wheel roll off a table edge onto the floor and measure how far it lands: launch speed from projectile motion.",
           "Count spoke flashes with a phone's slow-motion video to get ω, then v = ωR."],
  note="Independent check in the build: a time-stepping simulation where friction is a stiff resistance to any slipping (no-slip not assumed) gives the same speed, spin and friction to within 0.1%."),

 step_w("The race: hoop vs disk vs ball",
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
