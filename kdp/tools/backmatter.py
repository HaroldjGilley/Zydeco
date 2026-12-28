# Usage: python3 backmatter.py <order.json> <sources.json> <width_pt> <height_pt> <out.pdf>
# Back pages (4): about the photographs with the first credits, two more credit pages (16 pt),
# a "favorite memories" writing page; with order.json "promo": true, an order page and a blank page too.
import json, sys, re
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing, STATE_DEFAULTS
STATE_DEFAULTS["fontName"] = "Helv"
from reportlab.graphics import renderPDF
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
# The series fonts (SIL OFL): Atkinson Hyperlegible for text, Fraunces for headings and numbers.
_F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "")
for n, f in [("Helv", "AtkinsonHyperlegible-Regular"), ("Helv-Bold", "AtkinsonHyperlegible-Bold"),
             ("Helv-Italic", "Fraunces-Italic"), ("Head", "Fraunces-Black")]: pdfmetrics.registerFont(TTFont(n, _F + f + ".ttf"))
order = json.load(open(sys.argv[1])); cand = json.load(open(sys.argv[2]))
W, H = float(sys.argv[3]), float(sys.argv[4]); out = sys.argv[5]
c = canvas.Canvas(out, pagesize=(W, H), initialFontName="Helv", initialFontSize=12)
SHOP = "https://buy.stripe.com/9B66oGdFKbRIeNz5iD7Re00"
M = 0.85 * 72  # generous margin, clear of the gutter and trim
def heading(t, y): c.setFont("Head", 30); c.drawCentredString(W / 2, y, t); return y - 40
NUM = "Num"; pdfmetrics.registerFont(TTFont(NUM, _F + "Fraunces-Regular.ttf"))
def line(x, y, t, font, size, center=False):
    """Draw one line with every digit in Fraunces, as in the rest of the book."""
    runs = [(r, NUM if r[0].isdigit() else font) for r in re.findall(r"\d+|\D+", t)]
    w = sum(pdfmetrics.stringWidth(r, f, size) for r, f in runs)
    if center: x -= w / 2
    for r, f in runs: c.setFont(f, size); c.drawString(x, y, r); x += pdfmetrics.stringWidth(r, f, size)
def para(t, y, size=14, lead=1.35, font="Helv"):
    for l in simpleSplit(t, font, size, W - 2 * M): line(M, y, l, font, size); y -= size * lead
    return y - size * 0.5
def cap(s): return " ".join(w.capitalize() if not w.isupper() else w for w in s.split())
# credits
entries = []
for f, v in order["captions"].items():
    i = int(re.match(r"\d+-(\d+)", f).group(1)); x = cand[i] if isinstance(cand, list) else cand[str(i)]
    last, _, first = x["photographer"].partition(", ")
    m = re.match(r"(.*?),?\s+(jr\.?|sr\.?)$", first, re.I)  # "collier, john jr." -> John Collier Jr.
    first, sfx = (m.group(1), " " + m.group(2).capitalize()) if m else (first, "")
    entries.append((v["name"], v["relation"], (cap(first + " " + last) + sfx).strip(), x["id"].rstrip("/").split("/")[-1]))
y = heading("About the Photographs", H - M - 20)
y = para(f"These photographs were taken from {order.get('years', '1936 to 1943')} and are held in the Library of Congress Farm Security Administration/Office of War Information Photograph Collection. The Library of Congress lists no known restrictions on them. The coloring pages were made with the help of AI, most of them drawn from these photographs.", y, 16, lead=1.3)
y = para("Photograph credits (title, place and year · photographer · Library of Congress number):", y, 16, font="Helv-Bold")
def credits(rows, y):
    for n, (name, rel, ph, lccn) in rows:
        line(M, y, f"{n}. {name}", "Helv-Bold", 16)
        y = para(f"{rel}  ·  {ph}  ·  LC\u00a0{lccn}", y - 21, 16, lead=1.25) - 6
    return y
# credits at 16 pt: the first page holds the intro, then two full pages
k1 = 6
credits(list(enumerate(entries, 1))[:k1], y)
rest = list(enumerate(entries, 1))[k1:]; k2 = (len(rest) + 1) // 2
for part in (rest[:k2], rest[k2:]):
    c.showPage(); credits(part, heading("Photograph Credits (continued)", H - M - 20))
c.showPage()
# the custom-book order page is off unless order.json sets "promo": true
if order.get("promo"):
    y = heading("Make One From Your Own Family Photos", H - M - 30)
    y = para("Loved this book? We can make one just like it from your family's own pictures: parents, grandchildren, the old house, a wedding day, a favorite pet. Every photo sits beside its own large-print coloring page, with your loved one's name on the cover.", y - 10, 15)
    y = para("Send us 10 to 30 photos from your phone. We draw the pages, you approve a proof, and you receive a ready-to-print PDF of your family's own book.", y, 15)
    w = qr.QrCodeWidget(SHOP); b = w.getBounds()
    d = Drawing(200, 200, transform=[200 / (b[2] - b[0]), 0, 0, 200 / (b[3] - b[1]), 0, 0]); d.add(w)
    renderPDF.draw(d, c, (W - 200) / 2, y - 220)
    c.setFont("Helv-Bold", 15); c.drawCentredString(W / 2, y - 245, "Scan with your phone's camera to order")
    c.setFont("Helv", 12); c.drawCentredString(W / 2, y - 268, SHOP.replace("https://", ""))
    c.setFont("Helv-Italic", 12); c.drawCentredString(W / 2, M, f"{order['title']} · June Hollis")
    c.showPage()

# favorite memories page
y = heading("Our Favorite Memories", H - M - 20)
y = para("Write down the stories that came up while you colored together.", y, 16)
c.setLineWidth(0.8)
while y > M + 10: y -= 34; c.line(M, y, W - M, y)
c.showPage()
if order.get("promo"): c.showPage()  # blank last page keeps the page count even
c.save()
