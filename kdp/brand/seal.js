const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 4 });
  for (const n of ['red','navy','black']) { await p.goto('file://' + process.cwd() + '/seal-' + n + '.html'); await p.evaluate(() => document.fonts.ready);
    const el = await p.$('svg'); await el.screenshot({ path: 'series-seal-' + n + '.png', omitBackground: true }); }
  await b.close(); })();
