// Takes the pictures in screenshots/. It copies the apps to a temporary folder, moves them to ports of their own,
// fills them with sample data and stops them again, so apps that already run and their data stay as they are.
//
//   npm install playwright-core            in any folder, and Chrome has to be installed
//   node <here>/art/screenshots.mjs        from that folder; DOOM=<path> if doom is not on the path
import { spawn, execFileSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(join(process.cwd(), 'x.js'))('playwright-core');
const HOME = dirname(dirname(fileURLToPath(import.meta.url)));
const OUT = join(HOME, 'screenshots');
const DOOM = process.env.DOOM || 'doom';
const PASSWORD = 'correct horse battery';
const PORTS = { ledger: ['8081', '9481'], helpdesk: ['8082', '9482'], skies: ['8083', '9483'], watchtower: ['8085', '9484'] };
const SECRETS = { DOOM_SECRET_WATCH_PASSWORD: PASSWORD, DOOM_SECRET_TOKEN_KEY: 'only for these pictures, 32 letters' };
const work = mkdtempSync(join(tmpdir(), 'doom-apps-'));
const running = [];
rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });

async function start(app, ...more) {
  const folder = join(work, app), url = `http://localhost:${PORTS[app][1]}`;
  cpSync(join(HOME, app), folder, { recursive: true, filter: from => !/\.(db|doomed)/.test(from) });
  mkdirSync(join(folder, 'mail'));
  for (const name of ['Doomfile', 'src/main.doom']) {
    const file = join(folder, name);
    writeFileSync(file, readFileSync(file, 'utf8').replaceAll(...PORTS[app]));
  }
  execFileSync(DOOM, ['build'], { cwd: folder, stdio: 'pipe' });
  running.push(spawn(DOOM, ['run', `${app}.doomed`, '--db', `${app}.db`, ...more], { cwd: folder, stdio: 'ignore', env: { ...process.env, ...SECRETS } }));
  for (let i = 0; i < 100; i++) {
    try { await fetch(url, { redirect: 'manual' }); return { url, folder }; } catch { await new Promise(done => setTimeout(done, 50)); }
  }
  throw new Error(`${app} did not start`);
}

const browser = await chromium.launch({ channel: 'chrome' });
const desktop = { viewport: { width: 1180, height: 760 }, deviceScaleFactor: 2 };
const phone = { viewport: { width: 390, height: 760 }, deviceScaleFactor: 2 };

async function shot(page, name) {
  const { over, width } = await page.evaluate(() => ({ over: document.documentElement.scrollWidth, width: innerWidth }));
  if (over > width) throw new Error(`${name}: the page is ${over} wide in a window of ${width}`);
  await page.evaluate(() => { document.activeElement?.blur(); scrollTo(0, 0); });
  await page.mouse.move(0, 0);
  await page.waitForTimeout(400); // until a page that fades in is there
  await page.screenshot({ path: join(OUT, `${name}.png`) });
  console.log(name);
}
const press = (page, label) => page.click(`main button:text-is("${label}")`);
async function fill(page, fields, label) {
  for (const [name, value] of Object.entries(fields)) await page.fill(`main [name=${name}]`, value);
  await press(page, label);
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
  const { url, folder } = await start('ledger');
  const page = await browser.newPage(desktop);
  await page.goto(`${url}/join`);
  await fill(page, { name: 'ann', password: PASSWORD }, 'Open it');
  await page.waitForURL('**/login');
  await fill(page, { name: 'ann', password: PASSWORD }, 'Sign in');
  await page.waitForURL(`${url}/`);
  await page.goto(`${url}/details`);
  await fill(page, { name: 'Ann Lee, Design', address: '12 Mill Lane, 4021 Linz', bank: 'AT00 0000 0000 0000 0000' }, 'Save');
  await page.waitForFunction(() => document.querySelector('#toast').textContent);
  await page.goto(`${url}/customers`);
  const customers = [['Northwind Tea', 'hello@northwind.example'], ['Harbour Books', 'orders@harbour.example'], ["O'Neill & Sons", 'office@oneill.example']];
  for (const [name, email] of customers) {
    await fill(page, { name, email }, 'Add');
    await page.waitForSelector(`td:text-is("${name}")`);
  }
  const invoices = [
    ["O'Neill & Sons", 'Logo', '14', [['Logo with two drafts', '1', '780']]],
    ['Harbour Books', 'Catalogue 2027', '0', [['Layout per page', '64', '18.25']]],
    ['Northwind Tea', 'Website, December', '14', [['Design of the shop page', '1', '1850'], ['Hours of work', '14', '95.50'], ['Hosting, one year', '1', '144']]],
  ];
  for (const [customer, title, days, lines] of invoices) {
    await page.goto(`${url}/new`);
    await page.selectOption('select', { label: customer });
    await fill(page, { title, days }, 'Write it');
    await page.waitForURL('**/invoices/*');
    for (const [what, count, price] of lines) {
      await fill(page, { what, count, price }, 'Add the line');
      await page.waitForSelector(`tbody td:has-text("${what}")`);
    }
    if (title === 'Logo') {
      await press(page, 'Mark as paid');
      await page.click('dialog[open] button:text-is("Mark as paid")');
      await page.waitForSelector('.badge:text-is("paid")');
    }
  }
  await shot(page, 'ledger-invoice');
  await small(page, 'ledger-phone');
  await page.goto(url);
  await shot(page, 'ledger-home');
  // Nobody can write an invoice for last spring in the app, so the eleven months before come straight into its database.
  const db = new DatabaseSync(join(folder, 'ledger.db'));
  const { owner, customer } = db.prepare("SELECT owner, id AS customer FROM customers WHERE name = 'Northwind Tea'").get();
  [820, 1450, 1190, 2310, 1980, 2640, 1720, 960, 2890, 3120, 2480].forEach((amount, i) => {
    const now = new Date(), id = crypto.randomUUID(), day = Date.UTC(now.getFullYear(), now.getMonth() - 11 + i, 15);
    db.prepare('INSERT INTO invoices (id, owner, number, customer, title, issued, due, percent, paid) VALUES (?, ?, ?, ?, ?, ?, ?, 19, ?)').run(id, owner, `old-${i}`, customer, `Month ${i + 1}`, day, day, day);
    db.prepare('INSERT INTO lines (id, owner, invoice, what, count, cents) VALUES (?, ?, ?, ?, 1, ?)').run(crypto.randomUUID(), owner, id, 'Work', amount * 100);
  });
  db.close();
  await page.goto(`${url}/report`);
  await shot(page, 'ledger-report');
  await page.goto(`${url}/login/account`);
  await page.click('main a:text-is("Set up")');
  await press(page, 'Set up');
  await page.waitForSelector('main svg');
  await shot(page, 'ledger-codes');
}

// The link in the last mail to somebody. Mails go to a folder here, and to a mail server in earnest.
async function link(folder, to) {
  for (let i = 0; i < 50; i++) {
    const mails = existsSync(folder) ? readdirSync(folder).map(name => readFileSync(join(folder, name), 'latin1').replace(/=\r?\n/g, '').replaceAll('=3D', '=')) : [];
    const found = mails.filter(mail => mail.includes(to)).at(-1)?.match(/http:\/\/localhost\S+token=[0-9a-f]{64}/);
    if (found) return found[0];
    await new Promise(done => setTimeout(done, 200));
  }
  throw new Error(`no mail for ${to}`);
}

async function helpdesk() {
  const { url, folder } = await start('helpdesk', '--input', 'owner=ann@example.com', '--mail-folder', 'mail');
  const page = await browser.newPage(desktop);
  const open = async (name, subject, text, picture, photo) => {
    await page.goto(url);
    for (const [field, value] of Object.entries({ name, subject, text })) await page.fill(`main [name=${field}]`, value);
    if (picture) await shot(page, picture);
    if (photo) await page.setInputFiles('main [name=photo]', { name: 'screen.png', mimeType: 'image/png', buffer: photo });
    await press(page, 'Send');
    await page.waitForURL('**/tickets/*');
  };
  // What Tom sends along: a page that tells him to wait.
  const his = await browser.newPage({ viewport: { width: 640, height: 260 } });
  await his.setContent(`<body style="margin:0;display:grid;place-items:center;height:260px;background:#f2f3f5;font:15px 'Segoe UI',sans-serif">
    <div style="padding:28px 36px;background:#fff;border:1px solid #d5d8dd"><b style="font-size:19px">Shop: sign in</b><p style="color:#b3261e">Too many tries. Please wait a minute.</p><span style="padding:8px 18px;background:#33475b;color:#fff">Sign in</span></div>`);
  const photo = await his.screenshot();
  await his.close();
  await open('Mia', 'Invoice shows the wrong address', 'We moved in November. Could you change the address on our invoices?', 'helpdesk-new');
  await open('Eve', '<script>steal()</script>', "'); DROP TABLE tickets; -- <img src=x onerror=alert(1)>");
  await shot(page, 'helpdesk-attack');
  await open('Tom', 'Cannot sign in', 'It says that I have to wait. I typed my password wrong a few times.', null, photo);
  await page.goto(await link(join(folder, 'mail'), 'ann@example.com'));
  await fill(page, { new_password: PASSWORD, again_password: PASSWORD }, 'Save password');
  await page.waitForURL('**/login');
  await page.goto(`${url}/desk`);
  await fill(page, { name: 'ann@example.com', password: PASSWORD }, 'Sign in');
  await page.waitForURL('**/desk');
  await page.click('text=Cannot sign in');
  await page.waitForSelector('.say');
  await fill(page, { text: 'That is on purpose: after five wrong passwords the next try has to wait a minute. Please try again now.' }, 'Answer');
  await page.waitForSelector('.say.us');
  await page.goto(page.url());
  await shot(page, 'helpdesk-ticket');
  await small(page, 'helpdesk-phone');
  await page.goto(`${url}/desk`);
  await shot(page, 'helpdesk-desk');
}

async function skies() {
  const { url } = await start('skies');
  const page = await browser.newPage(desktop);
  await page.goto(url);
  await shot(page, 'skies-home');
  await page.goto(`${url}/?city=Lisbon`);
  if (!await page.locator('tbody tr').count()) throw new Error('the weather service did not answer');
  await shot(page, 'skies');
  await page.emulateMedia({ colorScheme: 'dark' });
  await shot(page, 'skies-night');
}

async function watchtower() {
  const { url } = await start('watchtower');
  const page = await browser.newPage(desktop);
  await page.goto(url);
  await fill(page, { name: 'watch', password: PASSWORD }, 'Sign in');
  await page.waitForSelector('main table a', { timeout: 20000 });
  await shot(page, 'watchtower');
  await small(page, 'watchtower-phone');
  await page.click('main table a');
  await page.waitForSelector('main form');
  await shot(page, 'watchtower-suspect');
}

try {
  await Promise.all([ledger(), helpdesk(), skies(), watchtower()]);
} finally {
  await browser.close();
  for (const app of running) app.kill();
  await new Promise(done => setTimeout(done, 300));
  rmSync(work, { recursive: true, force: true, maxRetries: 5 });
}
