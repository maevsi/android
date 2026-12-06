# Store screenshot tools

These scripts make the store screenshots in [`screenshots/`](../../screenshots) of this repository and of [maevsi/ios](https://github.com/maevsi/ios/tree/main/screenshots).
They capture the live web app at https://vibetype.app and frame each screen with a headline in a device frame: seven screenshots per store, device and language.
[docs/screenshots.md](../../docs/screenshots.md) describes what the screenshots show; [design.md](design.md) records the layout decisions.

## Setup

Needs Node 20 or later and Python 3. Once per machine, in `scripts/`:

```sh
npm install
npx playwright install chromium
python3 -m pip install -r requirements.txt
```

Work in a folder outside the repository, called `$WORK` below, for example `~/vibetype-screenshots/2027-01`.

## Steps

1. Capture the screens:

   ```sh
   node scripts/capture.mjs "$WORK/captures"
   ```

   A browser window opens on the sign-in page.
   Sign in there with the store test account, never a personal one, and check beforehand that its display name is a placeholder such as "Vibe Type", since the event screen shows it.
   The script then creates or reuses the demo event "Board Game Night", 21 days ahead, and captures six screens for each language, device and appearance.
   Just before each screenshot it removes the years from dates on the page, so the screenshots don't look dated.
   The header of `capture.mjs` lists the screens and options, such as `ONLY` to retake single screens.

   Look at every capture: no spinner, empty list, error, toast, cookie banner, open keyboard, or red spell-check underline, and real cover pictures in the discover feed.

2. Find the cards that are lifted out on phones:

   ```sh
   python3 scripts/detect.py "$WORK/captures" "$WORK/elements.json"
   ```

   It prints the bounds of each card. A missing card, or one much bigger than in the other language, means the app's layout moved: adjust that element's search window in `detect.py`.

3. Generate the pages and export the PNGs:

   ```sh
   python3 scripts/generate.py --captures "$WORK/captures" --elements "$WORK/elements.json" --out "$WORK/pages" --hero-rows 0,2,4
   node scripts/export.mjs "$WORK/pages" "$WORK/png"
   python3 scripts/preview.py "$WORK/png" "$WORK/preview"
   ```

   `--hero-rows` picks the three rows of the discover feed shown on the first phone screenshot, counting from 0; choose three different events with real cover pictures.
   `export.mjs` writes `$WORK/png/<store>/<light|dark>/<en|de>/01-browse.png` to `07-poster-hunt.png`, and `preview.py` joins each set into one strip to check.

4. Copy the light sets into the repositories, in the folders [docs/screenshots.md](../../docs/screenshots.md) lists:

   | From `$WORK/png/` | To |
   | --- | --- |
   | `google-play-phone/light/<en\|de>/` | maevsi/android `screenshots/<en-US\|de-DE>/phone/` |
   | `google-play-tablet/light/<en\|de>/` | maevsi/android `screenshots/<en-US\|de-DE>/tablet/` |
   | `app-store-iphone/light/<en\|de>/` | maevsi/ios `screenshots/<en-US\|de-DE>/iphone-6.3/` |
   | `app-store-ipad/light/<en\|de>/` | maevsi/ios `screenshots/<en-US\|de-DE>/ipad-13/` |

`PWA=1 node scripts/capture.mjs "$WORK/captures"` captures the signed-out welcome page and discover feed for the web app's manifest screenshots in maevsi/vibetype.

The headlines and alt texts are in `COPY` and `ALT` at the top of `generate.py`; the store sizes are in `STORES`.

## Fonts

The fonts in `assets/fonts/` are under the SIL Open Font License 1.1; see [assets/fonts/README.md](assets/fonts/README.md).
