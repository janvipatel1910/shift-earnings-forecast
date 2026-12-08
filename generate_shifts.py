import csv
import random
from datetime import date, datetime, timedelta

random.seed(42)

START = date(2026, 9, 1)
END = date(2026, 11, 30)
SHIFT_LENGTH = 8  # kalak
SHIFT_STARTS = {"early": 6, "late": 14, "night": 22}  # shift kyare shuru thay

# Step 1 ma banavela employees vancho
with open("employees.csv") as f:
    employees = list(csv.DictReader(f))

shifts = []
for emp in employees:
    contract_hours = float(emp["contract_hours_per_week"])
    week_start = START

    while week_start <= END:
        # contract pramane ketli shifts
        n_shifts = round(contract_hours / SHIFT_LENGTH)
        # 20% chance ke aa week extra shift kare
        if random.random() < 0.2:
            n_shifts += 1

        work_days = random.sample(range(7), min(n_shifts, 7))

        for d in sorted(work_days):
            day = week_start + timedelta(days=d)
            if day > END:
                continue

            shift_type = random.choices(
                list(SHIFT_STARTS.keys()), weights=[45, 40, 15]
            )[0]

            planned_start = datetime.combine(day, datetime.min.time()) + timedelta(
                hours=SHIFT_STARTS[shift_type]
            )
            clock_in = planned_start + timedelta(minutes=random.randint(-10, 5))
            clock_out = planned_start + timedelta(
                hours=SHIFT_LENGTH, minutes=random.randint(-5, 20)
            )
            hours_worked = round((clock_out - clock_in).total_seconds() / 3600, 2)

            shifts.append({
                "employee_id": emp["employee_id"],
                "date": day.isoformat(),
                "shift_type": shift_type,
                "clock_in": clock_in.strftime("%Y-%m-%d %H:%M"),
                "clock_out": clock_out.strftime("%Y-%m-%d %H:%M"),
                "hours_worked": hours_worked,
            })

        week_start += timedelta(days=7)

with open("shifts.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=shifts[0].keys())
    writer.writeheader()
    writer.writerows(shifts)

night_count = sum(1 for s in shifts if s["shift_type"] == "night")
print(f"{len(shifts)} shifts saved to shifts.csv")
print(f"Night shifts: {night_count}")
