import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse


def fetch_page(url: str, timeout: int = 10) -> Optional[BeautifulSoup]:
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, timeout=timeout, headers=headers)
        response.raise_for_status()
        return BeautifulSoup(response.content, 'html.parser')
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return None


def extract_links(soup: BeautifulSoup, base_url: str) -> List[Dict[str, str]]:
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
    soup = fetch_page(url)
    if not soup:
        return []
    
    parsed_url = urlparse(url)
    source = parsed_url.netloc
    
    links = extract_links(soup, url)
    
    for link in links:
        link['source'] = source
    
    return links