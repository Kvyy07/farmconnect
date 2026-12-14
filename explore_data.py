import csv
import re
from collections import Counter

CROPS = {"tomato", "onion", "potato"}
states = {crop: Counter() for crop in CROPS}
date_styles = Counter()
years = Counter()
max_first = max_second = 0

with open("mandi_raw.csv", encoding="utf-8-sig", errors="replace", newline="") as file:
    for row in csv.DictReader(file):
        crop = (row["Commodity"] or "").strip().lower()
        price = (row["Modal_Price"] or "").strip()
        date = (row["Price Date"] or "").strip()
        if crop not in CROPS or not price or not date:
            continue
        states[crop][(row["STATE"] or "").strip().title()] += 1
        date_styles[re.sub(r"\d", "9", date)] += 1
        match = re.match(r"(\d{1,2})[/-](\d{1,2})[/-](\d{4})$", date)
        if match:
            max_first = max(max_first, int(match[1]))
            max_second = max(max_second, int(match[2]))
            years[match[3]] += 1

for crop, counter in states.items():
    print(crop.upper(), "total:", sum(counter.values()))
    print("  Tamil Nadu:", counter["Tamil Nadu"])
    print("  Top states:", counter.most_common(4))

print("Date styles:", date_styles.most_common(6))
print("Years:", sorted(years.items()))
print("Largest first and second date numbers:", max_first, max_second)