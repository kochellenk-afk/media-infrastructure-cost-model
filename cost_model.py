"""
Media Infrastructure Cost Model
6-year buildout projection for a content company's storage, transfer,
and media asset management (MAM) stack.

Every assumption lives in ASSUMPTIONS below. Edit those, run the script,
get a per-year cost table (CSV + console summary).

Usage:
    python cost_model.py                 # prints summary, writes cost_model_output.csv
    python cost_model.py --years 8       # extend the horizon
"""

import argparse
import csv

# ---------------------------------------------------------------------------
# ASSUMPTIONS (the "blue cells")
# Replace these with your real numbers. Placeholder values shown are
# representative of a small studio producing weekly video content.
# ---------------------------------------------------------------------------
ASSUMPTIONS = {
    # Content ingest
    "ingest_tb_per_month_y1": 4.0,      # raw footage ingested per month, year 1
    "ingest_growth_rate": 0.30,         # annual growth in monthly ingest (30%)

    # Storage (object storage, e.g. B2 / Wasabi class)
    "storage_cost_per_tb_month": 6.0,   # $/TB/month
    "storage_annual_price_drift": -0.03,  # storage gets ~3% cheaper per year

    # Retention: share of each year's ingest kept long-term
    "retention_rate": 0.85,             # 15% deleted after projects wrap

    # Large-file transfer (MASV class), billed per TB delivered
    "transfer_tb_per_month_y1": 1.5,
    "transfer_growth_rate": 0.30,
    "transfer_cost_per_tb": 20.0,       # $/TB

    # MAM seats (Iconik class)
    "mam_seat_cost_month": 60.0,        # PLACEHOLDER: replace with vendor quote
    "mam_seats_y1": 3,
    "mam_seat_adds_per_year": 2,        # seats added each year

    # Collaboration / review seats (Frame.io class)
    "review_seat_cost_month": 25.0,
    "review_seats_y1": 4,
    "review_seat_adds_per_year": 2,
}


def run_model(a: dict, years: int = 6) -> list[dict]:
    rows = []
    cumulative_storage_tb = 0.0
    monthly_ingest = a["ingest_tb_per_month_y1"]
    monthly_transfer = a["transfer_tb_per_month_y1"]
    storage_rate = a["storage_cost_per_tb_month"]
    mam_seats = a["mam_seats_y1"]
    review_seats = a["review_seats_y1"]

    for year in range(1, years + 1):
        annual_ingest = monthly_ingest * 12
        retained = annual_ingest * a["retention_rate"]

        # Storage cost: average of opening and closing balance for the year
        opening = cumulative_storage_tb
        closing = cumulative_storage_tb + retained
        avg_stored = (opening + closing) / 2
        storage_cost = avg_stored * storage_rate * 12

        transfer_cost = monthly_transfer * 12 * a["transfer_cost_per_tb"]
        mam_cost = mam_seats * a["mam_seat_cost_month"] * 12
        review_cost = review_seats * a["review_seat_cost_month"] * 12
        total = storage_cost + transfer_cost + mam_cost + review_cost

        rows.append({
            "year": year,
            "monthly_ingest_tb": round(monthly_ingest, 2),
            "annual_ingest_tb": round(annual_ingest, 1),
            "cumulative_storage_tb": round(closing, 1),
            "storage_cost": round(storage_cost, 0),
            "transfer_cost": round(transfer_cost, 0),
            "mam_seats": mam_seats,
            "mam_cost": round(mam_cost, 0),
            "review_seats": review_seats,
            "review_cost": round(review_cost, 0),
            "total_cost": round(total, 0),
        })

        # Roll forward
        cumulative_storage_tb = closing
        monthly_ingest *= (1 + a["ingest_growth_rate"])
        monthly_transfer *= (1 + a["transfer_growth_rate"])
        storage_rate *= (1 + a["storage_annual_price_drift"])
        mam_seats += a["mam_seat_adds_per_year"]
        review_seats += a["review_seat_adds_per_year"]

    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=int, default=6)
    parser.add_argument("--out", default="cost_model_output.csv")
    args = parser.parse_args()

    rows = run_model(ASSUMPTIONS, args.years)

    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"{'Yr':>3} {'Ingest/mo':>10} {'Stored TB':>10} {'Storage':>10} "
          f"{'Transfer':>10} {'MAM':>9} {'Review':>9} {'TOTAL':>11}")
    for r in rows:
        print(f"{r['year']:>3} {r['monthly_ingest_tb']:>9.1f}T {r['cumulative_storage_tb']:>9.1f}T "
              f"${r['storage_cost']:>9,.0f} ${r['transfer_cost']:>9,.0f} "
              f"${r['mam_cost']:>8,.0f} ${r['review_cost']:>8,.0f} ${r['total_cost']:>10,.0f}")

    six_year_total = sum(r["total_cost"] for r in rows)
    print(f"\n{args.years}-year total: ${six_year_total:,.0f}")
    print(f"Output written to {args.out}")


if __name__ == "__main__":
    main()
