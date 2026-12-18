import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 2, Problem 3.
# A dipole (+q and -q a distance d apart). (a) Net force and net torque in a uniform field E as a
# function of the angle between dipole axis and field. (b) Near a fixed point charge Q, with +q at
# distance r and -q at r+d, it accelerates toward Q: sign of Q? (c) Initial acceleration for mass m.
# MIT's solution: net force 0, |torque| = qdE sin(angle); Q negative;
# |m a| = k q |Q| (1/r^2 - 1/(r+d)^2), approximated for r >> d as 2 k q |Q| d / (m r^3).
# All numbers are ours (the MIT problem is symbolic).
# ---------------------------------------------------------------------------
q = 5.00e-9         # C
d = 0.0400          # m
E = 1.00e5          # N/C
Q = -200e-9         # C
r = 0.200           # m
m = 1.00e-3         # kg
k = 8.9875517923e9
g = 9.8
phi = 30.0          # deg, example tilt
gap, rQ, rb = 0.100, 0.0300, 0.0050   # m: plate gap, big-sphere radius, small-ball radius


def sci(x, n=3):
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(abs(man), n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    sign = "\u2212" if x < 0 else ""
    return f"{sign}{abs(man):.{n - 1}f} × 10{sup}"


def tex(x, n=3):
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(abs(man), n - 1) >= 10:
        man /= 10; ex += 1
    return f"{man:.{n - 1}f}\\times10^{{{ex}}}"


def s(x, n=3):
    """n significant figures, keeping trailing zeros."""
    if x == 0:
        return "0"
    x = float(f"{x:.12g}")              # drop floating-point dust (0.99999999... -> 1)
    dd = n - 1 - int(math.floor(math.log10(abs(x))))
    out = f"{x:.{dd}f}" if dd > 0 else f"{round(x, dd):.0f}"
    return out.replace("-", "\u2212")


sin = lambda a: math.sin(math.radians(a))
cos = lambda a: math.cos(math.radians(a))

# --- uniform field -----------------------------------------------------------
F1 = q * E                              # force on each ball
p = q * d                               # dipole moment
tau = lambda a: p * E * sin(a)          # size of the torque


def torque_about(px, py, a):
    """Direct sum of r x F about any point (E along +x, dipole arrow at angle a anticlockwise)."""
    t = 0.0
    for c, sg in ((q, 1), (-q, -1)):
        x, y = sg * d / 2 * cos(a) - px, sg * d / 2 * sin(a) - py
        t += x * 0.0 - y * (c * E)      # z-part of r x F with F = (cE, 0)
    return t


for a in (0.0, 17.0, 30.0, 90.0, 150.0):
    check(torque_about(0, 0, a), -tau(a), f"torque by direct sum at {a} deg (clockwise = negative)")
    check(torque_about(0.37, -1.2, a) + 1, -tau(a) + 1, "same torque about a distant pivot")
    U = lambda b: -q * E * d / 2 * cos(b) + (-q) * E * d / 2 * cos(b)   # sum of charge x potential, V = -Ex
    h_ = 1e-3
    check((U(a + h_) - U(a - h_)) / math.radians(2 * h_) + 1, tau(a) + 1, "torque = slope of energy", rel=1e-9)
tau30, tau90 = tau(phi), tau(90)
arm = d / 2 * sin(phi)
check(2 * F1 * arm, tau30, "two equal turning effects add")
V_plates = E * gap
U_flip = 2 * p * E                      # energy between anti-aligned and aligned
W_flip = 2 * (q * E * d)                # each ball is moved d along the field line
check(U_flip, W_flip, "flip energy by work on the two balls")
q2 = 1.2 * q                            # what-if: unequal charges +1.2q and -q
F_un = (q2 - q) * E
# torsional swing in the uniform field: all the mass in the two balls, each m/2 at d/2 from the centre
I = 2 * (m / 2) * (d / 2) ** 2
T_swing = 2 * math.pi * math.sqrt(I / (p * E))
amp, th, w, dt, t_ = math.radians(0.5), math.radians(0.5), 0.0, 1e-5, 0.0
while th > 0:                            # quarter period by stepping I*alpha = -pE sin(th)
    w += -(p * E) * math.sin(th) / I * dt; th += w * dt; t_ += dt
check(4 * t_, T_swing, "swing period: simulation vs formula", rel=1e-4)

# --- point charge Q at the origin, +x pointing from Q to the dipole ----------
f_near = k * q * Q / r ** 2             # on +q (negative = toward Q)
f_far = k * (-q) * Q / (r + d) ** 2     # on -q
F = k * q * Q * (1 / r ** 2 - 1 / (r + d) ** 2)
check(F, f_near + f_far, "net force = sum of two Coulomb forces")
Upot = lambda x: k * q * Q * (1 / x - 1 / (x + d))
h_ = 1e-5
check(-(Upot(r + h_) - Upot(r - h_)) / (2 * h_), F, "force = minus slope of potential energy", rel=1e-6)
# Newton's 3rd law route: the dipole's own field at Q's place, times Q, reversed
E_dip = -k * q / r ** 2 + k * q / (r + d) ** 2      # x-part of the dipole's field at the origin
check(-(Q * E_dip), F, "reaction to the dipole's pull on Q")
assert F < 0, "Q negative pulls the dipole toward itself"
a = F / m
A = abs(a)
approx = 2 * k * q * abs(Q) * d / (m * r ** 3)
over = approx / A
u = d / r
check(over, (1 + u) ** 2 / (1 + u / 2), "approx/exact closed form")
Aof = lambda R: k * q * abs(Q) * (1 / R ** 2 - 1 / (R + d) ** 2) / m
Apx = lambda R: 2 * k * q * abs(Q) * d / (m * R ** 3)
r_far = 2.00
check(Apx(r_far) / Aof(r_far), 1.0, "approximation good at r = 2 m", rel=0.04)
# distance beyond which the approximation is within 1%
lo, hi = r, 1000.0
for _ in range(200):
    mid = (lo + hi) / 2
    if Apx(mid) / Aof(mid) > 1.01: lo = mid
    else: hi = mid
r1pc = hi
r_close = 0.150
A_close = Aof(r_close)
A_2r = Aof(2 * r)
Fp = k * q * abs(Q) / (r + d) ** 2
A_2d = k * q * abs(Q) * (1 / r ** 2 - 1 / (r + 2 * d) ** 2) / m
E_near, E_farr = k * abs(Q) / r ** 2, k * abs(Q) / (r + d) ** 2
hang = math.degrees(math.atan(A / g))
Lth = 1.00
shift = Lth * math.sin(math.atan(A / g))
check(g * math.tan(math.radians(hang)), A, "hanging angle: a = g tan(angle)")
mg_eq = abs(F) / g * 1e6                # balance reading change, in milligrams
E_surf_Q, E_surf_q = k * abs(Q) / rQ ** 2, k * q / rb ** 2
assert max(E_surf_Q, E_surf_q) < 3e6, "example charges must not break down air"
V_Q = k * Q / rQ
# effect of the big sphere being a conductor of finite size (image charges, fixed total charge)
def F_sphere(R0):
    tot = 0
    ch = [(q, r), (-q, r + d)]
    im = [(Q, 0.0)]
    for c, x in ch: im += [(-c * R0 / x, R0 ** 2 / x), (c * R0 / x, 0.0)]
    for c, x in ch:
        for ci, xi in im: tot += k * c * ci / (x - xi) ** 2
    return tot
check(F_sphere(1e-9), F, "image-charge formula -> point charge", rel=1e-6)
assert abs(F_sphere(rQ) / F - 1) < 1e-3, "sphere's finite size changes the force by under 0.1%"
drop_frac = 1 - 1 / (1 + u) ** 2
slope_ratio = 1 / (1 + u) ** 3
# bifilar hanging (two parallel threads, one from each ball): would it stop the dipole turning round if Q were positive?
assert p * k * abs(Q) / (r + d / 2) ** 2 > m * g * d ** 2 / (4 * Lth), "parallel threads would NOT hold it: use V-pairs"
pull_balls = k * q * q / d ** 2         # attraction of the balls for each other
T_rod = abs(f_near) - pull_balls - abs(F) / 2       # rod tension while accelerating (near half of the mass)
check(T_rod, abs(F) / 2 + abs(f_far) - pull_balls, "rod tension from the far half")
assert T_rod > 0, "the rod is stretched, not squeezed"
x_film = 0.5e-3                         # m, usable start of the filmed release on 1 m threads
t_film = math.sqrt(2 * x_film / A)
pull_back = g * x_film / Lth / A        # share of the push already cancelled by the threads there
mg_near, mg_far = abs(f_near) / g * 1e6, abs(f_far) / g * 1e6
check(mg_near - mg_far, mg_eq, "two balance changes combine to the dipole's")
slope_ll = math.log(A_2r / A) / math.log(2)         # average log-log slope between r and 2r
ball_var = 1 - 1 / (1 + rb / r) ** 2    # change of 1/r^2 over one ball radius
pc = lambda x, n=2: s(100 * x, n) + "%"

W = [
 # 1
 [why("Why is the single angle φ enough to describe how the dipole sits in a uniform field?",
      "Because two dipoles with the same tilt feel turning effects of the same size, wherever they are and whichever side of the field line they lean to.",
      "They feel the same size because one arrangement is just the other one moved, or swung round the direction of the field, as a whole.",
      "The field does not spoil this, because a uniform field is the same at every place, and swinging round the field's own direction leaves the field's arrow as it was.",
      "So the only difference left is where the whole set-up is and which way it faces, and that cannot change the size of the turning effect, because the turning effect is simply carried along with the set-up.",
      "It is carried along because no place and no direction in space is special to the electric force: an experiment moved or rotated as a whole gives the same result, moved or rotated.",
      root="space-symmetry"),
  why("Why do we draw the arrow from −q to +q, and not the other way?",
      "Because then the rule is easy to remember: a dipole that is free to turn settles with its arrow along the field's arrow.",
      "It settles that way round because the field pulls the +q end along E and the −q end against E, so the +q end ends up at the front.",
      "The +q end is pulled along E because the direction of E is defined as the direction of the force on a positive charge.",
      "One kind of charge is enough for that definition because the force on a negative charge at the same place is always exactly opposite, so a single choice fixes both.",
      "Which of the two kinds is called positive is itself only a historical label: if the names were swapped, every arrow would flip and every experiment would come out the same.",
      root="def-charge-field"),
  why("Why may we treat each charged ball as a point?",
      f"Because the balls are small (we picture a radius of {s(rb * 100, 2)} cm) compared with the distance over which the outside field changes: the fixed charge Q used later is {s(r * 100)} cm away.",
      "Small size helps because over a small ball the outside field is then nearly the same everywhere, so every bit of its charge feels nearly the same push per coulomb, as if all the charge sat at the centre.",
      f"The field is nearly the same across the ball because Q's field goes as 1/r², and going {s(rb * 100, 2)} cm farther out from {s(r * 100)} cm lowers 1/r² by only about {pc(ball_var, 1)} (a truly uniform field would not change at all).",
      f"That change is small but not zero because a real ball has some width; only something with no width at all, a point, would make it exactly zero.",
      "We use points all the same because it keeps the problem simple: calling the balls points is our choice, not a fact about them.",
      root="model")],
 # 2
 [why("Why are the two forces exactly equal in size and opposite in direction?",
      "Because each force is charge × field, the two charges are +q and −q, and the field E is the same at both, so the forces are +qE and −qE.",
      "E is the same at both because the problem says the field is uniform, which means the same size and direction at every place.",
      "Force is charge × field because the field at a place is defined as the force on a small test charge there divided by that charge.",
      "That one division works for every charge, positive or negative, because the force on a charge at a given place is proportional to the charge, sign included.",
      "It is proportional, sign included, because the field comes from other charges, and the electric force between two resting charges is found to be proportional to the product of the charges, with like signs repelling and unlike signs attracting.",
      root="coulomb"),
  why("Why does the dipole's centre of mass not accelerate, although each ball is being pushed?",
      "Because the acceleration of the centre of mass is (total outside force) ÷ (total mass), and the total outside force is qE − qE = 0.",
      "Only outside forces count because the forces the balls put on each other, directly and through the rod, cancel in the total.",
      "They cancel because they come in equal and opposite pairs: whatever one part does to another, the other does back.",
      "They must come in such pairs because otherwise a dipole alone in empty space would start moving by itself, its total momentum growing from nothing.",
      "That never happens: the total momentum of a body that nothing outside acts on stays constant.",
      root="momentum-conservation")],
 # 3
 [why("Why is each force's lever arm (d/2) sin φ?",
      "Because the lever arm is the distance from the centre to the line along which the force acts, measured at right angles to that line; the half-rod, d/2 long, makes the angle φ with that line, so this distance is (d/2) × sin φ.",
      "The distance at right angles is the one that counts because only the part of the force across the rod, qE sin φ, turns the rod; it acts d/2 from the centre, and qE sin φ × d/2 is the same product as qE × (d/2) sin φ.",
      "The other part, along the rod, does not turn it because in a turn the ball moves at right angles to the rod, so a pull along the rod does no work.",
      "A force that does no work in a turn has no turning effect because the work done in a small turn is torque × angle: no work means no torque.",
      "The work is torque × angle because a ball at distance R from the centre moves along an arc of length R × angle, so a force F across the rod does the work F × R × angle, and F × R is exactly what we call the torque.",
      root="def-torque-inertia"),
  why("Why do the two turning effects add instead of cancelling like the forces?",
      "Because both balls are pushed so as to turn the rod the same way: toward lining up with the field.",
      "They turn it the same way because the −q ball differs from the +q ball in two respects at once: it is on the opposite side of the centre, and it is pushed in the opposite direction.",
      "Two reversals leave the turning direction unchanged because torque is a product of position and force, and (−1) × (−1) = +1.",
      "Torque is a product of position and force because a push turns a body better both when it is stronger and when it is applied farther from the pivot, each in proportion.",
      "We know it is in proportion because of how things balance: on a seesaw, half the force at twice the distance balances the original force, so the product of the two is the useful quantity, and it is the one named torque.",
      root="def-torque-inertia"),
  why("Why does it not matter which point we measure the torque about?",
      "Because moving the reference point changes the total torque by (the shift) × (the total force), with × the vector product, and the total force here is zero.",
      "The change is (shift) × (total force) because every ball's position, measured from the new point, differs by the same shift, so each force contributes an extra shift × force, and these extras add up.",
      "They add up to shift × (sum of forces) because the common shift can be taken outside the sum.",
      "It can be taken outside because the vector product is built from ordinary products of components, and ordinary multiplication spreads over addition: a × (b + c) = a × b + a × c.",
      "Multiplication spreads over addition because a rectangle a wide and b + c tall can be cut into one a by b and one a by c, with the same total area (and the rules for multiplying negative numbers are set up so that this keeps working).",
      root="math")],
 # 4
 [why("Why is the torque biggest when the dipole is at right angles to the field?",
      "Because the torque is qEd sin φ, and sin φ has its largest value, 1, at φ = 90°.",
      "It cannot be larger than 1 because sin φ is one side of a right-angled triangle divided by the longest side.",
      "That side is never longer than the longest side because of Pythagoras' theorem: (longest side)² = (one side)² + (other side)², and the other square is never negative.",
      "The squares add like that because four copies of the triangle can be laid inside one big square in two ways: one way leaves a tilted square on the longest side uncovered, the other way leaves the two squares on the shorter sides uncovered.",
      "The uncovered areas are equal because both times it is the same big square minus the same four triangles (this is flat geometry; space in a laboratory is flat to far better than we could notice here).",
      root="math"),
  why("Why is the torque zero at φ = 0° and at φ = 180°?",
      "Because there the line along which each force acts passes through the centre of the rod, so both lever arms are zero.",
      "The lines pass through the centre because at these two angles the rod is parallel to the field, and each force is also parallel to the field, so the force on each ball lies along the rod itself.",
      "A force along the rod cannot turn it because in a turn each ball moves at right angles to the rod, and a force has no effect on motion at right angles to itself.",
      "Each ball moves at right angles to the rod because the rod keeps it at the fixed distance d/2 from the centre, so its path is a circle, and a tiny step along a circle is at right angles to the radius.",
      "It is at right angles because a tiny step with any part along the radius would take the ball nearer to the centre or farther from it, and then it would no longer be on the circle.",
      root="math"),
  why("Why is lined-up (φ = 0) a stable position but reversed (φ = 180°) an unstable one, though the torque is zero in both?",
      "Because the torque always turns the dipole toward φ = 0, so a small tilt away from 0 is undone, while a small tilt away from 180° is made larger.",
      "It turns it toward φ = 0 because the dipole's energy in the field, U = −qEd cos φ, is lowest there, and the torque acts in the direction in which the energy falls.",
      "U is lowest at φ = 0 because there +q is as far along the field, and −q as far back against it, as the rod allows, so the field has no more work left to do.",
      f"Compared with φ = 180°, each ball has been moved a distance d in the direction it is pushed, so the field has done work 2qEd = {sci(U_flip)} J, and that is how much lower the energy is.",
      "The work is simply force × distance because the force qE on each ball is the same all the way, and only the movement along the force counts.",
      root="def-work-energy")],
 # 5
 [why("Why does the force on the nearer charge win?",
      f"Because the field of Q is stronger at the nearer ball ({sci(E_near)} N/C) than at the farther one ({sci(E_farr)} N/C), and the two balls have charges of equal size.",
      "The field is stronger nearer to Q because the field of a point charge falls off as 1/(distance)².",
      "It falls as 1/(distance)² because the same total flux (the number of field lines, in the usual picture) passes, evenly spread, through every sphere centred on Q, and a sphere's area grows as (distance)², so the lines thin out in that proportion.",
      "The same flux passes through every such sphere because field lines begin and end only on charges, and there is no charge in the space between one sphere and the next (the dipole's own field is counted separately).",
      "Field lines begin and end only on charges because that is what Gauss's law says.",
      root="maxwell"),
  why("Why must Q be negative?",
      "Because the winning force, the one on the nearer charge +q, has to be an attraction, and a positive charge is attracted only by a negative one.",
      "It has to be an attraction because the dipole starts to accelerate toward Q, so the net force points toward Q, and the net force always points the way the bigger of the two forces does.",
      "It points the way of the bigger force because the two forces pull in opposite directions along one line, so adding them means taking the smaller from the bigger.",
      "They are in opposite directions because +q and −q answer to the same Q with opposite signs: one is attracted and the other is repelled.",
      "That unlike signs attract and like signs repel is what experiments on charged bodies show; it is part of the electric force law.",
      root="coulomb"),
  why("Why does Q not turn the dipole when they lie on one line?",
      "Because both forces act along the rod, so their lines pass through its centre and the lever arm is zero.",
      "They act along the rod because the force between two resting point charges acts along the line joining them, and Q, +q and −q are all on one line.",
      "It acts along the joining line because any sideways part would have to point to one particular side of that line.",
      "No side can be preferred because two points at rest have nothing that marks one side: turn the pair about its joining line and it looks exactly the same.",
      "An arrangement that looks the same after turning must have the same force after turning, because the laws of physics do not prefer any direction, and only a force along the line is unchanged by that turn.",
      root="space-symmetry")],
 # 6
 [why("Why can we find the net force by simply adding two Coulomb forces?",
      "Because the force from Q on one ball is the same whether or not the other ball is there (and the forces of the balls on each other cancel in the total).",
      "It is the same because that force is the ball's charge × the field Q makes at its place, and the other ball does not change the field Q makes.",
      "It does not change it because Q is a fixed point charge, and the field each charge makes is just added to the fields of the others, without altering them.",
      "Fields just add because the equations that govern them are linear: if two sets of charges each give a field that fits the equations, then the sum of the two fields fits the equations for both sets together.",
      "We trust that the equations are linear because experiments agree with it: in empty space, for example, two beams of light cross without disturbing each other.",
      root="superposition"),
  why("Why is there a minus sign in front of the second force?",
      "Because the second force acts on the far charge, which is −q, so it is kQ × (−q) ÷ (r+d)².",
      "We may put the charge in with its sign because, measured along our axis, k × (product of the two charges) ÷ (distance)² then gives the direction by itself: plus for a push away from Q, minus for a pull toward it.",
      "Plus means away from Q because we let +x point from Q to the dipole, and both balls are on that side of Q.",
      "The sign of the product fits the direction because it is plus for two charges of the same sign and minus for opposite signs, just as like charges repel and unlike charges attract.",
      "That charges behave in this way, with two kinds whose effects cancel like plus and minus numbers, is what experiments show.",
      root="coulomb"),
  why(f"Why is the net force only about {pc(abs(F) / abs(f_near), 3)} of the pull on +q alone?",
      f"Because the push on −q ({sci(Fp)} N) cancels {pc(1 - drop_frac, 3)} of the pull on +q ({sci(abs(f_near))} N), and 100% − {pc(1 - drop_frac, 3)} = {pc(drop_frac, 3)}.",
      f"The push is {pc(1 - drop_frac, 3)} of the pull because the two charges have equal size but −q is {sig(1 + u)} times as far from Q ({s((r + d) * 100)} cm against {s(r * 100)} cm), and 1 ÷ {sig(1 + u)}² = {s(1 - drop_frac)}.",
      "The ratio of distances is squared because the force on a given charge goes as 1/(distance)².",
      "It goes as 1/(distance)² because the field of a point charge spreads evenly over spheres around it, and the area of a sphere grows as (distance)².",
      "That the field thins out in just this way, with an exponent of 2 and not 1.9 or 2.1, is what experiments on the electric force find, with extreme precision.",
      root="coulomb")],
 # 7
 [why("Why do we divide the net force by the whole mass m?",
      "Because the two balls and the rod move together with one and the same acceleration, so the net outside force has to accelerate all of the mass.",
      "They share one acceleration because the rod keeps the distance between the balls fixed at d and, with both forces along the rod, nothing makes it turn.",
      "The rod keeps the distance fixed because, as soon as the balls try to move apart, it stretches very slightly and pulls them back.",
      "It pulls back because stretching moves its atoms away from the spacing at which the forces between them balance.",
      "There is such a balanced spacing because the atoms attract when slightly too far apart and repel when squeezed, through electric forces between their electrons and nuclei obeying quantum mechanics.",
      root="contact-em"),
  why("Why is this only the initial acceleration?",
      f"Because the acceleration depends on the distance r, and r shrinks as soon as the dipole moves; at r = {s(r_close * 100)} cm it would already be {s(A_close)} m/s².",
      "It is larger closer in because the two forces, one on each ball, then differ by more.",
      "They differ by more because the curve 1/r², which sets both forces, is steeper at small r, so the same separation d makes a bigger difference.",
      "It is steeper there because its slope is −2/r³, which grows in size as r shrinks.",
      "The slope is −2/r³ because stepping from r to r + h changes 1/r² by −(2rh + h²)/(r²(r + h)²), and dividing by h and letting h shrink to zero leaves −2r/r⁴.",
      root="math-calculus"),
  why("Why does the minus sign of a mean 'toward Q'?",
      "Because a comes out negative, and a negative value means the direction opposite to +x, which is from the dipole back to Q.",
      "It comes out negative because Q is negative, while q and the bracket 1/r² − 1/(r+d)² are positive.",
      "The bracket is positive because the term with the plus sign belongs to the nearer ball, and the smaller distance gives the larger 1/(distance)².",
      "The nearer ball's term has the plus sign because each term carries the sign of its own ball's charge, +q for the near one and −q for the far one, and a product of charges that is positive (a repulsion) counts as a force along +x.",
      "A repulsion counts as +x because it drives a ball away from Q, and away from Q is the direction we chose to label +x; with the opposite choice every sign would flip, and the dipole would still move toward Q.",
      root="def-coordinates")],
 # 8
 [why("Why does the difference 1/r² − 1/(r+d)² become 2d/r³ when r is much bigger than d?",
      "Because over the short distance d the curve 1/r² is nearly a straight line, so going out by d changes it by nearly slope × d = −2d/r³; the near value minus the far value is then +2d/r³.",
      "The curve is nearly straight there because its slope, −2/r³, hardly changes between r and r + d.",
      "The slope hardly changes because it goes as 1/(distance)³, and the distance itself changes only by the small fraction d/r.",
      "The slope goes as 1/(distance)³ because the rate of change of rⁿ is n·rⁿ⁻¹, with n = −2 here.",
      "That rule comes from taking the change in rⁿ over a small step, dividing by the step, and letting the step shrink to zero, which is what a rate of change means.",
      root="math-calculus"),
  why(f"Why is the far-away formula too big here, by {pc(over - 1)}?",
      f"Because (approximate ÷ exact) works out as (1 + d/r)² ÷ (1 + d/2r), with all charges and masses cancelled, and with d/r = {s(u)} that is {sig((1 + u) ** 2)} ÷ {sig(1 + u / 2)} = {s(over)}.",
      "The ratio is bigger than 1 because the approximation uses the slope of 1/r² at the near ball for the whole length of the rod, and that is where the curve is steepest.",
      f"It is steepest there because the slope goes as 1/(distance)³, so it weakens along the rod: at the far ball, {sig(1 + u)} times as far away, it is only 1/{sig(1 + u)}³ = {s(slope_ratio)} of its near value.",
      "The slope goes as 1/(distance)³ because a tiny step h outward lowers 1/r² by 2rh/r⁴ = 2h/r³, and the slope is that change divided by h.",
      "The change is 2rh/r⁴ because (r + h)² = r² + 2rh + h², where h² becomes negligible as h shrinks, so 1/r² − 1/(r + h)² = (2rh + h²) ÷ (r²(r + h)²) tends to 2rh ÷ r⁴.",
      root="math-calculus"),
  why("Why does the pull on a distant dipole fall off as 1/r³, faster than the pull on a single charge?",
      "Because it is the difference between two 1/r² forces that nearly cancel, and that difference is the pull on one charge times a factor of about 2d/r (for r much bigger than d), which itself shrinks with distance.",
      "The forces nearly cancel because the dipole's total charge is +q − q = 0, so only the separation of the charges is left to give a force.",
      "The separation gives a factor of about 2d/r because going a small fraction d/r farther out lowers 1/r² by about twice that fraction.",
      "It is twice the fraction because distance appears squared: (1 + x)² = 1 + 2x + x², and for small x the x² is negligible.",
      "(1 + x)² has the 2x because multiplying out (1 + x)(1 + x) gives one x from each bracket.",
      root="math")],
]
_W = iter(W)
def step_w(*a_, **k_):
    return step(*a_, whys=next(_W), **k_)

steps = [
 step_w("Picture the dipole and name the angle",
  f"A dipole is two small balls with opposite charges, [[+q|given]] and [[−q|given]] (q = {s(q * 1e9)} nC), held [[d = {s(d * 100)} cm|given]] apart by a light rod. We draw an arrow [[from −q to +q|law]]. In a uniform field [[E = {sci(E)} N/C|given]], only one thing about how the dipole is placed matters: the [[angle φ]] between that arrow and the field.",
  r"\hl{\varphi} = \text{angle between the arrow } (-q\to+q) \text{ and } \vec E, \qquad \given{q = " + s(q * 1e9) + r"\ \text{nC}}, \ \given{d = " + s(d * 100) + r"\ \text{cm}}",
  what_if=[("If we drew the arrow from +q to −q instead", f"an angle of {sig(phi)}° would be called {sig(180 - phi)}°. The dipole would behave the same; only the label changes. Pointing it toward +q is the usual convention in physics."),
           (f"If the charges were twice as far apart ({s(2 * d * 100)} cm)", f"the product qd, called the dipole moment, would double from {sci(p)} to {sci(2 * p)} C·m, and so would the torque at every angle.")],
  measure=["Before the balls go on the rod, lower each one on an insulating thread deep into a metal cup (a Faraday cup) connected to an electrometer set to coulombs, without touching the cup: the meter reads the ball's charge, sign included, and the ball keeps it.",
           "Measure d between the ball centres with calipers: read outside edge to outside edge, then subtract one ball diameter (for equal balls).",
           "Photograph the dipole with the camera looking straight down on the plane in which it turns, next to a line marking the field direction, and read φ with a protractor."],
  note="We treat the balls as points and the rod as rigid and uncharged. The MIT problem uses letters only; every number here is our example, chosen so that air would not spark."),

 step_w("The net force in a uniform field",
  f"The field pushes +q [[along E|law]] with qE = {sci(F1)} N, and pushes −q [[against E|law]] with exactly the same strength. Add the two arrows and they [[cancel: the net force is zero|unknown]], at every angle φ.",
  r"\law{\vec F = q\vec E}: \quad \vec F_{+} + \vec F_{-} = q\vec E + (-q)\vec E = \unknown{0}",
  what_if=[(f"If the charges were unequal, +{s(q2 * 1e9)} nC and −{s(q * 1e9)} nC", f"the forces would no longer cancel: a net force of {sci(F_un)} N along E would be left, the field acting on the leftover {s((q2 - q) * 1e9)} nC."),
           ("If the field were doubled", f"each force would double to {sci(2 * F1)} N, but the net force would still be exactly zero."),
           ("If the field were stronger at one ball than at the other", "the forces would not cancel. That is exactly what happens near a point charge, in step 5.")],
  measure=["Hang the dipole level, by its middle, from a long insulating thread between two large upright charged plates: the thread stays vertical, showing no sideways net force, even while the dipole turns.",
           f"Make the field with parallel plates {s(gap * 100)} cm apart: a high-voltage probe and voltmeter read the potential difference between them, {s(V_plates / 1000)} kV here, and E = voltage ÷ gap = {sci(E)} V/m (the same as N/C).",
           f"Replace the dipole by a single ball of charge q and known weight W on the thread: it hangs at an angle with tan(angle) = qE/W, which gives the single force {sci(F1)} N."],
  note="Exactly zero only for a truly uniform field and exactly opposite charges. Near the edges of real plates the field varies and a small force appears. The plates must also be large and far enough away that the dipole hardly disturbs their charge."),

 step_w("The net torque: the field turns the dipole",
  f"The two forces do not act at the same place, so together they [[turn|law]] the dipole. Measured from its centre, each force has a lever arm [[(d/2) sin φ]], and both turn it the [[same way|warn]]: toward lining up with E. Two equal contributions add to [[τ = qEd sin φ|unknown]]. At φ = {sig(phi)}° that is {sci(tau30)} N·m.",
  r"\tau = 2\times \law{qE}\cdot\hl{\tfrac{d}{2}\sin\varphi} = \unknown{qEd\,\sin\varphi} \;\;(= " + tex(tau30) + r"\ \text{N}{\cdot}\text{m at } " + sig(phi) + r"^\circ)",
  what_if=[(f"If we counted only one ball's force", f"we would get half the true torque, {sci(tau30 / 2)} N·m: −q is pushed the other way, but it also sits on the other side of the centre, so it helps."),
           (f"If we took the whole length d as each lever arm, forgetting sin φ and the ½", f"we would get {sci(2 * F1 * d)} N·m at {sig(phi)}°, which is {sig(2 * F1 * d / tau30)} times too big. The true lever arm there is only {s(arm * 100)} cm."),
           ("If we measured the torque about one of the balls instead of the centre", f"that ball's lever arm would be 0 and the other's would be d sin φ = {s(2 * arm * 100)} cm, giving the same {sci(tau30)} N·m.")],
  measure=["Hang the dipole at its centre from a thin torsion fibre and turn the fibre's top until the dipole is held at angle φ: the torque equals the fibre's stiffness (known beforehand, in N·m per radian) × its twist. The twist is how far the top has been turned minus how far the dipole has turned, both counted from their positions with the field off.",
           f"Let the dipole swing through small angles about the field direction on a fibre too soft to matter, and time the swings: period T = 2π√(I/(qEd)), with I its moment of inertia. With {s(m * 1000)} g in all, split equally between the two balls (taken as points), T would be {s(T_swing)} s.",
           "Compute it as qEd sin φ from separate readings: charge from an electrometer, d from calipers, E from plate voltage ÷ plate gap, and φ from a photograph."],
  note="Written with arrows: τ = p × E, where p = qd points from −q to +q. Whether that points into or out of the page depends on which side the dipole leans; MIT's 'out of the page' is for its own sketch."),

 step_w("How the torque depends on the angle",
  f"The torque is [[largest at φ = 90°|unknown]], {sci(tau90)} N·m, when the rod lies straight across the field. It is [[zero at φ = 0° and 180°|unknown]], where both forces act along the rod. But these differ: lined up (0°) is [[stable|law]], reversed (180°) is [[unstable|warn]].",
  r"\tau(0^\circ)=0,\quad \tau(" + sig(phi) + r"^\circ)=" + tex(tau30) + r",\quad \hl{\tau(90^\circ)=qEd=" + tex(tau90) + r"\ \text{N}{\cdot}\text{m}},\quad \tau(180^\circ)=0",
  what_if=[(f"If the dipole were at {sig(180 - phi)}° instead of {sig(phi)}°", f"the torque would be the same size, {sci(tau(180 - phi))} N·m, since sin {sig(180 - phi)}° = sin {sig(phi)}°. It would still turn toward 0°, with much farther to go."),
           (f"If the dipole were turned from 0° to 180° by hand, slowly", f"you would have to do 2qEd = {sci(U_flip)} J of work; the field would give it back when the dipole flipped home."),
           ("If φ were 1° away from 180°", f"the torque would be only {sci(tau(179))} N·m, but it pushes the dipole away from 180°, so the tilt grows and it swings over.")],
  measure=[f"Use the torsion-fibre set-up at several angles and plot torque against sin φ: the points should fall on a straight line through zero, whose slope is qEd. Beyond 90° the fibre must be stiffer than qEd = {sci(p * E)} N·m per radian, or the dipole can flip away from the angle you set.",
           "Hang the dipole on a very soft fibre, release it at rest from different angles and film it from above: it always starts turning toward the field direction, never away.",
           f"Look for the two balance directions: placed exactly at 180° it stays only until a tiny disturbance, while at 0° it returns after a nudge."],
  note="With no friction the dipole would swing back and forth through φ = 0 for ever; air drag and losses in the fibre make it settle there."),

 step_w("Near a point charge: what sign is Q?",
  f"Now the dipole sits near a fixed point charge Q, with [[+q nearer, at r = {s(r * 100)} cm|given]], and −q at r + d = {s((r + d) * 100)} cm, all in one line. Q's field is [[stronger at the nearer ball]], so the force on +q wins. The dipole is seen to accelerate [[toward Q|given]], so +q must be attracted: [[Q is negative|unknown]].",
  r"\law{E_Q \propto \frac{1}{\text{distance}^2}} \;\Rightarrow\; |F_{+q}| > |F_{-q}|, \qquad \text{net force toward } Q \;\Rightarrow\; \unknown{Q < 0}",
  what_if=[("If Q were positive, with +q still nearer", f"+q would be repelled more strongly than −q is attracted, and the dipole would accelerate away from Q, with the same size of acceleration."),
           ("If −q were the nearer ball and the dipole still accelerated toward Q", "Q would have to be positive, because then the winning force is the one on −q."),
           ("If a dipole free to turn were released near any Q", "it would tend to turn its unlike charge toward Q, and when it has lined up that way it is always pulled in. So this attraction needs no luck with the sign of Q.")],
  measure=["Touch Q's sphere with a small metal-coated ball on an insulating handle, lower that ball into a Faraday cup on an electrometer, and read the sign of the transferred charge.",
           "Bring a ball of known positive charge near Q on an insulating thread: if it swings toward Q more than it does toward an uncharged sphere of the same size, Q is negative (a plain weak attraction is not proof, since neutral metal also attracts).",
           "Hang the dipole with +q nearer Q, each ball on a pair of threads spread sideways in a V, so that it can swing toward or away from Q but cannot turn round; then film which way it moves when Q is charged. On a single thread the test fails: the dipole can turn, and it would end up being attracted whatever the sign of Q."],
  note="This assumes that Q is the only thing pushing or pulling the dipole along this line, and that +q really is the nearer charge. MIT's solution also finds Q negative."),

 step_w("Add the two Coulomb forces",
  f"Measure positions from Q, with [[+x pointing from Q to the dipole|law]]. Take [[Q = {s(Q * 1e9)} nC|given]]. It pulls +q toward itself with [[{sci(abs(f_near))} N]] and pushes −q away with [[{sci(Fp)} N]]. The difference is the net force: [[{sci(abs(F))} N toward Q|unknown]].",
  r"F = \law{\frac{kqQ}{r^2}} - \law{\frac{kqQ}{(r+d)^2}} = \hl{kqQ\left(\frac{1}{r^2}-\frac{1}{(r+d)^2}\right)} = " + tex(F) + r"\ \text{N}",
  what_if=[("If we ignored −q because it is farther away", f"we would get {sci(abs(f_near))} N, {s(abs(f_near) / abs(F))} times the true net force. The far charge cancels most of the pull."),
           (f"If the balls were {s(2 * d * 100)} cm apart instead of {s(d * 100)} cm, with +q still at {s(r * 100)} cm", f"the net force would grow to {sci(A_2d * m)} N, because −q would be farther away and cancel less of the pull."),
           ("If d shrank to zero", "the two forces would cancel completely and the net force would be 0: a single point with no net charge and no separated charges feels no force.")],
  measure=[f"Stand the dipole upright, +q on top, on a tall insulating stand on a precision balance, with Q fixed above it: turning Q on lowers the reading by {s(mg_eq, 2)} mg-equivalent (force ÷ g). The balance needs a grounded metal screen, well below the dipole, or Q pulls on it too; and the small change seen with the balls uncharged (Q's weak pull on the neutral stand) must be subtracted.",
           f"Measure each force separately: put a single charged ball in the same set-up, first +q at distance r (the reading drops by {s(mg_near)} mg) and then −q at r + d (it rises by {s(mg_far)} mg). The net pull is the drop minus the rise.",
           "Measure r and d with a ruler from centre to centre, the two charges with a Faraday cup and electrometer, and compute the force from Coulomb's law."],
  note=f"Coulomb's law in this form is for point charges in vacuum; air changes it by less than 0.1%. Q could be a metal sphere of radius {s(rQ * 100)} cm, far from other objects, at {s(V_Q / 1000)} kV; the dipole would shift the sphere's charge a little, which changes the force by less than 0.1%."),

 step_w("Newton's second law gives the acceleration",
  f"The rod makes both balls move together, so the net force accelerates the [[whole mass m = {s(m * 1000)} g|given]]. Dividing: [[a = {s(A, 3)} m/s², toward Q|unknown]]. This is the acceleration [[at the first moment|warn]]; it grows as the dipole gets closer.",
  r"\law{F = ma} \;\Rightarrow\; \unknown{a = \frac{kqQ}{m}\left(\frac{1}{r^2}-\frac{1}{(r+d)^2}\right)} = " + s(a).replace("\u2212", "-") + r"\ \text{m/s}^2 \;\;(\text{minus: toward } Q)",
  what_if=[(f"If the dipole were twice as heavy ({s(2 * m * 1000)} g)", f"the same force would give half the acceleration, {s(A / 2)} m/s²."),
           (f"If it started at r = {s(r_close * 100)} cm", f"the acceleration would be {s(A_close)} m/s², {s(A_close / A)} times as large, though it is only {s((r - r_close) * 100)} cm closer."),
           ("If we divided by the mass of one ball only", f"taking half of m we would get {s(2 * A)} m/s², twice the true value: the rod makes the force move both balls.")],
  measure=[f"Hang the dipole level on two parallel insulating threads {s(Lth)} m long, pointing at Q, and let it settle with +q at distance r from Q: it hangs {s(shift * 1000, 2)} mm to the side. Then a = g × tan(thread angle), here {s(hang, 2)}°.",
           "Weigh the dipole, uncharged, on a balance to get m, measure the force as in step 6, and divide.",
           f"Hang it on the same threads, hold it so that they are vertical and +q is at distance r from Q, let go, and film it close up with a high-speed camera: plotted against time², the distance moved starts as a straight line with slope a/2. Use only about the first {s(x_film * 1000, 1)} mm ({s(t_film, 2)} s), because by then the tilting threads already cancel {pc(pull_back, 1)} of the pull."],
  note=f"Gravity is left out: the threads (or another support) balance it, and it has no part along the level line to Q. Air drag is zero at the first moment, because the dipole starts from rest. The electric acceleration is only about {s(A / g, 1)} of g. MIT's solution has the same expression; the sign in front depends on which way the x-axis points and on whether Q stands for the signed charge or its size."),

 step_w("Far away: a simpler formula, and its limit",
  f"When Q is [[much farther away than the dipole is long|warn]] (r ≫ d), the difference of the two terms becomes very nearly [[2d/r³|law]], giving [[a ≈ 2kq|Q|d/(mr³)|unknown]]. For our numbers it gives {s(approx)} m/s², which is [[{pc(over - 1)} too big|warn]], because {s(d * 100)} cm is not small next to {s(r * 100)} cm. At r = {s(r_far)} m the error is only {pc(Apx(r_far) / Aof(r_far) - 1)}.",
  r"\frac{1}{r^2}-\frac{1}{(r+d)^2} \approx \frac{2d}{r^3} \;\;(r\gg d) \;\Rightarrow\; \unknown{|a| \approx \frac{2kq|Q|\,d}{m\,r^3}}",
  what_if=[(f"If r were doubled to {s(2 * r * 100)} cm", f"the exact acceleration would fall to {s(A_2r)} m/s², {s(A / A_2r)} times smaller. The far-away formula predicts 8 times smaller; a single charge would lose only a factor of 4."),
           ("If you wanted the simple formula to be within 1%", f"you would need r of at least {s(r1pc)} m, about {s(r1pc / d)} times d."),
           ("If we rounded 1/(r+d)² all the way down to 1/r²", "we would get zero force. The first correction, 2d/r³, is what gives nearly the whole effect far away, so it must be kept.")],
  measure=[f"Measure the force with the balance of step 6 at several distances and plot it against r on paper with logarithmic scales on both axes. Between {s(r * 100)} and {s(2 * r * 100)} cm our dipole gives an average slope of {s(slope_ll)}, and the slope gets closer to −3 farther out; a single charge gives −2. (At {s(2 * r * 100)} cm the change is only about {s(A_2r * m / g * 1e6, 2)} mg, so a balance that reads 0.01 mg is needed.)",
           f"Compare the two formulas at one distance with the hanging dipole: at r = {s(r * 100)} cm the far-away formula predicts a shift of {s(Lth * math.sin(math.atan(approx / g)) * 1000, 2)} mm on {s(Lth)} m threads, the exact one {s(shift * 1000, 2)} mm. (r is the distance after the dipole has settled.)"],
  note="Use the exact formula whenever d is not tiny compared with r. MIT's solution gives both the exact difference and this approximation."),
]

exercise(
 "29-dipole-in-a-field", 29, "Why a field turns a dipole, and a charge pulls it in", "Electric dipole: force, torque and attraction to a point charge",
 "8.02X Spring 2005, Problem Set 2, Problem 3",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/6f2ae0f49725bc048955254e222f4928_802x_05_pset2.pdf",
 "Two small charges, +q and −q, are fixed a distance d apart, forming an electric dipole. First put it in a uniform electric field: what total force and what total torque does it feel, for each angle between the dipole and the field? Then put it near a fixed point charge Q, lined up so that +q is at distance r from Q and −q is at distance r + d. It starts to accelerate toward Q. What sign does Q have, and, if the dipole's total mass is m, how big is that first acceleration?",
 [("q", "size of each charge of the dipole", f"{s(q * 1e9)} nC (our example)"),
  ("d", "distance between the two charges", f"{s(d * 100)} cm (our example)"),
  ("E", "uniform field (steps 1–4)", f"{sci(E)} N/C (our example)"),
  ("Q", "fixed point charge (steps 5–8); its sign is to be found", f"{s(abs(Q) * 1e9)} nC in size (our example)"),
  ("r", "distance from Q to +q", f"{s(r * 100)} cm (our example)"),
  ("m", "total mass of the dipole", f"{s(m * 1000)} g (our example)"),
  ("k", "constant in Coulomb's law", f"{sci(k)} N·m²/C²")],
 steps,
 r"F_{\text{uniform}} = 0,\quad \tau = qEd\sin\varphi;\qquad Q<0,\quad |a| = \frac{kq|Q|}{m}\left(\frac{1}{r^2}-\frac{1}{(r+d)^2}\right) \approx \frac{2kq|Q|d}{m r^3}\ (r\gg d),\ \text{toward } Q",
 "MIT's solution finds equal and opposite forces, so no net force, a torque of size qdE times the sine of the angle, a negative Q, and for the acceleration the difference of the two Coulomb terms divided by m, simplified for r much larger than d to 2kqQd/(mr³) in size. Our results agree. The numbers, the stability of the two balance directions and the test of how good the far-away formula is are our additions.",
 course="8.02", verified="official",
)
