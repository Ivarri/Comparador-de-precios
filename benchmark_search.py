from scrapers.mercadona import MercadonaScraper
from scrapers.carrefour import CarrefourScraper
from scrapers.lidl import LidlScraper
from scrapers.aldi import AldiScraper
import concurrent.futures

def test_scraper(name, scraper, query):
    print(f"--- Testing {name} ---")
    try:
        results = scraper.search_product(query)
        print(f"[{name}] Found {len(results)} results for '{query}'")
        for r in results:
            print(f"  - {r['name']} ({r['price']}€)")
    except Exception as e:
        print(f"[{name}] Error: {e}")

def main():
    query = "banana"
    scrapers = [
        ("Mercadona", MercadonaScraper()),
        ("Carrefour", CarrefourScraper()),
        ("Lidl", LidlScraper()),
        ("Aldi", AldiScraper())
    ]
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(test_scraper, name, s, query) for name, s in scrapers]
        for f in futures:
            f.result()

if __name__ == "__main__":
    main()
