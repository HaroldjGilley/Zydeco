const { chromium } = require("playwright");
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto("file://" + __dirname + "/interior.html", { waitUntil: "load", timeout: 120000 }); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => { for (const t of document.querySelectorAll(".lw")) { let fs = +t.dataset.max || 230; t.style.fontSize = fs + "px";
    while (t.getBBox().width > 660 && fs > 60) { fs -= 4; t.style.fontSize = fs + "px"; } } });
  const bad = await p.evaluate(() => [...document.querySelectorAll(".page")].map((e, i) => [i + 1, e.scrollHeight > e.clientHeight + 1]).filter(x => x[1]).map(x => x[0]));
  console.log("overflowing pages:", bad);
  await p.pdf({ path: __dirname + "/body.pdf", width: "8.625in", height: "11.25in", printBackground: true, preferCSSPageSize: true, timeout: 0 });
  await b.close(); })();
