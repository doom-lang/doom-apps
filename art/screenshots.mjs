// Takes the pictures in screenshots/. It copies the apps to a temporary folder, moves them to ports of their own,
// fills them with sample data and stops them again, so apps that already run and their data stay as they are.
//
//   npm install playwright-core            in any folder, and Chrome has to be installed
//   node <here>/art/screenshots.mjs        from that folder; DOOM=<path> if doom is not on the path
import { spawn, execFileSync } from 'node:child_process';
import { cpSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const { chromium } = createRequire(join(process.cwd(), 'x.js'))('playwright-core');
const HOME = dirname(dirname(fileURLToPath(import.meta.url)));
const OUT = join(HOME, 'screenshots');
const DOOM = process.env.DOOM || 'doom';
const PASSWORD = 'correct horse battery';
const PORTS = { ledger: ['8081', '18081'], helpdesk: ['8082', '18082'], skies: ['8083', '18083'] };
const work = mkdtempSync(join(tmpdir(), 'doom-apps-'));
const running = [];
mkdirSync(OUT, { recursive: true });

function copy(app) {
  const folder = join(work, app);
  cpSync(join(HOME, app), folder, { recursive: true, filter: from => !/\.(db|doomed)/.test(from) });
  if (PORTS[app]) for (const name of ['Doomfile', 'src/main.doom']) {
    const file = join(folder, name);
    writeFileSync(file, readFileSync(file, 'utf8').replaceAll(...PORTS[app]));
  }
  execFileSync(DOOM, ['build'], { cwd: folder, stdio: 'pipe' });
  return folder;
}

async function start(app) {
  const folder = copy(app), url = `http://localhost:${PORTS[app][1]}`;
  running.push(spawn(DOOM, ['run', `${app}.doomed`, '--db', `${app}.db`], { cwd: folder, stdio: 'ignore', env: { ...process.env, DOOM_SECRET_STAFF_PASSWORD: PASSWORD } }));
  for (let i = 0; i < 100; i++) {
    try { await fetch(url, { redirect: 'manual' }); return url; } catch { await new Promise(done => setTimeout(done, 50)); }
  }
  throw new Error(`${app} did not start`);
}

const browser = await chromium.launch({ channel: 'chrome' });
const desktop = { viewport: { width: 1180, height: 760 }, deviceScaleFactor: 2 };
const phone = { viewport: { width: 390, height: 760 }, deviceScaleFactor: 2 };

async function shot(page, name) {
  const { over, width } = await page.evaluate(() => ({ over: document.documentElement.scrollWidth, width: innerWidth }));
  if (over > width) throw new Error(`${name}: the page is ${over} wide in a window of ${width}`);
  await page.evaluate(() => document.activeElement?.blur());
  await page.mouse.move(0, 0);
  await page.screenshot({ path: join(OUT, `${name}.png`) });
  console.log(name);
}
async function fill(page, fields, button = 'main button') {
  for (const [name, value] of Object.entries(fields)) await page.fill(`main [name=${name}]`, value);
  await page.click(button);
}
// The same page on a small screen, with the same session.
async function small(page, name) {
  const context = await browser.newContext({ ...phone, storageState: await page.context().storageState() });
  const other = await context.newPage();
  await other.goto(page.url());
  await shot(other, name);
  await context.close();
}

async function ledger() {
  const url = await start('ledger');
  const page = await browser.newPage(desktop);
  await page.goto(`${url}/join`);
  await fill(page, { name: 'ann', password: PASSWORD });
  await page.fill('[name=name]', 'ann');
  await page.fill('[name=password]', PASSWORD);
  await shot(page, 'ledger-login');
  await page.click('main button');
  const customers = [['Northwind Tea', 'hello@northwind.example'], ['Harbour Books', 'orders@harbour.example'], ["O'Neill & Sons", 'office@oneill.example']];
  for (const [name, email] of customers) { await page.goto(`${url}/customers`); await fill(page, { name, email }); }
  const invoices = [
    ["O'Neill & Sons", 'Logo', [['Logo with two drafts', '1', '780']]],
    ['Harbour Books', 'Catalogue 2027', [['Layout per page', '64', '18.25']]],
    ['Northwind Tea', 'Website, December', [['Design of the shop page', '1', '1850'], ['Hours of work', '14', '95.50'], ['Hosting, one year', '1', '144']]],
  ];
  for (const [customer, title, lines] of invoices) {
    await page.goto(`${url}/new`);
    await page.selectOption('select', { label: customer });
    await fill(page, { title });
    for (const [what, amount, price] of lines) await fill(page, { what, amount, price }, 'main form.f button');
    if (title === 'Logo') await page.click('form[action$=paid] button');
  }
  await shot(page, 'ledger-invoice');
  await small(page, 'ledger-phone');
  await page.goto(url);
  await shot(page, 'ledger-home');
}

async function helpdesk() {
  const url = await start('helpdesk');
  const page = await browser.newPage(desktop);
  const open = async (name, subject, text, picture) => {
    await page.goto(url);
    for (const [field, value] of Object.entries({ name, subject, text })) await page.fill(`[name=${field}]`, value);
    if (picture) await shot(page, picture);
    await page.click('main button');
  };
  await open('Mia', 'Invoice shows the wrong address', 'We moved in November. Could you change the address on our invoices?', 'helpdesk-new');
  await open('Eve', '<script>steal()</script>', "'); DROP TABLE tickets; -- <img src=x onerror=alert(1)>");
  await shot(page, 'helpdesk-attack');
  await open('Tom', 'Cannot sign in', 'It says that I have to wait. I typed my password wrong a few times.');
  await page.goto(`${url}/desk`);
  await fill(page, { name: 'staff', password: PASSWORD });
  await page.click('text=Cannot sign in');
  await fill(page, { text: 'That is on purpose: after five wrong passwords the next try has to wait a minute. Please try again now.' }, 'form.f button');
  await shot(page, 'helpdesk-ticket');
  await page.goto(`${url}/desk`);
  await shot(page, 'helpdesk-desk');
}

async function skies() {
  const url = await start('skies');
  const page = await browser.newPage(desktop);
  await page.goto(url);
  await shot(page, 'skies-home');
  await page.goto(`${url}/?city=Lisbon`);
  if (!await page.locator('tbody tr').count()) throw new Error('the weather service did not answer');
  await shot(page, 'skies');
}

async function watchtower() {
  const folder = copy('watchtower');
  execFileSync(DOOM, ['run', 'watchtower.doomed', '--input', 'file=access.log'], { cwd: folder, stdio: 'pipe' });
  const page = await browser.newPage(desktop);
  await page.goto(pathToFileURL(join(folder, 'out', 'report.html')).href);
  await shot(page, 'watchtower');
}

try {
  await Promise.all([ledger(), helpdesk(), skies(), watchtower()]);
} finally {
  await browser.close();
  for (const app of running) app.kill();
  await new Promise(done => setTimeout(done, 300));
  rmSync(work, { recursive: true, force: true, maxRetries: 5 });
}
