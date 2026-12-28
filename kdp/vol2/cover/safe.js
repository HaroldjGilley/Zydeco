const { chromium } = require("playwright");
(async () => { const b = await chromium.launch(); const p = await b.newPage();
  await p.goto("file://" + __dirname + "/cover.html"); await p.evaluate(() => document.fonts.ready); await p.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
  const r = await p.evaluate(() => { const IN = 96, W = 17.5608 * IN, H = 11.25 * IN, out = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) { const t = walker.currentNode; if (!t.textContent.trim() || t.parentElement.closest("svg[width=\"0\"]")) continue; const rg = document.createRange(); rg.selectNodeContents(t);
      for (const q of rg.getClientRects()) { const m = Math.min(q.left, q.top, W - q.right, H - q.bottom) / IN;
        // spine edges: text near x = 8.625 or 8.9133 in must keep 0.0625 in clear of the spine folds
        out.push({ t: t.textContent.trim().slice(0, 30), m: +m.toFixed(3) }); } }
    return out.sort((a, b) => a.m - b.m).slice(0, 5); });
  console.log(r); await b.close(); })();
