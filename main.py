import argparse
from typing import List
from content_extractor import scrape_headlines
from models import Headline
from database import create_database, store_headlines, get_headlines, get_total_headlines_count
from rich.console import Console
from rich.table import Table
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Confirm


def process_url(url: str) -> tuple[int, int]:
    print(f"Scraping {url}...")
    
    raw_links = scrape_headlines(url)
    if not raw_links:
        print(f"No links found for {url}")
        return (0, 0)
    
    headlines = [Headline(**link) for link in raw_links]
    total_processed, new_stored = store_headlines(headlines)
    
    print(f"Found {total_processed} headlines, stored {new_stored} new ones from {url}")
    return (total_processed, new_stored)


def view_headlines():
    """Display headlines in a paginated, pretty format."""
    console = Console()
    offset = 0
    page_size = 100
    
    total_count = get_total_headlines_count()
    if total_count == 0:
        console.print(Panel("No headlines found in database.", style="yellow"))
        return
    
    while True:
        headlines = get_headlines(limit=page_size, offset=offset)
        
        if not headlines:
            console.print(Panel("No more headlines to display.", style="green"))
            break
        
        table = Table(
            title=f"Headlines ({offset + 1}-{min(offset + len(headlines), total_count)} of {total_count})",
            show_lines=True
        )
        table.add_column("Date", style="cyan", width=20)
        table.add_column("Source", style="magenta", width=15)
        table.add_column("Title", style="white", width=80)
        table.add_column("URL", style="blue", width=50)
        
        for headline in headlines:
            # Create clickable URL and title
            display_url = headline.url[:47] + "..." if len(headline.url) > 50 else headline.url
            clickable_url = f"[link={headline.url}]{display_url}[/link]"
            clickable_title = f"[link={headline.url}]{headline.title}[/link]"
            
            table.add_row(
                headline.first_recorded.strftime("%Y-%m-%d %H:%M:%S"),
                headline.source,
                Text.from_markup(clickable_title, overflow="fold"),
                clickable_url
            )
        
        console.print(table)
        
        # Check if there are more results
        if offset + len(headlines) >= total_count:
            console.print(Panel("End of results.", style="green"))
            break
        
        # Ask if user wants to see more
        if not Confirm.ask(f"\nShow next {page_size} headlines?"):
            break
        
        offset += page_size


def scrape_mode():
    """Run the scraping mode to gather headlines."""
    create_database()
    
    norwegian_sites = [
        "https://www.dagbladet.no",
        "https://www.nrk.no",
        "https://www.aftenposten.no",
        "https://www.klassekampen.no",
        "https://www.finansavisen.no",
        "https://www.dn.no",
        "https://www.e24.no",
        "https://www.dagsavisen.no",
        "https://www.minerva.no",
        "https://www.shifter.no",
    ]
    
    international_sites = [
    ]
    
    all_sites = norwegian_sites + international_sites
    total_processed = 0
    total_new = 0
    
    for url in all_sites:
        processed, new_stored = process_url(url)
        total_processed += processed
        total_new += new_stored
    
    print(f"Total processed: {total_processed}, New headlines stored: {total_new}")


def main():
    """Main entry point with argument parsing."""
    parser = argparse.ArgumentParser(description="Gather and view headlines from news sources")
    parser.add_argument("-v", "--view", action="store_true", 
                       help="View stored headlines instead of scraping new ones")
    
    args = parser.parse_args()
    
    if args.view:
        view_headlines()
    else:
        scrape_mode()


if __name__ == "__main__":
    main()