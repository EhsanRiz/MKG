# MKG tray cover — 30-egg tray

Printed **paper** cover (top face) for the 30-egg retail tray, one design per grade. The grade
is colour-coded across the whole lower field, so a shelf reads by colour first, the
same way shoppers already shop egg trays.

| Grade | Colour | Weight per egg | File |
| --- | --- | --- | --- |
| Small  | Sage `#5b7656`        | 33 – 43 g     | `mkg-tray-cover-small`  |
| Medium | Clay `#a14f34`        | 43 – 51 g     | `mkg-tray-cover-medium` |
| Large  | Highland blue `#2f5d7c` | 51 – 59 g   | `mkg-tray-cover-large`  |
| Jumbo  | Charcoal `#2d2b2b`    | 66 g and over | `mkg-tray-cover-jumbo`  |

`png/mkg-tray-cover-shelf-preview.png` shows all four on a shelf.

## Files

- `pdf/` — **send these to the printer.** 306 × 306 mm: a 300 × 300 mm face plus 3 mm bleed. Vector, fonts embedded.
- `png/` — previews for WhatsApp, approvals and mock-ups.
- `svg/` — editable source.
- `build.py` → writes the SVGs (all copy, colours and nutrition values are at the top). `node render.js` → re-exports the PDFs and PNGs.

## Design notes

- The highland ridge splits the pack: brand and promise on the light ground above, grade below. The gold line along the ridge and the hen on the top peak tie it back to the logo.
- Large colour fields are used **only** for the grade code. This is a packaging exception to the "gold is a stroke, not a fill" rule. Gold stays as line work, and `--mkg-gold-400` is used on the dark fields, as the brand guide says.
- White panels for the packed/best-before stamp and the barcode keep both legible on every grade colour.

## Before the first print run

1. **Measure the tray.** 300 × 300 mm is the usual 30-egg face, but trays vary. Ask the printer for their dieline (bag or sleeve, gussets, seal area) and move the artwork onto it.
2. **Check the nutrition values.** They are typical values for whole raw hen's egg per 100 g, not lab results for MKG eggs. Confirm them, and any required label wording, with the Lesotho labelling authority.
3. **Barcode.** Get one EAN-13 number per grade from GS1 (GS1 South Africa serves the region). Send the printer the four 13-digit numbers. They, or we, generate the bars in black on the white panel. The panel fits an EAN-13 at 80 % size (about 30 × 21 mm), the smallest size usually accepted for till scanning. If the printer wants 100 % (37.3 × 25.9 mm), the panel needs to grow. Have the printer check every barcode with a verifier on the proof.
4. **Weight bands.** These follow the usual Southern African grading. The site lists no Extra Large (59 – 66 g), so there is no XL cover. Add a grade in `build.py` if you need one.
5. **Paper proof.** Ask for a printed proof on the actual paper stock. Uncoated paper prints colours duller and softer than these previews. A coated or varnished stock holds up better to fridge condensation.
