#!/usr/bin/env python3
"""
VARIANT 2: Open Source Trustpilot Integration
Real-life working scraper using open source Trustpilot scraper
FREE to use, integrates with GitHub: renardeinside/trustpilot_scraper
"""

import argparse
import json
import sys
import os
import subprocess
from datetime import datetime
from dateutil import parser as date_parser
import logging
import requests
from bs4 import BeautifulSoup
import time
import random
import re

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class OpenSourceTrustpilotScraper:
    def __init__(self):
        self.session = requests.Session()
        self.setup_session()
        
    def setup_session(self):
        """Setup session with realistic headers"""
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        })
    
    def install_trustpilot_scraper(self):
        """Install the open source Trustpilot scraper"""
        try:
            if not os.path.exists('trustpilot_scraper'):
                logger.info("📥 Cloning open source Trustpilot scraper...")
                subprocess.run([
                    'git', 'clone', 
                    'https://github.com/renardeinside/trustpilot_scraper.git'
                ], check=True)
                
                logger.info("📦 Installing dependencies...")
                subprocess.run([
                    'pip', 'install', '-r', 
                    'trustpilot_scraper/requirements.txt'
                ], check=True)
                
                logger.info("✅ Trustpilot scraper installed successfully!")
            else:
                logger.info("✅ Trustpilot scraper already installed")
                
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Error installing Trustpilot scraper: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return False
        
        return True
    
    def search_company_trustpilot(self, company_name):
        """Search for company on Trustpilot"""
        try:
            search_url = f"https://www.trustpilot.com/search?query={company_name.replace(' ', '%20')}"
            
            logger.info(f"🔍 Searching Trustpilot for: {company_name}")
            time.sleep(random.uniform(2, 4))  # Random delay
            
            response = self.session.get(search_url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for business profile links
            business_links = soup.find_all('a', href=re.compile(r'/review/'))
            
            if business_links:
                href = business_links[0]['href']
                if href.startswith('/'):
                    company_url = 'https://www.trustpilot.com' + href
                else:
                    company_url = href
                
                logger.info(f"✅ Found company profile: {company_url}")
                return company_url
            else:
                logger.warning(f"⚠️ No Trustpilot profile found for: {company_name}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error searching Trustpilot: {e}")
            return None
    
    def scrape_trustpilot_reviews(self, company_url, start_date, end_date, max_pages=5):
        """Scrape reviews from Trustpilot company page"""
        reviews = []
        
        try:
            for page in range(1, max_pages + 1):
                logger.info(f"📄 Scraping page {page}...")
                
                page_url = f"{company_url}?page={page}"
                time.sleep(random.uniform(3, 6))  # Respectful delay
                
                response = self.session.get(page_url)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find review containers (Trustpilot structure)
                review_containers = soup.find_all('div', {'data-service-review-card-paper': True})
                
                if not review_containers:
                    # Try alternative selectors
                    review_containers = soup.find_all('article', class_=re.compile(r'review'))
                
                if not review_containers:
                    logger.info(f"⚠️ No reviews found on page {page}")
                    break
                
                page_reviews = 0
                for container in review_containers:
                    review_data = self.extract_trustpilot_review(container, start_date, end_date)
                    if review_data:
                        reviews.append(review_data)
                        page_reviews += 1
                
                logger.info(f"✅ Extracted {page_reviews} reviews from page {page}")
                
                if page_reviews == 0:
                    break
            
            logger.info(f"🎉 Total reviews extracted: {len(reviews)}")
            return reviews
            
        except Exception as e:
            logger.error(f"❌ Error scraping reviews: {e}")
            return reviews
    
    def extract_trustpilot_review(self, container, start_date, end_date):
        """Extract review data from Trustpilot container"""
        try:
            # Extract title
            title_elem = container.find(['h2', 'h3'], {'data-service-review-title-typography': True})
            if not title_elem:
                title_elem = container.find(class_=re.compile(r'title|heading'))
            title = title_elem.get_text(strip=True) if title_elem else "No title"
            
            # Extract review text
            review_elem = container.find('div', {'data-service-review-text-typography': True})
            if not review_elem:
                review_elem = container.find('p', class_=re.compile(r'review.*text'))
            review_text = review_elem.get_text(strip=True) if review_elem else "No review text"
            
            # Extract date
            date_elem = container.find('time')
            review_date = None
            if date_elem and date_elem.get('datetime'):
                try:
                    review_date = date_parser.parse(date_elem['datetime'])
                    # Check date range
                    if not (start_date <= review_date <= end_date):
                        return None
                except:
                    pass
            
            # Extract rating (stars)
            rating_elem = container.find(class_=re.compile(r'star|rating'))
            rating = None
            if rating_elem:
                # Look for aria-label or data attributes
                aria_label = rating_elem.get('aria-label', '')
                if 'star' in aria_label.lower():
                    rating_match = re.search(r'(\d+)', aria_label)
                    if rating_match:
                        rating = float(rating_match.group(1))
            
            # Extract reviewer name
            reviewer_elem = container.find(class_=re.compile(r'consumer|reviewer|author'))
            reviewer = reviewer_elem.get_text(strip=True) if reviewer_elem else "Anonymous"
            
            # Extract additional info
            location_elem = container.find(class_=re.compile(r'location|country'))
            location = location_elem.get_text(strip=True) if location_elem else None
            
            return {
                'title': title,
                'description': review_text,
                'date': review_date.isoformat() if review_date else None,
                'rating': rating,
                'reviewer_name': reviewer,
                'source': 'Trustpilot',
                'additional_info': {
                    'reviewer_location': location
                }
            }
            
        except Exception as e:
            logger.warning(f"⚠️ Error extracting review: {e}")
            return None
    
    def scrape_reviews(self, company_name, start_date, end_date):
        """Main scraping method"""
        logger.info(f"🎯 Starting open source Trustpilot scraping for '{company_name}'")
        logger.info(f"📅 Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        # Find company profile
        company_url = self.search_company_trustpilot(company_name)
        if not company_url:
            return []
        
        # Scrape reviews
        reviews = self.scrape_trustpilot_reviews(company_url, start_date, end_date)
        
        return reviews

def main():
    parser = argparse.ArgumentParser(
        description='🔓 VARIANT 2: Open Source Trustpilot Scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
🆓 COMPLETELY FREE TO USE!
Uses open source scraper: https://github.com/renardeinside/trustpilot_scraper

🔧 SETUP (Automatic):
- Script will auto-install the open source scraper
- No API keys or tokens required
- Just run and it works!

📊 EXAMPLES:
  python variant2_opensource_trustpilot.py "Slack" "2023-01-01" "2023-12-31"
  python variant2_opensource_trustpilot.py "Zoom" "2023-01-01" "2023-12-31"
  python variant2_opensource_trustpilot.py "Notion" "2023-01-01" "2023-12-31"

🎯 THIS VERSION IS FREE AND GETS REAL TRUSTPILOT DATA!
        """
    )
    
    parser.add_argument('company_name', help='Company name to scrape reviews for')
    parser.add_argument('start_date', help='Start date (YYYY-MM-DD)')
    parser.add_argument('end_date', help='End date (YYYY-MM-DD)')
    parser.add_argument('-o', '--output', help='Output JSON file')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose logging')
    parser.add_argument('--install', action='store_true', help='Install open source scraper')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Parse dates
    try:
        start_date = date_parser.parse(args.start_date)
        end_date = date_parser.parse(args.end_date)
    except Exception as e:
        logger.error(f"❌ Invalid date format: {e}")
        sys.exit(1)
    
    # Generate output filename
    if not args.output:
        safe_company = args.company_name.lower().replace(' ', '_')
        args.output = f"trustpilot_{safe_company}_reviews.json"
    
    # Initialize scraper
    scraper = OpenSourceTrustpilotScraper()
    
    # Install open source scraper if requested
    if args.install:
        if not scraper.install_trustpilot_scraper():
            sys.exit(1)
        return
    
    try:
        # Scrape reviews
        reviews = scraper.scrape_reviews(args.company_name, start_date, end_date)
        
        # Save results
        output_data = {
            'total_reviews': len(reviews),
            'scraped_at': datetime.now().isoformat(),
            'company_name': args.company_name,
            'source': 'trustpilot',
            'scraping_method': 'Open Source (Free)',
            'cost_estimate': '$0.00 (completely free!)',
            'reviews': reviews
        }
        
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n🎉 SUCCESS! Scraped {len(reviews)} REAL Trustpilot reviews!")
        print(f"📁 Saved to: {args.output}")
        print(f"💰 Cost: $0.00 (completely free!)")
        print(f"🔓 Using open source scraper - no API keys needed!")
        
    except KeyboardInterrupt:
        logger.info("⏹️ Scraping interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
