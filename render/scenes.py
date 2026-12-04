"""Story illustrations as SVG fragments in one flat editorial style.

Every scene function takes the box width and height and returns SVG markup drawn in that box, so one scene works
as a small card picture and as the lead picture. Gradient ids carry the scene key so many scenes share one page.
"""
import math
import random

INK = '#1c2433'
RED = '#c8102e'
CREAM = '#f6f1e6'


def _sky(k, w, h, top, bottom, horizon=1.0):
    return (f'<defs><linearGradient id="sky-{k}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h * horizon:.1f}" fill="url(#sky-{k})"/>')


def _stars(w, h, n, seed, hmax=0.6):
    r = random.Random(seed)
    return ''.join(f'<circle cx="{r.uniform(0, w):.1f}" cy="{r.uniform(2, h * hmax):.1f}" r="{r.choice((0.5, 0.7, 0.9))}" '
                   f'fill="#fff" opacity="{r.uniform(.4, .9):.2f}"/>' for _ in range(n))


def _smoke(x, y, s, color='#5b5f66', op=0.85):
    puffs = [(0, 0, 1.0), (-0.5, -0.9, 0.9), (0.5, -1.6, 1.1), (-0.2, -2.5, 1.25), (0.7, -3.3, 1.35)]
    return ''.join(f'<circle cx="{x + dx * s:.1f}" cy="{y + dy * s:.1f}" r="{s * r:.1f}" fill="{color}" opacity="{op}"/>'
                   for dx, dy, r in puffs)


def _flame(x, y, s):
    return (f'<path d="M{x - s},{y} C{x - s},{y - s * 1.2} {x - s * .2},{y - s * 1.3} {x},{y - s * 2.4} '
            f'C{x + s * .3},{y - s * 1.4} {x + s},{y - s * 1.1} {x + s},{y} Z" fill="#f28c28"/>'
            f'<path d="M{x - s * .5},{y} C{x - s * .5},{y - s * .7} {x},{y - s * .8} {x},{y - s * 1.4} '
            f'C{x + s * .2},{y - s * .8} {x + s * .5},{y - s * .6} {x + s * .5},{y} Z" fill="#ffd23f"/>')


def _drone(x, y, s, color='#2b2f36'):
    """A delta-wing attack drone seen from below, nose pointing down-right."""
    return (f'<g transform="translate({x},{y}) rotate(28) scale({s})">'
            f'<path d="M0,-2 L14,0 L0,2 Z" fill="{color}"/><path d="M3,0 L-6,-9 L-3,0 L-6,9 Z" fill="{color}"/>'
            f'<rect x="-9" y="-1" width="4" height="2" fill="{color}"/></g>')


def _flag_ua(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h / 2}" fill="#0057b7"/><rect x="{x}" y="{y + h / 2}" width="{w}" height="{h / 2}" fill="#ffd700"/>'


def _flag_cn(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#de2910"/>'
            f'<circle cx="{x + w * .2}" cy="{y + h * .3}" r="{h * .15}" fill="#ffde00"/>')


def _flag_kp(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#024fa2"/>'
            f'<rect x="{x}" y="{y + h * .17}" width="{w}" height="{h * .66}" fill="#fff"/>'
            f'<rect x="{x}" y="{y + h * .22}" width="{w}" height="{h * .56}" fill="#ed1c27"/>'
            f'<circle cx="{x + w * .33}" cy="{y + h / 2}" r="{h * .2}" fill="#fff"/>')


def _flag_in(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h / 3}" fill="#ff9933"/>'
            f'<rect x="{x}" y="{y + h / 3}" width="{w}" height="{h / 3}" fill="#fff"/>'
            f'<rect x="{x}" y="{y + 2 * h / 3}" width="{w}" height="{h / 3}" fill="#138808"/>'
            f'<circle cx="{x + w / 2}" cy="{y + h / 2}" r="{h * .12}" fill="none" stroke="#000080" stroke-width=".7"/>')


def _flag_eu(x, y, w, h):
    stars = ''.join(f'<circle cx="{x + w / 2 + h * .32 * math.cos(a * math.pi / 6):.1f}" '
                    f'cy="{y + h / 2 + h * .32 * math.sin(a * math.pi / 6):.1f}" r="{h * .045:.2f}" fill="#ffcc00"/>' for a in range(12))
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#003399"/>' + stars


def _pole_flag(x, ground, h, flag):
    fw, fh = h * .55, h * .36
    return f'<rect x="{x - .6}" y="{ground - h}" width="1.2" height="{h}" fill="#555"/>' + flag(x + .6, ground - h, fw, fh)


# ---------------------------------------------------------------------------------------------------------------------
# Story scenes


def kyiv_strike(w, h, k='kyiv'):
    """A city block in daylight with a burning shopping centre, smoke and an incoming drone."""
    g = h * .78
    out = [_sky(k, w, h, '#8fb3d1', '#dfe7ec')]
    r = random.Random(3)
    x = 0
    while x < w:
        bw, bh = r.uniform(.07, .12) * w, r.uniform(.25, .5) * h
        out.append(f'<rect x="{x:.1f}" y="{g - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="#9aa6b2"/>')
        for wy in range(int(g - bh + 5), int(g - 4), 7):
            for wx in range(int(x + 3), int(x + bw - 3), 6):
                out.append(f'<rect x="{wx}" y="{wy}" width="3" height="3" fill="#c9d3dc"/>')
        x += bw + 2
    mx, mw, mh = w * .3, w * .44, h * .42
    out.append(f'<rect x="{mx:.1f}" y="{g - mh:.1f}" width="{mw:.1f}" height="{mh:.1f}" fill="#e8e4da" stroke="#8a8476" stroke-width=".8"/>')
    out.append(f'<rect x="{mx:.1f}" y="{g - mh:.1f}" width="{mw:.1f}" height="{mh * .22:.1f}" fill="#3a6ea5"/>')
    # Shopping-bag sign on the fascia, so the building reads as a shopping centre.
    bgx, bgy, bgs = mx + mw * .12, g - mh * .97, mh * .16
    out.append(f'<rect x="{bgx:.1f}" y="{bgy + bgs * .35:.1f}" width="{bgs:.1f}" height="{bgs * .8:.1f}" rx="1" fill="#fff"/>'
               f'<path d="M{bgx + bgs * .25:.1f},{bgy + bgs * .4:.1f} Q{bgx + bgs * .5:.1f},{bgy - bgs * .1:.1f} {bgx + bgs * .75:.1f},{bgy + bgs * .4:.1f}" stroke="#fff" stroke-width="1.2" fill="none"/>')
    for i in range(3):
        out.append(f'<rect x="{bgx + bgs * 1.5 + i * bgs * 1.1:.1f}" y="{bgy + bgs * .55:.1f}" width="{bgs * .8:.1f}" height="{bgs * .35:.1f}" fill="#cfe0f0"/>')
    for i in range(6):
        out.append(f'<rect x="{mx + 4 + i * (mw - 8) / 6:.1f}" y="{g - mh * .62:.1f}" width="{(mw - 8) / 6 - 3:.1f}" height="{mh * .5:.1f}" fill="#a9c4dc"/>')
    # Blown-out corner.
    out.append(f'<path d="M{mx + mw * .55:.1f},{g - mh:.1f} L{mx + mw * .7:.1f},{g - mh * 1.0:.1f} L{mx + mw * .8:.1f},{g - mh * .55:.1f} '
               f'L{mx + mw * .62:.1f},{g - mh * .35:.1f} Z" fill="#2d2a26"/>')
    out.append(_smoke(mx + mw * .66, g - mh * 1.05, h * .1, '#3d4047', .92))
    out.append(_smoke(mx + mw * .8, g - mh * 1.2, h * .085, '#5b5f66', .8))
    out.append(_flame(mx + mw * .66, g - mh * .55, h * .07))
    out.append(_flame(mx + mw * .58, g - mh * .45, h * .05))
    out.append(_drone(w * .14, h * .2, h / 80))
    out.append(f'<path d="M{w * .2:.1f},{h * .26:.1f} Q{w * .4:.1f},{h * .28:.1f} {mx + mw * .6:.1f},{g - mh * .9:.1f}" '
               f'stroke="#2b2f36" stroke-width="1" stroke-dasharray="3 3" fill="none"/>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#7d7f80"/>')
    out.append(f'<rect y="{g + (h - g) * .45:.1f}" width="{w}" height="1.5" fill="#d9d4c5" stroke-dasharray="6 5"/>')
    # Fire engine.
    fx = w * .12
    out.append(f'<rect x="{fx:.1f}" y="{g - h * .1:.1f}" width="{w * .12:.1f}" height="{h * .09:.1f}" rx="1.5" fill="{RED}"/>'
               f'<circle cx="{fx + w * .025:.1f}" cy="{g:.1f}" r="{h * .025:.1f}" fill="#222"/><circle cx="{fx + w * .095:.1f}" cy="{g:.1f}" r="{h * .025:.1f}" fill="#222"/>')
    out.append(_pole_flag(w * .9, g - h * .02, h * .38, _flag_ua))
    return ''.join(out)


def kim_train(w, h, k='kimtrain'):
    """North Korea's dark green armoured train leaving a Chinese station, flags of both countries."""
    g = h * .72
    out = [_sky(k, w, h, '#f3c9a1', '#f7e6cf')]
    out.append(f'<circle cx="{w * .82:.1f}" cy="{h * .28:.1f}" r="{h * .12:.1f}" fill="#f6a04d" opacity=".9"/>')
    out.append(f'<path d="M0,{g:.1f} L{w * .15:.1f},{g - h * .2:.1f} L{w * .3:.1f},{g - h * .08:.1f} L{w * .45:.1f},{g - h * .24:.1f} L{w * .62:.1f},{g - h * .1:.1f} L{w},{g - h * .18:.1f} L{w},{g:.1f} Z" fill="#c9a98a" opacity=".7"/>')
    # Platform canopy.
    out.append(f'<rect x="{w * .02:.1f}" y="{g - h * .34:.1f}" width="{w * .3:.1f}" height="{h * .04:.1f}" fill="#7a5a44"/>')
    for i in range(4):
        out.append(f'<rect x="{w * .04 + i * w * .08:.1f}" y="{g - h * .3:.1f}" width="2" height="{h * .3:.1f}" fill="#7a5a44"/>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#8b7d6b"/>')
    out.append(f'<rect y="{g + 3:.1f}" width="{w}" height="2" fill="#4a4038"/><rect y="{g + 8:.1f}" width="{w}" height="2" fill="#4a4038"/>')
    # Train: locomotive at right, cars trailing left.
    th = h * .2
    cars = 4
    cw = w * .21
    for i in range(cars):
        cx = w * .06 + i * (cw + 3)
        nose = i == cars - 1
        out.append(f'<rect x="{cx:.1f}" y="{g - th:.1f}" width="{cw:.1f}" height="{th:.1f}" rx="{2 if not nose else 6}" fill="#1f4d36"/>')
        out.append(f'<rect x="{cx:.1f}" y="{g - th * .55:.1f}" width="{cw:.1f}" height="{th * .1:.1f}" fill="#e2c35a"/>')
        for j in range(4 if not nose else 2):
            out.append(f'<rect x="{cx + 4 + j * cw / 4.3:.1f}" y="{g - th * .9:.1f}" width="{cw / 6:.1f}" height="{th * .25:.1f}" fill="#c7d6cc"/>')
        out.append(f'<circle cx="{cx + cw * .2:.1f}" cy="{g + 1:.1f}" r="{th * .12:.1f}" fill="#222"/><circle cx="{cx + cw * .8:.1f}" cy="{g + 1:.1f}" r="{th * .12:.1f}" fill="#222"/>')
    out.append(_pole_flag(w * .4, g - th - 2, h * .32, _flag_cn))
    out.append(_pole_flag(w * .55, g - th - 2, h * .32, _flag_kp))
    # Motion lines.
    for i in range(3):
        out.append(f'<rect x="{w * .93:.1f}" y="{g - th * (.3 + i * .25):.1f}" width="{w * .05:.1f}" height="1.2" fill="#6b5b4b"/>')
    return ''.join(out)


def warming_bars(w, h, k='warm', values=(1.2, 1.35, 1.45, 1.55, 1.6, 1.75, 2.05), label='2°C'):
    """Rising temperature bars crossing a dashed 2°C line, with a thermometer."""
    out = [_sky(k, w, h, '#1d2b44', '#2c3e5e')]
    base = h * .9
    top = h * .14
    vmax = max(values) * 1.06
    n = len(values)
    bw = w * .62 / n
    cols = ['#f6d08a', '#f4b46a', '#f0975a', '#ea7a4b', '#e05c3c', '#d33f2f', '#c8102e']
    for i, v in enumerate(values):
        bh = (base - top) * v / vmax
        out.append(f'<rect x="{w * .06 + i * bw * 1.12:.1f}" y="{base - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{cols[min(i, 6)]}"/>')
    ly = base - (base - top) * 2.0 / vmax
    out.append(f'<line x1="{w * .04:.1f}" x2="{w * .78:.1f}" y1="{ly:.1f}" y2="{ly:.1f}" stroke="#fff" stroke-width="1.4" stroke-dasharray="4 3"/>')
    out.append(f'<text x="{w * .05:.1f}" y="{ly - 4:.1f}" font-family="Inter" font-weight="700" font-size="{h * .12:.1f}" fill="#fff">{label}</text>')
    tx, ty = w * .87, h * .18
    out.append(f'<rect x="{tx - w * .025:.1f}" y="{ty:.1f}" width="{w * .05:.1f}" height="{h * .58:.1f}" rx="{w * .025:.1f}" fill="#fff"/>')
    out.append(f'<circle cx="{tx:.1f}" cy="{ty + h * .62:.1f}" r="{w * .045:.1f}" fill="{RED}" stroke="#fff" stroke-width="2"/>')
    out.append(f'<rect x="{tx - w * .012:.1f}" y="{ty + h * .12:.1f}" width="{w * .024:.1f}" height="{h * .5:.1f}" fill="{RED}"/>')
    out.append(f'<rect y="{base:.1f}" width="{w}" height="{h - base:.1f}" fill="#13203a"/>')
    return ''.join(out)


def parliament_seats(w, h, k='parl', before=550, after=850, flag=_flag_in):
    """A domed parliament with a hemicycle of seats growing from one size to another."""
    g = h * .9
    out = [_sky(k, w, h, '#f7e8d0', '#f3dcb8')]
    # Domed building on the left.
    bx, bw = w * .04, w * .4
    out.append(f'<rect x="{bx:.1f}" y="{g - h * .32:.1f}" width="{bw:.1f}" height="{h * .32:.1f}" fill="#e3c8a0" stroke="#a8855a" stroke-width=".8"/>')
    for i in range(7):
        out.append(f'<rect x="{bx + 6 + i * (bw - 12) / 7:.1f}" y="{g - h * .28:.1f}" width="{(bw - 12) / 14:.1f}" height="{h * .26:.1f}" fill="#c9a77a"/>')
    out.append(f'<path d="M{bx + bw * .25:.1f},{g - h * .32:.1f} A{bw * .25:.1f},{h * .22:.1f} 0 0 1 {bx + bw * .75:.1f},{g - h * .32:.1f} Z" fill="#d6b07c" stroke="#a8855a" stroke-width=".8"/>')
    out.append(_pole_flag(bx + bw * .5, g - h * .53, h * .2, flag))
    # Hemicycle: grey seats are the old house, red seats the added ones.
    cx, cy, R = w * .74, g, min(w * .24, h * .78)
    rows = 6
    total = 0
    seats = []
    for rr in range(rows):
        rad = R * (.45 + .55 * rr / (rows - 1))
        n = int(10 + rr * 4)
        for i in range(n):
            a = math.pi * (i + .5) / n
            seats.append((cx - rad * math.cos(a), cy - rad * math.sin(a), a))
    seats.sort(key=lambda s: s[2])
    total = len(seats)
    old = round(total * before / after)
    for i, (sx, sy, a) in enumerate(seats):
        out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{R * .045:.1f}" fill="{"#6d6a63" if i < old else RED}"/>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#b8936a"/>')
    return ''.join(out)


def mountains_flood(w, h, k='nepal'):
    """Snow peaks above a valley with a glacier-lake flood scar and a small village."""
    out = [_sky(k, w, h, '#a9c6de', '#e6eef4')]
    out.append(f'<path d="M0,{h * .75:.1f} L{w * .18:.1f},{h * .25:.1f} L{w * .32:.1f},{h * .55:.1f} L{w * .5:.1f},{h * .12:.1f} '
               f'L{w * .7:.1f},{h * .5:.1f} L{w * .84:.1f},{h * .3:.1f} L{w},{h * .6:.1f} L{w},{h} L0,{h} Z" fill="#6f7d8c"/>')
    for px, py, s in ((.18, .25, .08), (.5, .12, .1), (.84, .3, .07)):
        out.append(f'<path d="M{w * (px - s):.1f},{h * (py + s * 1.6):.1f} L{w * px:.1f},{h * py:.1f} L{w * (px + s):.1f},{h * (py + s * 1.6):.1f} '
                   f'L{w * (px + s * .4):.1f},{h * (py + s * 1.2):.1f} L{w * px:.1f},{h * (py + s * 1.7):.1f} L{w * (px - s * .4):.1f},{h * (py + s * 1.2):.1f} Z" fill="#fff"/>')
    out.append(f'<path d="M{w * .47:.1f},{h * .45:.1f} C{w * .44:.1f},{h * .65:.1f} {w * .55:.1f},{h * .7:.1f} {w * .5:.1f},{h:.1f} L{w * .66:.1f},{h} '
               f'C{w * .62:.1f},{h * .7:.1f} {w * .54:.1f},{h * .6:.1f} {w * .53:.1f},{h * .45:.1f} Z" fill="#8a7458"/>')
    out.append(f'<path d="M0,{h * .82:.1f} L{w},{h * .78:.1f} L{w},{h} L0,{h} Z" fill="#5f6e4f"/>')
    for i, x in enumerate((.12, .2, .28, .76, .86)):
        hx = w * x
        out.append(f'<rect x="{hx:.1f}" y="{h * .8:.1f}" width="{w * .045:.1f}" height="{h * .08:.1f}" fill="#efe6d6"/>'
                   f'<path d="M{hx - 2:.1f},{h * .8:.1f} L{hx + w * .0225:.1f},{h * .74:.1f} L{hx + w * .045 + 2:.1f},{h * .8:.1f} Z" fill="{RED}"/>')
    return ''.join(out)


def tents_flood(w, h, k='gaza'):
    """Rows of white displacement tents standing in floodwater under heavy rain."""
    out = [_sky(k, w, h, '#5d6873', '#9aa5ad')]
    for i, x in enumerate((.1, .35, .62, .85)):
        out.append(f'<ellipse cx="{w * x:.1f}" cy="{h * .14:.1f}" rx="{w * .16:.1f}" ry="{h * .12:.1f}" fill="#4a535c"/>')
    r = random.Random(7)
    for _ in range(int(w * .35)):
        x, y = r.uniform(0, w), r.uniform(h * .15, h * .7)
        out.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x - 3:.1f}" y2="{y + 8:.1f}" stroke="#d6e2ea" stroke-width=".7" opacity=".8"/>')
    g = h * .74
    for row, (yy, sc) in enumerate(((g - h * .06, .8), (g, 1.0))):
        n = 6 if row == 0 else 5
        for i in range(n):
            tx = w * (.04 + i / n) + (w * .06 if row == 0 else 0)
            tw, th = w * .14 * sc, h * .2 * sc
            out.append(f'<path d="M{tx:.1f},{yy:.1f} L{tx + tw / 2:.1f},{yy - th:.1f} L{tx + tw:.1f},{yy:.1f} Z" fill="{"#e9e4da" if row else "#d6d0c4"}" stroke="#9c958a" stroke-width=".6"/>'
                       f'<path d="M{tx + tw * .42:.1f},{yy:.1f} L{tx + tw / 2:.1f},{yy - th * .55:.1f} L{tx + tw * .58:.1f},{yy:.1f} Z" fill="#7d776c"/>')
    out.append(f'<rect y="{g - 2:.1f}" width="{w}" height="{h - g + 2:.1f}" fill="#7f8f8a" opacity=".92"/>')
    for i in range(5):
        y = g + 4 + i * (h - g) / 5
        out.append(f'<path d="M0,{y:.1f} ' + ' '.join(f'Q{x + 6:.1f},{y - 2:.1f} {x + 12:.1f},{y:.1f}' for x in range(0, int(w), 12)) + '" stroke="#a9b8b3" stroke-width=".8" fill="none"/>')
    return ''.join(out)


def spacecraft_flyby(w, h, k='clipper'):
    """Europa Clipper with its long solar arrays passing close over the night side of Earth, Africa below."""
    out = [_sky(k, w, h, '#060b1d', '#101a3a')]
    out.append(_stars(w, h, int(w * .25), 11, 1.0))
    R = h * 1.1
    cx, cy = w * .3, h * 1.55
    out.append(f'<defs><radialGradient id="earth-{k}" cx=".5" cy=".3" r=".7"><stop offset="0" stop-color="#3f7fc4"/><stop offset="1" stop-color="#173a6b"/></radialGradient></defs>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="url(#earth-{k})"/>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R + 3:.1f}" fill="none" stroke="#7fc3ff" stroke-width="3" opacity=".35"/>')
    # A stylised Africa on the visible cap.
    ax, ay = cx + R * .05, cy - R * .93
    out.append(f'<path d="M{ax - R * .22:.1f},{ay:.1f} C{ax - R * .2:.1f},{ay - R * .05:.1f} {ax + R * .1:.1f},{ay - R * .06:.1f} {ax + R * .18:.1f},{ay + R * .02:.1f} '
               f'C{ax + R * .25:.1f},{ay + R * .08:.1f} {ax + R * .1:.1f},{ay + R * .2:.1f} {ax + R * .02:.1f},{ay + R * .3:.1f} '
               f'C{ax - R * .05:.1f},{ay + R * .2:.1f} {ax - R * .2:.1f},{ay + R * .1:.1f} {ax - R * .22:.1f},{ay:.1f} Z" fill="#c7a76a" opacity=".9"/>')
    # Trajectory.
    out.append(f'<path d="M{w * .02:.1f},{h * .62:.1f} Q{w * .45:.1f},{h * .28:.1f} {w * .98:.1f},{h * .3:.1f}" stroke="#ffd166" stroke-width="1.2" stroke-dasharray="4 3" fill="none"/>')
    sx, sy, s = w * .62, h * .3, h / 70
    out.append(f'<g transform="translate({sx:.1f},{sy:.1f}) rotate(-12) scale({s:.2f})">'
               f'<rect x="-30" y="-3" width="24" height="6" fill="#2f5fa8" stroke="#9cc3f0" stroke-width=".6"/>'
               f'<rect x="6" y="-3" width="24" height="6" fill="#2f5fa8" stroke="#9cc3f0" stroke-width=".6"/>'
               f'<line x1="-27" y1="0" x2="-9" y2="0" stroke="#9cc3f0" stroke-width=".4"/><line x1="9" y1="0" x2="27" y2="0" stroke="#9cc3f0" stroke-width=".4"/>'
               f'<rect x="-6" y="-5" width="12" height="10" fill="#d9d9d9"/><ellipse cx="0" cy="-8" rx="6" ry="2.5" fill="#f0f0f0"/></g>')
    out.append(f'<circle cx="{w * .9:.1f}" cy="{h * .2:.1f}" r="{h * .07:.1f}" fill="#d9a066"/>')
    return ''.join(out)


def jobless_chart(w, h, k='jobs', values=(215, 207, 199, 194, 189, 181), hi='181K'):
    """Falling bars of weekly jobless claims with the last bar highlighted."""
    out = [f'<rect width="{w}" height="{h}" fill="#eef2ef"/>']
    base, top = h * .86, h * .18
    vmin = min(values) * .9
    vmax = max(values) * 1.02
    n = len(values)
    bw = w * .74 / n
    for i, v in enumerate(values):
        bh = (base - top) * (v - vmin) / (vmax - vmin) + h * .06
        last = i == n - 1
        out.append(f'<rect x="{w * .08 + i * bw * 1.1:.1f}" y="{base - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{RED if last else "#6f9b8a"}"/>')
    out.append(f'<path d="M{w * .1:.1f},{top:.1f} L{w * .86:.1f},{base - h * .1:.1f}" stroke="{INK}" stroke-width="1.4" fill="none" marker-end="url(#arr-{k})"/>')
    out.append(f'<defs><marker id="arr-{k}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="{INK}"/></marker></defs>')
    out.append(f'<rect y="{base:.1f}" width="{w}" height="1.5" fill="{INK}"/>')
    # Office building with "help wanted" sign to the right.
    bx = w * .84
    out.append(f'<rect x="{bx:.1f}" y="{h * .35:.1f}" width="{w * .14:.1f}" height="{base - h * .35:.1f}" fill="#c9d4cf"/>')
    for yy in range(int(h * .4), int(base - 5), 7):
        out.append(f'<rect x="{bx + 3:.1f}" y="{yy}" width="{w * .14 - 6:.1f}" height="3" fill="#a9bab3"/>')
    return ''.join(out)


def hearing_chip(w, h, k='chip'):
    """A congressional hearing table with a witness microphone and a large microchip on the wall."""
    out = [f'<rect width="{w}" height="{h}" fill="#283a52"/>']
    h0 = h
    h = h * 1.0
    out.append(f'<rect x="0" y="0" width="{w}" height="{h * .62:.1f}" fill="#3a5170"/>')
    # Seal-like circle.
    cx, cy, r = w * .22, h * .32, h * .2
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#c9a24a"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * .75:.1f}" fill="#3a5170"/>'
               f'<path d="M{cx - r * .45:.1f},{cy + r * .2:.1f} L{cx:.1f},{cy - r * .45:.1f} L{cx + r * .45:.1f},{cy + r * .2:.1f} Z" fill="#c9a24a"/>')
    # Chip.
    px, py, s = w * .62, h * .1, h * .4
    out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{s:.1f}" height="{s:.1f}" rx="3" fill="#1a1f27" stroke="#7fd07f" stroke-width="1.2"/>'
               f'<rect x="{px + s * .25:.1f}" y="{py + s * .25:.1f}" width="{s * .5:.1f}" height="{s * .5:.1f}" fill="#76b900"/>')
    for i in range(5):
        o = s * (.15 + i * .175)
        out.append(f'<rect x="{px - 5:.1f}" y="{py + o - 1:.1f}" width="5" height="2" fill="#c7c7c7"/><rect x="{px + s:.1f}" y="{py + o - 1:.1f}" width="5" height="2" fill="#c7c7c7"/>'
                   f'<rect x="{px + o - 1:.1f}" y="{py - 5:.1f}" width="2" height="5" fill="#c7c7c7"/><rect x="{px + o - 1:.1f}" y="{py + s:.1f}" width="2" height="5" fill="#c7c7c7"/>')
    # Witness table and figure.
    out.append(f'<rect x="0" y="{h * .72:.1f}" width="{w}" height="{h * .28:.1f}" fill="#6b4a2e"/>')
    fx = w * .45
    out.append(f'<circle cx="{fx:.1f}" cy="{h * .42:.1f}" r="{h * .13:.1f}" fill="#d9b38c"/>'
               f'<path d="M{fx - h * .1:.1f},{h * .36:.1f} Q{fx:.1f},{h * .22:.1f} {fx + h * .12:.1f},{h * .34:.1f} Z" fill="#cfcfcf"/>'
               f'<path d="M{fx - h * .26:.1f},{h * .78:.1f} Q{fx:.1f},{h * .5:.1f} {fx + h * .26:.1f},{h * .78:.1f} Z" fill="#1b1b1b"/>')
    out.append(f'<rect x="{fx + h * .28:.1f}" y="{h * .55:.1f}" width="1.8" height="{h * .18:.1f}" fill="#bbb"/><circle cx="{fx + h * .29:.1f}" cy="{h * .54:.1f}" r="3" fill="#333"/>')
    out.append(f'<rect x="{fx - h * .1:.1f}" y="{h * .76:.1f}" width="{h * .2:.1f}" height="{h * .07:.1f}" fill="#f1ead9"/>')
    return ''.join(out)


def court_gavel(w, h, k='court', flag=None):
    """A columned courthouse with a gavel and the scales of justice."""
    g = h * .86
    out = [_sky(k, w, h, '#c9d6e3', '#eef2f6')]
    bx, bw = w * .08, w * .5
    out.append(f'<path d="M{bx - 4:.1f},{g - h * .55:.1f} L{bx + bw / 2:.1f},{g - h * .78:.1f} L{bx + bw + 4:.1f},{g - h * .55:.1f} Z" fill="#e8e2d6" stroke="#8a8578" stroke-width=".8"/>')
    out.append(f'<rect x="{bx:.1f}" y="{g - h * .55:.1f}" width="{bw:.1f}" height="{h * .06:.1f}" fill="#d8d0c0"/>')
    for i in range(6):
        out.append(f'<rect x="{bx + 4 + i * (bw - 8) / 5.6:.1f}" y="{g - h * .49:.1f}" width="{bw / 14:.1f}" height="{h * .45:.1f}" fill="#efe9dd" stroke="#a39d90" stroke-width=".5"/>')
    out.append(f'<rect x="{bx - 6:.1f}" y="{g - h * .05:.1f}" width="{bw + 12:.1f}" height="{h * .05:.1f}" fill="#bfb7a8"/>')
    if flag:
        out.append(_pole_flag(bx + bw / 2, g - h * .78, h * .16, flag))
    # Gavel.
    gx, gy = w * .76, g - h * .18
    out.append(f'<g transform="translate({gx:.1f},{gy:.1f}) rotate(-35)"><rect x="-{h * .22:.1f}" y="-{h * .06:.1f}" width="{h * .2:.1f}" height="{h * .12:.1f}" rx="2" fill="#7a4a24"/>'
               f'<rect x="-{h * .02:.1f}" y="-{h * .02:.1f}" width="{h * .32:.1f}" height="{h * .04:.1f}" fill="#8c5a2f"/></g>')
    out.append(f'<ellipse cx="{gx - h * .02:.1f}" cy="{g - h * .02:.1f}" rx="{h * .14:.1f}" ry="{h * .04:.1f}" fill="#6b3f1e"/>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#9aa3ad"/>')
    return ''.join(out)


def tanker_mine(w, h, k='tanker'):
    """An oil tanker at sea with an explosion at its waterline and smoke."""
    out = [_sky(k, w, h, '#f2d2a9', '#f8e9d2')]
    sea = h * .66
    out.append(f'<rect y="{sea:.1f}" width="{w}" height="{h - sea:.1f}" fill="#2e6f8e"/>')
    for i in range(4):
        y = sea + 5 + i * 6
        out.append(f'<path d="M0,{y:.1f} ' + ' '.join(f'Q{x + 7:.1f},{y - 2:.1f} {x + 14:.1f},{y:.1f}' for x in range(0, int(w), 14)) + '" stroke="#5c97b3" stroke-width=".8" fill="none"/>')
    tx, tw, th = w * .12, w * .66, h * .14
    out.append(f'<path d="M{tx:.1f},{sea - th:.1f} L{tx + tw:.1f},{sea - th:.1f} L{tx + tw - w * .04:.1f},{sea + th * .35:.1f} L{tx + w * .02:.1f},{sea + th * .35:.1f} Z" fill="#8c2b22"/>'
               f'<rect x="{tx:.1f}" y="{sea - th:.1f}" width="{tw:.1f}" height="{th * .35:.1f}" fill="#2d2d2d"/>')
    out.append(f'<rect x="{tx + w * .03:.1f}" y="{sea - th - h * .16:.1f}" width="{w * .09:.1f}" height="{h * .16:.1f}" fill="#f1efe8"/>'
               f'<rect x="{tx + w * .05:.1f}" y="{sea - th - h * .22:.1f}" width="{w * .02:.1f}" height="{h * .06:.1f}" fill="#333"/>')
    for i in range(4):
        out.append(f'<rect x="{tx + w * .16 + i * w * .11:.1f}" y="{sea - th - 3:.1f}" width="{w * .07:.1f}" height="3" fill="#6a6a6a"/>')
    ex, ey = tx + tw * .72, sea - th * .1
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{h * .1:.1f}" fill="#f28c28"/><circle cx="{ex:.1f}" cy="{ey:.1f}" r="{h * .055:.1f}" fill="#ffd23f"/>')
    out.append(_smoke(ex + w * .02, ey - h * .14, h * .07, '#3a3d44', .88))
    # Sea mine.
    mx, my = w * .88, sea + h * .12
    out.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{h * .05:.1f}" fill="#222"/>' + ''.join(
        f'<line x1="{mx:.1f}" y1="{my:.1f}" x2="{mx + h * .08 * math.cos(a):.1f}" y2="{my + h * .08 * math.sin(a):.1f}" stroke="#222" stroke-width="1.6"/>' for a in [i * math.pi / 4 for i in range(8)]))
    return ''.join(out)


def tower_debris(w, h, k='riyadh'):
    """A desert-city skyline at night with a tall tower hit by falling missile debris."""
    out = [_sky(k, w, h, '#0e1630', '#33395e')]
    out.append(_stars(w, h, int(w * .15), 5, .4))
    g = h * .88
    r = random.Random(9)
    x = 0
    while x < w:
        bw, bh = r.uniform(.05, .09) * w, r.uniform(.15, .38) * h
        out.append(f'<rect x="{x:.1f}" y="{g - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="#262c48"/>')
        for wy in range(int(g - bh + 4), int(g - 3), 6):
            if r.random() < .6:
                out.append(f'<rect x="{x + bw * .3:.1f}" y="{wy}" width="{bw * .4:.1f}" height="2" fill="#f2c66d" opacity=".7"/>')
        x += bw + 1.5
    # Kingdom-Centre-like tower with an opening at the top.
    tx, tw = w * .56, w * .12
    out.append(f'<path d="M{tx:.1f},{g:.1f} L{tx + tw * .1:.1f},{h * .12:.1f} Q{tx + tw / 2:.1f},{h * .32:.1f} {tx + tw * .9:.1f},{h * .12:.1f} L{tx + tw:.1f},{g:.1f} Z" fill="#5b6a8f"/>')
    out.append(_flame(tx + tw * .85, h * .5, h * .05))
    out.append(_smoke(tx + tw * 1.1, h * .38, h * .06, '#8a8fa3', .75))
    # Debris streak.
    out.append(f'<path d="M{w * .05:.1f},{h * .05:.1f} L{tx + tw * .85:.1f},{h * .45:.1f}" stroke="#ffb347" stroke-width="1.6" stroke-dasharray="1 3" fill="none"/>')
    for i in range(5):
        out.append(f'<rect x="{tx + tw * (.6 + i * .12):.1f}" y="{h * (.55 + i * .05):.1f}" width="2.5" height="2.5" fill="#ffb347" transform="rotate(30 {tx + tw * (.6 + i * .12):.1f} {h * (.55 + i * .05):.1f})"/>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#c9a46a"/>')
    return ''.join(out)


def migrant_boat(w, h, k='boat'):
    """A crowded wooden pirogue on a rough grey Atlantic, a rescue vessel in the distance."""
    out = [_sky(k, w, h, '#8c99a6', '#c5ccd2')]
    sea = h * .5
    out.append(f'<rect y="{sea:.1f}" width="{w}" height="{h - sea:.1f}" fill="#365a72"/>')
    out.append(f'<rect x="{w * .74:.1f}" y="{sea - h * .07:.1f}" width="{w * .16:.1f}" height="{h * .05:.1f}" fill="#f2f2f2"/>'
               f'<rect x="{w * .8:.1f}" y="{sea - h * .12:.1f}" width="{w * .05:.1f}" height="{h * .05:.1f}" fill="{RED}"/>')
    for i in range(5):
        y = sea + 6 + i * (h - sea) / 5
        out.append(f'<path d="M0,{y:.1f} ' + ' '.join(f'Q{x + 9:.1f},{y - 4:.1f} {x + 18:.1f},{y:.1f}' for x in range(0, int(w), 18)) + '" stroke="#6d93ab" stroke-width="1" fill="none"/>')
    bx, by, bw = w * .14, h * .72, w * .56
    out.append(f'<path d="M{bx:.1f},{by - h * .08:.1f} L{bx + bw:.1f},{by - h * .12:.1f} L{bx + bw * .9:.1f},{by + h * .06:.1f} L{bx + bw * .1:.1f},{by + h * .06:.1f} Z" fill="#7b4a2a"/>'
               f'<path d="M{bx:.1f},{by - h * .08:.1f} L{bx + bw:.1f},{by - h * .12:.1f} L{bx + bw:.1f},{by - h * .09:.1f} L{bx:.1f},{by - h * .05:.1f} Z" fill="#e2b13c"/>')
    r = random.Random(4)
    for i in range(16):
        px = bx + bw * (.08 + i * .055)
        py = by - h * .1 - (i * .003) * h
        col = r.choice(['#e05c3c', '#f0c419', '#2e86de', '#ffffff', '#6ab04c', '#222'])
        out.append(f'<circle cx="{px:.1f}" cy="{py - h * .045:.1f}" r="{h * .022:.1f}" fill="#4a2f22"/><rect x="{px - h * .02:.1f}" y="{py - h * .025:.1f}" width="{h * .04:.1f}" height="{h * .04:.1f}" fill="{col}"/>')
    return ''.join(out)


def visa_stamp(w, h, k='visa'):
    """A passport with a visa page and a red refusal stamp beside EU stars."""
    out = [f'<rect width="{w}" height="{h}" fill="#20366b"/>']
    out.append(_flag_eu(w * .04, h * .12, h * .9, h * .76))
    px, py, pw, ph = w * .45, h * .12, w * .22, h * .76
    out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="3" fill="#7a1f2b"/>'
               f'<circle cx="{px + pw / 2:.1f}" cy="{py + ph * .42:.1f}" r="{pw * .22:.1f}" fill="none" stroke="#d7b46a" stroke-width="1.2"/>'
               f'<rect x="{px + pw * .2:.1f}" y="{py + ph * .75:.1f}" width="{pw * .6:.1f}" height="2" fill="#d7b46a"/>')
    sx, sy, sr = w * .82, h * .5, h * .3
    out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{sr:.1f}" fill="none" stroke="#e03a3e" stroke-width="3"/>'
               f'<line x1="{sx - sr * .7:.1f}" y1="{sy + sr * .7:.1f}" x2="{sx + sr * .7:.1f}" y2="{sy - sr * .7:.1f}" stroke="#e03a3e" stroke-width="3"/>')
    return ''.join(out)


def quake_house(w, h, k='quake'):
    """A coastal house with a cracked wall beside a seismograph trace."""
    g = h * .82
    out = [_sky(k, w, h, '#bfe0f0', '#eef7fb')]
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#c8b48a"/>')
    hx, hw = w * .06, w * .3
    out.append(f'<rect x="{hx:.1f}" y="{g - h * .32:.1f}" width="{hw:.1f}" height="{h * .32:.1f}" fill="#f3efe6" stroke="#8f8879" stroke-width=".8"/>'
               f'<path d="M{hx - 4:.1f},{g - h * .32:.1f} L{hx + hw / 2:.1f},{g - h * .55:.1f} L{hx + hw + 4:.1f},{g - h * .32:.1f} Z" fill="{RED}"/>'
               f'<path d="M{hx + hw * .55:.1f},{g - h * .32:.1f} L{hx + hw * .45:.1f},{g - h * .22:.1f} L{hx + hw * .6:.1f},{g - h * .14:.1f} L{hx + hw * .5:.1f},{g:.1f}" stroke="#333" stroke-width="1.2" fill="none"/>')
    # Seismograph strip.
    sx, sw = w * .45, w * .5
    out.append(f'<rect x="{sx:.1f}" y="{h * .18:.1f}" width="{sw:.1f}" height="{h * .5:.1f}" fill="#fff" stroke="#999" stroke-width=".6"/>')
    pts = []
    r = random.Random(2)
    for i in range(60):
        x = sx + 3 + i * (sw - 6) / 59
        amp = (h * .2) * math.exp(-((i - 22) / 8) ** 2) + 1
        pts.append(f'{x:.1f},{h * .43 + r.uniform(-amp, amp):.1f}')
    out.append(f'<polyline points="{" ".join(pts)}" stroke="{RED}" stroke-width="1.2" fill="none"/>')
    return ''.join(out)


def chess_board(w, h, k='chess'):
    """A chessboard with a white and a black king, and a scoreboard."""
    out = [f'<rect width="{w}" height="{h}" fill="#2b2f3a"/>']
    bx, by, bs = w * .05, h * .08, h * .86
    n = 4
    c = bs / n
    for i in range(n):
        for j in range(n):
            out.append(f'<rect x="{bx + i * c:.1f}" y="{by + j * c:.1f}" width="{c:.1f}" height="{c:.1f}" fill="{"#e9dcc0" if (i + j) % 2 == 0 else "#8a6a48"}"/>')
    # King (white) and king (black) silhouettes.
    for px, col, edge in ((bx + c * 1.0, '#fbfaf5', '#555'), (bx + c * 3.0, "#1a1a1a", '#888')):
        py = by + c * 2.75
        out.append(f'<path d="M{px - c * .45:.1f},{py:.1f} L{px + c * .45:.1f},{py:.1f} L{px + c * .3:.1f},{py - c * .3:.1f} L{px + c * .22:.1f},{py - c * 1.3:.1f} '
                   f'L{px - c * .22:.1f},{py - c * 1.3:.1f} L{px - c * .3:.1f},{py - c * .3:.1f} Z" fill="{col}" stroke="{edge}" stroke-width=".7"/>'
                   f'<rect x="{px - c * .06:.1f}" y="{py - c * 1.75:.1f}" width="{c * .12:.1f}" height="{c * .4:.1f}" fill="{col}" stroke="{edge}" stroke-width=".5"/>'
                   f'<rect x="{px - c * .18:.1f}" y="{py - c * 1.62:.1f}" width="{c * .36:.1f}" height="{c * .12:.1f}" fill="{col}" stroke="{edge}" stroke-width=".5"/>')
    sx = bx + bs + w * .05
    out.append(f'<rect x="{sx:.1f}" y="{h * .2:.1f}" width="{w - sx - w * .05:.1f}" height="{h * .6:.1f}" rx="3" fill="#11141b" stroke="#555" stroke-width=".7"/>')
    out.append(f'<text x="{(sx + w * .95) / 2:.1f}" y="{h * .38:.1f}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="{h * .13:.1f}" fill="#cfd6e4">GAME 8</text>')
    out.append(f'<text x="{(sx + w * .95) / 2:.1f}" y="{h * .68:.1f}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="{h * .28:.1f}" fill="#f3d27a">½–½</text>')
    return ''.join(out)


def refinery_fire(w, h, k='refinery'):
    """A refinery at night with distillation towers, a burning tank and drones overhead."""
    out = [_sky(k, w, h, '#151a2e', '#4a3040')]
    out.append(_stars(w, h, int(w * .1), 3, .35))
    g = h * .86
    for i, (x, tw, th) in enumerate(((.08, .05, .55), (.16, .04, .45), (.62, .05, .5), (.7, .035, .38))):
        out.append(f'<rect x="{w * x:.1f}" y="{g - h * th:.1f}" width="{w * tw:.1f}" height="{h * th:.1f}" fill="#3b4256"/>'
                   + ''.join(f'<rect x="{w * x - 2:.1f}" y="{g - h * th + j * h * .1:.1f}" width="{w * tw + 4:.1f}" height="1.5" fill="#596179"/>' for j in range(1, int(th * 10))))
    for x in (.28, .82):
        out.append(f'<rect x="{w * x:.1f}" y="{g - h * .18:.1f}" width="{w * .1:.1f}" height="{h * .18:.1f}" fill="#4d5468"/><ellipse cx="{w * (x + .05):.1f}" cy="{g - h * .18:.1f}" rx="{w * .05:.1f}" ry="{h * .03:.1f}" fill="#5d657c"/>')
    fx = w * .45
    out.append(f'<rect x="{fx - w * .06:.1f}" y="{g - h * .2:.1f}" width="{w * .12:.1f}" height="{h * .2:.1f}" fill="#4d5468"/>')
    out.append(_smoke(fx + w * .03, g - h * .55, h * .1, '#2a2a30', .9))
    out.append(_flame(fx - w * .02, g - h * .18, h * .1))
    out.append(_flame(fx + w * .035, g - h * .2, h * .08))
    out.append(_drone(w * .78, h * .18, h / 110, '#c9cdd6'))
    out.append(_drone(w * .9, h * .3, h / 130, '#c9cdd6'))
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#20242f"/>')
    return ''.join(out)


def phone_scam(w, h, k='meta'):
    """A smartphone showing a fake celebrity investment ad, a warning sign and EU stars."""
    out = [f'<rect width="{w}" height="{h}" fill="#e9eef6"/>']
    out.append(_flag_eu(w * .03, h * .15, h * .95, h * .7))
    px, py, pw, ph = w * .42, h * .06, h * .55, h * .9
    out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="6" fill="#1b1f27"/>'
               f'<rect x="{px + 3:.1f}" y="{py + 6:.1f}" width="{pw - 6:.1f}" height="{ph - 12:.1f}" fill="#fff"/>'
               f'<rect x="{px + 6:.1f}" y="{py + 10:.1f}" width="{pw - 12:.1f}" height="{ph * .32:.1f}" fill="#f2c94c"/>'
               f'<text x="{px + pw / 2:.1f}" y="{py + 10 + ph * .23:.1f}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="{ph * .17:.1f}" fill="#1b1f27">$$$</text>'
               + ''.join(f'<rect x="{px + 6:.1f}" y="{py + ph * (.5 + i * .1):.1f}" width="{(pw - 12) * (1 - i * .2):.1f}" height="2.5" fill="#bcc3cf"/>' for i in range(4)))
    tx, ty, ts = w * .8, h * .5, h * .36
    out.append(f'<path d="M{tx:.1f},{ty - ts:.1f} L{tx + ts:.1f},{ty + ts * .7:.1f} L{tx - ts:.1f},{ty + ts * .7:.1f} Z" fill="#c8102e"/>'
               f'<rect x="{tx - 2:.1f}" y="{ty - ts * .45:.1f}" width="4" height="{ts * .65:.1f}" fill="#fff"/><circle cx="{tx:.1f}" cy="{ty + ts * .43:.1f}" r="2.4" fill="#fff"/>')
    return ''.join(out)


def currency_slide(w, h, k='fx', symbol='¥', label='161.47'):
    """A falling currency line on a trading screen with a large currency symbol and a video-call window."""
    out = [f'<rect width="{w}" height="{h}" fill="#0f1b2d"/>']
    for i in range(1, 5):
        out.append(f'<line x1="0" x2="{w}" y1="{h * i / 5:.1f}" y2="{h * i / 5:.1f}" stroke="#22324a" stroke-width=".7"/>')
    r = random.Random(8)
    pts, y = [], h * .3
    for i in range(40):
        y += r.uniform(-2, 4) * h / 90
        pts.append(f'{w * .04 + i * w * .62 / 39:.1f},{min(y, h * .85):.1f}')
    out.append(f'<polyline points="{" ".join(pts)}" stroke="#ff5a5f" stroke-width="2" fill="none"/>')
    lx, ly = pts[-1].split(',')
    out.append(f'<circle cx="{lx}" cy="{ly}" r="3.5" fill="#ff5a5f"/>')
    out.append(f'<text x="{w * .05:.1f}" y="{h * .22:.1f}" font-family="Inter" font-weight="800" font-size="{h * .16:.1f}" fill="#ff8a8e">{label}</text>')
    cx, cy, cr = w * .84, h * .5, h * .34
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{cr:.1f}" fill="#d9b44a" stroke="#f3d98a" stroke-width="2"/>'
               f'<text x="{cx:.1f}" y="{cy + cr * .38:.1f}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="{cr * 1.1:.1f}" fill="#7a5a12">{symbol}</text>')
    return ''.join(out)


def unrest_fire(w, h, k='unrest'):
    """A burning roadblock of tyres in a highland town street at dusk, with smoke and a police truck."""
    g = h * .8
    out = [_sky(k, w, h, '#d98a5f', '#f2c99c')]
    out.append(f'<path d="M0,{g - h * .25:.1f} Q{w * .25:.1f},{g - h * .5:.1f} {w * .5:.1f},{g - h * .3:.1f} T{w},{g - h * .35:.1f} L{w},{g:.1f} L0,{g:.1f} Z" fill="#4f6a4a"/>')
    for x in (.05, .2, .72, .86):
        out.append(f'<rect x="{w * x:.1f}" y="{g - h * .2:.1f}" width="{w * .1:.1f}" height="{h * .2:.1f}" fill="#efe2cc"/>'
                   f'<path d="M{w * x - 2:.1f},{g - h * .2:.1f} L{w * (x + .05):.1f},{g - h * .3:.1f} L{w * (x + .1) + 2:.1f},{g - h * .2:.1f} Z" fill="#7a5038"/>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#6d6259"/>')
    tx = w * .45
    for i in range(3):
        out.append(f'<ellipse cx="{tx + i * h * .09:.1f}" cy="{g - h * .02:.1f}" rx="{h * .05:.1f}" ry="{h * .03:.1f}" fill="#1d1d1d"/>')
    out.append(_smoke(tx + h * .1, g - h * .3, h * .09, '#2f2f33', .88))
    out.append(_flame(tx + h * .04, g - h * .02, h * .08))
    out.append(_flame(tx + h * .14, g - h * .02, h * .07))
    px = w * .66
    out.append(f'<rect x="{px:.1f}" y="{g - h * .13:.1f}" width="{w * .14:.1f}" height="{h * .11:.1f}" rx="2" fill="#3a4a5c"/>'
               f'<rect x="{px + w * .02:.1f}" y="{g - h * .16:.1f}" width="{w * .05:.1f}" height="{h * .03:.1f}" fill="#2e86de"/>'
               f'<circle cx="{px + w * .03:.1f}" cy="{g - h * .01:.1f}" r="{h * .025:.1f}" fill="#111"/><circle cx="{px + w * .11:.1f}" cy="{g - h * .01:.1f}" r="{h * .025:.1f}" fill="#111"/>')
    return ''.join(out)


def _flag_ve(x, y, w, h):
    stars = ''.join(f'<circle cx="{x + w / 2 + h * .22 * math.cos(math.pi * (1 + i / 7)):.1f}" cy="{y + h * .58 + h * .22 * math.sin(math.pi * (1 + i / 7)):.1f}" r="{h * .03:.2f}" fill="#fff"/>' for i in range(8))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h / 3}" fill="#ffcc00"/><rect x="{x}" y="{y + h / 3}" width="{w}" height="{h / 3}" fill="#00247d"/>'
            f'<rect x="{x}" y="{y + 2 * h / 3}" width="{w}" height="{h / 3}" fill="#cf142b"/>' + stars)


def elnino_globe(w, h, k='elnino'):
    """The Pacific Ocean on a globe with a red-hot tongue of warm water along the equator."""
    out = [f'<rect width="{w}" height="{h}" fill="#0d1a33"/>', _stars(w, h, int(w * .12), 21, 1.0)]
    cx, cy, R = w * .42, h * .5, h * .46
    out.append(f'<defs><radialGradient id="o-{k}" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#3d86c6"/><stop offset="1" stop-color="#173f73"/></radialGradient>'
               f'<linearGradient id="t-{k}" x1="0" x2="1"><stop offset="0" stop-color="#f6a04d" stop-opacity=".2"/><stop offset=".55" stop-color="#e8532f"/><stop offset="1" stop-color="#c8102e"/></linearGradient>'
               f'<clipPath id="c-{k}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}"/></clipPath></defs>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="url(#o-{k})"/>')
    out.append(f'<g clip-path="url(#c-{k})">'
               f'<path d="M{cx + R * .55:.1f},{cy - R * 1.1:.1f} C{cx + R * .75:.1f},{cy - R * .4:.1f} {cx + R * .6:.1f},{cy - R * .1:.1f} {cx + R * .8:.1f},{cy + R * .2:.1f} '
               f'C{cx + R * .9:.1f},{cy + R * .5:.1f} {cx + R * .75:.1f},{cy + R * .8:.1f} {cx + R * .9:.1f},{cy + R * 1.1:.1f} L{cx + R * 1.2:.1f},{cy + R * 1.1:.1f} L{cx + R * 1.2:.1f},{cy - R * 1.1:.1f} Z" fill="#9c8a5c"/>'
               f'<path d="M{cx - R * 1.1:.1f},{cy - R * .9:.1f} C{cx - R * .8:.1f},{cy - R * .7:.1f} {cx - R * .75:.1f},{cy - R * .3:.1f} {cx - R * .95:.1f},{cy - R * .1:.1f} L{cx - R * 1.1:.1f},{cy:.1f} Z" fill="#9c8a5c"/>'
               f'<path d="M{cx - R * .9:.1f},{cy + R * .02:.1f} C{cx - R * .3:.1f},{cy - R * .2:.1f} {cx + R * .3:.1f},{cy - R * .18:.1f} {cx + R * .78:.1f},{cy - R * .05:.1f} '
               f'C{cx + R * .8:.1f},{cy + R * .12:.1f} {cx + R * .3:.1f},{cy + R * .2:.1f} {cx - R * .9:.1f},{cy + R * .1:.1f} Z" fill="url(#t-{k})"/></g>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="none" stroke="#8fc6ff" stroke-width="1.5" opacity=".5"/>')
    tx = w * .86
    out.append(f'<rect x="{tx - w * .025:.1f}" y="{h * .14:.1f}" width="{w * .05:.1f}" height="{h * .56:.1f}" rx="{w * .025:.1f}" fill="#fff"/>'
               f'<rect x="{tx - w * .012:.1f}" y="{h * .2:.1f}" width="{w * .024:.1f}" height="{h * .55:.1f}" fill="{RED}"/>'
               f'<circle cx="{tx:.1f}" cy="{h * .76:.1f}" r="{w * .045:.1f}" fill="{RED}" stroke="#fff" stroke-width="2"/>')
    return ''.join(out)


def bitcoin_drop(w, h, k='btc'):
    """A bitcoin coin tumbling down a red falling chart."""
    out = [f'<rect width="{w}" height="{h}" fill="#151a24"/>']
    pts = [(.04, .2), (.18, .26), (.28, .22), (.4, .4), (.5, .36), (.62, .58), (.72, .55), (.86, .82)]
    out.append(f'<polyline points="{" ".join(f"{w * x:.1f},{h * y:.1f}" for x, y in pts)}" stroke="#ff5a5f" stroke-width="2.4" fill="none"/>')
    out.append(f'<path d="M{w * .04:.1f},{h * .2:.1f} ' + ' '.join(f'L{w * x:.1f},{h * y:.1f}' for x, y in pts[1:]) + f' L{w * .86:.1f},{h:.1f} L{w * .04:.1f},{h:.1f} Z" fill="#ff5a5f" opacity=".15"/>')
    cx, cy, r = w * .8, h * .38, h * .26
    out.append(f'<g transform="rotate(-20 {cx:.1f} {cy:.1f})"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="#f7931a" stroke="#ffc46b" stroke-width="2"/>'
               f'<text x="{cx:.1f}" y="{cy + r * .38:.1f}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="{r * 1.1:.1f}" fill="#fff">B</text>'
               f'<rect x="{cx - r * .15:.1f}" y="{cy - r * .62:.1f}" width="{r * .08:.1f}" height="{r * 1.24:.1f}" fill="#fff"/><rect x="{cx + r * .07:.1f}" y="{cy - r * .62:.1f}" width="{r * .08:.1f}" height="{r * 1.24:.1f}" fill="#fff"/></g>')
    for i in range(3):
        out.append(f'<path d="M{cx - r * 1.3 - i * 6:.1f},{cy - r * (.6 - i * .5):.1f} l-8,-6" stroke="#ffc46b" stroke-width="1.3"/>')
    return ''.join(out)


def exile_return(w, h, k='venezuela'):
    """A crowd waving Venezuelan flags as a plane lands at dawn."""
    g = h * .78
    out = [_sky(k, w, h, '#f5b77a', '#fde3c2')]
    out.append(f'<circle cx="{w * .2:.1f}" cy="{h * .5:.1f}" r="{h * .16:.1f}" fill="#fbd38d"/>')
    px, py = w * .62, h * .22
    out.append(f'<g transform="translate({px:.1f},{py:.1f}) rotate(8) scale({h / 90:.2f})"><path d="M-28,0 L26,-2 Q32,0 26,3 L-28,4 Z" fill="#f4f4f4" stroke="#999" stroke-width=".5"/>'
               f'<path d="M-4,1 L-14,14 L-8,14 L6,2 Z" fill="#d9d9d9"/><path d="M-4,0 L-12,-10 L-7,-10 L4,0 Z" fill="#d9d9d9"/><path d="M-26,0 L-30,-9 L-25,-9 L-20,0 Z" fill="#00247d"/></g>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#5c4b3c"/>')
    r = random.Random(12)
    for i in range(26):
        x = w * (i + .5) / 26 + r.uniform(-2, 2)
        y = g + r.uniform(-2, 4)
        out.append(f'<circle cx="{x:.1f}" cy="{y - h * .1:.1f}" r="{h * .035:.1f}" fill="#3b2a20"/><rect x="{x - h * .04:.1f}" y="{y - h * .065:.1f}" width="{h * .08:.1f}" height="{h * .14:.1f}" rx="2" fill="{r.choice(["#ffcc00", "#00247d", "#cf142b", "#f2f2f2"])}"/>')
    for x in (.12, .38, .55, .82):
        out.append(_pole_flag(w * x, g - h * .1, h * .3, _flag_ve))
    return ''.join(out)


def oil_barrel(w, h, k='oil', label='$92.94'):
    """An oil barrel beside a falling price arrow and a pumpjack."""
    g = h * .86
    out = [_sky(k, w, h, '#e9d7b9', '#f6ecdc')]
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#b89b72"/>')
    bx, bw, bh = w * .08, h * .45, h * .62
    out.append(f'<rect x="{bx:.1f}" y="{g - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="#1f3d5c"/>'
               + ''.join(f'<rect x="{bx - 1:.1f}" y="{g - bh + bh * f:.1f}" width="{bw + 2:.1f}" height="3" fill="#2f5880"/>' for f in (.18, .5, .82)))
    out.append(f'<text x="{bx + bw / 2:.1f}" y="{g - bh * .32:.1f}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="{h * .12:.1f}" fill="#fff">OIL</text>')
    ax = w * .42
    out.append(f'<path d="M{ax:.1f},{h * .15:.1f} L{ax + w * .14:.1f},{h * .45:.1f} L{ax + w * .2:.1f},{h * .35:.1f} L{ax + w * .3:.1f},{h * .62:.1f}" stroke="{RED}" stroke-width="3.5" fill="none"/>'
               f'<path d="M{ax + w * .3 - 7:.1f},{h * .62 - 9:.1f} L{ax + w * .3 + 3:.1f},{h * .62 + 3:.1f} L{ax + w * .3 - 11:.1f},{h * .62 + 2:.1f} Z" fill="{RED}"/>')
    jx = w * .82
    out.append(f'<path d="M{jx - w * .06:.1f},{g:.1f} L{jx:.1f},{g - h * .42:.1f} L{jx + w * .06:.1f},{g:.1f}" stroke="#333" stroke-width="2.5" fill="none"/>'
               f'<path d="M{jx - w * .12:.1f},{g - h * .36:.1f} L{jx + w * .1:.1f},{g - h * .5:.1f}" stroke="#333" stroke-width="4"/>'
               f'<path d="M{jx - w * .14:.1f},{g - h * .42:.1f} q-6,6 0,14" stroke="#333" stroke-width="4" fill="none"/>')
    return ''.join(out)


def brasilia_congress(w, h, k='brazil'):
    """Brazil's National Congress: twin towers between an upturned and a downturned dome."""
    g = h * .8
    out = [_sky(k, w, h, '#7fb4e0', '#d8ecf8')]
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#8fbf6a"/>')
    out.append(f'<rect x="{w * .08:.1f}" y="{g - h * .1:.1f}" width="{w * .84:.1f}" height="{h * .1:.1f}" fill="#e9eef1" stroke="#9aa5ad" stroke-width=".6"/>')
    tx = w * .46
    for dx in (0, w * .055):
        out.append(f'<rect x="{tx + dx:.1f}" y="{g - h * .72:.1f}" width="{w * .045:.1f}" height="{h * .62:.1f}" fill="#f4f6f7" stroke="#9aa5ad" stroke-width=".6"/>'
                   + ''.join(f'<rect x="{tx + dx + 2:.1f}" y="{g - h * .7 + j * 5:.1f}" width="{w * .045 - 4:.1f}" height="1.4" fill="#b9c4cc"/>' for j in range(int(h * .6 / 5))))
    out.append(f'<path d="M{w * .18:.1f},{g - h * .3:.1f} Q{w * .27:.1f},{g - h * .04:.1f} {w * .36:.1f},{g - h * .3:.1f} Z" fill="#f4f6f7" stroke="#9aa5ad" stroke-width=".8"/>')
    out.append(f'<path d="M{w * .66:.1f},{g - h * .1:.1f} Q{w * .75:.1f},{g - h * .36:.1f} {w * .84:.1f},{g - h * .1:.1f} Z" fill="#f4f6f7" stroke="#9aa5ad" stroke-width=".8"/>')
    flag = f'<rect x="{w * .88:.1f}" y="{h * .08:.1f}" width="{h * .3:.1f}" height="{h * .2:.1f}" fill="#009c3b"/>' \
           f'<path d="M{w * .88 + h * .15:.1f},{h * .1:.1f} L{w * .88 + h * .28:.1f},{h * .18:.1f} L{w * .88 + h * .15:.1f},{h * .26:.1f} L{w * .88 + h * .02:.1f},{h * .18:.1f} Z" fill="#ffdf00"/>' \
           f'<circle cx="{w * .88 + h * .15:.1f}" cy="{h * .18:.1f}" r="{h * .045:.1f}" fill="#002776"/>'
    out.append(f'<rect x="{w * .88 - 1:.1f}" y="{h * .08:.1f}" width="1.2" height="{g - h * .08:.1f}" fill="#666"/>' + flag)
    return ''.join(out)


def haiti_powerplant(w, h, k='haiti'):
    """Soldiers in helmets with an armoured vehicle in front of a coastal power plant with chimneys."""
    g = h * .82
    out = [_sky(k, w, h, '#9cc9e6', '#e5f2f9')]
    out.append(f'<rect y="{g - h * .06:.1f}" width="{w}" height="{h * .06:.1f}" fill="#3d7fa6"/>')
    px = w * .45
    out.append(f'<rect x="{px:.1f}" y="{g - h * .38:.1f}" width="{w * .42:.1f}" height="{h * .32:.1f}" fill="#c9c3b6" stroke="#8b8577" stroke-width=".6"/>')
    for i, cx in enumerate((.55, .66, .77)):
        out.append(f'<rect x="{w * cx:.1f}" y="{g - h * .7:.1f}" width="{w * .03:.1f}" height="{h * .32:.1f}" fill="#9d978a"/>'
                   f'<rect x="{w * cx:.1f}" y="{g - h * .7:.1f}" width="{w * .03:.1f}" height="{h * .04:.1f}" fill="{RED}"/>')
    for i in range(3):
        out.append(f'<line x1="{w * (.08 + i * .12):.1f}" y1="{g - h * .55:.1f}" x2="{w * (.08 + i * .12):.1f}" y2="{g - h * .06:.1f}" stroke="#555" stroke-width="1.2"/>')
    out.append(f'<path d="M0,{g - h * .5:.1f} Q{w * .14:.1f},{g - h * .42:.1f} {w * .45:.1f},{g - h * .3:.1f}" stroke="#555" stroke-width=".8" fill="none"/>')
    out.append(f'<rect y="{g:.1f}" width="{w}" height="{h - g:.1f}" fill="#a99a7a"/>')
    vx = w * .06
    out.append(f'<rect x="{vx:.1f}" y="{g - h * .16:.1f}" width="{w * .2:.1f}" height="{h * .12:.1f}" rx="3" fill="#4f5b3a"/>'
               f'<rect x="{vx + w * .07:.1f}" y="{g - h * .23:.1f}" width="{w * .07:.1f}" height="{h * .07:.1f}" fill="#4f5b3a"/>'
               + ''.join(f'<circle cx="{vx + w * (.03 + j * .05):.1f}" cy="{g - h * .03:.1f}" r="{h * .035:.1f}" fill="#222"/>' for j in range(4)))
    for i in range(4):
        sx = w * (.3 + i * .045)
        out.append(f'<circle cx="{sx:.1f}" cy="{g - h * .19:.1f}" r="{h * .035:.1f}" fill="#3e4a2c"/><rect x="{sx - h * .03:.1f}" y="{g - h * .16:.1f}" width="{h * .06:.1f}" height="{h * .14:.1f}" fill="#5d6b43"/>'
                   f'<rect x="{sx + h * .02:.1f}" y="{g - h * .14:.1f}" width="{h * .08:.1f}" height="1.6" fill="#222"/>')
    return ''.join(out)


def _flag_et(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h / 3}" fill="#078930"/><rect x="{x}" y="{y + h / 3}" width="{w}" height="{h / 3}" fill="#fcdd09"/>'
            f'<rect x="{x}" y="{y + 2 * h / 3}" width="{w}" height="{h / 3}" fill="#da121a"/><circle cx="{x + w / 2}" cy="{y + h / 2}" r="{h * .22}" fill="#0f47af"/>')


def climate_record(w, h, k='climate'):
    """Earth glowing hot beside two bars: the old monthly record (Dec 2023, about 1.78C) and November 2026 (2.05C)."""
    out = [_sky(k, w, h, '#2a1030', '#7a2418')]
    out.append(_stars(w, h, int(w * .12), 31, .5))
    cx, cy, R = w * .25, h * .6, min(w * .21, h * .4)
    out.append(f'<defs><radialGradient id="glow-{k}" cx=".5" cy=".5" r=".5"><stop offset=".6" stop-color="#ff7a2f" stop-opacity=".55"/><stop offset="1" stop-color="#ff7a2f" stop-opacity="0"/></radialGradient>'
               f'<radialGradient id="e-{k}" cx=".4" cy=".35" r=".75"><stop offset="0" stop-color="#4f93d2"/><stop offset="1" stop-color="#1b3f73"/></radialGradient>'
               f'<clipPath id="c-{k}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}"/></clipPath></defs>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R * 1.35:.1f}" fill="url(#glow-{k})"/>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="url(#e-{k})"/>')
    # Continents (Europe, Africa and Arabia) seen from above the Atlantic, tinted with heat.
    out.append(f'<g clip-path="url(#c-{k})" fill="#d9a25a">'
               f'<path d="M{cx - R * .15:.1f},{cy - R * .75:.1f} C{cx + R * .2:.1f},{cy - R * .85:.1f} {cx + R * .45:.1f},{cy - R * .6:.1f} {cx + R * .35:.1f},{cy - R * .42:.1f} '
               f'C{cx + R * .2:.1f},{cy - R * .4:.1f} {cx:.1f},{cy - R * .45:.1f} {cx - R * .2:.1f},{cy - R * .5:.1f} Z"/>'
               f'<path d="M{cx - R * .3:.1f},{cy - R * .35:.1f} C{cx:.1f},{cy - R * .42:.1f} {cx + R * .35:.1f},{cy - R * .35:.1f} {cx + R * .42:.1f},{cy - R * .1:.1f} '
               f'C{cx + R * .5:.1f},{cy + R * .1:.1f} {cx + R * .25:.1f},{cy + R * .35:.1f} {cx + R * .12:.1f},{cy + R * .7:.1f} '
               f'C{cx:.1f},{cy + R * .55:.1f} {cx - R * .05:.1f},{cy + R * .2:.1f} {cx - R * .2:.1f},{cy:.1f} C{cx - R * .4:.1f},{cy - R * .08:.1f} {cx - R * .45:.1f},{cy - R * .25:.1f} {cx - R * .3:.1f},{cy - R * .35:.1f} Z"/>'
               f'<path d="M{cx + R * .48:.1f},{cy - R * .3:.1f} C{cx + R * .65:.1f},{cy - R * .32:.1f} {cx + R * .75:.1f},{cy - R * .15:.1f} {cx + R * .6:.1f},{cy:.1f} C{cx + R * .55:.1f},{cy - R * .1:.1f} {cx + R * .45:.1f},{cy - R * .2:.1f} {cx + R * .48:.1f},{cy - R * .3:.1f} Z"/></g>')
    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="none" stroke="#ffb36b" stroke-width="2" opacity=".8"/>')
    # Bars on a shared scale from 0 to 2.3C; the dashed line marks 2C.
    base, top = h * .9, h * .14
    scale = (base - top) / 2.3
    bw = w * .15
    bars = (('Dec 2023', 1.78, '#f0a45a', '1.78°C'), ('Nov 2026', 2.05, '#ff3b30', '2.05°C'))
    for i, (lbl, v, col, txt) in enumerate(bars):
        x = w * .58 + i * w * .22
        out.append(f'<rect x="{x:.1f}" y="{base - v * scale:.1f}" width="{bw:.1f}" height="{v * scale:.1f}" fill="{col}"/>'
                   f'<text x="{x + bw / 2:.1f}" y="{(base - v * scale - 4) if v >= 2 else (base - v * scale + h * .075):.1f}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="{h * .06:.1f}" fill="{"#fff" if v >= 2 else "#3a1606"}">{txt}</text>'
                   f'<text x="{x + bw / 2:.1f}" y="{base + h * .07:.1f}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="{h * .045:.1f}" fill="#ffd9b8">{lbl}</text>')
    ly = base - 2.0 * scale
    out.append(f'<line x1="{w * .55:.1f}" x2="{w * .98:.1f}" y1="{ly:.1f}" y2="{ly:.1f}" stroke="#fff" stroke-width="1.4" stroke-dasharray="4 3"/>'
               f'<text x="{w * .545:.1f}" y="{ly + h * .02:.1f}" text-anchor="end" font-family="Inter" font-weight="800" font-size="{h * .055:.1f}" fill="#fff">2°C</text>')
    out.append(f'<line x1="{w * .55:.1f}" x2="{w * .98:.1f}" y1="{base:.1f}" y2="{base:.1f}" stroke="#ffd9b8" stroke-width="1"/>')
    return ''.join(out)


def assembly_vote(w, h, k='vote', flag=_flag_et):
    """Members of a parliament on tiered benches raising their hands in a vote, the national flag behind them."""
    out = [f'<rect width="{w}" height="{h}" fill="#e9dcc3"/>']
    out.append(f'<rect width="{w}" height="{h * .3:.1f}" fill="#7b4b2a"/>')
    out.append(flag(w * .42, h * .04, w * .16, h * .22))
    r = random.Random(5)
    for row in range(3):
        y = h * (.45 + row * .2)
        out.append(f'<rect x="0" y="{y + h * .08:.1f}" width="{w}" height="{h * .12:.1f}" fill="{["#8a5a36", "#7a4e2e", "#6b4327"][row]}"/>')
        n = 11 - row
        for i in range(n):
            x = w * (i + .5) / n + (row % 2) * w / n / 3
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{h * .045:.1f}" fill="#4a3226"/>'
                       f'<rect x="{x - h * .055:.1f}" y="{y + h * .04:.1f}" width="{h * .11:.1f}" height="{h * .06:.1f}" fill="{r.choice(["#2c3e50", "#ecf0f1", "#34495e"])}"/>')
            if r.random() < .75:
                out.append(f'<line x1="{x + h * .05:.1f}" y1="{y + h * .05:.1f}" x2="{x + h * .07:.1f}" y2="{y - h * .1:.1f}" stroke="#4a3226" stroke-width="{h * .025:.1f}" stroke-linecap="round"/>')
    return ''.join(out)


def climate_card(w, h, k='climatecard', value='2.05°C'):
    """A small-format climate picture: a glowing Earth, a thermometer and one large anomaly figure."""
    out = [_sky(k, w, h, '#3a0f22', '#8a2a14')]
    cx, cy, R = w * .17, h * .62, h * .5
    out.append(f'<defs><radialGradient id="g-{k}" cx=".5" cy=".5" r=".5"><stop offset=".55" stop-color="#ff7a2f" stop-opacity=".6"/><stop offset="1" stop-color="#ff7a2f" stop-opacity="0"/></radialGradient></defs>'
               f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R * 1.4:.1f}" fill="url(#g-{k})"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R:.1f}" fill="#2b5f9e"/>'
               f'<path d="M{cx - R * .3:.1f},{cy - R * .6:.1f} C{cx + R * .3:.1f},{cy - R * .7:.1f} {cx + R * .5:.1f},{cy - R * .1:.1f} {cx + R * .1:.1f},{cy + R * .6:.1f} C{cx - R * .2:.1f},{cy + R * .1:.1f} {cx - R * .6:.1f},{cy - R * .2:.1f} {cx - R * .3:.1f},{cy - R * .6:.1f} Z" fill="#d9a25a"/>')
    out.append(f'<text x="{w * .62:.1f}" y="{h * .66:.1f}" text-anchor="middle" font-family="Inter" font-weight="900" font-size="{h * .42:.1f}" fill="#fff">{value}</text>')
    tx = w * .93
    out.append(f'<rect x="{tx - 4:.1f}" y="{h * .12:.1f}" width="8" height="{h * .6:.1f}" rx="4" fill="#fff"/><rect x="{tx - 2:.1f}" y="{h * .2:.1f}" width="4" height="{h * .55:.1f}" fill="{RED}"/>'
               f'<circle cx="{tx:.1f}" cy="{h * .78:.1f}" r="7" fill="{RED}" stroke="#fff" stroke-width="1.5"/>')
    return ''.join(out)
