const EN = process.env.WALK_LANG === 'en';
const L = (cs, en) => (EN ? en : cs);

const row = (api, id) => api.page.locator(`#jobs tr[data-id="${id}"]`);
const drawer = api => api.page.locator('#drawer');

async function waitRow(api, id, status, timeout = 30000) {
  await row(api, id).filter({ hasText: status }).waitFor({ state: 'visible', timeout });
}

async function closeDrawer(api) {
  await api.click(drawer(api).locator('.drawer-close'), { settle: 300 });
  await drawer(api).waitFor({ state: 'hidden', timeout: 10000 });
}

export const scenes = [
  {
    id: 'login',
    title: L('Úvod', 'Intro'),
    async run(api, { USER, PASS }) {
      const { page } = api;
      await api.title(L('Fronta <span>úloh</span>', 'Job <span>queue</span>'), L('Spuštění, stav a detail úlohy', 'Running a job, its status and detail'));
      await page.locator('input[name=username]').fill(USER);
      await page.locator('input[name=password]').fill(PASS);
      await api.click(page.locator('button[type=submit]'), { settle: 500 });
      await page.locator('#jobs').waitFor({ state: 'visible', timeout: 20000 });
      await page.evaluate(() => window.demo.reset());
      await api.caption(L('Úvod', 'Intro'), L('Přehled ukazuje <b>každou úlohu</b> s jejím stavem.', 'The overview lists <b>every job</b> with its status.'));
    },
  },
  {
    id: 'run',
    title: L('Spuštění úlohy', 'Running a job'),
    async run(api) {
      const C = L('1 · Spuštění', '1 · Run');
      await api.point(api.page.locator('#run'), L('Úlohu spustí tlačítko <b>Run job</b>.', 'The <b>Run job</b> button starts a job.'), C);
      await api.click(api.page.locator('#run'), { settle: 800 });
      await waitRow(api, 103, 'Succeeded');
      await api.point(row(api, 103), L('Úloha <b>#103</b> doběhla: <b>Succeeded</b>.', 'Job <b>#103</b> finished: <b>Succeeded</b>.'), C);
      await api.unhighlight();
    },
  },
  {
    id: 'background',
    title: L('Úloha z jiného systému', 'A job from another system'),
    async run(api) {
      const C = L('2 · Jiný systém', '2 · Another system');
      await api.caption(C, L('Úlohu může zařadit i jiný systém. <i>(Ve videu ji zařazujeme na pozadí.)</i>', 'Another system can queue a job too. <i>(Queued in the background for this video.)</i>'));
      await api.page.evaluate(() => window.demo.enqueue('Sync stock'));
      await waitRow(api, 104, 'Succeeded');
      await api.click(row(api, 104).locator('.detail'), { settle: 600 });
      await drawer(api).waitFor({ state: 'visible', timeout: 10000 });
      await api.point(drawer(api).locator('#drawer-body'), L('Detail ukáže <b>stav</b> a <b>počet pokusů</b>.', 'The detail shows the <b>status</b> and the <b>attempt count</b>.'), C);
      await api.unhighlight();
      await closeDrawer(api);
    },
  },
  {
    id: 'summary',
    title: L('Shrnutí', 'Summary'),
    async run(api) {
      await api.title(L('Jedna fronta, jeden přehled', 'One queue, one overview'), L('Stav každé úlohy na jednom místě', 'Every job status in one place'), 3000);
    },
  },
];
