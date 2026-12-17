import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig

# Example numbers (ours, not MIT's: the original is symbolic)
h, s, d, v0, g = 5.0, 1.0, 20.0, 25.0, 9.8      # m, m, m, m/s, m/s^2
rise = h - s
theta = math.atan2(rise, d)                       # the answer
deg = math.degrees(theta)
L = math.hypot(d, rise)                           # straight-line distance gun -> apple
vx, vy = v0 * math.cos(theta), v0 * math.sin(theta)
T = d / vx                                        # time when the x positions match
y_meet = h - 0.5 * g * T ** 2                     # height where they meet
drop = 0.5 * g * T ** 2

apple = lambda t, gg=g: (d, h - 0.5 * gg * t * t)
bullet = lambda t, th=theta, u=v0, gg=g: (u * math.cos(th) * t, s + u * math.sin(th) * t - 0.5 * gg * t * t)

# --- Independent checks -------------------------------------------------------
# 1. Formula route: at T both objects are at the same point.
ax, ay = apple(T); bx, by = bullet(T)
check(bx, ax, "x positions equal at T"); check(by, ay, "y positions equal at T")
# 2. Geometry route: T = (straight-line distance)/v0.
check(T, L / v0, "T from x-matching equals L/v0")

# 3. Simulation route: step both objects forward in small time steps using only
#    'velocity changes by g*dt each step', never the closed-form positions.
def simulate(th, u, gg, tend, n=100000):
    dt = tend / n
    pax, pay, vay = d, h, 0.0
    pbx, pby, vbx, vby = 0.0, s, u * math.cos(th), u * math.sin(th)
    for _ in range(n):
        pay += vay * dt - 0.5 * gg * dt * dt; vay -= gg * dt
        pbx += vbx * dt; pby += vby * dt - 0.5 * gg * dt * dt; vby -= gg * dt
    return math.hypot(pax - pbx, pay - pby), pay
sep, ysim = simulate(theta, v0, g, T)
check(round(sep, 9), 0.0, "simulated separation at T is zero")
check(round(ysim, 9), round(y_meet, 9), "simulated meeting height")
# 3b. Same aim on the Moon (g = 1.62): still a hit, at a different height.
gm = 1.62
sep_m, ysim_m = simulate(theta, v0, gm, T)
check(round(sep_m, 9), 0.0, "Moon: still a hit with same angle")
y_meet_moon = h - 0.5 * gm * T ** 2
check(round(ysim_m, 9), round(y_meet_moon, 9), "Moon meeting height")
# 3c. A wrong aim (1 degree too high) misses: separation at the x-match time is not small.
th_bad = theta + math.radians(1)
T_bad = d / (v0 * math.cos(th_bad))
miss = bullet(T_bad, th_bad)[1] - apple(T_bad)[1]
sep_bad, _ = simulate(th_bad, v0, g, T_bad)
check(round(sep_bad, 7), round(abs(miss), 7), "1-degree-high miss distance (sim vs formula)")
assert miss > 0.3, "a 1 degree error should miss by tens of cm"

# 4. Ground condition: the hit needs y_meet >= 0. Minimum speed v0_min = L*sqrt(g/(2h)).
v0_min = L * math.sqrt(g / (2 * h))
check(h - 0.5 * g * (L / v0_min) ** 2, 0.0, "at v0_min the meeting is exactly at ground level")
assert y_meet > 0
v_slow = 15.0
T_slow = L / v_slow
t_apple_lands = math.sqrt(2 * h / g)
y_slow = h - 0.5 * g * T_slow ** 2
assert T_slow > t_apple_lands and y_slow < 0
# Doubled speed what-if
T2 = L / (2 * v0); y2 = h - 0.5 * g * T2 ** 2
check(T2, T / 2, "double speed halves T")

# what-ifs for the angle formula
deg_45 = math.degrees(math.atan2(20.0, d))
deg_far = math.degrees(math.atan2(rise, 2 * d))
deg_down = math.degrees(math.atan2(1.0 - 5.0, d))   # gun at 5 m, apple at 1 m
check(deg_45, 45.0, "rise = d gives 45 degrees")
t_half = 0.5
# Ground condition for the step-7 what-ifs (they change h, s or d, so the minimum speed changes too)
vmin = lambda hh, ss, dd, gg=g: math.hypot(dd, hh - ss) * math.sqrt(gg / (2 * hh))
v0_min_45 = vmin(21.0, 1.0, d)          # apple 20 m above a 1 m gun
v0_min_far = vmin(h, s, 2 * d)          # tree at 40 m
v0_min_down = vmin(1.0, 5.0, d)         # gun at 5 m, apple at 1 m
assert v0_min_45 < v0 and v0_min_far > v0 and v0_min_down > v0
# confirm by simulation that at our v0 the far and downward cases really meet below ground (no hit)
for hh, ss, dd in [(h, s, 2 * d), (1.0, 5.0, d)]:
    TT = math.hypot(dd, hh - ss) / v0
    assert hh - 0.5 * g * TT ** 2 < 0, "apple would already be on the ground"
fall_half = 0.5 * g * t_half ** 2
check(fall_half, 1.225, "drop after 0.5 s")

from lib import why
# Why-chains, one list per step, in step order. Each claim the step makes gets its own chain.
W = [
 [why("Why can't the choice of where y = 0 sits change the answer?",
      "The choice of y = 0 only decides which number we write next to each height.",
      "Moving it shifts every height (the gun's, the apple's, the bullet's at every instant) by the same amount.",
      f"An equal shift cancels whenever we subtract two heights, so the apple is still {sig(rise)} m above the muzzle.",
      "The answer only uses such differences: 'hit' compares two heights at the same instant, and the drop ½gt² is itself a difference (start height minus present height).",
      "So every quantity in the answer is untouched by the shift.",
      "The zero mark is something we put on the world, not something in it, so any choice must give the same physics.",
      root="def-coordinates"),
  why("Why does gravity appear with a minus sign?",
      "Gravity pulls both objects toward the ground, which is the direction of decreasing y.",
      "Decreasing y is 'down' because we chose y to increase upward.",
      "A component of an arrow is written positive if it points along the positive axis and negative if it points against it.",
      "So the downward acceleration, whose size is g, has y-component −g.",
      f"With y pointing down instead, the same acceleration would be written +{sig(g)} m/s²: the pull is identical, only its label changes.",
      root="def-coordinates"),
  why("Why may we leave out air resistance?",
      "Because, for a dense, compact projectile and an apple on a flight lasting under a second, drag is expected to be much smaller than gravity, so leaving it out should change the answer only a little.",
      "Drag is expected to be much smaller than the weight because drag grows with speed (roughly as speed squared) and with frontal area, while weight grows with mass; a dense object at a few tens of m/s has a lot of mass for its area.",
      "That reasoning depends on the object: a light, broad one, such as a table-tennis ball at 25 m/s, would feel a drag larger than its weight, and this model would fail badly.",
      f"The flight is also short: drag has only about {sig(T)} s to act, so its effect has little time to add up.",
      "Small is not zero: real drag would slow the bullet and spoil the exact cancellation in step 6 somewhat; we have not computed how much, because that needs the projectile's real size, shape and mass.",
      "So 'no air' is a modelling choice made to get an exact answer, not a fact about the world.",
      root="model")],
 [why("Why does the apple's x stay at d?",
      "x stays put as long as the horizontal velocity stays zero, and it starts at zero because the apple is let go from rest.",
      "The horizontal velocity stays zero because no horizontal force acts on the apple.",
      "No horizontal force acts because the only force in our model is the weight, which points straight down.",
      "Air could push sideways, but our model leaves air out; a gust would break this (see the what-if).",
      "With zero horizontal force, the horizontal velocity cannot change.",
      "That is Newton's first law, applied to the horizontal direction on its own.",
      root="newton1"),
  why(f"Why does the apple gain {sig(g)} m/s of downward speed every second?",
      f"Gaining {sig(g)} m/s each second is what an acceleration of {sig(g)} m/s² means, since acceleration is change of velocity per second.",
      "The apple has that acceleration because Newton's second law gives a = (net force) ÷ m.",
      "The net force is just its weight, mg, because once released nothing else touches it (air is left out by our model).",
      "So a = mg ÷ m = g: the mass cancels.",
      "It cancels because the mass that sets the weight is the same as the mass that resists acceleration.",
      "That equality, and the value g ≈ 9.8 m/s² near Earth's surface, are measured facts.",
      root="gravity-g"),
  why("Why is the distance fallen ½gt²?",
      "Distance fallen is the area under the graph of downward speed against time.",
      "That is because in each tiny moment the apple falls (speed × tiny time), which is a thin strip of that area, and the total fall is the sum of all the strips.",
      "The graph is a straight line from 0 (it starts at rest) up to g·t at time t, since it gains g every second.",
      "So the area is a triangle with base t and height g·t.",
      "A triangle's area is half of base × height, because two copies of it make a rectangle.",
      f"So the fall is ½·t·(g·t) = ½gt²; after {sig(t_half)} s that is ½·{sig(g)}·{sig(t_half)}² = {sig(fall_half, 4)} m.",
      root="math-calculus")],
 [why("Why can sideways and up-down motion be handled separately?",
      "Because the horizontal motion depends only on the horizontal force, the vertical motion only on the vertical force, and here neither force depends on the other direction's motion.",
      "Neither force depends on the other direction's motion because the only force, gravity, is the same whatever the bullet's velocity; air drag would depend on the whole velocity and link the two, and our model leaves it out.",
      "Each direction depends only on its own force because each direction obeys its own copy of F = ma: F_x = m·a_x and F_y = m·a_y.",
      "Each direction gets its own copy because F = ma is an equation between arrows, and two arrows are equal only when their horizontal parts match and their vertical parts match.",
      "It is an equation between arrows because force and acceleration both have a direction, and experiments find that the acceleration always points along the net force, with size (net force) ÷ m.",
      root="newton2"),
  why("Why is the horizontal part v₀ cos θ₀ and the vertical part v₀ sin θ₀?",
      "The velocity arrow is the long side (hypotenuse) of a right triangle whose other two sides are its horizontal and vertical parts.",
      "Those two sides meet at a right angle because horizontal and vertical are perpendicular.",
      "The angle θ₀ sits between the arrow and the horizontal side.",
      "In a right triangle, (side next to the angle) ÷ (long side) is what cos of the angle means, and (side opposite) ÷ (long side) is what sin means.",
      "So horizontal = v₀ cos θ₀ and vertical = v₀ sin θ₀.",
      "These ratios depend only on the angle, not on the triangle's size, because triangles with the same angles are scaled copies of each other.",
      root="math"),
  why("Why do the squares of the two parts add back to v₀²?",
      "Because the two parts and the arrow form a right triangle, with the arrow as its long side.",
      "In any right triangle the squares of the two short sides add up to the square of the long side (Pythagoras), so (v₀ cos θ₀)² + (v₀ sin θ₀)² = v₀².",
      "Dividing by v₀², this is the statement cos²θ₀ + sin²θ₀ = 1, true for every angle.",
      "Pythagoras holds because four copies of a right triangle (short sides a, b, long side c) fit inside a square of side a + b, leaving a tilted square of side c in the middle.",
      "Counting the big square's area two ways, (a + b)² = 4·(½ab) + c², and expanding gives a² + 2ab + b² = 2ab + c², so a² + b² = c².",
      root="math")],
 [why("Why does the bullet's horizontal speed never change?",
      "Its horizontal speed can change only if a horizontal force acts on it.",
      "Gravity does act on the bullet the whole time, but it points straight down, so its horizontal part is zero.",
      "Air drag would push backward along the path, but our model leaves air out.",
      "So the total horizontal force is zero for the whole flight.",
      "Zero horizontal force means zero horizontal acceleration.",
      "And zero acceleration means the horizontal velocity keeps its starting value, v₀ cos θ₀: an object with no net force along a direction keeps its velocity along it.",
      root="newton1"),
  why("Why does the bullet get the same −½gt² as the apple?",
      "The bullet's vertical acceleration is −g, exactly the apple's.",
      "Same acceleration, starting at the same instant, means the same loss of vertical speed (g each second) and so the same triangle of area, ½gt², below where it would otherwise be.",
      "Its vertical acceleration is −g because the only force is its weight, mg downward, and a = F/m = −mg/m = −g.",
      "Its sideways motion doesn't change this, because in our model the pull of gravity does not depend on how fast or which way an object moves.",
      "The mass cancels in mg/m because the mass in the weight equals the mass that resists acceleration.",
      "That equality is a measured fact: every object near Earth falls with the same g.",
      root="gravity-g"),
  why("Why is the height s + v₀ sin θ₀·t − ½gt²?",
      "Height now = starting height + everything risen since.",
      "The starting height is s, because the bullet leaves the muzzle.",
      "If its upward speed stayed v₀ sin θ₀, it would rise v₀ sin θ₀ × t: steady speed × time.",
      "Gravity lowers that speed steadily, and the total shortfall in rise is the triangle area ½gt², exactly as for the apple.",
      "Adding up (speed × tiny time) over every tiny moment, rather than using a single speed, is what makes this exact.",
      root="math-calculus")],
 [why("Why must x AND y match at the SAME instant?",
      "A hit means the bullet and the apple are at the same point at some moment.",
      "Each point in the plane of the motion is labelled by two numbers, x and y.",
      "Two points are the same only if both numbers agree: matching only y leaves them side by side, matching only x leaves one above the other.",
      "Both must agree at the same t, because both objects move: reaching where the apple was a moment ago is a miss.",
      "So we need x_B(T) = x_A(T) and y_B(T) = y_A(T) for one shared T: two equations.",
      "x and y are the labels we chose for places, so 'same place' is written as 'same x and same y'.",
      root="def-coordinates"),
  why("Why is T = d / (v₀ cos θ₀)?",
      "Because the bullet must cover the horizontal distance d (the apple's x never changes) at a steady horizontal speed v₀ cos θ₀, and at a steady speed distance = speed × time: v₀ cos θ₀ × T = d.",
      "Dividing both sides by v₀ cos θ₀ (not zero, since the gun points toward the tree) gives T = d/(v₀ cos θ₀); with our final angle that is " + f"{sig(d)} ÷ {sig(vx)} = {sig(T)} s.",
      "The horizontal speed is steady because no horizontal force acts on the bullet in our model (step 4).",
      "Distance = speed × time at a steady speed because each second adds the same distance, v₀ cos θ₀, so T seconds add T equal pieces.",
      "Each second adds the same distance because velocity is defined as the rate of change of position, and a constant rate adds equal amounts in equal times.",
      root="def-velocity"),
  why("Why use the x-equation first?",
      "Because the x-equation, v₀ cos θ₀·T = d, has no g and no T² in it, so it gives T directly in terms of the angle: T = d/(v₀ cos θ₀).",
      "It has no g because the apple's x never changes and the bullet's x has no gravity term.",
      "Both facts hold because gravity pulls straight down, so its horizontal part is zero.",
      "Gravity's horizontal part is zero because 'vertical' is defined by gravity (the direction a plumb line hangs) and 'horizontal' is defined as perpendicular to that.",
      "Lining the axes up with gravity was our choice in step 1; with tilted axes both equations would contain g and the algebra would be messier, though the answer would be the same.",
      root="def-coordinates")],
 [why("Why do both fall by exactly ½gT²?",
      "Each object's height is (start) + (start vertical speed × T) − ½gT².",
      "The −½gT² part is the same for both because both have the same downward acceleration g.",
      "Both have acceleration g because gravity gives every object the same acceleration, whatever its mass and whatever its speed.",
      "And both have been falling for the same time T, because the apple is let go at the same instant the bullet is fired.",
      "Same acceleration for the same time gives the same drop below where each would otherwise have been.",
      "Why gravity treats every mass alike is the equivalence principle: measured to extreme precision, not explained by anything deeper.",
      root="gravity-g"),
  why("Why may we cross ½gT² off both sides?",
      "Because ½gT² is exactly the same number on both sides (same g, same T), and subtracting the same number from both sides of a true equation keeps it true; this leaves s + v₀ sin θ₀·T = h, and subtracting s gives v₀ sin θ₀·T = h − s.",
      "It is the same g because every object falls with the same acceleration, and the same T because both objects start falling at the same instant and we compare them at the same instant.",
      "Subtracting the same number keeps the equation true because an equation says its two sides are one and the same number.",
      "Taking the same amount away from one and the same number gives one and the same result, so the two new sides are still equal.",
      "This is a basic rule of arithmetic with equality: doing the same operation to equal things gives equal results.",
      root="math"),
  why("Why would air resistance spoil the cancellation?",
      "With air, each object would also feel a drag force pointing against its own motion.",
      "Drag depends on the object's speed, size and shape.",
      "The bullet and the apple differ in all three, so their drag forces differ.",
      "Different extra forces on objects of different masses would in general give them different extra accelerations (equal ones only by coincidence).",
      "So they would no longer fall by exactly the same amount, and what is left after crossing off ½gT² would not match exactly.",
      "That is why 'no air resistance' is stated as an assumption: it is part of our model.",
      root="model")],
 [why("Why does dividing the equations leave tan θ₀?",
      "Both equations have the same factor v₀·T on the left.",
      "Dividing, (v₀ sin θ₀·T) ÷ (v₀ cos θ₀·T), cancels v₀ and T, because a non-zero number divided by itself is 1.",
      "v₀ and T are both non-zero (the bullet moves, and the trip takes time), so the division is allowed.",
      "What remains is sin θ₀ ÷ cos θ₀.",
      "sin θ₀ ÷ cos θ₀ = (opposite ÷ long side) ÷ (adjacent ÷ long side) = opposite ÷ adjacent.",
      "Opposite ÷ adjacent is what tan θ₀ means.",
      root="math"),
  why("Why is this exactly 'aim straight at the apple'?",
      "The line from the muzzle (0, s) to the apple (d, h) rises h − s over a run of d.",
      "The tilt angle of any straight line has tan = rise ÷ run, by the definition of tan.",
      "So the line of sight has tan = (h − s)/d, the same value as tan θ₀.",
      f"So θ₀ = arctan({sig(rise)}/{sig(d)}) = {sig(deg, 4)}°: the barrel points along the line of sight.",
      "Two angles between −90° and 90° with the same tan are the same angle, because tan only increases across that range.",
      root="math"),
  why("Why does the aim not depend on the bullet's speed or on g?",
      "Seen from a camera dropped at the same instant as the apple, the apple hangs still and the bullet flies in a straight line along the barrel.",
      "That is because the camera, apple and bullet all speed up downward at the same rate, so relative to each other they have no acceleration.",
      "With no relative acceleration, relative velocities stay constant: the apple stays at rest beside the camera, and the bullet keeps its launch velocity.",
      "A straight line along a barrel aimed at the apple reaches the apple, whatever the speed or the value of g (as long as the apple has not hit the ground first, step 9).",
      "Speed and g only change when and where (as seen from the ground) the meeting happens, not whether it happens.",
      "All of this rests on every object falling with the same acceleration.",
      root="gravity-g")],
 [why(f"Why is the flight time the straight-line distance ÷ v₀ = {sig(T)} s?",
      f"Because v₀T is the long side of a right triangle whose short sides are d and h − s, so v₀T = √(d² + (h − s)²) = L = {sig(L, 4)} m, and T = {sig(L, 4)} ÷ {sig(v0)} = {sig(T)} s.",
      "Those are its sides because steps 5 and 6 gave v₀T·cos θ₀ = d and v₀T·sin θ₀ = h − s: the horizontal and vertical parts of a length v₀T tilted at θ₀.",
      "The same in algebra: squaring both (equal numbers have equal squares) and adding gives (v₀T)²(cos²θ₀ + sin²θ₀) = d² + (h − s)².",
      "And cos²θ₀ + sin²θ₀ = 1 for every angle, so (v₀T)² = d² + (h − s)².",
      "cos²θ + sin²θ = 1 is Pythagoras for a right triangle whose long side is 1, because its short sides are then, by definition, cos θ and sin θ.",
      root="math"),
  why("Why does the bullet end up exactly as far below its aiming line as the apple fell?",
      "Without gravity the bullet would travel along the aiming line and, after time T, be a distance v₀T = L along it.",
      "That point is exactly the apple's starting position, because L is the muzzle-to-apple distance.",
      "Gravity changes this only by pulling the bullet ½gT² below that straight-line point (step 4).",
      "The apple, in the same T, also drops ½gT² below its starting position (step 2).",
      f"Both end up {sig(drop)} m below the same point, so they are together at {sig(h)} − {sig(drop)} = {sig(y_meet)} m.",
      "The two drops match because gravity gives both objects the same acceleration for the same time.",
      root="gravity-g"),
  why(f"Why does doubling the speed cut the drop to a quarter ({sig(drop)} m → {sig(0.5 * g * T2 ** 2)} m)?",
      "Because doubling v₀ halves T (T = L/v₀ with L fixed), and the drop ½gT² goes with the square of T.",
      "Halving a number quarters its square, because in T × T both factors are halved: ½ × ½ = ¼.",
      "The drop goes with T² because the falling speed grows in proportion to time (it is g·t), and the drop is the area under that speed line.",
      "That area is a triangle whose base (T) and height (gT) both grow in proportion to T, so the area grows like T × T.",
      "A triangle's area is ½ × base × height, because two copies of it make a base-by-height rectangle.",
      root="math")],
 [why("Why must the meeting happen at y ≥ 0?",
      "A negative 'meeting height' is a point below ground, where the apple never goes.",
      "The apple formula y = h − ½gt² only holds during free fall, that is, until the apple lands.",
      "It stops holding then because the ground pushes up on the apple and stops it.",
      "The ground can push because, at contact, the atoms of the apple and the ground repel strongly when squeezed together.",
      "That repulsion comes from electric forces between their electrons and the rule that electrons cannot be squeezed into the same state.",
      root="contact-em"),
  why(f"Why is the minimum speed L·√(g/2h) = {sig(v0_min, 4)} m/s?",
      "The meeting height is h − ½gT² with T = L/v₀, and we need it ≥ 0.",
      "So h ≥ ½g·L²/v₀².",
      "Multiplying both sides by v₀² and dividing by h (both positive) gives v₀² ≥ gL²/(2h); taking square roots gives v₀ ≥ L√(g/(2h)), here " + f"{sig(L, 4)} × √({sig(g)} ÷ (2·{sig(h)})) = {sig(v0_min, 4)} m/s.",
      "Multiplying or dividing an inequality by a positive number keeps it pointing the same way, because it stretches both sides by the same factor.",
      "Taking square roots keeps the order of positive numbers, because for positive numbers a bigger root always has a bigger square.",
      root="math"),
  why("Why does a too-slow bullet still fly along the right line?",
      "Because the aiming rule tan θ₀ = (h − s)/d contains no v₀, so the correct barrel direction is the same at every speed.",
      "v₀ is absent because it cancelled when we divided the two equations (step 7): it appeared in both as the same factor v₀T.",
      "It appeared as the same factor because both parts of the launch velocity are v₀ times a number that depends only on the angle (cos θ₀ and sin θ₀).",
      "That is because the parts of an arrow are its length times cos and sin of its angle; scaling the arrow scales both parts equally.",
      f"So speed decides only when the bullet reaches the apple's line of fall (T = L/v₀), not which line it flies on: at {sig(v_slow)} m/s that takes {sig(T_slow)} s, longer than the apple's whole fall ({sig(t_apple_lands)} s), so the aim is right but the apple has already landed.",
      root="math")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("Draw the picture and choose axes",
  f"Put the origin on the [[ground directly under the gun]]. [[x|law]] points horizontally toward the tree, [[y|law]] points straight up. Then the gun's muzzle is at (0, [[s = {sig(s)} m|given]]) and the apple starts at ([[d = {sig(d)} m|given]], [[h = {sig(h)} m|given]]). We pick 'up' as positive, so gravity will appear with a [[minus sign|warn]].",
  r"\text{gun: } (0,\ \given{s}) \qquad \text{apple: } (\given{d},\ \given{h}) \qquad a_y = -g",
  what_if=[("If we put the origin at the muzzle instead of on the ground",
            f"the gun would be at (0, 0) and the apple at ({sig(d)}, {sig(rise)}) m. Only the difference h − s = {sig(rise)} m will matter for the angle, so the answer cannot change."),
           ("If we chose y pointing down",
            f"gravity would be +{sig(g)} m/s² and the apple would start at y = −{sig(h)} m. Every height flips sign, the physics stays the same; mixing the two conventions halfway is the classic mistake.")],
  measure=["Tape measure from the ground to the muzzle (s) and to the apple's stem (h).",
           "Laser rangefinder held at the gun, pointed horizontally at the trunk, for d.",
           "Pace off d and multiply by your measured step length, for a rough check."],
  note="Assumptions for the whole problem: no air resistance, the apple and bullet are treated as points, and the ground is flat."),

 step_w("The apple: it only falls",
  f"The apple is [[let go from rest|given]]. Nothing pushes it sideways, so its x stays at d forever. Vertically it starts with zero speed and gravity adds [[{sig(g)} m/s of downward speed every second|law]]. The distance fallen is the area under that growing speed: a triangle, ½·g·t². So after {sig(t_half)} s it has dropped {sig(fall_half, 4)} m and is at {sig(h - fall_half, 4)} m.",
  r"x_A(t) = \given{d}, \qquad \hl{y_A(t) = h - \tfrac12 g t^2}",
  what_if=[(f"If the tree were on the Moon (g = {sig(gm)} m/s²)",
            f"after {sig(t_half)} s the apple would have dropped only {sig(0.5 * gm * t_half ** 2)} m instead of {sig(fall_half, 4)} m."),
           ("If the apple hung twice as high (10 m)",
            f"after {sig(t_half)} s it would still have dropped exactly {sig(fall_half, 4)} m. How far it falls depends only on time, not on where it started; it would be at {sig(10 - fall_half, 4)} m."),
           ("If a gust gave the apple a sideways push",
            "x_A would no longer stay at d, so the x-matching in step 5 (and with it the aim) would fail; this whole solution assumes the apple only falls straight down.")],
  measure=["Film the falling apple next to a metre stick and read its height frame by frame.",
           f"Drop it and time the fall with a phone stopwatch: from {sig(h)} m it should take √(2h/g) = {sig(t_apple_lands)} s.",
           "Light gate (two laser beams) at two heights to time the fall between them."]),

 step_w("Split the bullet's launch speed into two parts",
  f"The bullet leaves at speed [[v₀ = {sig(v0)} m/s|given]] tilted up by the angle [[θ₀|unknown]]. Sideways and up-down motions are handled separately, so we split v₀ with a right triangle: [[horizontal part v₀·cos θ₀]], [[vertical part v₀·sin θ₀]]. We don't know θ₀ yet; we carry it as a letter. (For the angle we'll find, those parts are {sig(vx)} m/s and {sig(vy)} m/s.)",
  r"v_{0x} = \given{v_0}\cos\unknown{\theta_0}, \qquad v_{0y} = \given{v_0}\sin\unknown{\theta_0}",
  what_if=[("If the gun were fired level (θ₀ = 0°)",
            f"all {sig(v0)} m/s would be horizontal and the vertical part would be 0 m/s."),
           ("If θ₀ were 45°",
            f"the two parts would be equal: {sig(v0 * math.cos(math.radians(45)))} m/s each. Their squares still add up to v₀² = {sig(v0 ** 2)} (m/s)²."),
           ("If we mixed up sin and cos",
            f"at our angle we'd claim the bullet moves sideways at only {sig(vy)} m/s; it would then need {sig(d / vy)} s instead of {sig(T)} s to cross, a big error. Check: at θ₀ = 0 the horizontal part must be all of v₀, and cos 0 = 1.")],
  measure=["Chronograph (two light screens a known distance apart) for the muzzle speed v₀.",
           "Phone inclinometer app laid on the barrel for θ₀.",
           "High-speed video: horizontal and vertical distance moved between two frames, each divided by the frame time."]),

 step_w("The bullet: steady sideways, falling up-and-down",
  "Sideways, nothing pushes on the bullet (no air), so its horizontal speed never changes: [[x grows by v₀cos θ₀ every second]]. Vertically it starts at height s, rises at v₀ sin θ₀, and gravity takes away speed exactly as it does for the apple, so the [[same −½gt²|law]] term appears.",
  r"x_B(t) = v_0\cos\theta_0\,t, \qquad \hl{y_B(t) = s + v_0\sin\theta_0\,t - \tfrac12 g t^2}",
  what_if=[("If there were no gravity",
            "the −½gt² term disappears and the bullet flies in a straight line along its barrel. The apple would also hang in place, so aiming straight at it would obviously work."),
           ("If air resistance were included",
            "the bullet's horizontal speed would drop over the flight, it would arrive later than our formula says, and the bullet and apple would no longer fall by exactly the same amount. Our answer would then only be approximate."),
           ("If the gun were raised from 1 m to 3 m",
            f"every bullet height y_B gains 2 m and the gap h − s shrinks to {sig(h - 3)} m, so the needed tilt drops to {sig(math.degrees(math.atan2(h - 3, d)), 4)}° (see step 7).")],
  measure=["Strobe photo of the bullet's path against a grid.",
           "Fire through a row of paper screens at known distances and measure the hole heights.",
           "Doppler radar for the bullet's speed along its path."]),

 step_w("What 'hit' means: same place at the same time",
  f"A hit needs the bullet and apple at the [[same x AND same y at the same instant T|unknown]]. Use x first, because the apple's x never changes: the bullet must travel d sideways at v₀cos θ₀. Time = distance ÷ speed, so T = d / (v₀ cos θ₀). (For our final angle: {sig(d)} ÷ {sig(vx)} = {sig(T)} s.)",
  r"v_0\cos\theta_0\,T = d \;\Rightarrow\; \unknown{T} = \frac{d}{v_0\cos\theta_0}",
  what_if=[("If we demanded the same height but forgot 'at the same time'",
            "the bullet's path crosses the apple's line of fall at some height, but the apple might pass that height earlier or later: a miss. The shared T is the whole problem."),
           ("If the tree were twice as far (d = 40 m) at the same aim",
            "T would double, because the sideways speed is unchanged and the distance doubled."),
           ("If v₀ were doubled",
            f"T would halve, to {sig(T2)} s.")],
  measure=["Microphone at the gun and a contact sensor on the apple; the time between the two signals is T.",
           "High-speed video at 1000 frames per second: count frames between the shot and the hit.",
           "Calculate it from d (tape) and the measured horizontal speed (chronograph × cos θ₀)."]),

 step_w("Match the heights: gravity cancels",
  "Now set y_B(T) = y_A(T). Both sides contain [[−½gT²|law]]: the bullet and the apple fall by [[exactly the same amount|law]] in the same time, because gravity gives every object the same acceleration. Subtract it from both sides and it vanishes. What is left: the bullet's upward travel v₀ sin θ₀·T must make up the height gap [[h − s|given]].",
  r"s + v_0\sin\theta_0\,T - \cancel{\tfrac12 gT^2} = h - \cancel{\tfrac12 gT^2} \;\Rightarrow\; \hl{v_0\sin\theta_0\,T = h - s}",
  what_if=[(f"If the experiment were on the Moon (g = {sig(gm)} m/s²)",
            f"the cancelled term is smaller but it still cancels, so the same angle hits. They would meet at {sig(y_meet_moon)} m instead of {sig(y_meet)} m."),
           ("If the apple were released a moment after the shot",
            "the apple would fall less than the bullet by the time they meet, the ½gT² terms would not cancel, and aiming at the apple would make the bullet pass underneath it."),
           ("If you aimed 1° higher",
            f"the bullet would pass {sig(miss)} m above the apple when it reaches the tree; a small angle error matters a lot at {sig(d)} m.")],
  measure=["Drop two balls side by side from the same height and confirm they land together.",
           "Film both objects and measure each one's drop from its own straight-line path: the drops match.",
           f"Measure g itself with a pendulum: g = 4π²·(length)/(period)². A 1 m pendulum takes about {sig(2 * math.pi * math.sqrt(1 / g))} s for one full back-and-forth swing (its period)."],
  note="This cancellation relies on both objects starting to fall at the same instant and on no air resistance."),

 step_w("Divide to get the angle",
  f"We have two equations: v₀cos θ₀·T = d and v₀sin θ₀·T = h − s. Dividing the second by the first cancels both [[v₀]] and [[T]], leaving [[tan θ₀ = (h − s)/d|unknown]] = {sig(rise)}/{sig(d)} = {sig(rise / d)}. So [[θ₀ = {sig(deg, 4)}°|unknown]]. That is exactly the angle of the line from the muzzle to the apple: [[aim straight at the apple]].",
  r"\tan\unknown{\theta_0} = \frac{h-s}{d} = \frac{" + sig(rise) + "}{" + sig(d) + r"} \;\Rightarrow\; \unknown{\theta_0} = " + sig(deg, 4) + r"^\circ",
  what_if=[("If the apple were 20 m above the gun (h − s = 20 m) at d = 20 m",
            f"tan θ₀ = 1, so θ₀ = {sig(deg_45)}°. (At {sig(v0)} m/s this still hits in the air: the apple, now at 21 m, has time; the minimum speed is {sig(v0_min_45, 4)} m/s.)"),
           ("If the tree were twice as far (d = 40 m)",
            f"θ₀ = {sig(deg_far, 4)}°, almost but not exactly half, because tan is not a straight-line function. Careful: at our {sig(v0)} m/s the apple would hit the ground before the bullet arrives; a hit now needs at least {sig(v0_min_far, 4)} m/s (step 9)."),
           ("If the gun were higher than the apple (gun at 5 m, apple at 1 m)",
            f"h − s is negative and θ₀ = {sig(deg_down, 4).replace('-', '−')}°: aim downward, still straight at the apple. But an apple only 1 m up lands after {sig(math.sqrt(2 / g))} s, so at {sig(v0)} m/s the bullet is too late; a hit needs at least {sig(v0_min_down, 4)} m/s (step 9).")],
  measure=["Sight along the barrel at the apple and read the tilt with an inclinometer.",
           "Measure h, s, d with tape and compute arctan((h − s)/d).",
           "Stretch a string from muzzle to apple and measure its angle with a protractor."]),

 step_w("When and where do they meet?",
  f"Since sin²+cos²=1, the flight time is [[T = √(d² + (h−s)²)/v₀|unknown]]: the straight-line distance {sig(L, 4)} m divided by {sig(v0)} m/s = [[{sig(T)} s]]. In that time the apple drops ½gT² = {sig(drop)} m, so they meet at height [[{sig(y_meet)} m|unknown]]. The bullet ends up {sig(drop)} m below its aiming line: exactly as far as the apple fell.",
  r"\unknown{T} = \frac{\sqrt{d^2+(h-s)^2}}{v_0} = " + sig(T) + r"\ \text{s}, \quad y_\text{meet} = h - \tfrac12 gT^2 = " + sig(y_meet) + r"\ \text{m}",
  what_if=[(f"If v₀ were doubled to {sig(2 * v0)} m/s",
            f"T halves to {sig(T2)} s, the apple drops only {sig(0.5 * g * T2 ** 2)} m (a quarter), and they meet at {sig(y2)} m. The angle stays {sig(deg, 4)}°."),
           (f"If v₀ were lowered to {sig(v0_min, 4)} m/s",
            "they would meet at exactly ground level, 0 m. Any slower and the apple reaches the ground first (next step).")],
  measure=["Mark the hit point on video against a measured pole to read the meeting height.",
           "Time T with a sound trigger and compute ½gT² to predict the drop.",
           "Stand a board just behind the apple's line of fall: the bullet's hole in it marks (very nearly) the meeting height."]),

 step_w("Check the hidden condition: the ground",
  f"Our maths assumed the meeting happens [[in the air|warn]]: we need h − ½gT² ≥ 0. Putting T = L/v₀ in and solving for v₀ gives the [[minimum speed v₀ ≥ L·√(g/2h) = {sig(v0_min, 4)} m/s|warn]]. Our {sig(v0)} m/s passes. A slower bullet still flies on the right line, but the apple is already lying on the ground.",
  r"h - \tfrac12 g\Big(\frac{L}{v_0}\Big)^2 \ge 0 \;\Rightarrow\; v_0 \ge L\sqrt{\frac{g}{2h}} = " + sig(v0_min, 4) + r"\ \text{m/s}",
  what_if=[(f"If v₀ were {sig(v_slow)} m/s",
            f"the bullet would need {sig(T_slow)} s to reach the tree, but the apple lands after only {sig(t_apple_lands)} s. The 'meeting height' formula gives {sig(y_slow)} m: below ground, so no hit."),
           ("If the apple hung higher (h = 10 m, same gun and distance)",
            f"the minimum speed becomes {sig(math.hypot(d, 10 - s) * math.sqrt(g / 20), 4)} m/s: more fall time helps more than the extra distance hurts."),
           ("On the Moon with our numbers",
            f"the minimum speed drops to {sig(L * math.sqrt(gm / (2 * h)), 4)} m/s, because the apple falls much more slowly.")],
  measure=[f"Time the apple's fall from {sig(h)} m alone: {sig(t_apple_lands)} s; the bullet must arrive sooner.",
           "Use a chronograph to confirm the gun really reaches the minimum speed.",
           "Compare the two times from one video: apple landing frame vs bullet reaching the tree."],
  note="MIT's solution gives the angle; this ground check is our addition. It also ignores the apple's size and the gun's height above any obstacle."),
]

exercise(
 "02-shooting-the-apple", 2, "Shooting the apple", "2D projectile motion",
 "PS.1.2 Shooting the Apple",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-1-kinematics/ps-1-2-shooting-the-apple/",
 "An apple hangs at height h. A gun sits at height s, a horizontal distance d away. The moment the apple is let go, the gun fires a bullet at speed v₀, tilted up by angle θ₀. With no air resistance, what angle makes the bullet hit the apple?",
 [("h", "apple's starting height", f"{sig(h)} m (our example)"), ("s", "gun's height", f"{sig(s)} m (our example)"),
  ("d", "horizontal distance gun to apple", f"{sig(d)} m (our example)"), ("v₀", "bullet's launch speed", f"{sig(v0)} m/s (our example)"),
  ("g", "gravitational acceleration", f"{sig(g)} m/s²")],
 steps,
 r"\tan\theta_0 = \frac{h-s}{d}\ \ (\theta_0=" + sig(deg, 4) + r"^\circ),\quad T=\frac{\sqrt{d^2+(h-s)^2}}{v_0}=" + sig(T) + r"\ \text{s}",
 "MIT's solution reaches the same result, tan θ₀ = (h − s)/d: aim directly at the apple. MIT also finds the collision time from the x-coordinates, T = d/(v₀ cos θ₀), which is the same as our √(d² + (h − s)²)/v₀. Our example numbers and the worked-out requirement that the meeting happen above ground are our additions, checked by a step-by-step simulation in the build.",
)
