const EN = process.env.WALK_LANG === 'en';
const L = (cs, en) => (EN ? en : cs);
const C = L('Fronta úloh', 'Job queue');

const row = (api, id) => api.page.locator(`#jobs tr[data-id="${id}"]`);

export const scenes = [
  {
    id: 'setup',
    record: false,
    async run(api, { USER, PASS }) {
      const { page } = api;
      await page.locator('input[name=username]').fill(USER);
      await page.locator('input[name=password]').fill(PASS);
      await page.locator('button[type=submit]').click();
      await page.locator('#jobs').waitFor({ state: 'visible', timeout: 20000 });
      await page.evaluate(() => window.demo.reset());
      await api.moveTo(960, 420);
    },
  },
  {
    id: 'demo',
    title: C,
    async run(api) {
      await api.caption(C, L('Úlohu spustí tlačítko <b>Run job</b>.', 'The <b>Run job</b> button starts a job.'), { hold: 900 });
      await api.click(api.page.locator('#run'), { settle: 600, highlight: false });
      await api.caption(C, L('Stav se mění sám, až po <b>Succeeded</b>.', 'The status updates by itself, up to <b>Succeeded</b>.'), { hold: 600 });
      await row(api, 103).filter({ hasText: 'Succeeded' }).waitFor({ state: 'visible', timeout: 30000 });
      await api.caption(C, L('<b>Detail</b> ukáže stav a počet pokusů.', '<b>Detail</b> shows the status and the attempt count.'), { hold: 600 });
      await api.click(row(api, 103).locator('.detail'), { settle: 2500, highlight: false });
    },
  },
];
