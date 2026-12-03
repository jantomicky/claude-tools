import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const BASE = process.env.STUDIO_URL;
const SCENES = process.env.SCENES;
if (!BASE || !SCENES) {
  console.error('Usage: STUDIO_URL=<app url> SCENES=scenes-<topic>.mjs node record.mjs [scene-id]');
  process.exit(2);
}
const USER = process.env.STUDIO_USER ?? 'admin';
const PASS = process.env.STUDIO_PASS ?? 'admin';
const OUT = path.join(HERE, 'out');
const FRAMES = path.join(OUT, 'frames');
const TOP_BAR = 60;
const CAPTION_ZONE = 260;
const only = process.argv[2];
const { scenes } = await import(pathToFileURL(path.resolve(HERE, SCENES)));

fs.rmSync(FRAMES, { recursive: true, force: true });
fs.mkdirSync(FRAMES, { recursive: true });
for (const file of fs.readdirSync(OUT)) {
  if (/^fail-.*\.png$/.test(file)) fs.rmSync(path.join(OUT, file));
}

const browser = await chromium.launch();
const ctx = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  ignoreHTTPSErrors: true,
  locale: process.env.WALK_LANG === 'en' ? 'en-US' : 'cs-CZ',
});
await ctx.addInitScript({ path: path.join(HERE, 'overlay.js') });
const page = await ctx.newPage();

const cdp = await ctx.newCDPSession(page);
const frames = [];
cdp.on('Page.screencastFrame', async ({ data, metadata, sessionId }) => {
  const file = path.join(FRAMES, `${String(frames.length).padStart(6, '0')}.jpg`);
  fs.writeFileSync(file, Buffer.from(data, 'base64'));
  frames.push({ file, t: metadata.timestamp });
  await cdp.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
});

const cursor = { x: 960, y: 540 };
const sleep = ms => page.waitForTimeout(ms);
const readTime = text => Math.max(2600, text.length * 62);

const api = {
  page,
  sleep,
  async caption(chapter, text, { hold } = {}) {
    await page.evaluate(([c, t]) => window.__walk.caption(c, t), [chapter, text]);
    await sleep(hold ?? readTime(text));
  },
  async clearCaption() {
    await page.evaluate(() => window.__walk.caption('', ''));
  },
  async moveTo(x, y) {
    const steps = Math.max(12, Math.round(Math.hypot(x - cursor.x, y - cursor.y) / 25));
    await page.mouse.move(x, y, { steps });
    cursor.x = x;
    cursor.y = y;
  },
  async box(target) {
    if (Array.isArray(target)) return { x: target[0], y: target[1], width: target[2], height: target[3] };
    await target.waitFor({ state: 'visible', timeout: 20000 });
    await target.evaluate((el, [top, bottom]) => {
      const r = el.getBoundingClientRect();
      if (r.top < top || r.bottom > innerHeight - bottom) el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }, [TOP_BAR, CAPTION_ZONE]);
    await sleep(500);
    return target.boundingBox();
  },
  async highlight(target, pad = 6) {
    const b = await api.box(target);
    await page.evaluate(([b, pad]) => window.__walk.highlight(b, pad), [b, pad]);
    return b;
  },
  async unhighlight() {
    await page.evaluate(() => window.__walk.highlight(null));
  },
  async point(target, text, chapter) {
    const b = await api.highlight(target);
    await api.moveTo(b.x + b.width / 2, b.y + b.height / 2);
    if (text) await api.caption(chapter, text);
    else await sleep(900);
  },
  async click(target, { settle = 2500, highlight = true } = {}) {
    const b = highlight ? await api.highlight(target) : await api.box(target);
    await api.moveTo(b.x + b.width / 2, b.y + b.height / 2);
    await sleep(350);
    await page.evaluate(() => window.__walk.ripple());
    await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2);
    await api.unhighlight();
    await sleep(settle);
  },
  async drag(source, target) {
    const from = await api.box(source);
    const to = await api.box(target);
    await api.moveTo(from.x + from.width / 2, from.y + from.height / 2);
    await page.mouse.down();
    await api.moveTo(from.x + from.width / 2 + 12, from.y + from.height / 2 + 12);
    await api.moveTo(to.x + to.width / 2, to.y + to.height / 2);
    await sleep(300);
    await page.mouse.up();
    await sleep(700);
  },
  async title(heading, sub, hold = 3500) {
    await page.evaluate(([h, s]) => window.__walk.title(h, s), [heading, sub]);
    await sleep(hold);
    await page.evaluate(() => window.__walk.title(null));
    await sleep(600);
  },
  text: text => page.getByText(text, { exact: true }).filter({ visible: true }).first(),

  tree: text => page.locator('.tree-node-content__label').filter({ hasText: new RegExp(`^${text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}$`) }).filter({ visible: true }).first(),
  toolTab: key => page.locator(`.ant-tabs-tab[data-node-key="${key}"]`).filter({ visible: true }).first(),
  layoutTab: text => page.locator('.ant-tabs-tab').filter({ visible: true }).filter({ hasText: new RegExp(`^${text}$`) }).first(),
  async expand(text) {
    const b = await api.box(api.tree(text));
    await api.click([b.x - 38, b.y - 4, 24, b.height + 8], { settle: 1800 });
  },
  async openMenu() {
    await api.click([12, 50, 32, 32], { settle: 1200 });
  },
  async closeMenu() {
    await page.keyboard.press('Escape');
    await api.moveTo(1100, 700);
    await page.mouse.click(1100, 700);
    await sleep(600);
  },
  async closeAllTabs() {
    await page.evaluate(async () => {
      for (let i = 0; i < 40; i++) {
        const icon = document.querySelector('.flexlayout__tab_button .pimcore-icon-close');
        if (!icon) break;
        (icon.closest('button') ?? icon).click();
        await new Promise(r => setTimeout(r, 250));
      }
    });
    await sleep(1200);
  },
};

await page.goto(BASE);
await sleep(1500);

const now = () => Date.now() / 1000;
const chapters = [];
const takes = [];
const failed = [];
let recording = false;
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 90, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });

for (const scene of scenes) {
  if (only && scene.id !== only && scene !== scenes[0]) continue;
  const start = now();
  console.log(`▶ ${scene.id}`);
  try {
    await scene.run(api, { USER, PASS, BASE });
  } catch (e) {
    console.error(`✖ ${scene.id}: ${e.message.split('\n')[0]}`);
    await page.screenshot({ path: path.join(OUT, `fail-${scene.id}.png`) });
    failed.push(scene.id);
    if (!process.env.KEEP_GOING) {
      await browser.close();
      throw e;
    }
  }
  await api.clearCaption();
  await api.unhighlight();
  const end = now();
  const recorded = scene.record !== false;
  if (recorded) {
    chapters.push({ id: scene.id, title: scene.title, seconds: end - start });
    if (recording) takes.at(-1).to = end;
    else takes.push({ from: start, to: end });
  }
  recording = recorded;
}

await sleep(800);
if (recording) takes.at(-1).to = now();
await cdp.send('Page.stopScreencast');
await browser.close();

const concatPath = file => file.replace(/'/g, "'\\''");
const lines = [];
let last;
for (const take of takes) {
  const onScreen = frames.findLast(frame => frame.t <= take.from);
  const cut = frames.filter(frame => frame.t > take.from && frame.t < take.to);
  if (onScreen) cut.unshift({ file: onScreen.file, t: take.from });
  cut.forEach((frame, i) => {
    const seconds = (cut[i + 1]?.t ?? take.to) - frame.t;
    lines.push(`file '${concatPath(frame.file)}'`, `duration ${Math.max(seconds, 0.001).toFixed(4)}`);
  });
  last = cut.at(-1) ?? last;
}
if (!last) {
  console.error('No frames captured.');
  process.exit(1);
}
const used = lines.length / 2;
lines.push(`file '${concatPath(last.file)}'`);
fs.writeFileSync(path.join(OUT, 'frames.txt'), lines.join('\n'));
fs.writeFileSync(path.join(OUT, 'chapters.json'), JSON.stringify(chapters, null, 2));
console.log(`frames: ${used} of ${frames.length}, chapters: ${chapters.length}, failed: ${failed.join(', ') || 'none'}`);
process.exit(failed.length ? 1 : 0);
