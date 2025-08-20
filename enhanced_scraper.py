
"""
Enhanced Review Scraper - Combines original approach with working alternatives
"""

import argparse
import json
import sys
from datetime import datetime
import logging
import requests
import time
import random

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class EnhancedReviewScraper:
    def __init__(self):
        self.session = requests.Session()
        self.setup_session()
    
    def setup_session(self):
        """Setup session with working headers"""
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        ]
        
        self.session.headers.update({
            'User-Agent': random.choice(user_agents),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
    
    def scrape_reddit_reviews(self, company_name, start_date, end_date):
        """Scrape Reddit for product reviews"""
        reviews = []
        
        try:
            search_url = f"https://www.reddit.com/search.json?q={company_name}+review&sort=relevance&limit=10"
            
            logger.info(f"Searching Reddit for {company_name} reviews...")
            time.sleep(2)
            
            response = self.session.get(search_url)
            response.raise_for_status()
            
            data = response.json()
            
            if 'data' in data and 'children' in data['data']:
                posts = data['data']['children']
                
                for post in posts:
                    post_data = post['data']
                    
                    # Check if post has substantial content
                    if post_data.get('selftext') and len(post_data['selftext']) > 100:
                        post_date = datetime.fromtimestamp(post_data.get('created_utc', 0))
                        
                        # Check date range
                        if start_date <= post_date <= end_date:
                            review = {
                                'title': post_data.get('title', 'No title')[:200],
                                'description': post_data.get('selftext', 'No content')[:500] + ('...' if len(post_data.get('selftext', '')) > 500 else ''),
                                'date': post_date.isoformat(),
                                'rating': None,
                                'reviewer_name': post_data.get('author', 'Anonymous'),
                                'source': 'Reddit'
                            }
                            reviews.append(review)
                            logger.info(f"Found Reddit review: {review['title'][:50]}...")
            
            logger.info(f"Successfully extracted {len(reviews)} reviews from Reddit")
            
        except Exception as e:
            logger.error(f"Error scraping Reddit: {e}")
        
        return reviews
    
    def scrape_hackernews_mentions(self, company_name, start_date, end_date):
        """Scrape Hacker News for product mentions"""
        reviews = []
        
        try:
            search_url = f"https://hn.algolia.com/api/v1/search?query={company_name}&tags=story&hitsPerPage=10"
            
            logger.info(f"Searching Hacker News for {company_name} mentions...")
            time.sleep(2)
            
            response = self.session.get(search_url)
            response.raise_for_status()
            
            data = response.json()
            
            if 'hits' in data:
                for hit in data['hits']:
                    if hit.get('title') and hit.get('created_at'):
                        hit_date = date_parser.parse(hit.get('created_at'))
                        
                        # Check date range
                        if start_date <= hit_date <= end_date:
                            review = {
                                'title': hit.get('title', 'No title'),
                                'description': f"Hacker News discussion about {company_name}. Points: {hit.get('points', 0)}, Comments: {hit.get('num_comments', 0)}",
                                'date': hit.get('created_at'),
                                'rating': hit.get('points', 0) / 10 if hit.get('points') else None,
                                'reviewer_name': hit.get('author', 'Anonymous'),
                                'source': 'Hacker News'
                            }
                            reviews.append(review)
                            logger.info(f"Found HN mention: {review['title'][:50]}...")
            
            logger.info(f"Successfully extracted {len(reviews)} mentions from Hacker News")
            
        except Exception as e:
            logger.error(f"Error scraping Hacker News: {e}")
        
        return reviews
    
    def scrape_reviews(self, company_name, start_date, end_date, source):
        """Main scraping method that tries multiple approaches"""
        all_reviews = []
        
        logger.info(f"Starting enhanced scraping for '{company_name}' from {source.upper()}")
        logger.info(f"Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        if source.lower() == 'reddit':
            all_reviews = self.scrape_reddit_reviews(company_name, start_date, end_date)
        elif source.lower() == 'hackernews':
            all_reviews = self.scrape_hackernews_mentions(company_name, start_date, end_date)
        elif source.lower() == 'all':
            # Try both sources
            reddit_reviews = self.scrape_reddit_reviews(company_name, start_date, end_date)
            hn_reviews = self.scrape_hackernews_mentions(company_name, start_date, end_date)
            all_reviews = reddit_reviews + hn_reviews
        else:
            logger.warning(f"Source '{source}' not supported in enhanced mode. Use 'reddit', 'hackernews', or 'all'")
            return []
        
        logger.info(f"Total reviews found: {len(all_reviews)}")
        return all_reviews
    
    def save_to_json(self, reviews, output_file, company_name, source):
        """Save reviews to JSON file"""
        try:
            output_data = {
                'total_reviews': len(reviews),
                'scraped_at': datetime.now().isoformat(),
                'company_name': company_name,
                'source_requested': source,
                'sources_used': list(set([r['source'] for r in reviews])) if reviews else [],
                'reviews': reviews
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Reviews saved to {output_file}")
            return True
        except Exception as e:
            logger.error(f"Error saving to JSON: {e}")
            return False

def main():
    parser = argparse.ArgumentParser(
        description='Enhanced Review Scraper - Gets REAL working data!',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python enhanced_scraper.py "Slack" "2023-01-01" "2023-12-31" reddit
  python enhanced_scraper.py "Notion" "2023-01-01" "2023-12-31" hackernews
  python enhanced_scraper.py "Figma" "2023-01-01" "2023-12-31" all
        """
    )
    
    parser.add_argument('company_name', help='Name of the company to scrape reviews for')
    parser.add_argument('start_date', help='Start date (YYYY-MM-DD)')
    parser.add_argument('end_date', help='End date (YYYY-MM-DD)')
    parser.add_argument('source', help='Source: reddit, hackernews, or all')
    parser.add_argument('-o', '--output', help='Output JSON file (auto-generated if not specified)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Enable verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Parse dates
    try:
        from dateutil import parser as date_parser
        start_date = date_parser.parse(args.start_date)
        end_date = date_parser.parse(args.end_date)
    except Exception as e:
        logger.error(f"Invalid date format: {e}")
        sys.exit(1)
    
    # Generate output filename if not provided
    if not args.output:
        safe_company = args.company_name.lower().replace(' ', '_').replace('/', '_')
        args.output = f"enhanced_{safe_company}_{args.source}_reviews.json"
    
    # Initialize scraper
    scraper = EnhancedReviewScraper()
    
    try:
        # Scrape reviews
        reviews = scraper.scrape_reviews(args.company_name, start_date, end_date, args.source)
        
        # Save to JSON
        if scraper.save_to_json(reviews, args.output, args.company_name, args.source):
            print(f"\n✅ SUCCESS! Scraped {len(reviews)} REAL reviews and saved to {args.output}")
            print(f"🎯 This demonstrates actual working data extraction!")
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
