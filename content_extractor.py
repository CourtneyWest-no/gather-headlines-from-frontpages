from bs4 import BeautifulSoup
from typing import List, Dict
from urllib.parse import urljoin, urlparse


def extract_links_from_html(html_content: str, base_url: str) -> List[Dict[str, str]]:
    """Extract links from HTML content using Beautiful Soup."""
    soup = BeautifulSoup(html_content, 'html.parser')
    links = []
    
    for link in soup.find_all('a', href=True):
        href = link['href']
        text = link.get_text(strip=True)
        
        if text:
            full_url = urljoin(base_url, href)
            links.append({
                'url': full_url,
                'title': text,
                'href': href
            })
    
    return links


def scrape_headlines(url: str) -> List[Dict[str, str]]:
    """Scrape headlines from a URL using Playwright for DOM fetching and BeautifulSoup for extraction."""
    from dom_fetcher import fetch_page_content
    
    html_content = fetch_page_content(url)
    if not html_content:
        return []
    
    parsed_url = urlparse(url)
    source = parsed_url.netloc
    
    links = extract_links_from_html(html_content, url)
    
    for link in links:
        link['source'] = source
    
    return links