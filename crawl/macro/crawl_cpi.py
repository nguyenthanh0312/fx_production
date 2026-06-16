import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://google.com"
}


target_countries = {
    "United States",
    "United Kingdom",
    "Japan",
    "Euro Area",
    "Canada"
}

# các indicators cần crawl
pages = {
    "cpi": "https://tradingeconomics.com/country-list/consumer-price-index-cpi?continent=g20",

    "core_consumer_prices":
        "https://tradingeconomics.com/country-list/core-consumer-prices?continent=g20"
}

all_results = []

for indicator, url in pages.items():

    print(f"\n Crawling: {indicator}")

    response = requests.get(url, headers=headers)

    soup = BeautifulSoup(response.text, "lxml")

    # bỏ header row
    rows = soup.select("table.table-heatmap tr")[1:]

    print("Rows found:", len(rows))

    for row in rows:

        cells = row.select("td")

        # tránh lỗi row thiếu cột
        if len(cells) < 5:
            continue

        country = cells[0].get_text(strip=True)

        # chỉ lấy các nước target
        if country not in target_countries:
            continue

        try:
            last_value = float(
                cells[1].get_text(strip=True).replace(",", "")
            )

            previous_value = float(
                cells[2].get_text(strip=True).replace(",", "")
            )

        except:
            last_value = None
            previous_value = None

        data = {
            "indicator": indicator,
            "country": country,
            "last": last_value,
            "previous": previous_value,
            "reference": cells[3].get_text(strip=True),
            "unit": cells[4].get_text(strip=True),
            "timestamp": (
                datetime.utcnow() + timedelta(hours=7)
            ).strftime("%Y-%m-%d %H:%M:%S")
        }

        all_results.append(data)

# in kết quả
for item in all_results:
    print(item)