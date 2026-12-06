// Renders the pages generate.py wrote into one PNG per panel.
// Usage: node export.mjs PAGES_DIR OUT_DIR [panel-prefix]
// Writes OUT_DIR/<store-dir>/<light|dark>/<en|de>/NN-name.png, for example app-store-iphone/light/en/01-browse.png.
// panel-prefix renders only matching panels, for example "ios-light-en".
import { mkdirSync, readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { chromium } from 'playwright'

const [pagesArg, outArg, only] = process.argv.slice(2)
if (!pagesArg || !outArg) {
  console.error('usage: node export.mjs PAGES_DIR OUT_DIR [panel-prefix]')
  process.exit(1)
}
const pages = resolve(pagesArg)
const out = resolve(outArg)
const { dirs, names } = JSON.parse(readFileSync(`${pages}/dirs.json`, 'utf8'))
const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] })
for (const scale of [3, 4]) {
  const page = await browser.newPage({ viewport: { width: 3300, height: 900 }, deviceScaleFactor: scale })
  await page.goto(`file://${pages}/export-${scale}x.html`)
  await page.evaluate(() => document.fonts.ready)
  await page.waitForFunction(() => [...document.images].every((i) => i.complete && i.naturalWidth > 0), null, { timeout: 60000 })
  await page.waitForTimeout(500)
  for (const el of await page.$$('[data-panel]')) {
    const id = await el.getAttribute('data-panel')
    if (only && !id.startsWith(only)) continue
    const [store, theme, lang, n] = id.split('-')
    const dir = `${out}/${dirs[store]}/${theme}/${lang}`
    mkdirSync(dir, { recursive: true })
    await el.screenshot({ path: `${dir}/${names[n - 1]}.png` })
  }
  await page.close()
  console.log(`rendered the ${scale}x panels`)
}
await browser.close()
