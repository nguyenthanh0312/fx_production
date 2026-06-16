import asyncio
from playwright.async_api import async_playwright
from datetime import datetime
URL = "https://vn.investing.com/commodities/energy"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/90.0.4430.93 Safari/537.36"
}

async def crawl_oil():
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            channel="chrome",
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )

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

        try:
            await page.goto(
                URL,
                timeout=60000,
                wait_until="domcontentloaded"
            )
        except Exception as e:
            print("⚠️ Timeout nhưng vẫn tiếp tục")

        rows = await page.query_selector_all("table tbody tr")
        print("Rows:", len(rows))

        results = []

        for i, row in enumerate(rows[1:5]):
            if i==2 or i == 3:
                continue

            cols = await row.query_selector_all("td")

            try:
                symbol = await cols[1].inner_text()
                ask = await cols[3].inner_text()
                high = await cols[4].inner_text()
                low = await cols[5].inner_text()
                source = "investingvn.com"
                asset_type = "commodity"
                time_text = (await cols[8].inner_text()).strip()
                today = datetime.now().strftime("%Y-%m-%d")

                results.append({
                    "symbol": symbol.strip(),
                    "ask": ask.strip(),
                    "high": high.strip(),
                    "low": low.strip(),
                    "asset_type": asset_type,
                    "source": source,
                    "timestamp": f"{today} {time_text}"
                })
            except:
                continue

        await browser.close()
        return results
