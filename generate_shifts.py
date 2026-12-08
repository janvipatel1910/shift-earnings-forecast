import csv
import random
from datetime import date, datetime, timedelta

random.seed(42)

START = date(2026, 9, 1)
END = date(2026, 11, 30)
SHIFT_LENGTH = 8
SHIFT_STARTS = {"early": 6, "late": 14, "night": 22}

# Realistic patterns (minutes)
ROLE_EXTRA = {"Team Member": 0, "Team Leader": 5, "Duty Manager": 15}
NIGHT_EXTRA = 25      # closing + cleaning
WEEKEND_EXTRA = 12    # busy days

with open("employees.csv") as f:
    employees = list(csv.DictReader(f))

# Dar employee ni potani habit
habits = {}
for emp in employees:
    habits[emp["employee_id"]] = {
        "in_offset": random.randint(-12, 3),   # ketla vahela/modha aave
        "stay_late": random.randint(0, 30),    # ketla modha nikle
    }

shifts = []
for emp in employees:
    emp_id = emp["employee_id"]
    habit = habits[emp_id]
    contract_hours = float(emp["contract_hours_per_week"])
    week_start = START

    while week_start <= END:
        n_shifts = round(contract_hours / SHIFT_LENGTH)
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

            clock_in = planned_start + timedelta(
                minutes=habit["in_offset"] + random.randint(-3, 3)
            )

            extra = habit["stay_late"] + ROLE_EXTRA[emp["role"]]
            if shift_type == "night":
                extra += NIGHT_EXTRA
            if day.weekday() >= 5:
                extra += WEEKEND_EXTRA
            extra += random.randint(-5, 5)  # thodo random farak

            clock_out = planned_start + timedelta(hours=SHIFT_LENGTH, minutes=extra)
            hours_worked = round((clock_out - clock_in).total_seconds() / 3600, 2)

            shifts.append({
                "employee_id": emp_id,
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
