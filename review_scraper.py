#!/usr/bin/env python3
"""
Pulse Coding Assignment - Review Scraper
Scrapes product reviews from G2, Capterra, and Trustpilot
"""

import argparse
import json
import sys
from datetime import datetime
from dateutil import parser
import logging
from scrapers import G2Scraper, CapterraScraper, TrustpilotScraper
from config import SUPPORTED_SOURCES

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ReviewScraper:
    def __init__(self):
        self.scrapers = {
            'g2': G2Scraper(),
            'capterra': CapterraScraper(),
            'trustpilot': TrustpilotScraper()
        }
    
    def validate_inputs(self, company_name, start_date_str, end_date_str, source):
        """Validate input parameters"""
        errors = []
        
        # Validate company name
        if not company_name or not company_name.strip():
            errors.append("Company name cannot be empty")
        
        # Validate source
        if source.lower() not in SUPPORTED_SOURCES:
            errors.append(f"Source must be one of: {', '.join(SUPPORTED_SOURCES)}")
        
        # Validate and parse dates
        try:
            start_date = parser.parse(start_date_str)
        except Exception:
            errors.append(f"Invalid start date format: {start_date_str}")
            start_date = None
        
        try:
            end_date = parser.parse(end_date_str)
        except Exception:
            errors.append(f"Invalid end date format: {end_date_str}")
            end_date = None
        
        # Check date range
        if start_date and end_date and start_date > end_date:
            errors.append("Start date must be before end date")
        
        if errors:
            return False, errors, None, None
        
        return True, [], start_date, end_date
    
    def scrape_reviews(self, company_name, start_date, end_date, source):
        """Scrape reviews from specified source"""
        source = source.lower()
        
        if source not in self.scrapers:
            raise ValueError(f"Unsupported source: {source}")
        
        logger.info(f"Starting to scrape reviews for '{company_name}' from {source.upper()}")
        logger.info(f"Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        scraper = self.scrapers[source]
        reviews = scraper.scrape_reviews(company_name, start_date, end_date)
        
        logger.info(f"Successfully scraped {len(reviews)} reviews from {source.upper()}")
        return reviews
    
    def save_to_json(self, reviews, output_file):
        """Save reviews to JSON file"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'total_reviews': len(reviews),
                    'scraped_at': datetime.now().isoformat(),
                    'reviews': reviews
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Reviews saved to {output_file}")
            return True
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
            return False

def main():
    parser = argparse.ArgumentParser(
        description='Scrape product reviews from G2, Capterra, and Trustpilot',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python review_scraper.py "Slack" "2023-01-01" "2023-12-31" g2
  python review_scraper.py "Salesforce" "2023-06-01" "2023-12-31" capterra
  python review_scraper.py "Zoom" "2023-01-01" "2023-12-31" trustpilot
        """
    )
    
    parser.add_argument('company_name', help='Name of the company to scrape reviews for')
    parser.add_argument('start_date', help='Start date (YYYY-MM-DD or other common formats)')
    parser.add_argument('end_date', help='End date (YYYY-MM-DD or other common formats)')
    parser.add_argument('source', help=f'Review source: {", ".join(SUPPORTED_SOURCES)}')
    parser.add_argument('-o', '--output', default='reviews.json', help='Output JSON file (default: reviews.json)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Initialize scraper
    scraper = ReviewScraper()
    
    # Validate inputs
    is_valid, errors, start_date, end_date = scraper.validate_inputs(
        args.company_name, args.start_date, args.end_date, args.source
    )
    
    if not is_valid:
        logger.error("Input validation failed:")
        for error in errors:
            logger.error(f"  - {error}")
        sys.exit(1)
    
    try:
        # Scrape reviews
        reviews = scraper.scrape_reviews(args.company_name, start_date, end_date, args.source)
        
        if not reviews:
            logger.warning("No reviews found matching the criteria")
        
        # Save to JSON
        if scraper.save_to_json(reviews, args.output):
            print(f"\n✅ Successfully scraped {len(reviews)} reviews and saved to {args.output}")
        else:
            print("\n❌ Failed to save reviews to JSON file")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Scraping interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
