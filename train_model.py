import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

# Data load karo ane jodo
shifts = pd.read_csv("shifts.csv")
employees = pd.read_csv("employees.csv")
df = shifts.merge(employees, on="employee_id")

df["date"] = pd.to_datetime(df["date"])
df["day_of_week"] = df["date"].dt.day_of_week  # 0 = Monday

# Features (model shu joi ne predict kare) ane target (shu predict karvu)
features = ["employee_id", "role", "shift_type", "day_of_week"]
X = pd.get_dummies(df[features], columns=["employee_id", "role", "shift_type"])
y = df["hours_worked"]

# Sept-Oct = training, November = test
is_train = df["date"] < "2026-11-01"
X_train, X_test = X[is_train], X[~is_train]
y_train, y_test = y[is_train], y[~is_train]

# A. Rota: hammesha 8 kalak
mae_rota = mean_absolute_error(y_test, [8.0] * len(y_test))

# B. Average: training nu average
avg = y_train.mean()
mae_avg = mean_absolute_error(y_test, [avg] * len(y_test))

# C. ML model
model = RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42)
model.fit(X_train, y_train)
mae_model = mean_absolute_error(y_test, model.predict(X_test))

print(f"Training shifts: {len(y_train)}, Test shifts: {len(y_test)}\n")
print("Average error per shift (November):")
print(f"  A. Rota (8 hrs):        {mae_rota * 60:5.1f} minutes")
print(f"  B. Average ({avg:.2f} hrs): {mae_avg * 60:5.1f} minutes")
print(f"  C. ML model:            {mae_model * 60:5.1f} minutes")
