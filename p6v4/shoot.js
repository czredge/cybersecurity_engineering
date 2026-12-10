const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2 });
  for (const f of process.argv.slice(2)) { await p.goto('file://' + require('path').resolve(f)); await p.screenshot({ path: f.replace('.html', '.png'), fullPage: true }); }
  await b.close(); })();
