# Design decisions

The layout was settled with the designer in December 2026, over many rounds.
Keep it as it is when retaking the screenshots; change it only when asked.

## The seven screenshots

| # | File | Headline (en / de) | Capture | Lifted out on phones |
| --- | --- | --- | --- | --- |
| 1 | `01-browse` | Browse the vibe. Find your type. (both languages) | `02-discover` | Three events of the feed |
| 2 | `02-dashboard` | Your next event / and top picks for you · Dein nächstes Event / und Top-Tipps für dich | `01-dashboard` | "Your next event" card |
| 3 | `03-discover` | What’s on nearby / all in one feed · Events in deiner Nähe / alles in einem Feed | `02-discover` | The third event of the feed |
| 4 | `04-event-details` | Every detail at a glance / when, where and what · Alles auf einen Blick / wann, wo und was | `07-community-event` | Details block |
| 5 | `05-create-event` | Host your own event / ready in minutes · Dein eigenes Event / in wenigen Minuten | `04-create-event` | Description field |
| 6 | `06-your-event` | Invite your guests / and check them in · Lade deine Gäste ein / und checke sie ein | `03-event` | Edit, Guests and Check-in buttons |
| 7 | `07-poster-hunt` | Spotted a poster? / Snap it and earn points · Plakat entdeckt? / Knipsen und punkten | `08-poster-hunt`, dark | Take photo and Choose from library buttons, plus a pointer dragging a poster photo onto Choose from library |

Screenshot 7 is always dark, also in the light sets: each store takes one set per language, so this is how the listing shows that the app has a dark mode.
Screenshot 6 stays as it is; the designer chose to keep it.

## Lifted cards

`detect.py` must find these cards in every language, device and appearance:

| Element | Capture | Cards |
| --- | --- | --- |
| `dash` | `01-dashboard` | 1 |
| `third` | `02-discover` | 1, drawn around the feed's third row |
| `community` | `07-community-event` | 1, the address card |
| `details` | `07-community-event` | 1, drawn around the Details block, as wide as the address card |
| `desc` | `04-create-event` | 1 |
| `event` | `03-event` | 3 |
| `poster` | `08-poster-hunt` | 2 |
| `cover` | `07-community-event` | 1, the event's cover picture, cropped for the poster photo |

Rules:

- One lifted card (or one row of buttons) per phone screenshot, 1.25 times its size on the screen, centred on its own place, never pushed off the panel.
- The card is cut along its own edge and corner radius (24 pt cards, 16 pt fields and buttons, pills stay pills), with nothing of the background around it.
- Its spot on the screen behind it is blanked, so nothing shows twice.
- Tablets have no lifted cards. Only screenshot 7 has the pointer and the poster photo, bigger than on phones.
- Two cards sit a little below their own spot on phones: the dashboard card 10 pt lower, clear of the "Your next event" heading, and the Details card about 29 pt lower, clear of the buttons above it. The box under the dashboard card stays whole.
- The pointer on screenshot 7 sits between the upload icon and the "Choose from library" label, found from the icon in each capture, with the poster photo hanging below and to the right of it.

## First screenshot

- The VIBETYPE logo and the claim, centred like the other headlines; "Browse the vibe." in the accent colour, "Find your type." in ink.
- The claim takes three lines everywhere ("Browse the / vibe. Find / your type."), two on iPad ("Browse the vibe. / Find your type.").
- Below it the discover feed on a phone or tablet, its top at least at 42% of the panel's height, running off the bottom.
- On phones, three different events of the feed are lifted out, 8 px apart, the first 20 px (on the iPhone panel) below its own row, so the gap under the filter chips matches the gap between the cards.

## Headlines

- Raleway ExtraBold, centred, two lines: the first in ink, the second in the accent colour.
- The accent is the brand green: `#3E8337` on light panels, `#70E884` on dark ones.
- Every headline fits two lines on the narrowest panel (iPhone) in both languages.

## Devices

- One device per panel, upright, at the same height on every panel of a store.
- Light panels: a dark frame. Dark panels: a silver metal band around a black glass bezel, as on real devices.
- Screen corners concentric with the device's corners; iPad and tablet screens rounded to match their cases.
- Realistic status bars at 9:41: the iPhone's Dynamic Island, the iPad's time and date, Android's centred camera hole with wider margins.
- The iPhone's home indicator and Android's gesture handle sit below the app's tab bar, never on top of it.

## Not wanted

The designer ruled these out: tilted devices, panoramas across panels, two devices on one panel, devices zoomed in so far that the frame is cut, and collages.
A Mac set isn't needed: the Mac App Store shows the iPad set, as the app runs on Mac as "Designed for iPad".
