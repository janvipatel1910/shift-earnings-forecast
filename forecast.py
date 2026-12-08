import csv
import sys
import math
from datetime import date

TODAY = date(2026, 11, 15)        # "aaje" ni tarikh (test mate)
SHIFT_LENGTH = 8                   # rota ni shift na kalak
NIGHT_PREMIUM_PER_HOUR = 1.00      # banavelo number
PENDING_DAYS = 2                   # chhella 2 divas haju approve nathi

# Terminal mathi employee ID ane target lo
emp_id = sys.argv[1] if len(sys.argv) > 1 else "E001"
target = float(sys.argv[2]) if len(sys.argv) > 2 else 1000

with open("employees.csv") as f:
    employees = {e["employee_id"]: e for e in csv.DictReader(f)}

if emp_id not in employees:
    print(f"Employee {emp_id} malyo nahi")
    sys.exit(1)

rate = float(employees[emp_id]["hourly_rate"])
month = TODAY.strftime("%Y-%m")

approved = pending = planned = 0.0
planned_shifts = 0

with open("shifts.csv") as f:
    for s in csv.DictReader(f):
        if s["employee_id"] != emp_id or not s["date"].startswith(month):
            continue

        day = date.fromisoformat(s["date"])

        if day < TODAY:
            hours = float(s["hours_worked"])       # real clock-in/out
        else:
            hours = SHIFT_LENGTH                   # rota pramane

        pay = hours * rate
        if s["shift_type"] == "night":
            pay += hours * NIGHT_PREMIUM_PER_HOUR

        if day >= TODAY:
            planned += pay
            planned_shifts += 1
        elif (TODAY - day).days <= PENDING_DAYS:
            pending += pay
        else:
            approved += pay

forecast = approved + pending + planned

print(f"\nEmployee {emp_id} ({employees[emp_id]['role']}) - {month}")
print(f"Aaje: {TODAY}\n")
print(f"  Approved:            £{approved:8.2f}")
print(f"  Pending approval:    £{pending:8.2f}")
print(f"  Rota ({planned_shifts} shifts baaki): £{planned:8.2f}")
print(f"  ---------------------------------")
print(f"  Forecast:            £{forecast:8.2f}")
print(f"  Target:              £{target:8.2f}\n")

gap = target - forecast
if gap > 0:
    one_shift = SHIFT_LENGTH * rate
    extra = math.ceil(gap / one_shift)
    print(f"  £{gap:.2f} ochha che -> {extra} extra shift(s) ni jarur")
    print(f"  (1 day shift = £{one_shift:.2f})")
else:
    print(f"  Target puro thashe (£{-gap:.2f} vadhare) ✓")
