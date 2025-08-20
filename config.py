# Configuration file for review scraper

# Headers to mimic real browser requests
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

# Supported sources
SUPPORTED_SOURCES = ['g2', 'capterra', 'trustpilot']

# Base URLs for different sources
BASE_URLS = {
    'g2': 'https://www.g2.com',
    'capterra': 'https://www.capterra.com',
    'trustpilot': 'https://www.trustpilot.com'
}

# Request delays to be respectful to servers
REQUEST_DELAY = 2  # seconds between requests
