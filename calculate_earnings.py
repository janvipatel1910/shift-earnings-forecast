import csv
from collections import defaultdict

NIGHT_PREMIUM_PER_HOUR = 1.00  # banavelo number, real SSP nathi

# Employees vancho (employee_id thi sodhi shakay tem)
with open("employees.csv") as f:
    employees = {e["employee_id"]: e for e in csv.DictReader(f)}

# Dar employee + mahina mate kalak bhega karo
totals = defaultdict(lambda: {"total_hours": 0.0, "night_hours": 0.0})

with open("shifts.csv") as f:
    for s in csv.DictReader(f):
        month = s["date"][:7]  # jem ke "2026-09"
        key = (s["employee_id"], month)
        hours = float(s["hours_worked"])
        totals[key]["total_hours"] += hours
        if s["shift_type"] == "night":
            totals[key]["night_hours"] += hours

# Kamani calculate karo
rows = []
for (emp_id, month), t in sorted(totals.items()):
    emp = employees[emp_id]
    rate = float(emp["hourly_rate"])
    base_pay = t["total_hours"] * rate
    night_premium = t["night_hours"] * NIGHT_PREMIUM_PER_HOUR

    rows.append({
        "employee_id": emp_id,
        "month": month,
        "role": emp["role"],
        "total_hours": round(t["total_hours"], 2),
        "night_hours": round(t["night_hours"], 2),
        "base_pay": round(base_pay, 2),
        "night_premium": round(night_premium, 2),
        "gross_pay": round(base_pay + night_premium, 2),
    })

with open("monthly_earnings.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"{len(rows)} rows saved to monthly_earnings.csv\n")
print("Example: E001")
for r in rows:
    if r["employee_id"] == "E001":
        print(f"  {r['month']}: {r['total_hours']} hrs "
              f"({r['night_hours']} night) -> £{r['gross_pay']}")
