import requests
from bs4 import BeautifulSoup
import json
import time
import random
from datetime import datetime
from pathlib import Path

# ==========================
# CONFIG
# ==========================
COUNTRY = "uzbekistan"

CITIES = [
    "tashkent", "samarkand", "bukhara", "andijan", "namangan",
    "qarshi", "nukus", "termez", "urgench", "fergana",
    "jizzakh", "navoi", "gulistan", "angren", "bekabad",
    "chirchiq", "almalyk", "kattakurgan", "khiva", "zarafshan"
]

BASE_URL = "https://www.timeanddate.com/weather"
OUTPUT_FILE = Path("weather_data.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"
}

REQUEST_DELAY = (1.5, 3.5)  # random delay range
TIMEOUT = 10

# ==========================
# LOAD EXISTING DATA
# ==========================
if OUTPUT_FILE.exists():
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        all_data = json.load(f)
else:
    all_data = []

# ==========================
# SCRAPING
# ==========================
def scrape_city(city):
    url = f"{BASE_URL}/{COUNTRY}/{city}"
    print(f"Scraping {city}...")

    try:
        r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        r.raise_for_status()
    except Exception as e:
        print("Error:", e)
        return []

    soup = BeautifulSoup(r.text, "html.parser")
    table = soup.find("table", class_="zebra")

    if not table:
        return []

    rows = table.find_all("tr")[1:]
    results = []

    for row in rows:
        cols = row.find_all("td")
        if len(cols) < 3:
            continue

        results.append({
            "city": city.title(),
            "time": cols[0].text.strip(),
            "condition": cols[1].text.strip(),
            "temperature": cols[2].text.strip(),
            "scraped_at": datetime.utcnow().isoformat() + "Z",
            "source": url
        })

    return results

# ==========================
# MAIN LOOP
# ==========================
for city in CITIES:
    city_data = scrape_city(city)
    all_data.extend(city_data)

    # polite random delay
    time.sleep(random.uniform(*REQUEST_DELAY))

# ==========================
# SAVE (APPEND MODE)
# ==========================
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=2)

print(f"\nTotal records stored: {len(all_data)}")
