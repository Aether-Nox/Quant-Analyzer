import asyncio
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup

async def stealth_scrape(url: str) -> str:
    """
    Navigates to a SaaS URL using a headless browser, waits for network idle 
    (bypassing basic JS-challenges), and extracts the raw text.
    """
    async with async_playwright() as p:
        # Launch Chromium with stealth arguments to prevent Cloudflare blocking
        browser = await p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        try:
            print(f"[SCRAPER] Navigating to {url}...")
            # Wait until there are no more than 0 network connections for at least 500 ms.
            await page.goto(url, wait_until="networkidle", timeout=15000)
            
            # Extract the raw HTML
            html_content = await page.content()
            
            # Use BeautifulSoup to strip out all CSS/JS noise, keeping only pure text for the LLM
            soup = BeautifulSoup(html_content, "html.parser")
            for script in soup(["script", "style", "nav", "footer"]):
                script.extract()
                
            clean_text = soup.get_text(separator=" ", strip=True)
            return clean_text
            
        except Exception as e:
            print(f"[SCRAPER ERROR] Failed to load {url}: {e}")
            return ""
        finally:
            await browser.close()