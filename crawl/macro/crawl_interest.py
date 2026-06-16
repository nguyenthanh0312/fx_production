import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
url = "https://tradingeconomics.com/country-list/consumer-price-index-cpi?continent=g20"

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://google.com"
}

countries = {
    "United States",
    "United Kingdom",
    "Euro Area",
    "Canada",
    "Japan"
}

pages = {
    "core_inflation_rate":
        "https://tradingeconomics.com/country-list/core-inflation-rate",

    "inflation_rate":
        "https://tradingeconomics.com/country-list/inflation-rate",

    "inflation_rate_mom":
        "https://tradingeconomics.com/country-list/inflation-rate-mom"
}

all_data = []

for indicator, url in pages.items():

    print(f"\n Crawling {indicator}")

    response = requests.get(
        url,
        headers=headers
    )

    soup = BeautifulSoup(response.text, "lxml")

    rows = soup.select("table.table-heatmap tr")[1:]

    for row in rows:

        cells = row.select("td")

        if len(cells) < 5:
            continue

        country = cells[0].get_text(strip=True)

        if country not in countries:
            continue

        data = {
            "indicator": indicator,
            "country": country,
            "last": cells[1].get_text(strip=True),
            "previous": cells[2].get_text(strip=True),
            "reference": cells[3].get_text(strip=True),
            "unit": cells[4].get_text(strip=True),
            "timestamp": (datetime.utcnow() + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
        }

        all_data.append(data)

for item in all_data:
    print(item)