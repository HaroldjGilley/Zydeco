# Builds interior.html for "Memories of Home" Vol. 1 in the bestseller format.
# Usage: python3 make_html.py <order.json> <photos dir> <out.html>
import json, sys, html
order = json.load(open(sys.argv[1])); PH = sys.argv[2]; OUT = sys.argv[3]
caps = sorted(order["captions"].items())
import os
POV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pov.json")))
E = lambda s: html.escape(s, quote=False)  # no &#x27; entities: num() would split their digits
def num(s):  # Atkinson's zero is slashed; set digits in Fraunces
    import re
    return re.sub(r"(\d+)", r'<span class="num">\1</span>', s)

pages = []
def page(cls, body): pages.append(f'<section class="page {cls}">{body}</section>')
def blank(): page("blank", "")

# ---- front matter ----
page("title", """
  <div class="kick"><i></i>MEMORIES OF<i></i></div>
  <div class="big">HOME</div>
  <div class="s1">A Large-Print Coloring Book for Seniors</div>
  <div class="s2">Main Street &amp; Hometown, <span class="num">1930</span>s–’<span class="num">40</span>s</div>
  <div class="s3">POSTCARDS FROM YESTERDAY · VOLUME <span class="num">1</span></div>
  <div class="tart"><img src="d3/25.png"></div>
  <div class="t4">JUNE HOLLIS</div>
  <div class="pub"><span>MOONBEAM MANUSCRIPTS LLC</span></div>""")
ISBN = order.get("isbn") or "[from KDP]"  # "omit" leaves the line out (KDP allows it); the proof check stops the build on the placeholder
ISBN_LINE = "" if ISBN == "omit" else f"<p>ISBN {num(E(ISBN))} (paperback)</p>"
page("copy ed", f"""<div class="hd">Copyright</div>
  <p>Copyright © <span class="num">2026</span> June Hollis<br>All rights reserved.</p>
  {ISBN_LINE}
  <p><i>Memories of Home</i> is Volume <span class="num">1</span> of the <i>Postcards from Yesterday</i> series.<br>Published by Moonbeam Manuscripts LLC.</p>
  <div class="sh">About the photographs</div>
  <p>These photographs were taken from <span class="num">1936</span> to <span class="num">1943</span> and are held in the Library of Congress Farm Security Administration/Office of War Information Photograph Collection. The Library of Congress lists no known restrictions on them. Full credits begin on page <span class="num">135</span>.</p>
  <div class="sh">About the coloring pages</div>
  <p>The coloring pages were drawn from those photographs with the help of AI and simplified into large, easy shapes.</p>
  <div class="sh">About this book</div>
  <p>This book is an activity for enjoyment and conversation. It is not a medical product.</p>""")
page("owner", """
  <div class="h1">This Book Belongs To</div>
  <div class="fill big"></div>
  <svg class="heart" viewBox="0 0 100 90"><path d="M50 84 C20 62 4 46 4 27 C4 13 15 4 28 4 C38 4 46 10 50 18 C54 10 62 4 72 4 C85 4 96 13 96 27 C96 46 80 62 50 84 Z" fill="none" stroke="#111" stroke-width="3.2"/><path d="M50 70 C28 54 17 43 17 29 C17 21 23 16 30 16 C38 16 44 22 50 31 C56 22 62 16 70 16 C77 16 83 21 83 29 C83 43 72 54 50 70 Z" fill="none" stroke="#111" stroke-width="3.2"/></svg>
  <div class="lbl">Given with love by</div><div class="fill"></div>
  <div class="lbl">Date</div><div class="fill short"></div>""")
blank()
how = [("Look at the photo", "Each scene starts with a real photograph. Read the title aloud and look at it together."),
       ("Talk about it", "Use the three conversation starters on the photo page. Share a memory of your own. Invite, don’t quiz."),
       ("Color the page", "Turn to the big, bold drawing of the same scene. There are no wrong colors. Each coloring page has a blank back. If you use markers, test them first and place a scrap sheet behind the page."),
       ("Write it down", "After each picture there is a memory page. Write down the names, places and stories that come up."),
       ("Go gently", "Fifteen or twenty minutes is plenty. If they tire, stop. The book will be here another day.")]
page("how ed", '<div class="hd">How to Use This Book</div><div class="gq">A quick guide for caregivers</div>' + "".join(f'<div class="sh">{E(h)}</div><p>{E(t)}</p>' for h, t in how))
blank()
page("try", '<div class="h1">Try Your Colors</div><p class="sub">Try your pencils, crayons or markers in these big boxes first.</p><div class="dots">' + '<i></i>' * 6 + "</div>")
blank()
def lettering(words, cls):
    page("letter " + cls, f"""<svg viewBox="0 0 730 950" class="lsvg">
      <g class="deco">
        <circle cx="90" cy="95" r="34"/><circle cx="90" cy="95" r="13"/>
        <circle cx="640" cy="95" r="34"/><circle cx="640" cy="95" r="13"/>
        <path d="M365 40 l17 36 40 5 -29 28 7 40 -35 -19 -35 19 7 -40 -29 -28 40 -5z"/>
        <path d="M225 80 l11 23 25 3 -18 18 4 25 -22 -12 -22 12 4 -25 -18 -18 25 -3z"/>
        <path d="M505 80 l11 23 25 3 -18 18 4 25 -22 -12 -22 12 4 -25 -18 -18 25 -3z"/>
      </g>
      {''.join(f'<text x="365" y="{y}" class="lw" data-max="{mx}">{w}</text>' for w, y, mx in (zip(words, (335, 500, 665), [175]*3) if len(words) == 3 else zip(words, (390, 630), [230]*2)))}
      <g class="deco" transform="translate(0,{30 if len(words) == 3 else 0})">
        {''.join(f'<g transform="translate({x},{y})">' + ''.join(f'<ellipse cx="0" cy="-34" rx="17" ry="30" transform="rotate({a})"/>' for a in range(0,360,45)) + '<circle r="20"/></g>' for x,y in [(120,760),(365,700),(610,760)])}
        <path d="M120 800 C118 850 122 880 120 940 M365 740 C362 820 368 870 365 940 M610 800 C612 850 608 880 610 940"/>
        <path d="M120 880 c-40 -20 -70 -10 -85 10 c30 15 60 12 85 -10z M365 860 c40 -25 75 -15 90 8 c-30 18 -65 15 -90 -8z M365 900 c-40 -20 -70 -10 -85 10 c30 15 60 12 85 -10z M610 880 c40 -20 70 -10 85 10 c-30 15 -60 12 -85 -10z"/>
        <circle cx="240" cy="820" r="22"/><circle cx="490" cy="820" r="22"/><circle cx="240" cy="820" r="8"/><circle cx="490" cy="820" r="8"/>
      </g></svg>""")
    blank()
page("color", '<img src="d3/W.png">')
blank()

# ---- 30 scenes: memory page (for the scene before), photo page, coloring page, blank back ----
def memory(title, sub):
    lines = "".join("<div class='ln'></div>" for _ in range(11))
    return f"""<div class="h1">{title}</div><p class="sub">{sub}</p>{lines}
      <div class="sig"><span>Colored by</span><div class="fill"></div><span>Date</span><div class="fill short"></div></div>"""
hometown = ["I grew up in", "Our main street was called", "My favorite store was", "On Saturdays we would", "A sound or smell I remember"]
for k, (f, c) in enumerate(caps, 1):
    if k == 1:
        page("memory hometown", '<div class="h1">My Hometown</div><p class="sub">Fill in what you can. There are no wrong answers.</p>'
             + "".join(f'<div class="q">{E(q)}</div><div class="fill"></div><div class="fill"></div>' for q in hometown))
    else:
        pf, pc = caps[k - 2]
        page("memory", memory("Your Memories", f"{E(pc['name'])} &nbsp;·&nbsp; {num(E(pc['relation']))}<br>Write down a story, a name or a place it brought to mind."))
    pos = POV.get(f[:2] + "p", "b")
    page("photo", f"""<img class="bg" src="p3/{f[:2]}.jpg">
      <div class="tbox {'top' if pos == 't' else ''}"><div class="pt">{E(c['name'])}</div><div class="pr">{num(E(c['relation']))}</div>
      <div class="talk"><b>Things to talk about together</b><ul>{''.join(f'<li>{num(E(p))}</li>' for p in c['prompts'])}</ul></div></div>""")
    page("color", f'<img src="d3/{k:02d}.png">')
    blank()
lf, lc = caps[-1]
page("memory", memory("Your Memories", f"{E(lc['name'])} &nbsp;·&nbsp; {num(E(lc['relation']))}<br>Write down a story, a name or a place it brought to mind."))
blank()
page("color", '<img src="d3/G.png">')  # closing page, same bold style
blank()
# back matter (4 pages) is appended from backmatter.py by the build step

css = open(__file__.replace("make_html.py", "interior.css")).read()
open(OUT, "w").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body>{"".join(pages)}</body></html>')
print(len(pages), "pages (+4 back matter)")
