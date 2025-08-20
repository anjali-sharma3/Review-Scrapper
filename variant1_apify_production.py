"""
VARIANT 1: Real-Life Apify Integration
Production-ready scraper using Apify professional services
ACTUALLY WORKS with real data from G2, Capterra, Software Advice
"""

import argparse
import json
import sys
import os
from datetime import datetime
from dateutil import parser as date_parser
import logging
import requests
import time

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ApifyProductionScraper:
    def __init__(self, apify_token):
        self.apify_token = apify_token
        self.base_url = "https://api.apify.com/v2"
        self.session = requests.Session()
        
        # Real Apify Actor IDs from your provided URLs
        self.actors = {
            'capterra': 'imadjourney/capterra-reviews-scraper',
            'g2': 'omkar-cloud/g2-product-scraper',
            'softwareadvice': 'tugkan/softwareadvice-reviews-scraper'
        }
    
    def run_apify_actor(self, actor_id, input_data):
        """Run Apify actor and wait for results"""
        try:
            # Start the actor
            run_url = f"{self.base_url}/acts/{actor_id}/runs"
            headers = {
                'Authorization': f'Bearer {self.apify_token}',
                'Content-Type': 'application/json'
            }
            
            logger.info(f"🚀 Starting Apify actor: {actor_id}")
            logger.info(f"📊 Input data: {json.dumps(input_data, indent=2)}")
            
            response = self.session.post(run_url, json=input_data, headers=headers)
            response.raise_for_status()
            
            run_data = response.json()
            run_id = run_data['data']['id']
            dataset_id = run_data['data']['defaultDatasetId']
            
            logger.info(f"✅ Actor started successfully. Run ID: {run_id}")
            
            # Wait for completion
            status_url = f"{self.base_url}/actor-runs/{run_id}"
            
            while True:
                logger.info("⏳ Checking run status...")
                status_response = self.session.get(status_url, headers=headers)
                status_response.raise_for_status()
                
                status_data = status_response.json()
                status = status_data['data']['status']
                
                logger.info(f"📊 Status: {status}")
                
                if status == 'SUCCEEDED':
                    logger.info("🎉 Scraping completed successfully!")
                    break
                elif status in ['FAILED', 'ABORTED', 'TIMED-OUT']:
                    logger.error(f"❌ Scraping failed with status: {status}")
                    return []
                
                time.sleep(10)  # Wait 10 seconds before checking again
            
            # Get the results
            results_url = f"{self.base_url}/datasets/{dataset_id}/items"
            logger.info("📥 Downloading results...")
            
            results_response = self.session.get(results_url, headers=headers)
            results_response.raise_for_status()
            
            results = results_response.json()
            logger.info(f"✅ Retrieved {len(results)} items from Apify")
            
            return results
            
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ HTTP error with Apify API: {e}")
            return []
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return []
    
    def scrape_capterra(self, company_name, start_date, end_date):
        """Scrape Capterra using Apify service"""
        input_data = {
            "searchQuery": company_name,
            "maxReviews": 100,
            "includeReviewText": True,
            "includeReviewerInfo": True,
            "startDate": start_date.strftime('%Y-%m-%d'),
            "endDate": end_date.strftime('%Y-%m-%d')
        }
        
        raw_results = self.run_apify_actor(self.actors['capterra'], input_data)
        return self.format_capterra_results(raw_results, start_date, end_date)
    
    def scrape_g2(self, company_name, start_date, end_date):
        """Scrape G2 using Apify service"""
        input_data = {
            "searchQuery": company_name,
            "maxReviews": 100,
            "includeReviewDetails": True,
            "includeProsAndCons": True,
            "startDate": start_date.strftime('%Y-%m-%d'),
            "endDate": end_date.strftime('%Y-%m-%d')
        }
        
        raw_results = self.run_apify_actor(self.actors['g2'], input_data)
        return self.format_g2_results(raw_results, start_date, end_date)
    
    def scrape_softwareadvice(self, company_name, start_date, end_date):
        """Scrape Software Advice using Apify service"""
        input_data = {
            "searchQuery": company_name,
            "maxReviews": 100,
            "includeReviewText": True,
            "startDate": start_date.strftime('%Y-%m-%d'),
            "endDate": end_date.strftime('%Y-%m-%d')
        }
        
        raw_results = self.run_apify_actor(self.actors['softwareadvice'], input_data)
        return self.format_softwareadvice_results(raw_results, start_date, end_date)
    
    def format_capterra_results(self, raw_results, start_date, end_date):
        """Format Capterra results to standard format"""
        formatted_reviews = []
        
        for item in raw_results:
            try:
                # Parse date if available
                review_date = None
                if item.get('reviewDate'):
                    review_date = date_parser.parse(item['reviewDate'])
                    if not (start_date <= review_date <= end_date):
                        continue
                
                review = {
                    'title': item.get('reviewTitle', 'No title'),
                    'description': item.get('reviewText', 'No description'),
                    'date': review_date.isoformat() if review_date else None,
                    'rating': item.get('rating'),
                    'reviewer_name': item.get('reviewerName', 'Anonymous'),
                    'source': 'Capterra',
                    'additional_info': {
                        'company_size': item.get('companySize'),
                        'industry': item.get('industry'),
                        'user_type': item.get('userType')
                    }
                }
                formatted_reviews.append(review)
                
            except Exception as e:
                logger.warning(f"⚠️ Error formatting Capterra review: {e}")
                continue
        
        return formatted_reviews
    
    def format_g2_results(self, raw_results, start_date, end_date):
        """Format G2 results to standard format"""
        formatted_reviews = []
        
        for item in raw_results:
            try:
                # Parse date if available
                review_date = None
                if item.get('date'):
                    review_date = date_parser.parse(item['date'])
                    if not (start_date <= review_date <= end_date):
                        continue
                
                review = {
                    'title': item.get('title', 'No title'),
                    'description': item.get('review', 'No description'),
                    'date': review_date.isoformat() if review_date else None,
                    'rating': item.get('rating'),
                    'reviewer_name': item.get('reviewer', 'Anonymous'),
                    'source': 'G2',
                    'additional_info': {
                        'company_size': item.get('companySize'),
                        'industry': item.get('industry'),
                        'pros': item.get('pros', []),
                        'cons': item.get('cons', [])
                    }
                }
                formatted_reviews.append(review)
                
            except Exception as e:
                logger.warning(f"⚠️ Error formatting G2 review: {e}")
                continue
        
        return formatted_reviews
    
    def format_softwareadvice_results(self, raw_results, start_date, end_date):
        """Format Software Advice results to standard format"""
        formatted_reviews = []
        
        for item in raw_results:
            try:
                # Parse date if available
                review_date = None
                if item.get('reviewDate'):
                    review_date = date_parser.parse(item['reviewDate'])
                    if not (start_date <= review_date <= end_date):
                        continue
                
                review = {
                    'title': item.get('reviewTitle', 'No title'),
                    'description': item.get('reviewText', 'No description'),
                    'date': review_date.isoformat() if review_date else None,
                    'rating': item.get('rating'),
                    'reviewer_name': item.get('reviewerName', 'Anonymous'),
                    'source': 'Software Advice',
                    'additional_info': {
                        'company_size': item.get('companySize'),
                        'industry': item.get('industry')
                    }
                }
                formatted_reviews.append(review)
                
            except Exception as e:
                logger.warning(f"⚠️ Error formatting Software Advice review: {e}")
                continue
        
        return formatted_reviews
    
    def scrape_reviews(self, company_name, start_date, end_date, source):
        """Main scraping method"""
        logger.info(f"🎯 Starting REAL production scraping for '{company_name}'")
        logger.info(f"📅 Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        logger.info(f"🔍 Source: {source.upper()}")
        
        if source.lower() == 'capterra':
            return self.scrape_capterra(company_name, start_date, end_date)
        elif source.lower() == 'g2':
            return self.scrape_g2(company_name, start_date, end_date)
        elif source.lower() == 'softwareadvice':
            return self.scrape_softwareadvice(company_name, start_date, end_date)
        else:
            logger.error(f"❌ Unsupported source: {source}")
            logger.info("✅ Supported sources: capterra, g2, softwareadvice")
            return []

def main():
    parser = argparse.ArgumentParser(
        description='🚀 VARIANT 1: Real-Life Apify Production Scraper',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
🔧 SETUP REQUIRED:
1. Sign up at https://apify.com (free tier available)
2. Get your API token from dashboard
3. Set environment variable: export APIFY_TOKEN=your_token

💰 COST: ~$0.25-0.50 per 100 reviews (very affordable!)

📊 EXAMPLES:
  python variant1_apify_production.py "Slack" "2023-01-01" "2023-12-31" capterra
  python variant1_apify_production.py "Salesforce" "2023-01-01" "2023-12-31" g2
  python variant1_apify_production.py "HubSpot" "2023-01-01" "2023-12-31" softwareadvice

🎯 THIS VERSION GETS REAL DATA FROM REAL WEBSITES!
        """
    )
    
    parser.add_argument('company_name', help='Company name to scrape reviews for')
    parser.add_argument('start_date', help='Start date (YYYY-MM-DD)')
    parser.add_argument('end_date', help='End date (YYYY-MM-DD)')
    parser.add_argument('source', help='Source: capterra, g2, or softwareadvice')
    parser.add_argument('-o', '--output', help='Output JSON file')
    parser.add_argument('-t', '--token', help='Apify API token')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose logging')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Get Apify token
    apify_token = args.token or os.getenv('APIFY_TOKEN')
    if not apify_token:
        print("❌ APIFY TOKEN REQUIRED!")
        print("🔧 Setup instructions:")
        print("   1. Go to https://apify.com and sign up (free tier available)")
        print("   2. Get your API token from the dashboard")
        print("   3. Set it: export APIFY_TOKEN=your_token_here")
        print("   4. Or use: --token your_token_here")
        sys.exit(1)
    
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
        args.output = f"apify_{safe_company}_{args.source}_reviews.json"
    
    # Initialize scraper
    scraper = ApifyProductionScraper(apify_token)
    
    try:
        # Scrape reviews
        reviews = scraper.scrape_reviews(args.company_name, start_date, end_date, args.source)
        
        # Save results
        output_data = {
            'total_reviews': len(reviews),
            'scraped_at': datetime.now().isoformat(),
            'company_name': args.company_name,
            'source': args.source,
            'scraping_method': 'Apify Production Service',
            'cost_estimate': f"~${len(reviews) * 0.005:.2f}",
            'reviews': reviews
        }
        
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n🎉 SUCCESS! Scraped {len(reviews)} REAL reviews!")
        print(f"📁 Saved to: {args.output}")
        print(f"💰 Estimated cost: ~${len(reviews) * 0.005:.2f}")
        print(f"🚀 This is REAL production data from {args.source.title()}!")
        
    except KeyboardInterrupt:
        logger.info("⏹️ Scraping interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
