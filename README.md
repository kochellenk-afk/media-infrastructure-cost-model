# Media Infrastructure Cost Model

A 6-year cost projection model for a content company's infrastructure stack: object storage, large-file transfer, media asset management (MAM), and review seats.

Built to answer a real board-level question for a media startup: **what does it actually cost to store, move, and manage a growing content library over six years?** The original was a two-tab spreadsheet (editable assumptions + live buildout formulas) verified to zero formula errors. This is the same model as auditable Python. All numbers here are representative placeholders; the structure is the deliverable.

## What it models

| Cost line | Driver | Real-world analog |
|---|---|---|
| Storage | Cumulative retained footage x $/TB/mo, with annual price drift | Backblaze B2, Wasabi |
| Transfer | Monthly delivery volume x $/TB | MASV |
| MAM seats | Seat count x seat price, seats added yearly | Iconik |
| Review seats | Seat count x seat price | Frame.io |

Ingest grows annually; a retention rate models footage deleted after projects wrap; storage cost is computed on the average of opening and closing balance each year (footage lands throughout the year, not on January 1).

## Run it

```
python cost_model.py            # 6-year table + CSV
python cost_model.py --years 8  # longer horizon
```

Edit the `ASSUMPTIONS` dict at the top of the script. Those are the "blue cells."

Sample output with placeholder assumptions: [cost_model_output.csv](cost_model_output.csv)

## Lessons this model encodes

1. **Storage is a ratchet.** Everything else is roughly linear in activity; storage compounds because last year's footage never leaves. By year 6 it dominates. Model retention policy as a first-class decision, not an afterthought.
2. **Flag placeholders loudly.** The MAM seat cost ships marked as a placeholder pending a vendor quote (the original had one yellow cell for exactly this). A model that hides which inputs are real is a liability.
3. **"Can't we just use Google Drive?" deserves a real answer.** The spreadsheet ports to Sheets fine. The stack doesn't: Drive has no proxy generation, timecode, metadata search, or NLE integrations. And routing raw footage to Drive to fix a slow editor fixes nothing if the constraint is bandwidth; the same bytes cross the same connection. The right fix is a proxy workflow in the MAM. Cost models exist to make these tradeoffs legible to non-technical decision makers.

MIT licensed.
