#!/usr/bin/env node
// Memory Lane order builder: turns one order folder into a finished book, with no clicking.
//
//   node orders/build-book.js <order-folder>
//
// The order folder holds:
//   order.json   what the customer asked for (see orders/order.example.json)
//   photos/      their photos (JPEG, PNG, WEBP or iPhone HEIC), in the order they should appear
// and gets:
//   out/<title>-interior.pdf, out/<title>-cover.pdf   print-ready files (300 DPI), for Lulu
//   out/<title>-home-print.pdf                         the customer's copy: 200 DPI, under 9.5 MB (split into parts if needed)
//   out/proof-cover.png, out/proof-spread-N.png        small previews for the approval check
//   out/drawings-N.json                                every AI drawing (under 8 MB a file), so a rebuild is free
//   out/report.json                                    what happened: pages, drawings, problems
//
// It runs the real app (memory-coloring-studio.html) in headless Chromium. The AI artist
// reaches OpenAI with curl, reading the key from <order-folder>/.home/.memory-lane-studio/openai-auth.txt.
// Set OPENAI_API_KEY to write that file; in a Claude cloud session the network proxy adds the key itself.
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http"), cp = require("child_process");

const ROOT = path.resolve(__dirname, ".."), dir = path.resolve(process.argv[2] || "");
if (!process.argv[2] || !fs.existsSync(path.join(dir, "order.json"))) { console.error("usage: node orders/build-book.js <order-folder with order.json and photos/>"); process.exit(2); }
const order = JSON.parse(fs.readFileSync(path.join(dir, "order.json"), "utf8"));
const OUT = path.join(dir, "out"), HOME = path.join(dir, ".home"), PH = path.join(dir, "photos");
fs.mkdirSync(OUT, { recursive: true }); fs.mkdirSync(path.join(HOME, ".memory-lane-studio"), { recursive: true });
const keyFile = path.join(HOME, ".memory-lane-studio", "openai-auth.txt");
fs.writeFileSync(keyFile, "Authorization: Bearer " + (process.env.OPENAI_API_KEY || "proxy-injected") + "\n", { mode: 0o600 });
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

// photos: iPhone HEIC and other formats become JPEG first (ImageMagick), turned the right way up
const IMG = /\.(jpe?g|png|webp)$/i, OTHER = /\.(heic|heif|tiff?|bmp|gif)$/i;
const conv = path.join(OUT, "converted"); fs.mkdirSync(conv, { recursive: true });
const names = fs.readdirSync(PH).filter(f => IMG.test(f) || OTHER.test(f)).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
const photos = [];
for (const f of names) {
  let src = path.join(PH, f);
  // very large scans (over 4000 px) are scaled down first: they print no sharper and can crash the browser
  const dim = cp.spawnSync("identify", ["-format", "%w %h", src + "[0]"], { encoding: "utf8" }).stdout || "";
  const big = Math.max(...dim.split(" ").map(Number).filter(Boolean), 0) > 4000;
  if (OTHER.test(f) || big) { const dst = path.join(conv, f.replace(/\.[^.]+$/, ".jpg"));
    if (!fs.existsSync(dst)) { const r = cp.spawnSync("convert", [src + "[0]", "-auto-orient", "-resize", "4000x4000>", "-quality", "93", dst]); if (r.status !== 0) { log("could not read", f); continue; } }
    src = dst; }
  photos.push({ name: f, file: src });
}
if (!photos.length) { console.error("no photos in " + PH); process.exit(3); }
log(photos.length, "photos");

const CT = { ".wasm": "application/wasm", ".html": "text/html; charset=utf-8", ".js": "application/javascript", ".json": "application/json" };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split("?")[0]));
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "content-type": CT[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });

(async () => {
  await new Promise(r => srv.listen(0, "127.0.0.1", r)); const port = srv.address().port;
  const browser = await chromium.launch({ args: ["--js-flags=--max-old-space-size=8192"] }); const ctx = await browser.newContext({ viewport: { width: 1400, height: 900 } }); const p = await ctx.newPage();
  const problems = []; p.on("pageerror", e => problems.push("page error: " + e.message)); p.on("crash", () => log("browser page crashed (out of memory?)"));
  // the app's desktop bridge, played by this script: files under .home, curl for OpenAI
  const fx = a => a.replace(/^~[\/\\]/, HOME + "/");
  await p.exposeFunction("__spawn", (cmd, args) => new Promise(res => { if (cmd !== "curl" && cmd !== "curl.exe") return res({ code: 1, o: "", e: "not allowed" });
    const c = cp.spawn("curl", args); let o = "", e = ""; c.stdout.on("data", d => o += d); c.stderr.on("data", d => e += d); c.on("close", code => res({ code, o, e })); }));
  await p.exposeFunction("__fs", (op, a, data) => { a = fx(a); if (!path.resolve(a).startsWith(HOME)) throw new Error("outside the order folder");
    if (op === "write") { fs.writeFileSync(a, data.bin ? Buffer.from(data.data, "base64") : data.data); return true; }
    if (op === "exists") return fs.existsSync(a); if (op === "mkdir") { fs.mkdirSync(a, { recursive: true }); return true; } if (op === "rm") { fs.rmSync(a, { force: true }); return true; } });
  await p.exposeFunction("__save", (name, b64) => { fs.writeFileSync(path.join(OUT, path.basename(name)), Buffer.from(b64, "base64")); return true; });
  await p.exposeFunction("__photo", i => fs.readFileSync(photos[i].file).toString("base64"));
  await p.addInitScript(HOME => {
    const toB64 = u => { let s = ""; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
    const desk = { install: { state: async () => "installed" }, app: { dock: { setIcon: async () => {} } },
      permissions: { state: async () => "granted", request: async () => ({ "full-access": "granted" }), manage: async () => {} },
      os: { platform: async () => "linux", homedir: async () => HOME },
      fs: { writeFile: (pth, data) => window.__fs("write", pth, typeof data === "string" ? { data } : { bin: 1, data: toB64(data) }), exists: pth => window.__fs("exists", pth), mkdir: pth => window.__fs("mkdir", pth), rm: pth => window.__fs("rm", pth) },
      childProcess: { spawn(cmd, args) { const L = { out: [], err: [], close: [], error: [] };
        window.__spawn(cmd, args).then(r => { L.out.forEach(f => f(r.o)); L.err.forEach(f => r.e && f(r.e)); L.close.forEach(f => f(r.code, null)); });
        return { stdout: { on: (e, f) => L.out.push(f) }, stderr: { on: (e, f) => L.err.push(f) }, on: (e, f) => (L[e] || []).push(f), stdin: { write: async () => {}, end: async () => {} } }; } } };
    window.claude = { use: async n => n === "desktop" ? desk : null };
  }, HOME);
  await p.goto(`http://127.0.0.1:${port}/memory-coloring-studio.html`);
  await p.waitForFunction(() => typeof state !== "undefined" && typeof makeInteriorPdf === "function" && !!window.jspdf, null, { timeout: 60000 });
  await p.waitForTimeout(1500);

  // drawings from an earlier build of this order (drawings-N.json, or an older project.json) are reused, not paid for again
  const prevFiles = fs.readdirSync(OUT).filter(f => /^drawings-\d+\.json$/.test(f) || f === "project.json");
  const prev = prevFiles.length ? JSON.stringify({ pages: [], drawings: Object.assign({}, ...prevFiles.map(f => { try { return JSON.parse(fs.readFileSync(path.join(OUT, f), "utf8")).drawings || {}; } catch (e) { return {}; } })) }) : null;
  const setup = await p.evaluate(async ({ order, n, names, prev }) => {
    const b64ToFile = (b64, name) => { const bin = atob(b64), u = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i); return new File([u], name, { type: /png$/i.test(name) ? "image/png" : /webp$/i.test(name) ? "image/webp" : "image/jpeg" }); };
    state = defaultState(); state.pages = [];
    const B = state.book, o = order;
    if (o.lang in LANG) { B.lang = o.lang; state.cover.blurb = LANG[o.lang].blurb; }
    // retail editions: replace any of the book's built-in wording (back-cover points, guide tips, badge, tagline...)
    if (o.text) Object.assign(LANG[B.lang], o.text);
    if (o.blurb) state.cover.blurb = o.blurb;
    if (o.extras) Object.assign(B.extras, o.extras);
    B.title = o.title || B.title; B.subtitle = o.subtitle ?? LANG[B.lang].subtitle ?? B.subtitle;
    B.forName = o.forName || ""; B.fromName = o.fromName || "";
    if (o.layout) B.layout = o.layout; if (o.trim) B.trim = o.trim; if (o.stage) B.stage = o.stage;
    if (o.theme in THEMES) state.cover.theme = o.theme; if (o.brand) state.cover.brand = o.brand; if (o.badge === false) state.cover.badge = false;
    if (o.coverStyle) state.cover.style = o.coverStyle;
    const caps = o.captions || {};
    for (let i = 0; i < n; i++) { const img = await fileToDataURL(b64ToFile(await __photo(i), names[i])); const pg = newPage(img); const c = caps[names[i]];
      if (c) { pg.name = c.name || ""; pg.caption = c.caption || ""; pg.relation = c.relation || ""; if (c.prompts) pg.prompts = [].concat(c.prompts).join("\n"); } state.pages.push(pg); }
    // blank pages at the very end, to be overprinted later (credits, an ad page); the cover's spine counts them
    if (o.extraBackPages > 0) { const base = buildSeq; buildSeq = () => { const s = base(); for (let i = 0; i < o.extraBackPages; i++) s.push({ kind: "blank" }); if (s.length % 2) s.push({ kind: "blank" }); return s; }; }
    const cov = o.coverPhoto && names.indexOf(o.coverPhoto); state.cover.photoId = state.pages[cov >= 0 ? cov : 0].id;
    let reused = 0;
    if (prev) { try { const old = JSON.parse(prev); reused = await importDrawings(old);
      // keep the sharpened copies from last time, matched by the photo they came from
      const byHash = new Map(); for (const op of old.pages || []) if (op.artSrc && op.sharp) byHash.set(op.artSrc, op);
      for (const pg of state.pages) { const h = artHash(pg), op = byHash.get(h); if (op) { pg.img = op.img; pg.artSrc = h; pg.sharp = op.sharp; pg.imgKey = uid(); } } } catch (e) {} }
    refreshAll?.(); await rdRefresh();
    return { pages: state.pages.length, reused, canCall: RD.canCall, access: RD.access, keyState: RD.keyState };
  }, { order, n: photos.length, names: photos.map(x => x.name), prev });
  log("setup", JSON.stringify(setup));

  // 1. sharpen small photos to 300 DPI
  if (order.sharpen !== false) { const n = await p.evaluate(() => srSharpenAll().catch(e => "error: " + (e.message || e))); log("sharpened", n); }
  // 2. the AI artist draws every page (three at a time, about a minute each)
  const t0 = Date.now();
  const tick = setInterval(async () => { try { log("drawing…", await p.evaluate(() => `${rdWarm.done || 0} of ${rdWarm.total || "?"} done, ${rdWarm.failed || 0} failed`)); } catch (e) {} }, 60000);
  await p.evaluate(async () => { await rdWarm(++warmTok); });
  clearInterval(tick);
  const draw = await p.evaluate(async () => { const all = state.pages.flatMap(pg => [pg, ...(pg.img2 && pg.kind === "thennow" ? [second(pg)] : [])]).filter(x => x.img);
    const missing = []; for (const [i, x] of all.entries()) if (!(await rdStored(x))) missing.push({ photo: i + 1, why: RD.fail.get(rdKey(x)) || "not drawn" });
    return { total: all.length, missing, note: RD.note || "" }; });
  log("drawings", draw.total - draw.missing.length, "of", draw.total, "in", Math.round((Date.now() - t0) / 1000) + "s");
  draw.missing.forEach(m => problems.push(`photo ${m.photo} (${photos[m.photo - 1]?.name}): ${m.why}`));

  // 3. save the project with its drawings right away, so nothing is paid for twice
  // drawings-N.json: every AI drawing, in files under 8 MB each (small enough to keep in Drive)
  await p.evaluate(async () => { let part = {}, size = 0, n = 0; const flush = async () => { if (!size) return; n++;
      await __save(`drawings-${n}.json`, btoa(JSON.stringify({ drawings: part }))); part = {}; size = 0; };
    for (const pg of state.pages) for (const sp of [pg, ...(pg.img2 ? [second(pg)] : [])]) { if (!sp.img) continue; const d = await rdStored(sp); if (!d?.png) continue;
      const v = { png: bytesToB64(d.png), at: d.at }; if (size + v.png.length > 8e6) await flush(); part[rdKey(sp)] = v; size += v.png.length; }
    await flush(); });

  const report = { order: path.basename(dir), builtAt: new Date().toISOString(), photos: photos.map(x => x.name), drawings: { total: draw.total, ready: draw.total - draw.missing.length }, problems, files: [] };
  if (draw.missing.length && !order.allowBuiltIn) {
    report.status = "needs-attention"; fs.writeFileSync(path.join(OUT, "report.json"), JSON.stringify(report, null, 2));
    log("not exported: some photos have no AI drawing. See report.json"); await browser.close(); srv.close(); process.exit(4);
  }
  // 4. print files and the small proof pictures
  const files = await p.evaluate(async () => { const toB64 = async bl => { const u = new Uint8Array(await bl.arrayBuffer()); let s = ""; for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000)); return btoa(s); };
    const out = [], seq = buildSeq();
    const a = await makeInteriorPdf(); await __save(slug() + "-interior.pdf", await toB64(a)); out.push(slug() + "-interior.pdf");
    const c = await makeCoverPdf(); await __save(slug() + "-cover.pdf", await toB64(c)); out.push(slug() + "-cover.pdf");
    // the copy customers get: sized for home printers and for uploading (each file under 9.5 MB)
    const LIMIT = 9.5e6; let home = null, used = null;
    for (const t of [{ dpi: 200, q: 0.85 }, { dpi: 200, q: 0.72 }, { dpi: 170, q: 0.7 }]) { home = await makeInteriorPdf(null, t); used = t; if (home.size <= LIMIT) break; }
    if (home.size <= LIMIT) { await __save(slug() + "-home-print.pdf", await toB64(home)); out.push(slug() + "-home-print.pdf"); }
    else { // too big even so: split into parts of whole spreads
      const parts = Math.ceil(home.size / (LIMIT * 0.9)), per = Math.ceil(seq.length / parts / 2) * 2;
      for (let k = 0, f = 0; f < seq.length; k++, f += per) { const part = await makeInteriorPdf(null, { ...used, from: f, to: f + per });
        const nm = `${slug()}-home-print-part-${k + 1}-of-${Math.ceil(seq.length / per)}.pdf`; await __save(nm, await toB64(part)); out.push(nm); } }
    const cv = document.createElement("canvas"); await renderCover(cv, 60, seq, false); await __save("proof-cover.png", cv.toDataURL("image/png").split(",")[1]); out.push("proof-cover.png");
    return { files: out, pages: seq.length, dpi: state.pages.map(pg => photoDpi(pg)) }; });
  report.files = files.files; report.interiorPages = files.pages;
  const low = files.dpi.map((d, i) => [d, i]).filter(([d]) => d && d < 250); low.forEach(([d, i]) => problems.push(`photo ${i + 1} (${photos[i].name}) prints at only ${Math.round(d)} DPI`));
  report.status = problems.length ? "built-with-warnings" : "ready-for-approval";
  fs.writeFileSync(path.join(OUT, "report.json"), JSON.stringify(report, null, 2));
  log(report.status, files.pages, "interior pages", problems.length ? "| " + problems.join(" | ") : "");
  await browser.close(); srv.close();
})().catch(e => { console.error(e); srv.close(); process.exit(1); });
