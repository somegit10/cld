import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# Example numbers (ours, not MIT's: the original is symbolic)
deg, mu, g, m = 30.0, 0.2, 9.8, 2.0          # degrees, -, m/s^2, kg
th = math.radians(deg)
S, C = math.sin(th), math.cos(th)
W = m * g                                     # weight
W_along, W_perp = W * S, W * C                # gravity components
N = W_perp                                    # normal force
f = mu * N                                    # kinetic friction magnitude
a_down = g * (S - mu * C)                     # x-acceleration while sliding down (x positive down slope)
a_up = g * (S + mu * C)                       # x-acceleration while sliding up


def accel(theta, mu_k, gg=g):
    return gg * (math.sin(theta) - mu_k * math.cos(theta)), gg * (math.sin(theta) + mu_k * math.cos(theta))


# --- Independent check 1: add the force VECTORS in ordinary horizontal/vertical axes,
# then project the total onto the slope. No sin/cos decomposition of gravity is used.
def world_force_sum(m, theta, mu_k, moving_down):
    down_slope = (math.cos(theta), -math.sin(theta))     # unit vector pointing down the slope (to the right, downward)
    out_of_surface = (math.sin(theta), math.cos(theta))  # unit vector perpendicular to the surface, pointing away
    grav = (0.0, -m * g)
    # normal force: whatever cancels gravity's push into the surface (found by projection, not by mg cos)
    n_mag = -(grav[0] * out_of_surface[0] + grav[1] * out_of_surface[1])
    normal = (n_mag * out_of_surface[0], n_mag * out_of_surface[1])
    sgn = -1.0 if moving_down else 1.0                    # friction opposes the motion
    fric = (sgn * mu_k * n_mag * down_slope[0], sgn * mu_k * n_mag * down_slope[1])
    F = (grav[0] + normal[0] + fric[0], grav[1] + normal[1] + fric[1])
    along = F[0] * down_slope[0] + F[1] * down_slope[1]
    perp = F[0] * out_of_surface[0] + F[1] * out_of_surface[1]
    return along / m, perp / m, n_mag
ad_w, perp_d, n_w = world_force_sum(m, th, mu, True)
au_w, perp_u, _ = world_force_sum(m, th, mu, False)
check(ad_w, a_down, "down: vector sum in world axes vs formula")
check(au_w, a_up, "up: vector sum in world axes vs formula")
check(perp_d + 1.0, 1.0, "no acceleration into/out of the surface")
check(n_w, N, "normal force mg cos(theta)")

# --- Independent check 2: work-energy. Slide down a distance D from rest.
D = 1.0
v_kin = math.sqrt(2 * a_down * D)
v_energy = math.sqrt(2 * (m * g * D * S - f * D) / m)
check(v_kin, v_energy, "speed after 1 m down: kinematics vs energy")

# --- Independent check 3: step-by-step simulation of the trip up the slope, starting at u.
u = 2.0
def sim_up(u, n=200000):
    """Move up the slope (x decreasing) until the velocity reaches zero; acceleration from forces each step."""
    dt = 0.5 / n; x = 0.0; v = -u; t = 0.0
    while v < 0:
        fr = mu * m * g * C * (1 if v < 0 else -1)  # friction opposes velocity: v<0 (moving up) -> friction +x
        a = (m * g * S + fr) / m
        x += v * dt + 0.5 * a * dt * dt; v += a * dt; t += dt
    return -x, t
d_up_sim, t_up_sim = sim_up(u)
d_up = u ** 2 / (2 * a_up); t_up = u / a_up
check(d_up_sim, d_up, "distance up before stopping: simulation vs formula", rel=1e-4)
check(t_up_sim, t_up, "time up before stopping: simulation vs formula", rel=1e-4)
# energy route for the same trip: 1/2 m u^2 = (mg sin + friction) * d
check(0.5 * m * u ** 2, (W_along + f) * d_up, "trip up: energy balance")

# --- Mass cancels: redo the world-axis sum with double mass
check(world_force_sum(2 * m, th, mu, True)[0], a_down, "double mass, same acceleration")

# --- What-if numbers
tan_th = math.tan(th)
mu_big = 0.7
ad_big, au_big = accel(th, mu_big)
assert mu_big > tan_th and ad_big < 0
ad0, au0 = accel(0.0, mu)
ad90, au90 = accel(math.pi / 2, mu)
check(ad90, g, "vertical wall: free fall"); check(au90, g, "vertical wall up: free fall")
check(ad0, -mu * g, "flat: friction only")
ad45, au45 = accel(math.radians(45), mu)
ad_nofric = g * S
deg_crit = math.degrees(math.atan(mu))
check(accel(math.atan(mu), mu)[0] + 1.0, 1.0, "at tan(theta)=mu, sliding down has zero acceleration")
ad_mu0, au_mu0 = accel(th, 0.0)
# Straight-line plot for measuring at several angles: a_down / cos(theta) = g tan(theta) - mu_k g
for dd in (20, 30, 40, 50):
    tt = math.radians(dd)
    check(accel(tt, mu)[0] / math.cos(tt), g * math.tan(tt) - mu * g, f"linear form at {dd} deg")
# a_down is NOT linear in sin(theta) when mu_k > 0: equal steps in sin give unequal steps in a
s1, s2, s3 = 0.2, 0.5, 0.8
lin = lambda sv: g * (sv - mu * math.sqrt(1 - sv * sv))
assert abs((lin(s2) - lin(s1)) - (lin(s3) - lin(s2))) > 0.1
# Energy bookkeeping behind the 'climbs back less far' note: slide D down from rest, then climb with the same speed
v_bottom = math.sqrt(2 * a_down * D)
d_back = v_bottom ** 2 / (2 * a_up)
check(d_back, D * a_down / a_up, "climb-back distance ratio")
assert d_back < D

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
# (Named WHYS, not W, because W is the block's weight in this script.)
v_up_01 = -u + 0.1 * a_up                     # velocity 0.1 s after leaving the spring going up
WHYS = [
 [why("Why is the y-acceleration exactly zero?",
      "Acceleration is zero whenever velocity never changes, and velocity is zero whenever position never changes.",
      "The block's y, its distance out from the surface, never changes: it is always 0.",
      "That is because the block neither sinks into the ramp nor lifts off it.",
      "It does not lift off because nothing pulls it away from the surface: gravity's perpendicular part presses it in.",
      "It does not sink in because we treat the ramp as rigid; a real ramp flexes a tiny amount, which we neglect.",
      root="model"),
  why("Why may we tilt the axes at all?",
      "Axes are directions we choose for writing arrows as numbers; nature does not come with axes.",
      "Newton's second law relates arrows (force and acceleration), so it holds whatever directions we use to describe them.",
      "Any two perpendicular directions in the plane let us write every arrow as two parts.",
      "Tilting them only changes which parts we compute, not the arrows themselves.",
      "We pick the tilted pair because then the acceleration has only one non-zero part (along x), so one equation does the work of two.",
      "Choosing axes is a definition, not a physical act: it labels directions but adds no force and removes none, so it cannot change what the block does.",
      root="def-coordinates"),
  why("Why does pointing x up the slope flip every sign?",
      "A component is positive when its arrow points along +x.",
      "If +x is reversed, every arrow that pointed along the old +x now points along the new −x.",
      "So every x-component (of force, velocity and acceleration) changes sign.",
      "F = ma still holds, because both sides flip sign together.",
      f"So sliding down is written −{sig(a_down, 4)} m/s² instead of +{sig(a_down, 4)} m/s²: the same arrow with a different label.",
      root="def-coordinates")],
 [why("Why exactly these three forces?",
      "Because a force on the block needs a source: gravity, which acts from a distance, or something touching the block; and while it slides the only thing touching it is the ramp (the spring is not touching it yet, and our model leaves out air).",
      "The ramp's single push can be split into a part perpendicular to the surface (which we name the normal force) and a part along it (which we name friction), so the ramp counts as two forces.",
      "Apart from gravity, a force needs something touching because the block and ramp are (we assume) uncharged and non-magnetic, and then the electric forces between their atoms are strong only when the atoms almost touch.",
      "Those forces are short-ranged because each atom is electrically neutral overall: from far away its positive nucleus and negative electrons nearly cancel, and only when atoms come very close do their charges stop cancelling.",
      "Nuclear forces, the only other kind, act only across distances about the size of a nucleus, far too short to matter here.",
      root="contact-em"),
  why("Why is there no 'force of motion' pushing the block along?",
      "Every real force has a source that pushes or pulls.",
      "Nothing touching the block pushes it down the slope; only gravity's along-part does that, and gravity is already counted.",
      "A block that is already moving does not need a force to keep moving.",
      "Forces change velocity; they are not needed to keep it.",
      "That is Newton's first law: with zero net force, velocity stays the same.",
      root="newton1"),
  why(f"Why does the block weigh {sig(W)} N?",
      f"Weight = mass × g = {sig(m)} kg × {sig(g)} m/s² = {sig(W)} N.",
      "Weight is the force that makes a freely falling object accelerate at g.",
      "By F = ma, a force that gives mass m the acceleration g must be m × g.",
      "Every object near Earth falls with the same g, so weight is proportional to mass with the same factor for all.",
      "That g is the same for every mass is a measured fact.",
      root="gravity-g")],
 [why("Why is the angle between 'straight down' and 'into the surface' also θ?",
      "The surface is tilted θ from horizontal.",
      "'Into the surface' is perpendicular to the surface, and 'straight down' is perpendicular to horizontal.",
      "So the angle between the two perpendiculars equals the angle between the surface and the horizontal: θ.",
      "That is because turning a line by θ turns its perpendicular by the same θ: the right angle between them turns with it.",
      "The right angle turns with it because a rotation moves the whole picture rigidly, without stretching or bending, so it keeps every angle in the picture unchanged.",
      root="math"),
  why(f"Why mg sin θ along the slope ({sig(W_along)} N) and mg cos θ into it ({sig(W_perp, 4)} N)?",
      "The weight arrow is the long side of a right triangle whose short sides are its 'into' part and its 'along' part.",
      "The angle θ sits between the weight and the 'into' side (previous chain).",
      "So 'into' is the side next to θ, mg cos θ, and 'along' is the side opposite θ, mg sin θ.",
      "Next-to ÷ long side is cos and opposite ÷ long side is sin, by the definitions of cos and sin.",
      "Those ratios depend only on the angle, not on the size of the triangle, because triangles with the same angles are scaled copies of each other.",
      root="math"),
  why("Why may the two parts replace the weight?",
      "Placed tip to tail, the two parts make exactly the weight arrow.",
      "Forces combine by tip-to-tail arrow addition: two forces together act like their arrow sum.",
      "So two forces equal to the parts do exactly what the weight does.",
      "That forces add like arrows is checked by pulling one knot with three spring scales at angles: it stays still exactly when the three arrows, tip to tail, close into a triangle.",
      "No theory forces this on us; it is an experimental fact built into Newton's mechanics.",
      root="measurement")],
 [why(f"Why is N = mg cos θ = {sig(N, 4)} N?",
      "Because the y-forces add to zero, and they are just N (out of the surface, +) and gravity's into-part (−mg cos θ): N − mg cos θ = 0.",
      "Friction is not among them because it acts along the surface, so it has no y-part.",
      "The y-forces must add to zero because the y-acceleration is zero (step 1).",
      "Zero acceleration needs zero net force because F = ma with a = 0 gives F = 0.",
      "That holds for each axis separately because F = ma is an equation between arrows, so their y-parts must be equal too: F_y = m·a_y = 0.",
      root="newton2"),
  why("Why does the ramp push back with exactly that much, no more and no less?",
      "The ramp's surface squeezes very slightly where the block presses on it.",
      "Squeezed material pushes back, and pushes harder the more it is squeezed.",
      "If the push were smaller the block would sink further and squeeze more; if larger, the block would rise and squeeze less.",
      "So the squeeze settles where the push back exactly balances the block's press into the surface: mg cos θ here.",
      "Squeezed material pushes back because the electrons of neighbouring atoms repel each other and resist being crowded together.",
      root="contact-em"),
  why(f"Why is N smaller than the weight, {sig(W)} N?",
      f"N = mg cos θ and cos {sig(deg)}° = {sig(C, 4)}, less than 1.",
      "Physically, only gravity's into-part presses the block on the ramp; the along-part pulls it down the slope instead.",
      "N = mg only when the ramp is flat (θ = 0) and nothing else pushes up or down on the block.",
      "cos θ is less than 1 for any tilt between 0° and 90°, because in a right triangle the side next to the angle is shorter than the long side.",
      "The long side is the longest because, by Pythagoras, its square is the sum of the other two squares.",
      root="math")],
 [why(f"Why is the friction force μ_k·N = {sig(f, 4)} N?",
      f"Because μ_k is defined as the measured ratio friction ÷ N for this pair of sliding materials (here {sig(mu)}), so f = {sig(mu)} × {sig(N, 4)} = {sig(f, 4)} N.",
      "Using one fixed ratio works because measurements on dry sliding surfaces find friction roughly proportional to how hard they are pressed together, N.",
      "This proportionality is only rough: μ_k changes with speed, temperature, wear and dirt, so it must be measured for each pair of materials.",
      "A widely used explanation (the Bowden–Tabor picture) is that surfaces really touch only at tiny bumps, and the true contact area grows roughly in proportion to the pressing force, as the bumps squash.",
      "In that picture friction is roughly proportional to the true contact area, because the touching bumps cling and have to be sheared or ploughed apart; this is a model of the mechanism, not a complete theory of friction.",
      root="friction-model"),
  why("Why does kinetic friction point against the velocity?",
      "Kinetic friction resists the slipping of one surface over the other.",
      "The ramp is fixed, so the block's slipping direction is simply its velocity direction.",
      "Resisting the slip means pushing the block the opposite way.",
      "In the common picture, it resists slipping because the touching bumps of the two surfaces cling to each other and have to be dragged past each other, so they hold back whichever way the surface is dragged.",
      "They cling, and resist being dragged, through electric forces between the atoms of the two surfaces.",
      root="contact-em"),
  why("Why does friction switch sign between the two trips?",
      "Friction always points opposite to the velocity.",
      "Down the slope the velocity is +x, so friction is −x.",
      "Up the slope the velocity is −x, so friction is +x.",
      "Its size, μ_k N, is the same both ways, because N does not depend on the direction of sliding and the simple model takes μ_k to be the same too.",
      "Only the sign of the x-component changes, because x stays pointing down-slope while the friction arrow turns around.",
      root="def-coordinates"),
  why("Why does μ_k·N apply only while the block slides?",
      "μ_k·N describes surfaces that are already slipping past each other.",
      "A block at rest feels static friction instead, which can be any size from 0 up to a maximum, μ_s·N.",
      "Static friction is only as big as needed to stop slipping; in a common picture, the touching bumps deform slightly and push back just enough.",
      "Only when the needed force would exceed μ_s·N do the contacts give way and sliding begins.",
      "Once sliding, the friction is the kinetic value, which is usually equal to or somewhat smaller than the static maximum (measured, pair by pair).",
      root="friction-model")],
 [why("Why does N not appear in the x-equation?",
      "N points straight out of the surface, along y.",
      "N points straight out because we defined the 'normal force' as the perpendicular part of the ramp's push; the part along the surface we call friction.",
      "An arrow along y has zero part along x, because x and y are perpendicular.",
      "The part of an arrow along a direction at 90° to it is its length × cos 90°.",
      "cos 90° = 0: cos of an angle is the horizontal coordinate of the point at that angle on a circle of radius 1, and at 90° that point is straight up, at horizontal coordinate 0.",
      root="math"),
  why("Why does the mass cancel?",
      "Gravity's along-part, mg sin θ, contains m.",
      "Friction, μ_k N = μ_k mg cos θ, contains m because N does.",
      "The right side, m·a, contains m.",
      "So every term has a factor m, and dividing the whole equation by m removes it.",
      "Gravity's force contains the same m as m·a because weight is proportional to the mass that resists acceleration, with the same factor g for every object.",
      "That equality of the two kinds of mass is measured, not derived.",
      root="gravity-g"),
  why(f"Why is a = +{sig(a_down, 4)} m/s² a speeding-up?",
      f"sin {sig(deg)}° = {sig(S)} is bigger than μ_k cos {sig(deg)}° = {sig(mu * C, 4)}, so a is positive.",
      "That means gravity's pull along the slope beats friction's hold: sin θ > μ_k cos θ, i.e. tan θ > μ_k.",
      "Positive a points down the slope, the same way as the velocity.",
      "An acceleration along the velocity adds to it each second, so the speed grows.",
      "That follows from acceleration being defined as the change of velocity per second, with its direction.",
      root="def-acceleration"),
  why(f"Why is a exactly zero at tan θ = μ_k ({sig(deg_crit, 4)}°)?",
      f"Because a = g(sin θ − μ_k cos θ) is zero exactly when sin θ = μ_k cos θ, and dividing by cos θ turns that into tan θ = μ_k; for μ_k = {sig(mu)}, θ = arctan {sig(mu)} = {sig(deg_crit, 4)}°.",
      "sin θ = μ_k cos θ is the angle where gravity's along-pull exactly balances kinetic friction, so a block already sliding keeps a constant speed.",
      "sin θ ÷ cos θ is tan θ because (opposite ÷ long side) ÷ (adjacent ÷ long side) = opposite ÷ adjacent, which is the definition of tan.",
      "Dividing both sides by cos θ keeps the equation true because equal numbers divided by the same non-zero number stay equal.",
      "cos θ is not zero for any tilt below 90°, because the side next to the angle only shrinks to zero length when the angle reaches 90°.",
      root="math")],
 [why("Why do friction and gravity now add?",
      "On the way up, friction points down the slope, because it opposes the upward velocity.",
      "Gravity's along-part also points down the slope; it does not depend on which way the block moves.",
      "So both x-forces are positive and add: mg sin θ + μ_k mg cos θ.",
      "Two forces along the same line simply add because forces combine as arrows, tip to tail.",
      "That forces combine as arrows is an experimental fact (for example, three spring scales pulling on one knot).",
      root="measurement"),
  why("Why does a positive acceleration mean slowing down here?",
      "The velocity points −x (up the slope) and the acceleration +x (down the slope).",
      f"An acceleration opposite to the velocity takes away from it each second: leaving the spring at {sig(u)} m/s up the slope, after 0.1 s the velocity is −{sig(u)} + {sig(a_up, 4)} × 0.1 = {sig(v_up_01).replace('-', '−')} m/s.",
      "Speed is the size of the velocity, so the speed falls, until the velocity reaches zero (after that the formula for sliding up no longer applies).",
      "The sign of an acceleration tells its direction, not whether the object speeds up: speeding up happens when acceleration and velocity point the same way, slowing down when they point opposite ways.",
      "That is because acceleration is defined as the change of velocity per second, including its direction.",
      root="def-acceleration"),
  why("Why does it slow down faster going up than it sped up going down?",
      f"a_up = g(sin θ + μ_k cos θ) = {sig(a_up, 4)} m/s² and a_down = g(sin θ − μ_k cos θ) = {sig(a_down, 4)} m/s².",
      "They differ only in friction's sign.",
      "Going down, friction works against gravity; going up, it works with gravity.",
      "So going up the two forces add and the net force is bigger; going down they partly cancel.",
      "A bigger net force on the same mass gives a bigger acceleration, because a = F/m.",
      root="newton2"),
  why("Why does the block climb back less far than it slid down?",
      f"Because on the way up it passes each height with less speed than it had there on the way down, so it runs out of speed lower: sliding {sig(D)} m from rest and leaving the (ideal) spring with the speed it arrived with, it climbs only {sig(d_back, 3)} m back.",
      "It has less speed because friction removed kinetic energy on the way down and keeps removing it on the way up, while gravity's work over a return to the same height adds up to zero.",
      "Gravity's work adds up to zero because it depends only on the change of height (weight × drop): what it gives going down a height, it takes back coming up the same height.",
      "Friction removes kinetic energy because it always points against the motion, and a force against the motion does negative work: force × distance, counted as a loss.",
      "Negative work means lost kinetic energy because of the work-energy theorem: the total work done on an object equals its change of ½mv². (The lost energy is not destroyed; it becomes heat in the block and the ramp.)",
      root="def-work-energy")],
 [why(f"Why is the average of the two answers g sin θ = {sig(g * S, 4)} m/s²?",
      "Because adding a_up and a_down, the +μ_k g cos θ and −μ_k g cos θ cancel, leaving 2g sin θ; half of that is gravity's part alone.",
      "They cancel because friction has the same size on both trips and only flips direction.",
      "The size is the same because N = mg cos θ is the same both ways, and μ_k is taken to be the same whatever the direction and speed.",
      "N is the same both ways because the balance across the surface (step 4) involves only gravity's into-part and N, not the direction of sliding.",
      "μ_k being independent of direction and speed is part of the simple friction model, true only roughly.",
      root="friction-model"),
  why("Why does the flat-floor test catch a sign error?",
      f"On a flat floor gravity has no along-part, so only friction acts: a_down = {sig(ad0).replace('-', '−')} m/s² (block moving +x) and a_up = +{sig(au0)} m/s² (block moving −x).",
      "In both cases the acceleration is opposite to the velocity, so the block slows, as it must.",
      "It must slow because on a fixed, flat floor nothing supplies energy to speed it up: the floor does not move and gravity does no work sideways.",
      "A friction sign error would make the block speed up in one direction, creating kinetic energy from nothing.",
      "Energy cannot come from nothing, because it is conserved.",
      root="energy-conservation"),
  why("Why does a vertical wall give a = g both ways?",
      "At θ = 90°, cos θ = 0, so N = mg cos θ = 0.",
      "With N = 0, friction μ_k N = 0: a wall that is not pressed on does not rub.",
      "So the only force is gravity, mg, straight down, which is now along the 'slope'.",
      "a = mg/m = g, on both trips.",
      f"g = {sig(g)} m/s² is the free-fall acceleration that every object has near Earth's surface.",
      root="gravity-g")],
]
_W = iter(WHYS)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Tilt the axes to match the slope",
  f"The block can only move [[along the slope|law]], never into it or off it. So we tilt our axes: [[x along the slope, positive pointing DOWN the slope|given]], and y perpendicular to the surface, pointing away from it. Now all the motion is in x, and the y-acceleration is [[exactly zero]]. The slope angle is [[θ = {sig(deg)}°|given]].",
  r"\hat{x} = \text{down the slope}, \qquad \hat{y} = \perp \text{ to the surface}, \qquad a_y = 0",
  what_if=[("If we used ordinary horizontal and vertical axes instead",
            "the block's acceleration would have both a horizontal and a vertical part, and we'd need two equations to say 'it stays on the surface'. The answer is the same (our build checks it this way), just longer."),
           ("If we pointed x UP the slope",
            f"every x-acceleration would flip sign: sliding down would give −{sig(a_down, 4)} m/s² and sliding up −{sig(a_up, 4)} m/s². Same motion, different labels.")],
  measure=["Phone inclinometer app laid on the ramp gives θ.",
           "Measure the ramp's rise and its length along the surface: sin θ = rise ÷ length.",
           "Protractor held against the ramp and a plumb line."],
  note="Assumptions: the block is rigid and slides without tipping, the ramp is fixed, and friction is the simple μ_k·N model. We look only at moments when the block is NOT touching the spring."),

 step_w("List every force on the block",
  f"Only three things touch or pull on the block while it slides: [[gravity|law]] (weight mg = {sig(W)} N for our {sig(m)} kg block, straight down), the [[normal force N|unknown]] (the ramp pushing straight out of its surface), and [[kinetic friction|law]] (along the surface, always against the sliding). The spring at the bottom only pushes while the block is touching it, so it is not in our equations here.",
  r"\vec F_\text{net} = \underbrace{m\vec g}_{\text{gravity}} + \underbrace{\vec N}_{\text{normal}} + \underbrace{\vec f_k}_{\text{friction}}",
  what_if=[("If the block were touching the spring",
            "a fourth force (spring push up the slope, growing as it squeezes) would appear and the accelerations below would not apply."),
           ("If we added a 'force of motion' pointing down the slope",
            "we'd be inventing a force: nothing touches the block to provide it. A moving block keeps moving with no force needed; only the three real forces change its velocity."),
           (f"If the block were twice as heavy ({sig(2 * m)} kg)",
            f"its weight would be {sig(2 * W)} N; every force on it doubles (see step 6 for why that doesn't change the acceleration).")],
  measure=["Kitchen scale for the mass m, then weight = m × 9.8.",
           "Spring scale hung from the block reads its weight in newtons directly.",
           "A force sensor under the ramp at the block's position reads the normal force."]),

 step_w("Split gravity into 'along' and 'into' the slope",
  f"Gravity points straight down, but our axes are tilted by θ. The angle between straight-down and the 'into the surface' direction is also θ, so [[mg·cos θ|law]] pushes into the ramp and [[mg·sin θ|law]] pulls down the slope. For us: {sig(W)}·sin {sig(deg)}° = [[{sig(W_along)} N]] along, {sig(W)}·cos {sig(deg)}° = [[{sig(W_perp, 4)} N]] into.",
  r"F_{g,x} = +mg\sin\theta = " + sig(W_along) + r"\ \text{N}, \qquad F_{g,y} = -mg\cos\theta = -" + sig(W_perp, 4) + r"\ \text{N}",
  what_if=[("If the ramp were flat (θ = 0°)",
            f"sin 0 = 0, so none of the {sig(W)} N pulls along the surface; all of it pushes into the floor."),
           ("If the ramp were vertical (θ = 90°)",
            f"all {sig(W)} N pulls along the 'slope' and nothing pushes into it."),
           ("If we swapped sin and cos",
            f"at {sig(deg)}° we'd claim {sig(W_perp, 4)} N pulls down the slope instead of {sig(W_along)} N. Check with θ = 0: a flat floor must give zero pull along it, and only sin 0 = 0.")],
  measure=["Put the block on wheels (so friction is negligible) and hold it still on the ramp with a spring scale pulled parallel to the slope: it reads mg sin θ.",
           "Place a bathroom scale on the ramp and the block on it: it reads mg cos θ (as mass × 9.8).",
           "Compute from measured m and θ."]),

 step_w("No motion into the surface: find N",
  f"The block neither sinks into the ramp nor flies off it, so its [[y-acceleration is zero|law]]. Newton's second law in y: N − mg cos θ = m·0. Therefore [[N = mg cos θ = {sig(N, 4)} N|unknown]]. Note N is LESS than the weight {sig(W)} N, because part of gravity is busy pulling along the slope.",
  r"\sum F_y = \unknown{N} - mg\cos\theta = m\cdot 0 \;\Rightarrow\; \unknown{N} = mg\cos\theta = " + sig(N, 4) + r"\ \text{N}",
  what_if=[(f"If θ were 60° instead of {sig(deg)}°",
            f"N would drop to {sig(W * math.cos(math.radians(60)))} N: steeper ramps press less."),
           ("If you pressed down on the block with an extra 5 N, perpendicular to the ramp",
            f"N would become {sig(N + 5, 4)} N, and so friction would grow too (next step)."),
           ("If we assumed N = mg",
            f"we'd use {sig(W)} N instead of {sig(N, 4)} N, overestimating friction by {sig(100 * (1 / C - 1))}%. N equals mg only on a flat floor.")],
  measure=["Pressure-sensitive film or a force plate built into the ramp.",
           "Bathroom scale strapped to the ramp, with the block resting on it.",
           "Compute mg cos θ from measured mass and angle."]),

 step_w("Friction: size μ_k·N, direction against the sliding",
  f"Kinetic friction has size [[f = μ_k·N|law]] = {sig(mu)} × {sig(N, 4)} = [[{sig(f, 4)} N]], with [[μ_k = {sig(mu)}|given]]. Its direction is the tricky part: it always points [[against the velocity|warn]]. Sliding down (+x) → friction points up the slope (−x). Sliding up (−x) → friction points down the slope (+x). So friction [[switches sign|warn]] between the two trips.",
  r"\text{down: } f_x = -\mu_k mg\cos\theta, \qquad \text{up: } f_x = +\mu_k mg\cos\theta",
  what_if=[("If μ_k were 0 (ice)",
            "friction vanishes and both trips have the same acceleration, g sin θ = " + sig(ad_mu0) + " m/s²."),
           ("If μ_k were doubled to 0.4",
            f"friction would become {sig(2 * f, 4)} N."),
           ("If we kept friction pointing up the slope on the way up too",
            f"we'd get the downhill answer {sig(a_down)} m/s² for the uphill trip, and predict the block coasts {sig(u ** 2 / (2 * a_down))} m up from {sig(u)} m/s instead of the correct {sig(d_up)} m.")],
  measure=["Pull the block at constant speed on a flat surface with a spring scale: μ_k = scale reading ÷ weight.",
           "Tilt the ramp until the block, once nudged, slides at constant speed: then μ_k = tan θ.",
           "Measure the downhill acceleration (step 6) and solve for μ_k."],
  note="Kinetic friction applies only while sliding. A block at rest feels static friction instead, which can be anything up to μ_s·N."),

 step_w("Sliding down: Newton's second law along x",
  f"Add the x-forces: gravity's along-part (+mg sin θ) and friction (−μ_k mg cos θ). Set the sum equal to m·a. [[Every term has m|law]], so m cancels: a = g(sin θ − μ_k cos θ) = {sig(g)}·({sig(S)} − {sig(mu)}·{sig(C, 4)}) = [[{sig(a_down, 4)} m/s²|unknown]]. Positive: the block speeds up as it slides down.",
  r"m\,\unknown{a_\downarrow} = mg\sin\theta - \mu_k mg\cos\theta \;\Rightarrow\; \hl{a_\downarrow = g(\sin\theta - \mu_k\cos\theta)} = " + sig(a_down, 4) + r"\ \text{m/s}^2",
  what_if=[(f"If the block's mass were doubled to {sig(2 * m)} kg",
            f"gravity and friction both double, so a stays {sig(a_down, 4)} m/s²."),
           (f"If μ_k were {sig(mu_big)} (bigger than tan {sig(deg)}° = {sig(tan_th)})",
            f"a = {sig(ad_big)} m/s²: negative, so a block already sliding down would slow down and stop. A block at rest wouldn't start at all if static friction is at least as large."),
           ("If the ramp were 45°",
            f"a = {sig(ad45, 4)} m/s². At {sig(deg_crit, 4)}° (where tan θ = μ_k) it would be exactly 0: constant speed.")],
  measure=["Time the block over a measured length from rest: a = 2·length ÷ time².",
           "Phone accelerometer taped to the block.",
           f"Measure speed after 1 m with a light gate: expect √(2a·1 m) = {sig(v_kin)} m/s."],
  note=f"Energy check (done in the build): after sliding 1 m from rest, the work of gravity minus friction gives the same {sig(v_kin)} m/s."),

 step_w("Sliding up: same forces, friction flipped",
  f"After bouncing off the spring the block moves [[up the slope|given]]. Gravity's along-part is unchanged (+mg sin θ), but friction now also points down the slope (+μ_k mg cos θ). They [[add|law]]: a = g(sin θ + μ_k cos θ) = [[{sig(a_up, 4)} m/s²|unknown]]. Positive means 'down the slope' while the velocity is 'up the slope', so the block is [[slowing down|warn]], and faster than it sped up on the way down.",
  r"m\,\unknown{a_\uparrow} = mg\sin\theta + \mu_k mg\cos\theta \;\Rightarrow\; \hl{a_\uparrow = g(\sin\theta + \mu_k\cos\theta)} = " + sig(a_up, 4) + r"\ \text{m/s}^2",
  what_if=[(f"If the block left the spring going up at {sig(u)} m/s",
            f"it would stop after {sig(t_up)} s, having climbed {sig(d_up)} m along the slope."),
           (f"If μ_k were {sig(mu_big)}",
            f"a_up = {sig(au_big)} m/s²: it would stop in {sig(u / au_big)} s from {sig(u)} m/s."),
           ("If the ramp were vertical (θ = 90°)",
            f"N = 0, so friction disappears and both trips have a = g = {sig(ad90)} m/s²: plain free fall.")],
  measure=["Video the block going up against a ruler, fit speed vs time; the slope is the acceleration.",
           "Measure the launch speed and the climb distance d: a = v² ÷ (2d).",
           "Accelerometer on the block: compare the readings on the way down and on the way up."],
  note=f"'Up' and 'down' trips differ only in friction's sign. Because friction opposes the motion on both trips, it removes energy both ways: e.g. a block that slid {sig(D)} m from rest and left the spring with the same speed it arrived with would climb back only {sig(d_back, 3)} m. (A real spring and the friction while touching it can only make that less.)"),

 step_w("Compare the two answers and test the edges",
  f"Down: [[{sig(a_down, 4)} m/s²]]. Up: [[{sig(a_up, 4)} m/s²]]. Their average is g sin θ = {sig(g * S, 4)} m/s² (gravity alone), and half their difference is μ_k g cos θ = {sig(mu * g * C, 4)} m/s² (friction alone). Testing extreme cases is the best way to catch a sign error.",
  r"\frac{a_\uparrow + a_\downarrow}{2} = g\sin\theta, \qquad \frac{a_\uparrow - a_\downarrow}{2} = \mu_k g\cos\theta",
  what_if=[("Flat floor (θ = 0°)",
            f"a_down = {sig(ad0)} m/s² and a_up = +{sig(au0)} m/s²: friction alone slows the block whichever way it moves, as it should."),
           ("Vertical (θ = 90°)",
            f"both become {sig(ad90)} m/s² = g, since the wall doesn't press on the block."),
           ("x pointing up the slope",
            f"answers become −{sig(a_down, 4)} and −{sig(a_up, 4)} m/s². The block does the same thing; only the labels flip.")],
  measure=["Measure both accelerations on the same ramp with one video and check that their average matches g sin θ.",
           "Get μ_k from the half-difference: μ_k = (a_up − a_down) ÷ (2g cos θ).",
           "Repeat the downhill run at several angles and plot a/cos θ against tan θ: a straight line with slope g that crosses zero at tan θ = μ_k. (Plotting a against sin θ alone would curve, because of the μ_k cos θ term.)"]),
]

exercise(
 "04-block-on-incline", 4, "Block on a ramp with friction", "Newton's laws with friction",
 "PS.2.1 Worked Example: Sliding Block",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-2-newtons-laws/ps-2-1-worked-example-sliding-block/",
 "A block slides down a ramp tilted at angle θ, hits a spring at the bottom, stops, and is pushed back up the ramp. The friction coefficient between block and ramp is μ_k. Taking x along the ramp with positive pointing down the slope, find the block's x-acceleration on the way down and on the way up.",
 [("θ", "ramp angle", f"{sig(deg)}° (our example)"), ("μ_k", "kinetic friction coefficient", f"{sig(mu)} (our example)"),
  ("m", "block mass (cancels in the end)", f"{sig(m)} kg (our example)"), ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"a_\downarrow = g(\sin\theta-\mu_k\cos\theta) = " + sig(a_down, 4) + r"\ \text{m/s}^2,\quad a_\uparrow = g(\sin\theta+\mu_k\cos\theta) = " + sig(a_up, 4) + r"\ \text{m/s}^2",
 "Our formulas agree with MIT's worked example: N = mg cos θ, and with x down the slope the acceleration is g(sin θ − μ_k cos θ) going down and g(sin θ + μ_k cos θ) going up. The numbers are our own example, checked in the build by an independent vector sum, an energy balance and a simulation.",
)
