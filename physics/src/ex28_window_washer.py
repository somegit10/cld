import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# Example numbers (ours, not MIT's: the original is symbolic)
m, a, g = 75.0, 0.4, 9.8        # kg, m/s^2 (up), m/s^2
W8 = m * g                      # washer's weight
net = m * a                     # net force needed
need = m * (g + a)              # total upward force needed on the washer
T = need / 3                    # pull on rope B (= force washer exerts on rope B)
S = 2 * T                       # rope A's pull on the platform
N = S                           # platform's push on the washer

# --- Check 1 (independent route): object by object. Solve three linear equations for T, N, S
# without ever drawing the combined system.
#   washer:   T + N = m(g + a);  platform (massless): S - N = 0;  pulley 1 (massless): 2T - S = 0
def solve(A, b):
    n = len(b); M = [r[:] + [y] for r, y in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i])); M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                M[r] = [x - f * y for x, y in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]
t_, n_, s_ = solve([[1, 1, 0], [0, -1, 1], [2, 0, -1]], [need, 0, 0])
check(t_, T, "T: object-by-object vs combined system")
check(n_, N, "N: object-by-object vs 2T")
check(s_, S, "S: object-by-object vs 2T")

# --- Check 2 (independent route): energy. Rope lengths give the distance, energy gives the force.
t = 2.0                         # s
h = a * t * t / 2               # rise
v = a * t                       # speed
H, la, hh = 12.0, 2.5, 1.5      # ceiling height, rope A length, hand height above platform (cancel out)
path = lambda y: 2 * (H - (y + la)) + (H - (y + hh))   # rope B from its ceiling end to the hand (fixed extra bits dropped)
hauled = path(0) - path(h)      # rope that passes through the hands
check(hauled, 3 * h, "rope hauled in is 3 x rise")
PE, KE = m * g * h, m * v * v / 2
work = T * hauled
check(work, PE + KE, "work done on rope = energy gained")
down = 2 * (H - la) - 2 * (H - (h + la))   # rope lost by the two strands at pulley 1 = how far his side of rope B comes down
check(down + h, hauled, "rope down + body up = rope hauled")

# --- Check 3 (independent route): time-stepping with a slightly stretchy rope. The force on the washer is found
# from how the rope's stored energy changes with height, so the factor 3 enters only through the rope's path.
def simulate(Tend=6.0, dt=1e-4, k=2.0e5, c=3000.0):
    L0 = path(0.0) - m * g / (path(0) - path(1)) / k          # start in balance
    y, vy = 0.0, 0.0; eps = 1e-4; acc = []
    for i in range(int(Tend / dt)):
        tt = i * dt
        rest = L0 - 0.5 * (path(0) - path(1)) * a * tt * tt
        rest_v = -(path(0) - path(1)) * a * tt
        U = lambda q: 0.5 * k * (path(q) - rest) ** 2
        dpath = (path(y + eps) - path(y - eps)) / (2 * eps)
        ten = k * (path(y) - rest) + c * (dpath * vy - rest_v)
        F = -(U(y + eps) - U(y - eps)) / (2 * eps) - dpath * c * (dpath * vy - rest_v) - m * g
        vy += F / m * dt; y += vy * dt
        if tt > Tend - 1: acc.append((F / m, ten))
    return sum(x for x, _ in acc) / len(acc), sum(x for _, x in acc) / len(acc)
a_sim, T_sim = simulate()
check(a_sim, a, "simulated platform acceleration", rel=1e-3)
check(T_sim, T, "simulated rope tension", rel=1e-3)

# --- what-if numbers
T0 = m * g / 3                                  # holding still / steady speed
M = 15.0                                        # a heavy platform
T_M = (m + M) * (g + a) / 3
T_two = need / 2                                # only two strands (helper on the ground pulls, or a single fixed pulley)
eta = 0.95                                      # each pulley passes on 95 % of the pull
T_fr = need / (1 + eta + eta ** 2)
dT = 30.0                                       # extra pull
a_more = 3 * (T + dT) / m - g
check(a_more - a, 3 * dT / m, "extra acceleration from extra pull")
mp = 1.0                                        # a 1 kg moving pulley: T and S both change
T_p = (m + mp) * (g + a) / 3
S_p = 2 * T_p - mp * (g + a)
check(T_p + S_p, need, "1 kg pulley: washer still gets m(g+a)")
S_M = 2 * T_M                                   # rope A with the heavy platform
N_M = S_M - M * (g + a)
check(T_M + N_M, need, "15 kg platform: washer still gets m(g+a)")
m2 = 90.0
T_m2 = m2 * (g + a) / 3
a2 = 2.0
T_a2 = m * (g + a2) / 3
weak = 200.0                                    # a pull that is too small
a_weak = 3 * weak / m - g
rope_w = 0.08 * 3 * g                           # 3 m of 0.08 kg/m rope
drag = 0.5 * 1.2 * 1.0 * 1.0 * v * v            # rough air drag, Cd*A ~ 1 m^2
scale_kg = N / g
rho_air, rho_body = 1.2, 1000.0                 # kg/m^3 (a body is about as dense as water)
vol = m / rho_body                              # the washer's volume
buoy = rho_air * vol * g                        # upward push of the air (Archimedes)
spacing = ((rho_body / 18) / (rho_air / 29)) ** (1 / 3)   # spacing of molecules, air vs water (molar masses 29 and 18 g)
climb = 10.0                                    # a longer climb
over = 100 * (T_two / T - 1)                    # error in % from writing S = T
kg1 = 1.0                                       # table model: load under a small pulley
scale_up = math.ceil(hauled)                    # spring scale must start at least this far above his hands

F3 = lambda x: sig(x, 3)
F4 = lambda x: sig(x, 4)

W = [
 # 1 -----------------------------------------------------------------
 [why("Why do the washer, the platform, rope A and pulley 1 all share the same acceleration?",
      "Things that always stay the same distance above one another rise equally far in every second, so they have the same speed and the same acceleration.",
      "Their distances stay the same because rope A, which ties the platform to pulley 1, keeps its length (and the washer's feet stay on the platform).",
      "Rope A keeps its length because it is taut, and a good rope stretches by only a tiny fraction under a load like this; we treat that stretch as zero.",
      "It stretches so little because pulling its atoms even slightly farther apart makes them pull back strongly.",
      "They pull back because of the electric forces between the electrons and nuclei of neighbouring atoms, which hold the atoms near a preferred spacing.",
      root="contact-em"),
  why("Why are we allowed to call 'up' positive?",
      "Either choice leads to the same physical answer, so we may pick the handier one; up is handy because the platform accelerates upward.",
      "Either choice gives the same answer because reversing the axis changes the sign of every force and of the acceleration together, and an equation with every sign reversed says the same thing.",
      "They all change together because each of them is an arrow measured along the same vertical line, and its sign only says 'along the axis' or 'against it'.",
      "The sign says only that, and nothing about the size or real direction of the push, because the arrow was there before we drew any axis.",
      "It was there before because the pushes come from ropes, feet and the Earth, and none of those depends on how we label directions.",
      root="def-coordinates"),
  why("Why may we pretend the ropes, pulleys and platform have no mass?",
      "The problem says so, and it is a fair simplification when those parts are much lighter than the washer, because then they change the answer very little.",
      f"They change it little because lifting a light part takes little force: its mass × (g + a), so about {F3(mp * (g + a))} N for each kilogram.",
      "It takes mass × (g + a) because the upward force must first cancel the part's weight, mass × g, and then still have mass × a left over.",
      "The leftover is needed because the part is speeding up, and speeding up needs a net force.",
      "That net force is mass × a because this is how much force it takes to speed up that much mass by a metres per second in every second.",
      root="newton2")],
 # 2 -----------------------------------------------------------------
 [why("Why is the pull the same all along a straight stretch of rope B?",
      "Picture a short piece of the rope: its two neighbours pull it in opposite directions, and those two pulls must be equal because the net force on the piece is zero.",
      "The net force is zero because net force = mass × acceleration, and we take the rope's mass to be zero; then it is zero however the rope speeds up.",
      f"We can take the mass to be zero because the rope is light: 3 m of rope at 0.08 kg per metre (our guess for a climbing-type rope) weighs {F3(rope_w)} N, tiny next to a pull of hundreds of newtons.",
      "The weight is the right thing to compare because, in a rope hanging still, the pull at the top differs from the pull at the bottom by exactly the weight of the rope in between (when it speeds up, by a slightly different but similarly small amount).",
      "It differs by that weight because the top must hold up the load and also all the rope below it.",
      "It must hold up both because a rope hanging still is not accelerating, so the forces on it have to add up to zero.",
      root="newton2"),
  why("Why is the pull the same on both sides of a pulley?",
      "The two sides try to turn the wheel in opposite ways at the same distance from the axle (the wheel's radius), so equal pulls are exactly what it takes for the two twists to cancel.",
      "The twists must cancel because total twist = (moment of inertia) × (how quickly the spin changes), and here the moment of inertia is zero. (We also assume the axle has no friction, which would add a twist of its own.)",
      "The moment of inertia is zero because it adds up mass × distance² over the parts of the wheel, and we take the wheel's mass to be zero.",
      "We take it as zero because a good pulley wheel is light and needs only a small extra pull to spin up, so leaving that out changes the answer little.",
      f"Leaving out the wheel's mass and the axle's friction is still a simplification. Real pulleys need a slightly bigger pull on the side the rope moves towards: if each one lost 5%, the washer would need {F3(T_fr)} N instead of {F3(T)} N.",
      root="model"),
  why("Why does rope B pull the hand up exactly as hard as the hand pulls the rope down?",
      "The two forces are the two sides of one single grip: what the hand does to the rope and what the rope does to the hand.",
      "The two sides must be equal and opposite, because otherwise hand and rope together would gain momentum (mass × velocity) just by gripping each other.",
      "They would gain momentum because a force is a rate of change of momentum, so two unequal opposite forces give changes that do not cancel.",
      "Gaining momentum with no outside help never happens: in every experiment the total momentum of things left to themselves stays constant.",
      "It stays constant because the laws of physics are the same at every place in space, and a mathematical theorem (Noether's) turns that sameness into a conserved quantity, momentum.",
      root="momentum-conservation")],
 # 3 -----------------------------------------------------------------
 [why(f"Why is the washer's weight {F3(W8)} N, even though he is not falling?",
      f"Weight is the force of gravity on him, and that force is mass × g = {F3(m)} × {F3(g)} = {F3(W8)} N whether he falls or not.",
      "It is the same either way because gravity's pull depends only on his mass, the Earth's mass and the distance to the Earth's centre, not on what else touches him or how he moves.",
      f"Near the ground that makes a fixed pull of about {F3(g)} N on each kilogram. It does not noticeably change while he rises, because a few metres is nothing compared with the roughly 6.4 million metres to the Earth's centre.",
      "We know the pull on each kilogram from watching things fall: when only gravity acts, net force ÷ mass is the falling acceleration g.",
      f"That acceleration is found to be about {F3(g)} m/s² for every object, heavy or light, so each kilogram is pulled with about {F3(g)} N.",
      root="gravity-g"),
  why(f"Why must the upward forces add up to {F3(need)} N, more than his weight?",
      f"After cancelling his {F3(W8)} N weight, they must leave a net upward force of {F3(net)} N.",
      "A net upward force is needed because he accelerates upward, and an object always accelerates in the direction of the net force.",
      f"They point the same way because of one rule, which also gives the size: net force = mass × acceleration = {F3(m)} × {F3(a)} = {F3(net)} N upward.",
      "We multiply because the force needed grows in step with both: twice the mass, or twice the change in velocity per second, needs twice the force.",
      "We know it grows in step because experiments with carts, weights, planets and rockets at everyday speeds keep finding exactly this pattern.",
      root="newton2"),
  why("Why can't we find T from the washer alone?",
      "Nothing about the washer by himself says how the upward force is shared between the rope and the platform.",
      f"That is because his equation contains only the sum, T + N = {F3(need)} N, and many pairs fit: 100 + {F3(need - 100)} works just as well as 300 + {F3(need - 300)}.",
      "It contains only the sum because his acceleration depends only on the net force, not on which object supplies each part.",
      "It depends only on the net force because forces acting on one object add up like arrows, and the object responds to the total.",
      "We know forces add like arrows from measurement: pull a ring with two spring scales at once, and a single third scale can balance them only when it pulls with their arrow-sum, reversed.",
      root="measurement")],
 # 4 -----------------------------------------------------------------
 [why("Why does rope B pull pulley 1 up twice?",
      "Rope B goes down one side of the wheel, under it, and up the other side, so two strands lead upward from it, and each pulls it up.",
      "Each pulls it up, never down, because a rope can only pull an object toward itself, and both strands run upward from the wheel.",
      "A rope can only pull because it is floppy: if you push on its end it bends aside instead of pushing back.",
      "It bends so easily because its fibres are very thin, and bending a thin fibre stretches and squashes its material only a tiny amount.",
      "So tiny a stretch meets little resistance because the electric forces between atoms pull back only in proportion to how far the atoms are displaced. Pulling along the fibre displaces all of them at once, so there the rope resists strongly.",
      root="contact-em"),
  why("Why do the forces on pulley 1 balance, even though it is speeding up?",
      "Speeding up needs a net force of mass × acceleration, and we take the pulley's mass to be zero, so it needs a net force of zero.",
      f"Taking the mass as zero changes little because a real 1 kg pulley would need only {F3(mp * (g + a))} N left over to carry and speed it up, small next to the hundreds of newtons in the ropes.",
      f"It would need that much because {F3(mp * g)} N must cancel its own weight and {F3(mp * a)} N must speed it up.",
      f"The speeding-up part is as small as {F3(mp * a)} N because the acceleration is gentle, {F3(a)} m/s², and the mass is only 1 kg.",
      "Small mass and small acceleration give a small force because force is their product.",
      root="newton2"),
  why("Why does rope A pull pulley 1 downward?",
      "Pulley 1 sits at the top end of rope A, and a taut rope pulls on whatever is at each end toward the middle of the rope, which here means down.",
      "It pulls inward because every stretched piece of the rope pulls its neighbours toward itself.",
      "It does so because the atoms in a stretched rope are slightly farther apart than their preferred spacing, and at that distance they attract each other.",
      "The preferred spacing is where attraction and repulsion between atoms are equal; a little farther out attraction wins, because the repulsion fades faster with distance.",
      "The repulsion fades faster because it comes from the overlap of the atoms' electron clouds, and that overlap shrinks very quickly as the atoms separate.",
      root="contact-em")],
 # 5 -----------------------------------------------------------------
 [why("Why do the washer's feet push the platform down with the same N that the platform pushes him up with?",
      "Both forces belong to one contact, the soles against the boards, seen from its two sides.",
      "The two sides must match because a force is momentum handed over each second: whatever the platform gives to the washer, it loses itself.",
      "It is handed over, not created, because the total momentum of two things that only push on each other never changes.",
      "We know it never changes from experiment: in collisions, recoils and explosions, the gains and losses always cancel.",
      "For a contact like this one, that experimental pattern is exactly Newton's third law: equal sizes, opposite directions.",
      root="newton3"),
  why("Why does rope A pull the platform up exactly as hard as the feet push it down?",
      "Those are the only two forces on the platform, and they must cancel because the platform needs no net force.",
      "It needs none because net force = mass × acceleration and the problem gives the platform (almost) no mass.",
      f"That is only fair for a very light platform: a real {F3(M)} kg platform would need {F3(M * (g + a))} N of its own.",
      f"It would need that because rope A would have to hold the platform's weight of {F3(M * g)} N and have {F3(M * a)} N left over.",
      f"The {F3(M * a)} N must be left over because the platform has to speed up together with the washer, and {F3(M)} kg × {F3(a)} m/s² is the net force this takes.",
      root="newton2")],
 # 6 -----------------------------------------------------------------
 [why("Why is the upward force on the whole group 3T?",
      "The line we draw around the group is crossed by rope B three times, and at each crossing the rope outside pulls the group up with T.",
      "It is crossed three times because rope B comes down from the ceiling to pulley 1, goes back up to pulley 2, and comes down again to the hand.",
      "We count crossings because the outside world can pull on the group with a rope only where that rope crosses the line; a rope wholly inside, like rope A, does not add to the total.",
      "Rope A adds nothing because it pulls the platform up and pulley 1 down equally hard, and both are inside the group, so the two pulls cancel.",
      "They are equally hard because a rope without mass passes on a pull unchanged, and at each end the rope and the object it holds pull on each other equally and oppositely.",
      root="newton3"),
  why("Why may we treat four different things as one object?",
      "If we write force = mass × acceleration for each part and add the equations, we get an equation of the same form for the whole group.",
      "It has the same form because all parts share the same acceleration, so their masses simply add, and because the forces between the parts drop out.",
      "They drop out because each appears twice with opposite signs: the platform pushes the feet up with N, and the feet push the platform down with N.",
      "The signs are opposite and the sizes equal because a push between two parts only passes momentum from one to the other; it makes no new momentum for the group.",
      "It makes none because total momentum changes only through forces from outside.",
      root="momentum-conservation"),
  why(f"Why is the pull only {F3(T)} N, about a third of his weight?",
      f"Three equal strands share the total of {F3(need)} N, so each carries {F3(need)} ÷ 3 = {F3(T)} N.",
      f"The total is {F3(need)} N because the strands must cancel his weight of {F3(W8)} N and still leave {F3(net)} N.",
      f"The {F3(net)} N must be left because the group is speeding up upward at {F3(a)} m/s², and its whole mass is the washer's {F3(m)} kg.",
      "Speeding up needs a leftover force because without one the velocity would not change: the platform would hang still or drift at a steady speed.",
      "Velocity changes only when there is a net force, and by an amount per second equal to net force ÷ mass.",
      root="newton2")],
 # 7 -----------------------------------------------------------------
 [why(f"Why does rope A pull with twice the washer's pull, {F3(S)} N?",
      "Rope A holds pulley 1 down against two strands of rope B, so it must match both of them together.",
      f"Both strands pull with the same {F3(T)} N because they are the two sides of one rope passing around a freely turning wheel.",
      "They would have to be equal even while the wheel turns, because any difference would be a net twist on the wheel.",
      "A net twist is impossible here because a wheel with no mass and no friction would respond by spinning up infinitely quickly.",
      "The wheel has no mass and no friction because we chose to leave them out. Real wheels have a little of both, so on a real rig the two strands differ slightly and 'exactly twice' becomes 'about twice'.",
      root="model"),
  why(f"Why does a scale under his feet read less than his weight, although he accelerates upward?",
      f"The scale reads only the push between it and his feet, N = {F3(N)} N, and that is not the only thing holding him up.",
      f"Rope B holds him up too, with {F3(T)} N at his hands, so the platform only has to supply the rest of the {F3(need)} N.",
      "Rope B pulls him up because he pulls it down, and the rope pulls back on him equally hard in the opposite direction.",
      "It pulls back equally because his grip on the rope is one interaction with two sides, and neither side can be stronger than the other.",
      "If one side were stronger, hand and rope together would start moving on their own, which is never observed.",
      root="newton3"),
  why("Why are T and N the only upward forces on the washer?",
      "Only the rope and the platform hold him: an everyday force comes either from something touching him or from gravity, and gravity pulls down.",
      f"The air touches him too and does push him up a little, but we leave it out because that push is only about {sig(buoy, 1)} N, against the {F3(need)} N he needs.",
      f"It is so small because the air lifts him only by the weight of the air whose place he takes (Archimedes' principle): about {F3(vol)} m³ of air, with a mass of only {F3(rho_air * vol)} kg.",
      f"That air weighs so little because air has a mass of only about {F3(rho_air)} kg per cubic metre, while his body has roughly {F3(rho_body)} kg per cubic metre, like water.",
      f"Air is so light because its molecules are far apart: on average roughly {sig(spacing, 1)} times as far from each other as the molecules in water, which practically touch.",
      root="measurement")],
 # 8 -----------------------------------------------------------------
 [why("Why must 3 metres of rope pass through his hands for every metre he rises?",
      "Three strands of rope B hang between the ceiling and the moving group, and each gets 1 m shorter when the group rises 1 m.",
      "Each gets shorter because its lower end (at pulley 1 or at his hands) rises with the group while its upper end stays at ceiling height.",
      "The 3 m that the strands lose must come out at his hands, because the rope keeps its total length and its other end is tied to the ceiling.",
      "It keeps its length because a taut rope stretches only very little, and here the pull hardly changes while he climbs.",
      "It stretches very little because the forces between its atoms strongly resist being pulled apart.",
      root="contact-em"),
  why(f"Why is the work {F3(T)} N × {F3(hauled)} m?",
      f"His arms pull with {F3(T)} N over a total of {F3(hauled)} m, and work is force × distance along the force.",
      f"The total is {F3(hauled)} m because his arms do two things with that same force: they pull the rope {F3(down)} m down and his own body {F3(h)} m up.",
      f"The rope comes down {F3(down)} m because the two strands at pulley 1 each get {F3(h)} m shorter, and that length runs over pulley 2 to his side.",
      f"They get {F3(h)} m shorter because pulley 1 rises {F3(h)} m toward the ceiling in the first {F3(t)} s.",
      f"It rises {F3(h)} m because its speed grows evenly from 0 to {F3(v)} m/s, so its average speed is {F3(v / 2)} m/s, and {F3(v / 2)} × {F3(t)} = {F3(h)} m.",
      f"The speed reaches {F3(v)} m/s because an acceleration of {F3(a)} m/s² means gaining {F3(a)} m/s in every second, for {F3(t)} s.",
      root="def-acceleration"),
  why(f"Why is the energy he gains {F3(PE)} J of height energy plus {F3(KE)} J of motion energy?",
      f"The {F3(need)} N holding him up does two jobs over the same {F3(h)} m: {F3(W8)} N cancels his weight, which gives {F3(W8)} × {F3(h)} = {F3(PE)} J, and {F3(net)} N speeds him up, which gives {F3(net)} × {F3(h)} = {F3(KE)} J.",
      "The first job counts as height energy, m g h, because it is the work done against gravity, and gravity can give it back if he comes down again.",
      f"The second job counts as motion energy because it equals ½ m v² = ½ × {F3(m)} × {F3(v)}² = {F3(KE)} J.",
      "They are equal because, starting from rest, force × distance = (m a) × (½ a t²), which is the same as ½ m (a t)², and a t is his speed v.",
      "We give ½ m v² its own name, kinetic energy, because this always works out: the work done by the net force equals the change in ½ m v².",
      root="def-work-energy"),
  why("Why must the work equal the energy he gains?",
      "The energy his arms put into the rope can only show up as his height (m g h) and his speed (½ m v²).",
      "It can go nowhere else because our ropes, pulleys and platform have no mass to carry energy and no friction to turn it into heat.",
      "Friction would matter because it turns part of the work into heat, and that part would be missing from height and speed.",
      "It would be missing there, but not gone, because energy can change form and never disappears.",
      "It never disappears because the laws of physics do not change as time passes, and a mathematical theorem (Noether's) turns that into a conserved quantity: energy.",
      root="energy-conservation")],
]
_W = iter(W)
def step_w(*a_, **k):
    return step(*a_, whys=next(_W), **k)

steps = [
 step_w("Trace the ropes before writing any equation",
  f"A [[{F3(m)} kg|given]] window washer is on a very light platform. [[Rope A]] ties the platform to [[pulley 1]], which can move. [[Rope B]] starts at the ceiling, goes down and around pulley 1, back up over [[pulley 2]] (fixed to the ceiling), and down to his hand. He pulls rope B down, and he, the platform, rope A and pulley 1 all speed up together, [[upward at {F3(a)} m/s²|given]]. We call [[up positive|law]].",
  r"\text{rope B: ceiling}\to\text{pulley 1}\to\text{pulley 2}\to\text{hand} \qquad \given{a=+" + sig(a) + r"\ \text{m/s}^2}",
  what_if=[("If we called down positive", f"the acceleration would be written {sig(-a)} m/s² and every force would change sign too. The pull on the rope would come out the same size."),
           ("If the platform rose at a steady speed instead", f"a would be 0, and we would get the same pull as for hanging still: {F3(T0)} N, as step 6 will show."),
           (f"If he started from rest and kept this up for {F3(t)} s", f"he would be {F3(h)} m higher and moving at {F3(v)} m/s.")],
  measure=["Film the platform next to a tape measure: from rest, height = ½·a·t², so a = 2 × height ÷ t².",
           f"Lay a phone flat on the platform and open a sensor app. A raw accelerometer reads about {F3(g)} m/s² at rest and g + a = {F3(g + a)} m/s² here, so subtract the at-rest reading to get a.",
           "Read the washer's mass from a bathroom scale while he stands still on solid ground."],
  note="Assumed: ropes vertical, no friction in the pulleys, rope A pulling where the platform stays level, and only the washer has mass. We treat his body as one block, ignoring the motion of his arms. The route of the ropes is in MIT's figure and video; we describe it here in words."),

 step_w("One light rope, one pull: call it T",
  "Rope B is [[one]] rope with almost no mass, running over freely turning pulleys. So it pulls [[equally hard everywhere]] along its length. We call that pull [[T|unknown]]. The washer pulls the rope down with T, and the rope pulls [[his hand up with T|law]]. So T is exactly what we are asked for.",
  r"F_{\text{washer on B}} = F_{\text{B on washer}} = \unknown{T} \quad \text{everywhere in rope B}",
  what_if=[(f"If he pulled {F3(dT)} N harder than needed", f"T would rise by {F3(dT)} N in all three strands, {F3(3 * dT)} N in total, and the acceleration would jump from {F3(a)} to {F3(a_more)} m/s²."),
           ("If each pulley passed on only 95% of the pull", f"the strands would no longer pull equally, and he would need {F3(T_fr)} N at his hand instead of {F3(T)} N."),
           ("If he let go of rope B", f"T would drop to 0 at once and he would fall with the platform at g = {F3(g)} m/s² (which is why real rigs have a brake or a lock).")],
  measure=[f"Tie a spring scale (a luggage scale) into rope B, more than {scale_up} m above his hands, so that it does not reach him during the first {F3(t)} s. It shows the pull in the rope at that point, which is T (multiply by {F3(g)} if it displays kilograms).",
           "Put a load cell where rope B is tied to the ceiling. It reads the pull at that end; comparing it with the scale above his hands shows how much the real pulleys lose."]),

 step_w("The washer alone: three forces, two unknowns",
  f"Three forces act on him. [[Gravity|law]] pulls down with m g = [[{F3(W8)} N|given]]. Rope B pulls up with [[T|unknown]]. The platform pushes his feet up with [[N|unknown]]. He accelerates upward, so the upward forces must beat gravity by m a = {F3(net)} N. That makes [[T + N = {F3(need)} N]]: one equation, two unknowns. We need to look at something else as well.",
  r"T + N - mg = ma \;\Rightarrow\; \hl{T+N = m(g+a)} = " + sig(need) + r"\ \text{N}",
  what_if=[("If we forgot the rope and wrote N − m g = m a", f"we would get N = {F3(need)} N, as in a lift. Here the rope at his hands carries part of that, so N is smaller."),
           (f"If he had a mass of {F3(m2)} kg", f"T + N would have to be {F3(m2 * (g + a))} N instead of {F3(need)} N."),
           ("If the platform hung still", f"T + N would be just his weight, {F3(W8)} N: {F3(net)} N less.")],
  measure=[f"Have him stand on a bathroom scale on the platform: it responds to the push between it and his feet, N. If it displays kilograms, multiply by {F3(g)} to get newtons. Use one with a needle and film it, because many digital ones freeze on one reading.",
           "Read T from a spring scale in rope B at the same moment, and add the two.",
           "Get m g on the ground: hang him in a harness from a crane scale while he is at rest."]),

 step_w("Pulley 1: two strands up, rope A down",
  "Now look at [[pulley 1]], together with the bit of rope touching it. Rope B leaves it on [[both sides|given]], going up, so it is pulled up by [[2T]]. Rope A pulls it [[down]] with a force we call S. The pulley has almost no mass, so it needs no net force: the pulls must [[balance|law]].",
  r"2T - S = 0 \;\Rightarrow\; \hl{S = 2T}",
  what_if=[("If rope B, coming down from pulley 2, were simply tied to pulley 1 instead of going around it and up to the ceiling", "only one strand would pull it up, so S would equal T instead of 2T. The moving pulley is what doubles the pull."),
           (f"If pulley 1 had a mass of {F3(mp)} kg", f"rope A would no longer get all of 2T. T would be {F4(T_p)} N and S would be {F4(S_p)} N, which is {F3(mp * (g + a))} N less than 2T."),
           ("If we wrote S = T by mistake", f"T + S = {F3(need)} N would give T = {F4(T_two)} N, which is {F3(over)}% too big.")],
  measure=["Put one load cell in rope A and one in rope B. Each reads the pull in its own rope; with good pulleys the first reads about twice the second.",
           f"Build a small model: let a light pulley ride in a hanging loop of string, with one string end tied to a hook and the other held up by a spring scale. With a {F3(kg1)} kg load under the pulley the scale reads about {F3(kg1 * g / 2)} N, half the load's weight."],
  note="S is the pull in rope A. It is also the force rope A exerts on the platform, which we are asked for too."),

 step_w("The platform: rope A up, feet down",
  "Two forces act on the [[platform]]. Rope A pulls it up with [[S]]. The washer's feet push it down with [[N|law]], the same size as the platform's push on him. It has almost no mass, so these two [[balance]]: S = N. Together with S = 2T, the platform pushes on his feet with [[twice]] the pull in his hands.",
  r"S - N = 0 \;\Rightarrow\; \hl{N = S = 2T}",
  what_if=[(f"If the platform had a mass of {F3(M)} kg", f"rope A would have to carry the platform as well: S would be {F3(S_M)} N while N would be only {F3(N_M)} N, {F3(M * (g + a))} N less."),
           ("If he pulled so gently that T were 0", "then S = 2T = 0 and N = 0: rope A would be slack and the platform would push on nothing. He and the platform would be falling freely."),],
  measure=["Place a thin scale between his shoes and the platform: it responds to N, the push between them.",
           "Put a load cell where rope A meets the platform: it reads S. With a light platform the two readings agree; the difference between them is the platform's mass × (g + a)."]),

 step_w("Draw one line around everything that rises",
  f"Here is the shortcut. Treat the washer, platform, rope A and pulley 1 as [[one object]]. N and S are now [[inside]] and cancel. From outside, only gravity pulls down, and rope B pulls up in [[three places]]: twice at pulley 1 and once at his hand. So 3T − m g = m a, and the pull is [[T = {F3(T)} N|unknown]].",
  r"3T - mg = ma \;\Rightarrow\; \unknown{T = \dfrac{m(g+a)}{3}} = \dfrac{" + sig(m) + r"\times " + sig(g + a) + r"}{3} = " + sig(T) + r"\ \text{N}",
  what_if=[("If he only wanted to hang still", f"a = 0 gives T = m g ÷ 3 = {F3(T0)} N. Pulling with {F3(T)} N, just {F3(T - T0)} N more, gives the {F3(a)} m/s²."),
           ("If a helper on the ground pulled rope B instead", f"only two strands would hold the group, and the helper would need {F4(T_two)} N. Pulling on his own rope gives the washer a third strand."),
           (f"If he pulled with only {F3(weak)} N", f"3T would be {F3(3 * weak)} N, less than his weight, and the acceleration would be {F3(a_weak)} m/s²: downward.")],
  measure=[f"Read a spring scale tied into rope B above his hands while he speeds up steadily: it should show about {F3(T)} N.",
           "Work backwards from a video: measure a, then compute m(g + a) ÷ 3 and compare with the scale.",
           f"To feel the size of it, hold up a bucket of mass {F3(T / g)} kg: its weight is about {F3(T)} N."],
  note=f"If the platform's mass is not negligible, use the total mass: a {F3(M)} kg platform raises T to {F3(T_M)} N."),

 step_w("Rope A's pull, and a check on the washer",
  f"Rope A pulls the platform with S = 2T = [[{F3(S)} N|unknown]], and N is the same size. Now check with the washer, whom the shortcut never looked at by himself: T + N = {F3(T)} + {F3(N)} = [[{F3(T + N)} N]], exactly the m(g + a) that step 3 asks for. Two thirds of it comes from the [[platform]] and one third from [[rope B in his hands]].",
  r"\unknown{S = \tfrac{2}{3}\,m(g+a)} = " + sig(S) + r"\ \text{N}, \qquad T+N = " + sig(T) + "+" + sig(N) + "=" + sig(T + N) + r"\ \text{N}\ \checkmark",
  what_if=[("If he stopped accelerating and hung still", f"rope A would pull with {F3(2 * T0)} N and rope B with {F3(T0)} N, adding up to his weight, {F3(W8)} N."),
           (f"If he accelerated at {F3(a2)} m/s² instead", f"the pull would be T = {F3(T_a2)} N and S = {F3(2 * T_a2)} N. Both grow with g + a, so {F3(a2 / a)} times the acceleration does not mean {F3(a2 / a)} times the pull."),
           ("If he stood on a scale that shows kilograms", f"it would show about {F3(scale_kg)} kg instead of {F3(m)} kg, because the rope in his hands carries the rest.")],
  measure=[f"A load cell in rope A reads its pull directly: about {F3(S)} N.",
           f"A bathroom scale under his feet responds to N, here also {F3(N)} N (a display in kilograms would show {F3(scale_kg)} kg)."],
  note=f"We ignore the air: it lifts him by about {sig(buoy, 1)} N and drags him down by very roughly {sig(drag, 1)} N at {F3(v)} m/s. The scale is assumed light. The equality of S and N holds only because we neglect the platform's mass."),

 step_w("Check it with energy: nothing comes for free",
  f"A third of the force sounds too good, so look at the distance. In the first {F3(t)} s from rest he rises [[{F3(h)} m]], but all three strands shorten by that much, so he hauls in [[3 × {F3(h)} = {F3(hauled)} m|given]] of rope. His work is {F3(T)} N × {F3(hauled)} m = [[{F3(work)} J|unknown]]. He gains {F3(PE)} J of height energy and {F3(KE)} J of motion energy: together [[{F3(PE + KE)} J|unknown]]. It matches.",
  r"\hl{T\cdot 3h} = " + sig(work) + r"\ \text{J} \;=\; mgh+\tfrac12 mv^2 = " + sig(PE) + "+" + sig(KE) + r"\ \text{J}",
  what_if=[("If only two strands held him up (as with a helper on the ground pulling)", f"the pull would be {F4(T_two)} N, but with only 2 m of rope per metre risen. The work would be {F4(T_two)} × {F3(2 * h)} = {F3(T_two * 2 * h)} J: the same."),
           (f"If he climbed {F3(climb)} m this way", f"he would have to pull {F3(climb * hauled / h)} m of rope through his hands. The force is a third, the distance is three times as long."),
           ("If friction in the pulleys wasted energy", f"his work would have to be more than {F3(PE + KE)} J for the same motion, so T would be more than {F3(T)} N.")],
  measure=["Put tape marks on rope B every 10 cm and count how many pass through his hands while a tape measure shows how far the platform rises. The ratio should be 3.",
           "Read the pull from a spring scale in rope B and multiply by the length of rope hauled in: that is the work in joules.",
           "Film the platform: the height gives m g h, and the distance moved between frames ÷ time between frames gives v for ½ m v²."],
  note="This counts the mechanical work his arms deliver. His body uses several times more energy than that, most of which ends up as heat."),
]

exercise(
 "28-window-washer", 28, "The window washer who lifts himself", "Newton's laws: pulleys",
 "PS.2.3 Window Washer Problem",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-2-newtons-laws/ps-2-3-window-washer-problem/",
 "A window washer (mass m) lifts himself on a platform so light that we ignore its mass. Two ropes and two pulleys hold him up. Rope A links the platform to pulley 1, which is free to move up and down. Rope B is tied to the ceiling, goes down around pulley 1, up over pulley 2 (fixed to the ceiling), and comes down to his hand. When he hauls rope B down, he and the platform gain upward speed at a steady rate a. The ropes and pulleys have no mass and no friction. How hard does he pull on rope B, and how hard does rope A pull on the platform?",
 [("m", "mass of the washer", f"{sig(m)} kg (our example)"), ("a", "upward acceleration", f"{sig(a)} m/s² (our example)"), ("g", "acceleration of free fall", f"{sig(g)} m/s²")],
 steps,
 r"F_{\text{washer on B}} = T = \dfrac{m(g+a)}{3}, \qquad F_{\text{A on platform}} = 2T = \dfrac{2m(g+a)}{3}",
 "Pull on rope B: matches MIT. MIT's solution video uses the same combined system and gets (m_platform + m_washer)(g + a)/3; the problem sets the platform's mass to zero, which gives our m(g + a)/3. Pull of rope A: MIT asks for it too, but the solution video does not state a value. Our 2m(g + a)/3 is our own step: rope B pulls the moving pulley up on both sides (as MIT's setup video also says), and rope A must balance both pulls. Solving object by object gives the same two results, and an energy balance and a step-by-step simulation confirm the pull on rope B.",
 course="8.01", verified="official",
)
