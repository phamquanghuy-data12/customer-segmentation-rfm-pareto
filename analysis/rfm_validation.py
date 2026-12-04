"""
RFM validation script
---------------------
Re-implements the Power BI RFM logic (see ../dax) in pandas so the segment
results can be reproduced and audited outside Power BI.

- R  = days since the customer's last order (anchor = model refresh date)
- F  = distinct orders per customer
- M  = total sales per customer
- R_SCORE / M_SCORE : quintiles via PERCENTILE.EXC (R reversed: recent = 5)
- F_SCORE           : quintiles over the DISTINCT frequency values (F_Table),
                      because ~69% of customers have F = 1 and plain quintiles collapse
- RFM_SCORE = 100*R + 10*F + M, mapped to 11 segments with data/RFM_Ranking.xlsx

Usage:  python analysis/rfm_validation.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
ANCHOR = pd.Timestamp("2026-06-25")  # DAX uses TODAY(); quintile scores do not depend on the anchor


def percentile_exc(values: pd.Series, q: float) -> float:
    """Excel / DAX PERCENTILE.EXC."""
    x = np.sort(values.to_numpy())
    k = q * (len(x) + 1)
    lo = int(np.floor(k))
    return x[lo - 1] + (k - lo) * (x[lo] - x[lo - 1])


def quintile_score(col: pd.Series, reverse: bool = False) -> pd.Series:
    cuts = [percentile_exc(col, q) for q in (0.8, 0.6, 0.4, 0.2)]

    def score(v):
        for i, cut in enumerate(cuts):
            if v >= cut:
                return i + 1 if reverse else 5 - i
        return 5 if reverse else 1

    return col.map(score)


def frequency_score(f: pd.Series) -> pd.Series:
    """Mirror of F_Table[F_Score]: PERCENTILEX.INC over distinct F values."""
    distinct = np.sort(f.unique())
    cuts = [np.percentile(distinct, q) for q in (20, 40, 60, 80)]

    def score(v):
        for i, cut in enumerate(cuts):
            if v <= cut:
                return i + 1
        return 5

    return f.map(score)


def main():
    sales = pd.read_csv(DATA / "EcomSales.csv", encoding="utf-8-sig", parse_dates=["OrderDate"])
    mapping = pd.read_excel(DATA / "RFM_Ranking.xlsx", sheet_name="RFM_Segment")

    # 1. RFM table (one row per customer)
    rfm = (
        sales.groupby("CustomerID")
        .agg(last_order=("OrderDate", "max"), F=("OrderID", "nunique"),
             M=("Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
    )
    rfm["R"] = (ANCHOR - rfm["last_order"]).dt.days

    # 2. Scores
    rfm["R_SCORE"] = quintile_score(rfm["R"], reverse=True)
    rfm["F_SCORE"] = frequency_score(rfm["F"])
    rfm["M_SCORE"] = quintile_score(rfm["M"])
    rfm["RFM_SCORE"] = 100 * rfm["R_SCORE"] + 10 * rfm["F_SCORE"] + rfm["M_SCORE"]

    # 3. Segment mapping
    score_to_segment = {
        int(s.strip()): row.Segment
        for _, row in mapping.iterrows()
        for s in str(row.Scores).split(",")
    }
    rfm["Segment"] = rfm["RFM_SCORE"].map(score_to_segment).fillna("Unmapped")

    # 4. Segment summary + Pareto
    seg = (
        rfm.groupby("Segment")
        .agg(Customers=("CustomerID", "count"), Sales=("M", "sum"), Profit=("Profit", "sum"))
        .sort_values("Sales", ascending=False)
    )
    seg["Cust%"] = seg.Customers / seg.Customers.sum()
    seg["Sales%"] = seg.Sales / seg.Sales.sum()
    seg["CumSales%"] = seg["Sales%"].cumsum()
    seg["Margin"] = seg.Profit / seg.Sales

    pd.set_option("display.width", 200)
    print(f"Customers: {len(rfm):,} | Unmapped scores: {(rfm.Segment == 'Unmapped').sum()}")
    print(f"One-time buyers: {(rfm.F == 1).mean():.1%}")
    print(seg.round(3).to_string())

    # Customer-level Pareto
    m = rfm.M.sort_values(ascending=False)
    top20 = m.head(int(len(m) * 0.2)).sum() / m.sum()
    print(f"Top 20% of customers -> {top20:.1%} of sales")


if __name__ == "__main__":
    main()
