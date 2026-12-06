// Captures the screens of https://vibetype.app that the store screenshots are made from.
//
// Usage:  node capture.mjs OUT_DIR
//         PWA=1 node capture.mjs OUT_DIR
//
// Store mode: a browser window opens on the sign-in page. The person signs in there with the store test account (never
// a personal one); the password never leaves that window and is never typed by a script. The script then
//   1. creates (or reuses) an upcoming public demo event on that account and invites its contacts,
//   2. captures six screens per language (en, de), device (phone, tablet) and appearance (light, dark) into
//      OUT_DIR/<lang>/<phone|tablet>[-dark]/:
//        01-dashboard        dashboard: "Your next event" and top picks
//        02-discover         the discover feed
//        03-event            the demo event, the account's own: Edit, Guests and Check-in buttons
//        04-create-event     the create-event form, partly filled in, never submitted
//        07-community-event  a public event by another account, with a cover image (event details)
//        08-poster-hunt      the poster hunting page (/event/ingest/image)
//
// PWA mode: signed out, nothing created. Captures the welcome page (root.png) and the discover feed (events.png) in
// English into OUT_DIR/pwa/narrow (786 x 1704) and OUT_DIR/pwa/wide (1920 x 1080), as vibetype's
// src/node/static/pwa.ts lists them.
//
// Options (environment variables):
//   EVENT_NAME       name of the demo event (default "Board Game Night")
//   EVENT_DAYS       days from today until the demo event (default 21)
//   GUESTS           comma-separated usernames to invite, from the account's contacts (default: the account itself,
//                    so nobody else gets an invitation)
//   COMMUNITY_EVENT  path of the public event for 07, for example /event/view/vibetype/some-event-1a2b3c
//                    (default: the first event in the discover feed that isn't the account's own)
//   SKIP_CREATE=1    don't create the demo event or invite guests, for example when it exists already
//   ONLY             comma-separated screen names to capture, for example "07-community-event,08-poster-hunt"
//   KEEP_YEARS=1     keep the years in dates; by default they are removed from the page text just before each
//                    screenshot ("Dec 26, 2026, 7:00 PM" -> "Dec 26, 7:00 PM", "18.12.2026, 16:30" -> "18.12., 16:30"),
//                    so the screenshots don't look dated

import { mkdir } from 'node:fs/promises'
import { resolve } from 'node:path'
import { chromium } from 'playwright'

const OUT = resolve(process.argv[2] || 'captures')
const SITE = 'https://vibetype.app'
const TIME_ZONE = 'Europe/Berlin'
const EVENT_NAME = process.env.EVENT_NAME || 'Board Game Night'
const EVENT_DAYS = Number(process.env.EVENT_DAYS || 21)
const ONLY = process.env.ONLY ? process.env.ONLY.split(',').map((s) => s.trim()) : undefined
const DESCRIPTION = {
  en: 'Bring your favorite board games and friends! Snacks and drinks are on us.',
  de: 'Bring deine Lieblingsspiele und Freunde mit! Snacks und Getränke gehen auf uns.',
}
const CREATE_NAME = { en: 'Board Game Night', de: 'Spieleabend' }
const DEVICES = {
  // 393 x 852 pt at 3x = 1179 x 2556; generate.py frames it for both stores' phone sizes
  phone: { viewport: { width: 393, height: 852 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
  // 1032 x 1376 pt at 2x = 2064 x 2752, the 13-inch iPad
  tablet: { viewport: { width: 1032, height: 1376 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
}

const graphql = (page, query, variables) =>
  page.evaluate(
    async ({ query, variables }) => {
      const response = await fetch('/api/service/postgraphile/graphql', {
        body: JSON.stringify({ query, variables }),
        headers: {
          'content-type': 'application/json',
          'x-csrf-token': document.querySelector('meta[name="csrf-token"]')?.content || '',
        },
        method: 'POST',
      })
      return response.json()
    },
    { query, variables },
  )

const must = (result, what) => {
  if (result.errors?.length) throw new Error(`${what}: ${result.errors.map((e) => e.message).join('; ')}`)
  return result.data
}

const offsetOf = (date) => {
  const name = new Intl.DateTimeFormat('en-US', { timeZone: TIME_ZONE, timeZoneName: 'longOffset' })
    .formatToParts(date)
    .find((p) => p.type === 'timeZoneName').value
  return name === 'GMT' ? '+00:00' : name.replace('GMT', '')
}

const eventTimes = () => {
  const day = new Date(Date.now() + EVENT_DAYS * 86_400_000)
  const ymd = new Intl.DateTimeFormat('en-CA', { timeZone: TIME_ZONE }).format(day)
  const offset = offsetOf(day)
  return { end: `${ymd}T23:00:00${offset}`, start: `${ymd}T19:00:00${offset}`, ymd }
}

const jwtPayload = (cookies) => {
  const jwt = cookies.find((c) => /jwt-v3$/.test(c.name))?.value
  if (!jwt) return undefined
  const payload = JSON.parse(Buffer.from(jwt.split('.')[1], 'base64url').toString())
  return payload.role === 'vibetype_account' && payload.exp > Date.now() / 1000 ? payload : undefined
}

const dismissConsent = async (page) => {
  const button = page.getByRole('button', { name: /only necessary|nur notwendige/i }).first()
  if (await button.isVisible().catch(() => false)) {
    await button.click()
    await page.waitForTimeout(800)
  }
}

const settle = async (page) => {
  await page.addStyleTag({ content: '::-webkit-scrollbar{display:none} *{scrollbar-width:none} html{scroll-behavior:auto!important}' })
  await page.waitForLoadState('networkidle').catch(() => {})
  await page
    .waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0), null, { timeout: 20_000 })
    .catch(() => console.warn('  some images did not load'))
  await page.waitForTimeout(2500)
}

// Removes the year from dates in the page's text, leaving links, inputs and code alone.
const hideYears = async (page) => {
  if (process.env.KEEP_YEARS) return
  const changed = await page.evaluate(() => {
    const months =
      'Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|January|February|March|April|June|July|August|September|' +
      'October|November|December|Jän|Mär|Mrz|Mai|Okt|Dez|Januar|Februar|März|Juni|Juli|Oktober|Dezember'
    const rules = [
      [/\b(\d{1,2}\.\d{1,2}\.)\d{4}\b/g, '$1'], // 18.12.2026
      [/\b(\d{1,2}\/\d{1,2})\/\d{4}\b/g, '$1'], // 12/18/2026
      [new RegExp(`\\b((?:${months})\\.? \\d{1,2}),? 20\\d{2}\\b`, 'g'), '$1'], // Dec 18, 2026
      [new RegExp(`\\b(\\d{1,2}\\.? (?:${months})\\.?),? 20\\d{2}\\b`, 'g'), '$1'], // 18. Dez. 2026
      [new RegExp(`\\b((?:${months})\\.?) 20\\d{2}\\b`, 'g'), '$1'], // Dezember 2026
    ]
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode: (node) =>
        node.parentElement?.closest('script, style, a[href^="http"], input, textarea, code, pre, [contenteditable]')
          ? NodeFilter.FILTER_REJECT
          : NodeFilter.FILTER_ACCEPT,
    })
    let count = 0
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (!/20\d{2}/.test(node.data) || /https?:|www\./.test(node.data)) continue
      const text = rules.reduce((t, [re, to]) => t.replace(re, to), node.data)
      if (text !== node.data) {
        node.data = text
        count++
      }
    }
    return count
  })
  if (changed) await page.waitForTimeout(300)
}

// CDP_URL: attach to a normal Chrome (started with --remote-debugging-port) so Cloudflare lets the sign-in through.
const browser = process.env.CDP_URL && !process.env.PWA ? await chromium.connectOverCDP(process.env.CDP_URL) : await chromium.launch({ headless: !!process.env.PWA })

// PWA mode: signed out, light, English.
if (process.env.PWA) {
  const forms = {
    narrow: { viewport: { width: 393, height: 852 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
    wide: { viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 },
  }
  for (const [form, options] of Object.entries(forms)) {
    const dir = `${OUT}/pwa/${form}`
    await mkdir(dir, { recursive: true })
    const context = await browser.newContext({ ...options, colorScheme: 'light', locale: 'en-US', timezoneId: TIME_ZONE })
    await context.route(/sentry\.io|cloudflareinsights/, (route) => route.abort())
    const page = await context.newPage()
    for (const [name, path] of [['root', '/'], ['events', '/discover']]) {
      await page.goto(SITE + path, { waitUntil: 'networkidle', timeout: 60_000 })
      await dismissConsent(page)
      await settle(page)
      await hideYears(page)
      await page.screenshot({ path: `${dir}/${name}.png` })
      console.log(`  ${dir}/${name}.png`)
    }
    await context.close()
  }
  await browser.close()
  process.exit(0)
}

// 1. Sign in, by hand, in the visible window.
const signInContext = process.env.CDP_URL
  ? browser.contexts()[0]
  : await browser.newContext({ ...DEVICES.phone, deviceScaleFactor: 1, locale: 'en-US', timezoneId: TIME_ZONE })
const signInPage = process.env.CDP_URL ? signInContext.pages()[0] || (await signInContext.newPage()) : await signInContext.newPage()
await signInPage.goto(`${SITE}/session/create?to=/dashboard`)
await dismissConsent(signInPage)
console.log('Sign in with the screenshot account in the browser window (waiting up to 10 minutes) …')
let payload
for (let i = 0; i < 300 && !payload; i++) {
  payload = jwtPayload(await signInContext.cookies(SITE))
  if (!payload) await signInPage.waitForTimeout(2000)
}
if (!payload) throw new Error('No sign-in within 10 minutes.')
console.log(`Signed in as @${payload.username}.`)

// 2. The demo event and its guests.
const { start, end, ymd } = eventTimes()
const slug = `${EVENT_NAME.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}-${ymd}`
await signInPage.goto(`${SITE}/dashboard`, { waitUntil: 'networkidle' })
if (!process.env.SKIP_CREATE) {
  const existing = must(
    await graphql(signInPage, 'query ($createdBy: UUID!, $slug: String!) { eventByCreatedByAndSlug(createdBy: $createdBy, slug: $slug) { rowId } }', {
      createdBy: payload.sub,
      slug,
    }),
    'event lookup',
  ).eventByCreatedByAndSlug
  if (existing?.rowId) {
    console.log(`Reusing the event "${slug}".`)
  } else {
    const eventId = must(
      await graphql(signInPage, 'mutation ($input: CreateEventInput!) { createEvent(input: $input) { event { rowId } } }', {
        input: {
          event: {
            createdBy: payload.sub,
            description: `<p>${DESCRIPTION.en}</p>`,
            end,
            isInPerson: true,
            isRemote: false,
            name: EVENT_NAME,
            publishedAt: new Date().toISOString(),
            slug,
            start,
            timeZone: TIME_ZONE,
            visibility: 'public',
          },
        },
      }),
      'event creation',
    ).createEvent.event.rowId
    console.log(`Created the event "${slug}" on ${start}.`)

    const wanted = (process.env.GUESTS || payload.username).split(',').map((s) => s.trim()).filter(Boolean)
    const contacts = must(
      await graphql(signInPage, 'query ($createdBy: UUID!) { allContacts(condition: { createdBy: $createdBy }, first: 100) { nodes { rowId accountByAccountId { username } } } }', {
        createdBy: payload.sub,
      }),
      'contact lookup',
    ).allContacts.nodes
    const contactIds = contacts.filter((c) => wanted.includes(c.accountByAccountId?.username)).map((c) => c.rowId)
    const missing = wanted.filter((u) => !contacts.some((c) => c.accountByAccountId?.username === u))
    if (missing.length) console.warn(`  not in the account's contacts, so not invited: ${missing.join(', ')}`)
    if (contactIds.length) {
      must(
        await graphql(signInPage, 'mutation ($input: CreateGuestsInput!) { createGuests(input: $input) { result { rowId } } }', {
          input: { contactIds, eventId },
        }),
        'guest invitation',
      )
      console.log(`Invited ${contactIds.length} guest(s).`)
    }
  }
}

// 3. The public event for the event details screen: given, or the first one in the feed by another account.
let communityPath = process.env.COMMUNITY_EVENT
if (!communityPath) {
  await signInPage.goto(`${SITE}/discover`, { waitUntil: 'networkidle', timeout: 60_000 })
  await settle(signInPage)
  const links = await signInPage.$$eval('a[href*="/event/view/"]', (as) => as.map((a) => new URL(a.href).pathname))
  communityPath = links.find((p) => !p.startsWith(`/event/view/${payload.username}/`) && p.split('/').length === 5)
  if (!communityPath) throw new Error('No public event in the discover feed; set COMMUNITY_EVENT.')
}
console.log(`Event details screen: ${communityPath}`)

// 4. Screens, per language, device and appearance, signed in through the same session.
const storageState = await signInContext.storageState()
if (!process.env.CDP_URL) await signInContext.close()
const eventPath = `/event/view/${payload.username}/${slug}`
const SHOTS = [
  ['01-dashboard', '/dashboard'],
  ['02-discover', '/discover'],
  ['03-event', eventPath],
  ['04-create-event', '/event/create'],
  ['07-community-event', communityPath],
  ['08-poster-hunt', '/event/ingest/image'],
].filter(([name]) => !ONLY || ONLY.includes(name))
for (const lang of ['en', 'de']) {
  const prefix = lang === 'de' ? '/de' : ''
  for (const [device, options] of Object.entries(DEVICES)) {
    for (const scheme of ['light', 'dark']) {
      const dir = `${OUT}/${lang}/${device}${scheme === 'dark' ? '-dark' : ''}`
      await mkdir(dir, { recursive: true })
      const context = await browser.newContext({ ...options, colorScheme: scheme, locale: lang === 'de' ? 'de-DE' : 'en-US', storageState, timezoneId: TIME_ZONE })
      await context.route(/sentry\.io|cloudflareinsights/, (route) => route.abort())
      const page = await context.newPage()
      for (const [name, path] of SHOTS) {
        await page.goto(SITE + prefix + path.replace(/^\/de(?=\/)/, ''), { waitUntil: 'networkidle', timeout: 60_000 })
        await dismissConsent(page)
        if (name === '04-create-event') {
          await page.locator('#input-name').fill(CREATE_NAME[lang])
          await page.locator('.ProseMirror').first().click()
          await page.keyboard.type(DESCRIPTION[lang])
          // a custom checkbox: click it only when it isn't ticked yet
          const inPerson = page.getByRole('checkbox', { name: /^(in person|vor ort)$/i }).first()
          if ((await inPerson.getAttribute('aria-checked').catch(() => null)) === 'false') await inPerson.click()
          await page.locator('#input-name').click() // moves the caret out of the description
          await page.locator('#input-name').blur()
          await page.evaluate(() => window.scrollTo(0, 0))
        }
        await settle(page)
        if (name === '08-poster-hunt' && path === '/dashboard') {
          // the poster hunting section's heading at 30% of the screen height
          await page
            .getByText(/^(Poster hunting|Plakatjagd|Poster-Jagd)$/i)
            .last() // in German the header button is also called "Plakatjagd"
            .evaluate((el) => window.scrollTo(0, window.scrollY + el.getBoundingClientRect().top - innerHeight * 0.3))
            .catch((e) => console.warn(`  poster hunting heading not found: ${e.message.split('\n')[0]}`))
          await page.waitForTimeout(1500)
        }
        if (name === '02-discover') {
          // the account hosts these events, so each picture carries a "Hosting" badge that other people don't see
          await page.evaluate(() => {
            for (const el of document.querySelectorAll('span.bg-info-tint')) if (/^\s*(Hosting|Von Dir)\s*$/.test(el.textContent)) el.remove()
          })
        }
        await hideYears(page)
        await page.screenshot({ path: `${dir}/${name}.png` })
        console.log(`  ${dir}/${name}.png`)
      }
      await context.close()
    }
  }
}
await browser.close()
console.log(`Done. Look through ${OUT} for spinners, empty lists, errors, toasts or an open keyboard before using it.`)
