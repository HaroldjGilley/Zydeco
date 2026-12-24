# Usage: python3 backmatter.py <order.json> <sources.json> <width_pt> <height_pt> <out.pdf>
# Back pages: photo credits (2), a "favorite memories" writing page, then either the
# custom-book order page (order.json "promo": true) or a blank page.
import json, sys, re
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing, STATE_DEFAULTS
STATE_DEFAULTS["fontName"] = "Helv"
from reportlab.graphics import renderPDF
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
_L = "/usr/share/fonts/truetype/liberation/LiberationSans-"
for n, f in [("Helv", "Regular"), ("Helv-Bold", "Bold"), ("Helv-Italic", "Italic")]: pdfmetrics.registerFont(TTFont(n, _L + f + ".ttf"))
order = json.load(open(sys.argv[1])); cand = json.load(open(sys.argv[2]))
W, H = float(sys.argv[3]), float(sys.argv[4]); out = sys.argv[5]
c = canvas.Canvas(out, pagesize=(W, H), initialFontName="Helv", initialFontSize=12)
SHOP = "https://buy.stripe.com/9B66oGdFKbRIeNz5iD7Re00"
M = 0.85 * 72  # generous margin, clear of the gutter and trim
def heading(t, y): c.setFont("Helv-Bold", 26); c.drawCentredString(W / 2, y, t); return y - 40
def para(t, y, size=14, lead=1.35, font="Helv"):
    c.setFont(font, size)
    for l in simpleSplit(t, font, size, W - 2 * M): c.drawString(M, y, l); y -= size * lead
    return y - size * 0.5
def cap(s): return " ".join(w.capitalize() if not w.isupper() else w for w in s.split())
# credits
entries = []
for f, v in order["captions"].items():
    i = int(re.match(r"\d+-(\d+)", f).group(1)); x = cand[i] if isinstance(cand, list) else cand[str(i)]
    last, _, first = x["photographer"].partition(", ")
    entries.append((v["name"], v["relation"], cap(first + " " + last).strip(), x["id"].rstrip("/").split("/")[-1]))
y = heading("About the Photographs", H - M - 20)
y = para("Every photograph in this book was taken between 1936 and 1943 by photographers of the U.S. Farm Security Administration and Office of War Information, who traveled the country recording everyday American life. The originals are kept at the Library of Congress, Prints & Photographs Division, FSA/OWI Collection, and have no known restrictions on use. The coloring pages were drawn from these photographs with the help of AI, simplified into large, easy shapes.", y, 14)
y = para("Photograph credits (title, place and year · photographer · Library of Congress number):", y, 12, font="Helv-Bold")
half = (len(entries) + 1) // 2
def credits(rows, y):
    for n, (name, rel, ph, lccn) in rows:
        c.setFont("Helv-Bold", 12); c.drawString(M, y, f"{n}. {name}")
        c.setFont("Helv", 12); c.drawString(M + 18, y - 15, f"{rel}  ·  {ph}  ·  LC {lccn}"); y -= 35
    return y
credits(list(enumerate(entries, 1))[:13], y)
c.showPage()
y = heading("Photograph Credits (continued)", H - M - 20)
credits(list(enumerate(entries, 1))[13:], y)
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
    c.setFont("Helv-Italic", 12); c.drawCentredString(W / 2, M, "Memories of Home · June Hollis")
    c.showPage()

# favorite memories page
y = heading("Our Favorite Memories", H - M - 20)
y = para("Write down the stories that came up while you colored together.", y, 16)
c.setLineWidth(0.8)
while y > M + 10: y -= 34; c.line(M, y, W - M, y)
c.showPage()
if not order.get("promo"): c.showPage()  # blank last page keeps the page count even
c.save()
