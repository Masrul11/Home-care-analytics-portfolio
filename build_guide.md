# Build Guide — CSVs to Finished Dashboard

Follow this in order in Power BI Desktop.

## 1. Import data
- Home → Get Data → Text/CSV
- Import all four files from `/data`: `caregivers.csv`, `clients.csv`, `service_types.csv`, `shifts.csv`
- Click **Transform Data** (not Load) to open Power Query Editor first

## 2. Clean in Power Query
Follow `power_query_steps.md` exactly for each table. Order matters most for `shifts`:
1. Set ShiftDate cleaning logic first
2. Remove duplicates second
3. Handle blank ClientID third
4. Set final data types last

Click **Close & Apply** when done.

## 3. Build the Date table
- Modeling tab → New Table
- Paste in the `DateTable = CALENDAR(...)` formula from `dax_measures.md`
- Add the calculated columns (Year, Month, Quarter, YearMonth)
- Right-click the table → **Mark as Date Table** → select the `Date` column

## 4. Build relationships
Go to Model view and connect:
- `Caregivers[CaregiverID]` → `Shifts[CaregiverID]` (1 to many)
- `Clients[ClientID]` → `Shifts[ClientID]` (1 to many)
- `ServiceTypes[ServiceTypeID]` → `Shifts[ServiceTypeID]` (1 to many)
- `DateTable[Date]` → `Shifts[ShiftDateClean]` (1 to many)

Confirm cross-filter direction is single (dimension → fact) for all four.

## 5. Add measures
- Create a new blank table called `Measures` (Modeling → New Table → `Measures = ROW("x", 0)`, then delete the placeholder column)
- Paste in every measure from `dax_measures.md`

## 6. Build report pages

**Page 1 — Executive Overview**
- Card visuals: Total Revenue, Scheduling Accuracy %, Active Clients
- Line chart: Total Revenue by YearMonth
- Slicers: Year, Region

**Page 2 — Caregiver Productivity**
- Table: CaregiverName, Total Billed Hours, Caregiver Rank, Avg Hours per Shift
- Bar chart: Total Billed Hours by Caregiver, sorted descending
- Drill-through set up from Page 1 into caregiver detail

**Page 3 — Client Utilization**
- Line/area chart: Client Utilization Rate over time
- Map visual: Region (if lat/long added, otherwise use a bar chart by Region)
- Table: Clients below a utilization threshold (flag as "at risk")

## 7. Polish
- Apply a consistent theme (View → Themes)
- Add tooltips to key visuals
- Add a title/text box explaining the dashboard's purpose on Page 1

## 8. Publish
- Publish to Web (Power BI Desktop → File → Publish → Publish to Web) if data is fully synthetic and safe to share publicly
- Save the `.pbix` file and add it to this repo (or link it if file size is large — GitHub has a 100MB file limit without Git LFS)

## 9. Screenshot everything
Add screenshots of all three pages into a `/screenshots` folder and reference them in the main `README.md`.
