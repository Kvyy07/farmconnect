import csv
from collections import defaultdict
from datetime import datetime
from statistics import median

CROPS = ["tomato", "onion", "potato"]
prices = defaultdict(list)  # (crop, region, year, month) -> prices per kg
seen = set()

with open("mandi_raw.csv", encoding="utf-8-sig", errors="replace", newline="") as file:
    for row in csv.DictReader(file):
        crop = (row["Commodity"] or "").strip().lower()
        if crop not in CROPS:
            continue
        try:
            quintal = float(row["Modal_Price"])
            date = datetime.strptime(row["Price Date"].strip(), "%m/%d/%Y")
        except (ValueError, TypeError, AttributeError):
            continue  # skip rows with a missing or broken price or date
        if not 100 <= quintal <= 20000:
            continue  # skip prices that look wrong
        key = tuple(row.values())
        if key in seen:
            continue  # skip exact duplicate rows
        seen.add(key)

        kg = quintal / 100  # 1 quintal = 100 kg
        state = (row["STATE"] or "").lower().replace(" ", "")
        prices[(crop, "All India", date.year, date.month)].append(kg)
        if state == "tamilnadu":
            prices[(crop, "Tamil Nadu", date.year, date.month)].append(kg)

with open("marketplace/price_history.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["crop", "region", "year", "month", "price", "records"])
    for crop in CROPS:
        tn_months = [k for k, v in prices.items()
                     if k[0] == crop and k[1] == "Tamil Nadu" and len(v) >= 20]
        region = "Tamil Nadu" if len(tn_months) >= 18 else "All India"
        keys = sorted(k for k, v in prices.items()
                      if k[0] == crop and k[1] == region and len(v) >= 20)
        for key in keys:
            writer.writerow([crop, region, key[2], key[3],
                             round(median(prices[key]), 2), len(prices[key])])
        print(f"{crop}: {region}, {len(keys)} months")
        if keys:
            print(f"   from {keys[0][3]}/{keys[0][2]} to {keys[-1][3]}/{keys[-1][2]}")