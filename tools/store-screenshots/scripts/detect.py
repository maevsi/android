"""Finds the exact bounds and corner radius of the UI cards that generate.py lifts out of the screens.

For each capture: pixels that differ from the page colour form connected shapes; inside a search window the largest
shape (or the first n, left to right) is the card. Writes {dev-theme-lang: {name: [[x, y, w, h, r], ...]}} in capture
points, with r the corner radius.

Usage: detect.py CAPTURES_DIR ELEMENTS_JSON
The search windows below fit the app's layout as of December 2026. If the app's layout moved, a card comes out cut,
missing or too big: look at the printed bounds and fix the window.
"""
import json
import sys
from collections import Counter

import numpy as np
from PIL import Image
from scipy import ndimage

SHOTS, OUT = sys.argv[1], sys.argv[2]
FILES = {'dash': '01-dashboard', 'discover': '02-discover', 'community': '07-community-event', 'create': '04-create-event',
         'event': '03-event', 'pick': '01-dashboard', 'miss': '01-dashboard', 'poster': '08-poster-hunt',
         'cover': '07-community-event', 'desc': '04-create-event', 'chips': '02-discover'}
# search window in points [x0, y0, x1, y1], and how many shapes to take (left to right)
WINDOWS = {
    'phone': {'dash': ([0, 105, 393, 265], 1), 'discover': ([0, 2, 393, 75], 1), 'community': ([0, 560, 393, 800], 1),
              'create': ([0, 280, 393, 345], 1), 'event': ([0, 425, 393, 505], 3),
              'poster': ([0, 140, 393, 310], 2), 'cover': ([0, 70, 393, 345], 1), 'desc': ([0, 370, 393, 570], 1),
              'chips': ([0, 140, 393, 200], 3)},
    'tablet': {'dash': ([280, 100, 950, 265], 1), 'discover': ([280, 2, 1032, 70], 1), 'community': ([280, 545, 950, 800], 1),
               'create': ([280, 285, 950, 340], 1), 'event': ([280, 420, 950, 500], 3), 'pick': ([280, 295, 950, 640], 1),
               'miss': ([280, 840, 950, 1190], 1), 'poster': ([280, 120, 950, 260], 2),
               'cover': ([280, 70, 950, 345], 1), 'desc': ([280, 372, 1032, 570], 1),
               'chips': ([280, 140, 1032, 200], 5)},
}
SCALE = {'phone': 3, 'tablet': 2}


def page_colour(a):
    edge = np.concatenate([a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    return np.array(Counter(map(tuple, edge)).most_common(1)[0][0], dtype=int)


def shapes(a, page, win, sc, n):
    x0, y0, x1, y1 = [v * sc for v in win]
    sub = a[y0:y1, x0:x1].astype(int)
    mask = np.abs(sub - page).max(axis=2) > 5
    lab, k = ndimage.label(mask, structure=np.ones((3, 3)))
    found = []
    for sl, idx in zip(ndimage.find_objects(lab), range(1, k + 1)):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w < 30 * sc / 3 * 3 or h < 20 * sc:
            continue
        if sl[1].stop >= mask.shape[1] - 1 or sl[1].start <= 0:  # cut by the window or the screen edge
            continue
        comp = lab[sl] == idx
        # corner radius: rows from the top until the left column is filled
        col = comp[:, 0]
        first = int(np.argmax(col)) if col.any() else 0
        found.append((w * h, sl[1].start + x0, sl[0].start + y0, w, h, first))
    if n == 1:
        found = sorted(found, reverse=True)[:1]
    else:
        found = sorted(found, key=lambda f: f[1])[:n]
    # 1 px inset on each side drops the anti-aliased rim
    res = []
    for _, x, y, w, h, first in found:
        r = max(first - 1, 0)
        if r >= (h - 2) * 0.4:  # a pill
            r = (h - 2) / 2
        res.append([(x + 1) / sc, (y + 1) / sc, (w - 2) / sc, (h - 2) / sc, r / sc])
    return res


out = {}
for dev in ('phone', 'tablet'):
    for theme in ('light', 'dark'):
        for lang in ('en', 'de'):
            sc = SCALE[dev]
            res = {}
            cache = {}
            for name, (win, n) in WINDOWS[dev].items():
                f = FILES[name]
                if f not in cache:
                    a = np.asarray(Image.open(f'{SHOTS}/{lang}/{dev}{"-dark" if theme == "dark" else ""}/{f}.png').convert('RGB'))
                    cache[f] = (a, page_colour(a))
                a, page = cache[f]
                res[name] = [[round(v, 2) for v in s] for s in shapes(a, page, win, sc, n)]
            out[f'{dev}-{theme}-{lang}'] = res
json.dump(out, open(OUT, 'w'), indent=1)
for k, v in out.items():
    print(k, {n: [s[:2] + [s[2], s[3], s[4]] for s in x] for n, x in v.items()})


# The third event of the Discover feed: list rows have no card of their own, so the card is drawn around the row:
# its thumbnail and text, 10pt around them (phones span the list's full width), with the app's 24pt card radius.
ROW = {'phone': ([10, 400, 130, 540], 393), 'tablet': ([285, 410, 420, 530], 1032)}
for dev in ('phone', 'tablet'):
    for theme in ('light', 'dark'):
        for lang in ('en', 'de'):
            sc = SCALE[dev]
            a = np.asarray(Image.open(f'{SHOTS}/{lang}/{dev}{"-dark" if theme == "dark" else ""}/02-discover.png').convert('RGB'))
            page = page_colour(a)
            win, screen_w = ROW[dev]
            x0, y0, x1, y1 = [v * sc for v in win]
            mask = np.abs(a[y0:y1, x0:x1].astype(int) - page).max(axis=2) > 5
            lab, k = ndimage.label(mask, structure=np.ones((3, 3)))
            sl = max(ndimage.find_objects(lab), key=lambda s: (s[0].stop - s[0].start) * (s[1].stop - s[1].start))
            tx, ty = (x0 + sl[1].start) / sc, (y0 + sl[0].start) / sc
            tw, th = (sl[1].stop - sl[1].start) / sc, (sl[0].stop - sl[0].start) / sc
            band = np.abs(a[round(ty * sc):round((ty + th) * sc), round((tx + tw + 4) * sc):].astype(int) - page).max(axis=2) > 12
            cols = np.where(band.any(axis=0))[0]
            right = tx + tw + 4 + (cols.max() + 1) / sc if len(cols) else tx + tw
            left = tx - 10
            width = (screen_w - 16 - left) if dev == 'phone' else right + 24 - left
            out[f'{dev}-{theme}-{lang}']['third'] = [[round(left, 2), round(ty - 10, 2), round(width, 2), round(th + 20, 2), 24]]
            print(dev, theme, lang, 'third', out[f'{dev}-{theme}-{lang}']['third'])
json.dump(out, open(OUT, 'w'), indent=1)


# The Details block of the event page (heading, date, visibility, link): no card of its own either, so the card is
# drawn 12pt around everything inside the window. The window ends just above the address card, wherever that is: the
# event's owner sees a row of buttons above it that pushes it down.
BLOCK = {'phone': [8, 147, 385, 7], 'tablet': [282, 135.5, 1000, 3.5]}  # x0, points above the card, x1, gap to the card
for dev in ('phone', 'tablet'):
    for theme in ('light', 'dark'):
        for lang in ('en', 'de'):
            sc = SCALE[dev]
            a = np.asarray(Image.open(f'{SHOTS}/{lang}/{dev}{"-dark" if theme == "dark" else ""}/07-community-event.png').convert('RGB'))
            page = page_colour(a)
            top = out[f'{dev}-{theme}-{lang}']['community'][0][1]
            x0, y0, x1, y1 = [round(v * sc) for v in (BLOCK[dev][0], top - BLOCK[dev][1], BLOCK[dev][2], top - BLOCK[dev][3])]
            mask = np.abs(a[y0:y1, x0:x1].astype(int) - page).max(axis=2) > 12
            ys, xs = np.where(mask)
            bx0, by0 = (x0 + xs.min()) / sc - 12, (y0 + ys.min()) / sc - 12
            bx1, by1 = (x0 + xs.max() + 1) / sc + 12, (y0 + ys.max() + 1) / sc + 12
            out[f'{dev}-{theme}-{lang}']['details'] = [[round(bx0, 2), round(by0, 2), round(bx1 - bx0, 2), round(by1 - by0, 2), 24]]
            print(dev, theme, lang, 'details', out[f'{dev}-{theme}-{lang}']['details'])
json.dump(out, open(OUT, 'w'), indent=1)
