# DAX Measures Reference

All measures live in a dedicated `Measures` table (best practice — keeps them out of the physical data tables).

## Date Table (calculated columns)

```dax
DateTable = CALENDAR(DATE(2023,1,1), DATE(2024,12,31))

Year = YEAR(DateTable[Date])
Month = FORMAT(DateTable[Date], "MMM")
MonthNum = MONTH(DateTable[Date])
Quarter = "Q" & FORMAT(DateTable[Date], "Q")
YearMonth = FORMAT(DateTable[Date], "YYYY-MM")
```
Mark this table as a **Date Table** in Model view (Table Tools → Mark as Date Table) so time intelligence functions work correctly.

## Core Metrics

```dax
Total Billed Hours = SUM(Shifts[HoursWorked])

Total Scheduled Hours = SUM(Shifts[HoursScheduled])

Total Revenue = SUMX(Shifts, Shifts[HoursWorked] * Shifts[BillingRate])

Scheduling Accuracy % =
DIVIDE([Total Billed Hours], [Total Scheduled Hours])
```
`Scheduling Accuracy %` surfaces the gap between planned and actual hours — the single metric most directly tied to staffing and billing efficiency.

## Time Intelligence

```dax
Revenue PY =
CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DateTable[Date]))

Revenue YoY % =
DIVIDE([Total Revenue] - [Revenue PY], [Revenue PY])

Running Total Revenue =
CALCULATE(
    [Total Revenue],
    FILTER(ALLSELECTED(DateTable), DateTable[Date] <= MAX(DateTable[Date]))
)
```
`SAMEPERIODLASTYEAR` requires the marked Date table to work correctly — this is why the custom date table matters, rather than relying on Power BI's auto-date hierarchy.

## Utilization

```dax
Active Clients =
CALCULATE(DISTINCTCOUNT(Shifts[ClientID]), Shifts[HoursWorked] > 0)

Total Clients = DISTINCTCOUNT(Clients[ClientID])

Client Utilization Rate =
DIVIDE([Active Clients], [Total Clients])
```

## Caregiver Productivity

```dax
Caregiver Rank =
RANKX(ALL(Caregivers[CaregiverName]), [Total Billed Hours])

Avg Hours per Shift =
DIVIDE([Total Billed Hours], DISTINCTCOUNT(Shifts[ShiftID]))
```

## Filtered / Category Measures

```dax
Revenue - Skilled Nursing =
CALCULATE([Total Revenue], ServiceTypes[ServiceType] = "Skilled Nursing")
```
Demonstrates `CALCULATE` overriding filter context to isolate a single category — same pattern used for any category-specific KPI slice.

---

### Interview talking point

The measure most worth walking through line-by-line is `Running Total Revenue`: `FILTER(ALLSELECTED(DateTable), DateTable[Date] <= MAX(DateTable[Date]))` removes the default date filter context and rebuilds it as "everything up to and including the current row's date" — that's the mechanism that turns a single-period SUM into a cumulative running total.
