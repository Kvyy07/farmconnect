import csv
import calendar
from datetime import date
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor

DATA_FILE = Path(__file__).with_name("price_history.csv")
TEST_MONTHS = 6


def load_history(crop):
    with open(DATA_FILE, newline="", encoding="utf-8") as file:
        return [row for row in csv.DictReader(file) if row["crop"] == crop]


def month_number(row):
    return int(row["year"]) * 12 + int(row["month"]) - 1


def train(pairs):
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit([x for x, y in pairs], [y for x, y in pairs])
    return model


def analyse(crop):
    rows = load_history(crop.strip().lower())
    if len(rows) < 18:
        return None  # not enough months to test a prediction

    # Input: [last month's price, month being predicted]. Output: that month's price
    pairs = []
    for old, new in zip(rows, rows[1:]):
        if month_number(new) - month_number(old) == 1:
            pairs.append(([float(old["price"]), int(new["month"])], float(new["price"])))

    # Test: predict each of the last months using only the months before it
    model_errors, simple_errors = [], []
    for i in range(len(pairs) - TEST_MONTHS, len(pairs)):
        x, actual = pairs[i]
        predicted = train(pairs[:i]).predict([x])[0]
        model_errors.append(abs(predicted - actual))
        simple_errors.append(abs(x[0] - actual))  # "same as last month"

    model_error = sum(model_errors) / TEST_MONTHS
    simple_error = sum(simple_errors) / TEST_MONTHS

    last = rows[-1]
    last_price = float(last["price"])
    next_month = int(last["month"]) % 12 + 1
    next_year = int(last["year"]) + (next_month == 1)

    if model_error < simple_error:
        method, error = "Random Forest", model_error
        forecast = train(pairs).predict([[last_price, next_month]])[0]
    else:
        method, error = "Same as last month", simple_error
        forecast = last_price

    change = forecast - last_price
    if abs(change) <= error:
        advice = "No clear signal: the expected change is within the usual error."
    elif change > 0:
        advice = "The estimate is higher: waiting may help, if the crop can be stored."
    else:
        advice = "The estimate is lower: selling sooner may help."
    upcoming = []
    for step in range(1, 4):
        month = (date.today().month - 1 + step) % 12 + 1
        values = [float(r["price"]) for r in rows if int(r["month"]) == month]
        if values:
            upcoming.append({"name": calendar.month_name[month], "low": min(values),
                             "high": max(values), "years": len(values)})

    return {
        "upcoming": upcoming,
        "region": last["region"],
        "labels": [f'{r["month"]}/{r["year"]}' for r in rows],
        "prices": [float(r["price"]) for r in rows],
        "last_label": f'{last["month"]}/{last["year"]}',
        "last_price": round(last_price, 2),
        "next_label": f"{next_month}/{next_year}",
        "forecast": round(float(forecast), 2),
        "method": method,
        "model_error": round(float(model_error), 2),
        "simple_error": round(simple_error, 2),
        "error": round(float(error), 2),
        "advice": advice,
    }


if __name__ == "__main__":
    for name in ["tomato", "onion", "potato"]:
        result = analyse(name)
        if result is None:
            print(name, "-> not enough data")
            continue
        print(name, "-> last", result["last_label"], result["last_price"],
              "| estimate", result["next_label"], result["forecast"])
        print("   model error", result["model_error"],
              "| simple error", result["simple_error"], "| using", result["method"])