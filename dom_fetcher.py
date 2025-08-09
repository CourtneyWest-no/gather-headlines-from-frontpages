from typing import Optional
from playwright.sync_api import sync_playwright


def fetch_page_content(url: str, timeout: int = 30000) -> Optional[str]:
    """Fetch page HTML content using Playwright."""
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor',
                    '--ignore-certificate-errors',
                    '--ignore-ssl-errors',
                    '--ignore-certificate-errors-spki-list',
                    '--ignore-tls-errors'
                ]
            )
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                ignore_https_errors=True
            )
            page = context.new_page()
            page.goto(url, timeout=timeout, wait_until='domcontentloaded')
            page.wait_for_timeout(2000)  # Wait 2 seconds for dynamic content
            content = page.content()
            browser.close()
            return content
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None