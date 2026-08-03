import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

# ---------- Load data ----------
shifts = pd.read_csv("/home/claude/project/data/shifts.csv")
caregivers = pd.read_csv("/home/claude/project/data/caregivers.csv")
clients = pd.read_csv("/home/claude/project/data/clients.csv")

# Clean dates (mixed formats) for the mockup calc
def parse_date(s):
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d-%b-%Y"):
        try:
            return pd.to_datetime(s, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.NaT

shifts["Date"] = shifts["ShiftDate"].apply(parse_date)
shifts = shifts.drop_duplicates(subset="ShiftID")
shifts["Revenue"] = shifts["HoursWorked"] * shifts["BillingRate"]

# ---------- KPIs ----------
total_revenue = shifts["Revenue"].sum()
sched_accuracy = shifts["HoursWorked"].sum() / shifts["HoursScheduled"].sum()
active_clients = shifts.loc[shifts["HoursWorked"] > 0, "ClientID"].nunique()

# Monthly revenue trend
monthly = shifts.dropna(subset=["Date"]).set_index("Date").resample("ME")["Revenue"].sum()

# Top caregivers by billed hours
cg_hours = shifts.groupby("CaregiverID")["HoursWorked"].sum().sort_values(ascending=False).head(8)
cg_hours = cg_hours.rename(index=caregivers.set_index("CaregiverID")["CaregiverName"].to_dict())

# ---------- Style ----------
BG = "#F3F2F1"
CARD = "#FFFFFF"
NAVY = "#243A5E"
ACCENT = "#2E7DAF"
ACCENT2 = "#5BA3D0"
TEXT_DARK = "#20293A"
TEXT_MUTED = "#6B7686"

plt.rcParams["font.family"] = "DejaVu Sans"

fig = plt.figure(figsize=(14, 8), facecolor=BG)
gs = GridSpec(4, 4, figure=fig, hspace=0.9, wspace=0.5,
              left=0.04, right=0.97, top=0.88, bottom=0.05)

# ---------- Title bar ----------
fig.text(0.04, 0.955, "Home Care Operations \u2014 Executive Overview", fontsize=20, fontweight="bold", color=NAVY)
fig.text(0.04, 0.925, "Caregiver scheduling, billing & client utilization  |  Region: All  |  Year: 2023\u20132024",
         fontsize=10.5, color=TEXT_MUTED)

def kpi_card(ax, label, value, sub, color):
    ax.set_facecolor(CARD)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([])
    ax.add_patch(patches.FancyBboxPatch((0.02, 0.05), 0.96, 0.9, boxstyle="round,pad=0.02,rounding_size=0.04",
                                         linewidth=0, facecolor=CARD, transform=ax.transAxes))
    ax.text(0.09, 0.68, label, fontsize=11, color=TEXT_MUTED, transform=ax.transAxes)
    ax.text(0.09, 0.32, value, fontsize=26, fontweight="bold", color=color, transform=ax.transAxes)
    ax.text(0.09, 0.12, sub, fontsize=9, color=TEXT_MUTED, transform=ax.transAxes)

ax_kpi1 = fig.add_subplot(gs[0, 0]); kpi_card(ax_kpi1, "TOTAL REVENUE", f"${total_revenue:,.0f}", "FY 2023\u20132024", NAVY)
ax_kpi2 = fig.add_subplot(gs[0, 1]); kpi_card(ax_kpi2, "SCHEDULING ACCURACY", f"{sched_accuracy*100:.1f}%", "Worked vs. scheduled hrs", ACCENT)
ax_kpi3 = fig.add_subplot(gs[0, 2]); kpi_card(ax_kpi3, "ACTIVE CLIENTS", f"{active_clients}", f"of {clients.shape[0]} total clients", ACCENT2)
ax_kpi4 = fig.add_subplot(gs[0, 3]); kpi_card(ax_kpi4, "TOTAL SHIFTS", f"{shifts.shape[0]:,}", "after de-duplication", TEXT_DARK)

# ---------- Revenue trend line chart ----------
ax_line = fig.add_subplot(gs[1:3, 0:3])
ax_line.set_facecolor(CARD)
for spine in ["top", "right"]:
    ax_line.spines[spine].set_visible(False)
for spine in ["left", "bottom"]:
    ax_line.spines[spine].set_color("#D8DCE2")

ax_line.plot(monthly.index, monthly.values, color=ACCENT, linewidth=2.5, marker="o", markersize=4)
ax_line.fill_between(monthly.index, monthly.values, color=ACCENT, alpha=0.08)
ax_line.set_title("Revenue by Month", fontsize=13, fontweight="bold", color=TEXT_DARK, loc="left", pad=10)
ax_line.tick_params(colors=TEXT_MUTED, labelsize=8.5)
ax_line.grid(axis="y", color="#E5E8EC", linewidth=0.8)
ax_line.set_axisbelow(True)
fig.autofmt_xdate(rotation=30)

# ---------- Caregiver productivity bar chart ----------
ax_bar = fig.add_subplot(gs[1:3, 3])
ax_bar.set_facecolor(CARD)
for spine in ["top", "right"]:
    ax_bar.spines[spine].set_visible(False)
for spine in ["left", "bottom"]:
    ax_bar.spines[spine].set_color("#D8DCE2")

bars = ax_bar.barh(cg_hours.index[::-1], cg_hours.values[::-1], color=ACCENT2, height=0.6)
ax_bar.set_title("Top Caregivers (Billed Hrs)", fontsize=12, fontweight="bold", color=TEXT_DARK, loc="left", pad=10)
ax_bar.tick_params(colors=TEXT_MUTED, labelsize=8)
ax_bar.grid(axis="x", color="#E5E8EC", linewidth=0.8)
ax_bar.set_axisbelow(True)

# ---------- Bottom strip: service type breakdown ----------
ax_bottom = fig.add_subplot(gs[3, :])
ax_bottom.set_facecolor(CARD)
for spine in ax_bottom.spines.values():
    spine.set_visible(False)
ax_bottom.set_xticks([]); ax_bottom.set_yticks([])

service_types = pd.read_csv("/home/claude/project/data/service_types.csv")
svc_rev = shifts.groupby("ServiceTypeID")["Revenue"].sum()
svc_rev.index = svc_rev.index.map(service_types.set_index("ServiceTypeID")["ServiceType"].to_dict())
svc_rev = svc_rev.sort_values(ascending=False)

n = len(svc_rev)
colors_strip = [NAVY, ACCENT, ACCENT2, "#8FC1E3", "#B7D9EC"]
for i, (name, val) in enumerate(svc_rev.items()):
    x = 0.02 + i * (0.96/n)
    ax_bottom.text(x, 0.75, name, fontsize=9.5, color=TEXT_MUTED, transform=ax_bottom.transAxes)
    ax_bottom.text(x, 0.25, f"${val:,.0f}", fontsize=14, fontweight="bold", color=colors_strip[i % len(colors_strip)], transform=ax_bottom.transAxes)

fig.text(0.04, 0.015, "Mockup dashboard \u2014 built in Python from the project's synthetic dataset. Rebuild in Power BI following docs/build_guide.md.",
         fontsize=8, color=TEXT_MUTED, style="italic")

plt.savefig("/home/claude/project/screenshots/executive_overview_mockup.png", dpi=160, facecolor=BG, bbox_inches="tight")
print("Saved.")
