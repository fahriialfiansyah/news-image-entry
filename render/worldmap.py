"""World map drawing: TopoJSON land and country outlines projected to SVG paths (Robinson projection).

The TopoJSON files are Natural Earth outlines as packaged by the world-atlas npm module. They are read from the
directory named by the WORLD_ATLAS_DIR environment variable at authoring time and are not shipped with the entry.
"""
import json
import math
import os

# Robinson projection table: latitude every 5 degrees -> (X length factor, Y distance factor).
_ROBINSON = [
    (1.0000, 0.0000), (0.9986, 0.0620), (0.9954, 0.1240), (0.9900, 0.1860), (0.9822, 0.2480),
    (0.9730, 0.3100), (0.9600, 0.3720), (0.9427, 0.4340), (0.9216, 0.4958), (0.8962, 0.5571),
    (0.8679, 0.6176), (0.8350, 0.6769), (0.7986, 0.7346), (0.7597, 0.7903), (0.7186, 0.8435),
    (0.6732, 0.8936), (0.6213, 0.9394), (0.5722, 0.9761), (0.5322, 1.0000),
]


def robinson(lon, lat):
    """Project lon/lat in degrees to Robinson unit coordinates: x in about [-2.67, 2.67], y in [-1.35, 1.35], y up."""
    a = min(abs(lat), 90.0) / 5.0
    i = min(int(a), 17)
    f = a - i
    xf = _ROBINSON[i][0] + (_ROBINSON[i + 1][0] - _ROBINSON[i][0]) * f
    yf = _ROBINSON[i][1] + (_ROBINSON[i + 1][1] - _ROBINSON[i][1]) * f
    x = 0.8487 * xf * math.radians(lon)
    y = 1.3523 * yf * (1 if lat >= 0 else -1)
    return x, y


def _decode_arcs(topo):
    sx, sy = topo['transform']['scale']
    tx, ty = topo['transform']['translate']
    arcs = []
    for arc in topo['arcs']:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    return arcs


def _ring(arcs, idxs):
    pts = []
    for i in idxs:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts.extend(a[1:] if pts else a)
    return pts


def _polygons(topo, geom, arcs):
    if geom['type'] == 'Polygon':
        return [[_ring(arcs, r) for r in geom['arcs']]]
    if geom['type'] == 'MultiPolygon':
        return [[_ring(arcs, r) for r in poly] for poly in geom['arcs']]
    return []


class MapFrame:
    """Fits a lon/lat window into a pixel box and turns outlines and points into SVG coordinates."""

    def __init__(self, width, height, lon0=-170, lon1=190, lat0=-56, lat1=78, central=10):
        self.w, self.h, self.central = width, height, central
        xs, ys = [], []
        for lon in range(lon0, lon1 + 1, 5):
            for lat in (lat0, lat1, 0):
                x, y = robinson(lon - central, lat)
                xs.append(x)
                ys.append(y)
        self.x0, self.x1, self.y0, self.y1 = min(xs), max(xs), min(ys), max(ys)
        self.s = min(width / (self.x1 - self.x0), height / (self.y1 - self.y0))
        self.ox = (width - (self.x1 - self.x0) * self.s) / 2
        self.oy = (height - (self.y1 - self.y0) * self.s) / 2

    def xy(self, lon, lat):
        lon = ((lon - self.central + 180) % 360) - 180
        x, y = robinson(lon, lat)
        return self.ox + (x - self.x0) * self.s, self.oy + (self.y1 - y) * self.s

    def path(self, rings, min_px=0.6):
        out = []
        for ring in rings:
            prev = None
            seg = []
            for lon, lat in ring:
                p = self.xy(lon, lat)
                # A jump of more than half the width is a ring crossing the map's seam: start a new subpath there.
                if prev is not None and abs(p[0] - prev[0]) > self.w / 2:
                    if len(seg) > 2:
                        out.append(seg)
                    seg = []
                if prev is None or seg == [] or abs(p[0] - prev[0]) + abs(p[1] - prev[1]) >= min_px:
                    seg.append(p)
                prev = p
            if len(seg) > 2:
                out.append(seg)
        return ' '.join('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in s) + 'Z' for s in out)


def land_paths(frame, name='land-50m.json'):
    """One SVG path string for every land polygon in the named world-atlas file."""
    topo = json.load(open(os.path.join(os.environ['WORLD_ATLAS_DIR'], name)))
    arcs = _decode_arcs(topo)
    obj = next(iter(topo['objects'].values()))
    rings = []
    for g in obj['geometries']:
        for poly in _polygons(topo, g, arcs):
            rings.extend(poly[:1])
    return frame.path(rings)


def country_paths(frame, names, name='countries-50m.json'):
    """{country name: SVG path} for the named countries, for highlighting them on the map."""
    topo = json.load(open(os.path.join(os.environ['WORLD_ATLAS_DIR'], name)))
    arcs = _decode_arcs(topo)
    out = {}
    for g in topo['objects']['countries']['geometries']:
        n = (g.get('properties') or {}).get('name')
        if n in names:
            rings = [r for poly in _polygons(topo, g, arcs) for r in poly[:1]]
            out[n] = frame.path(rings, min_px=0.4)
    return out


def graticule(frame, step=30):
    """Faint parallels and meridians as one SVG path."""
    parts = []
    for lat in range(-60, 90, step):
        pts = [frame.xy(lon, lat) for lon in range(-180 + frame.central, 181 + frame.central, 5)]
        parts.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts))
    for lon in range(-180, 181, step):
        pts = [frame.xy(lon, lat) for lat in range(-60, 85, 5)]
        parts.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts))
    return ' '.join(parts)
