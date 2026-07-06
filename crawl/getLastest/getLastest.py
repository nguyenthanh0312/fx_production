# pyrefly: ignore [missing-import]
from playwright.async_api import async_playwright
import re
from pathlib import Path
from datetime import datetime
import asyncio

PAIRS = [
    {
        "symbol": "EUR/USD",
        "url": 'https://vn.investing.com/currencies/eur-usd-historical-data',
        'instrument': "Forex",
        'source': "investingvn.com"
    },
    {
        "symbol": "USD/JPY",
        "url": 'https://vn.investing.com/currencies/usd-jpy-historical-data',
        'instrument': "Forex",
        'source': "investingvn.com"
    },
    {
        "symbol": "GBP/USD",
        "url": 'https://vn.investing.com/currencies/gbp-usd-historical-data',
        'instrument': "Forex",
        'source': "investingvn.com"
    },
    {
        "symbol": "USD/CAD",
        "url": 'https://vn.investing.com/currencies/usd-cad-historical-data',
        'instrument': "Forex",
        'source': "investingvn.com"
    },
    {
        "symbol": "AUD/USD",
        "url": 'https://vn.investing.com/currencies/aud-usd-historical-data',
        'instrument': "Forex",
        'source': "investingvn.com"
    },
    {
        "symbol": "Gold",
        "url": 'https://vn.investing.com/commodities/gold-historical-data',
        'instrument': "Commodity",
        'source': "investingvn.com"
    },
    {
        'symbol': 'DXY',
        'url': 'https://vn.investing.com/currencies/us-dollar-index-historical-data',
        'instrument': "Index",
        'source': "investingvn.com"
    },
    {
        'symbol': 'Brent_Oil',
        'url': 'https://vn.investing.com/commodities/brent-oil-historical-data',
        'instrument': "Commodity",
        'source': "investingvn.com"
    },
    {
        'symbol': 'WTI_Oil',
        'url': 'https://vn.investing.com/commodities/crude-oil-historical-data',
        'instrument': "Commodity",
        'source': "investingvn.com"
    }
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/90.0.4430.93 Safari/537.36"
}

async def fetch_pair_data(pair, page):
    """Lấy dữ liệu cho một pair"""
    try:
        try:
            await page.goto(
                pair['url'],
                timeout=60000,
                wait_until="domcontentloaded"
            )
        except Exception as e:
            print(f"⚠️  {pair['symbol']}: Timeout nhưng vẫn tiếp tục")

        # đợi JS render
        await page.goto(
            pair["url"],
            timeout=60000,
            wait_until="domcontentloaded"
        )

        # Chờ bảng xuất hiện
        table = page.locator("table.freeze-column-w-1")
        await table.wait_for(timeout=60000)

        rows = table.locator("tbody > tr")

        count = await rows.count()

        if count < 3:
            print(f"⚠️ {pair['symbol']}: Chỉ có {count} dòng")
            return None

        cols = rows.nth(1).locator("td")
        
        symbol = pair['symbol']
        date = await cols.nth(0).inner_text()
        last = await cols.nth(1).inner_text()
        openn = await cols.nth(2).inner_text()
        high = await cols.nth(3).inner_text()
        low = await cols.nth(4).inner_text()
        change = await cols.nth(6).inner_text()
        source = pair['source']
        instrument = pair['instrument']
        
        result = {
            "symbol": symbol,
            "date": date,
            "last": last,
            "open": openn,
            "high": high,
            "low": low,
            "change": change,
            "source": source,
            "instrument": instrument
        }

        print(f"✅ {symbol}")
        return result

    except Exception as e:
        print(f"❌ {pair['symbol']}: {e}")
        return None


async def getLastest_market():
    import os
    in_docker = os.path.exists("/.dockerenv")
    headless = True

    async with async_playwright() as p:
        launch_kwargs = {
            "channel": "chrome",
            "headless": headless,
            "args": ["--disable-blink-features=AutomationControlled"]
        }

        browser = await p.chromium.launch(**launch_kwargs)
        
        context = await browser.new_context(
            user_agent=HEADERS["User-Agent"],
            viewport={"width": 1280, "height": 800},
            locale="vi-VN"
        )
        
        # stealth
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            })
        """)
        
        page = await context.new_page()
        results = []
        
        # Lặp qua tất cả PAIRS
        for pair in PAIRS:
            data = await fetch_pair_data(pair, page)
            if data:
                results.append(data)
        
        await context.close()
        await browser.close()
        return results


if __name__ == "__main__":
    import os
    from pymongo import MongoClient

    print("🚀 Running getLastest.py to crawl latest market data...")
    data = asyncio.run(getLastest_market())

    if data:
        # Map symbols/keys if needed to match MongoDB format
        mapped_data = []
        for item in data:
            raw_symbol = item.get("symbol")
            symbol = raw_symbol.replace("/", "_") if raw_symbol else ""
            mapped_item = {
                "symbol": symbol,
                "Ngày": item.get("date"),
                "Lần cuối": item.get("last"),
                "Mở": item.get("open"),
                "Cao": item.get("high"),
                "Thấp": item.get("low"),
                "KL": None,
                "% Thay đổi": item.get("change")
            }
            mapped_data.append(mapped_item)

        mongo_host = os.environ.get("MONGO_HOST", "localhost")
        client = MongoClient(f"mongodb://admin:admin123@{mongo_host}:27017/")
        db = client["fx_raw_data"]

        # Save to MongoDB
        db["historical_ohlc_data"].insert_many(mapped_data)
        print(f"✅ Successfully saved {len(mapped_data)} records to MongoDB collection historical_ohlc_data.")
    else:
        print("⚠️ No data crawled.")