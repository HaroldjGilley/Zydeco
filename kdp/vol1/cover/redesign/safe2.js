const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 828, height: 1080 } });
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(600);
  const r = await p.evaluate(() => { const PX = 96, W = 8.625*PX, H = 11.25*PX, out = [];
    for (const el of document.querySelectorAll('.abs')) { if (!el.innerText.trim()) continue;
      const range = document.createRange(); range.selectNodeContents(el); const bb = range.getBoundingClientRect();
      const m = Math.min(bb.left, bb.top, W - bb.right, H - bb.bottom) / PX - 0.125;  // inches inside trim
      out.push([el.innerText.slice(0, 30).replace(/\n/g,' '), +m.toFixed(2)]); }
    return out; });
  console.log(r.filter(x => x[1] < 0.375)); await b.close(); })();
