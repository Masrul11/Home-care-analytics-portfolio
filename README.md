# Home Care Operations & Billing Analytics Dashboard

A Power BI portfolio project simulating the caregiver scheduling, billing, and payroll reporting problem I solve day-to-day as a Data Analyst at Mir Home Care — rebuilt here with synthetic/sample data so it can be shared publicly.

**Live dashboard:** *file:///Users/mhcmini2/Desktop/project%203/index.html*
**Author:** Masrul Akhand — [LinkedIn](https://linkedin.com/in/masrul-akhand)

---

## Business Problem

Home care agencies typically run scheduling, billing, and payroll off siloed spreadsheets, which makes it hard to answer basic questions leadership needs day to day:

- Are caregivers being scheduled efficiently against client demand?
- Is billing accurately reflecting hours actually worked?
- Where is client utilization dropping, and why?
- Is payroll tracking consistent with scheduled vs. actual hours?

This project models a **single source of truth** across scheduling, billing, and payroll data — the same core problem referenced in my current role, rebuilt here end-to-end so the full technical approach is visible and shareable.

---

## Data Model

Built as a star schema in Power BI:

- **Fact table:** `Shifts` (one row per scheduled/worked shift — caregiver, client, hours scheduled, hours worked, billing rate)
- **Dimension tables:** `Caregivers`, `Clients`, `Date`, `ServiceType`

```
        Caregivers          Clients
             \                 /
              \               /
               →   Shifts   ←
              /               \
             /                 \
          Date              ServiceType
```

Relationships are one-to-many from each dimension into the `Shifts` fact table, with a custom `Date` table built via `CALENDAR()` rather than relying on the raw date column — this supports proper time intelligence (YoY, MTD, etc.) later in DAX.

---

## Power Query — Data Preparation

Raw data was intentionally messy to mirror real-world conditions (inconsistent date formats, duplicate shift entries, blank client IDs). Cleaning steps included:

- Standardized date formats across three inconsistent source formats using conditional `Date.FromText` logic
- Removed duplicate shift records caused by double data entry
- Split a combined "CaregiverName" field into first/last name columns
- Merged a separate `ServiceType` reference table into `Shifts` to enrich category detail
- Replaced blank/null client IDs with an "Unassigned" flag rather than dropping rows, to preserve audit visibility

---

## DAX Measures

Key measures written for this model (grouped by purpose):

**Core metrics**
```
Total Billed Hours = SUM(Shifts[HoursWorked])
Total Revenue = SUMX(Shifts, Shifts[HoursWorked] * Shifts[BillingRate])
Scheduling Accuracy % = DIVIDE([Total Billed Hours], SUM(Shifts[HoursScheduled]))
```

**Time intelligence**
```
Revenue PY = CALCULATE([Total Revenue], SAMEPERIODLASTYEAR('Date'[Date]))
Revenue YoY % = DIVIDE([Total Revenue] - [Revenue PY], [Revenue PY])
```

**Utilization**
```
Active Clients = CALCULATE(DISTINCTCOUNT(Shifts[ClientID]), Shifts[HoursWorked] > 0)
Client Utilization Rate = DIVIDE([Active Clients], DISTINCTCOUNT(Clients[ClientID]))
```

**Caregiver productivity**
```
Caregiver Rank = RANKX(ALL(Caregivers[CaregiverName]), [Total Billed Hours])
Running Total Hours = CALCULATE([Total Billed Hours], FILTER(ALLSELECTED('Date'), 'Date'[Date] <= MAX('Date'[Date])))
```

---

## Dashboard Pages

1. **Executive Overview** — KPI cards (Total Revenue, Scheduling Accuracy %, Active Clients), revenue trend line, region/service-type slicers
2. **Caregiver Productivity** — ranked caregiver table, billed vs. scheduled hours comparison, drill-through by caregiver
3. **Client Utilization** — utilization rate over time, client segment breakdown, at-risk client flagging (low utilization trend)

---

## Key Design Decisions

- **Star schema over a flat table:** keeps the model performant as data grows and avoids duplicating caregiver/client attributes across every shift row
- **Custom Date table:** required for accurate YoY and running-total measures — Power BI's auto-date hierarchy isn't reliable for this
- **Scheduling Accuracy as its own measure:** surfaces the gap between scheduled and actual hours directly, which is the exact metric that drove a real reporting initiative in my current role

---

## Repository Structure

```
├── data/
│   ├── caregivers.csv       # Dimension table - 25 caregivers
│   ├── clients.csv          # Dimension table - 40 clients
│   ├── service_types.csv    # Dimension table - 5 service categories
│   └── shifts.csv           # Fact table - 3,090 shift records (intentionally messy)
├── docs/
│   ├── data_dictionary.md   # Column-by-column definitions for every table
│   ├── power_query_steps.md # Full M-code cleaning steps, explained
│   ├── dax_measures.md      # All DAX measures with explanations
│   └── build_guide.md       # Step-by-step: turn these CSVs into the full .pbix
├── generate_data.py          # Script used to generate the synthetic dataset
└── README.md
```

## Getting Started

1. Clone this repo
2. Open Power BI Desktop → Get Data → Text/CSV → import all four files from `/data`
3. Follow `docs/power_query_steps.md` to clean and shape the data
4. Follow `docs/build_guide.md` to build the model, relationships, and measures
5. Copy in the DAX from `docs/dax_measures.md`
6. Build the report pages described above

The dataset is synthetic but intentionally messy (inconsistent date formats, ~2% blank ClientIDs, ~3% duplicate records) to mirror the real data-quality problems this kind of dashboard has to handle in production.

## Tech Stack

`Power BI` · `Power Query (M)` · `DAX` · `Data Modeling (Star Schema)`

---

## About This Project

This dashboard is built on synthetic data designed to mirror the real reporting challenges I solve professionally — standardizing fragmented operational data into KPI reporting trusted by leadership and finance teams. Full experience details on my [resume](#) and [LinkedIn](https://linkedin.com/in/masrul-akhand).
