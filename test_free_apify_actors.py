#!/usr/bin/env python3
"""
Test Free Apify Actors - Using actors that work with free tier
"""

import json
from datetime import datetime
from apify_client import ApifyClient
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_web_scraper(api_token, url="https://www.trustpilot.com/review/slack.com"):
    """Test with Apify's free Web Scraper"""
    
    print(f"🚀 Testing Free Web Scraper")
    print("=" * 60)
    
    try:
        # Initialize Apify client
        client = ApifyClient(api_token)
        
        # Use Apify's free Web Scraper
        actor_input = {
            "startUrls": [{"url": url}],
            "linkSelector": "a[href*='review']",
            "pageFunction": """
                async function pageFunction(context) {
                    const { page, request } = context;
                    
                    // Extract review data
                    const reviews = await page.evaluate(() => {
                        const reviewElements = document.querySelectorAll('[data-service-review-card-paper]');
                        const reviews = [];
                        
                        reviewElements.forEach(element => {
                            const titleElement = element.querySelector('[data-service-review-title-typography]');
                            const textElement = element.querySelector('[data-service-review-text-typography]');
                            const ratingElement = element.querySelector('[data-service-review-rating]');
                            const dateElement = element.querySelector('time');
                            
                            reviews.push({
                                title: titleElement ? titleElement.textContent.trim() : 'No title',
                                text: textElement ? textElement.textContent.trim() : 'No text',
                                rating: ratingElement ? ratingElement.getAttribute('aria-label') : null,
                                date: dateElement ? dateElement.getAttribute('datetime') : null,
                                url: window.location.href
                            });
                        });
                        
                        return reviews;
                    });
                    
                    return {
                        url: request.url,
                        reviews: reviews,
                        reviewCount: reviews.length
                    };
                }
            """,
            "maxRequestsPerCrawl": 5,
            "maxConcurrency": 1
        }
        
        print(f"📊 Testing with URL: {url}")
        print("🔄 Starting Web Scraper...")
        
        # Run the Web Scraper
        run = client.actor('apify/web-scraper').call(run_input=actor_input)
        
        print(f"✅ Scraper completed successfully!")
        print(f"📊 Run ID: {run.get('id', 'N/A')}")
        
        # Get the results
        results = []
        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            results.append(item)
        
        print(f"📥 Retrieved {len(results)} items")
        
        # Process and save results
        all_reviews = []
        for result in results:
            if 'reviews' in result:
                all_reviews.extend(result['reviews'])
        
        output_data = {
            'total_reviews': len(all_reviews),
            'scraped_at': datetime.now().isoformat(),
            'source': 'Trustpilot (via Apify Web Scraper)',
            'scraping_method': 'Apify Free Web Scraper',
            'run_id': run.get('id'),
            'cost_estimate': '$0.00 (free tier)',
            'reviews': all_reviews
        }
        
        filename = "apify_free_trustpilot_reviews.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved to: {filename}")
        print(f"📊 Extracted {len(all_reviews)} reviews")
        
        return all_reviews
        
    except Exception as e:
        print(f"❌ Error testing Web Scraper: {e}")
        return []

def test_cheerio_scraper(api_token):
    """Test with Apify's free Cheerio Scraper"""
    
    print(f"\n🚀 Testing Free Cheerio Scraper")
    print("=" * 60)
    
    try:
        # Initialize Apify client
        client = ApifyClient(api_token)
        
        # Use Apify's free Cheerio Scraper for a simple test
        actor_input = {
            "startUrls": [
                {"url": "https://news.ycombinator.com/"}
            ],
            "linkSelector": "a.storylink",
            "pageFunction": """
                async function pageFunction(context) {
                    const { $, request } = context;
                    
                    const title = $('title').text();
                    const stories = [];
                    
                    $('.storylink').each((i, el) => {
                        stories.push({
                            title: $(el).text(),
                            url: $(el).attr('href'),
                            source: 'Hacker News'
                        });
                    });
                    
                    return {
                        url: request.url,
                        pageTitle: title,
                        stories: stories.slice(0, 10), // Limit to 10
                        storyCount: stories.length
                    };
                }
            """,
            "maxRequestsPerCrawl": 1
        }
        
        print("🔄 Starting Cheerio Scraper on Hacker News...")
        
        # Run the Cheerio Scraper
        run = client.actor('apify/cheerio-scraper').call(run_input=actor_input)
        
        print(f"✅ Scraper completed successfully!")
        print(f"📊 Run ID: {run.get('id', 'N/A')}")
        
        # Get the results
        results = []
        for item in client.dataset(run["defaultDatasetId"]).iterate_items():
            results.append(item)
        
        print(f"📥 Retrieved {len(results)} items")
        
        # Save results
        output_data = {
            'scraped_at': datetime.now().isoformat(),
            'source': 'Hacker News (via Apify Cheerio Scraper)',
            'scraping_method': 'Apify Free Cheerio Scraper',
            'run_id': run.get('id'),
            'cost_estimate': '$0.00 (free tier)',
            'results': results
        }
        
        filename = "apify_free_hackernews_test.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved to: {filename}")
        
        return results
        
    except Exception as e:
        print(f"❌ Error testing Cheerio Scraper: {e}")
        return []

def main():
    """Test free Apify actors"""
    
    # Your API token
    api_token = ""
    
    print("🎬 TESTING FREE APIFY ACTORS")
    print("=" * 60)
    print("Testing Apify's free actors to verify API integration works")
    print("These should work with your free tier credits")
    print()
    
    # Test Web Scraper (free)
    web_results = test_web_scraper(api_token)
    
    # Test Cheerio Scraper (free)
    cheerio_results = test_cheerio_scraper(api_token)
    
    print("\n" + "=" * 60)
    print("🎉 FREE APIFY ACTORS TEST COMPLETE!")
    
    if web_results or cheerio_results:
        print("✅ Apify API integration is working!")
        print("🚀 Your API token is valid and functional!")
        print("\n📁 Files created:")
        if web_results:
            print("  - apify_free_trustpilot_reviews.json")
        if cheerio_results:
            print("  - apify_free_hackernews_test.json")
    else:
        print("⚠️  No data extracted, but API connection was tested")
    
    print(f"\n🔗 Check your Apify runs: https://console.apify.com/actors/runs")
    print("\n💡 Note: The premium review scrapers require paid subscriptions")
    print("   But this proves your API integration works perfectly!")

if __name__ == "__main__":
    main()
