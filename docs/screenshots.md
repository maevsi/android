# Google Play Screenshots

This file specifies the screenshots in [`screenshots/`](../screenshots) and how to replace them.
The Play Console shows them on the [store listing](https://play.google.com/store/apps/details?id=si.maev.twa).

## What they show

Seven stylized screenshots per device and language, each a real signed-in screen of the web app in a device frame.
Dates show no year, so the screenshots don't look dated.
The first one leads with the brand and the claim, the others have a two-line headline.
The last one is in dark mode, so the listing shows that the app supports it.

| File | Headline (en-US / de-DE) | Screen | Lifted out on phones |
| --- | --- | --- | --- |
| `01-browse.png` | Browse the vibe. Find your type. | Discover feed | Three events |
| `02-dashboard.png` | Your next event and top picks for you / Dein nächstes Event und Top-Tipps für dich | Dashboard | "Your next event" card |
| `03-discover.png` | What’s on nearby all in one feed / Events in deiner Nähe alles in einem Feed | Discover feed | One event |
| `04-event-details.png` | Every detail at a glance when, where and what / Alles auf einen Blick wann, wo und was | A public event by @vibetype | Details block |
| `05-create-event.png` | Host your own event ready in minutes / Dein eigenes Event in wenigen Minuten | Create-event form, partly filled in | Description |
| `06-your-event.png` | Invite your guests and check them in / Lade deine Gäste ein und checke sie ein | The test account's own event | Edit, Guests, and Check-in buttons |
| `07-poster-hunt.png` | Spotted a poster? Snap it and earn points / Plakat entdeckt? Knipsen und punkten | Poster hunting, dark mode | A pointer dragging a poster photo to "Choose from library" |

The tablet set shows the same screens without lifted cards, except for the pointer and photo on `07`.
The App Store set in [maevsi/ios](https://github.com/maevsi/ios/tree/main/screenshots) uses the same screens and headlines.

## Sizes

The [Play Console](https://support.google.com/googleplay/android-developer/answer/9866151) takes JPEG or 24-bit PNG files without an alpha channel, each side between 320 and 3,840 pixels, the long side at most 2.3 times the short one, and up to eight per device type.
It recommends at least four screenshots of at least 1080 pixels, in 9:16 portrait (1080 × 1920 or more) or 16:9 landscape.

| Folder | Play Console section | Pixels |
| --- | --- | --- |
| `phone` | Phone screenshots | 1080 × 1920 |
| `tablet` | 7-inch and 10-inch tablet screenshots | 1440 × 2560 |

Each folder exists once per store language: `screenshots/en-US/` and `screenshots/de-DE/`.
Upload them to the store listing of the matching language, in file name order.

## Privacy

The screenshots are public.
They may only show the store test account, its own events, and public events whose organizers would not mind.
The test account's display name is a placeholder, as `06` shows it; never take them with a personal account.
Never commit the test account's credentials or type them into a shell; the main developer hands them out.
Currently `02` and `06` show the test account's public event "Board Game Night", `06` with the account's display name, and `01`, `02`, `03`, and `04` show public events.

## Replacing them

The app shows the web app full screen, so the screenshots are framed from captures of the web app, signed in with the test account: `/dashboard`, `/discover`, a public event page, `/event/create`, the test account's own event, and poster hunting, in light mode and, for poster hunting, dark mode.
The German set uses the same paths with a `/de` prefix, such as `/de/discover`.

The scripts in [maevsi/design's `vibetype/app/store-screenshots/`](https://github.com/maevsi/design/tree/main/vibetype/app/store-screenshots) take the captures in a browser and frame them: headline in Raleway, the capture in a device frame with a 9:41 status bar, and on phones the lifted part at 1.25 times its size on the screen, in its own place.
They make the App Store set for [maevsi/ios](https://github.com/maevsi/ios/tree/main/screenshots) as well.
Their [README](https://github.com/maevsi/design/blob/main/vibetype/app/store-screenshots/README.md) has the steps; copy the Google Play sets from their output into `screenshots/`.

## Storage

The PNGs are tracked with Git LFS through `.gitattributes`, so replacing them does not grow the Git history.
Install Git LFS before committing new ones.

## When to replace

Replace the affected screenshots when the web app's layout or wording on these screens changes visibly, when Google Play changes its requirements, or when an event shown has passed long enough to look stale.
