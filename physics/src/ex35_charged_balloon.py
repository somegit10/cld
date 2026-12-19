import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import step, exercise, check, sig, why

# ---------------------------------------------------------------------------
# 8.02X (Spring 2005) Problem Set 2, Problem 5 (Young & Freedman 23.39).
# (a) potential of an evenly charged spherical shell = potential of a solid conducting ball, same R and q.
# (b) balloon, R = 15 cm, 1200 V: charge?   (c) dangerous?
# MIT: (a) V = q/(4 pi eps0 R) for both; (b) q = V R / k = 20 nC; (c) no, the net charge is very small.
# ---------------------------------------------------------------------------
V0 = 1200.0            # V
R = 0.15               # m
eps0 = 8.8541878128e-12
e = 1.602176634e-19
g = 9.8
pi = math.pi
k = 1 / (4 * pi * eps0)
qt = 10.0e-9           # C, our trial charge
r3 = 0.30              # m, example point outside
qb = 1.00e-9           # C, test bead
E_air = 3.0e6          # V/m, rough breakdown strength of air (cm-size gaps)


def sci(x, n=3):
    ex = int(math.floor(math.log10(abs(x))))
    man = x / 10 ** ex
    if round(abs(man), n - 1) >= 10:
        man /= 10; ex += 1
    sup = str(ex).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    sign = "\u2212" if x < 0 else ""
    return f"{sign}{abs(man):.{n - 1}f} × 10{sup}"


def s(x, n=3):
    """n significant figures, keeping trailing zeros."""
    if x == 0:
        return "0"
    x = float(f"{x:.12g}")
    dd = n - 1 - int(math.floor(math.log10(abs(x))))
    out = f"{x:.{dd}f}" if dd > 0 else f"{round(x, dd):.0f}"
    return out.replace("-", "\u2212")


def simpson(f, a, b, n=2000):
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


# --- brute force: cut the shell into rings and add their Coulomb potentials / fields on the axis ---
def V_rings(q, z, n=20000):
    tot = 0.0
    for i in range(n):
        t = (i + 0.5) / n                 # cos(theta) = 1 - 2 t^2: crowds rings near the singular end
        cs = 1 - 2 * t * t
        tot += k * q * (2 * t / n) / math.sqrt(R * R + z * z - 2 * R * z * cs)
    return tot


def E_rings(q, z, n=20000):
    tot = 0.0
    for i in range(n):
        t = (i + 0.5) / n
        cs = 1 - 2 * t * t
        d2 = R * R + z * z - 2 * R * z * cs
        tot += k * q * (2 * t / n) * (z - R * cs) / d2 ** 1.5
    return tot


for z in (0.2, r3, 1.0):
    check(E_rings(qt, z), k * qt / z ** 2, "field outside: rings vs Gauss", rel=1e-6)
    check(V_rings(qt, z), k * qt / z, "potential outside: rings vs formula", rel=1e-6)
for z in (0.03, 0.075, 0.12):
    check(E_rings(qt, z) + 1.0, 1.0, "field inside is zero (V/m)", rel=1e-3)
    check(V_rings(qt, z), k * qt / R, "potential inside = surface value", rel=1e-6)
check(V_rings(qt, R), k * qt / R, "potential on the surface: rings vs formula", rel=1e-6)
# integral of the field from R to far away, with u = 1/r
check(simpson(lambda u: k * qt, 0, 1 / R), k * qt / R, "integral of E dr in u = 1/r")
# strip sum in r itself, out to a large distance
Lf = 1000 * R
N = 200000
lr = math.log(Lf / R) / N
tot = sum(k * qt / (R * math.exp((i + 0.5) * lr)) ** 2 * R * math.exp((i + 0.5) * lr) * lr for i in range(N))
check(tot, k * qt / R * (1 - 1e-3), "strip sum out to 1000 R misses exactly 0.1%", rel=1e-6)

Vt = k * qt / R                                  # surface potential for the trial charge
Et3 = k * qt / r3 ** 2; EtR = k * qt / R ** 2
q = V0 * R / k
check(q, 4 * pi * eps0 * R * V0, "charge")
check(q, qt * V0 / Vt, "charge by scaling from the trial charge")
check(V_rings(q, R), V0, "plug back: rings give 1200 V", rel=1e-6)
assert s(q * 1e9, 2) == "20", "MIT: 20 nC"
C = q / V0
n_e = q / e
sigma = q / (4 * pi * R ** 2)
ES = V0 / R
check(ES, sigma / eps0, "surface field two ways")
V_max = E_air * R; q_max = V_max * R / k
U = 0.5 * q * V0
check(U, simpson(lambda u: 0.5 * eps0 * (k * q) ** 2 * 4 * pi, 0, 1 / R), "energy: 1/2 qV vs energy stored in the field")
nst = 10000
check(U, sum(k * ((i + 0.5) * q / nst) / R * q / nst for i in range(nst)), "energy: build-up sum")

# extras
h_drop = U / (1e-3 * g)
C_body, V_feel = 100e-12, 3000.0
U_feel = 0.5 * C_body * V_feel ** 2
C_big = 100e-6; U_big = 0.5 * C_big * V0 ** 2; Q_big = C_big * V0
R_body = 1000.0; I_body = V0 / R_body
t_mA = q / 1e-3
F3 = qb * (V0 * R / r3 ** 2)
ug = lambda F: s(F / g * 1e9)                    # kg -> micrograms
Ft3 = qb * Et3
# image-charge pull of the bead by an isolated conducting ball, as a share of the main force
qi, bi = qb * R / r3, R * R / r3
F_im = k * qb * qi * (1 / (r3 - bi) ** 2 - 1 / r3 ** 2)
R_meter = 10e6; tau = R_meter * C
W_bead = qb * V0
V_half_gap = Vt - k * qt / r3
check(V_half_gap, Vt / 2, "half of the climb lies between R and 2R")
V_far1 = k * qt / 1.0
V_solid_c = simpson(lambda r: k * qt * r / R ** 3, 0, R) + Vt      # evenly filled ball, centre
check(V_solid_c, 1.5 * Vt, "centre of an evenly filled insulating ball")
V_lump_opp = k * qt / (2 * R)
gap_mm = V0 / E_air * 1e3
hemi = 2 * pi * R * R
cm = lambda x: s(x * 100) + " cm"
nC = lambda x, n=3: s(x * 1e9, n) + " nC"
strip = simpson(lambda r: k * qt / r ** 2, R, R + 0.01)
check(strip, Vt - k * qt / (R + 0.01), "first 1 cm strip")

W = [
 # 1 picture
 [why("Why do we have to say where the potential is zero?",
      "Because a potential at one place has a meaning only compared with the potential at some other place, and we must name that other place.",
      "It is a comparison because the potential tells us the work per coulomb for a trip, and a trip always has a start and an end.",
      "We are free to choose the start because a different start adds the same number of volts to every place, so all differences stay the same.",
      "It adds the same number everywhere because a trip from the new start may be made by way of the old start, and that detour always contains the same extra stretch.",
      "The detour is allowed because the work depends only on the two ends of a trip, not on the path between them.",
      "The path does not matter because the push of each charge at rest points along the line joining the charges and depends only on their distance: only getting nearer or farther costs or gives work, never going sideways.",
      root="coulomb"),
  why("Why is a volt the same as a joule per coulomb?",
      "Because potential is the work needed to bring a small test charge to a place, divided by that charge.",
      "We divide by the charge because the result should describe the place, not the test charge we happened to use.",
      "Dividing does remove the test charge because the work is proportional to it: twice the charge feels twice the force all along the way.",
      "It feels twice the force because the electric field is the force per coulomb, so force = charge × field.",
      "The field is the force per coulomb because that is how it is defined, as the push on a test charge divided by the charge.",
      root="def-charge-field"),
  why("Why may we treat the charge as a perfectly even skin?",
      "Because the problem asks us to take the charge as spread evenly, which makes the balloon simple enough to calculate.",
      "It is simple because an evenly charged sphere looks the same from every side, so one number, the distance from the centre, is enough to describe each place.",
      "Without this choice one number would not be enough, because a patch with more charge would make the field and the potential near it larger than elsewhere.",
      "A real rubbed balloon does have such patches because the charge stays roughly where the rubbing put it.",
      "It stays there because rubber is an insulator, in which charge can hardly move. So the even skin is our simplification, not a fact about balloons.",
      root="model")],
 # 2 field outside
 [why("Why is the field outside the same as if all the charge sat at the centre?",
      "Because we get the field from the total flux (field × area) through a sphere around the balloon, and that flux is the same as for a point charge q at the centre.",
      "It is the same because, by Gauss's law, the flux through a closed surface depends only on how much charge is inside, not on where inside it sits.",
      "Where it sits does not matter because each charge sends a fixed amount of flux out through any closed surface around it, near or far.",
      "The amount is fixed because, inside a narrow cone starting at the charge, the field falls as 1/(distance)² while the area across the cone grows as (distance)², so field × area stays the same.",
      "The field of a charge falls as 1/(distance)² because the push between two charges does, and the field is that push per coulomb.",
      root="coulomb"),
  why("Why does the field point straight out, with the same strength all over the sphere?",
      "Because any other field would look different after we turn the balloon about its centre: a field leaning sideways would lean another way, and a stronger spot would move to another place.",
      "It must not look different because the turned balloon is the same as before: the same charge, spread evenly over the same sphere.",
      "The same charges in the same places make the same field because the field is the sum of the pushes of all the charges, and nothing else is there to change it.",
      "The turn itself adds nothing new because the push between two charges at rest depends on their distance and points along the line joining them, whichever way that line faces in space.",
      "Which way it faces does not matter because no direction in empty space is special: experiments turned this way or that give the same results.",
      root="space-symmetry"),
  why("Why does the field fall to a quarter when the distance doubles?",
      "Because the same flux is spread over a sphere with 4 times the area: the area is 4πr², and doubling r multiplies r² by 4.",
      "Four times the area means a quarter of the field because the flux is field × area, and the flux has not changed.",
      "It has not changed because both spheres enclose the same charge q; there is no other charge between them.",
      "Only charge between them could change it because, by Gauss's law, the flux through a closed surface is the enclosed charge divided by ε₀.",
      "Empty space adds no flux of its own because the electric field lines of charges at rest begin and end only on charges.",
      root="maxwell")],
 # 3 conductor
 [why("Why does the extra charge on a solid metal ball sit only on its surface?",
      "Because once the charges have come to rest there is no field inside the metal, and without a field any small closed surface inside the metal encloses zero net charge.",
      "It encloses zero because Gauss's law ties the charge inside a closed surface to the flux through it, and no field means no flux.",
      "There is no field inside because a field would push the metal's free electrons and they would still be moving, so the charges would not yet be at rest.",
      "They would move because in a metal some electrons are not tied to any one atom and drift whenever something pushes them.",
      "They are not tied because, when metal atoms pack together, their outermost electrons spread out over the whole piece, which is a result of quantum mechanics.",
      root="quantum"),
  why("Why does the charge spread evenly over the metal ball's surface?",
      "Because the final arrangement must look the same from every side.",
      "It must because there is only one way for a given charge to come to rest on a given conductor; a lopsided arrangement, turned a little, would be a second way.",
      "Turning gives an equally good arrangement because the ball itself is unchanged by a turn, and it is alone, with nothing nearby that marks out a side.",
      "The laws that decide where the charges settle are unchanged too, because the push between two charges depends on their distance and not on which way they face in space.",
      "No direction in empty space is special: experiments turned this way or that give the same results.",
      root="space-symmetry"),
  why("Why must the solid ball and the hollow shell then have the same potential?",
      "Because the potential at the surface is found by adding up the field from far away to the surface, and that field is the same for both.",
      "The field is the same because both have the same charge q, spread evenly over a sphere of the same radius R.",
      "The metal under the surface does not matter because it carries no extra charge, and ordinary uncharged metal makes no field of its own.",
      "It makes none because in every small piece of it equal amounts of positive and negative charge are evenly mixed, so their fields cancel.",
      "We may add the fields of all the charges and let them cancel because electric fields simply add.",
      root="superposition")],
 # 4 integral
 [why("Why do we add up the field along a line from far away to the surface?",
      "Because the potential is the work per coulomb needed to bring a test charge from far away to the surface, and that work is collected bit by bit along the way.",
      "Each bit is field × small distance because work is force × distance, and the force per coulomb is the field.",
      "We need many small bits because the field changes all along the way, and 'force × distance' works only while the force stays the same.",
      "In a very small bit it practically does stay the same, because the field changes smoothly with distance.",
      "The error that is left vanishes as the bits are made smaller, and the limit of such a sum is what an integral is.",
      root="math-calculus"),
  why("Why does the sum of kq/r² come out as kq/R, with only one R?",
      "Because 1/r is the running total of 1/r²: on the way in from far away, 1/r grows from 0 to 1/R, so the sum of kq/r² grows from 0 to kq/R.",
      "It is the running total because, on every thin step inward, 1/r grows by exactly the slice that the sum collects there, which is 1/r² × (width of the step).",
      "It grows by that slice because a step of width h from r + h in to r changes it by 1/r − 1/(r + h) = h ÷ (r(r + h)), which for a very small h is h/r².",
      "The top is only h because, over the common bottom r(r + h), the subtraction reads (r + h) − r, and the two r cancel.",
      "The bottom may be read as r² because the steps can be made as thin as we like: as h shrinks to zero, r + h becomes r and the error disappears.",
      root="math-calculus"),
  why("Why is the total finite although the trip is infinitely long?",
      "Because the faraway part of the trip adds almost nothing: everything beyond a distance r adds only kq/r, which shrinks toward zero as r grows.",
      "It adds so little because the field there falls off as 1/r², faster than the extra distance grows.",
      "Each doubling of the distance shows it: the next stretch is twice as long, but the field along it is 4 times weaker, so it adds only half as much as the stretch before.",
      "Halves of halves add up to a finite amount: ½ + ¼ + ⅛ + … never passes 1.",
      "It never passes 1 because each new piece covers only half of the gap that is still left.",
      root="math")],
 # 5 inside
 [why("Why is there no field inside the evenly charged shell?",
      "Because the flux through any sphere drawn inside around the centre is zero, and by symmetry the field would point straight in or out and be equally strong all over it, so zero flux means zero field.",
      "The flux is zero because all the charge lies outside that sphere, and a charge outside sends as much flux into the sphere as out of it.",
      "In and out are equal because a narrow cone starting at the charge enters the sphere through one patch and leaves through another, with the same flux through both.",
      "The flux is the same because the farther patch has more area in the same measure as the field there is weaker: twice as far, 4 times the area across the cone, a quarter of the field.",
      "The field is a quarter at twice the distance because the push between two charges falls as 1/(distance)².",
      root="coulomb"),
  why("Why does zero field mean a constant potential, and not zero potential?",
      "Because the potential inside counts the whole trip from far away: the part up to the surface plus the part from the surface inward.",
      "The first part is not zero, because outside there is a field to push against; it gives kq/R. Only the second part is zero.",
      "The second part is zero because inside there is no force on the test charge: it is level ground on top of a hill, flat but still high.",
      "There is no force because force = charge × field, and the field inside is zero.",
      "No force means no work because work is force × distance, and zero times any distance is zero.",
      root="def-work-energy"),
  why("Why can we check the value at the centre without any integral?",
      "Because every bit of the shell's charge is at the same distance R from the centre, so all bits have the same 1/R.",
      "They are all at distance R because that is what a sphere is: all the points at one distance from a centre.",
      "With the same 1/R everywhere we only have to add up the charges, which gives q, so the sum is kq/R.",
      "We may add the bits' potentials as plain numbers because the work against many pushes is the sum of the works against each one.",
      "The works add because the pushes themselves add: each charge pushes as if the others were not there.",
      root="superposition")],
 # 6 charge
 [why("Why is q = VR/k?",
      "Because V = kq/R, and multiplying both sides by R and dividing both by k leaves q alone.",
      "V = kq/R holds here because we treat the balloon as an evenly charged shell, and step 4 found this potential by adding up the field kq/r² from far away to the surface.",
      "The field is kq/r² because outside the balloon all the charge acts as if it sat at the centre (step 2).",
      "A charge at the centre makes the field kq/r² because the push between two charges is k × (one charge) × (other charge) ÷ r², and the field is that push per coulomb.",
      "The push has this form, with this value of k, because careful experiments find it so; k is the same for every balloon.",
      root="coulomb"),
  why("Why does double the voltage need exactly double the charge?",
      f"Because the potential is proportional to the charge: {nC(qt)} gives {s(Vt)} V, so {s(V0 / Vt)} times the charge gives {s(V0, 4)} V.",
      "It is proportional because twice the charge makes twice the field at every place, so every bit of the sum doubles.",
      "Twice the charge makes twice the field because we can think of it as two equal charged skins on top of each other, each making its own field.",
      "The second skin makes its field as if the first were not there, so the two fields simply add.",
      "They simply add because the equations for the electric field are linear: no term in them multiplies one field by another.",
      root="superposition"),
  why(f"Why is {nC(q)} such a small amount of charge?",
      f"Because k is so large: we divide V × R = {s(V0 * R)} V·m by about {sci(k)} N·m²/C².",
      f"k is so large because it is the push, in newtons, between two charges of 1 coulomb each that are 1 metre apart: about {s(k / 1e9, 1)} billion newtons.",
      f"The push is so huge because 1 coulomb is an enormous amount of unbalanced charge, the charge of about {sci(1 / e)} electrons.",
      "We still use so big a unit because it suits electric currents: 1 coulomb is what a current of 1 ampere carries in 1 second, and such currents are ordinary.",
      "They can be ordinary, without huge pushes, because in a wire the moving electrons are balanced by the metal's positive charge, and the pushes cancel. On the balloon nothing balances the extra charge, so a tiny amount already gives a high voltage.",
      root="coulomb")],
 # 7 field at surface
 [why("Why is the field at the surface simply V/R?",
      "Because the field is kq/R² and the potential is kq/R, and the first is the second divided by R.",
      "Both contain the same kq because both come from the same charge, seen from the same distance R from the centre.",
      "The potential has one R fewer because it is a field added up over a distance, so one factor of length has been multiplied in.",
      "That length turns out to be exactly R because, for a force that falls as 1/r², the whole trip from far away costs as much as a push of full surface strength over the distance R.",
      "It costs exactly that because the sum of 1/r² from R to far away is 1/R, which equals (1/R²) × R.",
      root="math-calculus"),
  why("Why does air suddenly conduct when the field is strong enough?",
      "Because in a strong field the few free electrons that are always present in air set off an avalanche of new free electrons, and free charges are what carry a current.",
      "The number grows like an avalanche because each electron that hits a molecule hard enough can knock out another electron, and then both can do the same.",
      "They hit hard enough only in a strong field because an electron travels just a very short way between two collisions, so it needs a strong push to gain enough energy on that way.",
      "'Enough' is a fixed amount because it takes a definite energy to pull an electron out of an oxygen or nitrogen molecule.",
      "That energy is definite because electrons in molecules can only have certain energies, which is a result of quantum mechanics.",
      root="quantum"),
  why("Why do we compare with the field, and not with the voltage, to see whether the air breaks down?",
      "Because it is the field that pushes the electrons in the air, and a spark starts where the push is strong enough.",
      "The voltage does not tell us the push because it is the total over the whole trip, and the same total can be spread over a long or a short distance.",
      "Spread over a short distance it means a strong push, because the field is the voltage change per metre.",
      "It is the change per metre because voltage is work per coulomb, work is force × distance, and so dividing by the distance gives back the force per coulomb.",
      "Force per coulomb is the electric field because that is how the field is defined.",
      root="def-charge-field")],
 # 8 danger
 [why("Why is the stored energy ½qV and not qV?",
      "Because the energy is the average potential during charging times the charge, and the average is only half of the final V.",
      "The average counts because the balloon is charged bit by bit, and each bit costs (potential at that moment) × (size of the bit).",
      "The average is half of V because the potential grows in a straight line with the charge, from 0 up to V: each early value below the middle is matched by a late one just as far above it.",
      "It grows in a straight line because every bit of charge already on the balloon adds its own equal share to the potential.",
      "The shares simply add because the pushes add: each charge pushes as if the others were not there.",
      root="superposition"),
  why("Why can 1200 V be harmless here, although 1200 V from a power supply can kill?",
      "Because harm comes from how much current flows through the body and for how long, and the balloon has almost no charge to send.",
      f"With so little charge the current cannot last: {nC(q)} would keep up a current of 1 mA for only {s(t_mA * 1e6)} µs.",
      "It cannot last because a current is moving charge, so the charge that has flowed equals current × time, and it cannot be more than what was there.",
      "Nothing refills the balloon, whereas a power supply keeps pushing new charge round its circuit.",
      "Charge cannot simply appear on the balloon to replace what has left, because charge is never created on its own; it has to be brought from somewhere.",
      root="charge-conservation"),
  why("Why would a touch take off even less than the whole charge?",
      "Because rubber is an insulator, so charge far from your finger can hardly travel to it.",
      "It can hardly travel because in rubber there are practically no charges that are free to move.",
      "There are practically none because the electrons are held in the bonds of the rubber's long molecules.",
      "They are held because freeing one takes far more energy than the jiggling of the molecules at room temperature can normally supply.",
      "Such large steps in energy exist because electrons in a material can only have certain energies, with a wide forbidden gap in an insulator; that comes from quantum mechanics.",
      root="quantum")],
]
_W = iter(W)
def step_w(*a_, **k_):
    return step(*a_, whys=next(_W), **k_)


steps = [
 step_w("Picture the balloon, and say what 1200 V means",
  f"Rubbing has put a charge [[q|unknown]] on a round balloon of radius [[R = {s(R * 100, 2)} cm|given]]. We picture it as an [[even, very thin skin of charge]]. Its potential is [[V = {s(V0, 4)} V|given]]. Potential is [[work per coulomb|law]]: the work needed to bring a small positive charge from [[far away]], where we set V = 0, to the balloon, divided by that charge.",
  r"V=\frac{\text{work to bring a test charge from far away}}{\text{test charge}},\qquad V(\text{far away})=0",
  what_if=[(f"If you brought a +{nC(qb)} bead from far away to the balloon's surface", f"it would take {s(qb * 1e9)} nC × {s(V0, 4)} V = {s(W_bead * 1e6)} µJ of work."),
           ("If we put the zero at the balloon instead of far away", f"the balloon would be at 0 V and faraway places at {s(-V0, 4)} V. The difference, and so the charge we find, would be the same."),
           ("If the balloon had become negative", f"its potential would be {s(-V0, 4)} V. Rubber rubbed on hair or wool usually does become negative. The sizes in all later steps stay the same; only the signs of q, V and E flip.")],
  measure=["Use a non-contact electrostatic voltmeter: its probe is held close to the surface and reads the surface's potential compared with earth, without taking charge off it.",
           "Measure the distance once around the widest part of the balloon with a tape and divide by 2π to get R.",
           f"Do not use an ordinary multimeter: it reads the difference between its two probes, but it also lets charge through. Its usual 10 MΩ would empty a metal-coated ball of this size in about a thousandth of a second (time constant {s(tau * 1e3)} ms)."],
  note="Real balloons are not perfect spheres and are charged unevenly. The problem tells us to treat the charge as even. 'Far away' means much farther than R, with no other charged or earthed objects close by."),

 step_w("The field outside an evenly charged shell",
  f"The balloon looks the same from every side, so its field points [[straight out]] and has the same strength all over a sphere of radius r around it. [[Gauss's law|law]] then gives E × 4πr² = q/ε₀. So outside, the field is that of a [[point charge q at the centre|law]]. Let us try a charge of [[{nC(qt)}|given]]: {s(r3 * 100, 2)} cm from the centre it makes a field of [[{s(Et3)} V/m]].",
  r"\law{E\cdot4\pi r^2=\frac{q}{\varepsilon_0}}\;\Rightarrow\;\hl{E(r)=\frac{1}{4\pi\varepsilon_0}\frac{q}{r^2}=\frac{kq}{r^2}}\qquad(r\ge R)",
  what_if=[(f"If we go twice as close, from {s(r3 * 100, 2)} cm to the surface at {s(R * 100, 2)} cm", f"the field of our trial charge becomes 4 times as strong: {s(EtR)} V/m."),
           ("If the balloon were blown up to a larger radius with the same charge", f"the field at {s(r3 * 100, 2)} cm would still be {s(Et3)} V/m, as long as the surface has not reached that point."),
           (f"If we measured r from the surface instead of from the centre", f"we would put r = {s((r3 - R) * 100, 2)} cm into the formula and get {s(k * qt / (r3 - R) ** 2)} V/m, 4 times too much.")],
  measure=[f"Hang a small plastic bead carrying +{nC(qb)} on a long insulating thread from the hook under a microbalance, and bring the balloon straight below it. The balance reads the bead's weight minus the upward push: with the {nC(qt)} trial charge and the centres {s(r3 * 100, 2)} cm apart, the reading drops by about {ug(Ft3)} µg. Push ÷ bead charge is E.",
           "Use a field meter (field mill). It reads the field at its own opening, so calibrate it at the same distance with a ball of known charge, because its metal body bends the field."],
  note=f"k is short for 1/(4πε₀) = {sci(k)} N·m²/C². The {nC(qt)} is only our trial value; the true charge comes in step 6."),

 step_w("A solid metal ball has the same field outside",
  "Now compare with a [[solid metal ball]] of the same radius and charge. In metal, charge can move. When everything has come to rest, the extra charge sits [[only on the surface|law]], and on a ball that stands alone it is spread [[evenly]]. So the solid ball is, for its field, [[the same thing as the shell]]: charge q, spread evenly over a sphere of radius R.",
  r"\text{shell: } q \text{ on } r=R \qquad \text{solid metal ball: } q \text{ on } r=R \qquad\Rightarrow\qquad \hl{E_\text{shell}(r)=E_\text{metal}(r)}",
  what_if=[("If the metal ball were hollow instead of solid", "nothing would change: the metal inside carries no extra charge, so taking it away does not matter."),
           ("If another charged object stood next to the metal ball", "the ball's charge would shift toward or away from it, the surface charge would no longer be even, and the match with the even shell would be lost."),
           (f"If the ball were an insulator with the charge spread evenly through its whole volume", f"the field outside would still be the same, but there would be a field inside too. Our trial charge would then give {s(V_solid_c)} V at the centre instead of the {s(Vt)} V of a shell (found in steps 4 and 5), if we ignore that a real material such as plastic weakens the field inside it.")],
  measure=["Touch a small metal disc on an insulating handle (a proof plane) to the ball's surface, then touch it to an electrometer: it reads the charge picked up. Equal readings all round the ball show that the charge is even.",
           "Take a hollow metal ball with a small hole and touch the proof plane to its inside wall: the electrometer then reads practically zero.",
           "Hold the bead from step 2 at the same distance from a metal ball and from an evenly charged shell with equal charge: the balance reading should drop by nearly the same amount."],
  note=f"'Come to rest' takes far less than a millionth of a second in a good metal. With a metal ball, the bead itself shifts the ball's charge a little: at {s(r3 * 100, 2)} cm this weakens the {nC(qt)} ball's push by about {s(100 * F_im / Ft3, 1)}%."),

 step_w("Add up the field from far away to the surface",
  f"Bring a test charge in from far away. Every small step costs (field × step length) of work per coulomb. Adding all these steps gives the potential at the surface: [[V = kq/R|law]]. The field has r² at the bottom, but the sum has only [[one R]]. Because the shell and the metal ball have the [[same field]], they have the [[same potential]]. Our trial charge gives [[{s(Vt)} V]].",
  r"V(R)=\int_R^{\infty}\frac{kq}{r^2}\,dr=kq\left[-\frac1r\right]_R^{\infty}=\unknown{\frac{kq}{R}=\frac{q}{4\pi\varepsilon_0R}}",
  what_if=[(f"If we started at {s(2 * R * 100, 2)} cm instead of far away", f"we would collect only {s(V_half_gap)} V, exactly half. The other half of the climb is the whole long way from far off to {s(2 * R * 100, 2)} cm."),
           (f"If R were doubled with the same {nC(qt)}", f"the surface potential would halve, to {s(Vt / 2)} V."),
           ("If we forgot that the field weakens with distance", "and multiplied the surface field by an endless distance, we would get an endless potential. The 1/r² is what keeps the sum finite.")],
  measure=[f"Measure the field at many distances and plot it against r. The area under the curve from R outward is the potential: for our trial charge the first centimetre outside the surface alone gives {s(strip)} V.",
           f"Join a metal ball to a distant electrostatic voltmeter (a type that draws no steady current) with a long thin wire: it reads the potential difference between the ball and earth. The meter and the wire take a share of the charge, so together they must have a capacitance much smaller than the ball's {s(C * 1e12)} pF, or be connected while a supply holds the voltage.",
           "Point a non-contact electrostatic voltmeter at the surface and compare its reading with kq/R, using q measured separately."],
  note="This is part (a) of the problem. The sum runs to 'infinity'; in a room the walls and the floor count as 'far away' only roughly."),

 step_w("Inside, the potential stays the same",
  f"Inside the shell there is [[no field|law]], because a sphere drawn there encloses no charge. So moving a test charge around inside costs [[no work]], and the potential keeps its [[surface value kq/R]] everywhere. The same is true inside the metal ball. So the two match [[inside as well as outside|unknown]]. A quick test: from the centre, all the charge is at the same distance R, so V = kq/R there at once.",
  r"E=0\;\;(r<R)\quad\Rightarrow\quad \hl{V(r)=\frac{kq}{R}\ \text{ for all } r\le R}",
  what_if=[(f"If we used kq/r at r = {s(R / 3 * 100, 2)} cm, inside the shell", f"we would get {s(k * qt / (R / 3), 4)} V for our trial charge instead of the correct {s(Vt)} V. The formula kq/r counts a field that is not there."),
           (f"If all {nC(qt)} sat in one spot on the surface", f"the centre would still be at {s(Vt)} V, because the spot is at distance R. But the point of the surface straight opposite would be at only {s(V_lump_opp)} V, so the potential would no longer be the same everywhere.")],
  measure=["Let the charged bead hang on its thread inside a large, evenly charged shell through a small hole: the microbalance reading should stay practically the same wherever the bead is, because there is no field to push it.",
           "Put a small battery-powered field meter inside a closed, charged metal ball and let it store its readings: it should read zero field.",
           "Compute it: cut the shell into thin rings, add kq/distance for every ring, and repeat for several points inside. Our build does this and gets kq/R each time."],
  note="We ignore the thickness of the rubber. 'No field inside' needs the even charge of the shell; for a closed empty metal ball it holds even if the outside charge is uneven."),

 step_w("How much charge is on the balloon?",
  f"Turn V = kq/R around: [[q = VR/k|law]]. With V = {s(V0, 4)} V and R = {s(R, 2)} m, this gives [[q = {nC(q)}|unknown]]. It fits our trial: {nC(qt)} gave {s(Vt)} V, and we need about twice that voltage, so we need about twice the charge. That is the charge of about [[{sci(n_e)} electrons]].",
  r"q=\frac{\given{V}\,\given{R}}{k}=\frac{" + s(V0, 4) + r"\ \text{V}\times " + s(R, 2) + r"\ \text{m}}{" + s(k / 1e9) + r"\times10^{9}\ \text{N}\cdot\text{m}^2/\text{C}^2}=\unknown{" + s(q * 1e9) + r"\ \text{nC}}",
  what_if=[(f"If {s(R * 100, 2)} cm were the diameter instead of the radius", f"R would be {s(R / 2 * 100, 2)} cm and the charge only {nC(q / 2)}. Always check which one is given."),
           (f"If the potential were {s(2 * V0, 4)} V", f"the charge would double to {nC(2 * q)}."),
           ("If the potential were negative", f"q would be {nC(-q)}: the balloon would carry extra negative charge, as much as about {sci(n_e)} electrons have, taken from your hair or jumper.")],
  measure=[f"Lower the balloon into a deep metal pail joined to an electrometer, with an earthed screen around it (a Faraday pail), without touching the pail: the electrometer reads the balloon's total charge, about {s(q * 1e9, 2)} nC in size.",
           f"Use the bead and microbalance from step 2: with the centres {s(r3 * 100, 2)} cm apart the push is {s(F3 * 1e6)} µN, so the reading drops by about {ug(F3)} µg. Then q = E r²/k.",
           "Read V with a non-contact voltmeter and R with a tape, and compute q = VR/k as we did."],
  note="This is part (b). MIT's rounded value is 20 nC. The even-charge model gives the total charge; on a real, unevenly charged balloon the voltage differs from spot to spot, so the estimate is rough."),

 step_w("Will the balloon spark by itself?",
  f"The field just outside the surface is kq/R², which is simply [[V/R = {s(ES, 2)} V/m|unknown]]. Air starts to conduct at roughly [[3 million V/m|law]]. The balloon's field is about [[{s(E_air / ES)} times weaker]], so the charge does not jump off into the air on its own.",
  r"E(R)=\frac{kq}{R^2}=\hl{\frac{V}{R}}=\frac{" + s(V0, 4) + r"\ \text{V}}{" + s(R, 2) + r"\ \text{m}}=\unknown{" + s(ES, 2) + r"\ \text{V/m}}\;\ll\;3\times10^{6}\ \text{V/m}",
  what_if=[(f"If you let out air until the radius is half, {s(R / 2 * 100, 2)} cm, and no charge escapes", f"the potential would double to {s(2 * V0, 4)} V and the surface field would become 4 times stronger, {s(4 * ES, 2)} V/m. That is still far below 3 million V/m."),
           (f"If you kept adding charge until the field reached 3 million V/m", f"the balloon would be at about {s(V_max / 1e3, 2)} thousand volts with about {s(q_max * 1e6, 2)} µC on it."),
           ("If an earthed fingertip came very close to a metal ball at the same voltage", f"nearly the whole {s(V0, 4)} V would be squeezed into the thin gap. A simple estimate, {s(V0, 4)} V ÷ 3 million V/m = {s(gap_mm, 1)} mm, shows that a spark could jump only when the gap is a fraction of a millimetre. On a rubber balloon a spark is even less likely, because the charge cannot flow together opposite the finger.")],
  measure=["Hold a field meter at a fixed distance from the surface and calibrate it with a metal ball of the same size at a known voltage.",
           f"Get it from the charge per area: q ÷ (4πR²) = {s(sigma * 1e9)} nC/m² (charge from the Faraday pail, radius from the tape); dividing by ε₀ gives the same {s(ES, 2)} V/m.",
           "Listen and look in a dark room: crackling or faint flashes when something comes near would show that the air is breaking down in that spot. At an even 1200 V you should notice none; balloons that crackle are charged much more strongly, at least in patches."],
  note="This is our extra step; MIT's problem does not ask for it. 3 million V/m is a rough value for dry air at normal pressure and gaps of about a centimetre. Very small gaps need a stronger field, so the real spark gap for a metal ball is even shorter than our estimate."),

 step_w("Is it dangerous?",
  f"[[No|unknown]]. The voltage sounds large, but the charge behind it is tiny. The energy stored is [[½qV = {s(U * 1e6)} µJ|unknown]], about what a 1-gram paper clip gains when it falls {s(h_drop * 1e3, 2)} mm. And nothing [[refills]] the balloon: once its {s(q * 1e9, 2)} nC are gone, the current stops. At most you feel a tiny prick. [[High voltage alone does not tell you the danger|warn]].",
  r"U=\tfrac12 qV=\tfrac12\times" + s(q * 1e9) + r"\ \text{nC}\times" + s(V0, 4) + r"\ \text{V}=\unknown{" + s(U * 1e6) + r"\ \mu\text{J}}",
  what_if=[(f"If the {s(V0, 4)} V came from a strong power supply", f"it could be deadly. With a body resistance of roughly {s(R_body, 1)} Ω, about {s(I_body, 2)} A could keep flowing; a few hundredths of an ampere through the chest can already stop the heart from beating properly."),
           (f"If the {s(V0, 4)} V were on a 100 µF capacitor", f"it would hold {s(Q_big, 2)} C and {s(U_big, 2)} J, {s(U_big / U / 1e6, 1)} million times the balloon's energy. That is dangerous."),
           (f"If the balloon were charged to {s(2 * V0, 4)} V", f"the energy would be 4 times as large, {s(4 * U * 1e6)} µJ, because both the charge and the voltage double. Still harmless.")],
  measure=["Measure q with the Faraday pail and V with the non-contact voltmeter, and compute ½qV.",
           f"Compare with sparks you know: a person charged to about 3000 V (a body stores charge like a capacitor of roughly 100 pF) holds about {s(U_feel * 1e3, 2)} mJ, which is roughly where most people begin to feel the spark. The balloon holds about {s(U_feel / U, 1)} times less."],
  note="This is part (c); MIT gives the same answer for the same reason, the very small charge. The energy figure is our addition. We speak only of electric shock: near petrol vapour or other flammable gas, static charge can be a real fire hazard."),
]

exercise(
 "35-charged-balloon", 35, "Is a 1200-volt balloon dangerous?",
 "Electric potential of a charged sphere",
 "8.02X Problem Set 2, Problem 5 (Young & Freedman 23.39)",
 "https://ocw.mit.edu/courses/8-02x-physics-ii-electricity-magnetism-with-an-experimental-focus-spring-2005/resources/802x_05_sol2/",
 "Show that a thin spherical shell with a charge q spread evenly over it has the same electric potential as a solid metal ball of the same radius R and charge q. Then take a rubbed balloon of radius 15 cm whose potential is 1200 V compared with far away, treat its charge as evenly spread, and find that charge. Finally decide whether the balloon is dangerous to touch.",
 [("V", "size of the balloon's potential, compared with far away", f"{s(V0, 4)} V"),
  ("R", "radius of the balloon", f"{s(R * 100, 2)} cm"),
  ("q", "trial charge for steps 2 to 5, before we know the real one", f"{nC(qt)} (our example)"),
  ("k", "strength of the electric force, 1/(4πε₀)", f"{sci(k)} N·m²/C²")],
 steps,
 r"V_\text{shell}=V_\text{metal ball}=\frac{q}{4\pi\varepsilon_0R},\qquad q=4\pi\varepsilon_0RV\approx" + s(q * 1e9) + r"\ \text{nC},\qquad U=\tfrac12qV\approx" + s(U * 1e6) + r"\ \mu\text{J (not dangerous)}",
 "All three parts agree with MIT's solution: the potential q/(4πε₀R) for both the shell and the solid conductor, a charge of 20 nC (MIT's rounded value), and 'not dangerous' because the net charge is very small. MIT works with a positive 1200 V, and so do we; for a balloon that became negative, the charge is −20 nC. The field at the surface, the energy and the trial charge are our additions; the build checks the numbers by independent routes, such as adding up thin rings of charge and the energy stored in the field.",
 course="8.02", verified="official",
)
