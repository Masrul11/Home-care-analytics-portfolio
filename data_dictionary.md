# Data Dictionary

## caregivers.csv (Dimension)
| Column | Type | Description |
|---|---|---|
| CaregiverID | Text | Unique caregiver identifier (e.g., CG001) |
| CaregiverName | Text | Full name — **combined field, split in Power Query** into FirstName/LastName |
| Role | Text | CNA, HHA, LPN, or Companion Caregiver |
| Region | Text | Service region (North/South Metro, East/West County) |
| HireDate | Date | Date caregiver was hired |

## clients.csv (Dimension)
| Column | Type | Description |
|---|---|---|
| ClientID | Text | Unique client identifier (e.g., CL001) |
| ClientName | Text | Client full name |
| Region | Text | Client's service region |
| ServiceStartDate | Date | Date client began receiving services |

## service_types.csv (Dimension)
| Column | Type | Description |
|---|---|---|
| ServiceTypeID | Text | Unique service type identifier |
| ServiceType | Text | Category name (Personal Care, Companionship, Skilled Nursing, Meal Preparation, Transportation) |
| Description | Text | Plain-language description of the service |

## shifts.csv (Fact table)
| Column | Type | Description | Data Quality Note |
|---|---|---|---|
| ShiftID | Text | Unique shift record identifier | ~3% of rows are intentional duplicates |
| CaregiverID | Text | Links to caregivers.csv | |
| ClientID | Text | Links to clients.csv | ~2% of rows are blank ("Unassigned") |
| ServiceTypeID | Text | Links to service_types.csv | |
| ShiftDate | Text | Date of the shift | **Mixed formats on purpose**: `YYYY-MM-DD`, `MM/DD/YYYY`, `DD-Mon-YYYY` |
| HoursScheduled | Decimal | Hours the shift was scheduled for | |
| HoursWorked | Decimal | Hours actually worked/billed | Naturally varies from scheduled (realistic variance) |
| BillingRate | Decimal | Hourly billing rate for the shift | |

This mirrors real operational data: multiple date formats from different source systems, occasional missing foreign keys from manual entry, and duplicate records from double data entry — all of which get resolved in Power Query rather than assumed away.
