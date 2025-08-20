# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
python setup.py
```
Or manually:
```bash
pip install -r requirements.txt
```

### Step 2: Run the Scraper
```bash
python review_scraper.py "Slack" "2023-01-01" "2023-12-31" g2
```

### Step 3: Check Your Results
The reviews will be saved in `reviews.json` (or your specified output file).

## 📋 Quick Examples

### G2 Reviews
```bash
python review_scraper.py "Salesforce" "2023-01-01" "2023-12-31" g2 -o salesforce_g2.json
```

### Capterra Reviews  
```bash
python review_scraper.py "HubSpot" "2023-06-01" "2023-12-31" capterra -o hubspot_capterra.json
```

### Trustpilot Reviews (Bonus Source)
```bash
python review_scraper.py "Zoom" "2023-01-01" "2023-12-31" trustpilot -o zoom_trustpilot.json
```

## 🔧 Troubleshooting

**Problem**: `ModuleNotFoundError`
**Solution**: Run `python setup.py` or install missing packages manually

**Problem**: No reviews found
**Solution**: Try different company name variations or check if company exists on the platform

**Problem**: Network errors
**Solution**: Check internet connection, try again later, or use verbose mode (`-v`)

## 📁 Project Files

- `review_scraper.py` - Main application
- `scrapers.py` - Scraping logic for each platform
- `config.py` - Configuration settings
- `requirements.txt` - Required Python packages
- `sample_output.json` - Example output format
- `README.md` - Detailed documentation

## 🎯 What This Does

1. **Searches** for the company on the specified platform (G2/Capterra/Trustpilot)
2. **Scrapes** reviews within your date range
3. **Extracts** title, description, date, rating, reviewer name
4. **Saves** everything to a structured JSON file
5. **Handles** pagination, errors, and rate limiting automatically

Ready to scrape some reviews! 🎉
