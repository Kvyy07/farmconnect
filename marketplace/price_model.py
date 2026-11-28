import csv
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor

DATA_FILE = Path(__file__).with_name("price_data.csv")


def suggest_price(crop, month):
    crop = crop.strip().lower()
    months, prices = [], []
    with open(DATA_FILE, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            if row["crop"] == crop:
                months.append([int(row["month"])])
                prices.append(float(row["price"]))
    if not prices:
        return None  # we have no data for this crop

    model = RandomForestRegressor(random_state=42)
    model.fit(months, prices)
    return round(float(model.predict([[month]])[0]), 2)


if __name__ == "__main__":
    for name in ["tomato", "onion", "potato", "mango"]:
        print(name, suggest_price(name, 11))