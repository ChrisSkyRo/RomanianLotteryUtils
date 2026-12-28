import os
import shutil
import requests
import csv
from urllib.parse import urljoin, urlparse
import time
from datetime import datetime
from collections import Counter

from loto49_source import parse_draws

class LotoArchiveScraper:
    def __init__(self, base_url="https://www.loto49.ro"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.all_draws = []
        
    def scrape_all_pages(self):
        print("=" * 80)
        print("🔍 SCRAPING LOTTO 6/49 ARCHIVE")
        print("=" * 80)
        
        main_url = f"{self.base_url}/arhiva-loto49.php"
        urls_to_scrape = [main_url]
        
        print(f"\n📄 Finding archive pages...")
        archive_pages = self.find_archive_pages(main_url)
        urls_to_scrape.extend(archive_pages)
        
        # Remove duplicates
        seen = set()
        unique_urls = []
        for url in urls_to_scrape:
            if url not in seen:
                seen.add(url)
                unique_urls.append(url)
        urls_to_scrape = unique_urls
        
        print(f"\n📚 Found {len(urls_to_scrape)} pages to scrape")
        print("-" * 40)
        
        total_draws = 0
        for i, url in enumerate(urls_to_scrape, 1):
            print(f"\n[{i}/{len(urls_to_scrape)}] Scraping: {url}")
            draws = self.scrape_page(url)
            if draws:
                self.all_draws.extend(draws)
                total_draws += len(draws)
                print(f"   ✅ Found {len(draws)} draws (Total: {total_draws})")
            time.sleep(0.5)
            
        print(f"\n" + "=" * 80)
        print(f"✅ SCRAPING COMPLETE")
        print(f"📊 Total draws scraped: {len(self.all_draws)}")
        print("=" * 80)
        
        return len(self.all_draws) > 0
    
    def find_archive_pages(self, main_url):
        archive_pages = []
        try:
            response = self.session.get(main_url, timeout=10)
            response.raise_for_status()
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')
            
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(self.base_url, href)
                
                if self.is_valid_archive_page(full_url) and full_url not in archive_pages:
                    archive_pages.append(full_url)
                        
        except Exception as e:
            print(f"   ❌ Error finding archive pages: {e}")
            
        return archive_pages
    
    def is_valid_archive_page(self, url):
        if not url.endswith('.php'):
            return False
        path = urlparse(url).path.lower()
        return 'arhiva' in path and 'loto' in path and '49' in path
    
    def scrape_page(self, url):
        """Scrape ALL draws including multiple draws on same date using simple text search"""
        draws = []
        
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            html = response.text
            
            draws = parse_draws(html)

            print(f"      📊 Extracted {len(draws)} draws")
                        
        except Exception as e:
            print(f"      ❌ Error: {e}")
            
        return draws
    
    def save_to_csv(self, filename="historical_data.csv"):
        if not self.all_draws:
            print("❌ No data to save!")
            return
        
        sorted_draws = sorted(self.all_draws, key=lambda x: x[0])
        
        if os.path.exists(filename):
            stem, ext = os.path.splitext(filename)
            backup = f"{stem}_backup_{datetime.now():%Y%m%d_%H%M%S}{ext}"
            shutil.copy2(filename, backup)
            print(f"\n🗄️ Previous data backed up to: {backup}")

        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Date', 'Num1', 'Num2', 'Num3', 'Num4', 'Num5', 'Num6'])
            for date, numbers in sorted_draws:
                writer.writerow([date] + list(numbers))
        
        print(f"\n💾 Data saved to: {filename}")
        print(f"📊 Total draws: {len(self.all_draws)}")
        
        # Show stats about multiple draws
        date_counts = Counter([date for date, _ in self.all_draws])
        multi_draw_dates = {date: count for date, count in date_counts.items() if count > 1}
        
        if multi_draw_dates:
            print(f"📅 Dates with multiple draws: {len(multi_draw_dates)}")
            print("   Examples:")
            for date, count in list(multi_draw_dates.items())[:5]:
                print(f"      {date}: {count} draws")

def main():
    scraper = LotoArchiveScraper()
    
    if scraper.scrape_all_pages():
        scraper.save_to_csv("historical_data.csv")
        print("\n" + "=" * 80)
        print("✅ COMPLETE")
        print("=" * 80)
    else:
        print("❌ Scraping failed!")

if __name__ == "__main__":
    main()
    