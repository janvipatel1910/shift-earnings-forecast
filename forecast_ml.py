import sys
import math
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

TODAY = pd.Timestamp("2026-11-15")
SHIFT_LENGTH = 8.0
NIGHT_PREMIUM_PER_HOUR = 1.00

emp_id = sys.argv[1] if len(sys.argv) > 1 else "E001"
target = float(sys.argv[2]) if len(sys.argv) > 2 else 1000

shifts = pd.read_csv("shifts.csv")
employees = pd.read_csv("employees.csv")
df = shifts.merge(employees, on="employee_id")
df["date"] = pd.to_datetime(df["date"])
df["day_of_week"] = df["date"].dt.day_of_week
df["is_night"] = df["shift_type"] == "night"

features = ["employee_id", "role", "shift_type", "day_of_week"]
X = pd.get_dummies(df[features], columns=["employee_id", "role", "shift_type"])

is_past = df["date"] < TODAY
in_month = (df["date"].dt.year == TODAY.year) & (df["date"].dt.month == TODAY.month)
is_future = in_month & ~is_past

# Model fakt bhutkal na data par sikhe
model = RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42)
model.fit(X[is_past], df.loc[is_past, "hours_worked"])

# Bhutkal = sacha kalak; bhavishya = rota (8) ke ML prediction
df["rota_hours"] = df["hours_worked"]
df.loc[is_future, "rota_hours"] = SHIFT_LENGTH
df["ml_hours"] = df["hours_worked"]
df.loc[is_future, "ml_hours"] = model.predict(X[is_future])

def pay(hours):
    return hours * df["hourly_rate"] + hours * NIGHT_PREMIUM_PER_HOUR * df["is_night"]

df["actual_pay"] = pay(df["hours_worked"])
df["rota_pay"] = pay(df["rota_hours"])
df["ml_pay"] = pay(df["ml_hours"])

# Badha employees: November forecast vs sachi kamani
month = df[in_month].groupby("employee_id")[["actual_pay", "rota_pay", "ml_pay"]].sum()
rota_err = (month["rota_pay"] - month["actual_pay"]).abs().mean()
ml_err = (month["ml_pay"] - month["actual_pay"]).abs().mean()

print(f"\nForecast on {TODAY.date()} - all {len(month)} employees")
print(f"  Average error (rota 8 hrs): £{rota_err:6.2f}")
print(f"  Average error (ML model):   £{ml_err:6.2f}")

# Ek employee nu detail
if emp_id not in month.index:
    print(f"\nEmployee {emp_id} malyo nahi")
    sys.exit(1)

e = df[in_month & (df["employee_id"] == emp_id)]
earned = e.loc[e["date"] < TODAY, "actual_pay"].sum()
remaining = e.loc[e["date"] >= TODAY, "ml_pay"].sum()
n_left = int((e["date"] >= TODAY).sum())
forecast = earned + remaining
actual = month.loc[emp_id, "actual_pay"]
rate = e["hourly_rate"].iloc[0]

print(f"\nEmployee {emp_id} ({e['role'].iloc[0]})")
print(f"  Earned so far:              £{earned:8.2f}")
print(f"  Remaining ({n_left} shifts, ML):    £{remaining:8.2f}")
print(f"  ML forecast:                £{forecast:8.2f}")
print(f"  (Actual, for checking):     £{actual:8.2f}")
print(f"  Target:                     £{target:8.2f}")

gap = target - forecast
if gap > 0:
    one_shift = SHIFT_LENGTH * rate
    print(f"  £{gap:.2f} short -> {math.ceil(gap / one_shift)} extra shift(s) needed")
else:
    print(f"  On track (£{-gap:.2f} above target) ✓")
