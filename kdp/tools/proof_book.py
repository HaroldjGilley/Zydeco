# Proof check for a KDP book: run before every delivery (see .claude/skills/kdp-proof).
# Usage: python3 proof_book.py <book dir with order.json + sources.json> <interior.pdf> [cover.pdf] [--out report.md]
#
# Machine checks, each reported PASS / WARN / FAIL:
#   leaks        HTML entities, template braces, None/undefined/TODO, placeholders such as "[from KDP]"
#   spelling     hunspell en_US on every word, minus the book's own names (captions, sources, proof.words)
#   names        banned names absent (order.json proof.banned); author and publisher present where required
#   captions     each photo page and memory page matches order.json; year and place agree with the LOC record
#   credits      every caption appears in the credits with the right LOC number
#   page refs    "page N" points at the page that holds what the sentence names
#   claims       "between YYYY and YYYY" equals the earliest and latest photo; counts ("30 real/historic photos",
#                "three conversation starters") equal the real counts
#   era          every way the book writes its date range, so they can be made the same
#   typography   doubled words, double spaces, prompts without end punctuation
#   images       every image in each PDF is at least 300 ppi (pdfimages -list)
# It also writes <out>.pages.txt, the full text of every page, for the word-by-word read in the skill.
import json, re, subprocess, sys, os, collections
import pymupdf

args = [a for a in sys.argv[1:] if not a.startswith("--")]
out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "proof-report.md"
if "--out" in sys.argv: args.remove(out)
book, interior = args[0], args[1]
cover = args[2] if len(args) > 2 else None
order = json.load(open(os.path.join(book, "order.json")))
srcs = json.load(open(os.path.join(book, "sources.json")))
proof = order.get("proof", {})
results = []  # (status, check, detail)
def add(st, ck, d): results.append((st, ck, d))

def line_text(chars, d=(1, 0)):
    # rebuild a line from glyph positions, so letter-spaced capitals ("J U N E") read as words;
    # real space characters always count as breaks
    cs = []; brk = False
    for c in chars:
        if not c["c"].strip(): brk = True; continue
        cs.append((c, brk)); brk = False
    if not cs: return ""
    size = max(c["size"] for c, _ in cs)
    def span(c):  # extent of a glyph along the line direction (handles rotated spine text)
        x0, y0, x1, y1 = c["bbox"]; pr = [x * d[0] + y * d[1] for x in (x0, x1) for y in (y0, y1)]
        return min(pr), max(pr)
    gaps = [span(b)[0] - span(a)[1] for (a, _), (b, _) in zip(cs, cs[1:])]
    med = sorted(gaps)[len(gaps) // 2] if gaps else 0
    spaced = med > 0.08 * size  # a letter-spaced line
    out = cs[0][0]["c"]
    for g, (c, b) in zip(gaps, cs[1:]):
        gap_break = spaced and g > med * 1.8 + 0.05 * size
        if spaced: b = gap_break  # spacing inserted by the PDF between spaced letters is not a word break
        out += (" " if b or g < -size else "") + c["c"]
    return out
def pages(pdf):
    res = []
    for p in pymupdf.open(pdf):
        lines = []
        for b in p.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                chars = [dict(ch, size=sp["size"]) for sp in l["spans"] for ch in sp["chars"]]
                lines.append(line_text(chars, l.get("dir", (1, 0))))
        res.append("\n".join(x for x in lines if x))
    return res
def flat(t): return re.sub(r"\s+", " ", t).strip()
P = pages(interior); C = pages(cover) if cover else []
with open(out.replace(".md", "") + ".pages.txt", "w") as f:
    for i, t in enumerate(P, 1): f.write(f"=== INTERIOR PAGE {i} ===\n{t.strip()}\n")
    for i, t in enumerate(C, 1): f.write(f"=== COVER {i} ===\n{t.strip()}\n")
ALL = [(f"p{i}", t) for i, t in enumerate(P, 1)] + [(f"cover", t) for t in C]

# leaks
bad = re.compile(r"&#?\w+;|\{|\}|\bNone\b|\bundefined\b|\bTODO\b|\bNaN\b|\[from KDP\]|lorem", re.I)
hits = [(w, m.group(0)) for w, t in ALL for m in bad.finditer(t)]
add("FAIL" if hits else "PASS", "leaks", "; ".join(f"{w}: {h}" for w, h in hits[:20]) or "none")
if order.get("isbn") == "omit":
    add("FAIL" if any("ISBN" in t for w, t in ALL if not w.startswith("cover")) else "PASS", "isbn", "line left out on purpose (KDP does not require it on the copyright page)")
elif not order.get("isbn"): add("FAIL", "isbn", "order.json has no isbn: the copyright page shows a placeholder")

# spelling
caps = order["captions"]
known = set()
for c in caps.values():
    known |= set(re.findall(r"[A-Za-z']+", c["name"] + " " + c["relation"]))
for x in srcs.values():
    known |= set(re.findall(r"[A-Za-z']+", x.get("title", "") + " " + x.get("photographer", "")))
known |= set(proof.get("words", [])) | set(re.findall(r"[A-Za-z']+", " ".join(str(order.get(k, "")) for k in ("author", "brand"))))
known = {k.lower() for k in known}
words = collections.defaultdict(set)
for w, t in ALL:
    for m in re.findall(r"[A-Za-z][A-Za-z’']*[A-Za-z]|[A-Za-z]", t.replace("’", "'")):
        words[m.strip("'")].add(w)
cand = [x for x in words if x.lower() not in known and len(x) > 1]
r = subprocess.run(["hunspell", "-d", "en_US", "-l"], input="\n".join(cand), capture_output=True, text=True)
miss = sorted(set(r.stdout.split()) - {""})
miss = [m for m in miss if not re.fullmatch(r"[A-Z]{2,}", m) or m.lower() not in known]
add("WARN" if miss else "PASS", "spelling", "; ".join(f"{m} ({','.join(sorted(words[m]))[:40]})" for m in miss) or "none")

# names
for b in proof.get("banned", []):
    w = [n for n, t in ALL if b.lower() in flat(t).lower()]
    if w: add("FAIL", "names", f"'{b}' still on {', '.join(w)}")
for need, where in [(order.get("author"), "author"), (order.get("brand"), "publisher")]:
    if not need: continue
    have = [n for n, t in ALL if need.lower() in flat(t).lower()]
    title_ok = "p1" in have; copy_ok = "p2" in have
    cov_ok = (not cover) or ("cover" in have) or need.lower().replace(" llc", "") in " ".join(flat(t).lower() for t in C)
    st = "PASS" if title_ok and copy_ok and cov_ok else "FAIL"
    add(st, "names", f"{where} '{need}': title page {title_ok}, copyright {copy_ok}, cover {cov_ok}")

# captions + LOC record
txt = [flat(t) for t in P]
def find(s, start=0):
    return [i for i in range(start, len(txt)) if s in txt[i]]
years = []
for f, c in sorted(caps.items()):
    key = str(int(re.match(r"\d+-(\d+)", f).group(1))); x = srcs[key]
    y = x.get("date", "")[:4]; years.append(int(y)) if y.isdigit() else None
    rel = c["relation"].replace("·", "·")
    cy = re.search(r"(18|19|20)\d\d", rel)
    if cy and y and cy.group(0) != y: add("FAIL", "captions", f"{c['name']}: caption year {cy.group(0)}, LOC date {y}")
    place = re.sub(r"\s*·.*", "", rel).replace("Near ", "")
    town = place.split(",")[0].replace("4-H Fair", "").strip()
    if town and town.lower() not in x.get("title", "").lower():
        add("WARN", "captions", f"{c['name']}: '{town}' not in LOC title \"{x.get('title','')[:90]}\"")
    ph = [i for i in find(c["name"]) if "Things to talk about" in txt[i]]
    if not ph: add("FAIL", "captions", f"{c['name']}: no photo page found"); continue
    t = txt[ph[0]]
    for p in c["prompts"]:
        if flat(p) not in t: add("FAIL", "captions", f"{c['name']}: prompt not printed as written: {p}")
        if not re.search(r"[.?!”\"]$", p.strip()): add("WARN", "typography", f"{c['name']}: prompt has no end punctuation: {p}")
    mem = [i for i in find(c["name"]) if "Your Memories" in txt[i]]
    if not mem: add("FAIL", "captions", f"{c['name']}: no memory page")
    elif flat(c["relation"]) not in txt[mem[0]]: add("FAIL", "captions", f"{c['name']}: memory page place/year differs")
    lc = x["id"].rstrip("/").split("/")[-1]
    if not any(c["name"] in s and lc in s for s in txt): add("FAIL", "credits", f"{c['name']}: no credit line with LC {lc}")
add("PASS", "captions", f"{len(caps)} captions compared with photo pages, memory pages, credits and LOC records")

# page references
for i, t in enumerate(txt, 1):
    for m in re.finditer(r"(\w+) (?:begins?|starts?|is|are|appears?) on page (\d+)", t):
        n = int(m.group(2)); what = m.group(1).lower().rstrip("s")
        ok = n <= len(txt) and what[:6] in txt[n - 1].lower()
        add("PASS" if ok else "FAIL", "page refs", f"page {i} says '{m.group(0)}' -> page {n} {'holds' if ok else 'does not hold'} '{what}'")

# claims
for w, t in ALL:
    for m in re.finditer(r"(?:between|from) (\d{4}) (?:and|to) (\d{4})", flat(t)):
        ok = years and (int(m.group(1)), int(m.group(2))) == (min(years), max(years))
        add("PASS" if ok else "FAIL", "claims", f"{w}: '{m.group(0)}' vs photos {min(years)}–{max(years)}")
    for m in re.finditer(r"\b(\d+) (?:real |historic |big, bold |nostalgic )?(photographs|photos|pages to color|pages|scenes)\b", flat(t)):
        ok = int(m.group(1)) == len(caps)
        add("PASS" if ok else "FAIL", "claims", f"{w}: '{m.group(0)}' vs {len(caps)} scenes")
NUM = {"two": 2, "three": 3, "four": 4, "five": 5}
for w, t in ALL:
    for m in re.finditer(r"\b(two|three|four|five) conversation starters", flat(t)):
        counts = {len(c["prompts"]) for c in caps.values()}
        add("PASS" if counts == {NUM[m.group(1)]} else "FAIL", "claims", f"{w}: '{m.group(0)}' vs prompt counts {sorted(counts)}")

# era strings
era = collections.defaultdict(set)
for w, t in ALL:
    for m in re.finditer(r"19\d0s?\s*(?:–|-|and)\s*[’']?(?:19)?\d0s|19\d0\s*–\s*\d\d\b", flat(t)):
        era[m.group(0)].add(w)
add("WARN" if len({re.sub(r"\W|and|19", "", e) for e in era}) > 1 else "PASS", "era",
    "; ".join(f"'{e}' on {', '.join(sorted(v))[:60]}" for e, v in era.items()))

# typography
for w, t in ALL:
    for m in (m for line in t.splitlines() for m in re.finditer(r"\b(\w+) +\1\b", line, re.I)):
        if m.group(1).lower() not in ("home", "good", "old", "days"):  # repeated display lettering
            add("WARN", "typography", f"{w}: doubled word '{m.group(0)}'")

# images
for pdf in [interior] + ([cover] if cover else []):
    r = subprocess.run(["pdfimages", "-list", pdf], capture_output=True, text=True).stdout.splitlines()[2:]
    low = [l.split() for l in r if l.split() and min(int(l.split()[12]), int(l.split()[13])) < 300]
    add("FAIL" if low else "PASS", "images", f"{os.path.basename(pdf)}: {len(r)} images, {len(low)} under 300 ppi")

order_ = {"FAIL": 0, "WARN": 1, "PASS": 2}
results.sort(key=lambda r: order_[r[0]])
with open(out, "w") as f:
    n = collections.Counter(r[0] for r in results)
    f.write(f"# Proof report\n\n{n['FAIL']} FAIL · {n['WARN']} WARN · {n['PASS']} PASS\n\n")
    for st, ck, d in results: f.write(f"- **{st}** {ck}: {d}\n")
print(open(out).read())
sys.exit(1 if n["FAIL"] else 0)
