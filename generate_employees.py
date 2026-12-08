import csv
import random

random.seed(42)  # dar vakhte same data bane

# Banavela roles ane hourly rates (real SSP numbers nathi)
roles = {
    "Team Member": 12.50,
    "Team Leader": 13.50,
    "Duty Manager": 15.00,
}

employees = []
for i in range(1, 21):  # 20 employees
    role = random.choices(
        list(roles.keys()),
        weights=[14, 4, 2]  # vadhare team members, ochha managers
    )[0]
    employees.append({
        "employee_id": f"E{i:03d}",
        "role": role,
        "hourly_rate": roles[role],
        "contract_hours_per_week": random.choice([16, 20, 30, 37.5]),
    })

with open("employees.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=employees[0].keys())
    writer.writeheader()
    writer.writerows(employees)

print(f"{len(employees)} employees saved to employees.csv")

