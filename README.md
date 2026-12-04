<div align="center">

# 🎯 Customer Segmentation Analysis — RFM × Pareto

**Who are our most valuable customers, who are we about to lose, and where should the next marketing dollar go?**

[![Live Dashboard](https://img.shields.io/badge/▶_Live_Dashboard-Power_BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)](https://app.powerbi.com/view?r=eyJrIjoiNjc4MjU1MzEtNTk4Yy00OGQ5LWFiY2ItNmM2YmY2MzI2NWJiIiwidCI6IjM3MGZiM2I4LTMzMDYtNDg5MC05MDYzLWNjMDhiZTc4ODI1NyIsImMiOjEwfQ%3D%3D)
[![Data Portfolio](https://img.shields.io/badge/←_Data_Portfolio-0B1020?style=for-the-badge&logo=github&logoColor=F2C811)](https://github.com/phamquanghuy-data12/Data-Portfolio)

![Power BI](https://img.shields.io/badge/Power_BI-F2C811?style=flat-square&logo=powerbi&logoColor=black)
![DAX](https://img.shields.io/badge/DAX-0078D4?style=flat-square)
![Power Query](https://img.shields.io/badge/Power_Query_(M)-217346?style=flat-square)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat-square&logo=pandas&logoColor=white)

</div>

---

## 📌 Table of Contents
1. [Business Problem](#-business-problem)
2. [Dataset](#-dataset)
3. [Tech Stack](#-tech-stack)
4. [Approach](#-approach)
5. [Dashboard](#-dashboard)
6. [Key Insights](#-key-insights)
7. [Recommendations](#-recommendations)
8. [Repository Structure](#-repository-structure)
9. [How to Reproduce](#-how-to-reproduce)

---

## 💼 Business Problem

A global e-commerce retailer selling personal-care and home products has **17,415 customers across 164 countries** and **$6.5M in sales (2020–2023)**, but treats them with one-size-fits-all campaigns. Marketing has no answer to three questions:

| # | Question | Why it matters |
|---|----------|----------------|
| 1 | **Which customers generate most of the revenue?** | Retention budget should follow value, not headcount. |
| 2 | **Which high-value customers are drifting away?** | Winning back a lapsed big spender is cheaper than acquiring a new one. |
| 3 | **What does each segment look like and buy, and where are they?** | Campaigns need a persona, a product and a market, not just a list. |

**Goal:** build an interactive Power BI report that segments every customer with **RFM** (Recency, Frequency, Monetary), quantifies concentration with **Pareto (80/20)** analysis, and turns each segment into a concrete action.

---

## 🗂 Dataset

Public sample e-commerce dataset (star schema, 4 CSV files + 1 mapping workbook).

| Table | Rows | Grain | Key fields |
|-------|-----:|-------|-----------|
| `fact_EcomSales` | 51,290 | order line | OrderID, OrderDate, CustomerID, RegionCode, ProductCode, Quantity, Sales, Discount, Profit |
| `dim_Customer` | 17,415 | customer | BirthDate, Gender, AnnualIncome, EducationLevel, Occupation, HomeOwner |
| `dim_Product` | 28,356 | product code | Product, Category (5), Subcategory (17) |
| `dim_Region` | 3,828 | city | City, State, Country (164), Region (23), Market (5) |
| `RFM_Ranking.xlsx` | 11 segments | segment | Score → segment mapping + description & playbook per segment |

**Period:** 01 Jan 2020 – 31 Dec 2023 · **Orders:** 25,728 · **Units:** 277,778 · **AOV:** $253

<details>
<summary><b>Data quality checks performed</b></summary>

| Check | Result |
|-------|--------|
| Orphan keys in fact table | 2 rows with `RegionCode = RRR0001`, 2 rows with `ProductCode = PPP000002 / PPP000010` (malformed codes, < 0.01% of rows) |
| Missing values | 124 customers with blank `Gender` → reported as *Unknown* |
| Exact duplicate order lines (excluding RowID) | 9 rows |
| Negative profit lines | 11,041 lines (21.5%) — all tied to discounted sales, kept as genuine business signal |
| Customer coverage | 100% of fact `CustomerID`s exist in `dim_Customer` |

</details>

---

## 🛠 Tech Stack

| Layer | Tool | Used for |
|-------|------|----------|
| Ingestion & cleaning | **Power Query (M)** | CSV/Excel import, typing, splitting the score list into a mapping table |
| Modelling | **Power BI data model** | Star schema, bridge table, disconnected parameter tables |
| Calculations | **DAX** | RFM table, percentile scoring, Pareto %, time-intelligence KPIs, dynamic titles |
| Visualisation | **Power BI** | 4-page interactive report, field parameters, decomposition tree, Azure Map |
| Validation | **Python (pandas)** | Independent re-implementation of the RFM logic + insight charts |

---

## 🧠 Approach

### 1 · Data model

```mermaid
erDiagram
    fact_EcomSales }o--|| dim_Customer : CustomerID
    fact_EcomSales }o--|| dim_Product  : ProductCode
    fact_EcomSales }o--|| dim_Region   : RegionCode
    fact_EcomSales }o--|| dim_Date     : OrderDate
    fact_EcomSales }o--|| bridge_Customer : CustomerID
    bridge_Customer ||--|| RFM : CustomerID
    RFM }o--|| RFM_Segment : RFM_SCORE
    RFM_Segment }o--|| RFM_Tips : Segment
    RFM }o--|| F_Table : F
```

### 2 · RFM scoring (DAX calculated table)

```dax
RFM =
SUMMARIZE(
    fact_EcomSales, fact_EcomSales[CustomerID],
    "R", DATEDIFF(MAX(fact_EcomSales[OrderDate]), TODAY(), DAY),
    "F", DISTINCTCOUNT(fact_EcomSales[OrderID]),
    "M", SUM(fact_EcomSales[Sales]),
    "Profit", SUM(fact_EcomSales[Profit])
)
```

Each dimension is scored **1–5 by quintile** (`PERCENTILE.EXC`), with Recency reversed so the most recent buyers score 5.

> **Design decision — Frequency.** 68.8% of customers ordered exactly once, so standard quintiles on F collapse into one bucket. F is instead scored on the quintiles of the *distinct* frequency values (`F_Table`), which keeps genuinely repeat buyers separable.

The three scores are combined into `RFM_SCORE = 100·R + 10·F + M` (e.g. `545`) and mapped to **11 business segments** (Champions, Loyal, Potential Loyalist, Promising, New Customers, Need Attention, About To Sleep, At Risk, Cannot Lose Them, Hibernating, Lost) using the mapping table in `RFM_Ranking.xlsx`.

### 3 · Pareto measure

```dax
Pareto =
VAR sum_ = SUM(RFM[M])
VAR cum_sum =
    SUMX(
        FILTER(
            SUMMARIZE(ALLSELECTED(RFM), RFM_Segment[Segment], "Amount", SUM(RFM[M])),
            [Amount] >= sum_
        ),
        [Amount]
    )
VAR total_sum = CALCULATE(SUM(RFM[M]), ALLSELECTED(RFM))
RETURN DIVIDE(cum_sum, total_sum)
```

Cumulative revenue share by segment, respecting every slicer (`ALLSELECTED`), so the 80/20 line updates with year, country or segment filters.

### 4 · UX features
- **Field parameters** (`Select Dimension`, `Select Measure`) let users switch the breakdown (Age Group, Gender, Education, Occupation, Home Owner, Income Band) and the metric (Customers, Profit, Quantity, Sales, AOV) without extra pages.
- **Dynamic titles** follow the selected parameter.
- **MoM / YoY KPI cards** with ▲▼ arrows and conditional colours.
- **Drill paths:** Market → Region → Country → State → City and Category → Subcategory → Product.

📄 Full code: [`dax/`](dax) · [`power-query/`](power-query) · [`analysis/rfm_validation.py`](analysis/rfm_validation.py)

---

## 📊 Dashboard

👉 **[Open the interactive report](https://app.powerbi.com/view?r=eyJrIjoiNjc4MjU1MzEtNTk4Yy00OGQ5LWFiY2ItNmM2YmY2MzI2NWJiIiwidCI6IjM3MGZiM2I4LTMzMDYtNDg5MC05MDYzLWNjMDhiZTc4ODI1NyIsImMiOjEwfQ%3D%3D)** — no Power BI licence needed.

| Page | Business question | Main visuals |
|------|-------------------|--------------|
| **1 · Overview** | Which segments matter most? | KPI cards (Sales, Profit, Customers, Quantity), Pareto combo chart, customers-by-segment treemap, segment playbook table |
| **2 · Customer Profile** | Who are our customers? | Segment × demographic column chart (switchable dimension), customer-level RFM detail table |
| **3 · Geographic** | Where are our customers? | Azure Map with 5-level drill-down, Market × Segment matrix (switchable measure) |
| **4 · Products** | What do our customers buy? | Decomposition tree Category → Subcategory → Product, Product × Segment matrix |

Global filters on every page: **Year/Month · Country · RFM Segment**.

---

## 💡 Key Insights

### 1. Two segments carry 80% of revenue
![Pareto by segment](images/pareto_segments.svg)

**Promising (35.3% of customers) + Cannot Lose Them (16.2%) = 51.5% of customers → 80.0% of sales and 78.6% of profit.** At customer level the curve is flatter than the classic 80/20: the top 20% of customers bring 65.5% of sales, and it takes 33% of customers to reach 80%.

### 2. $1.6M of revenue is sitting in a lapsing segment
**Cannot Lose Them** — 2,822 customers, **$1.61M (24.7%) of sales and the highest margin of the big segments (18.3%)** — last bought on average **~980 days before the end of the data**, versus ~210 days for Promising. This is the single largest at-risk revenue pool in the business.

### 3. Acquisition works, repeat purchase does not
![Customer vs revenue share](images/customer_vs_sales_share.svg)
![Frequency distribution](images/frequency_distribution.svg)

- **68.8% of customers ordered only once** in four years; only **102 customers (0.6%)** reach Champions or Loyal.
- **New Customers** are 17.1% of the base but 2.2% of revenue (avg. spend $47 vs $586 for Promising).
- Customers keep growing every year (4.2K → 7.6K active), so the gap is **converting first orders into second orders**, not traffic.

### 4. Growth is being bought with discounts
![Margin trend](images/margin_trend.svg)

- 2023 sales grew **+23.8% YoY** while profit fell **−12.2%**; margin dropped from **18.0% to 12.8%**.
- Order lines with any discount generate **45% of sales but a net loss of −$70K**; full-price lines run at a **31.7% margin**.

### 5. Segments differ by behaviour, not by who they are or what they buy
- Body care is ~50% of sales in **every** segment; income, occupation and education mix are nearly identical across segments.
- ➜ Personalisation should be driven by **RFM behaviour (timing, frequency, value)**, not demographics.
- Asia Pacific is the largest market (28% of sales), followed by Europe (23%), USCA and LATAM (21% each).

---

## ✅ Recommendations

| Priority | Segment / Area | Action | KPI to track |
|:--:|---|---|---|
| 🔴 1 | **Cannot Lose Them** (2.8K customers, $1.6M) | Personal win-back: account-manager outreach for Corporate buyers, "we miss you" offer on their last-bought category, new-product preview | Reactivation rate, recovered revenue |
| 🟠 2 | **Promising** (6.2K customers, 55% of sales) | Second-order programme: loyalty points that unlock after order #2, replenishment reminders for body-care products | Repeat-purchase rate, % moving to Loyal |
| 🟠 3 | **New Customers** (3.0K) | 30-day onboarding journey + bundle offer to lift first-basket value ($47 avg.) | 2nd order within 90 days, AOV |
| 🟡 4 | **Champions + Loyal** (102) | VIP tier, early access, referral rewards — protect, don't discount | Retention, referrals |
| 🟡 5 | **Discount policy** | Cap discounts on loss-making lines; replace blanket discounts with segment-targeted offers above | Margin %, profit per order |
| ⚪ 6 | **Lost / Hibernating** (3.3K, 2.6% of sales) | Low-cost automated email only; exclude from paid campaigns | Cost per reactivation |

---

## 📁 Repository Structure

```
customer-segmentation-rfm-pareto/
├── README.md
├── powerbi/
│   └── Customer_Segmentation_Analysis.pbix   # Power BI report
├── data/                                      # Raw source files
│   ├── EcomSales.csv · Customer.csv · Product.csv · Region.csv
│   └── RFM_Ranking.xlsx                       # Score → segment mapping & playbook
├── power-query/                               # M code for every query
├── dax/
│   ├── measures.dax
│   ├── calculated_tables.dax
│   └── calculated_columns.dax
├── analysis/
│   └── rfm_validation.py                      # pandas re-implementation of the RFM logic
├── docs/
│   └── data_dictionary.md
└── images/                                    # Charts used in this README
```

---

## ▶ How to Reproduce

1. Clone the repo and open `powerbi/Customer_Segmentation_Analysis.pbix` in **Power BI Desktop**.
2. If prompted, point each query's file path to the `data/` folder (*Transform data → Data source settings*).
3. *(Optional)* Validate the segmentation in Python:
   ```bash
   pip install pandas numpy openpyxl
   python analysis/rfm_validation.py
   ```

---

<div align="center">

**Pham Quang Huy** · Data Analyst  
[Data Portfolio](https://github.com/phamquanghuy-data12/Data-Portfolio) · [GitHub](https://github.com/phamquanghuy-data12)

⭐ If you found this project useful, consider giving it a star!

</div>
