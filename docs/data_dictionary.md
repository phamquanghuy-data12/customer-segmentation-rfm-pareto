# Data Dictionary

## fact_EcomSales (order line)
| Column | Type | Description |
|---|---|---|
| RowID | int | Unique order-line identifier |
| OrderID | text | Order identifier (one order can have several lines) |
| OrderDate | date | Order date (2020-01-01 → 2023-12-31) |
| CustomerID | text | FK → dim_Customer |
| Segment | text | Business segment of the buyer: Consumer, Corporate, Self-Employed |
| RegionCode | text | FK → dim_Region |
| ProductCode | text | FK → dim_Product |
| Quantity | int | Units sold |
| Sales | int | Line revenue (USD) |
| Discount | decimal | Discount rate applied (0 – 0.85) |
| Profit | decimal | Line profit (USD), can be negative |
| Country *(calc)* | text | `RELATED(dim_Region[Country])` |
| Gender *(calc)* | text | Male / Female / Unknown |
| Customer Income *(calc)* | int | `RELATED(dim_Customer[AnnualIncome])` |

## dim_Customer
| Column | Type | Description |
|---|---|---|
| CustomerID | text | Primary key |
| FirstName, LastName, FullName *(calc)* | text | Customer name |
| BirthDate | date | Date of birth |
| Age, Age Group *(calc)* | int / text | Age bands: 18-24 … 65+ |
| MaritalStatus | text | M = Married, S = Single |
| Gender | text | M / F / blank |
| EmailAddress | text | Contact email (sample data) |
| AnnualIncome, Income Band *(calc)* | int / text | Bands: <30K, 30K-60K, 60K-90K, 90K-120K, 120K+ |
| EducationLevel | text | Bachelors, Graduate Degree, High School, Partial College, Partial High School |
| Occupation | text | Clerical, Management, Manual, Professional, Skilled Manual |
| HomeOwner | text | Y / N |

## dim_Product
| Column | Type | Description |
|---|---|---|
| ProductCode | text | Primary key |
| Product | text | Product name |
| Category | text | Body care, Face care, Hair care, Make up, Home and Accessories |
| Subcategory | text | 17 subcategories |

## dim_Region
| Column | Type | Description |
|---|---|---|
| RegionCode | text | Primary key |
| City, State, Country | text | Geography |
| Countrylatitude, Countrylongitude | decimal | Country centroid for the map |
| Region | text | 23 sub-regions |
| Market | text | Africa, Asia Pacific, Europe, LATAM, USCA |

## RFM (DAX calculated table, one row per customer)
| Column | Description |
|---|---|
| R | Days since the customer's last order |
| F | Number of distinct orders |
| M | Total sales |
| Profit | Total profit |
| R_SCORE, M_SCORE | 1–5 quintile score (`PERCENTILE.EXC`), R reversed |
| F_Score_Final | 1–5 score on quintiles of distinct F values (from `F_Table`) |
| RFM_SCORE | `100*R + 10*F + M` |
| Segment | Mapped from `RFM_Segment` |

## RFM_Segment / RFM_Tips (from RFM_Ranking.xlsx)
| Column | Description |
|---|---|
| Segment | 11 segments: Champions, Loyal, Potential Loyalist, Promising, New Customers, Need Attention, About To Sleep, At Risk, Cannot Lose Them, Hibernating customers, Lost customers |
| Scores | RFM score combinations belonging to the segment |
| Description | Behavioural description of the segment |
| Recommendations/Tips | Suggested marketing action |
