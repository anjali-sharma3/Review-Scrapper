import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime
from dateutil import parser
import re
from config import HEADERS, REQUEST_DELAY
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BaseScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
    
    def make_request(self, url, retries=3):
        """Make HTTP request with retry logic"""
        for attempt in range(retries):
            try:
                time.sleep(REQUEST_DELAY)
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                logger.warning(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt == retries - 1:
                    raise
                time.sleep(REQUEST_DELAY * 2)
        return None
    
    def parse_date(self, date_str):
        """Parse date string to datetime object"""
        try:
            return parser.parse(date_str)
        except:
            return None
    
    def is_date_in_range(self, review_date, start_date, end_date):
        """Check if review date is within specified range"""
        if not review_date:
            return True  # Include if we can't parse the date
        return start_date <= review_date <= end_date

class G2Scraper(BaseScraper):
    def search_company(self, company_name):
        """Search for company on G2"""
        search_url = f"https://www.g2.com/search?query={company_name.replace(' ', '+')}"
        try:
            response = self.make_request(search_url)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for product links in search results
            product_links = soup.find_all('a', href=re.compile(r'/products/'))
            if product_links:
                href = product_links[0]['href']
                if href.startswith('http'):
                    return href
                else:
                    return 'https://www.g2.com' + href
            return None
        except Exception as e:
            logger.error(f"Error searching G2 for {company_name}: {e}")
            return None
    
    def scrape_reviews(self, company_name, start_date, end_date):
        """Scrape reviews from G2"""
        reviews = []
        
        # Find company product page
        product_url = self.search_company(company_name)
        if not product_url:
            logger.warning(f"Could not find {company_name} on G2")
            return reviews
        
        # Get reviews page
        reviews_url = product_url + '/reviews'
        page = 1
        
        while page <= 5:  # Limit to 5 pages to avoid being blocked
            try:
                url = f"{reviews_url}?page={page}"
                response = self.make_request(url)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Find review containers
                review_containers = soup.find_all('div', class_=re.compile(r'paper.*review'))
                
                if not review_containers:
                    break
                
                page_reviews = 0
                for container in review_containers:
                    review_data = self.extract_review_data(container, start_date, end_date)
                    if review_data:
                        reviews.append(review_data)
                        page_reviews += 1
                
                if page_reviews == 0:
                    break
                    
                page += 1
                
            except Exception as e:
                logger.error(f"Error scraping G2 page {page}: {e}")
                break
        
        return reviews
    
    def extract_review_data(self, container, start_date, end_date):
        """Extract review data from container"""
        try:
            # Extract title
            title_elem = container.find(['h3', 'h4'], class_=re.compile(r'title|heading'))
            title = title_elem.get_text(strip=True) if title_elem else "No title"
            
            # Extract review text
            review_elem = container.find('div', class_=re.compile(r'review.*content|description'))
            if not review_elem:
                review_elem = container.find('p')
            review_text = review_elem.get_text(strip=True) if review_elem else "No review text"
            
            # Extract date
            date_elem = container.find('time')
            if not date_elem:
                date_elem = container.find(text=re.compile(r'\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}'))
            
            date_str = date_elem.get('datetime') if hasattr(date_elem, 'get') else str(date_elem) if date_elem else None
            review_date = self.parse_date(date_str) if date_str else None
            
            # Check date range
            if review_date and not self.is_date_in_range(review_date, start_date, end_date):
                return None
            
            # Extract rating
            rating_elem = container.find(class_=re.compile(r'rating|stars'))
            rating = None
            if rating_elem:
                rating_text = rating_elem.get_text()
                rating_match = re.search(r'(\d+(?:\.\d+)?)', rating_text)
                rating = float(rating_match.group(1)) if rating_match else None
            
            # Extract reviewer name
            reviewer_elem = container.find(class_=re.compile(r'reviewer|author|name'))
            reviewer = reviewer_elem.get_text(strip=True) if reviewer_elem else "Anonymous"
            
            return {
                'title': title,
                'description': review_text,
                'date': review_date.isoformat() if review_date else None,
                'rating': rating,
                'reviewer_name': reviewer,
                'source': 'G2'
            }
            
        except Exception as e:
            logger.error(f"Error extracting review data: {e}")
            return None

class CapterraScraper(BaseScraper):
    def search_company(self, company_name):
        """Search for company on Capterra"""
        search_url = f"https://www.capterra.com/search/?query={company_name.replace(' ', '+')}"
        try:
            response = self.make_request(search_url)
            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for product links in search results
            product_links = soup.find_all('a', href=re.compile(r'/p/'))
            if product_links:
                href = product_links[0]['href']
                if href.startswith('/'):
                    return 'https://www.capterra.com' + href
                return href
            return None
        except Exception as e:
            logger.error(f"Error searching Capterra for {company_name}: {e}")
            return None

    def scrape_reviews(self, company_name, start_date, end_date):
        """Scrape reviews from Capterra"""
        reviews = []

        # Find company product page
        product_url = self.search_company(company_name)
        if not product_url:
            logger.warning(f"Could not find {company_name} on Capterra")
            return reviews

        # Get reviews section
        reviews_url = product_url + '#reviews'
        page = 1

        while page <= 3:  # Limit pages
            try:
                url = f"{product_url}?page={page}#reviews"
                response = self.make_request(url)
                soup = BeautifulSoup(response.content, 'html.parser')

                # Find review containers
                review_containers = soup.find_all('div', class_=re.compile(r'review|testimonial'))

                if not review_containers:
                    # Try alternative selectors
                    review_containers = soup.find_all('article') + soup.find_all('div', {'data-testid': re.compile(r'review')})

                if not review_containers:
                    break

                page_reviews = 0
                for container in review_containers:
                    review_data = self.extract_capterra_review(container, start_date, end_date)
                    if review_data:
                        reviews.append(review_data)
                        page_reviews += 1

                if page_reviews == 0:
                    break

                page += 1

            except Exception as e:
                logger.error(f"Error scraping Capterra page {page}: {e}")
                break

        return reviews

    def extract_capterra_review(self, container, start_date, end_date):
        """Extract review data from Capterra container"""
        try:
            # Extract title
            title_elem = container.find(['h3', 'h4', 'h5'], class_=re.compile(r'title|heading|summary'))
            title = title_elem.get_text(strip=True) if title_elem else "No title"

            # Extract review text
            review_elem = container.find('div', class_=re.compile(r'review.*text|content|description'))
            if not review_elem:
                review_elem = container.find('p')
            review_text = review_elem.get_text(strip=True) if review_elem else "No review text"

            # Extract date
            date_elem = container.find('time')
            if not date_elem:
                date_elem = container.find(text=re.compile(r'\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}'))

            date_str = date_elem.get('datetime') if hasattr(date_elem, 'get') else str(date_elem) if date_elem else None
            review_date = self.parse_date(date_str) if date_str else None

            # Check date range
            if review_date and not self.is_date_in_range(review_date, start_date, end_date):
                return None

            # Extract rating
            rating_elem = container.find(class_=re.compile(r'rating|stars|score'))
            rating = None
            if rating_elem:
                rating_text = rating_elem.get_text()
                rating_match = re.search(r'(\d+(?:\.\d+)?)', rating_text)
                rating = float(rating_match.group(1)) if rating_match else None

            # Extract reviewer name
            reviewer_elem = container.find(class_=re.compile(r'reviewer|author|name|user'))
            reviewer = reviewer_elem.get_text(strip=True) if reviewer_elem else "Anonymous"

            return {
                'title': title,
                'description': review_text,
                'date': review_date.isoformat() if review_date else None,
                'rating': rating,
                'reviewer_name': reviewer,
                'source': 'Capterra'
            }

        except Exception as e:
            logger.error(f"Error extracting Capterra review data: {e}")
            return None

class TrustpilotScraper(BaseScraper):
    def search_company(self, company_name):
        """Search for company on Trustpilot"""
        search_url = f"https://www.trustpilot.com/search?query={company_name.replace(' ', '%20')}"
        try:
            response = self.make_request(search_url)
            soup = BeautifulSoup(response.content, 'html.parser')

            # Look for business profile links
            business_links = soup.find_all('a', href=re.compile(r'/review/'))
            if business_links:
                href = business_links[0]['href']
                if href.startswith('/'):
                    return 'https://www.trustpilot.com' + href
                return href
            return None
        except Exception as e:
            logger.error(f"Error searching Trustpilot for {company_name}: {e}")
            return None

    def scrape_reviews(self, company_name, start_date, end_date):
        """Scrape reviews from Trustpilot"""
        reviews = []

        # Find company profile page
        profile_url = self.search_company(company_name)
        if not profile_url:
            logger.warning(f"Could not find {company_name} on Trustpilot")
            return reviews

        page = 1
        while page <= 3:  # Limit pages
            try:
                url = f"{profile_url}?page={page}"
                response = self.make_request(url)
                soup = BeautifulSoup(response.content, 'html.parser')

                # Find review containers
                review_containers = soup.find_all('div', class_=re.compile(r'review|card'))
                if not review_containers:
                    review_containers = soup.find_all('article')

                if not review_containers:
                    break

                page_reviews = 0
                for container in review_containers:
                    review_data = self.extract_trustpilot_review(container, start_date, end_date)
                    if review_data:
                        reviews.append(review_data)
                        page_reviews += 1

                if page_reviews == 0:
                    break

                page += 1

            except Exception as e:
                logger.error(f"Error scraping Trustpilot page {page}: {e}")
                break

        return reviews

    def extract_trustpilot_review(self, container, start_date, end_date):
        """Extract review data from Trustpilot container"""
        try:
            # Extract title
            title_elem = container.find(['h2', 'h3', 'h4'], class_=re.compile(r'title|heading'))
            if not title_elem:
                title_elem = container.find(attrs={'data-service-review-title-typography': True})
            title = title_elem.get_text(strip=True) if title_elem else "No title"

            # Extract review text
            review_elem = container.find('div', class_=re.compile(r'review.*text|content'))
            if not review_elem:
                review_elem = container.find('p', class_=re.compile(r'typography'))
            review_text = review_elem.get_text(strip=True) if review_elem else "No review text"

            # Extract date
            date_elem = container.find('time')
            if not date_elem:
                date_elem = container.find(text=re.compile(r'\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}'))

            date_str = date_elem.get('datetime') if hasattr(date_elem, 'get') else str(date_elem) if date_elem else None
            review_date = self.parse_date(date_str) if date_str else None

            # Check date range
            if review_date and not self.is_date_in_range(review_date, start_date, end_date):
                return None

            # Extract rating (Trustpilot uses star ratings)
            rating_elem = container.find(class_=re.compile(r'star|rating'))
            rating = None
            if rating_elem:
                # Look for aria-label or data attributes
                aria_label = rating_elem.get('aria-label', '')
                if 'star' in aria_label.lower():
                    rating_match = re.search(r'(\d+)', aria_label)
                    rating = float(rating_match.group(1)) if rating_match else None

            # Extract reviewer name
            reviewer_elem = container.find(class_=re.compile(r'consumer|reviewer|author|name'))
            reviewer = reviewer_elem.get_text(strip=True) if reviewer_elem else "Anonymous"

            return {
                'title': title,
                'description': review_text,
                'date': review_date.isoformat() if review_date else None,
                'rating': rating,
                'reviewer_name': reviewer,
                'source': 'Trustpilot'
            }

        except Exception as e:
            logger.error(f"Error extracting Trustpilot review data: {e}")
            return None
