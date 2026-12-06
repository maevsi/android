"""Joins each exported set into one strip, to look at a whole set at once.

Usage: preview.py PNG_DIR PREVIEW_DIR [store-dir] [light|dark] [en|de]
Writes PREVIEW_DIR/<store-dir>-<theme>-<lang>.png, 800 px high, the panels left to right in file name order.
"""
import glob
import os
import sys

from PIL import Image

root, out = sys.argv[1], sys.argv[2]
stores = [sys.argv[3]] if len(sys.argv) > 3 else ['app-store-iphone', 'google-play-phone', 'app-store-ipad', 'google-play-tablet']
themes = [sys.argv[4]] if len(sys.argv) > 4 else ['light', 'dark']
langs = [sys.argv[5]] if len(sys.argv) > 5 else ['en', 'de']
os.makedirs(out, exist_ok=True)
for store in stores:
    for theme in themes:
        for lang in langs:
            files = sorted(glob.glob(f'{root}/{store}/{theme}/{lang}/*.png'))
            if not files:
                continue
            ims = [Image.open(f) for f in files]
            print(store, theme, lang, ims[0].size, ims[0].mode, len(ims), 'files')
            h = 800
            ims = [i.convert('RGB').resize((round(i.width * h / i.height), h)) for i in ims]
            strip = Image.new('RGB', (sum(i.width for i in ims) + 10 * (len(ims) - 1), h), (128, 128, 128))
            x = 0
            for i in ims:
                strip.paste(i, (x, 0))
                x += i.width + 10
            strip.save(f'{out}/{store}-{theme}-{lang}.png')
