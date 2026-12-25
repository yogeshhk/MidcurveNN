"""The author's corrections to the stored midcurves. Stored data is only read, never written.

picture_sheet.py draws an APPROVED correction in review/ and a pending one in review/proposed/.

Bend rule (approved): at a sharp bend the two arm midlines do not run on until they meet. One straight
piece joins them, parallel to the profile edge that closes the bend, halfway between that edge and the
inner side of the bend.
"""
import math

import numpy as np

APPROVED = {"AerofoilSmall", "Angle","Bend", "ChairMan", "M", "ProfileSentByBayazit", "Q", "S", "Stanley1", "Star", "step"}


def cross(p, d, q, e):
    """Intersection of the lines p + t*d and q + s*e."""
    den = d[0] * e[1] - d[1] * e[0]
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return p[0] + t * d[0], p[1] + t * d[1]


def minus(a, b):
    return a[0] - b[0], a[1] - b[1]


def mean(*points):
    return tuple(sum(c) / len(points) for c in zip(*points))


def join(arm_a, arm_b, outer, inner):
    """arm_a, arm_b: (far end, second point) of each midline; outer: closing edge; inner: points opposite it."""
    through = mean(mean(*outer), mean(*inner))
    along = minus(outer[1], outer[0])
    a = cross(through, along, arm_a[0], minus(arm_a[1], arm_a[0]))
    b = cross(through, along, arm_b[0], minus(arm_b[1], arm_b[0]))
    return [arm_a[0], a, b, arm_b[0]]


def near(p, q):
    return math.dist(p, q) < 0.01


def without(midcurve, a, b):
    """The midcurve less the two-point piece a-b."""
    kept = [line for line in midcurve
            if not (len(line) == 2 and ((near(line[0], a) and near(line[1], b)) or
                                        (near(line[0], b) and near(line[1], a))))]
    if len(kept) == len(midcurve):
        raise ValueError("segment not found: %r %r" % (a, b))
    return kept


def angle(loops, midcurve):
    return [join(((90, 875), (500, 875)), ((182.5, 700), (494.583333333333, 875)),
                 ((500, 900), (500, 850)), [(400, 850)])]


def bend(loops, midcurve):
    return [join(((365.39976, 107.17142028), (171.566095, 107.45031528)),
                 ((261.410055371246, 285.95163169917), (169.929655, 125.76121028)),
                 ((158.74258, 117.02492528), (166.82464, 102.11151528)),
                 [(173.1274, 120.11671528), (176.30755, 112.78911528)])]


def chair_man(loops, midcurve):
    """The head arm runs straight to the centre of the head."""
    neck = (138.081539, 394.4536135)
    kept = without(midcurve, (206.345703, 424.864583716859), neck)
    head = ((108.030273 + 206.345703) / 2, 430.84)
    return kept + [[neck, head]]


def arrow(loops, midcurve):
    """From the author's own sketch: one line from the upper junction to the bottom notch, then the top
    corner and the hook. The old lower tail goes."""
    junction, hook = (312.5, 750), (362.5, 675)
    return [[junction, (300, 800)], [junction, hook], [junction, (300, 475)]]


def letter_s(loops, midcurve):
    """Trim the small spur on the top curve: it is the tail of a longer piece, cut at the junction."""
    tail, top = (227.514340535675, 521.06605441234), (280.01438385, 619.50409535)
    junction = (242.349555323156, 548.882212045309)
    return without(midcurve, tail, top) + [[junction, top]]


def letter_m(loops, midcurve):
    """Bend rule at the bottom valley: a flat piece joins the two slanted arms; the tiny stub goes."""
    left, left_end = (255.53375395, 1063.9429775), (421.586841577904, 616.386062506649)
    right, right_end = (594.7773501, 1060.463684), (420.767698693436, 614.285699)
    kept = without(without(midcurve, left, left_end), right_end, right)
    return kept + [join((left, left_end), (right, right_end),
                        ((390.2520821, 614.285699), (453.7129365, 614.285699)), [(421.9825093, 701.8754473)])]


def letter_q(loops, midcurve):
    """From the author's own drawing: the small triangle by the notch goes, and one straight line runs from
    the junction above the tail to the tip of the notch."""
    junction, wall, apex = (447.90688845, 426.1765618625), (401.8948011, 458.3919748), (447.047709466667, 435.158462866667)
    for a, b in ((junction, wall), (apex, (469.62416365, 423.5417069)), (apex, wall)):
        midcurve = without(midcurve, a, b)
    return midcurve + [[junction, (369.4842729, 469.3529921)]]


def step(loops, midcurve):
    """One horizontal line from end to end; the turn up to the top wall goes."""
    return [[(120.0, 540.0), (580.0, 540.0)]]


def stanley1(loops, midcurve):
    """Drop the spur that lies along the profile edge."""
    return without(midcurve, (163.202275, 754.2526626), (163.202275, 787.1276626))


def star(loops, midcurve):
    """Five straight arms meeting at one centre."""
    tips = [(11.89999, -3.93631), (7.299992, 10.06369), (-7.300007, 10.06369), (-11.90001, -3.93631),
            (-7.629395e-06, -12.53631)]
    return [[tip, (0.0, 0.0)] for tip in tips]


def aerofoil(loops, midcurve):
    """A smooth curve: a quartic fitted to the half-way points between the upper and lower sides."""
    loop = loops[0]
    ends = [p[0] for line in midcurve for p in line]
    xs = np.linspace(min(ends), max(ends), 41)

    def halfway(x):
        ys = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
              for a, b in zip(loop, loop[1:] + loop[:1])
              if a[0] != b[0] and min(a[0], b[0]) <= x <= max(a[0], b[0])]
        return (min(ys) + max(ys)) / 2

    fit = np.polyval(np.polyfit(xs, [halfway(x) for x in xs], 4), xs)
    return [[(float(x), float(y)) for x, y in zip(xs, fit)]]


FIXES = {
    "AerofoilSmall": aerofoil,
    "Angle": angle,
    "Bend": bend,
    "ChairMan": chair_man,
    "ProfileSentByBayazit": arrow,
    "M": letter_m,
    "Q": letter_q,
    "S": letter_s,
    "Stanley1": stanley1,
    "Star": star,
    "step": step,
}
