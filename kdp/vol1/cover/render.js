const { chromium } = require("playwright");
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1684, height: 1080 } });
  await p.goto("file://" + __dirname + "/cover.html"); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => Promise.all([...document.images].map(i => i.decode()))); await p.waitForTimeout(400);
  await p.pdf({ path: __dirname + "/cover.pdf", width: "17.5608in", height: "11.25in", printBackground: true, preferCSSPageSize: true });
  await b.close(); })();
