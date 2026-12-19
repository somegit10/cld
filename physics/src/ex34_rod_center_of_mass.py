import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# Example numbers (ours, not MIT's: the original is symbolic)
L, M = 1.2, 0.6                 # m, kg
thick = 0.01                    # m, rod thickness
lam = M / L                     # uniform rod, kg/m
xu = lam * L ** 2 / 2 / M       # uniform rod: centre of mass
l0 = 3 * M / L                  # non-uniform rod: density at the right end
xn = l0 * L ** 2 / 4 / M        # non-uniform rod: centre of mass
dens = lambda x: l0 * x ** 2 / L ** 2
left = lambda x: (x / L) ** 3   # non-uniform rod: fraction of the mass left of x

# --- Check 1: brute force, chop each rod into many slices and average (no calculus)
def slices(f, a=0.0, b=L, n=200000):
    """(total mass, mass-weighted mean position) of density f between a and b"""
    d = (b - a) / n; m = s = 0.0
    for i in range(n):
        x = a + (i + .5) * d; dm = f(x) * d; m += dm; s += x * dm
    return m, s / m
for f, want, n in ((lambda x: lam, xu, "uniform"), (dens, xn, "non-uniform")):
    m, c = slices(f)
    check(m, M, n + " mass from slices", rel=1e-8); check(c, want, n + " centre of mass from slices", rel=1e-8)
check(xu, L / 2, "uniform closed form"); check(xn, 3 * L / 4, "non-uniform closed form")
# --- Check 2: split each rod into two halves, then combine the halves as two lumps
for f, want in ((lambda x: lam, xu), (dens, xn)):
    (ma, ca), (mb, cb) = slices(f, 0, L / 2), slices(f, L / 2, L)
    check((ma * ca + mb * cb) / (ma + mb), want, "two halves combined", rel=1e-8)
check(slices(dens, 0, L / 2)[0] / M, left(L / 2), "1/8 of the mass in the left half", rel=1e-8)
check(slices(dens, 0, xn)[0] / M, left(xn), "mass left of the centre of mass", rel=1e-8)
# --- Check 3: origin in the middle gives 0 for the uniform rod
check(1 + slices(lambda x: lam, -L / 2, L / 2)[1], 1, "origin in the middle", rel=1e-8)
# --- Check 4: scales at the two ends (torque about the left end): right scale / M = x_cm / L
sc = lambda x: M * x / L
def torque(f, p, n=200000):     # sum of dm * (x - p); must vanish at the balance point
    d = L / n
    return sum(f((i + .5) * d) * d * ((i + .5) * d - p) for i in range(n))
check(1 + torque(dens, xn), 1, "no net turning effect about 3L/4", rel=1e-8)

# Two-lump warm-up
ma, mb = 0.1, 0.2
two = lambda a, b: (a * 0 + b * L) / (a + b)
x2 = two(ma, mb)
three = (mb * L + 0.3 * L / 2) / (ma + mb + 0.3)
# Other what-if rods
xl = 2 * L / 3                                  # density proportional to x
check(slices(lambda x: x)[1], xl, "linear density", rel=1e-8)
xc = 4 * L / 5                                  # density proportional to x cubed
check(slices(lambda x: x ** 3)[1], xc, "cubic density", rel=1e-8)
half_mass = L / 2 ** (1 / 3)
check(left(half_mass), 0.5, "half-mass point")
lump = (M * xu + 0.2 * L) / (M + 0.2)           # 0.2 kg lump glued to the right end
dx = 0.01
def coarse(n):                                  # each slice labelled by its LEFT edge
    d = L / n; return sum(i * d for i in range(n)) / n
g = lambda kg: sig(kg * 1000)
pct = lambda f: sig(100 * f)

W = [
 [why("Why weight each position by its mass, instead of taking a plain average?",
      "Because the centre of mass is meant to be the one point that moves as if all the mass were gathered there, and the mass-weighted average is the point that does this.",
      "It does this because total mass × its velocity equals the total momentum of all the pieces.",
      "That equality holds because, if you ask how fast the sum of (mass × position) changes, each term changes at the rate mass × velocity, which is that piece's momentum.",
      "Each piece's momentum contains its mass because momentum is mass × velocity: at the same velocity, a piece with twice the mass carries twice the momentum.",
      "Momentum is built with that mass factor because mass × velocity, added over all the pieces, is the total that stays constant when nothing outside pushes; plain velocities added together do not.",
      root="def-momentum"),
  why("Why divide by the total mass?",
      "Because then the weights are shares of the whole (each mass ÷ total mass), and those shares add up to 1.",
      "Shares must add up to 1 because an average has to pass a simple test: if every piece sat at the same place X, the answer must be X.",
      "Dividing by the total passes the test because the sum is then (m₁X + m₂X) ÷ (m₁ + m₂), and the top equals (m₁ + m₂)X.",
      "The top equals (m₁ + m₂)X because a shared factor can be pulled out of a sum.",
      "A shared factor can be pulled out because a rectangle X tall and m₁ + m₂ wide is exactly an X-by-m₁ rectangle next to an X-by-m₂ rectangle: the same area counted two ways.",
      root="math"),
  why(f"Why does the example land at {sig(x2)} m, nearer the heavier lump?",
      f"Because the heavier lump holds {sig(mb)} of the {sig(ma + mb)} kg, two thirds of the mass, so the average lies two thirds of the way from the light lump to the heavy one.",
      "The share of the mass equals the share of the way because only the heavy lump adds anything to the sum: the result is (its share) × (its position).",
      "The light lump adds nothing because its position is 0, and any mass × 0 is 0.",
      "Its position is 0 because we chose to start measuring at that lump.",
      "We may start anywhere because moving the starting point shifts the label of each lump and of their average by the same amount, so the average stays at the same physical place.",
      root="def-coordinates")],
 [why("Why put x = 0 at the left end?",
      "Because then the rod simply runs from x = 0 to x = L, which makes the later sum start at 0 and stop at L.",
      "It runs from 0 to L because the left end is our zero mark and the right end is one rod length away, on the positive side.",
      "The right end is on the positive side because we chose positive to point from the left end to the right end.",
      "We had to choose because the rod itself carries no zero mark and no plus sign.",
      "It carries none because positions are numbers people attach to places; another choice would change the numbers but not the spot on the rod.",
      root="def-coordinates"),
  why("Why is one number, x, enough to say where a bit of the rod is?",
      "Because a thin straight rod is spread out along one direction only; sideways, every bit is practically at zero.",
      f"Sideways they are practically at zero because the axis runs down the rod's middle, and a round rod {sig(thick * 100)} cm thick has no bit farther than about {sig(thick * 50)} cm from it.",
      f"That small distance can be ignored because it is only about {sig(100 * thick / 2 / L, 2)}% of the rod's length.",
      "It is such a small share because we chose to study a rod that is thin compared with its length.",
      "We chose a thin rod because it turns a three-dimensional problem into a sum along one line, which is the simplest case with mass spread out.",
      root="model")],
 [why("Why is the mass per metre simply M ÷ L?",
      "Because the rod is uniform: every metre holds the same mass, so the total is shared out equally over the length.",
      "Every metre holds the same mass because the material and the thickness are the same all along, so equal lengths contain equal volumes of the same stuff.",
      "Equal volumes of the same solid have the same mass because they contain practically the same number of the same atoms.",
      "They contain practically the same number because the atoms in a solid sit at nearly fixed distances from their neighbours.",
      "The distances are nearly fixed because the atoms attract each other when slightly too far apart and repel when pressed too close, so they settle in between.",
      "They attract and repel this way because of how their electrons and nuclei arrange themselves: electric forces, acting under the rules of quantum mechanics.",
      root="quantum"),
  why(f"Why would half of the rod still have λ = {sig(lam)} kg/m?",
      f"Because half the rod has half the mass and half the length, {sig(M / 2)} kg over {sig(L / 2)} m, and the two halvings cancel in the division.",
      "Half the length has half the mass because cutting in the middle gives two pieces of equal length, and here equal lengths have equal mass.",
      "Equal lengths have equal mass because the problem says the rod is uniform.",
      "We can treat 'uniform' as exact because a carefully made rod comes close to it, and small flaws move the balance point only a little.",
      "They move it only a little because each bit of extra or missing mass counts only by its share of the whole rod's mass; calling that effect zero is our simplification.",
      root="model")],
 [why("Why cut the rod into slices at all?",
      "Because the averaging rule needs one position for each piece, and the whole rod has no single position: its bits lie everywhere from 0 to L.",
      "A thin slice solves this because all its bits lie within dx of each other, so one label x is nearly right for all of them.",
      "Nearly right is good enough because the mistake in each slice's position is never more than dx.",
      "So the mistake in the final average is never more than dx either, because an average of mistakes cannot be bigger than the biggest one.",
      "That mistake can be removed completely because we may cut thinner and thinner, making dx as small as we like; the value the sum settles on is the integral.",
      root="math-calculus"),
  why("Why does a slice have mass λ × dx?",
      "Because λ is the mass of each metre, and the slice is dx metres long.",
      "We may multiply like this because equal slices have equal masses and the masses of slices placed side by side add up, so mass grows in step with length.",
      "The masses add up because joining pieces of solid changes their total mass by far too little to notice.",
      "The change is that small because, by E = mc², mass can only change if energy is given off or taken in, and joining two pieces involves only the energy of the bonds across the join, at most a few electronvolts for each atom there.",
      "A few electronvolts is tiny here because one atom's own mass corresponds to about a billion electronvolts or more (about a billion for hydrogen, about 50 billion for iron).",
      root="measurement")],
 [why("Why does adding up x·dx from 0 to L give L²/2?",
      "Because each x·dx is the area of a thin strip, x tall and dx wide, so the total is the area under the line y = x.",
      "That area is L²/2 because the line climbs steadily from 0 to L, making a right triangle with base L and height L, and such a triangle has half the area of an L-by-L square.",
      "It is half the square because the square's diagonal splits it into two triangles of equal area.",
      "The two triangles have equal area because one is the mirror image of the other across the diagonal.",
      "Mirror images have equal area because reflecting a shape keeps every distance inside it the same.",
      root="math"),
  why("Why can λ be taken outside the sum?",
      "Because every slice of this uniform rod has the same λ, and a factor shared by every term can be pulled out.",
      "It can be pulled out even with endlessly thin slices because it can be pulled out of every sum with a limited number of slices; if each of those sums is multiplied by λ, the value they settle on is multiplied by λ too.",
      "It can be pulled out of a sum with any number of slices because we can add the slices on one at a time, each time using the rule for two terms: λ·a + λ·b = λ·(a + b).",
      "The rule for two terms holds because a rectangle λ tall and a + b wide is the two rectangles λ-by-a and λ-by-b put side by side.",
      "Putting them side by side gives the same total because area only counts how much surface is covered, and cutting a rectangle in two neither adds nor removes any.",
      root="math"),
  why("Why does the rod's total mass M drop out of the answer?",
      "Because M appears once on top, inside λ = M/L, and once underneath, where we divide by the total mass.",
      "It appears on top because making the rod twice as heavy makes every slice twice as heavy.",
      "That changes nothing in the average because each slice's share of the total stays the same.",
      "Only the shares matter because the average is the sum of (share × position) over the slices.",
      "The average can be written that way because dividing a whole sum by M is the same as dividing each term by M first.",
      root="math")],
 [why("Why must a uniform rod's centre of mass be in the middle, even without a calculation?",
      "Because swapping the rod's two ends gives an identical rod, so the swap must leave the centre of mass where it was, and the middle is the only point on the rod that the swap leaves in place.",
      "Only the middle stays because the swap sends a point at distance x from the left end to distance x from the right end, which is L − x from the left, and x = L − x only when x = L/2.",
      "It lands at distance x from the right end because the end it was measured from has moved there, and the point's distance to that end did not change.",
      "That distance did not change because turning a rod around only points it another way; it does not stretch or squeeze it.",
      "Pointing it another way does not stretch it because the forces that set the spacing of its atoms work the same in every direction (we ignore gravity's tiny bending or stretching of the rod).",
      root="space-symmetry"),
  why("Why do the two halves cancel when we measure from the middle?",
      "Because for every slice a distance s to the right there is an equally heavy slice a distance s to the left, and their contributions, +s × mass and −s × mass, add to zero.",
      "Their signs are opposite because positions to the right of zero count as positive and positions to the left as negative.",
      "The two slices fall on opposite sides of zero because this time we put zero at the middle of the rod.",
      "We may put zero there because the choice of origin is ours and can be made again for a second calculation.",
      "We can choose again because an origin is only a label: a correct result must point to the same spot on the rod for every choice.",
      root="def-coordinates"),
  why("Why do 'L/2 from the left end' and '0 from the middle' mean the same spot?",
      f"Because moving the zero mark {sig(L / 2)} m to the right lowers every slice's position number by {sig(L / 2)} m, and lowers the average by {sig(L / 2)} m too: from {sig(xu)} m to 0.",
      "The average drops by the full amount because each slice passes on the drop in proportion to its share of the mass, and the shares add up to 1.",
      "The shares add up to 1 because the slices together make up the whole rod, nothing missing and nothing counted twice.",
      "Nothing is missing or doubled because each slice starts exactly where the one before it ends.",
      "They join up exactly because that is how we cut: neighbouring slices share the same cutting mark.",
      root="math")],
 [why("Why must all the slice masses add up to M?",
      "Because the slices together are the rod, and M is what we called the mass of the whole rod.",
      "The slices together are the rod because the sum runs from one end, x = 0, to the other, x = L, without gaps.",
      "We stop at those two marks because there is no rod beyond them, so there is no mass to count there.",
      "There is nothing else to count because the problem describes one bare rod: no handle, no hook, no end caps.",
      "We keep it bare because then the density formula describes every bit of mass there is; a real tapered rod would only follow such a formula approximately.",
      root="model"),
  why("Why does adding up x²·dx from 0 to L give L³/3?",
      "Because x³/3 is the quantity whose rate of change is x², so building up x² from 0 to L builds up L³/3.",
      "Its rate of change is x² because when x grows by a small step h, x³/3 grows by x²h + xh² + h³/3, and dividing by h leaves x² + xh + h²/3.",
      "The extra parts xh and h²/3 do not count because they shrink to nothing as h shrinks to nothing.",
      "We let h shrink to nothing because a rate of change at a point means the value reached with ever smaller steps.",
      "That meaning is what ties it to the sum: across one thin slice x³/3 grows by almost exactly x² × dx, so adding up all the slices gives its whole growth, and the small errors vanish as the slices get thinner without end.",
      root="math-calculus"),
  why(f"Why is the right end 3 times as dense as the uniform rod ({sig(l0)} instead of {sig(lam)} kg/m)?",
      "Because the factor x²/L² averages only 1/3 along the rod, so the peak density must be 3 times the average density to give the same total mass.",
      "It averages 1/3 because its sum along the rod is L/3, and an average is the sum divided by the length L.",
      "Its sum is L/3 because adding up x² gives L³/3, and the formula also divides by L².",
      "Adding up x² gives L³/3 because x³/3 is the quantity whose rate of change is x², and it grows from 0 to L³/3 along the rod.",
      "Knowing the rate of change is enough because each small growth of x³/3 is very nearly x² × dx, so adding up all those pieces gives back its whole growth, exactly so as the slices get endlessly thin.",
      root="math-calculus")],
 [why("Why does adding up x³·dx from 0 to L give L⁴/4?",
      "Because x⁴/4 is the quantity whose rate of change is x³.",
      "Its rate of change is x³ because when x grows by a small step h, x⁴ grows by 4x³h plus pieces containing h², h³ and h⁴, and a quarter of 4x³h is x³h.",
      "The main piece is 4x³h because (x + h)⁴ is four brackets multiplied together, and there are exactly four ways to take h from one bracket and x from the other three.",
      "Only that piece survives because after dividing by h every other piece still contains h, and h shrinks to nothing.",
      "We let h shrink to nothing because that is what a rate of change at a point means; it also ties it to the sum, since across one thin slice x⁴/4 grows by almost exactly x³ × dx, and adding up the slices gives its whole growth, L⁴/4.",
      root="math-calculus"),
  why(f"Why is there one more factor x here than in the mass sum of step 7?",
      "Because step 7 added up slice masses, while here each slice mass is also multiplied by its position x.",
      "We multiply by position because the centre of mass is an average of positions, with the masses only acting as weights.",
      "Both are needed because mass alone says how much there is, not where it is: the same total mass could be anywhere along the rod.",
      "Where it is matters because the total momentum of the moving pieces is total mass × the velocity of this weighted average, and the velocity of a point is how its position changes.",
      "The total momentum has that form because each piece's entry in the sum, mass × position, changes at the rate mass × velocity, and that is exactly the piece's momentum.",
      root="def-momentum"),
  why(f"Why does the rod balance at {sig(xn)} m although only {pct(left(xn))}% of its mass is on the left of that point?",
      "Because balancing compares mass × distance from the support on the two sides, not just mass; the left side has less mass, but on average it sits farther away.",
      "Mass × distance is what must match because the rod stays balanced only if, in a tiny tip, gravity does no work in total: what it gives to the sinking side it takes back from the rising side.",
      "That makes mass × distance count because gravity's work on each bit is its weight × how far it sinks, and in a tiny tip a bit twice as far from the support moves twice as far up or down.",
      "It moves twice as far because the stiff rod turns as one piece: every bit turns through the same small angle, and the path it follows is that angle × its distance from the support.",
      "Weight × that movement is the right thing to add up because work is defined as force × distance along the force, and work is what becomes energy of motion; with no work in total, nothing sets the rod turning.",
      root="def-work-energy"),
  why("Why is the centre of mass to the right of the middle?",
      f"Because every slice left of the middle has a heavier partner equally far to the right of it, so measured from the middle the right side wins the average. (In total the right half holds {pct(1 - left(L / 2))}% of the mass.)",
      "The partner on the right is heavier because it has the larger x, and this rod's mass per metre, λ₀x²/L², is larger wherever x is larger.",
      "It is larger there because λ₀ and L are the same all along the rod, while x² grows when x grows.",
      "x² grows with x because it is the area of a square with side x, and a square with a longer side covers the smaller square completely with some area left over.",
      "Some is left over because the longer side sticks out past the shorter one, and that extra strip has an area bigger than zero.",
      root="math"),
  why(f"Why is {pct(left(xn))}% of the mass to the left of {sig(xn)} m?",
      f"Because the mass between the left end and x is the fraction (x/L)³ of the whole, and here x/L is {sig(xn / L)}, whose cube is about {sig(left(xn))}.",
      "That fraction is a cube because adding up λ₀x²/L² from 0 to x gives λ₀x³/(3L²), and dividing by the whole mass, λ₀L/3, leaves x³/L³.",
      "Adding up gives x³/3 (times λ₀/L²) because x³/3 is the quantity that starts at 0 and whose rate of change is x².",
      "We look for that quantity because the mass counted so far grows at exactly the rate λ: moving the mark on by a small dx adds one more slice, λ dx.",
      "Matching the start and the rate is enough because two quantities that start equal and always change at the same rate can never drift apart.",
      root="math-calculus")],
]
_W = iter(W)
def step_w(*a, **k):
    return step(*a, whys=next(_W), **k)

steps = [
 step_w("What we are looking for: an average position",
  f"The [[centre of mass]] is the average position of an object's mass, where [[heavier pieces count more|law]]. Warm-up: put {sig(ma)} kg at 0 and {sig(mb)} kg at {sig(L)} m. Multiply each position by its mass, add, and divide by the total mass. The result is [[{sig(x2)} m|unknown]], closer to the heavier lump.",
  r"\law{x_\text{cm} = \frac{m_1x_1+m_2x_2}{m_1+m_2}} = \frac{" + f"{sig(ma)}" + r"\times 0 + " + f"{sig(mb)}" + r"\times " + sig(L) + "}{" + sig(ma + mb) + r"} = \unknown{" + sig(x2) + r"\ \text{m}}",
  what_if=[("If both lumps were equally heavy", f"the centre of mass would be halfway, at {sig(two(1, 1))} m."),
           ("If we swapped the two lumps", f"it would move to {sig(two(mb, ma))} m: still twice as close to the heavy lump as to the light one."),
           (f"If we added a 0.3 kg lump at {sig(L / 2)} m", f"the average would be pulled toward that lump, from {sig(x2)} m to {sig(three)} m.")],
  measure=["Tape two lumps to a very light stick, lay it across a pencil and slide it until it balances; measure from the middle of the lighter lump (our x = 0) to the pencil with a ruler.",
           "Weigh each lump on a kitchen scale, measure its position with a tape, and calculate the average."],
  note="Balancing finds the centre of gravity. It is the same point as the centre of mass when gravity is equally strong all along the object, which is true to extreme accuracy for a hand-sized rod."),

 step_w("Lay a ruler along the rod",
  f"Our rod is thin and [[{sig(L)} m|given]] long. We put [[x = 0 at its left end|law]] and let x grow toward the right end, which is then at x = L. Because the rod is thin, [[one number, x,]] says where each bit of it is.",
  r"\text{left end: } x=0 \qquad \text{right end: } x=\given{L}=" + sig(L) + r"\ \text{m}",
  what_if=[("If x = 0 were at the middle instead", f"the ends would be at {sig(-L / 2)} m and +{sig(L / 2)} m. The numbers change; the rod does not. We use this choice as a check in step 6."),
           ("If x grew toward the left, still from the left end", f"the right end would be at {sig(-L)} m and our final answers would become negative, but mark the same spots on the rod.")],
  measure=["Lay a tape measure along the rod with its zero at the left end and read the right end.",
           "Use calipers for the thickness, to confirm it is much smaller than the length."],
  note=f"We picture a round rod about {sig(thick * 100)} cm thick. For a short, fat object you would also need the sideways positions."),

 step_w("How much mass is in each metre?",
  f"The rod is [[uniform|given]]: the same all along. So its mass [[M = {sig(M)} kg|given]] is shared equally over its length. The mass per metre, called [[λ]] (lambda), is M ÷ L = [[{sig(lam)} kg/m|unknown]]. It is the same at every point, so half of the rod would have the same λ.",
  r"\hl{\lambda = \frac{M}{L}} = \frac{" + sig(M) + "}{" + sig(L) + r"} = \unknown{" + sig(lam) + r"\ \text{kg/m}}",
  what_if=[(f"If the same {sig(M)} kg were stretched to {sig(2 * L)} m", f"each metre would hold only {sig(M / (2 * L))} kg."),
           ("If we cut the rod in half", f"each half would have {sig(M / 2)} kg and {sig(L / 2)} m, and still {sig(M / 2 / (L / 2))} kg/m."),
           ("If the mass were doubled at the same length", f"λ would double to {sig(2 * M / L)} kg/m.")],
  measure=["Weigh the rod on a kitchen scale, measure its length with a tape, and divide.",
           f"Cut a spare piece {sig(10)} cm long from the same stock and weigh it: it should read {g(lam * 0.1)} g."],
  note="A kitchen scale actually senses the downward push on it and converts that push into kilograms."),

 step_w("Cut the rod into thin slices",
  f"The averaging rule needs one position per piece, so we [[cut the rod into thin slices]]. A slice at position x with length dx has mass [[dm = λ dx|law]]. For example, a {sig(dx * 100)} cm slice has mass {sig(lam)} × {sig(dx)} = [[{sig(lam * dx)} kg|unknown]], or {g(lam * dx)} grams.",
  r"\hl{dm = \lambda\,dx} \qquad " + sig(lam) + r"\times" + sig(dx) + r" = \unknown{" + sig(lam * dx) + r"\ \text{kg}}",
  what_if=[("If we used only 4 slices and labelled each by its left edge", f"the average would come out as {sig(coarse(4))} m instead of {sig(xu)} m: too far left, because each slice's mass really lies to the right of its left edge."),
           ("If we used 120 slices, labelled the same way", f"we would get {sig(coarse(120))} m. Thinner slices shrink the mistake."),
           (f"If a slice were {sig(2 * dx * 100)} cm long", f"it would have {g(lam * 2 * dx)} g: twice the length, twice the mass.")],
  measure=[f"Saw {sig(10)} pieces off a spare rod, each {sig(dx * 100)} cm long once it is cut, and weigh them together: {g(10 * lam * dx)} g in total means {g(lam * dx)} g each.",
           "Without cutting: weigh the rod and multiply by the slice's share of the length, dx ÷ L."],
  note="The symbol dx means a length that we will make smaller and smaller."),

 step_w("Add up all the slices: the uniform rod",
  f"Now use step 1's rule with slices: multiply each slice's mass by its position, add from 0 to L, and divide by M. The [[same λ is in every slice]], so it comes outside. The sum of x·dx is the area of a [[triangle]], L²/2. The total mass M cancels, leaving [[L/2 = {sig(xu)} m|unknown]].",
  r"x_\text{cm} = \frac1M\int_0^L x\,\lambda\,dx = \frac{\lambda}{M}\cdot\frac{L^2}{2} = \unknown{\frac L2} = " + sig(xu) + r"\ \text{m}",
  what_if=[(f"If the rod weighed {sig(2 * M)} kg instead", f"the answer would still be {sig(xu)} m: every slice is twice as heavy, but so is the total."),
           (f"If the rod were {sig(1.5 * L)} m long", f"the centre of mass would be at {sig(1.5 * L / 2)} m, again the middle."),
           (f"If a small 0.2 kg lump were glued to the right end", f"the whole thing would average to {sig(lump)} m, pulled to the right by {sig((lump - xu) * 100)} cm.")],
  measure=[f"Balance the rod on a pencil and measure from the left end to the pencil: {sig(xu * 100)} cm.",
           f"Rest each end on its own kitchen scale. Each scale should show {g(sc(xu))} g; the right reading ÷ the sum of both readings is the centre of mass as a fraction of L.",
           "Hold the rod level on two fingers and slide them slowly together: they meet under the centre of mass."],
  note="For the two scales, each end should rest on a narrow edge so the supports are exactly L apart."),

 step_w("Check it without calculus",
  f"A uniform rod looks [[the same with its ends swapped|law]], so its centre of mass must be in the [[middle]]. Now put x = 0 at the middle: each slice on the right is matched by an equal slice on the left, and they [[cancel]]. The average is 0, which is the [[same spot|unknown]] as L/2 from the left end.",
  r"x'_\text{cm} = \frac1M\int_{-L/2}^{L/2} x'\,\lambda\,dx' = \unknown{0} \quad(\text{measured from the middle})",
  what_if=[("If we measured from the right end, with x growing to the left", f"we would get {sig(L - xu)} m again, because the middle is equally far from both ends."),
           ("If only the right half of the rod existed", f"there would be nothing on the left to cancel it: measured from the rod's old middle, its centre of mass would be at +{sig(L / 4)} m."),
           (f"If a calculation gave L/3 = {sig(L / 3)} m for a uniform rod", f"we would know at once it was wrong: swapping the ends would move that point to {sig(L - L / 3)} m, yet the rod would be the same.")],
  measure=[f"Balance the rod and measure from its left end to the pencil. Turn it end for end, balance it again, and measure from the end that is now on the left: a uniform rod gives {sig(xu * 100)} cm both times (the next rod would give {sig(xn * 100)} cm and {sig((L - xn) * 100)} cm).",
           "Fold a string as long as the rod in half to find the middle, then compare it with the balance point."],
  note="The symmetry shortcut only works when the mass itself is arranged symmetrically, not just the shape. The next rod is different."),

 step_w("A harder rod: light on the left, heavy on the right",
  f"Now take a rod with the same L and M whose mass per metre grows like x²: [[λ(x) = λ₀x²/L²|given]]. First find λ₀, the value at the right end. [[All the slices must add up to M|law]]. The sum of x²·dx is L³/3, so M = λ₀L/3, and [[λ₀ = 3M/L = {sig(l0)} kg/m|unknown]], three times the uniform rod's value.",
  r"M=\int_0^L \lambda_0\frac{x^2}{L^2}\,dx = \frac{\lambda_0 L}{3} \;\Rightarrow\; \hl{\lambda_0=\frac{3M}{L}} = \unknown{" + sig(l0) + r"\ \text{kg/m}}",
  what_if=[("At the middle of this rod", f"the density is only {sig(dens(L / 2))} kg/m: half the distance from the left end gives a quarter of the right end's value."),
           ("If the density grew in a straight line, λ₀x/L", f"the right end would need only 2M/L = {sig(2 * M / L)} kg/m to give the same {sig(M)} kg."),
           (f"If we wrongly used λ₀ = M/L = {sig(lam)} kg/m", f"the slices would add up to only {sig(lam * L / 3)} kg, a third of the rod.")],
  measure=[f"Cut the last {sig(dx * 100)} cm off the right end of a spare copy and weigh it on a scale that shows tenths of a gram: about {sig(1000 * slices(dens, L - dx, L, 2000)[0], 2)} g. The {sig(dx * 100)} cm just right of the middle should be about {sig(1000 * slices(dens, L / 2, L / 2 + dx, 2000)[0], 2)} g. Use a thin saw: whatever turns to sawdust is missing from the reading.",
           "If the rod is one solid material, measure its cross-section area with calipers at several places and multiply by the material's density (kg/m³): area × density = mass per metre."],
  note="You could make such a rod as a solid cone with its point at the left: its cross-section area grows like x². When we say this rod's density, we mean its mass per metre; that is exactly zero only at the very tip."),

 step_w("Find the heavy-ended rod's centre of mass",
  f"Same rule, but each slice now has mass λ₀x²dx/L². Multiplying by the position x gives [[x³]], whose sum is L⁴/4. The result is [[3L/4 = {sig(xn)} m|unknown]], well [[to the right of the middle]]. Notice that only [[{pct(left(xn))}% of the mass|warn]] lies to the left of this point, yet the rod balances there.",
  r"x_\text{cm}=\frac1M\int_0^L x\,\lambda_0\frac{x^2}{L^2}\,dx=\frac{\lambda_0L^2}{4M}=\unknown{\frac{3L}{4}} = " + sig(xn) + r"\ \text{m}",
  what_if=[("If the density grew like x instead of x²", f"the centre of mass would be at 2L/3 = {sig(xl)} m: the mass is less crowded toward the right end."),
           ("If it grew like x³", f"it would move on to 4L/5 = {sig(xc)} m, closer still to the right end."),
           ("If we looked for the point with half the mass on each side", f"we would get {sig(half_mass)} m, which is {sig((half_mass - xn) * 100, 2)} cm too far right. The rod would not balance there.")],
  measure=[f"Balance the rod on a pencil: it should balance {sig(xn * 100)} cm from the light end.",
           f"Rest each end on its own kitchen scale: the heavy end's scale should show {g(sc(xn))} g and the light end's {g(M - sc(xn))} g. The heavy-end reading ÷ the total is {sig(sc(xn) / M)}, the centre of mass as a fraction of L.",
           "Hang the rod level from a single string and slide the loop until the rod stays level; measure from the light end to the loop."],
  note="Check on the size: the answer must lie between the middle and the right end, because density only ever increases to the right. It does."),
]

exercise(
 "34-centre-of-mass-of-a-rod", 34, "Where does a rod balance?", "Centre of mass",
 "17.5 Worked Example: Center of Mass of a Uniform Rod (with Example 10.3 of the course textbook, Chapter 10)",
 "https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/pages/week-5-momentum-and-impulse/17-5-worked-example-center-of-mass-of-a-uniform-rod/",
 "A thin straight rod has length L and mass M. (a) Its mass is spread evenly. How far from the left end is its centre of mass? (b) Another rod has the same L and M, but its mass per metre grows from the left end as λ(x) = λ₀x²/L². Find λ₀ and the new centre of mass.",
 [("L", "length of the rod", f"{sig(L)} m (our example)"), ("M", "mass of the rod", f"{sig(M)} kg (our example)"), ("λ(x)", "mass per metre of the second rod", "λ₀x²/L²")],
 steps,
 r"\text{(a) } x_\text{cm}=\frac L2 \qquad \text{(b) } \lambda_0=\frac{3M}{L},\;\; x_\text{cm}=\frac{3L}{4}\quad(\text{from the left end})",
 "All three results, L/2, λ₀ = 3M/L and 3L/4, agree with MIT's written solution in the course textbook (Chapter 10, Example 10.3), which is what we compared against. MIT's video 17.5 covers the uniform rod; we could not open its transcript, so we have not compared with the video itself. The example numbers are ours.",
 course="8.01", verified="official",
)
