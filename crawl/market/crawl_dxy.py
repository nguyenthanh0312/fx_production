from playwright.async_api import async_playwright
import re
from datetime import datetime, timedelta
import time
from random import randint
import asyncio
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/90.0.4430.93 Safari/537.36"
}

async def with_browser():

    p = await async_playwright().start()

    browser = await p.chromium.launch(
        headless=False,
        channel="chrome",
        args=["--disable-blink-features=AutomationControlled"]
    )

    return p, browser
async def with_page(browser, url, wait_selector=None, timeout=100000):

    page = await browser.new_page()

    await page.set_extra_http_headers(HEADERS)

    await page.goto(
        url,
        wait_until="domcontentloaded",
        timeout=timeout
    )

    try:
        await page.get_by_role(
            "button",
            name=re.compile("(agree|accept|ok)", re.IGNORECASE)
        ).click(timeout=3000)

    except:
        pass

    if wait_selector:
        await page.wait_for_selector(
            wait_selector,
            timeout=timeout
        )

    return page
async def crawl_dxy():

    p, browser = await with_browser()

    url = "https://vn.investing.com/currencies/us-dollar-index"

    page = await with_page(
        browser,
        url,
        wait_selector='[data-test="instrument-price-last"]'
    )

    price = await page.locator(
        '[data-test="instrument-header-details"] [data-test="instrument-price-last"]'
    ).text_content()

    change = await page.locator(
        '[data-test="instrument-header-details"] [data-test="instrument-price-change"]'
    ).text_content()

    change_rate = await page.locator(
        '[data-test="instrument-header-details"] [data-test="instrument-price-change-percent"]'
    ).text_content()

    data = {
        "symbol": "DXY",
        "price": price.strip() if price else None,
        "change": change.strip() if change else None,
        "asset_type": "index",
        "source": "investingvn.com",
        "change_rate": change_rate.strip() if change_rate else None,
        "timestamp": (datetime.now() + timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")
    }

    await page.close()
    await browser.close()
    await p.stop()

    return data

