import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# Example numbers (ours, not MIT's: the original is symbolic)
m1, m2, F = 1.0, 4.5, 9.0                    # kg, kg, N
d, x10, x20, sa, sb, r = 1.5, 2.0, 0.0, 0.10, 0.10, 0.03   # m: layout at the start
def solve_sys(m1=m1, m2=m2, F=F):
    a1 = F / (m1 + 4 * m2 / 9)
    a2 = 2 * a1 / 3
    return a1, a2, m2 * a2 / 3
a1, a2, T = solve_sys()
TA = TB = 2 * T
meff = m1 + 4 * m2 / 9

def linsolve(A, b):
    n = len(b); M = [row[:] + [y] for row, y in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda q: abs(M[q][i])); M[i], M[p] = M[p], M[i]
        for q in range(n):
            if q != i:
                f = M[q][i] / M[i][i]
                M[q] = [x - f * y for x, y in zip(M[q], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]

# --- Check 1: all five equations at once. Unknowns a1, a2, T, TA, TB
def five(m1=m1, m2=m2, F=F, mA=0.0, fr=0.0):
    return linsolve([[m1, 0, 0, 0, 1], [0, m2, -1, -1, 0], [0, mA, -2, 1, 0], [0, 0, -2, 0, 1], [2, -3, 0, 0, 0]],
                    [F - fr, 0, 0, 0, 0])
for got, want, n in zip(five(), (a1, a2, T, TA, TB), ("a1", "a2", "T", "TA", "TB")):
    check(got, want, n + ": five equations solved together")

# --- Check 2: string length as a function of the block positions, differentiated numerically
strands = lambda x1, x2: (d - sa - x2, (x1 - sb) - (x2 + sa), (x1 - sb) - x2)
L = lambda x1, x2: sum(strands(x1, x2)) + 2 * math.pi * r
L0 = L(x10, x20)
h = 1e-3
check((L(x10 + h, x20) - L(x10 - h, x20)) / (2 * h), 2, "dL/dx1 = 2", rel=1e-7)
check((L(x10, x20 + h) - L(x10, x20 - h)) / (2 * h), -3, "dL/dx2 = -3", rel=1e-7)
t = 1.0
D1, D2, v1, v2 = a1 * t * t / 2, a2 * t * t / 2, a1 * t, a2 * t
check(L(x10 + D1, x20 + D2), L0, "string length unchanged after 1 s")
assert min(strands(x10 + D1, x20 + D2)) > 2 * r, "blocks have room to move for 1 s"

# --- Check 3: time-stepping with a very slightly stretchy string; forces come only from how L changes
def simulate(Tend=1.0, dt=1e-5, k=1.0e5, c=300.0):
    p, q, vp, vq = x10, x20, 0.0, 0.0
    e = 1e-5; S = 0.0; n = int(round(Tend / dt)); tens = []
    for i in range(n):
        g1 = (L(p + e, q) - L(p - e, q)) / (2 * e); g2 = (L(p, q + e) - L(p, q - e)) / (2 * e)
        S = k * (L(p, q) - L0) + c * (g1 * vp + g2 * vq)
        vp += (F - S * g1) / m1 * dt; vq += (-S * g2) / m2 * dt
        p += vp * dt; q += vq * dt
        if i > n / 2: tens.append(S)
    return p - x10, q - x20, sum(tens) / len(tens)
s1, s2, sT = simulate()
check(s1, D1, "simulated travel of block 1", rel=1e-3)
check(s2, D2, "simulated travel of block 2", rel=1e-3)
check(sT, T, "simulated string tension", rel=1e-3)

# --- Check 4: energy and whole-system momentum
W_F = F * D1
K1, K2 = m1 * v1 ** 2 / 2, m2 * v2 ** 2 / 2
check(W_F, K1 + K2, "work done by F = kinetic energy gained")
check(F + T, m1 * a1 + m2 * a2, "F + pull of post = total mass x acceleration")
# MIT's forms
check(F, m1 * a1 + 2 * T, "F from block 1")
check(F, (1.5 * m1 + 2 * m2 / 3) * a2, "F in terms of a2")

# --- what-if numbers
jog1 = 0.3; jog2 = 2 * jog1 / 3
check(L(x10 + jog1, x20 + jog2), L0, "jog keeps the string length")
extra = L(x10 + jog1, x20) - L0
dshift = 0.2
mA = 0.45
pa1, pa2, pT, pTA, pTB = five(mA=mA)
pa1b = F / (m1 + 4 * (m2 + mA) / 9); check(pa1, pa1b, "massive pulley A acts like extra mass on block 2")
h1, h2, hT = solve_sys(m2=2 * m2)
z1, z2 = F / m1, 2 * F / (3 * m1)
f1, f2, fT = solve_sys(F=2 * F)
a_same = F / (m1 + m2)
slack = 2 * a_same * t * t / 2 - 3 * a_same * t * t / 2
fr = 3.0
q1, q2, qT, _, _ = five(fr=fr)
qD = q1 * t * t / 2; heat = fr * qD
check(F * qD - heat, m1 * (q1 * t) ** 2 / 2 + m2 * (q2 * t) ** 2 / 2, "energy with friction")
a2_forgot = 2 * T / m2
lim = 5.0
assert T < lim < TA
a1_want = 1.0; F_want = meff * a1_want
w1, w2, wT = solve_sys(m1=2 * m1)
earth_acc = (2 * math.pi / 86164) ** 2 * 6.378e6   # m/s^2, largest (equator) acceleration of the ground from Earth's spin
mu_demo = 0.01; drag_demo = mu_demo * m2 * 9.8     # N, what a very slippery but real table would do to block 2
v2s = 1.0; v1s = 1.5 * v2s

W = [
 [why("Why do we call the direction to the right positive?",
      "Because we pull to the right and both blocks speed up that way, so their velocities and accelerations come out as positive numbers.",
      "They come out positive because a motion along the direction we called positive gets a plus sign, and one against it gets a minus sign.",
      "Calling left positive would be just as correct: it would only swap the sign of every position, velocity, acceleration and force along the table.",
      "Swapping all those signs leaves the laws true, because in F = ma both sides change sign together.",
      "So nature does not care which way we call positive: 'positive' is only a label that we attach to one of the two directions.",
      root="def-coordinates"),
  why("Why is the zero mark on the table and not on one of the blocks?",
      "Because we will use F = ma, and it works in this simple form only when the motion is measured from something that is not itself speeding up.",
      "Measured from a block that is speeding up, even an object with no force on it would seem to speed up (backwards), and F = ma would fail for it.",
      "It would seem so because a position measured from the block has the block's own motion subtracted from it, so the block's acceleration is subtracted too.",
      f"The table does not cause this trouble, because it hardly accelerates: the spinning of the Earth carries it along with at most about {sig(earth_acc, 1)} m/s², tiny next to the {sig(a2)} and {sig(a1)} m/s² of our blocks.",
      "And a place to measure from is a good one exactly when, seen from there, an object with no net force on it keeps its velocity.",
      root="newton1"),
  why("Why can we leave gravity out of the motion along the table?",
      "Because gravity pulls straight down and the smooth, level table pushes straight up, so neither has any part along the table, and a force with no part along the table cannot change the motion along it.",
      "It cannot, because the acceleration along the table depends only on the parts of the forces that point along the table.",
      "That is because force and acceleration are arrows, and 'net force = mass × acceleration' says that two arrows are equal.",
      "Two arrows are equal only if their parts along the table are equal and their up-down parts are equal too, so the one law splits into two separate equations, and we need only the first.",
      "That the net force and mass × acceleration are equal as arrows, in size and in direction, is Newton's second law.",
      root="newton2")],
 [why("Why is the string made of exactly three straight pieces and two half circles?",
      "Because it starts at the post, goes to pulley A, turns back to pulley B, turns back again, and ends on block 2: three runs, with a turn between each pair.",
      "Each turn is half a circle, because the string arrives travelling one way and leaves travelling exactly the opposite way.",
      "Arriving and leaving in opposite directions means its direction has turned by half of a full turn.",
      "String wrapped on a round wheel turns through the same angle as the part of the rim it touches, so half a full turn means it touches half the rim.",
      "Half the rim of a wheel of radius r is π·r long, because the whole rim is 2π·r; two such turns add up to 2π·r.",
      root="math"),
  why("Why is the length of the first piece d − s_A − x₂?",
      "Because it runs from pulley A to the post, and a distance is the bigger position minus the smaller one.",
      "The bigger position is the post's, d, since the post stands to the right of pulley A.",
      "The smaller is pulley A's, x₂ + s_A, because pulley A is held a distance s_A to the right of block 2's rope hook, and the hook is at x₂.",
      "So the length is d − (x₂ + s_A), and taking away a sum means taking away each part: d − x₂ − s_A.",
      "Taking away each part is right because removing x₂ + s_A metres in one go, or x₂ metres and then s_A metres, leaves the same amount.",
      root="math"),
  why("Why does x₂ appear three times but x₁ only twice?",
      "Because each piece's length contains x₁ or x₂ only if that piece has an end which moves with that block.",
      "All three pieces have their left end moving with block 2: two of them end at pulley A, and the third is tied to block 2 itself.",
      "Only two pieces have their right end moving with block 1, the two that end at pulley B; the remaining one ends at the post.",
      "The post adds neither x₁ nor x₂ because it is fixed to the table, so its position d is just a constant number.",
      "Pulleys A and B follow their blocks because taut ropes of fixed length (s_A and s_B) hold them to the blocks, and not stretching is part of our picture of an ideal rope.",
      root="model")],
 [why("Why does 'the string does not stretch' give us an equation for the accelerations?",
      "Because if the length L never changes, its rate of change is zero, and so is the rate of change of that rate.",
      "The first rate of change turns every position in the length formula into a velocity, and the second turns every velocity into an acceleration.",
      "That is because velocity is, by definition, the rate of change of position, and acceleration is the rate of change of velocity.",
      "The multipliers 2 and −3 just come along, because a quantity that is always twice (or three times) another also changes twice (or three times) as fast.",
      "Changing 'twice as fast' follows from what a rate is: change ÷ time taken, so doubling every change doubles the rate.",
      root="math"),
  why("Why do the lengths d, s_A, s_B and the half circles drop out?",
      "Because they are constants, and the rate of change of a constant is zero.",
      "A rate of change is (new value − old value) ÷ time taken, and for a constant the new value equals the old one.",
      "They are constant because the post does not move, the two short ropes do not stretch, and the wheels keep their size.",
      "Short ropes do not stretch by our choice of model: a real rope does stretch a little, until its internal pull matches the load.",
      "For a stiff rope that stretch is tiny compared with how far the blocks travel, so treating it as zero barely changes the answer.",
      root="model"),
  why("Why does block 1 have to move further than block 2?",
      "Because moving block 2 to the right frees up string from three pieces, while moving block 1 to the right uses up string in only two.",
      f"So if block 2 moves {sig(jog2)} m, it frees 3 × {sig(jog2)} = {sig(3 * jog2)} m of string, and block 1 has to use all of it.",
      f"It must use all of it because the string stays taut and its total length is fixed: whatever one block frees, the other must take up.",
      f"Block 1 takes up 2 m of string for each metre it moves, so it must move {sig(3 * jog2)} ÷ 2 = {sig(jog1)} m.",
      "It takes up 2 m per metre because two pieces end at pulley B, and a straight piece gets one metre longer when its end moves one metre further away.",
      root="math")],
 [why("Why does the string pull with the same T everywhere along its length?",
      "Because neither a straight stretch of string nor a wheel it passes around uses up any of the pull.",
      "If the pull did change along a straight stretch, that stretch would feel a leftover force; if it changed around a wheel, the wheel would feel a leftover turning effort.",
      "Both leftovers must be zero here, because a leftover force speeds up mass and a leftover turning effort spins up mass, and the string and the wheel have none.",
      "With zero mass no push or turning effort is needed however fast the parts speed up, and the axle needs none either because it has no friction.",
      "No mass and no axle friction is our idealisation: it is close to the truth when string and wheels are much lighter than the blocks and the bearings are good.",
      root="model"),
  why("Why must the forces on a massless pulley add up to zero, even while it speeds up?",
      "Because net force = mass × acceleration, and zero times any acceleration is zero.",
      "So we are not saying the pulley stands still: it moves with its block, but being massless it needs no net force to do so.",
      "It needs none because mass is exactly what measures how much force each bit of acceleration costs; no mass, no cost.",
      "Real pulleys do have mass, so a real one needs a small net force; we drop it because we chose pulleys much lighter than the blocks.",
      f"How much error that makes can be worked out: giving the frame of pulley A a mass of {sig(mA)} kg, a tenth of block 2, changes a₂ only from {sig(a2)} to {sig(pa2, 4)} m/s².",
      root="model"),
  why("Why does the string pull on each pulley with 2T and not T?",
      "Because two pieces of string leave each pulley, side by side in the same direction, and each pulls with T.",
      "The string touches the wheel only along the rim, pressing on it all around the half circle, and those presses together add up to 2T.",
      "They add up to 2T because the half circle of string has no mass, so the forces on it must balance: two pulls of T on its ends one way, the wheel's push the other way.",
      "So the wheel pushes the string with 2T, and the string pushes the wheel back just as hard in the opposite direction.",
      "Pushing back just as hard is Newton's third law: forces between two objects come in equal and opposite pairs.",
      root="newton3"),
  why("Why does pulley B get pulled to the left, but pulley A to the right, by the same string?",
      "Because a string can only pull, so it pulls each pulley toward where its two straight pieces go.",
      "From pulley B (on the right) both pieces lead left, to pulley A and to block 2; from pulley A (on the left) both lead right, to the post and to pulley B.",
      "A string can only pull because it is floppy: if you push on its end it bends instead of passing the push on.",
      "When stretched, though, it resists, because its neighbouring molecules attract one another when they are pulled slightly apart.",
      "That attraction is electric, between the charged particles that the atoms are made of.",
      root="contact-em")],
 [why("Why does block 2 feel the string twice, once through rope A and once directly?",
      "Because two separate things are tied to it: rope A, which holds pulley A, and the end of the string itself.",
      "Each of them pulls with its own tension, T_A and T, and both go off to the right, so the pulls add.",
      "They simply add because forces are arrows, and arrows pointing the same way add their lengths.",
      "Using that one sum in F = ma, instead of handling each force separately, is right because each force causes its own acceleration and the accelerations add up.",
      "That forces acting together add this way is part of Newton's second law, which is stated for the total force.",
      root="newton2"),
  why("Why does nothing pull block 2 to the left?",
      "Because only the table could hold it back: both ropes tied to block 2 lead off to the right, so they pull it right.",
      "The table does not hold it back, because a level surface can drag on a sliding block only through friction, and we took this table to be perfectly smooth.",
      "Perfectly smooth means that no force along the surface acts, however the block slides over it.",
      f"No real table is perfect: a very slippery one, with a friction coefficient of {sig(mu_demo)}, would still drag block 2 back with about {sig(drag_demo, 2)} N.",
      f"That is small beside the {sig(3 * T)} N pulling it forward, so on such a table treating it as zero changes the answer only a little.",
      root="model"),
  why("Why is the total 3T?",
      "Because rope A pulls with T_A = 2T and the string end adds another T: 2T + T = 3T.",
      "Rope A's pull is 2T because it has to balance the two string pieces that pull pulley A the other way.",
      "It has to balance them because pulley A has no mass, so the forces on it must add up to zero.",
      "They must add up to zero because net force = mass × acceleration, and the mass is zero.",
      "That relation between force, mass and acceleration is Newton's second law.",
      root="newton2"),
  why("Why is the 3 here the same 3 as in the string's length?",
      "Because both count the same thing: the string pieces whose left end moves with block 2.",
      "Each such piece gets one metre shorter for every metre block 2 moves right, which puts the 3 in the length.",
      "Each such piece also pulls block 2, or the pulley tied to it, with T, which puts the 3 in the force.",
      "These two counts must agree, because energy has to balance: at pulley B the string takes in T × (string taken up there), and at block 2 it gives out (force 3T) × (distance block 2 moves).",
      "String taken up at B is string freed at block 2, 3 × that distance, so the energy taken in is T × 3 × distance: the same 3T × distance that is given out.",
      "They have to be the same because the ideal string cannot store energy or turn it into heat, and the post, which never moves, neither adds nor takes any.",
      root="energy-conservation")],
 [why("Why does T_B get a minus sign?",
      "Because rope B pulls block 1 to the left, and we chose right as positive.",
      "It pulls left because the rest of the machinery lies on the left of block 1, and a rope pulls toward where it goes.",
      "The rope is taut because block 1 is being dragged away to the right while rope B holds it back through everything tied on behind.",
      "It holds back because block 2 has mass and will not speed up unless something pulls it, and that pull has to come through the string and rope B.",
      "That a mass does not speed up unless a force acts on it is Newton's first law.",
      root="newton1"),
  why("Why does only T_B pull back on block 1, and not the string's T as well?",
      "Because the string is not tied to block 1; only rope B is.",
      "In Newton's law for block 1 we count only the forces that other objects put on block 1 itself.",
      "We count only those because F = ma links an object's acceleration to the forces on that object, not to forces on its neighbours.",
      "The string does affect block 1, but only by pulling pulley B, which pulls rope B, which pulls block 1; that is already inside T_B = 2T.",
      "Adding T again would count the same effect twice and give a wrong acceleration.",
      root="newton2"),
  why("Why is rope B's pull less than F?",
      f"Because block 1 speeds up to the right, and for that the net force on it, F − T_B, must point right: here it is {sig(F)} − {sig(TB)} = {sig(F - TB)} N.",
      "It must point right because an object always accelerates in the direction of the net force on it.",
      "It does so because the net force is what causes the change in velocity: if T_B were as big as F, nothing would be left over and block 1, starting at rest, would stay at rest.",
      f"Net force and change in velocity are tied together in size as well: {sig(F - TB)} N left over gives {sig(m1)} kg exactly the {sig(a1)} m/s² that we find in step 7.",
      "That the net force sets both the direction and the size of the acceleration in this way is Newton's second law.",
      root="newton2")],
 [why("Why do we need the string equation as well as the force equations?",
      "Because the two block equations contain three unknowns (a₁, a₂ and T), and two equations cannot fix three unknowns.",
      "They cannot, because you could pick almost any value for one unknown and still find values of the other two that fit.",
      "The force equations alone do not know that the blocks are linked: each describes one block by itself.",
      "The link is the fixed length of the string, which is a fact about the shape of the set-up and not about the size of any force.",
      "Adding it gives three independent equations for three unknowns, and these have exactly one solution.",
      root="math"),
  why("Why does block 2 count as only 4/9 of its mass when we pull on block 1?",
      "Because the factor 2/3 comes in twice, and ⅔ × ⅔ = 4/9.",
      "It comes in once through the motion: block 2 accelerates only ⅔ as much as block 1.",
      "It comes in again through the force: rope B pulls with 2T while block 2 is pulled with 3T, so block 1 feels only ⅔ of the force on block 2.",
      "So rope B's pull on block 1 is ⅔ × m₂ × (⅔ a₁) = (4/9)m₂a₁, exactly as if a mass (4/9)m₂ were simply stuck to block 1.",
      "Those two ⅔'s are equal because both come from counting string pieces: 2 that end at pulley B and 3 that end on block 2's side.",
      root="math"),
  why("Why may we add the term (4/9)m₂a₁ to m₁a₁ to get F?",
      "Because block 1's equation is F − 2T = m₁a₁, and adding 2T to both sides gives F = m₁a₁ + 2T.",
      "Adding the same thing to both sides is allowed because two equal numbers stay equal when both grow by the same amount.",
      "And 2T equals (4/9)m₂a₁ because T = m₂a₂/3 from block 2, so 2T = (2/3)m₂a₂, and a₂ = (2/3)a₁ from the string.",
      "We may put one equation into another like this because equal quantities can replace each other anywhere.",
      "And they are truly the same T, a₁ and a₂ in every equation, because all the equations describe the same set-up at the same moment.",
      root="math")],
 [why("Why should the work done by F equal the kinetic energy of the two blocks?",
      "Because F's work is the only energy coming in, and the moving blocks are the only place where it can end up.",
      "The post puts no energy in, because it does not move, and a force whose point of contact stays put does no work.",
      "Gravity and the table do no work, because they act straight up and down while the blocks move sideways.",
      "The ropes and pulleys keep none, because in our model they have no mass (so no kinetic energy), do not stretch (so no stored energy) and have no friction (so no heat).",
      "With nothing lost and nothing stored, energy in must equal energy out.",
      root="energy-conservation"),
  why("Why do the two blocks together feel more than the force F we pull with?",
      f"Because two outside things pull to the right on the whole set-up of blocks, ropes and pulleys: we pull with {sig(F)} N, and the post with {sig(T)} N, together {sig(F + T)} N.",
      "Only pulls from outside count, because the pulls that the parts put on one another cancel when we add up the whole set-up.",
      "They cancel because they come in pairs: rope B pulls block 1 to the left, and block 1 pulls rope B to the right just as hard.",
      "The post's pull does not cancel, because the post is not part of what moves: the string leads left from the post and tugs it left with T, so the post pulls the string right with T.",
      "That the two pulls in each pair are equally strong and opposite is Newton's third law.",
      root="newton3"),
  why(f"Why does block 1 move {sig(D1)} m in {sig(t)} s, when it ends up at {sig(v1)} m/s?",
      f"Because the distance is the average speed × the time, and the average speed is only half of {sig(v1)} m/s, that is {sig(v1 / 2)} m/s.",
      "The average is half the final speed because the speed climbs evenly from zero: for every moment early on below half speed there is a later one just as far above it.",
      "It climbs evenly because the acceleration stays the same all the time.",
      "The acceleration stays the same because a₁ = F ÷ (m₁ + (4/9)m₂) contains only the pull and the masses, and not where the blocks are.",
      "The masses do not change, and keeping F steady is our choice: a real hand wobbles, and then the speed does not climb perfectly evenly.",
      root="model"),
  why("Why is it worth checking the answer in two new ways?",
      "Because a slip in a sign or a count would be carried through all later lines, and the result would still look like a neat number.",
      "The energy check uses speeds and distances, and the whole-system check uses the post's pull; neither of these appeared in our solution.",
      "A wrong answer would usually fail at least one of them, because a slip that fits one condition by luck seldom fits another one too.",
      "It is not a guarantee: both checks share our assumptions (no friction, no stretch, light pulleys), so they cannot tell us if those are wrong.",
      "Only an experiment can test the assumptions, because they are statements about real ropes and tables, not about algebra.",
      root="model")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

st = strands(x10, x20)
steps = [
 step_w("Draw the set-up: who is tied to what",
  f"Everything lies along one line on a smooth table. From left to right: [[block 2]], pulley A (tied to block 2 by the short rope A), a small [[post fixed to the table|law]], pulley B, and [[block 1]] (tied to pulley B by the short rope B). One [[long string]] starts at the post, goes left around pulley A, right around pulley B, and back left to block 2, where its end is tied. We pull block 1 to the right with [[F = {sig(F)} N|given]]. We measure positions from a zero mark on the table, with [[right as positive|law]].",
  r"\text{post}\to \text{A}\to \text{B}\to \text{block 2} \qquad \text{right}=+",
  what_if=[("If we called left positive instead", f"block 1's acceleration would be written as {sig(-a1)} m/s² instead of {sig(a1)} m/s² (we find these numbers in step 7), and block 2's as {sig(-a2)} instead of {sig(a2)}. The blocks would still move to the right, toward the pull."),
           (f"If the post stood {sig(dshift)} m further right", f"the string would have to be {sig(dshift)} m longer, {sig(L0 + dshift)} m instead of {sig(L0)} m. The accelerations would not change at all, because a fixed post only adds a constant length.")],
  measure=["Lay a tape measure on the table and read where each block's rope hook is: that reading is its position x.",
           "Put a camera above the table with a ruler in view, and read the positions off the video frames.",
           "Hook a luggage scale between your hand and block 1: it reads the pull F passing through it (if it shows kg, multiply by 9.8 to get newtons)."],
  note="Assumed: no friction, ropes and string without mass or stretch, pulleys without mass or axle friction, and blocks that slide without turning. The layout is the one that MIT's string-length formula and force equations describe."),

 step_w("Write down the length of the string",
  f"The blocks are linked only by the string, so we write its length using the positions [[x₁]] and [[x₂]]. It has three straight pieces: post to A, A to B, and B to block 2. Pulley A sits s_A to the right of x₂, and pulley B sits s_B to the left of x₁. The two turns are half circles, together [[2πr]]. In our example layout the pieces are {sig(st[0])} m, {sig(st[1])} m and {sig(st[2])} m, and the whole string is [[{sig(L0)} m|unknown]] long.",
  r"L=(d-s_A-x_2)+(x_1-s_B-s_A-x_2)+(x_1-s_B-x_2)+2\pi r = \hl{2x_1-3x_2}+\text{constants}",
  what_if=[(f"If you held block 2 still and moved block 1 by {sig(jog1)} m", f"two pieces would each have to grow by {sig(jog1)} m, so you would need {sig(extra)} m more string. There is none, so block 2 cannot stay still."),
           (f"If block 1 moves {sig(jog1)} m and block 2 moves {sig(jog2)} m", f"the length changes by 2 × {sig(jog1)} − 3 × {sig(jog2)} = 0. This pair of moves is allowed."),
           (f"If the pulleys had twice the radius, {sig(2 * r)} m", f"the turns would use {sig(4 * math.pi * r)} m of string instead of {sig(2 * math.pi * r)} m. That changes the constant only, and not the 2 or the 3.")],
  measure=["Take the string off, pull it straight and measure it with a tape measure.",
           "Measure the three straight pieces in place, then add half the rim of each pulley (wrap a paper strip once around the wheel and halve its length)."],
  note="x₁ is where rope B is tied to block 1. x₂ is where rope A is tied to block 2, and the string's own end is tied at that same position. The string's straight pieces are taken as parallel to the x-axis."),

 step_w("Turn the fixed length into a rule for the accelerations",
  f"The string does not stretch, so L [[never changes|law]]. If x₁ grows, x₂ must grow too, so that 2x₁ − 3x₂ stays the same. The same must then hold for how fast the positions change (velocities), and for how fast the velocities change (accelerations). So [[2a₁ = 3a₂]]: block 1 always accelerates [[1.5 times]] as much as block 2.",
  r"\frac{d^2L}{dt^2}=0 \;\Rightarrow\; 2a_1-3a_2=0 \;\Rightarrow\; \hl{a_1=\tfrac{3}{2}\,a_2}",
  what_if=[(f"If at some moment block 2 moves at {sig(v2s)} m/s", f"block 1 must be moving at exactly {sig(v1s)} m/s at that same moment. The same 3-to-2 rule holds for speeds."),
           ("If the string's last end were tied to the post instead of block 2", "the length would contain 2x₁ − 2x₂, and both blocks would accelerate equally. Where the string is tied decides the rule."),
           ("If we assumed a₁ = a₂ without looking at the string", f"then when both had moved 1 m the string's path would have changed by 2 × 1 − 3 × 1 = {sig(-1)} m. The string would hang loose, and a loose string cannot pull block 2 along.")],
  measure=["Film from above and compare how far each block has moved from its start: the ratio should be 3 to 2 at every moment.",
           "Tape a phone to each block (and add its mass to the block's): the accelerometer along the table reads a₁ on one and a₂ on the other.",
           f"Without pulling hard, move block 2 by hand {sig(100 * jog2)} cm to the right, take up the slack with block 1, and measure how far block 1 went: it should be {sig(100 * jog1)} cm."],
  note="This holds only while the string is taut. A string can pull but never push."),

 step_w("The pulleys: each rope carries twice the string's pull",
  f"The string pulls with the same [[tension T|unknown]] everywhere. Two pieces of string pull pulley A to the right, and rope A pulls it to the left. The pulley has no mass, so these forces must [[balance|law]]: T_A = 2T. Pulley B is the mirror image: rope B pulls it right, two pieces of string pull it left, so T_B = 2T. With our numbers (we find T in step 7), the string carries [[{sig(T)} N|unknown]] and each short rope [[{sig(TA)} N|unknown]].",
  r"\text{A: } 2T-T_A=0 \qquad \text{B: } T_B-2T=0 \;\Rightarrow\; \hl{T_A=T_B=2T}",
  what_if=[(f"If the frame of pulley A had a mass of {sig(mA)} kg (the wheel itself still very light)", f"then 2T − T_A would have to equal {sig(mA)} × a₂ instead of 0. Solving everything again gives T = {sig(pT)} N and T_A = {sig(pTA)} N, which is less than 2T = {sig(2 * pT)} N."),
           (f"If ropes A and B and the long string could each take only {sig(lim)} N", f"the long string would survive (it carries {sig(T)} N), but ropes A and B would snap, since they carry {sig(TA)} N each.")],
  measure=["Put a small spring scale between the post and the string's end: it stands still, so it is easy to read, and it shows T.",
           f"Replace rope B by a light spring scale: it should read twice as much, about {sig(TB)} N here. Its length only changes the constant s_B, not the rule.",
           "Film the moving scale to read it, and use a light one: a scale with mass adds to what has to be sped up and changes the result a little."],
  note="Equal tension on both sides of a pulley needs a wheel that is very light and turns freely. A stiff bearing would make the two sides differ."),

 step_w("Newton's second law for block 2",
  f"Look at [[block 2]] alone. Two things pull it to the right: rope A with T_A = 2T, and the string's own end with T. Nothing pulls it left, because the table is smooth. The total is [[3T]], and it must equal mass times acceleration. So the string's tension is [[T = m₂a₂/3|unknown]].",
  r"T+T_A=m_2a_2 \;\Rightarrow\; 3T=m_2a_2 \;\Rightarrow\; \hl{T=\tfrac{1}{3}m_2a_2}",
  what_if=[("If we forgot the string's own end and counted only rope A", f"block 2 would seem to get {sig(TA)} N instead of {sig(3 * T)} N, and we would predict a₂ = {sig(a2_forgot)} m/s² instead of {sig(a2)} m/s²."),
           (f"If block 2 were twice as heavy ({sig(2 * m2)} kg) but still had to accelerate at {sig(a2)} m/s²", f"the string would need a tension of {sig(2 * m2 * a2 / 3)} N instead of {sig(T)} N.")],
  measure=["Weigh block 2 on a kitchen scale to get m₂ (most show kilograms directly).",
           f"Start block 2 from rest, time how long it takes to cover a measured distance, and use a₂ = 2 × distance ÷ time². Here {sig(D2)} m should take {sig(t)} s.",
           "Put one light spring scale in place of rope A and another between block 2 and the string's own end, and add the two readings: the sum is the total pull on block 2."],
  note="The pulls of rope A and of the string's end act along slightly different lines. We assume the block is guided or wide enough not to turn."),

 step_w("Newton's second law for block 1",
  f"Now look at [[block 1]] alone. Our pull [[F|given]] acts to the right. Rope B pulls back to the left with [[T_B = 2T]], so it gets a [[minus sign|warn]]. The string itself is not tied to block 1, so it does not appear separately.",
  r"F-T_B=m_1a_1 \;\Rightarrow\; \hl{F-2T=m_1a_1}",
  what_if=[("If we left out rope B", f"we would get a₁ = {sig(F)} ÷ {sig(m1)} = {sig(z1)} m/s². That is right only if block 1 is dragging nothing; here it is {sig(a1)} m/s²."),
           ("If we gave T_B a plus sign", f"rope B would be helping our pull, and the forces on block 1 would add up to {sig(F + TB)} N instead of {sig(F - TB)} N. But a rope that leads left can only pull left.")],
  measure=["Weigh block 1 on a kitchen scale to get m₁.",
           "Read F from a spring scale held in your hand while you pull; keep the reading steady while the block moves.",
           "Put a light spring scale in place of rope B: it reads T_B, the pull that holds block 1 back."],
  note="F is the pull on the block while it moves. If you made F by hanging a weight over the table's edge, the pull would be less than that weight, because the weight accelerates too."),

 step_w("Put the three equations together",
  f"We now have three equations for a₁, a₂ and T. From the string, a₂ = ⅔a₁. Put that into T = m₂a₂/3, so 2T = (4/9)m₂a₁. Put that into block 1's equation: F = m₁a₁ + (4/9)m₂a₁. With [[m₁ = {sig(m1)} kg|given]], [[m₂ = {sig(m2)} kg|given]] and [[F = {sig(F)} N|given]]: a₁ = {sig(F)} ÷ {sig(meff)} = [[{sig(a1)} m/s²|unknown]], a₂ = [[{sig(a2)} m/s²|unknown]], T = [[{sig(T)} N|unknown]].",
  r"F=\left(m_1+\tfrac{4}{9}m_2\right)a_1 \;\Rightarrow\; \unknown{a_1=\frac{F}{m_1+\frac{4}{9}m_2}=" + sig(a1) + r"\ \text{m/s}^2}",
  what_if=[(f"If block 2 were twice as heavy ({sig(2 * m2)} kg)", f"a₁ would drop to {sig(h1)} m/s² and a₂ to {sig(h2)} m/s², while T would rise to {sig(hT)} N. It does not halve the accelerations, because block 1's mass has not changed."),
           (f"If we pulled twice as hard ({sig(2 * F)} N)", f"everything would double: a₁ = {sig(f1)} m/s², a₂ = {sig(f2)} m/s², T = {sig(fT)} N."),
           (f"If we want a₁ = {sig(a1_want)} m/s² and ask for the pull", f"read the formula the other way: F = {sig(meff)} × {sig(a1_want)} = {sig(F_want)} N.")],
  measure=[f"Film block 1 starting from rest: it should cover {sig(D1)} m in the first {sig(t)} s, and a₁ = 2 × distance ÷ time².",
           "Pull with several different forces and plot F against a₁: the points should lie on a straight line whose slope is m₁ + (4/9)m₂.",
           f"A spring scale between the post and the string reads T directly: it should show {sig(T)} N."],
  note="If m₂ were almost zero, the formula gives a₁ = F/m₁: block 1 alone, as it should be."),

 step_w("Check it with energy and with the post",
  f"Let it run for {sig(t)} s from rest, with F held steady. Block 1 moves {sig(D1)} m, so our pull does [[{sig(W_F)} J]] of work. Block 1 then has {sig(v1)} m/s and {sig(K1)} J, and block 2 has {sig(v2)} m/s and {sig(K2)} J: together [[{sig(K1 + K2)} J]]. They match. Second check: both blocks together need {sig(m1 * a1)} + {sig(m2 * a2)} = {sig(m1 * a1 + m2 * a2)} N. We pull with {sig(F)} N, and [[the post supplies the missing {sig(T)} N|law]] through the string.",
  r"F\,\Delta x_1=\tfrac12 m_1v_1^2+\tfrac12 m_2v_2^2 \;\checkmark \qquad F+T=m_1a_1+m_2a_2 \;\checkmark",
  what_if=[(f"If block 1 alone rubbed on the table with {sig(fr)} N of friction", f"a₁ would be {sig(q1)} m/s². In {sig(t)} s our pull would do {sig(F * qD)} J of work, {sig(heat)} J would become heat, and only {sig(F * qD - heat)} J would be kinetic energy."),
           ("If both blocks were simply glued together", f"they would share a = {sig(F)} ÷ {sig(m1 + m2)} = {sig(a_same)} m/s². With the pulleys both do better, {sig(a1)} and {sig(a2)} m/s²: the post's extra pull makes that possible.")],
  measure=["Get each speed from the video: distance moved between two close frames ÷ the time between them. Then compute ½mv² for each block.",
           "Put a spring scale between the post and the string: it reads T, the pull that the post supplies.",
           f"Multiply the steady reading of the scale on F by the distance block 1 moved: {sig(F)} N × {sig(D1)} m gives the work in joules."],
  note="The example runs for only 1 s because block 2's pulley would soon reach the post. Both checks share our assumptions of no friction, no stretch and light pulleys."),
]

exercise(
 "31-two-blocks-two-pulleys", 31, "Two blocks and two pulleys", "Newton's laws with a string constraint",
 "12.5 Worked Example: 2 Blocks and 2 Pulleys",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-4-drag-forces-constraints-and-continuous-systems/12-5-worked-example-2-blocks-and-2-pulleys/",
 "Block 1 and block 2 lie on a smooth table. Pulley B is tied behind block 1 and pulley A in front of block 2. One string runs from a fixed post around pulley A, then around pulley B, and ends on block 2. Someone pulls block 1 away with a force F. The ropes, string and pulleys have no mass, and the pulleys turn without friction. How are F, the two accelerations and the string's tension related?",
 [("F", "pull on block 1", f"{sig(F)} N (our example)"), ("m₁", "mass of block 1", f"{sig(m1)} kg (our example)"), ("m₂", "mass of block 2", f"{sig(m2)} kg (our example)"),
  ("d", "position of the fixed post", f"{sig(d)} m (our example)"), ("x₁, x₂", "where the blocks start", f"{sig(x10)} m and {sig(x20)} m (our example)"),
  ("s_A, s_B", "lengths of the short ropes", f"{sig(sa)} m each, to the pulley's centre (our example)"), ("r", "radius of each pulley", f"{sig(r)} m (our example)")],
 steps,
 r"a_1=\tfrac32 a_2=\frac{F}{m_1+\frac49 m_2},\quad T=\tfrac13 m_2a_2,\quad T_A=T_B=2T",
 "MIT's worked solution reaches the same string rule (2a₁ = 3a₂), the same four force equations (one for each block and each pulley) and T_A = T_B = 2T. It explains that F, or either acceleration, can then be solved for, but it does not write out the last formulas. T = m₂a₂/3 and F = (m₁ + (4/9)m₂)a₁ are our own finish of that algebra, and the build confirms them by solving all five equations together, by energy, and by a time-stepping simulation. The numbers are our own example.",
 course="8.01", verified="official",
)
