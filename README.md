# Review Scraper - Pulse Coding Assignment

A Python script to scrape product reviews from G2, Capterra, and Trustpilot for a specific company and time period.

## Features

- ✅ Scrapes reviews from **G2**, **Capterra**, and **Trustpilot** (bonus third source)
- ✅ Accepts company name, start date, end date, and source as inputs
- ✅ Outputs structured JSON with review data
- ✅ Handles pagination automatically
- ✅ Includes error handling and validation
- ✅ Respectful scraping with delays between requests
- ✅ Command-line interface with helpful examples

## Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Setup Steps

1. **Clone or download the project files**
   ```bash
   # If you have the files, navigate to the project directory
   cd /path/to/review-scraper
   ```

2. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   Or install manually:
   ```bash
   pip install requests beautifulsoup4 lxml selenium webdriver-manager python-dateutil
   ```

## Usage

### Basic Command Structure
```bash
python review_scraper.py <company_name> <start_date> <end_date> <source> [options]
```

### Parameters
- `company_name`: Name of the company to scrape reviews for
- `start_date`: Start date in YYYY-MM-DD format (or other common formats)
- `end_date`: End date in YYYY-MM-DD format (or other common formats)  
- `source`: Review source - one of: `g2`, `capterra`, `trustpilot`

### Options
- `-o, --output`: Output JSON file name (default: reviews.json)
- `-v, --verbose`: Enable verbose logging
- `-h, --help`: Show help message

### Examples

1. **Scrape Slack reviews from G2**
   ```bash
   python review_scraper.py "Slack" "2023-01-01" "2023-12-31" g2
   ```

2. **Scrape Salesforce reviews from Capterra with custom output file**
   ```bash
   python review_scraper.py "Salesforce" "2023-06-01" "2023-12-31" capterra -o salesforce_reviews.json
   ```

3. **Scrape Zoom reviews from Trustpilot with verbose logging**
   ```bash
   python review_scraper.py "Zoom" "2023-01-01" "2023-12-31" trustpilot -v
   ```

## Output Format

The script generates a JSON file with the following structure:

```json
{
  "total_reviews": 25,
  "scraped_at": "2024-01-15T10:30:00.123456",
  "reviews": [
    {
      "title": "Great product for team collaboration",
      "description": "We've been using this software for 2 years and it has transformed our workflow...",
      "date": "2023-11-15T00:00:00",
      "rating": 4.5,
      "reviewer_name": "John D.",
      "source": "G2"
    }
  ]
}
```

### Review Fields
- `title`: The title/headline of the review
- `description`: The full text content of the review
- `date`: ISO format date when the review was posted
- `rating`: Numerical rating (if available)
- `reviewer_name`: Name of the reviewer (or "Anonymous")
- `source`: The platform where the review was found

## Supported Sources

### 1. G2 (g2)
- Searches for company products on G2.com
- Extracts reviews with ratings, dates, and reviewer information
- Handles pagination automatically

### 2. Capterra (capterra)  
- Searches for software products on Capterra.com
- Extracts detailed review information
- Processes multiple pages of reviews

### 3. Trustpilot (trustpilot) - Bonus Source
- Searches for business profiles on Trustpilot.com
- Extracts customer reviews and star ratings
- Handles Trustpilot's review format and pagination

## Technical Details

### Architecture
- **scrapers.py**: Contains scraper classes for each platform
- **config.py**: Configuration settings and constants
- **review_scraper.py**: Main application with CLI interface

### Error Handling
- Input validation for dates and company names
- Graceful handling of network errors with retries
- Logging of errors and warnings
- Fallback mechanisms for different HTML structures

### Rate Limiting
- Built-in delays between requests (2 seconds default)
- Respectful scraping practices to avoid being blocked
- Limited pagination to prevent excessive requests

## Troubleshooting

### Common Issues

1. **No reviews found**
   - Check if the company name is spelled correctly
   - Try variations of the company name
   - Verify the company exists on the selected platform

2. **Network errors**
   - Check your internet connection
   - Some sites may temporarily block requests - try again later
   - Use verbose mode (`-v`) to see detailed error messages

3. **Date parsing errors**
   - Use YYYY-MM-DD format for dates
   - Ensure start date is before end date

### Getting Help
Run with the help flag to see all options:
```bash
python review_scraper.py --help
```

## Limitations

- Web scraping depends on website structure, which may change
- Some sites may implement anti-scraping measures
- Rate limiting may slow down large scraping operations
- Review availability depends on the platform's public access

## License

This project is created for the Pulse Coding Assignment and is intended for educational/evaluation purposes.
