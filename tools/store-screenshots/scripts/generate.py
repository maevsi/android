"""Lays out the Vibetype store screenshots as HTML pages, which export.mjs renders to PNG.

Every panel: a centred two-tone headline over one device, at the same height on every panel of a store. On phones, one
card of the screen is lifted out of it, enlarged, in its own place. The first panel has the logo, the claim, and the
discover feed with three events lifted out (phones). Tablets show plain screens, except for a pointer dragging a
poster photo on the last, dark panel.

Usage: generate.py --captures DIR --elements elements.json --out DIR [--hero-rows 0,2,3]
Writes DIR/export-3x.html, DIR/export-4x.html and DIR/dirs.json.
"""
import argparse, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')
_args = argparse.ArgumentParser(description=__doc__.split('\n')[0])
_args.add_argument('--captures', required=True, help='capture.mjs output: <lang>/<phone|tablet>[-dark]/NN-name.png')
_args.add_argument('--elements', required=True, help='detect.py output')
_args.add_argument('--out', required=True, help='directory for the export pages')
_args.add_argument('--hero-rows', default='0,2,3', help='rows of the discover feed lifted out on the first phone panel')
ARGS = _args.parse_args()
SHOTS = os.path.abspath(ARGS.captures)
OUT_EXPORT = os.path.abspath(ARGS.out)
os.makedirs(OUT_EXPORT, exist_ok=True)

SCREENS = ['01-dashboard', '02-discover', '07-community-event', '04-create-event', '03-event', '08-poster-hunt']
DASH_DROP = 10  # points the dashboard card sits below its own spot on phones
DETAILS_DROP = 10 + 13 * 393 / 268  # and the Details card below its own (13px more set by hand on the iPhone board)
CALLOUT = ['dash', 'third', 'details', 'desc', 'event', 'poster']  # one lifted card per panel
# 'mouse pointer' (macOS arrow) in a 20 x 28 box, tip at 1,1
CURSOR = ('M1.5 1.5v21.2l5-4.9 3.4 8 3.3-1.4-3.4-7.8h7z')
DEVICE = {'phone': (393, 852, 54), 'tablet': (1032, 1376, 24)}  # capture size in pt, status bar added above it
NAMES = ['01-browse', '02-dashboard', '03-discover', '04-event-details', '05-create-event', '06-your-event', '07-poster-hunt']
DARK_PANELS = {7}  # always dark, on light boards too: shows the app's dark mode inside the one store set

COPY = {  # every headline two lines on the narrowest board (iPhone), in both languages
    'en': [('Browse the vibe.', 'Find your type.'),
           ('Your next event', 'and top picks for you'),
           ('What’s on nearby', 'all in one feed'),
           ('Every detail at a glance', 'when, where and what'),
           ('Host your own event', 'ready in minutes'),
           ('Invite your guests', 'and check them in'),
           ('Spotted a poster?', 'Snap it and earn points')],
    'de': [('Browse the vibe.', 'Find your type.'),
           ('Dein nächstes Event', 'und Top-Tipps für dich'),
           ('Events in deiner Nähe', 'alles in einem Feed'),
           ('Alles auf einen Blick', 'wann, wo und was'),
           ('Dein eigenes Event', 'in wenigen Minuten'),
           ('Lade deine Gäste ein', 'und checke sie ein'),
           ('Plakat entdeckt?', 'Knipsen und punkten')],
}
ALT = {
    'en': ['The Vibetype app with upcoming events nearby', 'Dashboard with your next event and a top pick', 'Discover feed of upcoming events',
           'An event page with date, place and details', 'The create-event form', 'Your own event with guests and check-in',
           'Poster hunting in dark mode: send an event from a photo'],
    'de': ['Die Vibetype-App mit kommenden Veranstaltungen in der Nähe', 'Dashboard mit deiner nächsten Veranstaltung und einem Top-Tipp',
           'Entdecken-Feed mit kommenden Veranstaltungen', 'Eine Veranstaltungsseite mit Datum, Ort und Details',
           'Das Formular zum Erstellen einer Veranstaltung', 'Deine eigene Veranstaltung mit Gästen und Check-in',
           'Plakatjagd im dunklen Modus: ein Event per Foto einsenden'],
}
THEMES = {
    'light': dict(bg='#F3F4F2', ink='#000000', sub='#8A8F8B', accent='#3E8337', frame='#1C1D1F', edge='#4B4D52', screen='#FFFFFF',
                  sheet='#FFFFFF', sheetInk='#000000', sheetSub='#4A4F4B', rule='#DBDCDB', lockup='lockup',
                  shadow='0 34px 60px -24px rgba(0,0,0,0.38), 0 8px 18px -8px rgba(0,0,0,0.18)',
                  card='0 22px 44px -14px rgba(0,0,0,0.32), 0 3px 8px rgba(0,0,0,0.08)', cardEdge='rgba(0,0,0,0.06)'),
    'dark': dict(bg='#1A1C1B', ink='#FFFFFF', sub='#8E938F', accent='#70E884', metal=True, frame='#2A2B2E', edge='#5E6066', screen='#121312',
                 sheet='#0E0F0E', sheetInk='#FFFFFF', sheetSub='#A5AAA6', rule='#2E302F', lockup='lockupWhite',
                 shadow='0 34px 60px -20px rgba(0,0,0,0.75)',
                 card='0 22px 44px -10px rgba(0,0,0,0.8), 0 3px 8px rgba(0,0,0,0.4)', cardEdge='rgba(255,255,255,0.10)'),
}

METAL = 'linear-gradient(135deg, #B9BCC0 0%, #7D8187 18%, #A6A9AE 34%, #686C72 52%, #979BA0 70%, #6F7379 86%, #ADB0B4 100%)'

STORES = {
    # W×H panel in CSS px (exported at `scale`); top: headline top; dev: device top; PW: device width
    'ios': dict(heroLines=3, W=402, H=874, side=26, top=64, size=30, heroSize=58, heroLogo=170, dev='phone', devTop=208, PW=290,
                bezel=11, radius=52, kind='iphone', cardW=360, scale=3, dir='app-store-iphone',
                label='App Store · iPhone', px='1206 × 2622'),
    'play': dict(heroLines=3, W=360, H=640, side=22, top=40, size=24, heroSize=46, heroLogo=140, dev='phone', devTop=158, PW=224,
                 bezel=8, radius=34, kind='android', cardW=322, scale=3, dir='google-play-phone',
                 label='Google Play · Phone', px='1080 × 1920'),
    'ipad': dict(heroLines=2, heroCards=2, W=516, H=688, side=34, top=50, size=31, heroSize=54, heroLogo=190, dev='tablet', devTop=184, PW=430,
                 bezel=14, radius=24, kind='ipad', cardW=476, scale=4, dir='app-store-ipad',
                 label='App Store · iPad 13″', px='2064 × 2752'),
    'playtab': dict(heroLines=3, W=360, H=640, side=22, top=40, size=24, heroSize=46, heroLogo=140, dev='tablet', devTop=158,
                    PW=326, bezel=10, radius=22, kind='androidtab', cardW=340, scale=4, dir='google-play-tablet',
                    label='Google Play · Tablet', px='1440 × 2560'),
}

_a = lambda *p: os.path.abspath(os.path.join(ASSETS, *p))
LOCAL = {
    'lockup': _a('logo', 'vibetype-lockup.svg'),
    'lockupWhite': _a('logo', 'vibetype-lockup-white.svg'),
    'r600': _a('fonts', 'raleway-latin-600-normal.woff2'),
    'r800': _a('fonts', 'raleway-latin-800-normal.woff2'),
    'r900': _a('fonts', 'raleway-latin-900-normal.woff2'),
    'mono': _a('fonts', 'dm-mono-latin-500-normal.woff2'),
    'inter600': _a('fonts', 'inter-latin-600-normal.woff2'),
    'roboto500': _a('fonts', 'roboto-latin-500-normal.woff2'),
}
for dev in ('phone', 'tablet'):
    for theme in ('light', 'dark'):
        for lang in ('en', 'de'):
            for i in range(1, len(SCREENS) + 1):
                suffix = '-dark' if theme == 'dark' else ''
                LOCAL[f'{dev}{suffix}-{lang}-{i}'] = f'{SHOTS}/{lang}/{dev}{suffix}/{SCREENS[i - 1]}.png'


def r(x):
    return round(x, 2)


def key(dev, theme, lang, i):
    return f'{dev}{"-dark" if theme == "dark" else ""}-{lang}-{i}'


# ---------- status bars ----------
# Laid out in device points (k = px per point), after Apple's iOS / iPadOS status bar and Android's (Pixel).

BAR_PT = {'iphone': 54, 'android': 40, 'ipad': 24, 'androidtab': 32}
DATE = {'en': ('9:41 AM', 'Sat Dec 5'), 'de': ('9:41', 'Sa. 5. Dez.')}


def svg(w, h, k, body, color, extra=''):
    return (f'<svg width="{r(w * k)}" height="{r(h * k)}" viewBox="0 0 {w} {h}" aria-hidden="true" '
            f'style="display: block; flex: none{extra}"><g fill="{color}">{body}</g></svg>')


def ios_cellular(k, color):
    bars = ''.join(f'<rect x="{x}" y="{12.2 - hh}" width="3.2" height="{hh}" rx="1"/>'
                   for x, hh in [(0, 4.4), (5.1, 6.8), (10.2, 9.4), (15.3, 12.2)])
    return svg(18.5, 12.2, k, bars, color)


def ios_wifi(w, k, color):
    """Three arcs and a wedge, as in the iOS Wi-Fi glyph; w points wide."""
    import math
    R = w / 2 / math.sin(math.radians(45))
    h = R
    cx, cy = w / 2, h
    def ring(r1, r2):
        a = math.radians(45)
        p = lambda rr, s: (cx + s * rr * math.sin(a), cy - rr * math.cos(a))
        (x1, y1), (x2, y2), (x3, y3), (x4, y4) = p(r1, -1), p(r1, 1), p(r2, 1), p(r2, -1)
        if r2 <= 0.01:
            return f'<path d="M{x1:.2f} {y1:.2f}A{r1:.2f} {r1:.2f} 0 0 1 {x2:.2f} {y2:.2f}L{cx:.2f} {cy:.2f}Z"/>'
        return (f'<path d="M{x1:.2f} {y1:.2f}A{r1:.2f} {r1:.2f} 0 0 1 {x2:.2f} {y2:.2f}L{x3:.2f} {y3:.2f}'
                f'A{r2:.2f} {r2:.2f} 0 0 0 {x4:.2f} {y4:.2f}Z"/>')
    body = ring(R, R * 0.74) + ring(R * 0.64, R * 0.39) + ring(R * 0.30, 0)
    return svg(round(w, 2), round(h, 2), k, body, color)


def ios_battery(k, color, w=27.3, h=13):
    body_w = w - 2.3
    body = (f'<rect x="0.5" y="0.5" width="{body_w - 1}" height="{h - 1}" rx="{h * 0.3}" fill="none" stroke="{color}" '
            f'stroke-opacity="0.35"/>'
            f'<rect x="2" y="2" width="{body_w - 4}" height="{h - 4}" rx="{h * 0.17}"/>'
            f'<path d="M{body_w + 0.8} {h / 2 - 2.1}v4.2c.85-.3 1.5-1.1 1.5-2.1s-.65-1.8-1.5-2.1z" opacity="0.4"/>')
    return svg(w, h, k, body, color)


def android_icons(k, color):
    wifi = svg(16, 12, k, '<path d="M8 12 0 3.6C2.1 1.4 4.9 0 8 0s5.9 1.4 8 3.6Z"/>', color)
    cell = svg(12, 12, k, '<path d="M12 0v12H0Z"/>', color, '; margin-left: ' + f'{r(4 * k)}px')
    batt = svg(7.5, 13, k, '<rect x="0" y="1.4" width="7.5" height="11.6" rx="1.6"/><rect x="2.3" y="0" width="2.9" height="2" rx="0.6"/>',
               color, '; margin-left: ' + f'{r(5 * k)}px')
    return wifi + cell + batt


def status_bar(c, t, inner, lang):
    color = '#000000' if t['screen'] == '#FFFFFF' else '#FFFFFF'
    kind = c['kind']
    w = DEVICE[c['dev']][0]
    k = inner / w
    H = BAR_PT[kind] * k
    box = (f'position: relative; height: {r(H)}px; flex: none; box-sizing: border-box; color: {color}; '
           f'font-variant-numeric: tabular-nums')
    if kind == 'iphone':
        # Dynamic Island 126 x 37.3 pt, 11 pt from the top; time and icons centred on it
        island = (f'<div style="position: absolute; left: 50%; top: {r(11 * k)}px; width: {r(126 * k)}px; height: {r(37.33 * k)}px; '
                  f'transform: translateX(-50%); border-radius: 999px; background: #000000"></div>')
        row = f'position: absolute; top: {r(11 * k)}px; height: {r(37.33 * k)}px; display: flex; align-items: center'
        time = (f'<div style="{row}; left: 0; width: {r(133.5 * k)}px; justify-content: center; padding-left: {r(8 * k)}px; '
                f'box-sizing: border-box; font-family: Inter, sans-serif; font-weight: 600; font-size: {r(17 * k)}px; '
                f'letter-spacing: -0.02em">9:41</div>')
        icons = (f'<div style="{row}; right: 0; width: {r(133.5 * k)}px; justify-content: center; gap: {r(5.5 * k)}px; '
                 f'padding-right: {r(6 * k)}px; box-sizing: border-box">'
                 f'{ios_cellular(k, color)}{ios_wifi(17.1, k, color)}{ios_battery(k, color)}</div>')
        return f'<div style="{box}">{time}{island}{icons}</div>'
    if kind == 'android':
        hole = (f'<div style="position: absolute; left: 50%; top: {r(20 * k)}px; width: {r(12.5 * k)}px; height: {r(12.5 * k)}px; '
                f'transform: translate(-50%, -50%); border-radius: 999px; background: #000000; '
                f'box-shadow: 0 0 0 {r(1.5 * k)}px rgba(40,40,46,0.9)"></div>')
        row = f'position: absolute; top: {r(8 * k)}px; height: {r(24 * k)}px; display: flex; align-items: center'
        time = (f'<div style="{row}; left: {r(32 * k)}px; font-family: Roboto, sans-serif; font-weight: 500; '
                f'font-size: {r(14 * k)}px; letter-spacing: 0.01em">9:41</div>')
        icons = f'<div style="{row}; right: {r(32 * k)}px">{android_icons(k, color)}</div>'
        return f'<div style="{box}">{time}{hole}{icons}</div>'
    if kind == 'ipad':
        tm, date = DATE[lang]
        row = f'position: absolute; top: 0; height: {r(H)}px; display: flex; align-items: center'
        left = (f'<div style="{row}; left: {r(20 * k)}px; gap: {r(6 * k)}px; font-family: Inter, sans-serif; font-weight: 600; '
                f'font-size: {r(12 * k)}px; letter-spacing: -0.01em"><span>{tm}</span><span>{date}</span></div>')
        right = (f'<div style="{row}; right: {r(20 * k)}px; gap: {r(5 * k)}px; font-family: Inter, sans-serif; font-weight: 600; '
                 f'font-size: {r(12 * k)}px">{ios_wifi(15.4, k, color)}<span>100%</span>{ios_battery(k, color, 25, 12)}</div>')
        return f'<div style="{box}">{left}{right}</div>'
    # Android tablet
    row = f'position: absolute; top: 0; height: {r(H)}px; display: flex; align-items: center'
    time = (f'<div style="{row}; left: {r(32 * k)}px; font-family: Roboto, sans-serif; font-weight: 500; '
            f'font-size: {r(14 * k)}px">9:41</div>')
    icons = f'<div style="{row}; right: {r(32 * k)}px">{android_icons(k, color)}</div>'
    return f'<div style="{box}">{time}{icons}</div>'


# ---------- device and cards ----------

TAB_PT = 64.33  # height of the app's bottom tab bar in the phone captures
TAB_SCREENS = ('01-dashboard', '02-discover')
# home area under the app: iOS home indicator / Android gesture handle, in points
HOME = {'iphone': (34, 134, 5, 8), 'android': (24, 108, 4, 10), 'ipad': (20, 315, 5, 8), 'androidtab': (24, 120, 4, 10)}
_bottom = {}


def bottom_colour(path):
    """The capture's last row colour, which is the tab bar's background on screens that have one."""
    if path not in _bottom:
        from collections import Counter
        from PIL import Image
        a = Image.open(path).convert('RGB')
        row = [a.getpixel((x, a.height - 2)) for x in range(0, a.width, 3)]
        _bottom[path] = '#%02X%02X%02X' % Counter(row).most_common(1)[0][0]
    return _bottom[path]


def screen_content(c, t, img, alt, local, k):
    """The capture below the status bar, at the real screen height: the status bar and home area take their room from
    the capture (as on a device), so the tab bar sits above the home indicator instead of running into the bottom edge."""
    w, h, _ = DEVICE[c['dev']]
    kind = c['kind']
    bar = BAR_PT[kind]
    safe, pw, ph, pb = HOME[kind]
    dark = t['screen'] != '#FFFFFF'
    ios = kind in ('iphone', 'ipad')
    pill_colour = ('#FFFFFF' if dark else '#000000') if ios else ('rgba(255,255,255,0.85)' if dark else 'rgba(0,0,0,0.75)')
    pill = (f'<div style="position: absolute; left: 50%; bottom: {r(pb * k)}px; width: {r(pw * k)}px; height: {r(ph * k)}px; '
            f'transform: translateX(-50%); border-radius: 999px; background: {pill_colour}"></div>')
    image = f'<img src="{img}" alt="{alt}" style="display: block; width: 100%; height: auto"'
    tab = c['dev'] == 'phone' and any(local.endswith(f'/{n}.png') for n in TAB_SCREENS)
    if not tab:
        # no tab bar: the content runs under the indicator, which floats over it
        return (f'<div style="position: relative; height: {r((h - bar) * k)}px; flex: none; overflow: hidden">'
                f'{image}>{pill}</div>')
    body = h - bar - safe - TAB_PT
    return (f'<div style="height: {r(body * k)}px; flex: none; overflow: hidden">{image}></div>'
            f'<div style="height: {r(TAB_PT * k)}px; flex: none; overflow: hidden">'
            f'{image[:-1]}; margin-top: {r(-(h - TAB_PT) * k)}px" aria-hidden="true"></div>'
            f'<div style="position: relative; height: {r(safe * k)}px; flex: none; background: {bottom_colour(local)}">{pill}</div>')


def device(c, t, img, alt, lang, local):
    w, h, _ = DEVICE[c['dev']]
    bar = BAR_PT[c['kind']]
    inner = c['PW'] - 2 * c['bezel']
    bar_h = inner * bar / w
    content = inner * (h - bar) / w  # the status bar takes its room from the screen, as on a device
    dev_h = bar_h + content + 2 * c['bezel']
    left = (c['W'] - c['PW']) / 2
    buttons = ''
    metal = t.get('metal')
    button_bg = 'linear-gradient(90deg, #62666C, #A3A6AB 50%, #6A6E74)' if metal else t['edge']
    if c['kind'] == 'iphone':
        bw = 3
        for side, top, hgt in [('left', 0.17, 0.045), ('left', 0.25, 0.085), ('left', 0.35, 0.085), ('right', 0.28, 0.13)]:
            pos = f'left: {-bw + 0.5}px' if side == 'left' else f'right: {-bw + 0.5}px'
            buttons += (f'<div style="position: absolute; {pos}; top: {r(dev_h * top)}px; width: {bw}px; height: {r(dev_h * hgt)}px; '
                        f'border-radius: 2px; background: {button_bg}"></div>')
    elif c['kind'] == 'android':
        bw = 2.5
        for top, hgt in [(0.2, 0.12), (0.36, 0.07)]:
            buttons += (f'<div style="position: absolute; right: {-bw + 0.5}px; top: {r(dev_h * top)}px; width: {bw}px; '
                        f'height: {r(dev_h * hgt)}px; border-radius: 2px; background: {button_bg}"></div>')
    rim = max(2.5, c['bezel'] * 0.3)
    # display corner radius in points where given (tablets' screens are squarer than their cases)
    screen_r = r(c['screenR'] * inner / w) if 'screenR' in c else c['radius'] - c['bezel']
    frame = (
        f'<div style="position: absolute; left: {r(left)}px; top: {c["devTop"]}px; width: {c["PW"]}px; height: {r(dev_h)}px">'
        f'{buttons}'
        + (
            # silver metal band around a black glass bezel, as on real devices
            f'<div style="position: absolute; inset: 0; box-sizing: border-box; padding: {rim}px; border-radius: {c["radius"]}px; '
            f'background: {METAL}; box-shadow: inset 0 0 0 0.6px rgba(255,255,255,0.35), {t["shadow"]}">'
            f'<div style="width: 100%; height: 100%; box-sizing: border-box; padding: {r(c["bezel"] - rim)}px; '
            f'border-radius: {r(c["radius"] - rim)}px; background: #050505; box-shadow: inset 0 0 0 1px #000000">'
            if metal else
            f'<div style="position: absolute; inset: 0; box-sizing: border-box; padding: {c["bezel"]}px; border-radius: {c["radius"]}px; '
            f'background: {t["frame"]}; box-shadow: inset 0 0 0 1.5px {t["edge"]}, inset 0 0 0 3.5px #000000, {t["shadow"]}">')
        + f'<div style="width: 100%; height: 100%; border-radius: {screen_r}px; overflow: hidden; '
        f'background: {t["screen"]}; display: flex; flex-direction: column">'
        f'{status_bar(c, t, inner, lang)}'
        f'{screen_content(c, t, img, alt, local, inner / w)}'
        f'</div></div>' + ('</div>' if metal else '') + '</div>')
    screen_top = c['devTop'] + c['bezel'] + bar_h
    return frame, screen_top, inner / w


ELEMENTS = json.load(open(ARGS.elements))  # exact card bounds and corner radii, from detect.py


def app_radius(r_pt, h_pt):
    """Snap a measured corner radius to the app's own: 24pt cards, 16pt fields and buttons, pills stay pills.
    (Edge detection reads radii a few points small because of anti-aliasing.)"""
    if r_pt >= h_pt / 2 - 1:
        return h_pt / 2
    return 24 if r_pt >= 17 else 16


for _els in ELEMENTS.values():
    for _list in _els.values():
        for _e in _list:
            _e[4] = app_radius(_e[4], _e[3])

# dark phone captures: the card's content sits 2pt lower inside its outline (set by hand on the iPhone dark board)
IMG_DY = {'community': 2, 'create': 2, 'event': 2}  # 'create' kept for older element sets
for _k, _els in ELEMENTS.items():
    if _k.startswith('phone-dark-'):
        for _name, _dy in IMG_DY.items():
            for _e in _els.get(_name, []):
                _e.append(_dy)
# phone captures: the description's text 1px higher inside its card (set by hand on the iPhone board, 268px screen)
for _k, _els in ELEMENTS.items():
    if _k.startswith('phone-'):
        for _e in _els.get('desc', []):
            _e[5:] = [(_e[5] if len(_e) > 5 else 0) + 393 / 268 / 1.25]


def lifted(img, dev, el, width, t, x, y, rotate=0, z=2):
    """One UI card cut out along its own edge and corner radius, `width` px wide."""
    ex, ey, ew, eh, er = el[:5]
    img_dy = el[5] if len(el) > 5 else 0  # moves the picture inside the card, not the card
    s = width / ew
    cap_w = DEVICE[dev][0]
    html = (
        f'<div style="position: absolute; z-index: {z}; left: {r(x)}px; top: {r(y)}px; width: {r(width)}px; height: {r(eh * s)}px; '
        f'border-radius: {r(er * s)}px; overflow: hidden; box-shadow: 0 0 0 1px {t["cardEdge"]}, {t["card"]}; '
        f'transform: rotate({rotate}deg)">'
        f'<img src="{img}" alt="" style="position: absolute; left: {r(-ex * s)}px; top: {r(-(ey + img_dy) * s)}px; '
        f'width: {r(cap_w * s)}px; max-width: none; height: auto"></div>')
    return html, eh * s


def lifted_group(img, dev, els, width, t, left, top, z=3):
    """Several cards (chips, buttons) kept in their places, scaled together to `width`."""
    gx0 = min(e[0] for e in els)
    gy0 = min(e[1] for e in els)
    gw = max(e[0] + e[2] for e in els) - gx0
    s = width / gw
    return ''.join(lifted(img, dev, e, e[2] * s, t, left + (e[0] - gx0) * s, top + (e[1] - gy0) * s, 0, z)[0] for e in els)


# ---------- panels ----------

HEAD = 'font-family: Raleway, sans-serif; font-variant-numeric: lining-nums proportional-nums; margin: 0'


def headline(c, t, l1, l2):
    return (f'<p style="{HEAD}; position: absolute; left: {c["side"]}px; right: {c["side"]}px; top: {c["top"]}px; '
            f'font-weight: 800; font-size: {c["size"]}px; line-height: 1.12; letter-spacing: -0.02em; text-align: center">'
            f'<span style="display: block; text-wrap: balance; color: {t["ink"]}">{l1}</span>'
            f'<span style="display: block; text-wrap: balance; color: {t["accent"]}">{l2}</span></p>')


HERO_SCREEN = 2  # the discover feed
HERO_ROW0, HERO_PITCH = 210, 108  # feed rows on the phone capture: first thumbnail top and row pitch, in pt
HERO_ROWS = tuple(int(x) for x in ARGS.hero_rows.split(','))  # three rows showing three different events
HERO_DROP = 20 / 0.6819338  # first card's drop below its own row, in capture pt: 20px on the iPhone board (user's edit)


HERO_SPLIT = {'ipad': (3, 3)}  # words per line of the claim; everywhere else "Browse the / vibe. Find / your type."


def hero_lines(store, t, l1, l2):
    """The claim set line by line, its first sentence in the accent colour, the second in ink."""
    words = [(w, t['accent']) for w in l1.split()] + [(w, t['ink']) for w in l2.split()]
    out, i = '', 0
    for n in HERO_SPLIT.get(store, (2, 2, 2)):
        line = ' '.join(f'<span style="color: {col}">{w}</span>' for w, col in words[i:i + n])
        out += f'<span style="display: block; white-space: nowrap">{line}</span>'
        i += n
    return out


def hero(store, theme, lang, url, radius):
    """Logo and the big claim, centred like the other panels' headlines; a plain phone below, its top at about 42% of the
    panel, running off the bottom."""
    c, t = STORES[store], THEMES[theme]
    l1, l2 = COPY[lang][0]
    W, side, big = c['W'], c['side'], c['heroSize']
    logo_h = c['heroLogo'] * 260.529 / 1369.07
    text_top = c['top'] + logo_h + big * 0.45
    text = (f'<img src="{url(t["lockup"])}" alt="VIBETYPE" style="position: absolute; left: {r((W - c["heroLogo"]) / 2)}px; '
            f'top: {c["top"]}px; width: {c["heroLogo"]}px; height: auto">'
            f'<p style="{HEAD}; position: absolute; left: {side}px; right: {side}px; top: {r(text_top)}px; '
            f'font-weight: 900; font-size: {big}px; line-height: 0.98; letter-spacing: -0.03em; text-align: center">'
            f'{hero_lines(store, t, l1, l2)}</p>')
    text_end = text_top + big * 0.98 * c['heroLines']
    cc = dict(c, devTop=r(max(text_end + c['H'] * 0.06, c['H'] * 0.42)))
    img = url(key(c['dev'], theme, lang, HERO_SCREEN))
    frame, st, k = device(cc, t, img, ALT[lang][0], lang, LOCAL[key(c['dev'], theme, lang, HERO_SCREEN)])
    lift = ''
    if c['dev'] == 'phone':
        # three different events lifted out of the feed, each at the common lift size on its own row; rows that
        # would touch are pushed apart, and the rows' own spots are blanked
        sl = (c['W'] - c['PW']) / 2 + c['bezel']
        s = k * LIFT['phone']
        # stacked right under the first one, 8px apart; the feed rows behind them are blanked
        y0 = HERO_ROW0 - 10
        y1 = HERO_ROW0 + HERO_PITCH * HERO_ROWS[-1] + 90
        lift += (f'<div style="position: absolute; z-index: 1; left: {r(sl)}px; top: {r(st + y0 * k)}px; '
                 f'width: {r(DEVICE["phone"][0] * k)}px; height: {r((y1 - y0) * k)}px; background: {t["screen"]}"></div>')
        prev_bottom = None
        for row in HERO_ROWS:
            e = [14, HERO_ROW0 + HERO_PITCH * row - 10, 363, 100, 24]
            w, h = e[2] * s, e[3] * s
            y = st + (e[1] + e[3] / 2 + HERO_DROP) * k - h / 2 if prev_bottom is None else prev_bottom + 8  # cards 8px apart
            lift += lifted(img, 'phone', e, w, t, sl + (e[0] + e[2] / 2) * k - w / 2, y, 0, 3)[0]
            prev_bottom = y + h
    return (f'<div data-panel="{store}-{theme}-{lang}-1" style="position: relative; flex: none; width: {W}px; height: {c["H"]}px; '
            f'overflow: hidden; border-radius: {radius}px; background: {t["bg"]}">{text}{frame}{lift}</div>')


LIFT = {'phone': 1.25, 'tablet': 1.6}  # every lifted card: this many times its size on the screen, centred on its own spot


def panel(store, theme, lang, n, url, radius):
    """n: 1..7. One card per panel, lifted at one size from the place it has in the app."""
    if n == 1:
        return hero(store, theme, lang, url, radius)
    board_theme = theme  # the panel keeps its board's id and folder
    theme = 'dark' if n in DARK_PANELS else theme
    c, t = STORES[store], THEMES[theme]
    i = n - 1  # capture index 1..6
    img = url(key(c['dev'], theme, lang, i))
    frame, st, k = device(c, t, img, ALT[lang][n - 1], lang, LOCAL[key(c['dev'], theme, lang, i)])
    l1, l2 = COPY[lang][n - 1]
    if c['dev'] == 'tablet':  # tablets: the plain screen, no lifted cards; only the pointer dragging a photo to the poster panel
        extra = ''
        if CALLOUT[i - 1] == 'poster':
            pels = ELEMENTS[f'tablet-{theme}-{lang}']['poster']
            sl = (c['W'] - c['PW']) / 2 + c['bezel']
            extra = drag_photo(c, t, theme, lang, pels, k, sl + min(e[0] for e in pels) * k, st + min(e[1] for e in pels) * k, url)
        return (f'<div data-panel="{store}-{board_theme}-{lang}-{n}" style="position: relative; flex: none; width: {c["W"]}px; '
                f'height: {c["H"]}px; overflow: hidden; border-radius: {radius}px; background: {t["bg"]}">'
                f'{headline(c, t, l1, l2)}{frame}{extra}</div>')
    sl = (c['W'] - c['PW']) / 2 + c['bezel']  # screen left
    E = ELEMENTS[f'{c["dev"]}-{theme}-{lang}']
    name = CALLOUT[i - 1]
    els = [list(e) for e in E[name]]
    if name == 'details':  # no card of its own in the app: as wide as the address card under it, text inset kept
        els[0][2] = E['community'][0][2]
    s = k * LIFT[c['dev']]
    gx0, gy0 = min(e[0] for e in els), min(e[1] for e in els)
    gw = max(e[0] + e[2] for e in els) - gx0
    gh = max(e[1] + e[3] for e in els) - gy0
    cx, cy = sl + (gx0 + gw / 2) * k, st + (gy0 + gh / 2) * k
    if name == 'details':  # centred on the address card's column (its own box starts further left)
        a = E['community'][0]
        cx = sl + (a[0] + a[2] / 2) * k
    left, top = cx - gw * s / 2, cy - gh * s / 2
    left = min(max(left, 8), c['W'] - gw * s - 8)  # stays on the panel
    if name == 'dash' and c['dev'] == 'phone':  # a little lower, clear of the "Your next event" heading above it
        top += DASH_DROP * k
    if name == 'details' and c['dev'] == 'phone':  # a little lower, clear of the buttons above it
        top += DETAILS_DROP * k
    lift = lifted_group(img, c['dev'], els, gw * s, t, left, top)
    x0 = 0 if c['dev'] == 'phone' else 280  # the tablet's sidebar stays
    # blank the card's own spot on the screen, so nothing of it shows between or around the lifted card(s)
    blank = (gy0, st + (gy0 + gh) * k)
    if name == 'details':  # and the address card right under it, half hidden by the bigger card
        a = E['community'][0]
        blank = (gy0, st + (a[1] + a[3]) * k)
    if blank:
        lift += (f'<div style="position: absolute; z-index: 1; left: {r(sl + x0 * k)}px; top: {r(st + blank[0] * k)}px; '
                 f'width: {r((DEVICE[c["dev"]][0] - x0) * k)}px; height: {r(blank[1] - st - blank[0] * k)}px; '
                 f'background: {t["screen"]}"></div>')
    if name == 'poster':
        lift += drag_photo(c, t, theme, lang, els, s, left, top, url)
    l1, l2 = COPY[lang][n - 1]
    return (f'<div data-panel="{store}-{board_theme}-{lang}-{n}" style="position: relative; flex: none; width: {c["W"]}px; '
            f'height: {c["H"]}px; overflow: hidden; border-radius: {radius}px; background: {t["bg"]}">'
            f'{headline(c, t, l1, l2)}{frame}{lift}</div>')


def icon_centre(path, button, sc):
    """Centre of the icon at the left of a button's label, in points: the first group of columns that differ from the
    button's own colour."""
    import numpy as np
    from PIL import Image
    x, y, w, h = button[:4]
    a = np.asarray(Image.open(path).convert('RGB'))[round(y * sc):round((y + h) * sc), round((x + 12) * sc):round((x + w - 12) * sc)].astype(int)
    bg = np.median(a.reshape(-1, 3), axis=0)
    mask = np.abs(a - bg).max(axis=2) > 60
    cols = np.where(mask.any(axis=0))[0]
    end = cols[0]
    while end + 1 in cols or end + 2 in cols or end + 3 in cols:  # the icon, up to the gap before the label
        end += 1
    rows = np.where(mask[:, cols[0]:end + 1].any(axis=1))[0]
    return x + 12 + (cols[0] + end + 1) / 2 / sc, y + (rows[0] + rows[-1] + 1) / 2 / sc


def drag_photo(c, t, theme, lang, els, s, left, top, url):
    """A pointer dragging a poster photo onto "Choose from library" (the lower of the two poster buttons)."""
    gx0, gy0 = min(e[0] for e in els), min(e[1] for e in els)
    lib = max(els, key=lambda e: e[1])
    bx, by = left + (lib[0] - gx0) * s, top + (lib[1] - gy0) * s
    bw, bh = lib[2] * s, lib[3] * s
    u = c['W'] / 402  # pointer and photo scale with the panel
    if c['dev'] == 'phone':  # on the upload icon, as on tablets
        ix, iy = icon_centre(LOCAL[key(c['dev'], 'dark', lang, 6)], lib, 3)
        tip_x, tip_y = bx + (ix - lib[0]) * s + 15 * u, by + (iy - lib[1]) * s + 3 * u  # (offset set by hand on the iPhone board)
    else:  # between the upload icon and the label (placed by hand on the German iPad board)
        ix, _ = icon_centre(LOCAL[key(c['dev'], 'dark', lang, 6)], lib, 2)
        tip_x, tip_y = bx + (ix + 24 - lib[0]) * s, by + bh * 0.49
    # the photo: the concert poster from the event screen, as a small print hanging off the pointer
    cover = ELEMENTS[f'{c["dev"]}-{theme}-{lang}']['cover'][0]
    pw = 92 * u if c['dev'] == 'phone' else 166 * u  # tablets: a bigger print, the screen's buttons are small there
    ph = pw * cover[3] / cover[2]
    if c['dev'] == 'phone':
        ph = pw * 1.25  # portrait crop of the cover's poster side
        crop_w = cover[3] / 1.25
        cover = [cover[0] + cover[2] - crop_w - 8, cover[1], crop_w, cover[3], 0]
    else:
        cover = cover[:4] + [0]
    px, py = (tip_x + 9.4 * u, tip_y + 39.5 * u * pw / (166 * u) + 14 * u) if c['dev'] == 'phone' else (tip_x + 9.4 * u, tip_y + 39.5 * u)  # hangs below the pointer
    px = min(px, c['W'] - pw - 10 * u)
    photo = lifted(url(key(c['dev'], theme, lang, 3)), c['dev'], cover, pw, t, px, py, 7, 5)[0]
    photo = photo.replace('border-radius: 0.0px; overflow: hidden;', f'border-radius: {r(4 * u)}px; overflow: hidden; '
                          f'outline: {r(3 * u)}px solid #FFFFFF;', 1)
    pointer = (f'<svg width="{r(22 * u)}" height="{r(31 * u)}" viewBox="0 0 20 28" aria-hidden="true" '
               f'style="position: absolute; z-index: 6; left: {r(tip_x - 1.5 * u)}px; top: {r(tip_y - 1.5 * u)}px; '
               f'filter: drop-shadow(0 2px 4px rgba(0,0,0,0.35))">'
               f'<path d="{CURSOR}" fill="#000000" stroke="#FFFFFF" stroke-width="1.6" stroke-linejoin="round"/></svg>')
    return photo + pointer


def font_faces(url):
    return ''.join(
        f'@font-face{{font-family:"{fam}";font-weight:{w};src:url("{url(k)}") format("woff2")}}\n'
        for fam, w, k in [('Raleway', 600, 'r600'), ('Raleway', 800, 'r800'), ('Raleway', 900, 'r900'), ('DM Mono', 500, 'mono'),
                          ('Inter', 600, 'inter600'), ('Roboto', 500, 'roboto500')])


def write_export():
    url = lambda k: 'file://' + LOCAL[k]
    for scale in (3, 4):
        blocks = ''.join(
            f'<div style="display: flex; gap: 0">{"".join(panel(store, theme, lang, n, url, 0) for n in range(1, len(NAMES) + 1))}</div>'
            for store, c in STORES.items() if c['scale'] == scale for theme in THEMES for lang in ('en', 'de'))
        html = (f'<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0}}\n{font_faces(url)}</style></head>'
                f'<body>{blocks}</body></html>')
        open(f'{OUT_EXPORT}/export-{scale}x.html', 'w').write(html)
    json.dump({'dirs': {k: c['dir'] for k, c in STORES.items()}, 'names': NAMES}, open(f'{OUT_EXPORT}/dirs.json', 'w'))


if __name__ == '__main__':
    write_export()
    print('wrote', OUT_EXPORT)
