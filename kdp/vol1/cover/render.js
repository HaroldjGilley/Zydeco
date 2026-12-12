const { chromium } = require("playwright");
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1684, height: 1080 } });
  await p.goto("file://" + __dirname + "/cover.html"); await p.evaluate(() => document.fonts.ready);
  await p.waitForFunction(() => window.__n === 4, null, { timeout: 20000 }); await p.waitForTimeout(500);
  await p.pdf({ path: __dirname + "/cover.pdf", width: "17.5608in", height: "11.25in", printBackground: true, preferCSSPageSize: true });
  await b.close(); })();
