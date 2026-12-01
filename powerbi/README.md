# Power BI dashboard

Two-page dashboard saved as a **Power BI Project (`.pbip`)**: the model (TMDL) and report (PBIR) are plain text, so they can be reviewed in Git.

| Page | Content |
|---|---|
| Overview | KPI cards, share of customers vs share of revenue by RFM segment, segment profile table, segment filter, key findings |
| Cohort Retention | Average retention curve for months 1–12 and a cohort-by-month retention matrix with colour scale |

![Overview](preview/01_overview.png)
![Cohort retention](preview/02_cohort_retention.png)

The images in `preview/` are drawn from the same files by `src/render_powerbi_preview.py`, so the README can show the pages without Power BI Desktop.

## Open the dashboard

1. Install a recent **Power BI Desktop** (Windows). If your version asks for it, enable the preview features
   *Power BI Project (.pbip) save option*, *Store semantic model using TMDL format* and *Store reports using enhanced metadata format (PBIR)*, then restart.
2. Clone or download this repository and open `powerbi/Customer_Retention.pbip`.
3. *Transform data › Edit parameters › `RepoFolder`*: set the full path of this repository's root folder, ending with a backslash
   (default `C:\ecommerce-customer-segmentation-cohort-analysis\`).
4. Click **Refresh**.

## Data model

| Table | Source | Grain |
|---|---|---|
| `Customers` | `Data/customers_rfm_segmented.csv` | one row per customer (RFM scores, segment, country) |
| `Segments` | static list in Power Query | one row per segment, with display order |
| `Cohorts` | `metrics/cohort_user_counts.csv`, unpivoted in Power Query | one row per cohort month and months since first order |
| `Measures` | none | measures only |

Relationship: `Customers[Segment]` (many) → `Segments[Segment]` (one).

Measures are simple counts, sums, averages and shares (for example `Revenue = SUM ( Customers[Spend] )`). Retention averages leave out the December 2009 cohort, because the data starts that month and that cohort includes customers who were already buying before.

## Notes

- The data ends on 9 December 2011, so each cohort's December 2011 cell covers only nine days and reads lower than a full month.
- Revenue covers identified customers only (rows without a customer ID were removed in cleaning).
