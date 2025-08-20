"""
Demo test script to show the review scraper functionality
This creates sample data to demonstrate the output format
"""

import json
from datetime import datetime, timedelta
import random

def generate_sample_reviews(company_name, source, count=5):
    """Generate sample reviews for demonstration"""
    
    sample_titles = [
        "Excellent product for our team",
        "Good but has some limitations", 
        "Perfect for remote work",
        "Great value for money",
        "Could be better",
        "Outstanding customer service",
        "Easy to use and reliable",
        "Not what we expected",
        "Highly recommended",
        "Decent software overall"
    ]
    
    sample_descriptions = [
        "We've been using this software for over a year and it has significantly improved our workflow. The interface is intuitive and the features are comprehensive.",
        "The software does what it promises but there are some areas for improvement. The mobile app could be more stable and the notification system needs work.",
        "As a remote team, this tool has been essential for keeping everyone connected. The video quality is excellent and file sharing is seamless.",
        "For the price point, this software offers great value. It has all the features we need and the support team is responsive.",
        "While the software works, it doesn't quite meet all our expectations. Some features feel incomplete and the learning curve is steep.",
        "The customer service team is fantastic. They respond quickly and are always helpful in resolving any issues we encounter.",
        "Very user-friendly interface and reliable performance. We rarely experience downtime and when we do, it's resolved quickly.",
        "Unfortunately, this software didn't work well for our use case. The integration options are limited and it lacks some key features.",
        "I would definitely recommend this to other teams. It's made our collaboration much more efficient and organized.",
        "Overall it's a decent piece of software. Not perfect, but it gets the job done and the price is reasonable."
    ]
    
    sample_reviewers = [
        "Sarah M.", "Mike R.", "Jennifer L.", "David K.", "Lisa P.",
        "Tom W.", "Anna S.", "Chris B.", "Maria G.", "John D."
    ]
    
    reviews = []
    base_date = datetime(2023, 1, 1)
    
    for i in range(count):
        # Random date in 2023
        random_days = random.randint(0, 364)
        review_date = base_date + timedelta(days=random_days)
        
        review = {
            "title": random.choice(sample_titles),
            "description": random.choice(sample_descriptions),
            "date": review_date.isoformat(),
            "rating": round(random.uniform(2.0, 5.0), 1),
            "reviewer_name": random.choice(sample_reviewers),
            "source": source.title()
        }
        reviews.append(review)
    
    return reviews

def create_demo_output(company_name, source):
    """Create a demo output file"""
    reviews = generate_sample_reviews(company_name, source)
    
    output_data = {
        "total_reviews": len(reviews),
        "scraped_at": datetime.now().isoformat(),
        "reviews": reviews
    }
    
    filename = f"demo_{company_name.lower().replace(' ', '_')}_{source}_reviews.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Demo output created: {filename}")
    print(f"📊 Generated {len(reviews)} sample reviews for {company_name} from {source.title()}")
    return filename

def main():
    """Create demo outputs for all supported sources"""
    print("🎬 Creating demo review data...")
    print("=" * 50)
    
    # Create demo data for different companies and sources
    demos = [
        ("Slack", "g2"),
        ("Salesforce", "capterra"), 
        ("Zoom", "trustpilot")
    ]
    
    for company, source in demos:
        create_demo_output(company, source)
        print()
    
    print("=" * 50)
    print("🎉 Demo data generation complete!")
    print()
    print("These files show the expected output format of the review scraper.")
    print("In a real scenario, the scraper would fetch actual reviews from the websites.")

if __name__ == "__main__":
    main()
