import pandas as pd
import numpy as np
import random
from datetime import date, timedelta

random.seed(42)
np.random.seed(42)

# ---------- Caregivers ----------
first_names = ["Maria","James","Aisha","Robert","Linda","Carlos","Emily","David","Fatima","Michael",
               "Sarah","John","Grace","Daniel","Priya","Kevin","Nancy","Thomas","Olivia","Marcus"]
last_names = ["Johnson","Smith","Khan","Garcia","Williams","Brown","Davis","Miller","Ahmed","Wilson",
              "Moore","Taylor","Anderson","Thomas","Jackson","White","Harris","Martin","Clark","Lewis"]

regions = ["North Metro","South Metro","East County","West County"]
roles = ["CNA","HHA","LPN","Companion Caregiver"]

n_caregivers = 25
caregivers = []
for i in range(1, n_caregivers+1):
    fn, ln = random.choice(first_names), random.choice(last_names)
    caregivers.append({
        "CaregiverID": f"CG{i:03d}",
        "CaregiverName": f"{fn} {ln}",  # intentionally combined - split in Power Query
        "Role": random.choice(roles),
        "Region": random.choice(regions),
        "HireDate": (date(2021,1,1) + timedelta(days=random.randint(0,900))).isoformat()
    })
df_caregivers = pd.DataFrame(caregivers)

# ---------- Clients ----------
client_first = ["William","Dorothy","Frank","Betty","George","Helen","Arthur","Ruth","Walter","Mildred",
                "Harold","Doris","Raymond","Shirley","Eugene","Norma","Roy","Joan","Carl","Alice"]
client_last = ["Peterson","Thompson","Nguyen","Rodriguez","Lee","Walker","Hall","Allen","Young","King",
               "Wright","Scott","Green","Baker","Adams","Nelson","Carter","Mitchell","Perez","Roberts"]

n_clients = 40
clients = []
for i in range(1, n_clients+1):
    fn, ln = random.choice(client_first), random.choice(client_last)
    clients.append({
        "ClientID": f"CL{i:03d}",
        "ClientName": f"{fn} {ln}",
        "Region": random.choice(regions),
        "ServiceStartDate": (date(2021,6,1) + timedelta(days=random.randint(0,700))).isoformat()
    })
df_clients = pd.DataFrame(clients)

# ---------- Service Types ----------
service_types = [
    {"ServiceTypeID": "ST01", "ServiceType": "Personal Care", "Description": "Bathing, dressing, hygiene assistance"},
    {"ServiceTypeID": "ST02", "ServiceType": "Companionship", "Description": "Non-medical companionship and supervision"},
    {"ServiceTypeID": "ST03", "ServiceType": "Skilled Nursing", "Description": "LPN-level medical care"},
    {"ServiceTypeID": "ST04", "ServiceType": "Meal Preparation", "Description": "Meal planning and preparation"},
    {"ServiceTypeID": "ST05", "ServiceType": "Transportation", "Description": "Transport to appointments/errands"},
]
df_service_types = pd.DataFrame(service_types)

# ---------- Shifts (fact table, intentionally messy) ----------
start_date = date(2023,1,1)
end_date = date(2024,12,31)
total_days = (end_date - start_date).days

n_shifts = 3000
shifts = []
date_formats = ["%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y"]  # inconsistent formats on purpose

for i in range(1, n_shifts+1):
    cg = random.choice(caregivers)
    cl = random.choice(clients)
    st = random.choice(service_types)
    shift_date = start_date + timedelta(days=random.randint(0, total_days))
    fmt = random.choice(date_formats)
    date_str = shift_date.strftime(fmt)

    hours_scheduled = round(random.uniform(2, 8), 1)
    # introduce realistic variance between scheduled and worked hours
    variance = np.random.normal(0, 0.4)
    hours_worked = max(0, round(hours_scheduled + variance, 1))

    billing_rate = round(random.uniform(22, 38), 2)

    row = {
        "ShiftID": f"SH{i:05d}",
        "CaregiverID": cg["CaregiverID"],
        "ClientID": cl["ClientID"],
        "ServiceTypeID": st["ServiceTypeID"],
        "ShiftDate": date_str,
        "HoursScheduled": hours_scheduled,
        "HoursWorked": hours_worked,
        "BillingRate": billing_rate
    }
    shifts.append(row)

df_shifts = pd.DataFrame(shifts)

# Inject ~2% blank ClientID (unassigned shifts) - real-world data quality issue
blank_idx = df_shifts.sample(frac=0.02, random_state=1).index
df_shifts.loc[blank_idx, "ClientID"] = np.nan

# Inject ~3% duplicate rows (double data entry)
dupes = df_shifts.sample(frac=0.03, random_state=2)
df_shifts = pd.concat([df_shifts, dupes], ignore_index=True)

# Shuffle final shifts table
df_shifts = df_shifts.sample(frac=1, random_state=3).reset_index(drop=True)

# ---------- Save ----------
df_caregivers.to_csv("/home/claude/project/data/caregivers.csv", index=False)
df_clients.to_csv("/home/claude/project/data/clients.csv", index=False)
df_service_types.to_csv("/home/claude/project/data/service_types.csv", index=False)
df_shifts.to_csv("/home/claude/project/data/shifts.csv", index=False)

print("Caregivers:", df_caregivers.shape)
print("Clients:", df_clients.shape)
print("Service Types:", df_service_types.shape)
print("Shifts:", df_shifts.shape)
print("Blank ClientID rows:", df_shifts["ClientID"].isna().sum())
