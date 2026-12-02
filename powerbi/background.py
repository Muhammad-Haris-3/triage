"""Draw the page background (sidebar, KPI frames, tile titles) for the Power BI dashboard.
Visuals sit on top with transparent backgrounds. Run: python powerbi/background.py
Layout in 1280x720 canvas units, drawn at 2x. Use the @2x file in an Image visual (Fit).
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
BG, SIDE, CARD, LINE = "#F4F7F8", "#0B3340", "#FFFFFF", "#DFE7EA"
TEXT, MUTED, BLUE, RED = "#0F2A33", "#5F7178", "#0891B2", "#DC2626"
FONT, BOLD, EMOJI = "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/seguiemj.ttf"
f = lambda path, size: ImageFont.truetype(path, size * S)

KPI_X = [216, 428, 640, 852, 1064]            # 5 cards, 200 wide, y 80-168; value at (x+60, 110, 132, 48)
KPIS = [("🤖", "#7C3AED", "Model catches (top 200)"), ("🔢", "#0891B2", "Prior admissions rule"),
        ("📈", "#C98A0B", "Lift over the rule"), ("📏", "#64748B", "Lift range (95%)"),
        ("📉", "#DC2626", "Lost by adding diagnosis")]
TILES = {"A": (216, 180, 340, 524), "C": (568, 180, 360, 524),
         "B": (940, 180, 324, 256), "D": (940, 448, 324, 256)}
TITLES = {"A": "Patients caught in the top 200 · line = rule",
          "C": "Patients caught as capacity grows",
          "B": "Better AUC, fewer patients reached",
          "D": "The baseline decides the headline (lift)"}


def box(d, x, y, w, h, fill=CARD, r=12, outline=LINE):
    d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill, outline=outline, width=S)


def tint(color, k=0.15):
    c = Image.new("RGB", (1, 1), color).getpixel((0, 0))
    return "#%02x%02x%02x" % tuple(int(a * k + 255 * (1 - k)) for a in c)


im = Image.new("RGB", (1280 * S, 720 * S), BG)
glow = Image.new("RGB", im.size, BG)
ImageDraw.Draw(glow).ellipse([860 * S, -300 * S, 1460 * S, 220 * S], fill="#CFEFF5")
im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(120 * S)), 0.9)
d = ImageDraw.Draw(im)

# Sidebar: brand, nav, finding card, footer.
d.rectangle([0, 0, 196 * S, 720 * S], fill=SIDE)
box(d, 20, 22, 36, 36, fill=BLUE, r=10, outline=None)
d.text((38 * S, 40 * S), "🏥", font=f(EMOJI, 17), embedded_color=True, anchor="mm")
d.text((66 * S, 24 * S), "Triage", font=f(BOLD, 17), fill="#FFFFFF")
d.text((66 * S, 45 * S), "Readmission follow-up", font=f(FONT, 10), fill="#9CC3CC")
d.text((20 * S, 96 * S), "DASHBOARD", font=f(BOLD, 9), fill="#9CC3CC")
box(d, 12, 116, 172, 36, fill="#164A59", r=10, outline=None)
d.rectangle([12 * S, 124 * S, 15 * S, 144 * S], fill=BLUE)
d.text((36 * S, 134 * S), "📋", font=f(EMOJI, 13), embedded_color=True, anchor="mm")
d.text((54 * S, 134 * S), "Model vs a Rule", font=f(BOLD, 12), fill="#FFFFFF", anchor="lm")
box(d, 12, 444, 172, 260, fill="#124452", r=12, outline="#1F5C6C")
d.text((24 * S, 458 * S), "THE FINDING", font=f(BOLD, 9), fill="#67E8F9")
d.text((24 * S, 476 * S), "A follow-up team can call\n200 discharged patients.\nA model picks 94 who come\nback within 30 days.\nSorting by prior admissions\npicks 88.9. Lift 1.06x, and\nthe range includes 1.0:\nnot clearly better.",
       font=f(FONT, 10), fill="#FFFFFF", spacing=4 * S)
d.text((24 * S, 628 * S), "Outcome: back within 30 days\nTest set: 19,765 discharges\nUCI diabetes data, 1999-2008\nBuilt by Muhammad Haris",
       font=f(FONT, 9), fill="#9CC3CC", spacing=3 * S)

# Header.
d.text((216 * S, 16 * S), "Does a Model Beat Counting Past Admissions?", font=f(BOLD, 20), fill=TEXT)
d.text((216 * S, 44 * S), "Choosing which discharged diabetes patients to call, on 19,765 held-out discharges with 2,295 readmissions",
       font=f(FONT, 11), fill=MUTED)

for x, (icon, color, label) in zip(KPI_X, KPIS):
    box(d, x, 80, 200, 88)
    box(d, x + 12, 104, 38, 38, fill=tint(color), r=10, outline=color)
    d.rounded_rectangle([(x + 12) * S, 162 * S, (x + 188) * S, 164 * S], S, fill=color)
    d.text(((x + 31) * S, 123 * S), icon, font=f(EMOJI, 17), embedded_color=True, anchor="mm")
    d.text(((x + 60) * S, 92 * S), label, font=f(FONT, 10), fill=MUTED)

for key, (x, y, w, h) in TILES.items():
    box(d, x, y, w, h)
    d.text(((x + 16) * S, (y + 12) * S), TITLES[key], font=f(BOLD, 12), fill=TEXT)

im.save("powerbi/bg_triage@2x.png", dpi=(192, 192))
im.resize((1280, 720), Image.LANCZOS).save("powerbi/bg_triage.png", dpi=(96, 96))
print("ok")
