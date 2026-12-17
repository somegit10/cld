import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 1, Problem 3.
# Q0 > 0 sits at x = 0, Q1 > 0 at x = x1 > 0. (a) Where can a third positive
# charge Q2 go so that the net force on Q0 is zero? Give two examples.
# (b) What happens if Q0 is nudged a little along the axis and released?
# MIT's solution: Q2 = Q1 at x2 = -x1, or Q2 = 4 Q1 at x2 = -2 x1; in general
# Q1/Q2 = (x1/x2)^2 with x2 < 0. (b) the nearer charge pushes harder, so Q0 is
# pushed back and oscillates about x = 0.
# The numbers below are ours (MIT's problem is symbolic).
# ---------------------------------------------------------------------------
k = 8.9875517923e9      # Coulomb constant, N m^2/C^2
Q0 = 10e-9              # C  (our example)
Q1 = 50e-9              # C  (our example)
x1 = 0.10               # m  (our example)
m = 0.50e-3             # kg, mass of the bead carrying Q0 (our example, for part b)
dx = 2e-3               # m, the nudge (our example)

nC = lambda q: q * 1e9
mN = lambda f: f * 1e3


def force_on_Q0(x, charges):
    """Net x-force on Q0 at position x from point charges [(Q, xpos)], exact Coulomb's law on a line."""
    F = 0.0
    for Q, xq in charges:
        r = x - xq                       # vector from the source charge to Q0 (1D)
        F += k * Q0 * Q * r / abs(r) ** 3
    return F


# Step 1: force from Q1 alone
F1 = force_on_Q0(0.0, [(Q1, x1)])
check(F1, -k * Q0 * Q1 / x1 ** 2, "F1 points to -x with size kQ0Q1/x1^2")

# Steps 4-5: two balancing placements and the general rule Q2 = Q1 (x2/x1)^2
ex1 = (Q1, -x1)
ex2 = (4 * Q1, -2 * x1)
Fnet1 = force_on_Q0(0.0, [(Q1, x1), ex1])
Fnet2 = force_on_Q0(0.0, [(Q1, x1), ex2])
check(Fnet1 / abs(F1) + 1.0, 1.0, "example 1 balances")
check(Fnet2 / abs(F1) + 1.0, 1.0, "example 2 balances")
F2_ex1 = force_on_Q0(0.0, [ex1]); F2_ex2 = force_on_Q0(0.0, [ex2])
check(F2_ex1, -F1, "Q2 push equals Q1 push (ex1)"); check(F2_ex2, -F1, "Q2 push equals Q1 push (ex2)")
# a third family member, for what-ifs: x2 = -x1/2 needs Q2 = Q1/4
ex3 = (Q1 / 4, -x1 / 2)
check(force_on_Q0(0.0, [(Q1, x1), ex3]) / abs(F1) + 1, 1.0, "x2 = -x1/2, Q2 = Q1/4 balances")
# wrong side: same Q1 at +x1 again would double the push
F_wrong = force_on_Q0(0.0, [(Q1, x1), (Q1, 2 * x1)])
# a mistaken linear rule Q2/Q1 = |x2|/x1: Q2 = 2 Q1 at -2 x1 leaves a net force
F_linear_mistake = force_on_Q0(0.0, [(Q1, x1), (2 * Q1, -2 * x1)])
check(F_linear_mistake, F1 / 2, "linear-rule mistake leaves half of F1 unbalanced")

# Step 6: nudge by dx (example 1)
Fn1_Q1 = force_on_Q0(dx, [(Q1, x1)])
Fn1_Q2 = force_on_Q0(dx, [ex1])
Fnudge1 = Fn1_Q1 + Fn1_Q2
assert Fnudge1 < 0, "restoring force must point back toward x = 0"
Fnudge2 = force_on_Q0(dx, [(Q1, x1), ex2])
Fnudge_neg = force_on_Q0(-dx, [(Q1, x1), ex1])
assert Fnudge_neg > 0

# Step 7: effective spring constant  k_eff = 2 k Q0 (Q1/x1^3 + Q2/|x2|^3)
keff = lambda Q2, d2: 2 * k * Q0 * (Q1 / x1 ** 3 + Q2 / d2 ** 3)
keff1 = keff(Q1, x1)
keff2 = keff(4 * Q1, 2 * x1)
check(keff1, 4 * k * Q0 * Q1 / x1 ** 3, "keff example 1 = 4kQ0Q1/x1^3")
check(keff2, 3 * k * Q0 * Q1 / x1 ** 3, "keff example 2 = 3kQ0Q1/x1^3")
h = 1e-7  # independent route: numerical derivative of the exact force
check(-(force_on_Q0(h, [(Q1, x1), ex1]) - force_on_Q0(-h, [(Q1, x1), ex1])) / (2 * h), keff1, "keff1 numeric", rel=1e-6)
check(-(force_on_Q0(h, [(Q1, x1), ex2]) - force_on_Q0(-h, [(Q1, x1), ex2])) / (2 * h), keff2, "keff2 numeric", rel=1e-6)
lin1 = -keff1 * dx
lin_err = abs(Fnudge1 - lin1) / abs(Fnudge1)

# Step 8: period of small oscillations
T1 = 2 * math.pi * math.sqrt(m / keff1)
T2 = 2 * math.pi * math.sqrt(m / keff2)
T1_4m = 2 * math.pi * math.sqrt(4 * m / keff1)
T1_2Q0 = 2 * math.pi * math.sqrt(m / (2 * keff1))


def simulate_period(charges, A, n_half=4):
    """Velocity-Verlet with the exact Coulomb force; period from successive downward crossings of x = 0."""
    dt = 1e-5
    x, v, t = A, 0.0, 0.0
    a = force_on_Q0(x, charges) / m
    crossings = []
    while len(crossings) < n_half:
        x_old = x
        x += v * dt + 0.5 * a * dt * dt
        a_new = force_on_Q0(x, charges) / m
        v += 0.5 * (a + a_new) * dt
        a = a_new
        t += dt
        if x_old > 0 >= x:
            crossings.append(t - dt * x / (x - x_old))  # linear interpolation of the crossing time
    return (crossings[-1] - crossings[0]) / (n_half - 1)


check(simulate_period([(Q1, x1), ex1], 1e-4), T1, "small-amplitude period (ex1) by simulation", rel=1e-3)
check(simulate_period([(Q1, x1), ex2], 1e-4), T2, "small-amplitude period (ex2) by simulation", rel=1e-3)
T_big = simulate_period([(Q1, x1), ex1], 0.03)  # 3 cm swing: not small any more
T_nudge = simulate_period([(Q1, x1), ex1], dx)
check(T_nudge, T1, "2 mm nudge is small enough", rel=2e-3)
# sideways instability (Earnshaw): a small y-displacement in example 1 gives an outward force
yy = dx
Fy_side = sum(k * Q0 * Q * yy / (xq ** 2 + yy ** 2) ** 1.5 for Q, xq in [(Q1, x1), ex1])
assert Fy_side > 0
check(Fy_side, 2 * k * Q0 * Q1 * yy / (x1 ** 2 + yy ** 2) ** 1.5, "sideways force formula")
# independent route (Laplace / Earnshaw): the sideways 'anti-stiffness' must be exactly k_eff/2,
# so that the stiffnesses in x, y, z add to zero. Numerical derivative of the exact sideways force:
Fy_of = lambda y: sum(k * Q0 * Q * y / (xq ** 2 + y ** 2) ** 1.5 for Q, xq in [(Q1, x1), ex1])
check((Fy_of(h) - Fy_of(-h)) / (2 * h), keff1 / 2, "sideways anti-stiffness = k_eff/2 (Laplace)", rel=1e-6)
a_nudge = abs(Fnudge1) / m             # initial acceleration back toward 0
# realism: air breaks down near ~3 MV/m, so a sphere holding Q needs radius >= sqrt(kQ/E_bd)
E_bd = 3e6
R_min = lambda Q: math.sqrt(k * Q / E_bd)

fN = lambda f: sig(mN(f), 3) + " mN"
s_F1 = fN(abs(F1))

W = [
 # Step 1
 [why("Why does Q₁ push Q₀ toward negative x?",
      "Because Q₁ repels Q₀, and Q₁ sits on the positive side of Q₀, so 'away from Q₁' means toward −x.",
      "Q₁ repels Q₀ because both charges are positive, and charges of the same sign repel.",
      "That like charges repel is part of Coulomb's law: the force is proportional to Q₀·Q₁, and a positive product means a push apart.",
      "The force acts along the line joining the two charges because two point charges pick out only one direction, the line between them; a point charge has no built-in direction of its own.",
      "Nothing else can tilt the force off that line because space itself has no preferred direction: turning the pair about the line joining them changes nothing, so the force cannot lean toward any one side.",
      root="space-symmetry"),
  why(f"Why is the size of that push kQ₀Q₁/x₁² = {s_F1}?",
      f"Because Coulomb's law gives k × Q₀ × Q₁ ÷ (distance)², and the distance is x₁ = {sig(x1)} m: {sig(k / 1e9, 4)}×10⁹ × {sig(nC(Q0))}×10⁻⁹ × {sig(nC(Q1))}×10⁻⁹ ÷ {sig(x1 ** 2)} = {sig(abs(F1), 4)} N = {s_F1}.",
      "The force falls as 1/(distance)² because Q₁'s field has the same total amount (flux) through every sphere centred on Q₁, spread evenly over the sphere's area 4πr², so the strength at distance r is that fixed total ÷ 4πr².",
      "The total flux is the same for every such sphere because Gauss's law says the flux out of any closed surface depends only on the charge inside it, and every one of these spheres holds just Q₁.",
      "Gauss's law holds because electric field lines begin and end only on charges; in the empty space between the spheres no field line starts or stops.",
      "That field lines begin and end only on charge is one of Maxwell's equations; it is tested very precisely by finding no field inside a closed charged metal shell, which is exactly what a perfect 1/r² law predicts.",
      root="maxwell")],
 # Step 2
 [why("Why must Q₂ sit on the negative side of Q₀?",
      "Because Q₂ has to push Q₀ toward +x, to cancel Q₁'s push toward −x.",
      "A positive Q₂ repels the positive Q₀, so it pushes Q₀ directly away from wherever Q₂ is.",
      "'Away from Q₂' is the +x direction only if Q₂ is on the −x side of Q₀.",
      "If Q₂ were on the +x side (beyond or before Q₁), its push would point toward −x, adding to Q₁'s push instead of cancelling it.",
      "Forces in opposite directions can cancel, but two forces in the same direction only add, because the net force is the sum of the individual forces (superposition).",
      root="superposition"),
  why("Why is the net force simply the sum of the two separate Coulomb forces?",
      "Because each charge's force on Q₀ is the same whether or not the other charge is there.",
      "That is true because the electric field from Q₁ does not change when Q₂'s field is added on top of it.",
      "Fields simply add because Maxwell's equations are linear: if two fields each satisfy them, their sum does too.",
      "Linear equations mean doubling a cause doubles its effect and two causes give the sum of their effects; nothing in the equations makes one field bend or weaken another.",
      "This is the superposition principle, checked in every electrostatics experiment at everyday field strengths.",
      root="superposition")],
 # Step 3
 [why("Why does setting the two pushes equal give Q₂/x₂² = Q₁/x₁²?",
      "Because zero net force means Q₂'s push toward +x has the same size as Q₁'s push toward −x: k·Q₀·Q₂/x₂² = k·Q₀·Q₁/x₁² (distance |x₂| for Q₂; squaring removes the sign), and dividing both sides by the non-zero k·Q₀ leaves Q₂/x₂² = Q₁/x₁².",
      "The two sizes must be equal because two forces along one line in opposite directions add to (bigger − smaller), which is zero only when they are the same size.",
      "They combine that way because forces are arrows (vectors): what counts is the arrow sum, and a push of 3 units to the right plus 3 units to the left sums to nothing.",
      "Forces add as arrows because the bead's acceleration under several forces is found to be exactly the acceleration the arrow sum alone would give it.",
      "That a body responds only to the arrow sum of all forces on it, whatever produces them, is part of Newton's second law, F_net = ma, an experimental law.",
      root="newton2"),
  why("Why does the answer not depend on Q₀ at all?",
      "Because Q₀ appears as a factor in both forces, so it cancels when we set them equal: a balance that works for one Q₀ works for every Q₀.",
      "It is a factor in both because each force on Q₀ is Q₀ × (the electric field the other charge makes at x = 0), and that field does not depend on Q₀.",
      "A force can be written that way because the electric field at a point is defined as the force on a test charge there divided by that test charge.",
      "That ratio does not depend on the test charge because the force is exactly proportional to it: twice the test charge, twice the force.",
      "The force is proportional to each charge because Coulomb's law makes it k × (product of the two charges) ÷ (distance)².",
      root="coulomb")],
 # Step 4
 [why("Why does Q₂ = Q₁ at x₂ = −x₁ balance the forces?",
      "Because it obeys the rule Q₂/x₂² = Q₁/x₁² (here Q₁/(−x₁)² = Q₁/x₁²), so Q₂'s push has the same size as Q₁'s, and it points the opposite way, so the two add to zero.",
      "The sizes match because the same charge sits at the same distance: the distance from 0 to −x₁ is |0 − (−x₁)| = x₁, just like the distance from 0 to x₁.",
      "Only the distance matters, not which side the charge is on, because Coulomb's law depends only on the two charges and how far apart they are; the side only sets the direction of the push.",
      "Which side cannot change the size because space has no preferred direction: a charge a distance x₁ to the left is the same situation as one x₁ to the right, just turned around.",
      "That turning a setup around does not change how strongly things push is checked in experiments: an apparatus measures the same Coulomb force whichever way it is pointed.",
      root="space-symmetry"),
  why("Why is the mirror-image placement the obvious first guess?",
      "Because symmetry alone guarantees zero force, with no calculation: the setup can be turned so that it looks exactly the same, yet any x-force on Q₀ would be reversed.",
      "Turning the whole setup half a turn about a vertical axis through Q₀ swaps the two equal charges, so it looks exactly the same, but it turns a force along +x into one along −x.",
      "An unchanged setup must give an unchanged force, so the force must equal its own reverse, and the only force equal to its own reverse is zero.",
      "An unchanged setup must give an unchanged force because the force depends only on the charges and where they are, and those are the same after the turn.",
      "The turn itself cannot change anything because the laws of physics are the same in every direction; only the arrangement of the charges matters.",
      root="space-symmetry")],
 # Step 5
 [why("Why does a charge four times bigger at twice the distance also balance?",
      "Because the push gets 4 times stronger from the bigger charge and 4 times weaker from the doubled distance (Coulomb's 1/(distance)², and 2² = 4), and 4 ÷ 4 = 1.",
      "It gets 4 times stronger because a charge 4Q₁ acts like four Q₁-sized charges at the same spot, each pushing Q₀ as hard as one would alone.",
      "Each pushes as hard as it would alone because the electric fields of separate charges simply add, without any one weakening or bending another.",
      "Fields add that way because Maxwell's equations are linear: if two fields each satisfy them, their sum does too.",
      "Linear equations mean two causes give the sum of their effects; for electric fields in vacuum this is checked in every electrostatics experiment at everyday field strengths.",
      root="superposition"),
  why("Why is there a whole family of solutions rather than one?",
      "Because the balance gives one equation, Q₂/x₂² = Q₁/x₁², for two unknowns, Q₂ and x₂.",
      "One equation can fix one unknown once the other is chosen.",
      "So for each position x₂ < 0 we choose, there is exactly one charge, Q₂ = Q₁·(x₂/x₁)², that works.",
      "Each such pair is a valid answer, so there are infinitely many, one per position.",
      "That one equation leaves one free choice here is plain algebra: the rule can be rearranged to Q₂ = Q₁·(x₂/x₁)², which gives a value of Q₂ for every x₂ we pick, so the solutions form a whole curve of (x₂, Q₂) pairs, not a single point.",
      root="math")],
 # Step 6
 [why("Why does the nudged charge get pushed back toward x = 0?",
      "Because after the nudge to +Δx, Q₁'s push toward −x has grown and Q₂'s push toward +x has shrunk, so the −x push wins.",
      "Q₁'s push has grown because Q₀ is now closer to Q₁ (distance x₁ − Δx instead of x₁).",
      "Q₂'s push has shrunk because Q₀ is now farther from Q₂ (distance |x₂| + Δx).",
      f"Closer means stronger and farther means weaker because the Coulomb force falls as 1/(distance)²: going from {sig(x1 * 100)} cm to {sig((x1 - dx) * 100)} cm makes Q₁'s push {sig(((x1 / (x1 - dx)) ** 2 - 1) * 100, 2)}% bigger, and going to {sig((x1 + dx) * 100)} cm makes Q₂'s {sig((1 - (x1 / (x1 + dx)) ** 2) * 100, 2)}% smaller.",
      "The force weakens with distance because a charge's field spreads out over ever-larger spheres around it (area 4πr²), so the same total field is spread thinner farther away; that is the picture behind Coulomb's measured 1/r² law.",
      root="coulomb"),
  why("Why does Q₀ start moving back once released, rather than staying put?",
      f"Because at +Δx the pushes no longer cancel: there is a net {fN(abs(Fnudge1))} toward x = 0, and staying put would need zero net force.",
      "Staying put would need zero net force because staying put means the velocity stays at zero, which means zero acceleration.",
      f"Zero acceleration needs zero net force because acceleration = net force ÷ mass; here that gives {sig(a_nudge, 2)} m/s² toward x = 0, so the bead picks up speed toward x = 0.",
      "Mass divides because the same push speeds up a heavier bead less: mass measures a body's resistance to changes of its velocity (inertia).",
      "That the response is exactly proportional to the net force and inversely proportional to the mass is Newton's second law, found by experiment.",
      root="newton2"),
  why("Why does this only work if Q₀ is kept on the x-axis?",
      "Because a sideways nudge (along y) gets pushed further out, not back, so without something holding Q₀ on the line it would not return.",
      f"It gets pushed out because after a sideways nudge each of the two repelling charges pushes Q₀ partly sideways, away from the axis, and both sideways parts point the same way, so they add ({fN(Fy_side)} for a 2 mm sideways nudge).",
      "Each push gains a sideways part because a repulsive push points along the line from the charge to Q₀, and after a sideways nudge that line is tilted off the axis.",
      "This is not bad luck with this arrangement: no set of fixed charges can hold a charge stable in every direction (Earnshaw's theorem). Here the sideways 'anti-spring' is exactly half of k_eff, so the stiffnesses along x, y and z add to zero.",
      "They must add to zero because the sum of the three stiffnesses equals −Q₀ times the net flow of electric field out of a tiny sphere around the balance point (per unit volume), and Gauss's law says that outflow is zero when the sphere holds no other charge; so being stiff along x forces being 'anti-stiff' sideways.",
      "Gauss's law holds because it is one of Maxwell's equations: field lines begin and end only on charges.",
      root="maxwell")],
 # Step 7
  [why("Why is the restoring force proportional to Δx for small nudges?",
      "Because each push changes by an amount proportional to Δx (about 2kQ₀Q/r³ × Δx, since 1/r² has slope −2/r³), both changes point toward x = 0, and a sum of two amounts proportional to Δx is proportional to Δx.",
      "Each push changes in proportion to Δx because, seen close up, any smooth curve looks like a straight line: 1/(r ∓ Δx)² ≈ 1/r² ± (2/r³)·Δx.",
      f"A smooth curve looks straight close up because the leftover terms grow like Δx² (or faster), which becomes negligible next to Δx as Δx shrinks (for our {sig(dx * 1e3)} mm nudge the leftovers change the force by only {sig(lin_err * 100, 2)}%).",
      "The leftovers grow no faster than Δx² because of Taylor's theorem: a smooth function equals its value, plus slope × change, plus a remainder no bigger than a constant × (change)².",
      "Taylor's theorem is proved (via the mean value theorem) from the definition of the derivative as the limit of slopes over shorter and shorter intervals.",
      root="math-calculus"),
  why("Why does this make Q₀ behave like a mass on a spring?",
      "Because a spring that obeys Hooke's law also pulls back with a force proportional to the stretch, so both give the same equation of motion, m·a = −k_eff·Δx, and the same equation from the same start (released from rest) has the same solution.",
      "Both give the same equation because Newton's second law cares only about the net force, not whether it comes from a spring or from charges.",
      f"Only the net force matters because a force's effect on motion is fixed by its size and direction alone: the same {fN(abs(Fnudge1))} push accelerates the bead equally whether a spring, a thread or a charge supplies it.",
      "This is checked in practice: a spring balance calibrated with weights (gravity) correctly measures electric or magnetic forces, which would fail if forces of different origins acted differently.",
      "That forces of any origin act alike and add as arrows is part of Newton's second law, an experimental law.",
      root="newton2")],
 # Step 8
 [why("Why does Q₀ oscillate back and forth rather than just stopping at x = 0?",
      "Because when it reaches x = 0 it is moving, and nothing stops it there.",
      "It is moving because the restoring force sped it up all the way from the release point.",
      "At x = 0 the net force is zero, so its velocity is not changing at that instant, and it carries on past.",
      "On the other side the restoring force points back toward 0 again, slowing it until it stops and returns.",
      "With no friction, energy is conserved, so it always turns round where the stored electric energy is back to its starting value: the same two turning points every cycle (for a small nudge, the same distance on each side), and the motion repeats.",
      root="energy-conservation"),
  why("Why is the period T = 2π√(m/k_eff)?",
      "Because the motion is x(t) = A·cos(ωt) with ω = √(k_eff/m), and one full cycle takes the time for ωt to grow by 2π, so T = 2π/ω = 2π√(m/k_eff).",
      "x = A·cos(ωt) is the motion because it solves m·a = −k_eff·x: its acceleration is −ω²·A·cos(ωt) = −ω²·x, which matches −(k_eff/m)·x exactly when ω² = k_eff/m.",
      "Its acceleration is −ω²·x because differentiating cos(ωt) twice gives −ω²·cos(ωt): each differentiation swaps cos and sin (with a minus sign once) and, by the chain rule, brings out a factor ω.",
      "Cos and sin swap under differentiation because they are the coordinates of a point going round a circle, whose velocity is always at right angles to its radius.",
      "And cos repeats every 2π because 2π radians is one full turn: an angle in radians is arc length ÷ radius, and a circle's circumference is 2π × radius.",
      root="math"),
  why("Why does the period not depend on how far we nudged it (as long as the nudge is small)?",
      "Because for a force proportional to displacement, a twice-bigger nudge gives a twice-bigger force at every point of the swing.",
      "Twice the force means twice the acceleration, so the bead covers twice the distance in the same time.",
      "So the whole motion is the same curve stretched in height, with the same timing.",
      "This only holds approximately here, because the true Coulomb force is proportional to Δx only for small Δx (step 7); for larger swings it grows faster than Δx.",
      f"Treating it as exactly proportional is our model, the first term of the Taylor expansion; the simulation with the exact force shows what it costs: a 3 cm swing takes {sig(T_big, 4)} s instead of {sig(T1, 4)} s.",
      root="model")],
]
_W = iter(W)
def step_w(*a, **kw):
    return step(*a, whys=next(_W), **kw)


steps = [
 step_w("Draw the line and find Q₁'s push",
  f"Put [[Q₀ = {sig(nC(Q0))} nC|given]] at x = 0 and [[Q₁ = {sig(nC(Q1))} nC|given]] at [[x₁ = {sig(x1)} m|given]]. Both are positive, so Q₁ [[repels|law]] Q₀, pushing it away from Q₁: toward [[−x|warn]]. Coulomb's law gives the size: kQ₀Q₁/x₁² = [[{s_F1}|unknown]].",
  r"\vec F_{1} = -\law{\frac{kQ_0Q_1}{x_1^2}}\,\hat x = -" + sig(mN(abs(F1)), 4) + r"\ \text{mN}\ \hat x",
  what_if=[(f"If Q₁ were negative (−{sig(nC(Q1))} nC)", f"it would attract Q₀, so the same {s_F1} would point toward +x instead."),
           (f"If x₁ were doubled to {sig(2 * x1)} m", f"the push would drop 4 times, to {fN(abs(F1) / 4)}, because the force falls as 1/distance²."),
           (f"If Q₀ were doubled to {sig(2 * nC(Q0))} nC", f"the push would double to {fN(2 * abs(F1))}.")],
  measure=["Charge each bead by touching it to a source, then dip it into a Faraday cup connected to an electrometer: the electrometer reads the charge (in nC) that the cup picked up.",
           "Measure x₁ between the bead centres with vernier calipers (they read length directly, to about 0.05 mm).",
           f"Put Q₀ on an insulating post standing on a milligram balance and bring Q₁ above it: the balance reading changes by force ÷ g (here {sig(abs(F1) / 9.81 * 1e6, 3)} mg for {s_F1})."],
  note=f"Point charges: a uniformly charged sphere pushes exactly as if its charge were at its centre; for metal spheres the charges shift slightly toward one side, a small correction while the spheres are much smaller than the distances. Real charges need room: air breaks down near 3 MV/m, so {sig(nC(Q1))} nC needs a sphere of radius at least about {sig(R_min(Q1) * 100, 2)} cm ({sig(nC(Q0))} nC: {sig(R_min(Q0) * 100, 2)} cm). We ignore gravity by imagining the line is horizontal."),

 step_w("Which side must Q₂ go on?",
  "To cancel a push toward −x, [[Q₂|unknown]] must push Q₀ toward [[+x|law]]. A positive Q₂ repels, so it pushes Q₀ [[away from itself]]. That points toward +x only if Q₂ sits on the [[negative side, x₂ < 0|unknown]]. The net force is the [[sum|law]] of the two separate forces.",
  r"\vec F_\text{net} = \vec F_1 + \vec F_2 = 0 \;\Rightarrow\; \unknown{x_2 < 0}",
  what_if=[(f"If we put a second {sig(nC(Q1))} nC charge at +{sig(2 * x1)} m (the wrong side)", f"both pushes point toward −x and add: the net force becomes {fN(abs(F_wrong))} toward −x instead of zero."),
           ("If Q₂ were negative instead", "it would attract Q₀, so it would have to sit somewhere on the +x side (between 0 and Q₁, or beyond Q₁) to pull Q₀ toward +x. (MIT's problem asks for a positive Q₂.)")],
  measure=["Use a ruler marked along the line to read where Q₂ sits relative to Q₀.",
           "Check direction with a light charged pith ball hanging on a thread near x = 0: it swings away from the side whose push wins.",
           "Watch Q₀ on a smooth insulating track: if it stays put when released, the pushes cancel."],
  note="We take Q₂ positive, as the problem asks."),

 step_w("Set the two pushes equal",
  "For zero net force, the pushes must have [[equal size|law]]: kQ₀Q₂/x₂² = kQ₀Q₁/x₁². The factor kQ₀ is on both sides, so it [[cancels]]. What remains is a rule linking Q₂ to its position: [[Q₂/x₂² = Q₁/x₁²|unknown]].",
  r"\frac{k\given{Q_0}Q_2}{x_2^2} = \frac{k\given{Q_0}Q_1}{x_1^2} \;\Rightarrow\; \hl{\frac{Q_2}{Q_1} = \left(\frac{x_2}{x_1}\right)^2}",
  what_if=[(f"If Q₀ were 100 nC instead of {sig(nC(Q0))} nC", "both pushes grow 10 times, but they stay equal, so the same Q₂ and x₂ still balance."),
           ("If Q₀ were negative", "both forces flip direction (Q₁ and Q₂ now attract it), but they still cancel at the same Q₂ and x₂."),
           ("If someone wrote the rule as Q₂/Q₁ = |x₂|/x₁ (forgetting the square)", f"they would put 2Q₁ = {sig(2 * nC(Q1))} nC at −{sig(2 * x1)} m, which leaves an unbalanced {fN(abs(F_linear_mistake))} toward −x.")],
  measure=["Hold Q₂ on a sliding insulated rod and move it until a light test charge at x = 0 shows no deflection; then read x₂ off the scale.",
           "Measure each push separately on a torsion balance (Coulomb's own instrument), with Q₀ on the end of the arm and only Q₁, then only Q₂, in place: the twist angle × the fibre's torsion constant ÷ the arm length gives the force, and the two readings should be equal.",
           "Measure Q₂ with a Faraday cup and electrometer, and compare Q₂/Q₁ with (x₂/x₁)²."],
  note="Equivalently: the electric field of Q₁ and Q₂ together is zero at x = 0."),

 step_w("Example 1: the mirror image",
  f"The simplest choice: [[Q₂ = Q₁ = {sig(nC(Q1))} nC|unknown]] at [[x₂ = −x₁ = −{sig(x1)} m|unknown]]. Then (x₂/x₁)² = 1 = Q₂/Q₁, so the rule holds. Q₂ pushes Q₀ with {s_F1} toward +x, exactly matching Q₁'s {s_F1} toward −x. Net force: [[zero|law]].",
  r"Q_2 = Q_1,\ \ x_2 = -x_1:\quad F_2 = +" + sig(mN(F2_ex1), 4) + r"\ \text{mN},\ \ F_1 + F_2 = \hl{0}",
  what_if=[(f"If Q₂ were 10% too big ({sig(1.1 * nC(Q1))} nC)", f"the net force would be {fN(0.1 * abs(F1))} toward +x, pushing Q₀ toward Q₁."),
           (f"If Q₂ (= {sig(nC(Q1))} nC) were at −{sig(1.1 * x1)} m instead of −{sig(x1)} m", f"its push would fall to {fN(abs(F1) / 1.21)}, leaving {fN(abs(F1) * (1 - 1 / 1.21))} toward −x.")],
  measure=["Measure the two distances from Q₀ with calipers and check they are equal.",
           "Compare the two charges with the same Faraday cup and electrometer: the readings should match.",
           "With a torsion balance, measure the force on Q₀ from Q₁ alone and from Q₂ alone: the twist angles should be equal and in opposite directions."],
  note="The balance is exact only if the charges are exactly equal and exactly equidistant."),

 step_w("Example 2: four times the charge at twice the distance",
  f"Try [[x₂ = −2x₁ = −{sig(2 * x1)} m|unknown]]. The rule needs Q₂ = Q₁ × (2)² = [[4Q₁ = {sig(4 * nC(Q1))} nC|unknown]]. Four times the charge pushes 4× harder; twice the distance pushes 4× weaker; together the push is again [[{s_F1}|law]]. In general any [[x₂ < 0 with Q₂ = Q₁(x₂/x₁)²]] works.",
  r"Q_2 = 4Q_1,\ \ x_2 = -2x_1:\quad F_2 = \frac{k Q_0 (4Q_1)}{(2x_1)^2} = \frac{kQ_0Q_1}{x_1^2} = " + sig(mN(F2_ex2), 4) + r"\ \text{mN}",
  what_if=[(f"If x₂ = −x₁/2 = −{sig(x1 / 2)} m", f"the rule gives Q₂ = Q₁/4 = {sig(nC(Q1) / 4)} nC: a closer charge needs to be smaller."),
           (f"If x₂ = −3x₁ = −{sig(3 * x1)} m", f"Q₂ must be 9Q₁ = {sig(9 * nC(Q1))} nC."),
           ("If only Q₂ = 2Q₁ were available at −2x₁", f"its push would be only half of Q₁'s, leaving {fN(abs(F_linear_mistake))} toward −x.")],
  measure=["Charge Q₂ from an adjustable high-voltage supply: an isolated conducting bead of radius R at voltage V holds Q = 4πε₀RV, so on an identical bead 4 times the voltage gives 4 times Q₁; confirm with a Faraday cup and electrometer.",
           "Measure x₂ with a ruler and confirm |x₂|/x₁ = 2.",
           "Check balance as before: a test charge at x = 0 on a torsion balance shows no twist."],
  note=f"Every example in this family is a balance point, but (step 6) it is stable only for motion along the line. Large charges need large spheres (to avoid sparking, {sig(4 * nC(Q1))} nC needs radius ≥ about {sig(R_min(4 * Q1) * 100, 2)} cm), so placing Q₂ far away has a practical cost."),

 step_w("Nudge Q₀ along the line",
  f"Push Q₀ a small [[Δx = {sig(dx * 1e3)} mm|given]] toward Q₁ (example 1). Now it is [[closer to Q₁|warn]], whose push grows to {fN(abs(Fn1_Q1))}, and [[farther from Q₂]], whose push shrinks to {fN(abs(Fn1_Q2))}. Net: [[{fN(abs(Fnudge1))} back toward x = 0|unknown]], a restoring force.",
  r"F(\Delta x) = kQ_0\!\left[\frac{Q_2}{(|x_2|+\Delta x)^2} - \frac{Q_1}{(x_1-\Delta x)^2}\right] = -" + sig(mN(abs(Fnudge1)), 3) + r"\ \text{mN}",
  what_if=[(f"If we nudged Q₀ the other way (−{sig(dx * 1e3)} mm)", f"the net force flips: {fN(abs(Fnudge_neg))} toward +x, again back toward 0."),
           ("If we used example 2 instead", f"the same nudge gives {fN(abs(Fnudge2))} back toward 0: smaller, because Q₂ is farther away and its push changes more slowly."),
           ("If we nudged it sideways (along y) instead", f"the two pushes gain sideways parts that both point outward, a net {fN(Fy_side)} away from the axis: unstable.")],
  measure=[f"Hang Q₀ on the arm of a torsion balance (classroom force sensors cannot resolve a few hundredths of a millinewton): the twist angle × the fibre's torsion constant ÷ the arm length gives the net force, here {fN(abs(Fnudge1))}.",
           "Release Q₀ and film it at 240 frames/s: the direction it starts moving shows the direction of the net force.",
           "Measure the nudge distance with a travelling microscope or a dial gauge (reads displacement in 0.01 mm)."],
  note="Assumes Q₀ is held on the line (e.g. a bead on a smooth insulating wire); free in 3D it would drift off sideways (Earnshaw's theorem)."),

 step_w("The charges act like a spring",
  f"For small nudges the restoring force is [[proportional to Δx|law]], just like a spring: F ≈ −k_eff·Δx. Each push changes by 2kQ₀Q/r³ per metre, and both changes point back to 0, so [[k_eff = 2kQ₀(Q₁/x₁³ + Q₂/|x₂|³)|unknown]]. Example 1: [[{sig(keff1, 3)} N/m]]; example 2: {sig(keff2, 3)} N/m.",
  r"\unknown{k_\text{eff}} = 2kQ_0\!\left(\frac{Q_1}{x_1^3}+\frac{Q_2}{|x_2|^3}\right) = \frac{4kQ_0Q_1}{x_1^3} = " + sig(keff1, 3) + r"\ \text{N/m}",
  what_if=[(f"For the {sig(dx * 1e3)} mm nudge", f"the spring rule predicts {sig(mN(abs(lin1)), 4)} mN; the exact Coulomb sum gives {sig(mN(abs(Fnudge1)), 4)} mN, only {sig(lin_err * 100, 2)}% different."),
           (f"If x₁ and |x₂| were both halved to {sig(x1 / 2)} m (same charges)", f"k_eff would grow 8 times, to {sig(8 * keff1, 3)} N/m, because it scales as 1/distance³."),
           (f"If Q₀ were doubled to {sig(2 * nC(Q0))} nC", f"k_eff would double to {sig(2 * keff1, 3)} N/m.")],
  measure=["Set Q₀ at several small offsets with a micrometer screw and read the restoring force on a torsion balance each time; the slope of force vs offset is k_eff.",
           "Measure the oscillation period (next step) and use k_eff = 4π²m/T².",
           "Weigh the bead on a milligram balance to get m for that formula."],
  note="This is the first term of a Taylor expansion; it is accurate when Δx is much smaller than x₁ and |x₂|."),

 step_w("Released, it oscillates",
  f"Let the bead carrying Q₀ have [[m = {sig(m * 1e3)} g|given]]. It accelerates back, [[overshoots|warn]] x = 0, is pushed back again, and so [[oscillates|unknown]]. With F = −k_eff·x, the period is T = 2π√(m/k_eff) = [[{sig(T1, 3)} s|unknown]] (example 1) or {sig(T2, 3)} s (example 2).",
  r"\unknown{T} = 2\pi\sqrt{\frac{m}{k_\text{eff}}} = " + sig(T1, 3) + r"\ \text{s}",
  what_if=[("If the bead were 4 times heavier", f"T doubles to {sig(T1_4m, 3)} s."),
           (f"If Q₀ were doubled to {sig(2 * nC(Q0))} nC", f"k_eff doubles, so T shrinks by √2 to {sig(T1_2Q0, 3)} s."),
           ("If it were released 3 cm out instead of 2 mm", f"the force is no longer proportional to Δx and the simulated period becomes {sig(T_big, 4)} s instead of {sig(T1, 4)} s.")],
  measure=["Time 10 full swings with a stopwatch and divide by 10 (reduces the reaction-time error).",
           "Put a photogate at x = 0: it records the times the bead passes through; two passes in the same direction are one period apart.",
           "Film at high frame rate and read the period from the frame count between two right-most turning points."],
  note="Ignores friction, air drag and charge leakage, which would make the swings die away; it also assumes Q₀ stays on the axis."),
]

exercise(
 "17-balancing-charge-on-a-line", 17, "Balancing a charge between two others", "Coulomb's law, superposition and stability",
 "8.02X Spring 2005, Problem Set 1, Problem 3",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/640bb7647f2a69ce330278b2ce565a76_802x_05_pset1.pdf",
 "A positive charge Q₀ sits at the origin and another positive charge Q₁ sits on the x-axis at x₁ > 0. (a) Where could you put a third positive charge Q₂, and how big must it be, so that Q₀ feels no net force? Give two different answers. (b) If Q₀ is then moved a small distance along the axis and let go, what happens?",
 [("Q₀", "charge at the origin", f"{sig(nC(Q0))} nC (our example)"),
  ("Q₁", "charge on the +x side", f"{sig(nC(Q1))} nC (our example)"),
  ("x₁", "position of Q₁", f"{sig(x1)} m (our example)"),
  ("m", "mass of the bead carrying Q₀ (part b)", f"{sig(m * 1e3)} g (our example)"),
  ("Δx", "small nudge (part b)", f"{sig(dx * 1e3)} mm (our example)"),
  ("k", "Coulomb constant", f"{sig(k / 1e9, 5)} × 10⁹ N·m²/C²")],
 steps,
 r"x_2<0,\ \ \frac{Q_2}{Q_1}=\left(\frac{x_2}{x_1}\right)^2\ \ (\text{e.g. } Q_2=Q_1 \text{ at } -x_1;\ Q_2=4Q_1 \text{ at } -2x_1);\ \text{nudged along } x,\ Q_0 \text{ oscillates with } T=2\pi\sqrt{m/k_\text{eff}}",
 "MIT's solution gives the same two examples (Q₂ = Q₁ at −x₁, and Q₂ = 4Q₁ at −2x₁) and the same general rule Q₁/Q₂ = (x₁/x₂)², and for part (b) says the nearer charge pushes harder, so Q₀ is driven back and oscillates. The spring constant, the period and the sideways instability are our additions, checked by numerical simulation in the build.",
 course="8.02", verified="official",
)
