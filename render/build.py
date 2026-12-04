"""Build the front page: stories JSON -> HTML -> PNG, with an overflow report.

Usage: WORLD_ATLAS_DIR=<dir> FONT_DIR=<dir> python3 render/build.py stories.json out.png [layout] [variant options as k=v]

The page is laid out with CSS in headless Chromium at 1024 x 1024 CSS pixels. A script in the page measures every
element marked data-fit and writes the ones whose content overflows into the DOM, which --dump-dom returns, so text
that is clipped or spills is reported instead of found by eye.
"""
import html
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes  # noqa: E402
import shoot  # noqa: E402
import worldmap  # noqa: E402

E = html.escape


def font_css(font_dir):
    faces = {'Serif': 'SourceSerif4.ttf', 'Inter': 'Inter.ttf', 'Cond': 'RobotoCondensed.ttf', 'Oswald': 'Oswald.ttf'}
    return ''.join(f"@font-face{{font-family:{n};src:url('file://{font_dir}/{f}');font-weight:100 900}}" for n, f in faces.items())


STATUS_COLORS = {'OFFICIAL': '#1f4e8c', 'CONFIRMED': '#1e7a46', 'REPORTED': '#b7791f', 'CLAIM': '#c8102e'}


def status_tag(s):
    return f'<span class="tag" style="background:{STATUS_COLORS[s]}">{s}</span>'


def inline_tag(s):
    return f'<span class="itag" style="background:{STATUS_COLORS[s]}">{s}</span>'


def scene_svg(story, w, h, key):
    fn = getattr(scenes, story['scene'])
    args = story.get('scene_args', {})
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" preserveAspectRatio="none">{fn(w, h, k=key, **args)}</svg>'


def map_svg(data, w, h, pins):
    frame = worldmap.MapFrame(w, h, lon0=-152, lon1=162, lat0=-42, lat1=66, central=8)
    land = worldmap.land_paths(frame, data.get('map_land', 'land-50m.json'))
    grat = worldmap.graticule(frame)
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
           f'<rect width="{w}" height="{h}" fill="#dde8ee"/>',
           f'<path d="{grat}" fill="none" stroke="#c6d5de" stroke-width=".6"/>',
           f'<path d="{land}" fill="#efe8d6" stroke="#a49a83" stroke-width=".45"/>']
    placed = []
    for n, lon, lat in pins:
        x, y = frame.xy(lon, lat)
        dx = dy = 0
        # Nudge a pin that would sit on top of an earlier one so both numbers stay readable.
        for px, py in placed:
            if abs(px - (x + dx)) < 13 and abs(py - (y + dy)) < 13:
                dy += 13 if y + dy < py else -13
        placed.append((x + dx, y + dy))
        if dx or dy:
            out.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + dx:.1f}" y2="{y + dy:.1f}" stroke="#7a1020" stroke-width="1"/>'
                       f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2" fill="#7a1020"/>')
        out.append(f'<circle cx="{x + dx:.1f}" cy="{y + dy:.1f}" r="7.2" fill="#c8102e" stroke="#fff" stroke-width="1.3"/>'
                   f'<text x="{x + dx:.1f}" y="{y + dy + 3.4:.1f}" text-anchor="middle" font-family="Inter" font-weight="800" font-size="9" fill="#fff">{n}</text>')
    out.append('</svg>')
    return ''.join(out)


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1024px;height:1024px;overflow:hidden;background:var(--paper)}
body{font-family:Inter;color:var(--ink);-webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
:root{--paper:#f6f1e6;--ink:#1c2433;--red:#c8102e;--navy:#1c2b45;--muted:#5d6470;--rule:#cfc6b4;--card:#fffdf8}
.top{height:20px;background:var(--navy);color:#fff;display:flex;justify-content:space-between;align-items:center;padding:0 12px;
 font:700 10px Inter;letter-spacing:.06em}
.top .r{color:#f3d27a}
.mast{text-align:center;padding:2px 12px 0}
.date{font:700 var(--date-size,56px)/1.06 Serif;letter-spacing:-.01em;color:var(--ink)}
.deck{font:italic 600 15px/1.25 Serif;color:var(--red);margin-top:1px}
.tl{display:flex;align-items:center;gap:0;margin:5px 12px 0;height:22px;border-top:2px solid var(--ink);border-bottom:1px solid var(--ink);
 font:600 10.5px Inter;white-space:nowrap;overflow:hidden}
.tl .lbl{background:var(--ink);color:#fff;font:800 9.5px Inter;letter-spacing:.05em;padding:0 7px;height:100%;display:flex;align-items:center}
.tl .ev{padding:0 8px;border-right:1px solid var(--rule)}
.tl .ev b{color:var(--red);font-weight:800;margin-right:4px}
.hero{display:flex;gap:8px;margin:7px 12px 0;height:var(--hero-h,206px)}
.lead{flex:1;display:flex;background:var(--card);border:1px solid var(--rule)}
.lead .pic{position:relative;flex:none}
.lead .txt{padding:5px 10px 4px;display:flex;flex-direction:column;min-width:0;flex:1}
.kick{font:800 9.5px Inter;letter-spacing:.06em;color:var(--red);text-transform:uppercase;white-space:nowrap;overflow:hidden}
.lead h1{font:700 23.5px/1.06 Serif;margin:2px 0 3px;letter-spacing:-.005em}
.lead .dek{font:500 11.6px/1.28 Inter}
.lead .dek em{font-style:normal;font-weight:800;color:var(--red)}
.lead .why{font:400 11px/1.3 Inter;color:#333;margin-top:4px}
.lead .why b{color:var(--red);font-weight:800;font-size:9.5px;letter-spacing:.05em}
.src{font:400 9.5px Inter;color:var(--muted);margin-top:auto;white-space:nowrap;overflow:hidden}
.src b{color:var(--ink);font-weight:700}
.figs{display:flex;gap:10px;margin:3px 0 2px}
.fig{border-left:3px solid var(--red);padding-left:5px}
.fig .v{font:800 20px/1 Inter;color:var(--ink)}
.fig .w{font:500 9.5px/1.15 Inter;color:var(--muted)}
.mapbox{width:var(--map-w,330px);flex:none;background:var(--card);border:1px solid var(--rule);padding:4px 6px 4px;display:flex;flex-direction:column}
.mapbox .hd{display:flex;justify-content:space-between;font:800 9.5px Inter;letter-spacing:.06em;color:var(--red)}
.mapbox .hd span{color:var(--muted);font-weight:600;letter-spacing:0}
.mapkey{font:500 9px/1.3 Inter;color:var(--ink);columns:3;column-gap:6px;margin-top:2px}
.mapkey b{color:var(--red);font-weight:800}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:7px;margin:7px 12px 0}
.card{background:var(--card);border:1px solid var(--rule);height:var(--card-h,148px);display:flex;flex-direction:column;overflow:hidden}
.card .pic{position:relative;height:var(--pic-h,72px);flex:none}
.card .pic svg,.lead .pic svg,.mapbox svg{display:block}
.num{position:absolute;left:5px;top:5px;width:19px;height:19px;border-radius:50%;background:var(--ink);color:#fff;
 font:800 10.5px/19px Inter;text-align:center;border:1.5px solid #fff}
.lead .num{width:24px;height:24px;font-size:13px;line-height:21px}
.fact{position:absolute;right:0;top:0;background:var(--ink);color:#fff;font:800 9.5px/1 Inter;padding:4px 6px;letter-spacing:.03em}
.tag{position:absolute;left:27px;top:7px;color:#fff;font:800 8px/1 Inter;padding:3px 4px;letter-spacing:.05em;border-radius:2px}
.lead .tag{left:32px;top:9px}
.card .body{padding:2px 7px 2px;display:flex;flex-direction:column;flex:1;min-height:0;overflow:hidden}
.card .body>*,.lead .txt>*,.mapbox>*{flex-shrink:0}
.card h2{font:750 13.6px/1.13 Inter;letter-spacing:-.01em;margin:2px 0 2px}
.card .d{font:500 10.6px/1.22 Inter;color:#2d333d}
.card .d em{font-style:normal;color:var(--red);font-weight:700}
.krow{display:flex;justify-content:space-between;align-items:center;gap:4px;margin-top:1px}
.itag{color:#fff;font:800 7.6px/1 Inter;padding:2.5px 4px;letter-spacing:.05em;border-radius:2px;flex:none}
.cap{position:absolute;left:0;right:0;bottom:0;height:11px;background:#232a36;color:#e9e6de;font:600 8.2px/1 Inter;padding:2px 6px;white-space:nowrap;overflow:hidden}
.lower{display:flex;gap:8px;margin:7px 12px 0}
.hero .card.big{width:var(--map-w,330px);height:var(--hero-h);flex:none}
.card.big h2{font-size:19px;line-height:1.1}
.card.big .d{font-size:12px}
.also{flex:1}
.also .hd{display:flex;justify-content:space-between;align-items:baseline;border-top:2px solid var(--ink);padding-top:2px;
 font:800 10.5px Inter;letter-spacing:.05em}
.also .hd span{font:600 9.5px Inter;color:var(--muted);letter-spacing:0;white-space:nowrap}
.cols{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:12px;margin-top:2px}
.it{display:flex;gap:4px;align-items:baseline;font:500 10.4px/var(--also-lh,15.2px) Inter;white-space:nowrap;overflow:hidden;
 border-bottom:1px dotted var(--rule)}
.it .n{font:800 9.5px Inter;color:var(--red);width:15px;flex:none;text-align:right}
.it .p{font-weight:800;flex:none}
.it .t{overflow:hidden;text-overflow:clip;flex:1;min-width:0;font:500 11.2px Cond}
.it .p{font:700 11.2px Cond}
.it .s{font:italic 400 9.6px Cond;color:var(--muted);flex:none;padding-right:1px}
.it .ct{background:var(--red);color:#fff;font:800 7.5px/1 Inter;padding:2px 3px;border-radius:2px;flex:none;align-self:center}
.dc{margin:6px 12px 0;border:1.5px solid var(--red);background:#fdf3f1;padding:3px 7px;font:500 9.6px/1.3 Inter;display:flex;gap:7px}
.dc b.l{background:var(--red);color:#fff;font:800 9px Inter;letter-spacing:.05em;padding:3px 5px;align-self:center;white-space:nowrap}
.foot{margin:4px 12px 0;display:flex;justify-content:space-between;align-items:center;font:500 9px Inter;color:var(--muted)}
.foot .k{display:flex;gap:9px;align-items:center}
.foot .k span{display:flex;gap:3px;align-items:center}
.foot .k i{font-style:normal;color:#fff;font:800 7.5px/1 Inter;padding:2px 3px;border-radius:2px}
"""

MEASURE = """
<script>
window.addEventListener('load', () => {
  const bad = [];
  document.querySelectorAll('[data-fit]').forEach(el => {
    if (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1)
      bad.push(el.getAttribute('data-fit') + ' ' + el.scrollWidth + 'x' + el.scrollHeight + ' in ' + el.clientWidth + 'x' + el.clientHeight);
  });
  const last = [...document.querySelectorAll('.block')].map(e => e.getBoundingClientRect().bottom);
  const r = document.createElement('pre'); r.id = 'fit-report';
  r.textContent = JSON.stringify({overflow: bad, bottom: Math.max(...last)});
  r.style.display = 'none'; document.body.appendChild(r);
});
</script>
"""


def card_html(s, n, w, pic_h, cls='card'):
    fact = f'<div class="fact">{E(s["fact"])}</div>' if s.get('fact') else ''
    return (f'<div class="{cls}"><div class="pic" style="height:{pic_h}px">{scene_svg(s, w, pic_h - 11, f"c{n}")}'
            f'<div class="num">{n}</div>{fact}<div class="cap" data-fit="cap{n}">{E(s["sources"])}</div></div>'
            f'<div class="body" data-fit="card{n}"><div class="krow"><div class="kick">{E(s["kicker"])}</div>{inline_tag(s["status"])}</div>'
            f'<h2>{E(s["headline"])}</h2>'
            f'<div class="d">{s["detail_html"]}</div></div></div>')


def page(data, opts):
    o = dict(data.get('opts', {}))
    o.update(opts)
    card_h = int(o.get('card_h', 148))
    pic_h = int(o.get('pic_h', 72))
    hero_h = int(o.get('hero_h', 206))
    map_w = int(o.get('map_w', 330))
    lead_pic_w = int(o.get('lead_pic_w', 292))
    card_w = (1024 - 24 - 3 * 7) // 4
    lead = data['lead']
    cards = data['cards']
    briefs = data['briefs']
    n_total = 1 + len(cards) + len(briefs)
    regions = data['regions']
    # The field count is shown only when the stories file asks for it with show_fields.
    fields_part = f" · {data['fields']} FIELDS" if data.get('show_fields') else ''
    located = [lead] + cards
    pins = [(i + 1, s['lon'], s['lat']) for i, s in enumerate(located) if s.get('lon') is not None]
    css_vars = (f':root{{--card-h:{card_h}px;--pic-h:{pic_h}px;--hero-h:{hero_h}px;--map-w:{map_w}px;'
                f'--date-size:{o.get("date_size", 56)}px;--also-lh:{o.get("also_lh", 15.2)}px}}')
    top = (f'<div class="top block"><span>{E(data["kicker_left"])}</span>'
           f'<span class="r">{n_total} STORIES · {regions} REGIONS{fields_part} · EVERY ONE FROM THURSDAY 3 DEC 2026 · TIMES UTC</span></div>')
    mast = f'<div class="mast block"><div class="date">{E(data["date_line"])}</div><div class="deck">{E(data["deck"])}</div></div>'
    tl = ('<div class="tl block" data-fit="timeline"><div class="lbl">THURSDAY IN UTC</div>' + ''.join(
        f'<div class="ev"><b>{E(t)}</b>{E(x)}</div>' for t, x in data['timeline']) + '</div>') if data.get('timeline') else ''
    figs = ''.join(f'<div class="fig"><div class="v">{E(v)}</div><div class="w">{w}</div></div>' for v, w in lead['figures'])
    lead_fact = f'<div class="fact">{E(lead["fact"])}</div>' if lead.get('fact') else ''
    lead_html = (f'<div class="lead" data-fit="lead"><div class="pic">{scene_svg(lead, lead_pic_w, hero_h - 2, "lead")}'
                 f'<div class="num">1</div>{status_tag(lead["status"])}{lead_fact}</div>'
                 f'<div class="txt"><div class="kick">{E(lead["kicker"])}</div><h1>{E(lead["headline"])}</h1>'
                 f'<div class="dek">{lead["detail_html"]}</div><div class="figs">{figs}</div>'
                 f'<div class="why"><b>WHY IT MATTERS</b> {E(lead["why"])}</div>'
                 f'<div class="src"><b>{E(lead["when"])}</b> · {E(lead["sources"])}</div></div></div>')
    map_h = int(o.get('map_h', 150))
    key = ''.join(f'<div><b>{i}</b> {E(s["map_label"])}</div>'
                  for i, s in enumerate(located, 1))
    mapbox = (f'<div class="mapbox" data-fit="map"><div class="hd">WHERE IT HAPPENED<span>pins = story numbers</span></div>'
              f'{map_svg(data, map_w - 14, map_h, pins)}<div class="mapkey">{key}</div></div>')
    # map_low: the hero pairs the lead with story 2 as a large card, and the map sits beside the briefs below.
    map_low = bool(int(o.get('map_low', 0)))
    if map_low:
        big = card_html(cards[0], 2, map_w, int(o.get('big_pic_h', 120)), cls='card big')
        hero = f'<div class="hero block">{lead_html}{big}</div>'
        grid = '<div class="grid block">' + ''.join(card_html(c, i + 3, card_w, pic_h) for i, c in enumerate(cards[1:])) + '</div>'
    else:
        hero = f'<div class="hero block">{lead_html}{mapbox}</div>'
        grid = '<div class="grid block">' + ''.join(card_html(c, i + 2, card_w, pic_h) for i, c in enumerate(cards)) + '</div>'
    first_brief = 2 + len(cards)
    items = []
    for i, b in enumerate(briefs):
        claim = '<span class="ct">CLAIM</span>' if b.get('status') == 'CLAIM' else ''
        items.append(f'<div class="it" data-fit="brief{first_brief + i}"><span class="n">{first_brief + i}</span><span class="p">{E(b["place"])}:</span>'
                     f'<span class="t" data-fit="brief{first_brief + i}-text">{E(b["text"])}</span>{claim}<span class="s">{E(b["source"])}</span></div>')
    n_cols = int(o.get('brief_cols', 3))
    per_col = -(-len(items) // n_cols)
    cols = ''.join('<div>' + ''.join(items[c * per_col:(c + 1) * per_col]) + '</div>' for c in range(n_cols))
    low_map = mapbox if map_low else ''
    also = (f'<div class="lower block">{low_map}<div class="also"><div class="hd">ALSO ON THURSDAY 3 DECEMBER'
            f'<span>{E(data.get("also_note", f"{len(briefs)} more dated stories, each with its outlet"))}</span></div>'
            f'<div class="cols" style="grid-template-columns:repeat({n_cols},minmax(0,1fr))">{cols}</div></div></div>')
    dc = (f'<div class="dc block" data-fit="datecheck"><b class="l">DATE CHECK</b><div>{data["date_check_html"]}</div></div>')
    legend = ''.join(f'<span><i style="background:{STATUS_COLORS[s]}">{s}</i>{E(t)}</span>' for s, t in (
        ('OFFICIAL', "an authority's own word or data"), ('CONFIRMED', 'two or more outlets'),
        ('REPORTED', 'one outlet or monitor'), ('CLAIM', "one side's word, unverified")))
    foot = f'<div class="foot block"><div class="k">{legend}</div><div>{E(data["footer_right"])}</div></div>'
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{font_css(os.environ["FONT_DIR"])}{CSS}{css_vars}'
            f'{data.get("extra_css", "")}</style></head><body>{top}{mast}{tl}{hero}{grid}{also}{dc}{foot}{MEASURE}</body></html>')


def fit_report(html_path):
    cmd = [shoot.chromium(), '--headless', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files',
           '--window-size=1024,1024', '--virtual-time-budget=4000', '--dump-dom', 'file://' + os.path.abspath(html_path)]
    dom = subprocess.run(cmd, capture_output=True, text=True, timeout=120).stdout
    m = re.search(r'<pre id="fit-report"[^>]*>(.*?)</pre>', dom, re.S)
    return json.loads(html.unescape(m.group(1))) if m else {'error': 'no report'}


def build(stories_path, png_path, opts=None):
    data = json.load(open(stories_path))
    html_path = os.path.splitext(png_path)[0] + '.html'
    with open(html_path, 'w') as f:
        f.write(page(data, opts or {}))
    shoot.shoot(html_path, png_path)
    # Re-encode as an optimised RGB PNG: the screenshot's alpha channel is always opaque and only adds bytes.
    from PIL import Image
    Image.open(png_path).convert('RGB').save(png_path, optimize=True)
    return fit_report(html_path)


if __name__ == '__main__':
    args = sys.argv[1:]
    opts = dict(a.split('=', 1) for a in args[2:])
    print(json.dumps(build(args[0], args[1], opts)))
