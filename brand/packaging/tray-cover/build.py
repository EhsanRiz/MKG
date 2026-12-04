#!/usr/bin/env python3
"""Generate the MKG 30-egg tray cover artwork, one SVG per grade.

Units are millimetres. The artboard is the 300 x 300 mm top face of a
standard 30-egg tray plus 3 mm bleed on every side (306 x 306 mm).
Run:  python3 build.py        -> writes svg/mkg-tray-cover-<grade>.svg
Then: node render.js          -> writes pdf/ and png/ from the SVGs
"""
from pathlib import Path

TRIM, BLEED = 300, 3
SIZE = TRIM + 2 * BLEED

BG, INK, GOLD = "#f3f2f2", "#201f1d", "#b68235"
GOLD_400, GOLD_700 = "#e1ad66", "#7d5411"
WHITE = "#fbfaf8"

# Grade colours — the only large colour fields on the pack, so a shelf
# reads by colour first. Each passes 4.5:1 with the near-white text on it.
GRADES = [
    dict(key="small",  name="Small",  code="S", weight="33 – 43 g per egg", colour="#5b7656"),
    dict(key="medium", name="Medium", code="M", weight="43 – 51 g per egg", colour="#a14f34"),
    dict(key="large",  name="Large",  code="L", weight="51 – 59 g per egg", colour="#2f5d7c"),
    dict(key="jumbo",  name="Jumbo",  code="J", weight="66 g and over per egg",    colour="#2d2b2b"),
]

# Typical values for whole raw hen's egg, per 100 g. Confirm with the
# Lesotho labelling authority / a lab before the first print run.
NUTRITION = [
    ("Energy", "602 kJ"),
    ("Protein", "12.6 g"),
    ("Carbohydrate", "0.7 g"),
    ("  of which sugars", "0.4 g"),
    ("Total fat", "9.5 g"),
    ("  of which saturated", "3.1 g"),
    ("Cholesterol", "372 mg"),
    ("Dietary fibre", "0 g"),
    ("Sodium", "142 mg"),
]

HEN = ("M4 30L16 24C16 17 20 10 24 16C26 9 31 9 33 16C36 12 42 13 42 20C46 26 46 32 46 38C58 35 70 37 80 46"
       "C86 34 96 20 108 12C100 24 96 32 95 40C104 42 110 46 114 54C108 62 104 70 98 78C86 88 56 92 34 86"
       "C24 82 20 74 20 64C20 52 18 44 17 38C17 36 16 35 16 34ZM29.6 25a2.6 2.6 0 11-5.2 0 2.6 2.6 0 015.2 0z")

# Full-size EAN-13 (GS1 100 % magnification), quiet zones included.
BC_W, BC_H = 37.29, 25.93
BC_X, BC_Y = 237 + (45 - BC_W) / 2, 262 + (34 - BC_H) / 2

PHONE, WEB, EMAIL = "+266 6288 9999", "mkgeggs.com", "phakisi@mkgeggs.com"

DISPLAY = "Cormorant Garamond, Garamond, serif"
BODY = "Lora, Georgia, serif"

# Highland ridge that divides the light top from the grade-colour field.
RIDGE = [(-3, 188), (24, 178), (48, 184), (78, 166), (104, 176), (132, 160),
         (160, 171), (190, 151), (214, 163), (240, 147), (266, 159), (303, 149)]


def ridge_path(dy=0.0, close=True):
    pts = " L".join(f"{x} {y + dy}" for x, y in RIDGE)
    d = f"M{pts}"
    if close:
        d += " L303 303 L-3 303 Z"
    return d


def t(x, y, s, size, family=BODY, fill=INK, anchor="start", ls=0, weight=400, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
            f'letter-spacing="{ls}" {extra}>{s}</text>')


def logo(x, y, scale):
    """Primary MKG mark (egg outline broken by the wordmark)."""
    return f'''
  <g transform="translate({x} {y}) scale({scale})">
    <path d="M160 4C212 4 282 92 282 196C282 274 227 332 160 332C93 332 38 274 38 196C38 92 108 4 160 4Z"
          fill="none" stroke="{GOLD}" stroke-width="3" mask="url(#logo-break)"/>
    {t(160, 236, "MKG", 140, DISPLAY, INK, "middle", 2.8)}
    {t(160, 276, "EGG FARM", 12, BODY, INK, "middle", 3.1)}
    {t(160, 298, "MOKHOTLONG · LESOTHO", 9, BODY, GOLD, "middle", 1.8)}
  </g>'''


def nutrition_panel(x, y, w):
    row_h = 7.2
    h = 22 + row_h * len(NUTRITION) + 2
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="{WHITE}" stroke="{GOLD}" stroke-width="0.5"/>',
           t(x + 5, y + 9, "NUTRITIONAL INFORMATION", 3.4, BODY, INK, ls=0.6, weight=600),
           t(x + 5, y + 15.5, "Typical values per 100 g", 3.2, BODY, GOLD_700, extra='font-style="italic"'),
           f'<line x1="{x + 5}" y1="{y + 19}" x2="{x + w - 5}" y2="{y + 19}" stroke="{INK}" stroke-width="0.6"/>']
    ry = y + 19
    for i, (label, val) in enumerate(NUTRITION):
        base = ry + row_h * (i + 1) - 2.2
        indent = label.startswith("  ")
        out.append(t(x + (9 if indent else 5), base, label.strip(), 3.3, BODY, INK))
        out.append(t(x + w - 5, base, val, 3.3, BODY, INK, "end",
                     extra='font-feature-settings="\'tnum\'"'))
        if i < len(NUTRITION) - 1:
            out.append(f'<line x1="{x + 5}" y1="{ry + row_h * (i + 1)}" x2="{x + w - 5}" '
                       f'y2="{ry + row_h * (i + 1)}" stroke="{INK}" stroke-opacity="0.16" stroke-width="0.3"/>')
    return "\n  ".join(out), h


def cover(g):
    c = g["colour"]
    accent = GOLD_400  # gold on any dark grade field
    nut, nut_h = nutrition_panel(172, 18, 110)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}mm" height="{SIZE}mm" viewBox="0 0 {SIZE} {SIZE}">
<title>MKG Egg Farm — 30 {g["name"]} Eggs tray cover</title>
<style>@import url("https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500&amp;family=Lora:ital,wght@0,400;0,500;0,600;1,400&amp;display=swap");</style>
<defs>
  <mask id="logo-break" maskUnits="userSpaceOnUse" x="0" y="0" width="320" height="340">
    <rect width="320" height="340" fill="#fff"/>
    <rect x="-10" y="132" width="340" height="110" fill="#000"/>
  </mask>
</defs>
<rect width="{SIZE}" height="{SIZE}" fill="{BG}"/>
<g transform="translate({BLEED} {BLEED})">

  <!-- ── Top: brand + promise ───────────────────────── -->
  {logo(10, 12, 0.26)}
  {t(22, 118, "Eggs from the", 12.5, DISPLAY)}
  {t(22, 132, "roof of Africa.", 12.5, DISPLAY)}
  <line x1="22" y1="138.5" x2="52" y2="138.5" stroke="{GOLD}" stroke-width="0.6"/>
  {t(22, 146, "Collected daily, graded by hand and packed", 3.6, BODY, INK)}
  {t(22, 151.5, "fresh in the Mokhotlong highlands.", 3.6, BODY, INK)}

  <!-- nutrition -->
  {nut}

  <!-- ── Grade field: highland ridge in the grade colour ── -->
  <path d="{ridge_path(-6, close=False)}" fill="none" stroke="{GOLD}" stroke-width="0.8" stroke-linejoin="round"/>
  <path d="{ridge_path()}" fill="{c}"/>

  <!-- the MKG hen, sitting on the highest peak -->
  <g transform="translate(222 117.5) scale(0.3)">
    <path d="{HEN}" fill="{GOLD_700}" fill-rule="evenodd"/>
  </g>

  {t(20, 236, "30", 66, DISPLAY, WHITE, ls=-1)}
  {t(93, 222, g["name"], 30, DISPLAY, WHITE)}
  {t(94, 242, "EGGS  ·  TRAY OF 30", 4.6, BODY, accent, ls=1.4)}
  {t(94, 252, g["weight"], 4.6, BODY, WHITE, extra='font-feature-settings="\'tnum\'"')}

  <!-- grade badge -->
  <circle cx="252" cy="214" r="23" fill="none" stroke="{accent}" stroke-width="1"/>
  <circle cx="252" cy="214" r="20" fill="none" stroke="{accent}" stroke-width="0.35"/>
  {t(252, 222, g["code"], 24, DISPLAY, WHITE, "middle")}
  {t(252, 201.5, "GRADE", 2.8, BODY, accent, "middle", 1)}

  <line x1="22" y1="258" x2="282" y2="258" stroke="{accent}" stroke-width="0.4" stroke-opacity="0.7"/>

  <!-- ── Footer: contacts, storage, date + barcode boxes ── -->
  {t(22, 268, f"{PHONE}   ·   {WEB}   ·   {EMAIL}", 3.5, BODY, WHITE, extra='font-feature-settings="\'tnum\'"')}
  {t(22, 274.5, "MKG Egg Farm, Mokhotlong, Lesotho  ·  Product of Lesotho", 3.3, BODY, WHITE)}
  {t(22, 281, "Keep cool and dry, ideally refrigerated below 5 °C.", 3.3, BODY, WHITE, extra='font-style="italic"')}
  {t(22, 286.5, "Cook until white and yolk are firm.", 3.3, BODY, WHITE, extra='font-style="italic"')}

  <rect x="180" y="262" width="51" height="34" rx="1.2" fill="{WHITE}"/>
  {t(184, 270, "PACKED", 2.6, BODY, INK, ls=0.6)}
  <line x1="184" y1="277" x2="227" y2="277" stroke="{INK}" stroke-opacity="0.25" stroke-width="0.3"/>
  {t(184, 284.5, "BEST BEFORE", 2.6, BODY, INK, ls=0.6)}
  <line x1="184" y1="291.5" x2="227" y2="291.5" stroke="{INK}" stroke-opacity="0.25" stroke-width="0.3"/>

  <!-- Barcode panel: holds a full-size (100 %) EAN-13, 37.29 x 25.93 mm incl. quiet zones -->
  <rect x="237" y="262" width="45" height="34" rx="1.2" fill="{WHITE}"/>
  <rect x="{BC_X}" y="{BC_Y}" width="{BC_W}" height="{BC_H}" fill="none" stroke="{INK}" stroke-opacity="0.35" stroke-width="0.3" stroke-dasharray="1.2 1"/>
  {t(259.5, 278, "EAN-13 barcode", 3, BODY, INK, "middle", extra='fill-opacity="0.55"')}
  {t(259.5, 282.5, "100 % · 37.3 × 25.9 mm", 2.4, BODY, INK, "middle", extra='fill-opacity="0.55"')}
</g>
</svg>
'''


def main():
    out = Path(__file__).parent / "svg"
    out.mkdir(exist_ok=True)
    for g in GRADES:
        p = out / f"mkg-tray-cover-{g['key']}.svg"
        p.write_text(cover(g))
        print("wrote", p)


if __name__ == "__main__":
    main()
