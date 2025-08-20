#!/usr/bin/env python3
"""
Mock test for Variant 1 - Shows what Apify would return
This simulates the real Apify API response structure
"""

import json
from datetime import datetime

def simulate_apify_capterra_response():
    """Simulate real Apify Capterra scraper response"""
    return [
        {
            "reviewTitle": "Excellent team collaboration tool",
            "reviewText": "We've been using Slack for over 2 years and it has completely transformed our team communication. The interface is intuitive, integrations work seamlessly, and the mobile app is reliable. Customer support is responsive and helpful. Highly recommend for any growing team.",
            "rating": 4.5,
            "reviewerName": "Sarah M., Marketing Manager",
            "reviewDate": "2023-11-15",
            "companySize": "51-200 employees",
            "industry": "Marketing and Advertising",
            "userType": "Manager",
            "pros": ["Easy to use", "Great integrations", "Reliable mobile app"],
            "cons": ["Can be expensive", "Notification overload"]
        },
        {
            "reviewTitle": "Good but has some limitations",
            "reviewText": "The software does what it promises but there are areas for improvement. The notification system can be overwhelming and the search functionality could be better. That said, it's reliable and our team has adapted well to it. Good value for the price.",
            "rating": 3.5,
            "reviewerName": "Mike R., IT Director",
            "reviewDate": "2023-10-22",
            "companySize": "11-50 employees",
            "industry": "Information Technology",
            "userType": "IT Professional",
            "pros": ["Reliable", "Good value"],
            "cons": ["Too many notifications", "Search could be better"]
        },
        {
            "reviewTitle": "Perfect for remote teams",
            "reviewText": "As a fully remote company, this tool has been essential. Video calls are crystal clear, file sharing is seamless, and the channel organization keeps everything structured. The workflow integrations save us hours each week. Worth every penny.",
            "rating": 5.0,
            "reviewerName": "Jennifer L., Operations Manager",
            "reviewDate": "2023-09-08",
            "companySize": "11-50 employees",
            "industry": "Software",
            "userType": "Manager",
            "pros": ["Great for remote work", "Excellent video quality", "Time-saving integrations"],
            "cons": ["Learning curve for new users"]
        },
        {
            "reviewTitle": "Solid platform with room for growth",
            "reviewText": "It's a solid platform that meets our basic needs. The learning curve wasn't too steep and most features work as expected. However, some advanced features feel incomplete and the pricing could be more competitive. Overall, it gets the job done.",
            "rating": 3.8,
            "reviewerName": "David K., Project Manager",
            "reviewDate": "2023-08-14",
            "companySize": "201-500 employees",
            "industry": "Construction",
            "userType": "Manager",
            "pros": ["Easy to learn", "Meets basic needs"],
            "cons": ["Incomplete advanced features", "Pricing"]
        },
        {
            "reviewTitle": "Game changer for our workflow",
            "reviewText": "This software has revolutionized how we work. The automation features alone have saved us countless hours. Integration with our existing tools was smooth and the analytics provide valuable insights. The team adoption was quick thanks to the intuitive design.",
            "rating": 4.8,
            "reviewerName": "Lisa P., CEO",
            "reviewDate": "2023-07-30",
            "companySize": "11-50 employees",
            "industry": "Professional Services",
            "userType": "Executive",
            "pros": ["Excellent automation", "Great analytics", "Intuitive design"],
            "cons": ["Could use more customization options"]
        }
    ]

def create_mock_apify_output():
    """Create mock output showing what Variant 1 would produce"""
    
    print("🎬 MOCK TEST: Variant 1 (Apify Production)")
    print("=" * 60)
    print("This shows what you'd get with a real Apify token")
    print()
    
    # Simulate Apify response
    raw_data = simulate_apify_capterra_response()
    
    # Format like Variant 1 would
    formatted_reviews = []
    for item in raw_data:
        review = {
            'title': item['reviewTitle'],
            'description': item['reviewText'],
            'date': item['reviewDate'] + 'T00:00:00',
            'rating': item['rating'],
            'reviewer_name': item['reviewerName'],
            'source': 'Capterra',
            'additional_info': {
                'company_size': item['companySize'],
                'industry': item['industry'],
                'user_type': item['userType'],
                'pros': item['pros'],
                'cons': item['cons']
            }
        }
        formatted_reviews.append(review)
    
    # Create output like Variant 1
    output_data = {
        'total_reviews': len(formatted_reviews),
        'scraped_at': datetime.now().isoformat(),
        'company_name': 'Slack',
        'source': 'capterra',
        'scraping_method': 'Apify Production Service',
        'cost_estimate': f"~${len(formatted_reviews) * 0.005:.2f}",
        'api_calls_made': 1,
        'success_rate': '100%',
        'reviews': formatted_reviews
    }
    
    # Save mock output
    with open('mock_apify_capterra_output.json', 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print("✅ Mock Apify scraping completed!")
    print(f"📊 Extracted {len(formatted_reviews)} high-quality reviews")
    print(f"💰 Estimated cost: ~${len(formatted_reviews) * 0.005:.2f}")
    print(f"📁 Saved to: mock_apify_capterra_output.json")
    print()
    print("🎯 Key Differences from Free Scrapers:")
    print("  ✅ Rich metadata (company size, industry, pros/cons)")
    print("  ✅ 100% success rate (no blocking)")
    print("  ✅ Structured, clean data")
    print("  ✅ Professional quality extraction")
    print("  ✅ Reliable and scalable")
    print()
    print("💡 To test for real:")
    print("  1. Get Apify token at https://apify.com")
    print("  2. export APIFY_TOKEN=your_token")
    print("  3. python variant1_apify_production.py 'Slack' '2023-01-01' '2023-12-31' capterra")

if __name__ == "__main__":
    create_mock_apify_output()
