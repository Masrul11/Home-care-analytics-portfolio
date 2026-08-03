# Power Query Steps

Detailed cleaning steps applied to each table in Power Query Editor. Screenshots of the Applied Steps pane should be added here once built.

## shifts.csv — the hardest table

**1. Standardize inconsistent date formats**

The `ShiftDate` column mixes three formats: `2024-04-05`, `05/29/2023`, `15-Oct-2024`. A single `Date.FromText` call fails on mixed formats, so a conditional custom column handles all three:

```
= Table.AddColumn(#"Previous Step", "ShiftDateClean", each
    if Text.Contains([ShiftDate], "-") and Text.Length(Text.BetweenDelimiters([ShiftDate], "-", "-")) <= 2 and not List.Contains({"Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"}, Text.Start([ShiftDate], 3))
        then Date.FromText([ShiftDate])  // handles YYYY-MM-DD
    else if Text.Contains([ShiftDate], "/")
        then Date.FromText([ShiftDate])  // handles MM/DD/YYYY
    else
        Date.FromText([ShiftDate], "en-US")  // handles DD-Mon-YYYY
    , type date)
```

*(Simpler alternative used in practice: split into three queries by detecting the separator character, transform each subset, then append back together — easier to audit and debug than one nested conditional.)*

**2. Remove duplicate rows**

Right-click → Remove Duplicates on `ShiftID`, or explicitly:
```
= Table.Distinct(#"Previous Step", {"ShiftID"})
```
This removes the ~3% duplicate shift records caused by double data entry.

**3. Handle blank ClientID**

Rather than dropping rows with missing `ClientID` (which would understate total hours/revenue), replace with a flag to preserve visibility:
```
= Table.ReplaceValue(#"Previous Step", null, "UNASSIGNED", Replacer.ReplaceValue, {"ClientID"})
```
A corresponding "Unassigned" row is added to `clients.csv` so the relationship doesn't break.

**4. Set correct data types**
- ShiftID, CaregiverID, ClientID, ServiceTypeID → Text
- ShiftDateClean → Date
- HoursScheduled, HoursWorked, BillingRate → Decimal Number

## caregivers.csv

**Split combined name field**

`CaregiverName` ("Robert Johnson") is split via Split Column → By Delimiter → Space, into `FirstName` and `LastName`. This is a common real-world quirk — source systems often store full names as one field.

## clients.csv

No major cleaning needed beyond type-setting `ServiceStartDate` as Date. Add one manual row: `ClientID = "UNASSIGNED"`, `ClientName = "Unassigned/Unknown"` to match the flag applied in shifts.

## Custom Date table

Built independently of the raw `ShiftDate` column, using DAX (not Power Query) so time intelligence functions work correctly:
```
DateTable = CALENDAR(DATE(2023,1,1), DATE(2024,12,31))
```
Then extended with calculated columns for Year, Month, Quarter, and a Year-Month sort key — see `dax_measures.md`.
